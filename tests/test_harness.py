"""Harness tests against a local fake API server (no real key, no network): request plumbing for all three
providers, retry on 429, failed calls are not cached, keys never reach logs/predictions."""
import json, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from isofactory import evaluate
from isofactory.__main__ import main

KEY = "SECRET-TEST-KEY-123"


class Fake(BaseHTTPRequestHandler):
    mode = "ok"; calls = 0; seen = []

    def log_message(self, *a): pass

    def do_POST(self):
        n = int(self.headers.get("content-length", 0)); body = json.loads(self.rfile.read(n))
        Fake.calls += 1; Fake.seen.append((self.path, dict(self.headers), body))
        if Fake.mode == "flaky" and Fake.calls == 1:
            self.send_response(429); self.end_headers(); self.wfile.write(b"slow down " + KEY.encode()); return
        if Fake.mode == "down":
            self.send_response(500); self.end_headers(); self.wfile.write(b"boom key=" + KEY.encode()); return
        reply = '{"answer": "yes"}'
        if "generateContent" in self.path:
            out = {"candidates": [{"content": {"parts": [{"text": reply}]}}]}
        elif "chat/completions" in self.path:
            out = {"choices": [{"message": {"content": reply}}]}
        else:
            out = {"content": [{"type": "text", "text": reply}]}
        raw = json.dumps(out).encode()
        self.send_response(200); self.send_header("content-type", "application/json"); self.end_headers(); self.wfile.write(raw)


@pytest.fixture
def server(monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}"
    Fake.mode, Fake.calls, Fake.seen = "ok", 0, []
    monkeypatch.setenv("ISOFACTORY_GEMINI_URL", url); monkeypatch.setenv("ISOFACTORY_ANTHROPIC_URL", url)
    monkeypatch.setenv("OPENAI_BASE_URL", url)
    for v in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.setenv(v, KEY)
    monkeypatch.setattr(evaluate.time, "sleep", lambda s: None)
    yield srv
    srv.shutdown()


@pytest.fixture
def tiny(tmp_path):
    main_args = ["subset", "--tasks", "samples/v1/tasks.jsonl", "--plants", "2", "--out", str(tmp_path / "sub")]
    import sys; old = sys.argv; sys.argv = ["isofactory"] + main_args
    try: main()
    finally: sys.argv = old
    return str(tmp_path / "sub" / "tasks.jsonl")


@pytest.mark.parametrize("spec", ["gemini:m", "anthropic:m", "openai:m"])
def test_provider_roundtrip(server, tiny, tmp_path, spec):
    preds = evaluate.run(tiny, spec, str(tmp_path / "o"), limit=3)
    assert len(preds) == 3 and all(p["parsed"] and p["error"] is None for p in preds)
    for _, headers, body in Fake.seen:
        assert KEY not in json.dumps(body)               # never in the request body / URL


def test_gemini_key_in_header_not_url(server, tiny, tmp_path):
    evaluate.run(tiny, "gemini:m", str(tmp_path / "o"), limit=1)
    path, headers, _ = Fake.seen[0]
    hl = {k.lower(): v for k, v in headers.items()}
    assert KEY not in path and hl.get("x-goog-api-key") == KEY


def test_retry_on_429(server, tiny, tmp_path):
    Fake.mode = "flaky"
    preds = evaluate.run(tiny, "gemini:m", str(tmp_path / "o"), limit=1)
    assert preds[0]["error"] is None and Fake.calls == 2


def test_errors_not_cached_and_redacted_and_abort(server, tiny, tmp_path):
    Fake.mode = "down"; out = str(tmp_path / "o")
    with pytest.raises(evaluate.TooManyErrors):
        evaluate.run(tiny, "gemini:m", out, max_consecutive_errors=2)
    assert not os.path.exists(os.path.join(out, "cache.jsonl")) or open(os.path.join(out, "cache.jsonl")).read() == ""
    assert KEY not in open(os.path.join(out, "predictions.jsonl")).read()
    Fake.mode = "ok"                                        # key/service recovered: rerun resumes and succeeds
    preds = evaluate.run(tiny, "gemini:m", out, limit=2)
    assert all(p["error"] is None for p in preds)


def test_resume_uses_cache(server, tiny, tmp_path):
    out = str(tmp_path / "o")
    evaluate.run(tiny, "gemini:m", out, limit=3); before = Fake.calls
    evaluate.run(tiny, "gemini:m", out, limit=3)
    assert Fake.calls == before


def test_missing_key_is_blocked_not_fabricated(monkeypatch, tiny, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(evaluate.ModelUnavailable):
        evaluate.run(tiny, "gemini:m", str(tmp_path / "o"))

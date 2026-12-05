"""Run models on a task set. Keys come ONLY from environment variables; nothing secret is written to disk.

Model specs:
  anthropic:<model>    ANTHROPIC_API_KEY  (endpoint ISOFACTORY_ANTHROPIC_URL, default https://api.anthropic.com)
  openai:<model>       OPENAI_API_KEY     (OPENAI_BASE_URL for compatible servers, e.g. vLLM / OpenRouter)
  gemini:<model>       GEMINI_API_KEY
  baseline:always-yes | always-no | random | majority-train | pixel-verifier   (no network; sanity floors/ceilings)

Modes: --blind sends the prompt WITHOUT the image (detects text-only shortcuts).
Perturbations: none | downscale50 | jpeg40   (legend-preserving robustness checks).
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import random
import time
import urllib.error
import urllib.request

from PIL import Image

from .verify_raster import RasterPlant

PERTURBATIONS = ("none", "downscale50", "jpeg40")


class ModelUnavailable(Exception):
    pass


def _img_bytes(path, perturb):
    img = Image.open(path).convert("RGB")
    if perturb == "downscale50":
        img = img.resize((img.width // 2, img.height // 2), Image.BILINEAR)
    buf = io.BytesIO()
    if perturb == "jpeg40":
        img.save(buf, "JPEG", quality=40)
        return buf.getvalue(), "image/jpeg"
    img.save(buf, "PNG")
    return buf.getvalue(), "image/png"


_LOCAL = {}


def _local_vlm(name, prompt, image_path, perturb, max_tokens):
    """Open model run on CPU through transformers (no key). `local:<huggingface id>`; greedy decoding."""
    import io
    from PIL import Image
    if name not in _LOCAL:
        from transformers import AutoProcessor, AutoModelForImageTextToText
        _LOCAL[name] = (AutoProcessor.from_pretrained(name), AutoModelForImageTextToText.from_pretrained(name))
    proc, model = _LOCAL[name]
    content = ([{"type": "image"}] if image_path else []) + [{"type": "text", "text": prompt}]
    text = proc.apply_chat_template([{"role": "user", "content": content}], add_generation_prompt=True)
    img = Image.open(io.BytesIO(_img_bytes(image_path, perturb)[0])).convert("RGB") if image_path else None
    inputs = proc(text=text, images=[img] if img else None, return_tensors="pt")
    out = model.generate(**inputs, do_sample=False, max_new_tokens=min(max_tokens, 64))
    return proc.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]


def _redact(text):
    for var in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"):
        v = os.environ.get(var)
        if v:
            text = text.replace(v, "[REDACTED]")
    return text


def _post(url, headers, body, timeout=180, retries=4):
    data = json.dumps(body).encode()
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers={"content-type": "application/json", **headers})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 502, 503, 529) and attempt < retries - 1:
                time.sleep(2 ** attempt * 5); continue
            raise RuntimeError(_redact(f"HTTP {e.code}: {msg}")) from None
        except urllib.error.URLError as e:
            if attempt < retries - 1:
                time.sleep(2 ** attempt * 3); continue
            raise RuntimeError(_redact(f"network error: {e.reason}")) from None


class Model:
    def __init__(self, spec: str, temperature: float = 0.0, max_tokens: int = 2048):
        self.spec = spec
        self.provider, _, self.name = spec.partition(":")
        self.temperature, self.max_tokens = temperature, max_tokens
        self._rng = random.Random(0)
        if self.provider == "anthropic" and not os.environ.get("ANTHROPIC_API_KEY"):
            raise ModelUnavailable("ANTHROPIC_API_KEY not set")
        if self.provider == "openai" and not os.environ.get("OPENAI_API_KEY"):
            raise ModelUnavailable("OPENAI_API_KEY not set")
        if self.provider == "gemini" and not os.environ.get("GEMINI_API_KEY"):
            raise ModelUnavailable("GEMINI_API_KEY not set")
        if self.provider not in ("anthropic", "openai", "gemini", "baseline", "local"):
            raise ModelUnavailable(f"unknown provider {self.provider}")

    def ask(self, prompt, image_path, perturb="none", blind=False, task=None):
        if self.provider == "baseline":
            return self._baseline(task, image_path)
        img = None if blind else _img_bytes(image_path, perturb)
        if blind:
            prompt = "(No image is attached.)\n" + prompt
        if self.provider == "anthropic":
            content = []
            if img:
                content.append({"type": "image", "source": {"type": "base64", "media_type": img[1],
                                                             "data": base64.b64encode(img[0]).decode()}})
            content.append({"type": "text", "text": prompt})
            url = os.environ.get("ISOFACTORY_ANTHROPIC_URL", "https://api.anthropic.com") + "/v1/messages"
            r = _post(url, {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                      {"model": self.name, "max_tokens": self.max_tokens, "temperature": self.temperature,
                       "messages": [{"role": "user", "content": content}]})
            return "".join(b.get("text", "") for b in r.get("content", []))
        if self.provider == "openai":
            content = [{"type": "text", "text": prompt}]
            if img:
                content.append({"type": "image_url", "image_url": {
                    "url": f"data:{img[1]};base64,{base64.b64encode(img[0]).decode()}"}})
            url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1") + "/chat/completions"
            r = _post(url, {"authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      {"model": self.name, "temperature": self.temperature,
                       "messages": [{"role": "user", "content": content}]})
            return r["choices"][0]["message"]["content"]
        if self.provider == "local":
            return _local_vlm(self.name, prompt, None if blind else image_path, perturb, self.max_tokens)
        if self.provider == "gemini":
            parts = [{"text": prompt}]
            if img:
                parts.insert(0, {"inline_data": {"mime_type": img[1], "data": base64.b64encode(img[0]).decode()}})
            url = (os.environ.get("ISOFACTORY_GEMINI_URL", "https://generativelanguage.googleapis.com/v1beta")
                   + f"/models/{self.name}:generateContent")
            r = _post(url, {"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                      {"contents": [{"parts": parts}],
                       "generationConfig": {"temperature": self.temperature, "maxOutputTokens": self.max_tokens}})
            cands = r.get("candidates") or []
            if not cands or "content" not in cands[0]:
                raise RuntimeError(f"no candidate returned: {json.dumps(r)[:200]}")
            return "".join(p.get("text", "") for p in cands[0]["content"].get("parts", []))
        raise ModelUnavailable(self.spec)

    def _baseline(self, task, image_path):
        n = self.name
        if task["answer_format"] == "set":
            return json.dumps({"answer": []}) if n != "pixel-verifier" else \
                json.dumps({"answer": RasterPlant(image_path).answer_question(task["question"])})
        if n == "always-yes":
            return '{"answer": "yes"}'
        if n == "always-no":
            return '{"answer": "no"}'
        if n == "random":
            return json.dumps({"answer": self._rng.choice(["yes", "no"])})
        if n == "pixel-verifier":
            return json.dumps({"answer": RasterPlant(image_path).answer_question(task["question"])})
        raise ModelUnavailable(self.spec)


def cache_key(model_spec, mode, perturb, temperature, repeat, task, image_sha):
    s = json.dumps([model_spec, mode, perturb, temperature, repeat, task["prompt"], image_sha])
    return hashlib.sha256(s.encode()).hexdigest()


THINK_SUFFIX = {
    "yesno": "\nThink step by step: first read the tags and the state of every valve in the drawing, trace the pipes, then give your"
             " final answer as the LAST line, exactly: {\"answer\": \"yes\"} or {\"answer\": \"no\"}.",
    "set": "\nThink step by step: first read the tags and the state of every valve in the drawing, trace the pipes, then give your"
           " final answer as the LAST line, exactly a JSON object {\"answer\": [\"TAG\", ...]} (an empty list if none)."}


class TooManyErrors(Exception):
    pass


def run(tasks_path, model_spec, out_dir, blind=False, perturb="none", temperature=0.0, repeats=1,
        limit=None, families=None, rpm=0, max_consecutive_errors=8, think=False):
    from . import scoring
    base = os.path.dirname(os.path.abspath(tasks_path))
    tasks = [json.loads(l) for l in open(tasks_path)]
    if families:
        tasks = [t for t in tasks if t["family"] in families]
    if limit:
        tasks = tasks[:limit]
    model = Model(model_spec, temperature, max_tokens=8192 if think else 2048)
    os.makedirs(out_dir, exist_ok=True)
    cache_path = os.path.join(out_dir, "cache.jsonl")
    cache = {}
    if os.path.exists(cache_path):
        for l in open(cache_path):
            d = json.loads(l); cache[d["key"]] = d
    mode = ("blind" if blind else "image") + ("-think" if think else "")
    preds = []
    streak, last_call, aborted = 0, 0.0, None
    with open(cache_path, "a") as cf:
        for t in tasks:
            img_path = os.path.join(base, t["image"])
            if think:
                t = dict(t, prompt=t["prompt"].split("\nReply with JSON only")[0] + THINK_SUFFIX[t["answer_format"]])
            sha = hashlib.sha256(open(img_path, "rb").read()).hexdigest()
            for rep in range(repeats):
                k = cache_key(model_spec, mode, perturb, temperature, rep, t, sha)
                if k in cache:
                    reply, err, lat = cache[k]["reply"], cache[k]["error"], cache[k]["latency_s"]
                else:
                    if rpm and model.provider != "baseline":      # stay inside free-tier rate limits
                        wait = 60.0 / rpm - (time.time() - last_call)
                        if wait > 0:
                            time.sleep(wait)
                    t0 = last_call = time.time()
                    try:
                        reply, err = model.ask(t["prompt"], img_path, perturb, blind, t), None
                    except Exception as e:  # noqa: BLE001 - recorded, scored as wrong
                        reply, err = None, _redact(str(e))
                    lat = round(time.time() - t0, 3)
                    if err is None:                      # failed calls are NOT cached: a rerun retries them
                        cf.write(json.dumps({"key": k, "reply": reply, "error": err, "latency_s": lat}) + "\n")
                        cf.flush()
                        streak = 0
                    else:
                        streak += 1
                sc = scoring.score(t, reply)
                preds.append({"id": t["id"], "family": t["family"], "repeat": rep, "model": model_spec,
                              "mode": mode, "perturb": perturb, "temperature": temperature,
                              "gold": t["answer"], "reply": reply, "error": err, "latency_s": lat, **sc})
                if streak >= max_consecutive_errors:
                    aborted = f"{streak} consecutive API errors (last: {err}); stopped. Rerun to resume from cache."
                    break
            if aborted:
                break
    with open(os.path.join(out_dir, "predictions.jsonl"), "w") as f:
        for p in preds:
            f.write(json.dumps(p) + "\n")
    if aborted:
        raise TooManyErrors(aborted)
    return preds


def preflight(model_spec):
    """One tiny text request: proves the key works without running the benchmark. Never prints the key."""
    m = Model(model_spec)
    if m.provider == "baseline":
        return "baseline needs no key"
    import tempfile
    from PIL import Image
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        Image.new("RGB", (32, 32), "white").save(f.name)
        reply = m.ask('Reply with exactly {"answer": "yes"}', f.name)
    return f"ok: {reply.strip()[:80]}"

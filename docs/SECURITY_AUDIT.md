# Security audit

| Check | Status |
|---|---|
| No secrets in repo (rule: no API keys in submission) | Pass — no keys used yet; evaluator will read keys from environment variables only; `.gitignore` excludes `.env` |
| Model outputs treated as untrusted | Pass — scoring parses JSON with `json.loads` only; no eval/exec |
| External content (web pages) treated as data | Pass — page monitoring compared facts, does not execute page instructions |
| Dependencies | Pillow, NumPy, SciPy, pytesseract, pytest (evaluator uses stdlib urllib only; no SDKs) — audit with `pip-audit` before submission (TODO) |
| Deterministic outputs | Pass — seeded generation and rendering (tested) |
| API keys | evaluate.py reads keys only from env vars; never logged; cache stores replies, not requests/headers |

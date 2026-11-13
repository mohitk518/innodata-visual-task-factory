"""Strict, deterministic scoring of model replies. No LLM judge is involved."""
from __future__ import annotations

import json
import re


def parse_reply(text: str, fmt: str):
    """Return the parsed answer or None if the reply is unparseable (counted as wrong)."""
    if text is None:
        return None
    m = None
    for m in re.finditer(r"\{[^{}]*\"answer\"[^{}]*\}", text, flags=re.S):
        pass  # take the last JSON object mentioning "answer"
    if m is None:
        return None
    try:
        ans = json.loads(m.group(0))["answer"]
    except (json.JSONDecodeError, KeyError):
        return None
    if fmt == "yesno":
        if isinstance(ans, bool):
            return "yes" if ans else "no"
        if isinstance(ans, str) and ans.strip().lower() in ("yes", "no"):
            return ans.strip().lower()
        return None
    if fmt == "set":
        if isinstance(ans, str):
            ans = [] if ans.strip().upper() in ("", "NONE") else [ans]
        if not isinstance(ans, list) or not all(isinstance(x, str) for x in ans):
            return None
        return sorted({_norm_tag(x) for x in ans})
    raise ValueError(fmt)


def _norm_tag(t: str) -> str:
    return re.sub(r"\s+", "", t).upper().replace("_", "-")


def score(task: dict, reply_text: str) -> dict:
    fmt, gold = task["answer_format"], task["answer"]
    pred = parse_reply(reply_text, fmt)
    out = {"parsed": pred is not None, "pred": pred}
    if fmt == "yesno":
        out["correct"] = pred == gold
    else:
        g = sorted(_norm_tag(x) for x in gold)
        out["correct"] = pred == g
        if pred is None:
            out["jaccard"] = 0.0
        else:
            u = set(pred) | set(g)
            out["jaccard"] = 1.0 if not u else len(set(pred) & set(g)) / len(u)
    return out

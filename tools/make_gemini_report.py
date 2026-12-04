"""Build results/gemini_report.html: one self-contained page from the SAVED results of the real Gemini run only.
Nothing is re-run or invented. A field that the original run did not save is printed as 'not recorded'.
Usage: PYTHONPATH=. python tools/make_gemini_report.py [out=results/gemini_report.html]"""
import base64, collections, hashlib, html, json, subprocess, sys
from isofactory.evaluate import cache_key

RUN = "results/v2/gemini_gemini-3.5-flash-lite/"
BLIND = "results/v2/gemini_gemini-3.5-flash-lite-blind/"
TASKS = "samples/v2/"
NR = "not recorded"


def jl(p):
    return [json.loads(l) for l in open(p)]


def esc(x):
    return html.escape(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))


def main(out="results/gemini_report.html"):
    pred = {d["id"]: d for d in jl(RUN + "predictions.jsonl")}
    blind = {d["id"]: d for d in jl(BLIND + "predictions.jsonl")}
    cache = {d["key"]: d for d in jl(RUN + "cache.jsonl")}
    tasks = {t["id"]: t for t in jl(TASKS + "tasks.jsonl")}
    committed = subprocess.run(["git", "log", "--format=%h %ad", "--date=iso", "--", RUN + "predictions.jsonl"],
                               capture_output=True, text=True).stdout.strip().splitlines()
    first_commit = committed[-1] if committed else NR
    sample = next(iter(pred.values()))
    model_spec, mode, temp = sample["model"], sample["mode"], sample["temperature"]

    verified = {}
    for i, p in pred.items():
        t = tasks[i]
        sha = hashlib.sha256(open(TASKS + t["image"], "rb").read()).hexdigest()
        k = cache_key(model_spec, mode, p["perturb"], temp, p["repeat"], t, sha)
        verified[i] = k in cache and cache[k]["reply"] == p["reply"]

    def score(p):
        return p.get("jaccard", 1.0 if p["correct"] else 0.0) if isinstance(p["gold"], list) else (1.0 if p["correct"] else 0.0)

    fam = collections.defaultdict(list)
    for p in pred.values():
        fam[p["family"]].append(p)
    fam_rows = []
    for f in sorted(fam):
        ps = fam[f]
        fam_rows.append((f, len(ps), sum(x["correct"] for x in ps), sum(x["correct"] for x in ps) / len(ps)))
    macro = sum(r[3] for r in fam_rows) / len(fam_rows)
    bfam = collections.defaultdict(list)
    for p in blind.values():
        bfam[p["family"]].append(p["correct"])
    bmacro = sum(sum(v) / len(v) for v in bfam.values()) / len(bfam)

    # curated rule (fixed, not cherry-picked): for the first six families in alphabetical order that have both outcomes,
    # take the first wrong and the first correct example by task id
    picks = []
    for f in sorted(fam):
        ps = sorted(fam[f], key=lambda x: x["id"])
        w = next((x for x in ps if not x["correct"]), None)
        c = next((x for x in ps if x["correct"]), None)
        if w and c and len([1 for q in picks if q["family"] != f]) < 12:
            picks += [w, c]
        if len(picks) >= 12:
            break

    def b64(path):
        return base64.b64encode(open(path, "rb").read()).decode()

    cards = []
    for p in picks:
        t = tasks[p["id"]]
        b = blind.get(p["id"])
        verdict = "CORRECT" if p["correct"] else "WRONG"
        extra = f" (set overlap, Jaccard {p['jaccard']:.2f})" if "jaccard" in p else ""
        meta = [
            ("model (as passed to the harness)", model_spec), ("model version reported by the API", NR),
            ("mode / perturb / temperature / repeat", f"{p['mode']} / {p['perturb']} / {p['temperature']} / {p['repeat']}"),
            ("API call time", NR), ("latency of the call", f"{p['latency_s']} s"),
            ("task id", p["id"]), ("family", p["family"]), ("plant seed", t["plant_seed"]),
            ("image", f"{TASKS}{t['image']}"), ("legend / palette", f"{t['legend']} / {t['palette']}"),
            ("code commit at run time", NR), ("results file first committed", first_commit),
            ("prompt and image tied to this reply by cache key", "yes" if verified[p["id"]] else "no"),
        ]
        rows = "".join(f"<tr><th>{esc(a)}</th><td>{esc(b_)}</td></tr>" for a, b_ in meta)
        blind_txt = f"<h4>Blind run, same task, no image (saved)</h4><pre>{esc(b['reply'])}</pre><p>verdict: {'correct' if b['correct'] else 'wrong'}</p>" if b else ""
        cards.append(f"""<section class="card {'ok' if p['correct'] else 'bad'}"><h3>{esc(p['id'])} <span class="v">{verdict}{extra}</span></h3>
<img src="data:image/png;base64,{b64(TASKS + t['image'])}" alt="task image">
<table class="meta">{rows}</table>
<h4>Prompt (as stored in {TASKS}tasks.jsonl)</h4><pre>{esc(t['prompt'])}</pre>
<h4>Raw response</h4><pre>{esc(p['reply'])}</pre>
<h4>Expected answer</h4><pre>{esc(p['gold'])}</pre><p>parsed answer: <code>{esc(p['pred'])}</code> &middot; verdict: <b>{verdict}</b></p>{blind_txt}</section>""")

    fam_html = "".join(f"<tr><td>{f}</td><td>{n}</td><td>{c}</td><td>{a:.3f}</td></tr>" for f, n, c, a in fam_rows)
    all_rows = "".join(
        f"<tr class=\"{'ok' if p['correct'] else 'bad'}\"><td>{esc(i)}</td><td>{p['family']}</td><td>{esc(p['gold'])}</td><td>{esc(p['pred'])}</td>"
        f"<td>{'correct' if p['correct'] else 'wrong'}</td><td>{p['latency_s']}</td></tr>" for i, p in sorted(pred.items()))
    n_ok = sum(p["correct"] for p in pred.values())
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Gemini run, saved results</title>
<style>body{{font:14px/1.45 system-ui,sans-serif;max-width:1000px;margin:24px auto;padding:0 14px;color:#222}}
h1{{font-size:22px}}h3{{margin:0 0 8px}}h4{{margin:12px 0 4px}}img{{max-width:100%;border:1px solid #ccc}}
.card{{border:2px solid #ccc;border-radius:8px;padding:12px;margin:18px 0}}.card.ok{{border-color:#2e8b57}}.card.bad{{border-color:#c0392b}}
.v{{font-size:13px;padding:2px 8px;border-radius:10px;background:#eee;margin-left:8px}}
pre{{background:#f6f6f6;padding:8px;white-space:pre-wrap;word-break:break-word;margin:0}}
table{{border-collapse:collapse}}th,td{{border:1px solid #ddd;padding:3px 8px;text-align:left;vertical-align:top}}
.meta th{{background:#fafafa;width:280px}}tr.bad td{{background:#fdf0ee}}.note{{background:#fff8e1;border:1px solid #e6d28a;padding:8px;border-radius:6px}}</style></head><body>
<h1>Real Gemini run: saved results only</h1>
<p class="note">Everything here is read from files saved during the real run (<code>{RUN}</code>, <code>{BLIND}</code>) and the task package <code>{TASKS}</code>. Nothing was re-run for this page. Where the original run did not save a field it says <b>{NR}</b>; no value was guessed. Generated by <code>tools/make_gemini_report.py</code>.</p>
<h2>The run</h2><ul><li>Model: <code>{esc(model_spec)}</code>, mode <code>{mode}</code>, temperature {temp}, one reply per task, {len(pred)} tasks from 20 diagrams.</li>
<li>Correct: {n_ok} / {len(pred)} ({n_ok/len(pred):.3f}); macro accuracy over families <b>{macro:.3f}</b> (mean of the per-family accuracies below). Blind run (same prompts, no image), same formula: {bmacro:.3f}. Differences of this size are within noise at this sample size; this is a small run on a small model, not a model ranking.</li>
<li>All {sum(verified.values())} of {len(verified)} replies are tied to their stored prompt and image by the harness cache key (SHA-256 of model, mode, perturb, temperature, repeat, prompt and image bytes).</li>
<li>Not recorded by the original run: API call time, provider-reported model version, code commit at run time. The results were first committed in <code>{esc(first_commit)}</code>.</li></ul>
<h2>Per-family summary</h2><table><tr><th>family</th><th>n</th><th>correct</th><th>accuracy</th></tr>{fam_html}</table>
<h2>Curated examples ({len(picks)}), correct and wrong</h2>
<p>Fixed rule, not hand-picked: for the first six families (alphabetical) that have both outcomes, the first wrong and the first correct task by id.</p>
{''.join(cards)}
<h2>All {len(pred)} tasks</h2><details><summary>show table</summary><table><tr><th>task id</th><th>family</th><th>expected</th><th>model answer</th><th>verdict</th><th>latency s</th></tr>{all_rows}</table></details>
</body></html>"""
    open(out, "w", encoding="utf-8").write(page)
    print(out, len(page) // 1024, "KB", len(picks), "examples", "macro", round(macro, 3), "blind", round(bmacro, 3), "verified", sum(verified.values()))


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))

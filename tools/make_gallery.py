"""Single-file HTML gallery of a task set: twins side by side, legend-flip pairs, question + reference answer.
Usage: PYTHONPATH=. python tools/make_gallery.py samples/v2 gallery.html [max_pairs=3]"""
import base64, html, io, json, os, sys, collections
from PIL import Image
from isofactory import spec

def thumb(path, w=520):
    im = Image.open(path).convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def main(d, out, k=3):
    T = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
    pairs = collections.defaultdict(dict)
    for t in T:
        if "pair_id" in t["meta"]: pairs[(t["family"], t["meta"]["pair_id"])][t["meta"]["pair_role"]] = t
    sec = []
    for fam in ("pair_state", "pair_check", "pair_dbb", "pair_legend"):
        P = [v for (f, _), v in sorted(pairs.items()) if f == fam and len(v) == 2][:k]
        if not P: continue
        sec.append(f"<h2>{fam}</h2>")
        for v in P:
            cells = ""
            for role in ("base", "twin"):
                t = v[role]; leg = " (legend FLIPPED: hollow = CLOSED)" if t.get("legend") == "flipped" else ""
                cells += (f'<div><img src="{thumb(os.path.join(d, t["image"]))}"><p><b>{html.escape(t["question"])}</b></p>'
                          f'<p>reference answer: <b>{html.escape(str(t["answer"]))}</b>{leg}</p></div>')
            sec.append(f'<div class="row">{cells}</div>')
    page = f"""<!doctype html><meta charset=utf-8><title>IsoFactory gallery</title>
<style>body{{font-family:system-ui;max-width:1150px;margin:auto;padding:12px}}.row{{display:flex;gap:16px;margin:12px 0;border-bottom:1px solid #ddd}}.row>div{{flex:1}}img{{max-width:100%;border:1px solid #ccc}}</style>
<h1>IsoFactory: same question, one symbol changed, answer flips</h1>
<p>Synthetic P&amp;ID-style diagrams. Every reference answer is also re-derived from the pixels by an independent verifier.</p>
<details><summary>Legend shown to models</summary><p>{html.escape(spec.legend_text(False, True))}</p></details>{''.join(sec)}"""
    open(out, "w").write(page); print(out, os.path.getsize(out) // 1024, "KB")

main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)

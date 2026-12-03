"""Human validation kit: a self-contained HTML form (images embedded) where a person answers N sampled tasks by looking only
at the picture + legend, and a scorer that compares the human answers with the reference answers.
  make:  python tools/human_check.py make samples/v1/tasks.jsonl out.html [per_family=4] [seed=0]
  score: python tools/human_check.py score samples/v1/tasks.jsonl human_answers.json"""
import base64, json, os, random, sys, html
from isofactory.spec import LEGEND_TEXT
from isofactory.scoring import parse_reply

def sample(tasks, k, seed):
    rng = random.Random(seed); out = []
    for fam in sorted({t["family"] for t in tasks}):
        T = [t for t in tasks if t["family"] == fam]; rng.shuffle(T); out += sorted(T[:k], key=lambda t: t["id"])
    return out

def make(path, out, k=4, seed=0):
    tasks = [json.loads(l) for l in open(path)]; base = os.path.dirname(os.path.abspath(path)); S = sample(tasks, k, seed)
    cards = []
    for i, t in enumerate(S):
        b64 = base64.b64encode(open(os.path.join(base, t["image"]), "rb").read()).decode()
        if t["answer_format"] == "yesno":
            inp = f'<label><input type="radio" name="q{i}" value="yes"> yes</label> <label><input type="radio" name="q{i}" value="no"> no</label>'
        else:
            inp = f'<input type="text" name="q{i}" size="60" placeholder="comma-separated equipment tags, e.g. TK-12, P-3 (leave empty if none)">'
        cards.append(f'<section data-id="{html.escape(t["id"])}" data-fmt="{t["answer_format"]}" data-name="q{i}"><h3>Task {i+1}/{len(S)}</h3>'
                     f'<img src="data:image/png;base64,{b64}" style="max-width:100%;border:1px solid #ccc"><p><b>{html.escape(t["question"])}</b></p>{inp}</section>')
    page = f"""<!doctype html><meta charset=utf-8><title>IsoFactory human check</title>
<body style="font-family:sans-serif;max-width:1000px;margin:auto"><h2>IsoFactory human validation</h2>
<p>Answer each question using ONLY the picture and the legend below. Do not guess from the question. Take as long as you need.</p>
<p style="background:#f4f4f4;padding:10px">{html.escape(LEGEND_TEXT)}</p>{''.join(cards)}
<button onclick="exp()" style="font-size:18px;padding:10px">Download my answers</button>
<script>function exp(){{const o=[];document.querySelectorAll('section').forEach(s=>{{const n=s.dataset.name;let v;
if(s.dataset.fmt==='yesno'){{const c=s.querySelector('input:checked');v=c?c.value:null}}else{{v=s.querySelector('input').value.split(',').map(x=>x.trim()).filter(x=>x)}}
o.push({{id:s.dataset.id,answer:v}})}});const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(o,null,1)]));a.download='human_answers.json';a.click()}}</script>"""
    open(out, "w").write(page); print(f"{len(S)} tasks -> {out}")

def score(path, ans):
    T = {t["id"]: t for t in map(json.loads, open(path))}; H = json.load(open(ans)); res = {}
    for h in H:
        t = T[h["id"]]
        if h["answer"] is None: ok = False
        else: ok = (parse_reply(json.dumps({"answer": h["answer"]}), t["answer_format"]) == (t["answer"] if t["answer_format"] == "yesno" else sorted(x.upper().replace(" ", "") for x in t["answer"])))
        r = res.setdefault(t["family"], [0, 0]); r[0] += ok; r[1] += 1
    tot = [sum(v[0] for v in res.values()), sum(v[1] for v in res.values())]
    print(json.dumps({"human_vs_reference": {k: f"{a}/{b}" for k, (a, b) in res.items()}, "total": f"{tot[0]}/{tot[1]}"}, indent=1))

if __name__ == "__main__":
    c = sys.argv[1]
    make(sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:6])) if c == "make" else score(sys.argv[2], sys.argv[3])

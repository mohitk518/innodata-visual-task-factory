"""Text-only leakage check: can a classifier trained on QUESTION TEXT ALONE (tags reduced to their type prefix, no image)
predict the answer? If vision is required, grouped-CV accuracy should sit near the majority rate.
Usage: PYTHONPATH=. python tools/leakage_baseline.py samples/v1/tasks.jsonl"""
import json, re, sys, collections
import numpy as np

USE_META = True

def feats(t):
    q = t["question"]
    q = re.sub(r"\b(TK|P|C|E|R|D|F)-\d+\b", lambda m: m.group(1), q)       # equipment tag -> type
    q = re.sub(r"\b[A-Z]{1,3}V?-\d+\b", "VALVE", q)                         # valve tags
    toks = re.findall(r"[A-Za-z]+", q.lower())
    f = [t["family"]] + toks + [a + "_" + b for a, b in zip(toks, toks[1:])]
    m = t["meta"]
    if USE_META: f += [f"nv{m['n_valves']}", f"ne{m['n_equipment']}", f"nc{m['n_crossings']}"]   # even structure counts
    return [t["family"] + "|" + x for x in f]

def logreg(X, y, l2=1.0, it=300, lr=0.5):
    w = np.zeros(X.shape[1]); b = 0.0
    for _ in range(it):
        z = X @ w + b; p = 1 / (1 + np.exp(-z)); g = p - y
        w -= lr * (X.T @ g / len(y) + l2 * w / len(y)); b -= lr * g.mean()
    return w, b

def main(path, perms=20):
    global USE_META
    USE_META = "--no-meta" not in sys.argv
    tasks = [json.loads(l) for l in open(path)]
    out = {}
    rng = np.random.default_rng(0)
    for fam in sorted({t["family"] for t in tasks}):
        T = [t for t in tasks if t["family"] == fam]
        if T[0]["answer_format"] == "set":
            T = [dict(t, answer="nonempty" if t["answer"] else "empty") for t in T]
        labs = sorted({t["answer"] for t in T}); y = np.array([labs.index(t["answer"]) for t in T], float)
        vocab = {k: i for i, k in enumerate(sorted({k for t in T for k in feats(t)}))}
        X = np.zeros((len(T), len(vocab)))
        for i, t in enumerate(T):
            for k in feats(t): X[i, vocab[k]] = 1
        seeds = sorted({t["plant_seed"] for t in T}); folds = {s: i % 5 for i, s in enumerate(seeds)}
        fid = np.array([folds[t["plant_seed"]] for t in T])
        def cv(yy):
            c = 0
            for k in range(5):
                tr, te = fid != k, fid == k
                w, b = logreg(X[tr], yy[tr]); c += ((X[te] @ w + b > 0).astype(float) == yy[te]).sum()
            return c / len(T)
        acc = cv(y); null = sorted(cv(rng.permutation(y)) for _ in range(perms))
        maj = max(collections.Counter(y).values()) / len(y)
        out[fam] = {"n": len(T), "text_only_cv_acc": round(acc, 3), "majority": round(maj, 3),
                    "permutation_null_95th": round(null[int(.95 * perms) - 1], 3), "beats_null": bool(acc > null[int(.95 * perms) - 1])}
    print(json.dumps(out, indent=1)); return out

if __name__ == "__main__":
    main(sys.argv[1], *(int(x) for x in sys.argv[2:3]))

"""Verify an SLD task set with the independent pixel checker. Usage: PYTHONPATH=. python tools/ladder_verify.py DIR [workers]"""
import json, os, sys
from multiprocessing import Pool
from isofactory.verify_ladder import RasterLadder

def _one(a):
    base, t = a
    try:
        got = RasterLadder(os.path.join(base, t["image"]), t["legend"]).answer_question(t["question"])
    except Exception as e:
        got = f"ERR {e}"
    return t["id"], t["family"], got, t["answer"]

def main(d, w=2):
    tasks = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
    with Pool(w) as p:
        res = p.map(_one, [(d, t) for t in tasks], chunksize=4)
    bad = [r for r in res if r[2] != r[3]]
    from collections import Counter
    fam = Counter(r[1] for r in res); fbad = Counter(r[1] for r in bad)
    rep = {"n": len(res), "agree": len(res) - len(bad), "by_family": {f: [fam[f] - fbad[f], fam[f]] for f in fam},
           "disagreements": [list(map(str, b)) for b in bad[:30]]}
    json.dump(rep, open(os.path.join(d, "validation_report.json"), "w"), indent=1)
    print(rep["agree"], "/", rep["n"], rep["by_family"]); [print(" BAD", b) for b in bad[:10]]

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2)

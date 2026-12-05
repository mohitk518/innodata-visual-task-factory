"""Agreement of checker B (isofactory/verify_b.py) with the stored answers and with checker A.
Usage: PYTHONPATH=. python tools/checker_b_agree.py samples/v2 out.json [max_images] [workers]"""
import json, os, sys
from multiprocessing import Pool
from isofactory.verify_b import CheckerB
from isofactory.verify_raster import RasterPlant


def _img(args):
    base, image, palette, ts = args
    out = []
    try:
        b = None if os.environ.get("ONLY_A") else CheckerB(os.path.join(base, image), palette)
        a = RasterPlant(os.path.join(base, image), palette)
        warn = [] if b is None else b.warn[:3]
    except Exception as e:
        return [{"id": t["id"], "family": t["family"], "b": f"ERR {e}", "a": None, "gold": t["answer"], "warn": []} for t in ts]
    for t in ts:
        try: gb = None if b is None else b.answer_question(t["question"], t["legend"])
        except Exception as e: gb = f"ERR {e}"
        try: ga = a.answer_question(t["question"], t["legend"])
        except Exception as e: ga = f"ERR {e}"
        out.append({"id": t["id"], "family": t["family"], "b": gb, "a": ga, "gold": t["answer"], "warn": warn})
    return out


def same(x, y):
    """Set answers ("List every ...") are scored as sets, so order does not matter."""
    if isinstance(x, list) and isinstance(y, list):
        return sorted(x) == sorted(y)
    return x == y


def main(d, out, mx=10**9, w=2):
    tasks = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
    by = {}
    for t in tasks: by.setdefault((t["image"], t["palette"]), []).append(t)
    jobs = [(d, i, p, ts) for (i, p), ts in list(by.items())[:mx]]
    with Pool(w) as pool:
        rows = [r for part in pool.imap_unordered(_img, jobs) for r in part]
    json.dump(rows, open(out, "w"), indent=0)
    n = len(rows)
    print("tasks", n, "B==gold", sum(same(r["b"], r["gold"]) for r in rows), "A==gold", sum(same(r["a"], r["gold"]) for r in rows),
          "A==B", sum(same(r["a"], r["b"]) for r in rows))
    from collections import Counter
    bad = Counter(r["family"] for r in rows if not same(r["b"], r["gold"])); print("B disagreements by family", dict(bad))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(x) for x in sys.argv[3:5]))

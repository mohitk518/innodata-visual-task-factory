"""Re-run the independent pixel verifier over an existing task set (images + question text only) and rewrite the
verification block of validation_report.json. Usage: python tools/revalidate.py samples/v2"""
import json, sys, os, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from isofactory.verify_raster import RasterPlant
d = sys.argv[1]
tasks = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
from multiprocessing import Pool
def work(item):
    img, ts = item
    rp = RasterPlant(os.path.join(d, img), ts[0].get("palette", "classic")); out = []
    for t in ts:
        try:
            got = rp.answer_question(t["question"], t["legend"])
        except Exception as e:  # noqa: BLE001
            got = f"ERROR: {e}"
        out.append({"id": t["id"], "family": t["family"], "gold": t["answer"], "pixel_verifier": got,
                    "agree": got == t["answer"], "warnings": rp.warnings})
    return out
by = {}
for t in tasks:
    by.setdefault(t["image"], []).append(t)
with Pool(int(os.environ.get("JOBS", "4"))) as pool:
    checks = [c for r in pool.imap_unordered(work, by.items()) for c in r]
rep_path = os.path.join(d, "validation_report.json"); rep = json.load(open(rep_path))
fam = {}
for c in checks:
    a, n = fam.get(c["family"], (0, 0)); fam[c["family"]] = (a + c["agree"], n + 1)
ag = sum(c["agree"] for c in checks)
rep["verification"] = {"agree": ag, "total": len(checks), "rate": round(ag / len(checks), 4),
                       "by_family": {k: f"{a}/{n}" for k, (a, n) in fam.items()},
                       "disagreements": [c for c in checks if not c["agree"]]}
json.dump(rep, open(rep_path, "w"), indent=2, default=str)
print(ag, "/", len(checks), rep["verification"]["by_family"])

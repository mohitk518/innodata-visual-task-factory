"""Evidence-sufficiency under degradation: re-run the pixel verifier on perturbed images and compare to gold.
Usage: PYTHONPATH=. python tools/verifier_robustness.py samples/v1/tasks.jsonl 25"""
import io, json, os, sys, collections
from PIL import Image
from isofactory.verify_raster import RasterPlant

def perturb(img, kind):
    if kind == "none": return img
    if kind == "downscale50": return img.resize((img.width // 2, img.height // 2), Image.BILINEAR)
    if kind == "jpeg40":
        b = io.BytesIO(); img.save(b, "JPEG", quality=40); return Image.open(b).convert("RGB")

def main(path, k):
    tasks = [json.loads(l) for l in open(path)]; base = os.path.dirname(os.path.abspath(path))
    seeds = sorted({t["plant_seed"] for t in tasks})[:k]; T = [t for t in tasks if t["plant_seed"] in seeds]
    res = {}
    for kind in ("none", "jpeg40", "downscale50"):
        ok = collections.Counter(); n = collections.Counter(); cache = {}
        for t in T:
            if t["image"] not in cache:
                try: cache[t["image"]] = RasterPlant(perturb(Image.open(os.path.join(base, t["image"])).convert("RGB"), kind))
                except Exception as e: cache[t["image"]] = None
            rp = cache[t["image"]]; n[t["family"]] += 1
            try: a = rp.answer_question(t["question"]) if rp else None
            except Exception: a = None
            ok[t["family"]] += (sorted(a) == sorted(t["answer"]) if isinstance(t["answer"], list) and a is not None else a == t["answer"])
        res[kind] = {"agree": sum(ok.values()), "n": sum(n.values()), "by_family": {f: f"{ok[f]}/{n[f]}" for f in n}}
        print(kind, res[kind]["agree"], "/", res[kind]["n"], flush=True)
    json.dump(res, open("results/v1/verifier_robustness.json", "w"), indent=1)

main(sys.argv[1], int(sys.argv[2]))

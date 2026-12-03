"""Pixel verifier under scan-like degradations, robust=False (original) vs robust=True (deskew + median + palette snap).
Usage: PYTHONPATH=. python tools/verifier_robustness2.py samples/v2/tasks.jsonl 6 [out.json]"""
import io, json, os, sys, collections
import numpy as np
from PIL import Image, ImageFilter
from isofactory.verify_raster import RasterPlant

def perturb(img, kind):
    rng = np.random.default_rng(0)
    if kind == "none": return img
    if kind.startswith("gauss"):
        sg = float(kind[5:]); a = np.asarray(img).astype(float) + rng.normal(0, sg, (img.height, img.width, 1)) + rng.normal(0, sg / 2, (img.height, img.width, 3))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if kind == "blur1": return img.filter(ImageFilter.GaussianBlur(1.0))
    if kind.startswith("jpeg"):
        b = io.BytesIO(); img.save(b, "JPEG", quality=int(kind[4:])); return Image.open(b).convert("RGB")
    if kind.startswith("rot"):
        return img.rotate(float(kind[3:]), resample=Image.BICUBIC, fillcolor=tuple(int(x) for x in np.asarray(img)[0, 0]))
    if kind == "saltpepper":
        a = np.asarray(img).copy(); m = rng.random(a.shape[:2]); a[m < 0.01] = 0; a[m > 0.99] = 255; return Image.fromarray(a)
    if kind == "scan":      # rotate + noise + blur + jpeg together
        im = perturb(perturb(img, "rot1"), "gauss10").filter(ImageFilter.GaussianBlur(0.7)); b = io.BytesIO(); im.save(b, "JPEG", quality=75); return Image.open(b).convert("RGB")

KINDS = ["none", "gauss12", "gauss25", "blur1", "jpeg75", "jpeg40", "rot1", "rot2", "saltpepper", "scan"]

def _row(args):
    T, base, kind = args
    r = {}
    for robust in (False, True):
        ok = n = 0; cache = {}
        for t in T:
            if t["image"] not in cache:
                try: cache[t["image"]] = RasterPlant(perturb(Image.open(os.path.join(base, t["image"])).convert("RGB"), kind), t.get("palette", "classic"), robust=robust)
                except Exception: cache[t["image"]] = None
            rp = cache[t["image"]]; n += 1
            try: a = rp.answer_question(t["question"], t["legend"]) if rp else None
            except Exception: a = None
            ok += (a == t["answer"])
        r["robust" if robust else "plain"] = f"{ok}/{n}"
    return kind, r

def main(path, k, out=None):
    import multiprocessing as mp
    tasks = [json.loads(l) for l in open(path)]; base = os.path.dirname(os.path.abspath(path))
    seeds = sorted({t["plant_seed"] for t in tasks})[:k]; T = [t for t in tasks if t["plant_seed"] in seeds]
    res = {}
    with mp.Pool(2) as pool:
        for kind, r in pool.imap_unordered(_row, [(T, base, kd) for kd in KINDS[1:]]):
            res[kind] = r; print(kind, r, flush=True)
            if out: json.dump(res, open(out, "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), *(sys.argv[3:4]))

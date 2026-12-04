"""Pixel verifier under scan-like degradations, robust=False (original) vs robust=True (deskew + median + palette snap).
Usage: PYTHONPATH=. python tools/verifier_robustness2.py samples/v2/tasks.jsonl 6 [out.json]"""
import io, json, os, sys, collections
import numpy as np
from PIL import Image, ImageFilter
from isofactory.verify_raster import RasterPlant

def perturb(img, kind, seed=0):
    rng = np.random.default_rng(seed)
    if kind == "none": return img
    if kind.startswith("gauss"):
        sg = float(kind[5:]); a = np.asarray(img).astype(float) + rng.normal(0, sg, (img.height, img.width, 1)) + rng.normal(0, sg / 2, (img.height, img.width, 3))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if kind == "blur1": return img.filter(ImageFilter.GaussianBlur(1.0))
    if kind == "blur2": return img.filter(ImageFilter.GaussianBlur(1.5))
    if kind.startswith("jpeg"):
        b = io.BytesIO(); img.save(b, "JPEG", quality=int(kind[4:])); return Image.open(b).convert("RGB")
    if kind.startswith("rot"):
        return img.rotate(float(kind[3:]), resample=Image.BICUBIC, fillcolor=tuple(int(x) for x in np.asarray(img)[0, 0]))
    if kind == "saltpepper":
        a = np.asarray(img).copy(); m = rng.random(a.shape[:2]); a[m < 0.01] = 0; a[m > 0.99] = 255; return Image.fromarray(a)
    if kind == "scan":      # rotate + noise + blur + jpeg together
        im = perturb(perturb(img, "rot1", seed), "gauss10", seed).filter(ImageFilter.GaussianBlur(0.7)); b = io.BytesIO(); im.save(b, "JPEG", quality=75); return Image.open(b).convert("RGB")

KINDS = ["none", "blur1", "jpeg40", "rot1", "gauss25", "saltpepper", "scan"]
NOISY = {"gauss25", "saltpepper", "scan"}      # stochastic: repeated over noise seeds
SEEDS = (0, 1, 2)

def _row(args):
    T, base, kind, seed = args
    r = {}
    for robust in (False, True):
        ok = n = 0; cache = {}
        for t in T:
            if t["image"] not in cache:
                try: cache[t["image"]] = RasterPlant(perturb(Image.open(os.path.join(base, t["image"])).convert("RGB"), kind, seed), t.get("palette", "classic"), robust=robust)
                except Exception: cache[t["image"]] = None
            rp = cache[t["image"]]; n += 1
            try: a = rp.answer_question(t["question"], t["legend"]) if rp else None
            except Exception: a = None
            ok += (a == t["answer"])
        r["robust" if robust else "plain"] = [ok, n]
    return kind, seed, r

def main(path, ntasks, out=None):
    import multiprocessing as mp
    tasks = [json.loads(l) for l in open(path)]; base = os.path.dirname(os.path.abspath(path))
    T, seen = [], []
    for t in tasks:                                   # whole plants until >= ntasks tasks
        if t["plant_seed"] not in seen and len(T) >= ntasks: break
        if t["plant_seed"] not in seen: seen.append(t["plant_seed"])
        T.append(t)
    kinds = os.environ.get('ROB_KINDS', ','.join(KINDS)).split(',')
    jobs = [(T, base, k, sd) for k in kinds for sd in (SEEDS if k in NOISY else (0,))]
    res = {}
    with mp.Pool(2) as pool:
        for kind, seed, r in pool.imap_unordered(_row, jobs):
            res.setdefault(kind, {})[seed] = r; print(kind, seed, r, flush=True)
            if out: json.dump({"tasks": len(T), "plants": len(seen), "rows": res}, open(out, "w"), indent=1)

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), *(sys.argv[3:4]))

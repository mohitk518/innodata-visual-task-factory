"""Mutation test for the SLD pixel checker: edit the PNG, predict the new answers from the *semantic* edit with the solver,
and require the independent checker to agree. Three edits: repaint (flip one device's fill), cut (erase a wire stretch ->
that connection is deleted), short (paint over a device -> the device becomes plain wire).
Usage: PYTHONPATH=. python tools/sld_mutation.py DIR out.json [plants=20] [workers=2]"""
import json, os, random, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from isofactory import sld
from isofactory.verify_sld import RasterSLD

BASE_FAM = ("energized", "whatif", "isolated", "safe", "cutset")


def _edge_of(plant, tag):
    for e in plant["edges"]:
        if any(d["tag"] == tag for d in e["devs"]):
            return e


def _mutate(plant, img, kind, rng):
    a = np.asarray(img).copy()
    p = json.loads(json.dumps(plant))
    if kind == "repaint":
        e = rng.choice(plant["edges"]); i = rng.randrange(len(e["devs"]))
        x, y = sld._positions(e)[i]; dv = e["devs"][i]
        col = sld.KIND_COLOR[dv["kind"]]; h = sld.DEV // 2
        filled = dv["closed"]
        a[y - h + 3:y + h - 2, x - h + 3:x + h - 2] = (255, 255, 255) if filled else col
        pe = next(q for q in p["edges"] if q["devs"] and q["devs"][0]["tag"] == e["devs"][0]["tag"])
        pe["devs"][i]["closed"] = not dv["closed"]
        return Image.fromarray(a), p, {"removed": set()}
    if kind == "short":
        e = rng.choice(plant["edges"]); i = rng.randrange(len(e["devs"]))
        x, y = sld._positions(e)[i]; h = sld.DEV // 2
        a[y - h - 1:y + h + 2, x - h - 1:x + h + 2] = (0, 0, 0)
        a[y - h - 1:y + h + 2, x - 1:x + 2] = (0, 0, 0)
        # also remove the device's grey tag text (only grey text pixels, never conductors) so a shorted device cannot be named
        x0, x1 = (x - h - 80, x - h - 3) if e.get("tag_left") else (x + h + 3, x + h + 80)
        reg = a[y - 9:y + 9, x0:x1]
        grey = (reg.max(-1) - reg.min(-1) < 40) & (reg.min(-1) > 70)
        reg[grey] = 255
        pe = next(q for q in p["edges"] if q["devs"] and q["devs"][0]["tag"] == e["devs"][0]["tag"])
        gone = pe["devs"].pop(i)["tag"]
        return Image.fromarray(a), p, {"removed": {gone}}
    if kind == "cut":
        e = rng.choice(plant["edges"]); g = e["geom"]; h = sld.DEV // 2
        pos = sld._positions(e)
        if g["o"] == "poly":      # the ring: cut only on the straight run that carries the devices
            (qx0, qy0), (qx1, qy1) = g["pts"][g["dev_on"]], g["pts"][g["dev_on"] + 1]
            g = {"o": "v", "x": qx0, "y0": min(qy0, qy1), "y1": max(qy0, qy1)}
        if g["o"] == "v":
            anchors = [g["y0"]] + [v for _, v in pos for v in (v - h, v + h)] + [g["y1"]]
        else:
            anchors = [g["x0"]] + [v for v, _ in pos for v in (v - h, v + h)] + [g["x1"]]
        gaps = [(anchors[k], anchors[k + 1]) for k in range(0, len(anchors), 2)]
        gaps = [(s, t) for s, t in gaps if t - s >= 16]
        s, t = rng.choice(gaps); m = (s + t) // 2
        if g["o"] == "v":
            a[m - 3:m + 4, g["x"] - 4:g["x"] + 5] = 255
        else:
            a[g["y"] - 4:g["y"] + 5, m - 3:m + 4] = 255
        pe = next(q for q in p["edges"] if q["a"] == e["a"] and q["b"] == e["b"] and q["geom"] == e["geom"])
        p["edges"].remove(pe)
        return Image.fromarray(a), p, {"removed": {d["tag"] for d in pe["devs"]}}


def _work(args):
    d, seed, kinds, k = args
    plant = json.load(open(os.path.join(d, "plants", f"sld_{seed:05d}.json")))
    tasks = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
    tasks = [t for t in tasks if t["plant_seed"] == seed and t["family"] in BASE_FAM]
    img = Image.open(os.path.join(d, tasks[0]["image"])).convert("RGB")
    rng = random.Random(seed * 31 + k)
    out = []
    def changed(mp, info):
        n = 0
        for t in tasks:
            if t["meta"]["dev"] in info["removed"] or t["meta"]["load"] not in {l["tag"] for l in mp["loads"]}:
                continue
            exp = sld.answer(mp, t["family"], t["meta"]["load"], t["meta"]["dev"])
            n += exp is not None and exp != t["answer"]
        return n
    for kind in kinds:
        if k == 0:      # targeted: of 16 random edits keep the one that changes the most answers (non-vacuity)
            cands = [_mutate(plant, img, kind, random.Random(rng.random())) for _ in range(16)]
            mimg, mp, info = max(cands, key=lambda c: changed(c[1], c[2]))
        else:           # untargeted: one random edit
            mimg, mp, info = _mutate(plant, img, kind, rng)
        r = RasterSLD(mimg, "standard")
        for t in tasks:
            load = t["meta"]["load"]; dev = t["meta"]["dev"]
            if dev in info["removed"]:
                continue
            exp = sld.answer(mp, t["family"], load, dev) if load in {l["tag"] for l in mp["loads"]} else None
            if exp is None:
                continue
            try:
                got = r.answer_question(t["question"])
            except Exception as ex:
                got = f"ERR {ex}"
            out.append({"kind": kind, "family": t["family"], "ok": got == exp, "changed": exp != t["answer"], "seed": seed, "id": t["id"], "exp": exp, "got": got, "removed": sorted(info["removed"])})
    return out


def main(d, out, nplants=20, workers=2):
    seeds = sorted({json.loads(l)["plant_seed"] for l in open(os.path.join(d, "tasks.jsonl"))})[:nplants]
    kinds = ["repaint", "cut", "short"]
    jobs = [(d, s, kinds, k) for s in seeds for k in range(2)]
    with Pool(workers) as p:
        rows = [r for part in p.map(_work, jobs) for r in part]
    rep = {"plants": len(seeds), "mutated_images": len(jobs) * len(kinds), "checks": len(rows)}
    for kind in kinds + ["all"]:
        sub = [r for r in rows if kind == "all" or r["kind"] == kind]
        ch = [r for r in sub if r["changed"]]
        rep[kind] = {"checks": len(sub), "agree": sum(r["ok"] for r in sub),
                     "changed_answer": len(ch), "changed_and_agree": sum(r["ok"] for r in ch)}
    rep["failures"] = [r for r in rows if not r["ok"]]
    json.dump(rep, open(out, "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(x) for x in sys.argv[3:5]))

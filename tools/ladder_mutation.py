"""Mutation test for the ladder pixel checker: edit the PNG, predict the new answers from the *semantic* edit with the plant
solver, and require the independent checker to agree. Edits:
  repaint  all squares of one input change colour (that input is switched)
  slash    one contact's slash is erased (NC -> NO) or drawn (NO -> NC)
  short    a wire is painted across one contact (it always conducts)
  cut      the wire in front of a coil, or behind it, is erased (that coil can no longer be energized)
Usage: PYTHONPATH=. python tools/ladder_mutation.py DIR out.json [plants=12] [workers=2]"""
import json, os, random, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from isofactory import ladder
from isofactory.verify_ladder import RasterLadder

WHITE = (255, 255, 255)


def _mutate(plant, img, kind, rng):
    a = np.asarray(img).copy()
    lay = ladder.layout(plant)
    cons, coils = lay["contacts"], lay["coils"]
    if kind == "repaint":
        t = rng.choice(sorted(plant["inputs"]))
        for c in cons:
            if c["ref"] == t:
                x, y = c["cx"], c["cy"]
                a[y - 33:y - 22, x - 5:x + 6] = ladder.RED if plant["inputs"][t] else ladder.GREEN
        return Image.fromarray(a), ladder.with_input(plant, t, not plant["inputs"][t]), {}
    if kind == "slash":
        c = rng.choice(cons); x, y = c["cx"], c["cy"]
        if c["nc"]:
            a[y - 12:y + 13, x - 6:x + 7] = WHITE
        else:
            im = Image.fromarray(a); from PIL import ImageDraw
            ImageDraw.Draw(im).line([(x - 12, y + 12), (x + 12, y - 12)], fill=ladder.BLUE, width=2); a = np.asarray(im).copy()
        return Image.fromarray(a), plant, {"slash": {c["id"]}}
    if kind == "short":
        c = rng.choice(cons); x, y = c["cx"], c["cy"]
        a[y - 1:y + 2, x - 12:x + 13] = (0, 0, 0)
        return Image.fromarray(a), plant, {"short": {c["id"]}}
    if kind == "cut":
        cl = rng.choice(coils); y = cl["cy"]
        if rng.random() < 0.5:
            a[y - 3:y + 4, 767:773] = WHITE
        else:
            a[y - 3:y + 4, 818:829] = WHITE
        return Image.fromarray(a), plant, {"cut": {cl["tag"]}}


def _questions(plant, rng):
    qs = []
    inputs = sorted(plant["inputs"])
    for r in plant["rungs"]:
        c = r["coil"]
        qs.append(("energized", c, None))
        qs.append(("flipset", c, None))
        qs.append(("whatif", c, rng.choice(inputs)))
    return qs


def _one(a):
    base, seed, kind, k = a
    plant = json.load(open(os.path.join(base, "plants", f"lad_{seed:05d}.json")))
    rng = random.Random(seed * 31 + k * 7 + ("repaint", "slash", "short", "cut").index(kind))
    img = Image.open(os.path.join(base, "images", f"lad_{seed:05d}.png")).convert("RGB")
    mimg, mplant, mut = _mutate(plant, img, kind, rng)
    chk = RasterLadder(mimg, "standard")
    rows = []
    for fam, coil, inp in _questions(plant, rng):
        q = ladder.TEMPLATES[fam].format(coil=coil, inp=inp)
        exp = ladder.answer(mplant, fam, coil, inp, mut=mut)
        orig = ladder.answer(plant, fam, coil, inp)
        try:
            got = chk.answer_question(q)
        except Exception as e:
            got = f"ERR {e}"
        rows.append({"kind": kind, "family": fam, "ok": got == exp, "changed": exp != orig, "seed": seed, "coil": coil, "exp": exp, "got": got})
    return rows


def main(d, out, n_plants=12, w=2):
    tasks = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
    seeds = sorted({t["plant_seed"] for t in tasks})[:n_plants]
    jobs = [(d, s, kind, k) for s in seeds for kind in ("repaint", "slash", "short", "cut") for k in range(3)]
    with Pool(w) as p:
        rows = [r for part in p.imap_unordered(_one, jobs) for r in part]
    summ = {"plants": len(seeds), "mutated_images": len(jobs), "checks": len(rows)}
    for kind in ("repaint", "slash", "short", "cut", "all"):
        sel = [r for r in rows if kind == "all" or r["kind"] == kind]
        summ[kind] = {"checks": len(sel), "agree": sum(r["ok"] for r in sel), "changed_answer": sum(r["changed"] for r in sel),
                      "changed_and_agree": sum(r["ok"] and r["changed"] for r in sel)}
    summ["failures"] = [r for r in rows if not r["ok"]][:40]
    json.dump(summ, open(out, "w"), indent=1)
    print({k: v for k, v in summ.items() if k != "failures"})
    for r in summ["failures"][:10]:
        print(" FAIL", r)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12, int(sys.argv[4]) if len(sys.argv) > 4 else 2)

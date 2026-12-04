"""Third domain: relay ladder logic. Same factory idea, a different kind of reasoning: Boolean evaluation of contact networks.

Drawing: two power rails; each rung is a horizontal conductor with contacts and ends in a coil (circle, named Yn).
Contacts are pairs of blue bars. A diagonal slash marks the contact type; WHICH type it is comes from the legend
(standard: slash = normally closed; flipped legend: slash = normally open; the image is identical, the answers differ).
A small square above a contact shows its input (green = ON, red = OFF); a contact named like a coil has no square and
follows that coil's state from a rung above. Series contacts are AND, branches that split and rejoin are OR.
A coil is energized when a path of conducting contacts links the left rail to it.
Everything is deterministic from the seed. The independent checker is verify_ladder.py (pixels + question text only).
"""
from __future__ import annotations

import json
import os
import random
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

from . import spec

W, H = 900, 545
BLACK, BLUE, ORANGE, GREEN, RED, GREY = (0, 0, 0), (0, 70, 200), (230, 120, 0), (0, 160, 60), (200, 0, 0), (110, 110, 110)
RAIL_L, RAIL_R, X0, X1 = 60, 840, 64, 772
COIL_X, COIL_R = 790, 16
Y0, PITCH, BR = 55, 130, 64

LEGEND = {"standard": "a contact drawn with a diagonal slash is normally closed (it conducts when its input is OFF); a plain contact is normally open (it conducts when its input is ON)",
          "flipped": "a contact drawn with a diagonal slash is normally open (it conducts when its input is ON); a plain contact is normally closed (it conducts when its input is OFF)"}
CONVENTIONS = ("Drawing conventions (relay ladder logic): the two vertical black bars are the power rails; each horizontal line between them is a rung "
               "that ends in a coil (an orange circle named Yn). A contact is a pair of blue bars; {legend}. A small square above a contact shows its input: "
               "green = ON, red = OFF. A contact named like a coil (Yn) has no square: its input is that coil's state (energized or not) from a rung above. "
               "Contacts in a row are in series (all must conduct); branches that split and rejoin are alternatives (one is enough). "
               "A coil is energized when a path of conducting contacts links the left rail to it.")
TEMPLATES = {
    "energized": "With every input as shown, is coil {coil} energized?",
    "whatif": "Suppose input {inp} is switched to the opposite state and every other input stays as shown. Is coil {coil} energized?",
    "flipset": "List every input that, if it alone were switched to the opposite state, would change whether coil {coil} is energized.",
}
FORMAT = {"energized": "yesno", "whatif": "yesno", "flipset": "set"}
ANSWER_INSTRUCTIONS = {
    "yesno": 'Reply with JSON only: {"answer": "yes"} or {"answer": "no"}.',
    "set": 'Reply with JSON only: {"answer": ["TAG", ...]} (use [] if there are none).',
}


# ---------------------------------------------------------------- plant
def _contact(rng, cid, inputs, coils, used):
    pool = [t for t in inputs if t not in used]
    cpool = [t for t in coils if t not in used]
    if cpool and rng.random() < 0.2:
        ref = rng.choice(cpool)
    else:
        ref = rng.choice(pool or inputs)
    used.add(ref)
    return {"id": cid, "ref": ref, "nc": rng.random() < 0.4}


def generate(seed: int) -> dict:
    for attempt in range(60):
        rng = random.Random(seed * 104729 + 7 + attempt * 1000003)
        n_in = rng.randint(4, 6)
        inputs = {f"X{n}": rng.random() < 0.5 for n in rng.sample(range(1, 31), n_in)}
        coil_tags = [f"Y{n}" for n in rng.sample(range(1, 31), rng.randint(3, 4))]
        rungs, cid, done = [], 0, []
        for r, ct in enumerate(coil_tags):
            elems = []
            for _ in range(rng.randint(2, 3)):
                if rng.random() < 0.4:
                    used = set()
                    cs = []
                    for _ in range(2):
                        cs.append(_contact(rng, f"c{cid}", list(inputs), done, used)); cid += 1
                    elems.append({"par": cs})
                else:
                    elems.append({"c": _contact(rng, f"c{cid}", list(inputs), done, set())}); cid += 1
            rungs.append({"coil": ct, "elems": elems})
            done.append(ct)
        used = {c["ref"] for rg in rungs for e in rg["elems"] for c in (e["par"] if "par" in e else [e["c"]])}
        inputs = {t: v for t, v in inputs.items() if t in used}      # an input nobody can see is not part of the task
        plant = {"seed": seed, "inputs": inputs, "rungs": rungs}
        ev = evaluate(plant)
        if 0 < sum(ev.values()) < len(ev):
            return plant
    return plant


def contacts(plant):
    out = []
    for r, rung in enumerate(plant["rungs"]):
        for e in rung["elems"]:
            out += e["par"] if "par" in e else [e["c"]]
    return out


def evaluate(plant, flipped=False, override=None, mut=None):
    """coil -> energized. override: {input: bool} replaces input states. mut: {"short": {contact ids that always conduct},
    "cut": {coil tags forced off}, "slash": {contact ids whose slash is toggled}}."""
    mut = mut or {}
    inputs = dict(plant["inputs"]); inputs.update(override or {})
    coil = {}
    for rung in plant["rungs"]:
        def conducts(c):
            if c["id"] in mut.get("short", ()):
                return True
            nc = c["nc"] ^ (c["id"] in mut.get("slash", ())) ^ flipped
            st = inputs[c["ref"]] if c["ref"] in inputs else coil.get(c["ref"], False)
            return st != nc
        ok = True
        for e in rung["elems"]:
            ok = ok and (any(conducts(c) for c in e["par"]) if "par" in e else conducts(e["c"]))
        coil[rung["coil"]] = bool(ok) and rung["coil"] not in mut.get("cut", ())
    return coil


def flipset(plant, coil, flipped=False, mut=None):
    base = evaluate(plant, flipped, None, mut)[coil]
    return sorted(t for t, v in plant["inputs"].items() if evaluate(plant, flipped, {t: not v}, mut)[coil] != base)


def answer(plant, family, coil, inp=None, flipped=False, mut=None):
    if family == "energized":
        return "yes" if evaluate(plant, flipped, None, mut)[coil] else "no"
    if family == "whatif":
        return "yes" if evaluate(plant, flipped, {inp: not plant["inputs"][inp]}, mut)[coil] else "no"
    return flipset(plant, coil, flipped, mut)


def with_input(plant, tag, val):
    p = json.loads(json.dumps(plant)); p["inputs"][tag] = val
    return p


# ---------------------------------------------------------------- layout and drawing
def layout(plant):
    """Pixel geometry: contacts (centre, branch), coils, wires. Shared by render and the mutation tool (not by the checker)."""
    cons, coils, wires, dots = [], [], [], []
    for r, rung in enumerate(plant["rungs"]):
        y = Y0 + r * PITCH
        k = len(rung["elems"]); sw = (X1 - X0) / k
        wires.append((X0, y, X1 + 2, y))
        for i, e in enumerate(rung["elems"]):
            cx = int(X0 + sw * (i + 0.5))
            if "par" in e:
                xl, xr = int(X0 + sw * i + 12), int(X0 + sw * (i + 1) - 12)
                wires += [(xl, y, xl, y + BR), (xr, y, xr, y + BR), (xl, y + BR, xr, y + BR)]
                dots += [(xl, y), (xr, y)]
                cons.append({**e["par"][0], "cx": cx, "cy": y, "rung": r})
                cons.append({**e["par"][1], "cx": cx, "cy": y + BR, "rung": r})
            else:
                cons.append({**e["c"], "cx": cx, "cy": y, "rung": r})
        wires.append((COIL_X + COIL_R + 1, y, RAIL_R, y))
        coils.append({"tag": rung["coil"], "cx": COIL_X, "cy": y, "rung": r})
    return {"contacts": cons, "coils": coils, "wires": wires, "dots": dots}


def render(plant, path, legend="standard"):
    """legend='flipped' draws the NO/NC slash the other way round, so a complemented plant gives the very same pixels."""
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(spec.FONTS[0], 13)
    fs = ImageFont.truetype(spec.FONTS[0], 12)
    d.line([(RAIL_L, 30), (RAIL_L, H - 25)], fill=BLACK, width=6)
    d.line([(RAIL_R, 30), (RAIL_R, H - 25)], fill=BLACK, width=6)
    lay = layout(plant)
    for x0, y0, x1, y1 in lay["wires"]:
        d.line([(x0, y0), (x1, y1)], fill=BLACK, width=3)
    for x, y in lay["dots"]:
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=BLACK)
    for c in lay["contacts"]:
        cx, cy = c["cx"], c["cy"]
        d.rectangle([cx - 8, cy - 3, cx + 8, cy + 3], fill=(255, 255, 255))
        d.rectangle([cx - 10, cy - 13, cx - 8, cy + 13], fill=BLUE)
        d.rectangle([cx + 8, cy - 13, cx + 10, cy + 13], fill=BLUE)
        slash = c["nc"] if legend == "standard" else not c["nc"]
        if slash:
            d.line([(cx - 12, cy + 12), (cx + 12, cy - 12)], fill=BLUE, width=2)
        d.text((cx - d.textlength(c["ref"], font=fs) / 2, cy + 16), c["ref"], fill=GREY, font=fs)
        if c["ref"] in plant["inputs"]:
            col = GREEN if plant["inputs"][c["ref"]] else RED
            d.rectangle([cx - 5, cy - 33, cx + 5, cy - 23], fill=col)
    for cl in lay["coils"]:
        d.ellipse([cl["cx"] - COIL_R, cl["cy"] - COIL_R, cl["cx"] + COIL_R, cl["cy"] + COIL_R], outline=ORANGE, width=3, fill=(255, 255, 255))
        d.text((cl["cx"] - d.textlength(cl["tag"], font=fs) / 2, cl["cy"] + COIL_R + 5), cl["tag"], fill=GREY, font=fs)
    img.save(path)
    return img


# ---------------------------------------------------------------- tasks
def _prompt(question, fmt, legend):
    return CONVENTIONS.format(legend=LEGEND[legend]) + "\n\n" + question + "\n" + ANSWER_INSTRUCTIONS[fmt]


def _task(plant, image, family, coil, inp, legend, ans):
    q = TEMPLATES[family].format(coil=coil, inp=inp)
    fmt = FORMAT[family]
    return {"family": family, "image": image, "question": q, "answer_format": fmt, "answer": ans,
            "plant_seed": plant["seed"], "domain": "ladder", "legend": legend, "palette": "classic",
            "meta": {"coil": coil, "inp": inp, "n_rungs": len(plant["rungs"]), "n_inputs": len(plant["inputs"]),
                     "n_contacts": len(contacts(plant))},
            "prompt": _prompt(q, fmt, legend)}


def make_tasks(plant, rng, image, bal: Counter):
    out = []
    coils = [r["coil"] for r in plant["rungs"]]
    for fam, reps in (("energized", 2), ("whatif", 2), ("flipset", 1)):
        for _ in range(reps):
            cands = []
            for c in coils:
                if fam == "whatif":
                    cands += [(c, t, answer(plant, fam, c, t)) for t in plant["inputs"]]
                else:
                    cands.append((c, None, answer(plant, fam, c)))
            key = lambda a: "empty" if a == [] else ("nonempty" if isinstance(a, list) else a)
            classes = sorted({key(c[2]) for c in cands}, key=lambda c: (bal[(fam, c)], c))
            pool = [c for c in cands if key(c[2]) == classes[0]]
            c, t, a = rng.choice(pool)
            bal[(fam, classes[0])] += 1
            out.append(_task(plant, image, fam, c, t, "standard", a))
    return out


def twins(plant, rng):
    res = []
    coils = [r["coil"] for r in plant["rungs"]]
    cands = []
    for t, v in plant["inputs"].items():
        tp = with_input(plant, t, not v)
        for c in coils:
            if evaluate(plant)[c] != evaluate(tp)[c]:
                cands.append((t, c, tp))
    if cands:
        t, c, tp = rng.choice(cands)
        res.append(("pair_state", tp, "standard", c, t))
    lc = [c for c in coils if evaluate(plant)[c] != evaluate(plant, True)[c]]
    if lc:
        res.append(("pair_legend", plant, "flipped", rng.choice(lc), None))
    return res


def build(out_dir, n_plants, seed0=0):
    os.makedirs(os.path.join(out_dir, "images"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "plants"), exist_ok=True)
    tasks, bal = [], Counter()
    for k in range(n_plants):
        seed = seed0 + k
        plant = generate(seed)
        rng = random.Random(seed)
        rel = f"images/lad_{seed:05d}.png"
        render(plant, os.path.join(out_dir, rel))
        json.dump(plant, open(os.path.join(out_dir, "plants", f"lad_{seed:05d}.json"), "w"))
        tasks += make_tasks(plant, rng, rel, bal)
        for kind, tp, legend, c, t in twins(plant, rng):
            twin_rel = rel if kind == "pair_legend" else f"images/lad_{seed:05d}_{kind}.png"
            if kind == "pair_state":
                render(tp, os.path.join(out_dir, twin_rel))
            for p_, r_, role, lg in ((plant, rel, "base", "standard"), (tp, twin_rel, "twin", legend)):
                a = answer(p_, "energized", c, flipped=(lg == "flipped"))
                tk = _task(p_, r_, "energized", c, None, lg, a)
                tk["family"] = kind
                tk["meta"].update({"pair_id": f"{seed:05d}-{kind}", "pair_role": role, "changed_input": t})
                tasks.append(tk)
    for i, t in enumerate(tasks):
        t["id"] = f"lad-{t['plant_seed']:05d}-{i:04d}-{t['family']}"
    with open(os.path.join(out_dir, "tasks.jsonl"), "w") as f:
        for t in tasks:
            f.write(json.dumps(t) + "\n")
    return tasks

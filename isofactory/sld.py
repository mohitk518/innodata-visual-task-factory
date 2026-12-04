"""Second domain: electrical single-line diagrams (SLD) with LOTO-style isolation questions.

Same factory idea as the P&ID domain, different symbols and semantics:
  * sources (circles) feed busbars (thick bars) through chains of breakers / isolators; loads hang off the buses;
    an optional tie joins two buses; one load may be dual-fed. Each load has an earth switch.
  * Energised: a path of CLOSED devices exists from some source (current flows both ways through a device).
  * Positively isolated: every source->load connection has an OPEN ISOLATOR. Breakers do NOT count (the analogue of
    check valves in the P&ID domain): an open breaker is not a visible isolation point.
  * Legend-flip twins: the very same image under the opposite legend ("hollow = CLOSED") has different answers.
Everything here is deterministic from the seed. The independent checker is verify_sld.py (pixels + question text only).
"""
from __future__ import annotations

import json
import os
import random
import re
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

from . import spec

W, H = 900, 545
BLACK, BLUE, ORANGE, GREEN, GREY = (0, 0, 0), (0, 70, 200), (230, 120, 0), (0, 140, 60), (110, 110, 110)
KIND_COLOR = {"breaker": BLUE, "isolator": ORANGE, "earth": GREEN}
DEV = 18          # device square size
BUS_Y, SRC_Y, LOAD_Y0, LOAD_Y1 = 250, 55, 396, 440

LEGEND = {"standard": "solid fill = CLOSED, hollow (white inside) = OPEN",
          "flipped": "hollow (white inside) = CLOSED, solid fill = OPEN"}
CONVENTIONS = ("Drawing conventions (electrical single-line diagram): black lines are conductors; a thick black bar is a busbar; "
               "circles at the top are sources (generators or grid infeeds); black rectangles are loads. Blue squares are circuit "
               "breakers, orange squares are isolators (disconnectors), green squares are earth switches. For all of these: {legend}. "
               "Small grey text beside a device is its tag. A closed device conducts in both directions; an open device blocks. "
               "An earth switch ties the load side to ground.")
TEMPLATES = {
    "energized": "With every device in the position shown, is {load} energized (is there at least one path of closed devices from a source to it)?",
    "whatif": "Suppose device {dev} is opened and every other device stays as shown. Is {load} still energized?",
    "isolated": "For maintenance, is {load} positively isolated from every source, i.e. does every connection from a source to it contain at least one open isolator? Open breakers do not count as isolation.",
    "cutset": "{load} must be isolated for maintenance. Open breakers do not count as isolation. List every currently closed isolator that, if it alone were opened, would leave {load} positively isolated.",
    "safe": "Is it safe to start work on {load}? That requires it to be positively isolated from every source (open breakers do not count) AND its earth switch to be closed.",
}
FORMAT = {"energized": "yesno", "whatif": "yesno", "isolated": "yesno", "cutset": "set", "safe": "yesno"}
ANSWER_INSTRUCTIONS = {
    "yesno": 'Reply with JSON only: {"answer": "yes"} or {"answer": "no"}.',
    "set": 'Reply with JSON only: {"answer": ["TAG", ...]} (use [] if there are none).',
}


# ---------------------------------------------------------------- plant
def generate(seed: int, profile: str = "v1") -> dict:
    """profile v1: 1 or 2 buses (+dual-fed load). profile v2 adds a 3-bus chain with two bus ties and bypass isolators
    that run in parallel to a feeder's breaker chain (single-bus plants)."""
    rng = random.Random(seed * 7919 + 13 + {"v1": 0, "v2": 1000003, "v3": 2000003}[profile])
    if profile in ("v2", "v3"):
        r = rng.random()
        nb = 1 if r < 0.25 else (2 if r < 0.55 else 3)
        if profile == "v3" and r >= 0.3:
            nb = 3 if r < 0.8 else 2
    else:
        nb = 2 if rng.random() < 0.7 else 1
    if nb == 3:
        buses = [{"id": "BUS-A", "x0": 40, "x1": 280}, {"id": "BUS-B", "x0": 350, "x1": 550}, {"id": "BUS-C", "x0": 620, "x1": 840}]
    else:
        buses = ([{"id": "BUS-A", "x0": 40, "x1": 400}, {"id": "BUS-B", "x0": 500, "x1": 860}] if nb == 2
                 else [{"id": "BUS-A", "x0": 40, "x1": 860}])
    used = set()

    def tag(prefix):
        while True:
            t = f"{prefix}-{rng.randint(101, 989)}"
            if t not in used:
                used.add(t)
                return t

    def chain(kinds_options):
        kinds = rng.choice(kinds_options)
        return [{"tag": tag("CB" if k == "breaker" else "DS"), "kind": k,
                 "closed": rng.random() < (0.62 if k == "breaker" else 0.7)} for k in kinds]

    BR, DS = "breaker", "isolator"
    opts = [[BR], [DS, BR], [BR, DS], [DS, BR]]
    sources, loads, edges = [], [], []
    for bi, b in enumerate(buses):
        span = b["x1"] - b["x0"]
        ns = 1 if nb == 3 else (rng.choice([1, 2]) if nb == 2 else rng.choice([2, 3]))
        for k in range(ns):
            x = int(b["x0"] + span * (k + 1) / (ns + 1)) + rng.randint(-10, 10)
            s = {"tag": tag("G"), "x": x, "bus": b["id"]}
            sources.append(s)
            edges.append({"a": s["tag"], "b": b["id"], "devs": chain([[DS, BR], [BR], [BR, DS]]),
                          "geom": {"o": "v", "x": x, "y0": SRC_Y + 28, "y1": BUS_Y}})
    dual = nb == 2 and rng.random() < 0.6
    for bi, b in enumerate(buses):
        if nb == 3:
            lo, hi = ((70, 250), (380, 520), (650, 790))[bi]
            nl = 2
        elif nb == 2:
            lo, hi = (60, 280) if bi == 0 else (620, 790)
            nl = rng.choice([2, 3])
        else:
            lo, hi, nl = 70, 830, rng.choice([3, 4, 5])
        for k in range(nl):
            cx = int(lo + (hi - lo) * (k / (nl - 1))) if nl > 1 else (lo + hi) // 2
            ld = {"tag": tag("L"), "box": [cx - 38, LOAD_Y0, cx + 38, LOAD_Y1],
                  "es": {"tag": tag("ES"), "kind": "earth", "closed": rng.random() < 0.4}}
            loads.append(ld)
            edges.append({"a": b["id"], "b": ld["tag"], "devs": chain(opts),
                          "geom": {"o": "v", "x": cx, "y0": BUS_Y, "y1": LOAD_Y0}})
    if dual:
        ld = {"tag": tag("L"), "box": [380, LOAD_Y0, 520, LOAD_Y1],
              "es": {"tag": tag("ES"), "kind": "earth", "closed": rng.random() < 0.4}}
        loads.append(ld)
        for bid, x in (("BUS-A", 395), ("BUS-B", 505)):
            edges.append({"a": bid, "b": ld["tag"], "devs": chain(opts),
                          "geom": {"o": "v", "x": x, "y0": BUS_Y, "y1": LOAD_Y0}})
    if nb == 2:
        edges.append({"a": "BUS-A", "b": "BUS-B", "devs": chain([[BR], [DS]]),
                      "geom": {"o": "h", "y": BUS_Y, "x0": 400, "x1": 500}})
    if nb == 3:
        for (a_, b_), (x0, x1) in ((("BUS-A", "BUS-B"), (280, 350)), (("BUS-B", "BUS-C"), (550, 620))):
            edges.append({"a": a_, "b": b_, "devs": chain([[BR], [DS]]), "geom": {"o": "h", "y": BUS_Y, "x0": x0, "x1": x1}})
    if profile == "v3" and nb == 3 and rng.random() < 0.8:      # ring main: BUS-C closes back onto BUS-A over the top
        edges.append({"a": "BUS-C", "b": "BUS-A", "devs": chain([[BR], [DS, BR], [BR, DS]]), "tag_left": True,
                      "geom": {"o": "poly", "pts": [[840, BUS_Y], [872, BUS_Y], [872, 12], [22, 12], [22, BUS_Y], [40, BUS_Y]], "dev_on": 1}})
    if profile in ("v2", "v3") and nb == 1 and rng.random() < 0.7:
        feeders = [e for e in edges if e["b"].startswith("L-") and e["a"] == "BUS-A" and e["geom"]["x"] >= 140]
        for e in rng.sample(feeders, k=min(len(feeders), rng.choice([1, 2]))):
            x = e["geom"]["x"] - 26
            edges.append({"a": e["a"], "b": e["b"], "devs": chain([[DS]]), "tag_left": True,
                          "geom": {"o": "v", "x": x, "y0": BUS_Y, "y1": LOAD_Y0}})
    return {"seed": seed, "buses": buses, "sources": sources, "loads": loads, "edges": edges, "dual": dual}


def devices(plant):
    out = [d for e in plant["edges"] for d in e["devs"]]
    return out


def all_devices(plant):
    return devices(plant) + [l["es"] for l in plant["loads"]]


def with_states(plant, closed: dict):
    p = json.loads(json.dumps(plant))
    for d in all_devices(p):
        if d["tag"] in closed:
            d["closed"] = closed[d["tag"]]
    return p


def complemented(plant):
    return with_states(plant, {d["tag"]: not d["closed"] for d in all_devices(plant)})


# ---------------------------------------------------------------- semantics (graph solver)
def _reach(plant, passable):
    adj = {}
    for e in plant["edges"]:
        if all(passable(d) for d in e["devs"]):
            adj.setdefault(e["a"], set()).add(e["b"])
            adj.setdefault(e["b"], set()).add(e["a"])
    seen = {s["tag"] for s in plant["sources"]}
    stack = list(seen)
    while stack:
        u = stack.pop()
        for v in adj.get(u, ()):
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def energized(plant, load, override=None):
    ov = override or {}
    return load in _reach(plant, lambda d: ov.get(d["tag"], d["closed"]))


def isolated(plant, load, override=None):
    ov = override or {}
    return load not in _reach(plant, lambda d: not (d["kind"] == "isolator" and not ov.get(d["tag"], d["closed"])))


def safe(plant, load):
    es = next(l["es"] for l in plant["loads"] if l["tag"] == load)
    return isolated(plant, load) and es["closed"]


def cutset(plant, load):
    if isolated(plant, load):
        return None
    return sorted(d["tag"] for d in devices(plant) if d["kind"] == "isolator" and d["closed"]
                  and isolated(plant, load, {d["tag"]: False}))


def answer(plant, family, load, dev=None):
    if family == "energized":
        return "yes" if energized(plant, load) else "no"
    if family == "whatif":
        return "yes" if energized(plant, load, {dev: False}) else "no"
    if family == "isolated":
        return "yes" if isolated(plant, load) else "no"
    if family == "safe":
        return "yes" if safe(plant, load) else "no"
    if family == "cutset":
        return cutset(plant, load)


# ---------------------------------------------------------------- render
def _positions(e):
    g, k = e["geom"], len(e["devs"])
    out = []
    if g["o"] == "poly":
        (x0, y0), (x1, y1) = g["pts"][g["dev_on"]], g["pts"][g["dev_on"] + 1]
        return [(int(x0 + (x1 - x0) * (i + 1) / (k + 1)), int(y0 + (y1 - y0) * (i + 1) / (k + 1))) for i in range(k)]
    for i in range(k):
        f = (i + 1) / (k + 1)
        if g["o"] == "v":
            out.append((g["x"], int(g["y0"] + (g["y1"] - g["y0"]) * f)))
        else:
            out.append((int(g["x0"] + (g["x1"] - g["x0"]) * f), g["y"]))
    return out


def render(plant, path, legend="standard"):
    """legend='flipped' draws FILLED for open devices (so complemented states give the very same pixels)."""
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(spec.FONTS[0], 13)
    fs = ImageFont.truetype(spec.FONTS[0], 12)
    for b in plant["buses"]:
        d.line([(b["x0"], BUS_Y), (b["x1"], BUS_Y)], fill=BLACK, width=6)
        d.text((b["x0"], BUS_Y - 26), b["id"], fill=BLACK, font=f)
    for s in plant["sources"]:
        d.ellipse([s["x"] - 28, SRC_Y - 28, s["x"] + 28, SRC_Y + 28], outline=BLACK, width=3)
        tw = d.textlength(s["tag"], font=f)
        d.text((s["x"] - tw / 2, SRC_Y - 8), s["tag"], fill=BLACK, font=f)
    for l in plant["loads"]:
        d.rectangle(l["box"], outline=BLACK, width=3)
        tw = d.textlength(l["tag"], font=f)
        d.text(((l["box"][0] + l["box"][2]) / 2 - tw / 2, (l["box"][1] + l["box"][3]) / 2 - 8), l["tag"], fill=BLACK, font=f)
        cx = (l["box"][0] + l["box"][2]) // 2
        d.line([(cx, l["box"][3]), (cx, l["box"][3] + 70)], fill=BLACK, width=3)
        for k, w in enumerate((24, 16, 8)):
            d.line([(cx - w // 2, l["box"][3] + 70 + 6 * k), (cx + w // 2, l["box"][3] + 70 + 6 * k)], fill=BLACK, width=3)
    for e in plant["edges"]:
        g = e["geom"]
        if g["o"] == "poly":
            d.line([tuple(q) for q in g["pts"]], fill=BLACK, width=3, joint="curve")
            continue
        d.line([(g["x"], g["y0"]), (g["x"], g["y1"])] if g["o"] == "v" else [(g["x0"], g["y"]), (g["x1"], g["y"])], fill=BLACK, width=3)

    def device(x, y, dv, below=False, left=False):
        col = KIND_COLOR[dv["kind"]]
        filled = dv["closed"] if legend == "standard" else not dv["closed"]
        h = DEV // 2
        d.rectangle([x - h, y - h, x + h, y + h], fill=col if filled else (255, 255, 255), outline=col, width=3)
        if left:
            d.text((x - h - 5 - d.textlength(dv["tag"], font=fs), y - 7), dv["tag"], fill=GREY, font=fs)
        elif below:
            d.text((x - d.textlength(dv["tag"], font=fs) / 2, y + h + 4), dv["tag"], fill=GREY, font=fs)
        else:
            d.text((x + h + 5, y - 7), dv["tag"], fill=GREY, font=fs)
    for e in plant["edges"]:
        for (x, y), dv in zip(_positions(e), e["devs"]):
            device(x, y, dv, below=e["geom"]["o"] == "h", left=e.get("tag_left", False))
    for l in plant["loads"]:
        cx = (l["box"][0] + l["box"][2]) // 2
        device(cx, l["box"][3] + 32, l["es"])
    img.save(path)
    return img


# ---------------------------------------------------------------- tasks
def _prompt(question, fmt, legend):
    return CONVENTIONS.format(legend=LEGEND[legend]) + "\n\n" + question + "\n" + ANSWER_INSTRUCTIONS[fmt]


def _task(plant, image, family, load, dev, legend, ans):
    q = TEMPLATES[family].format(load=load, dev=dev)
    fmt = FORMAT[family]
    n_closed = sum(d["closed"] for d in devices(plant))
    return {"family": family, "image": image, "question": q, "answer_format": fmt, "answer": ans,
            "plant_seed": plant["seed"], "domain": "sld", "legend": legend, "palette": "classic",
            "meta": {"load": load, "dev": dev, "n_loads": len(plant["loads"]), "n_devices": len(devices(plant)),
                     "n_closed": n_closed, "n_buses": len(plant["buses"]), "dual": plant["dual"]},
            "prompt": _prompt(q, fmt, legend)}


def make_tasks(plant, rng, image, bal: Counter):
    out = []
    loads = [l["tag"] for l in plant["loads"]]
    for fam in ("energized", "whatif", "isolated", "safe", "cutset"):
        for _ in range(2 if fam != "cutset" else 1):
            cands = []
            for ld in loads:
                if fam == "whatif":
                    ds = [d["tag"] for d in devices(plant) if d["closed"]]
                    cands += [(ld, dv, answer(plant, fam, ld, dv)) for dv in ds]
                else:
                    a = answer(plant, fam, ld)
                    if a is not None:
                        cands.append((ld, None, a))
            if not cands:
                continue
            key = lambda a: "empty" if a == [] else ("nonempty" if isinstance(a, list) else a)
            classes = sorted({key(c[2]) for c in cands}, key=lambda c: (bal[(fam, c)], c))
            want = classes[0]
            pool = [c for c in cands if key(c[2]) == want]
            ld, dv, a = rng.choice(pool)
            bal[(fam, want)] += 1
            out.append(_task(plant, image, fam, ld, dv, "standard", a))
    return out


def twins(plant, rng, bal):
    """Yield (kind, base_task_args, twin_plant, twin_legend, load, answers) minimal pairs."""
    res = []
    loads = [l["tag"] for l in plant["loads"]]
    # state twin: flip ONE device so the energized answer flips
    cands = []
    for dv in devices(plant):
        tp = with_states(plant, {dv["tag"]: not dv["closed"]})
        for ld in loads:
            if energized(plant, ld) != energized(tp, ld):
                cands.append((dv["tag"], ld))
    if cands:
        dv, ld = rng.choice(cands)
        res.append(("pair_state", with_states(plant, {dv: not next(d for d in devices(plant) if d["tag"] == dv)["closed"]}),
                    "standard", ld, dv))
    # legend twin: SAME image, flipped legend (logical states complemented)
    cp = complemented(plant)
    lc = [ld for ld in loads if energized(plant, ld) != energized(cp, ld)]
    if lc:
        res.append(("pair_legend", cp, "flipped", rng.choice(lc), None))
    return res


def build(out_dir, n_plants, seed0=0, profile="v1"):
    os.makedirs(os.path.join(out_dir, "images"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "plants"), exist_ok=True)
    tasks, bal = [], Counter()
    for k in range(n_plants):
        seed = seed0 + k
        plant = generate(seed, profile)
        rng = random.Random(seed)
        rel = f"images/sld_{seed:05d}.png"
        render(plant, os.path.join(out_dir, rel))
        json.dump(plant, open(os.path.join(out_dir, "plants", f"sld_{seed:05d}.json"), "w"))
        tasks += make_tasks(plant, rng, rel, bal)
        for kind, tp, legend, ld, dv in twins(plant, rng, bal):
            twin_rel = rel if kind == "pair_legend" else f"images/sld_{seed:05d}_{kind}.png"
            if kind == "pair_state":
                render(tp, os.path.join(out_dir, twin_rel))
            for p_, r_, role, lg in ((plant, rel, "base", "standard"), (tp, twin_rel, "twin", legend)):
                t = _task(p_, r_, "energized", ld, None, lg, answer(p_, "energized", ld))
                t["family"] = kind
                t["question"] = TEMPLATES["energized"].format(load=ld)
                t["prompt"] = _prompt(t["question"], "yesno", lg)
                t["meta"].update({"pair_id": f"{seed:05d}-{kind}", "pair_role": role, "changed_device": dv})
                tasks.append(t)
    for i, t in enumerate(tasks):
        t["id"] = f"sld-{t['plant_seed']:05d}-{i:04d}-{t['family']}"
    with open(os.path.join(out_dir, "tasks.jsonl"), "w") as f:
        for t in tasks:
            f.write(json.dumps(t) + "\n")
    return tasks

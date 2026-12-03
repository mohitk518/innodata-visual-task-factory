"""End-to-end task factory: generate -> render -> ask (balanced) -> twins -> independently verify."""
from __future__ import annotations

import json
import os
import random
import time
from collections import Counter

from . import questions, solver, spec
from .generator import GenConfig, generate
from .render import LabelPlacementError, render
from .verify_raster import RasterPlant


def _renders_ok(plant):
    try:
        render(plant)
        return True
    except LabelPlacementError:
        return False


def build(out_dir: str, n_plants: int, seed0: int = 0, cfg: GenConfig = None, verify: bool = True,
          profile: str = "v1"):
    v2 = profile == "v2"
    cfg = cfg or (GenConfig(p_locked=0.4, p_closed=0.5, palettes=("classic", "blueprint", "warm")) if v2 else GenConfig())
    os.makedirs(os.path.join(out_dir, "images"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "plants"), exist_ok=True)
    tasks, checks = [], []
    balancer = questions.Balancer()
    t0 = time.time()
    for k in range(n_plants):
        seed = seed0 + k
        rng = random.Random(seed)
        plant = generate(seed, cfg, accept=_renders_ok)
        img_rel = f"images/plant_{seed:05d}.png"
        render(plant, os.path.join(out_dir, img_rel))
        with open(os.path.join(out_dir, "plants", f"plant_{seed:05d}.json"), "w") as f:
            json.dump(plant.to_dict(), f)
        plant_tasks = questions.make_tasks(plant, rng, img_rel, balancer,
                                           families=questions.V2_FAMILIES if v2 else (
                                               "flow", "reach_set", "whatif", "isolated", "isolate_set"))
        for t in plant_tasks:
            t["legend"] = "standard"

        for kind, a, b, vt in questions.minimal_pairs(plant, rng, balancer,
                                                          questions.PAIR_KINDS_V2 if v2 else questions.PAIR_KINDS_V1):
            if kind in ("pair_state", "pair_dbb"):
                twin = plant.with_valve_states({vt: not plant.valve(vt).closed})
            else:
                twin = plant.with_check_flipped(vt)
            twin_rel = f"images/plant_{seed:05d}_{kind}.png"
            render(twin, os.path.join(out_dir, twin_rel))
            for p_, rel, role in ((plant, img_rel, "base"), (twin, twin_rel, "twin")):
                t = questions._task(p_, rel, kind, {"a": a, "b": b}, questions.pair_answer(kind, p_, a, b), fmt="yesno")
                t["meta"].update({"pair_id": f"{seed:05d}-{kind}", "pair_role": role, "changed_valve": vt})
                t["legend"] = "standard"
                plant_tasks.append(t)

        if v2:   # legend-flip twins: IDENTICAL pixels, the legend text is inverted, so the answer flips
            lp = questions.legend_pair(plant, rng, balancer)
            if lp:
                a, b, ans_std, ans_flip = lp
                for role, leg, ans in (("base", "standard", ans_std), ("twin", "flipped", ans_flip)):
                    t = questions._task(plant, img_rel, "pair_legend", {"a": a, "b": b}, ans, fmt="yesno")
                    t["meta"].update({"pair_id": f"{seed:05d}-pair_legend", "pair_role": role, "changed_valve": None})
                    t["legend"] = leg
                    plant_tasks.append(t)

        for i, t in enumerate(plant_tasks):
            t["palette"] = plant.style.get("palette", "classic")
            t["id"] = f"{seed:05d}-{i:02d}-{t['family']}"
            legend = spec.legend_text(flipped=t["legend"] == "flipped", locks=v2, palette=t["palette"]) if v2 else spec.LEGEND_TEXT
            t["prompt"] = f"{legend}\n\n{t['question']}\n{questions.ANSWER_INSTRUCTIONS[t['answer_format']]}"
        tasks.extend(plant_tasks)

        if verify:
            cache = {}
            for t in plant_tasks:
                if t["image"] not in cache:
                    cache[t["image"]] = RasterPlant(os.path.join(out_dir, t["image"]), t["palette"])
                rp = cache[t["image"]]
                try:
                    got = rp.answer_question(t["question"], t["legend"])   # question text + public legend variant only
                except Exception as e:  # noqa: BLE001 - record, never hide
                    got = f"ERROR: {e}"
                checks.append({"id": t["id"], "family": t["family"], "gold": t["answer"],
                               "pixel_verifier": got, "agree": got == t["answer"], "warnings": rp.warnings})

    with open(os.path.join(out_dir, "tasks.jsonl"), "w") as f:
        for t in tasks:
            f.write(json.dumps(t) + "\n")
    report = summarize(tasks, checks if verify else None)
    report.update({"n_plants": n_plants, "seed0": seed0, "elapsed_s": round(time.time() - t0, 1),
                   "config": {k: v for k, v in cfg.__dict__.items()}})
    with open(os.path.join(out_dir, "validation_report.json"), "w") as f:
        json.dump(report, f, indent=2, default=str)
    return tasks, report


def summarize(tasks, checks=None):
    fam = Counter(t["family"] for t in tasks)
    bal = Counter()
    for t in tasks:
        cls = t["answer"] if t["answer_format"] == "yesno" else ("empty" if not t["answer"] else "nonempty")
        bal[f"{t['family']}:{cls}"] += 1
    rep = {"n_tasks": len(tasks), "n_images": len({t["image"] for t in tasks}),
           "family_counts": dict(fam), "answer_balance": dict(sorted(bal.items()))}
    if checks is not None:
        by = {}
        for c in checks:
            d = by.setdefault(c["family"], [0, 0]); d[0] += c["agree"]; d[1] += 1
        agree = sum(c["agree"] for c in checks)
        rep["verification"] = {"agree": agree, "total": len(checks), "rate": round(agree / max(1, len(checks)), 4),
                               "by_family": {k: f"{a}/{n}" for k, (a, n) in by.items()},
                               "disagreements": [c for c in checks if not c["agree"]]}
    return rep

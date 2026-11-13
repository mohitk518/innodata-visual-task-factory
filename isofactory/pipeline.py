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


def build(out_dir: str, n_plants: int, seed0: int = 0, cfg: GenConfig = GenConfig(), verify: bool = True):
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
        plant_tasks = questions.make_tasks(plant, rng, img_rel, balancer)

        for kind, a, b, vt in questions.minimal_pairs(plant, rng, balancer):
            if kind == "pair_state":
                twin = plant.with_valve_states({vt: not plant.valve(vt).closed})
            else:
                twin = plant.with_check_flipped(vt)
            twin_rel = f"images/plant_{seed:05d}_{kind}.png"
            render(twin, os.path.join(out_dir, twin_rel))
            for p_, rel, role in ((plant, img_rel, "base"), (twin, twin_rel, "twin")):
                t = questions._task(p_, rel, kind, {"a": a, "b": b},
                                    "yes" if solver.can_flow(p_, a, b) else "no", fmt="yesno")
                t["meta"].update({"pair_id": f"{seed:05d}-{kind}", "pair_role": role, "changed_valve": vt})
                plant_tasks.append(t)

        for i, t in enumerate(plant_tasks):
            t["id"] = f"{seed:05d}-{i:02d}-{t['family']}"
            t["prompt"] = f"{spec.LEGEND_TEXT}\n\n{t['question']}\n{questions.ANSWER_INSTRUCTIONS[t['answer_format']]}"
        tasks.extend(plant_tasks)

        if verify:
            cache = {}
            for t in plant_tasks:
                if t["image"] not in cache:
                    cache[t["image"]] = RasterPlant(os.path.join(out_dir, t["image"]))
                rp = cache[t["image"]]
                try:
                    got = rp.answer_question(t["question"])   # question text only - no metadata, no gold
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

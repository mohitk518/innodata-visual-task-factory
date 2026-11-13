"""End-to-end task factory: generate -> render -> ask -> twin -> independently verify."""
from __future__ import annotations

import json
import os
import random
import time

from . import questions, spec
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
    t0 = time.time()
    for k in range(n_plants):
        seed = seed0 + k
        rng = random.Random(seed)
        plant = generate(seed, cfg, accept=_renders_ok)
        img_rel = f"images/plant_{seed:05d}.png"
        render(plant, os.path.join(out_dir, img_rel))
        with open(os.path.join(out_dir, "plants", f"plant_{seed:05d}.json"), "w") as f:
            json.dump(plant.to_dict(), f)
        plant_tasks = questions.make_tasks(plant, rng, img_rel)

        # minimal-pair twin: same drawing, ONE valve flipped, the reach answer flips
        mp = questions.minimal_pair(plant, rng)
        if mp:
            a, b, vt = mp
            twin = plant.with_valve_states({vt: not plant.valve(vt).closed})
            twin_rel = f"images/plant_{seed:05d}_twin.png"
            render(twin, os.path.join(out_dir, twin_rel))
            q = f"With every valve in the position shown, is there an open flow path between {a} and {b}?"
            from . import solver
            for p_, rel, role in ((plant, img_rel, "base"), (twin, twin_rel, "twin")):
                t = questions._task(p_, rel, "reach_pair", q, "yesno",
                                    "yes" if solver.connected(p_, a, b) else "no", a, b)
                t["meta"].update({"pair_id": f"{seed:05d}", "pair_role": role, "flipped_valve": vt})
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
                fam = "reach" if t["family"] == "reach_pair" else t["family"]
                got = rp.answer({**t, "family": fam})
                checks.append({"id": t["id"], "family": t["family"], "gold": t["answer"],
                               "pixel_verifier": got, "agree": got == t["answer"],
                               "warnings": rp.warnings})

    with open(os.path.join(out_dir, "tasks.jsonl"), "w") as f:
        for t in tasks:
            f.write(json.dumps(t) + "\n")
    report = {"n_plants": n_plants, "n_tasks": len(tasks), "seed0": seed0,
              "config": cfg.__dict__, "elapsed_s": round(time.time() - t0, 1)}
    if verify:
        agree = sum(c["agree"] for c in checks)
        by_fam = {}
        for c in checks:
            d = by_fam.setdefault(c["family"], [0, 0])
            d[0] += c["agree"]; d[1] += 1
        report["verification"] = {"agree": agree, "total": len(checks),
                                  "rate": round(agree / max(1, len(checks)), 4),
                                  "by_family": {k: f"{a}/{n}" for k, (a, n) in by_fam.items()},
                                  "disagreements": [c for c in checks if not c["agree"]]}
    fam_counts, ans_counts = {}, {}
    for t in tasks:
        fam_counts[t["family"]] = fam_counts.get(t["family"], 0) + 1
        if t["answer_format"] == "yesno":
            key = f"{t['family']}:{t['answer']}"
            ans_counts[key] = ans_counts.get(key, 0) + 1
        else:
            key = f"{t['family']}:{'empty' if not t['answer'] else 'nonempty'}"
            ans_counts[key] = ans_counts.get(key, 0) + 1
    report["family_counts"] = fam_counts
    report["answer_balance"] = dict(sorted(ans_counts.items()))
    with open(os.path.join(out_dir, "validation_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    return tasks, report

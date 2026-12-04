"""Small-run helpers for the SLD domain.
  subset:  python tools/sld_subset_report.py subset samples/sld OUT_DIR PLANTS
  report:  python tools/sld_subset_report.py report TASKS.jsonl RUN_DIR [RUN_DIR ...]   (accuracy + Wilson CI per family, twins)"""
import json, math, os, shutil, sys
from collections import defaultdict


def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - r) / d, 3), round((c + r) / d, 3))


def subset(src, out, k):
    tasks = [json.loads(l) for l in open(os.path.join(src, "tasks.jsonl"))]
    seeds = sorted({t["plant_seed"] for t in tasks})[:k]
    keep = [t for t in tasks if t["plant_seed"] in seeds]
    os.makedirs(os.path.join(out, "images"), exist_ok=True)
    for t in keep:
        shutil.copy(os.path.join(src, t["image"]), os.path.join(out, t["image"]))
    with open(os.path.join(out, "tasks.jsonl"), "w") as f:
        for t in keep: f.write(json.dumps(t) + "\n")
    print(len(keep), "tasks from", len(seeds), "plants")


def report(tasks_path, runs):
    tasks = {json.loads(l)["id"]: json.loads(l) for l in open(tasks_path)}
    for run in runs:
        preds = [json.loads(l) for l in open(os.path.join(run, "predictions.jsonl"))]
        preds = [p for p in preds if not p.get("error") and p["id"] in tasks]
        by = defaultdict(lambda: [0, 0])
        for p in preds:
            by[p["family"]][0] += bool(p["correct"]); by[p["family"]][1] += 1
        tot = sum(v[0] for v in by.values()); n = sum(v[1] for v in by.values())
        print(f"\n{run}: answered {n}/{len(tasks)} tasks, accuracy {tot}/{n} = {tot / max(n, 1):.3f} CI {wilson(tot, n)}")
        for f, (k, m) in sorted(by.items()):
            print(f"  {f:<12} {k}/{m}  {k / m:.2f}  CI {wilson(k, m)}")
        pairs = defaultdict(dict)
        for p in preds:
            m = tasks[p["id"]]["meta"]
            if "pair_id" in m: pairs[m["pair_id"]][m["pair_role"]] = p["correct"]
        full = [v for v in pairs.values() if len(v) == 2]
        if full:
            print(f"  twin pairs both correct: {sum(all(v.values()) for v in full)}/{len(full)}")


if __name__ == "__main__":
    if sys.argv[1] == "subset": subset(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else: report(sys.argv[2], sys.argv[3:])

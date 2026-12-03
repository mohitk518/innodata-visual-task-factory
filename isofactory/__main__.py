import argparse
import json
import os

from .generator import GenConfig
from .pipeline import build


def main():
    ap = argparse.ArgumentParser(prog="isofactory", description="P&ID isolation visual task factory")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="generate, render and independently verify tasks")
    g.add_argument("--out", required=True)
    g.add_argument("--n", type=int, default=10, help="number of plants (diagrams)")
    g.add_argument("--seed", type=int, default=0)
    g.add_argument("--no-verify", action="store_true")
    g.add_argument("--profile", default="v1", choices=["v1", "v2"], help="v2 adds locked valves, double block, legend-flip twins")

    e = sub.add_parser("evaluate", help="run a model (or baseline) on a task set")
    e.add_argument("--tasks", required=True)
    e.add_argument("--model", required=True, help="e.g. anthropic:<model>, openai:<model>, gemini:<model>, baseline:random")
    e.add_argument("--out", required=True)
    e.add_argument("--blind", action="store_true", help="send the prompt without the image")
    e.add_argument("--think", action="store_true", help="let the model reason step by step before the final JSON line")
    e.add_argument("--perturb", default="none", choices=["none", "downscale50", "jpeg40"])
    e.add_argument("--temperature", type=float, default=0.0)
    e.add_argument("--repeats", type=int, default=1)
    e.add_argument("--limit", type=int)
    e.add_argument("--families", nargs="*")
    e.add_argument("--rpm", type=int, default=0, help="max requests per minute (free tiers are rate limited)")
    e.add_argument("--dry-run", action="store_true", help="print the request plan and exit; no API calls")

    pf = sub.add_parser("preflight", help="1 tiny request to prove an API key works (key is never printed)")
    pf.add_argument("--model", required=True)

    sb = sub.add_parser("subset", help="take the first K diagrams (with all their twins) as a small task set")
    sb.add_argument("--tasks", required=True)
    sb.add_argument("--plants", type=int, required=True)
    sb.add_argument("--out", required=True)

    r = sub.add_parser("report", help="metrics + misreading attribution for one or more prediction dirs")
    r.add_argument("--tasks", required=True)
    r.add_argument("runs", nargs="+")
    r.add_argument("--md", help="write a markdown report here")

    a = ap.parse_args()
    if a.cmd == "generate":
        _, report = build(a.out, a.n, a.seed, None, verify=not a.no_verify, profile=a.profile)
        report.pop("config", None)
        print(json.dumps(report, indent=2, default=str))
    elif a.cmd == "preflight":
        from .evaluate import ModelUnavailable, preflight
        try:
            print(preflight(a.model))
        except (ModelUnavailable, RuntimeError) as ex:
            raise SystemExit(f"BLOCKED: {a.model}: {ex}")
    elif a.cmd == "subset":
        import shutil
        tasks = [json.loads(l) for l in open(a.tasks)]
        seeds = sorted({t["plant_seed"] for t in tasks})[:a.plants]
        keep = [t for t in tasks if t["plant_seed"] in seeds]
        base = os.path.dirname(os.path.abspath(a.tasks))
        os.makedirs(os.path.join(a.out, "images"), exist_ok=True)
        os.makedirs(os.path.join(a.out, "plants"), exist_ok=True)
        for sd in seeds:                      # reports need the ground-truth plants for misreading attribution
            shutil.copy(os.path.join(base, "plants", f"plant_{sd:05d}.json"), os.path.join(a.out, "plants"))
        for t in keep:
            shutil.copy(os.path.join(base, t["image"]), os.path.join(a.out, t["image"]))
        with open(os.path.join(a.out, "tasks.jsonl"), "w") as f:
            f.writelines(json.dumps(t) + "\n" for t in keep)
        print(f"{len(keep)} tasks from {len(seeds)} diagrams -> {a.out}")
    elif a.cmd == "evaluate":
        from .evaluate import ModelUnavailable, TooManyErrors, run
        if a.dry_run:
            tasks = [json.loads(l) for l in open(a.tasks)]
            if a.families:
                tasks = [t for t in tasks if t["family"] in a.families]
            if a.limit:
                tasks = tasks[:a.limit]
            n = len(tasks) * a.repeats
            mins = f", >= {n / a.rpm:.1f} min at {a.rpm} rpm" if a.rpm else ""
            raise SystemExit(f"plan: {a.model} {len(tasks)} tasks x {a.repeats} repeat(s) = {n} requests{mins}; "
                             f"mode={'blind' if a.blind else 'image'} perturb={a.perturb}. No API calls made.")
        try:
            preds = run(a.tasks, a.model, a.out, a.blind, a.perturb, a.temperature, a.repeats, a.limit, a.families,
                        a.rpm, think=a.think)
        except ModelUnavailable as ex:
            raise SystemExit(f"BLOCKED: {a.model} unavailable - {ex}. No results were produced.")
        except TooManyErrors as ex:
            raise SystemExit(f"ABORTED: {ex}")
        ok = sum(p["correct"] for p in preds)
        print(f"{a.model}: {ok}/{len(preds)} correct -> {a.out}/predictions.jsonl")
    elif a.cmd == "report":
        from .analysis import metrics, to_markdown
        tdir = os.path.dirname(os.path.abspath(a.tasks))
        tasks = {t["id"]: t for t in map(json.loads, open(a.tasks))}
        md = ["# Evaluation report", "", f"task set: `{a.tasks}`", ""]
        out = {}
        for run_dir in a.runs:
            preds = [json.loads(l) for l in open(os.path.join(run_dir, "predictions.jsonl"))]
            rep = metrics(preds, tasks, tdir)
            out[run_dir] = rep
            md.append(to_markdown(os.path.basename(run_dir.rstrip("/")), rep))
        print(json.dumps(out, indent=1))
        if a.md:
            open(a.md, "w").write("\n".join(md))


if __name__ == "__main__":
    main()

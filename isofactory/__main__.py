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

    e = sub.add_parser("evaluate", help="run a model (or baseline) on a task set")
    e.add_argument("--tasks", required=True)
    e.add_argument("--model", required=True, help="e.g. anthropic:<model>, openai:<model>, gemini:<model>, baseline:random")
    e.add_argument("--out", required=True)
    e.add_argument("--blind", action="store_true", help="send the prompt without the image")
    e.add_argument("--perturb", default="none", choices=["none", "downscale50", "jpeg40"])
    e.add_argument("--temperature", type=float, default=0.0)
    e.add_argument("--repeats", type=int, default=1)
    e.add_argument("--limit", type=int)
    e.add_argument("--families", nargs="*")

    r = sub.add_parser("report", help="metrics + misreading attribution for one or more prediction dirs")
    r.add_argument("--tasks", required=True)
    r.add_argument("runs", nargs="+")
    r.add_argument("--md", help="write a markdown report here")

    a = ap.parse_args()
    if a.cmd == "generate":
        _, report = build(a.out, a.n, a.seed, GenConfig(), verify=not a.no_verify)
        report.pop("config", None)
        print(json.dumps(report, indent=2, default=str))
    elif a.cmd == "evaluate":
        from .evaluate import ModelUnavailable, run
        try:
            preds = run(a.tasks, a.model, a.out, a.blind, a.perturb, a.temperature, a.repeats, a.limit, a.families)
        except ModelUnavailable as ex:
            raise SystemExit(f"BLOCKED: {a.model} unavailable - {ex}. No results were produced.")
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

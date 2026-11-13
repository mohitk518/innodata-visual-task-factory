import argparse
import json

from .generator import GenConfig
from .pipeline import build


def main():
    ap = argparse.ArgumentParser(prog="isofactory", description="P&ID isolation visual task factory")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="generate, render and independently verify tasks")
    g.add_argument("--out", required=True)
    g.add_argument("--n", type=int, default=10, help="number of plants (diagrams)")
    g.add_argument("--seed", type=int, default=0)
    g.add_argument("--crossing-cost", type=float, default=0.5, help="lower = more crossings")
    g.add_argument("--no-verify", action="store_true")
    a = ap.parse_args()
    if a.cmd == "generate":
        cfg = GenConfig(crossing_cost=a.crossing_cost)
        _, report = build(a.out, a.n, a.seed, cfg, verify=not a.no_verify)
        report.pop("config", None)
        print(json.dumps({k: v for k, v in report.items()}, indent=2))


if __name__ == "__main__":
    main()

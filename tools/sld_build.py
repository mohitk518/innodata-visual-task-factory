"""Generate the single-line-diagram task set. Usage: PYTHONPATH=. python tools/sld_build.py OUT_DIR [n_plants=40] [seed0=5000]"""
import sys
from collections import Counter
from isofactory import sld

if __name__ == "__main__":
    out = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 40; s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    t = sld.build(out, n, s0)
    print(len(t), "tasks", dict(Counter(x["family"] for x in t)))

"""Build a ladder-logic task package. Usage: PYTHONPATH=. python tools/ladder_build.py OUT [n=10] [seed0=7000]"""
import sys
from isofactory import ladder

if __name__ == "__main__":
    out = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 7000
    t = ladder.build(out, n, s0)
    print(len(t), "tasks in", out)

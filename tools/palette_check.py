"""Pixel verifier vs ground truth across visual styles. Usage: PYTHONPATH=. python tools/palette_check.py 4000 24"""
import itertools, sys
from isofactory import solver
from isofactory.generator import generate, GenConfig
from isofactory.pipeline import _renders_ok
from isofactory.render import render
from isofactory.verify_raster import RasterPlant
cfg = GenConfig(p_locked=0.4, p_closed=0.5, palettes=("classic", "blueprint", "warm"))
s0, n = int(sys.argv[1]), int(sys.argv[2]); res = {}
for s in range(s0, s0 + n):
    p = generate(s, cfg, accept=_renders_ok); pal = p.style.get("palette", "classic")
    rp = RasterPlant(render(p), pal); eq = p.equipment_tags()
    pairs = list(itertools.permutations(eq, 2)); ok = sum(rp.can_flow(a, b) == solver.can_flow(p, a, b) for a, b in pairs)
    iso = sum(rp.isolated(a, b) == solver.isolated(p, a, b) for a, b in pairs)
    meta = ({t for t, v in rp.valves.items() if v["locked"]} == {v.tag for v in p.valves if v.locked}
            and all(rp.valves[v.tag]["closed"] == v.closed for v in p.valves if v.kind != "check"))
    r = res.setdefault(pal, [0, 0, 0, 0]); r[0] += ok + iso; r[1] += 2 * len(pairs); r[2] += meta; r[3] += 1
    if ok != len(pairs) or iso != len(pairs) or not meta or rp.warnings:
        print("MISMATCH", s, pal, ok, iso, len(pairs), meta, rp.warnings[:2], flush=True)
print({k: f"pairs {v[0]}/{v[1]}, locks+states ok {v[2]}/{v[3]} plants" for k, v in res.items()})

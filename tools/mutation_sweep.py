"""Mutation-testing evidence: edit PIXELS so the drawn topology changes, then check the independent pixel verifier
tracks an independently mutated ground-truth graph. Reports, per mutation type, how many mutations were applied,
how many actually changed some reachability answer (non-vacuous), and how many the verifier tracked exactly.
Usage: python tools/mutation_sweep.py --seeds 60 --out results/v1/mutation_sweep.json"""
import argparse, json, random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tests"))
from PIL import ImageDraw
from isofactory import spec
from isofactory.generator import GenConfig, Plant, generate
from isofactory.pipeline import _renders_ok
from isofactory.render import _R, render
from isofactory.verify_raster import RasterPlant
def pal(p):
    return spec.PALETTES[p.style.get("palette", "classic")]


from test_mutations import _all_flow, _straight_cells, _split_at_junction


def m_erase(p, seed):
    rng = random.Random(seed)
    pipes = [q for q in p.pipes if _straight_cells(p, q)]
    if not pipes:
        return None
    pipe = rng.choice(pipes); cell, o = rng.choice(_straight_cells(p, pipe))
    img = render(p); cx, cy = _R(p).center(cell); d = ImageDraw.Draw(img)
    box = [cx - 4, cy - 6, cx + 4, cy + 6] if o == "H" else [cx - 6, cy - 4, cx + 6, cy + 4]
    d.rectangle(box, fill=pal(p)["bg"])
    m = Plant.from_dict(p.to_dict()); m.pipes = [q for q in m.pipes if q.idx != pipe.idx]
    return img, m


def m_close(p, seed):
    opens = [v for v in p.valves if v.kind != "check" and not v.closed]
    if not opens:
        return None
    v = random.Random(seed).choice(opens)
    img = render(p); cx, cy = _R(p).center(v.cell); a, w = spec.VALVE_HALF, spec.VALVE_HALF_W; d = ImageDraw.Draw(img)
    tris = ([[(cx - a, cy - w), (cx - a, cy + w), (cx, cy)], [(cx + a, cy - w), (cx + a, cy + w), (cx, cy)]] if v.orient == "H"
            else [[(cx - w, cy - a), (cx + w, cy - a), (cx, cy)], [(cx - w, cy + a), (cx + w, cy + a), (cx, cy)]])
    for t in tris:
        d.polygon(t, fill=pal(p)["valve"], outline=pal(p)["valve"])
    return img, p.with_valve_states({v.tag: True})


def m_join(p, seed):
    if not p.crossings:
        return None
    cell = random.Random(seed).choice(p.crossings)
    img = render(p); R = _R(p); cx, cy = R.center(cell); d = ImageDraw.Draw(img); half = R.cell // 2
    d.line([(cx, cy - half), (cx, cy + half)], fill=pal(p)["pipe"], width=R.lw)
    d.ellipse([cx - spec.DOT_R, cy - spec.DOT_R, cx + spec.DOT_R, cy + spec.DOT_R], fill=pal(p)["pipe"])
    return img, _split_at_junction(p, cell)


MUTS = {"erase_pipe_segment": m_erase, "paint_open_valve_closed": m_close, "join_crossing": m_join}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seeds", type=int, default=60); ap.add_argument("--out", default="results/v1/mutation_sweep.json"); ap.add_argument("--palette", default="classic"); ap.add_argument("--seed0", type=int, default=1000)
    a = ap.parse_args(); res = {k: dict(applied=0, answers_changed=0, tracked_exactly=0, failures=[]) for k in MUTS}
    for seed in range(a.seed0, a.seed0 + a.seeds):
        p = generate(seed, GenConfig(palettes=(a.palette,)), accept=_renders_ok); eq = p.equipment_tags(); base = None
        for name, fn in MUTS.items():
            out = fn(p, seed)
            if out is None:
                continue
            img, truth = out; r = res[name]; r["applied"] += 1
            if base is None:
                base = _all_flow(p, eq, False)
            want = _all_flow(truth, eq, False); got = _all_flow(RasterPlant(img, a.palette), eq, True)
            r["answers_changed"] += want != base
            if got == want: r["tracked_exactly"] += 1
            else: r["failures"].append(seed)
    pathlib.Path(a.out).write_text(json.dumps(res, indent=1)); print(json.dumps({k: {x: (v if x != "failures" else len(v)) for x, v in d.items()} for k, d in res.items()}, indent=1))

main()

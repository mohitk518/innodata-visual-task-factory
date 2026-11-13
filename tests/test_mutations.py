"""Mutation tests: edit PIXELS so the depicted topology changes, then check that the pixel verifier's
answers change exactly as an independently mutated ground-truth graph predicts. A verifier that merely
echoed the generator (or ignored the image) would fail these."""
import copy
import random

import pytest
from PIL import ImageDraw

from isofactory import solver, spec
from isofactory.generator import Junction, Pipe, Plant, generate
from isofactory.pipeline import _renders_ok
from isofactory.render import _R, render
from isofactory.verify_raster import RasterPlant


def _all_flow(p_or_rp, eq, is_raster):
    out = {}
    for a in eq:
        for b in eq:
            if a != b:
                out[(a, b)] = p_or_rp.can_flow(a, b) if is_raster else solver.can_flow(p_or_rp, a, b)
    return out


def _straight_cells(plant, pipe):
    occ_valve = {v.cell for v in plant.valves}
    cross = set(plant.crossings)
    out = []
    for i in range(1, len(pipe.cells) - 1):
        a, c, b = pipe.cells[i - 1], pipe.cells[i], pipe.cells[i + 1]
        if c in occ_valve or c in cross:
            continue
        if a[0] == b[0] or a[1] == b[1]:
            out.append((c, "H" if a[1] == b[1] else "V"))
    return out


SEEDS = [2, 11, 23, 31]


@pytest.mark.parametrize("seed", SEEDS)
def test_erase_pipe_segment(seed):
    p = generate(seed, accept=_renders_ok)
    rng = random.Random(seed)
    pipes = [q for q in p.pipes if _straight_cells(p, q)]
    pipe = rng.choice(pipes)
    cell, o = rng.choice(_straight_cells(p, pipe))
    img = render(p)
    R = _R(p)
    cx, cy = R.center(cell)
    d = ImageDraw.Draw(img)
    if o == "H":
        d.rectangle([cx - 4, cy - 6, cx + 4, cy + 6], fill=spec.WHITE)
    else:
        d.rectangle([cx - 6, cy - 4, cx + 6, cy + 4], fill=spec.WHITE)
    mutated = Plant.from_dict(p.to_dict())
    mutated.pipes = [q for q in mutated.pipes if q.idx != pipe.idx]
    rp = RasterPlant(img)
    eq = p.equipment_tags()
    assert _all_flow(rp, eq, True) == _all_flow(mutated, eq, False)


@pytest.mark.parametrize("seed", SEEDS)
def test_paint_open_valve_closed(seed):
    p = generate(seed, accept=_renders_ok)
    opens = [v for v in p.valves if v.kind != "check" and not v.closed]
    if not opens:
        pytest.skip("no open valve")
    v = random.Random(seed).choice(opens)
    img = render(p)
    R = _R(p)
    cx, cy = R.center(v.cell)
    a, w = spec.VALVE_HALF, spec.VALVE_HALF_W
    d = ImageDraw.Draw(img)
    if v.orient == "H":
        tris = [[(cx - a, cy - w), (cx - a, cy + w), (cx, cy)], [(cx + a, cy - w), (cx + a, cy + w), (cx, cy)]]
    else:
        tris = [[(cx - w, cy - a), (cx + w, cy - a), (cx, cy)], [(cx - w, cy + a), (cx + w, cy + a), (cx, cy)]]
    for t in tris:
        d.polygon(t, fill=spec.VALVE, outline=spec.VALVE)
    rp = RasterPlant(img)
    assert rp.valves[v.tag]["closed"] is True
    mutated = p.with_valve_states({v.tag: True})
    eq = p.equipment_tags()
    assert _all_flow(rp, eq, True) == _all_flow(mutated, eq, False)


@pytest.mark.parametrize("seed", SEEDS)
def test_join_a_crossing(seed):
    """Close the gap at a crossing and add a dot: the two pipes now connect."""
    p = generate(seed, accept=_renders_ok)
    if not p.crossings:
        pytest.skip("no crossing")
    cell = random.Random(seed).choice(p.crossings)
    img = render(p)
    R = _R(p)
    cx, cy = R.center(cell)
    d = ImageDraw.Draw(img)
    half = R.cell // 2
    d.line([(cx, cy - half), (cx, cy + half)], fill=spec.PIPE, width=R.lw)
    d.ellipse([cx - spec.DOT_R, cy - spec.DOT_R, cx + spec.DOT_R, cy + spec.DOT_R], fill=spec.PIPE)
    mutated = _split_at_junction(p, cell)
    rp = RasterPlant(img)
    eq = p.equipment_tags()
    assert _all_flow(rp, eq, True) == _all_flow(mutated, eq, False)


def _split_at_junction(p: Plant, cell) -> Plant:
    """Ground-truth mutation: both pipes through `cell` are split there and meet at a new junction."""
    m = Plant.from_dict(p.to_dict())
    jt = "JX"
    m.junctions.append(Junction(tag=jt, x=cell[0], y=cell[1]))
    new_pipes = []
    for q in m.pipes:
        if cell not in q.cells[1:-1]:
            new_pipes.append(q); continue
        i = q.cells.index(cell)
        first = Pipe(idx=0, a=q.a, b=jt, cells=q.cells[:i + 1], a_dir=q.a_dir)
        second = Pipe(idx=0, a=jt, b=q.b, cells=q.cells[i:], b_dir=q.b_dir)
        for t in q.valves:
            v = next(v for v in m.valves if v.tag == t)
            (first if q.cells.index(v.cell) < i else second).valves.append(t)
        new_pipes += [first, second]
    for k, q in enumerate(new_pipes):
        q.idx = k
    m.pipes = new_pipes
    return m

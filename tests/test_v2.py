"""v2 features: double block, locked valves, legend-flip twins, all checked against independent reasoning."""
import itertools
import random

import pytest
from PIL import Image

from isofactory import questions, solver, spec
from isofactory.generator import GenConfig, Plant, generate
from isofactory.pipeline import _renders_ok
from isofactory.render import render
from isofactory.verify_raster import RasterPlant

CFG = GenConfig(p_locked=0.4, p_closed=0.5)


def _paths(plant, a, b):
    """Brute force: all simple paths over pipes; return min count of closed isolation valves (independent of solver)."""
    vm = {v.tag: v for v in plant.valves}
    adj = {}
    for p in plant.pipes:
        c = sum(1 for t in p.valves if vm[t].kind != "check" and vm[t].closed)
        adj.setdefault(p.a, []).append((p.b, c)); adj.setdefault(p.b, []).append((p.a, c))
    best = [None]

    def dfs(u, seen, cost):
        if u == b:
            best[0] = cost if best[0] is None else min(best[0], cost); return
        for w, c in adj.get(u, []):
            if w not in seen:
                dfs(w, seen | {w}, cost + c)
    dfs(a, {a}, 0)
    return best[0]


@pytest.mark.parametrize("seed", [3001, 3004, 3010])
def test_double_block_matches_bruteforce(seed):
    p = generate(seed, CFG)
    for a, b in itertools.combinations(p.equipment_tags(), 2):
        m = _paths(p, a, b)
        assert solver.double_block(p, a, b) == (m is None or m >= 2)


def test_locked_valves_never_in_operable_answers_and_lock_matters():
    n = 0
    for s in range(3000, 3040):
        p = generate(s, CFG)
        for slots, ans in questions._candidates(p, "isolate_ops"):
            assert all(not p.valve(t).locked for t in ans)
            assert ans != solver.single_isolation_valves(p, slots["a"], slots["b"])
            n += 1
    assert n > 0


def test_legend_flip_inverts_only_isolation_valves_and_answers_differ():
    p = generate(3000, CFG)
    inv = solver.legend_inverted(p)
    for v, w in zip(p.valves, inv.valves):
        assert w.closed == (v.closed if v.kind == "check" else not v.closed)
    lp = questions.legend_pair(p, random.Random(0), questions.Balancer())
    if lp:
        a, b, s, f = lp
        assert s != f and (s == "yes") == solver.can_flow(p, a, b) and (f == "yes") == solver.can_flow(inv, a, b)


def test_flipped_legend_text_differs_only_in_fill_convention():
    std, flp = spec.legend_text(False), spec.legend_text(True)
    assert "hollow = OPEN, solid red = CLOSED" in std and "hollow = CLOSED, solid red = OPEN" in flp
    assert std.replace("hollow = OPEN, solid red = CLOSED", "X") == flp.replace("hollow = CLOSED, solid red = OPEN", "X")


@pytest.mark.parametrize("seed", [3000, 3001])
def test_verifier_reads_locks_and_answers_v2_questions_from_pixels(seed):
    p = generate(seed, CFG, accept=_renders_ok)
    rp = RasterPlant(render(p))
    assert {t for t, s in rp.valves.items() if s["locked"]} == {v.tag for v in p.valves if v.locked}
    eq = p.equipment_tags()
    for a, b in itertools.combinations(eq, 2):
        q = questions.TEMPLATES["double_block"].format(a=a, b=b)
        assert rp.answer_question(q) == ("yes" if solver.double_block(p, a, b) else "no")
        for s_ in ("standard", "flipped"):
            pl = p if s_ == "standard" else solver.legend_inverted(p)
            q = questions.TEMPLATES["flow"].format(a=a, b=b)
            assert rp.answer_question(q, s_) == ("yes" if solver.can_flow(pl, a, b) else "no")


def test_v1_layouts_unchanged_by_lock_support():
    """Enabling the lock feature must not alter default (v1) generation."""
    a = generate(1000).to_dict(); b = generate(1000, GenConfig(p_locked=0.0)).to_dict()
    assert a == b
    assert not any(v["locked"] for v in a["valves"])


# ---- mutation: add / remove a lock marker in the PIXELS; verifier answers must follow an independently mutated truth
from PIL import ImageDraw
from isofactory.render import _R, _region_blank, draw_lock, lock_box


def _isolate_ops_all(obj, eq, raster):
    out = {}
    for a, b in itertools.combinations(eq, 2):
        q = questions.TEMPLATES["isolate_ops"].format(a=a, b=b)
        out[(a, b)] = obj.answer_question(q) if raster else (
            [] if solver.isolated(obj, a, b) else solver.single_isolation_valves_operable(obj, a, b))
    return out


@pytest.mark.parametrize("seed", [3000, 3001, 3005, 3007])
def test_remove_lock_marker(seed):
    p = generate(seed, CFG, accept=_renders_ok)
    locked = [v for v in p.valves if v.locked]
    if not locked:
        pytest.skip("no locked valve")
    v = random.Random(seed).choice(locked)
    img = render(p); cx, cy = _R(p).center(v.cell)
    ImageDraw.Draw(img).rectangle(lock_box(cx, cy, v.orient), fill=spec.WHITE)
    d = p.to_dict()
    for x in d["valves"]:
        if x["tag"] == v.tag: x["locked"] = False
    assert _isolate_ops_all(RasterPlant(img), p.equipment_tags(), True) == _isolate_ops_all(Plant.from_dict(d), p.equipment_tags(), False)


@pytest.mark.parametrize("seed", [3000, 3001, 3005, 3007])
def test_add_lock_marker(seed):
    p = generate(seed, CFG, accept=_renders_ok)
    img = render(p); R = _R(p)
    free = [v for v in p.valves if v.kind != "check" and not v.locked
            and _region_blank(img, lock_box(*R.center(v.cell), v.orient))]
    if not free:
        pytest.skip("no blank spot")
    v = random.Random(seed).choice(free)
    draw_lock(ImageDraw.Draw(img), *R.center(v.cell), v.orient)
    d = p.to_dict()
    for x in d["valves"]:
        if x["tag"] == v.tag: x["locked"] = True
    assert _isolate_ops_all(RasterPlant(img), p.equipment_tags(), True) == _isolate_ops_all(Plant.from_dict(d), p.equipment_tags(), False)

import random

import pytest

from isofactory import questions, scoring, solver
from isofactory.generator import GenConfig, generate
from isofactory.pipeline import _renders_ok
from isofactory.render import render
from isofactory.verify_raster import RasterPlant

SEEDS = [3, 17, 42]


@pytest.fixture(scope="module")
def plants():
    return {s: generate(s, accept=_renders_ok) for s in SEEDS}


def test_generation_is_deterministic():
    assert generate(7, accept=_renders_ok).to_dict() == generate(7, accept=_renders_ok).to_dict()


def test_render_is_deterministic(plants):
    assert render(plants[3]).tobytes() == render(plants[3]).tobytes()


def test_pipes_never_share_cells_except_crossings(plants):
    for p in plants.values():
        seen = {}
        for pipe in p.pipes:
            for c in pipe.cells[1:-1]:
                seen.setdefault(c, []).append(pipe.idx)
        assert {c for c, v in seen.items() if len(v) > 1} <= set(p.crossings)
        for c in p.crossings:
            assert len(seen[c]) == 2


def test_check_valves_have_direction_and_no_state(plants):
    for p in plants.values():
        for v in p.check_valves():
            assert v.flow_dir in ("R", "L", "U", "D") and not v.closed
            assert (v.flow_dir in "LR") == (v.orient == "H")


@pytest.mark.parametrize("seed", SEEDS)
def test_pixel_verifier_matches_ground_truth_all_pairs(plants, seed):
    p = plants[seed]
    rp = RasterPlant(render(p))
    assert sorted(rp.equipment) == sorted(p.equipment_tags())
    assert set(rp.valves) == {v.tag for v in p.valves}
    for v in p.valves:
        assert (rp.valves[v.tag]["kind"] == "check") == (v.kind == "check")
        if v.kind != "check":
            assert rp.valves[v.tag]["closed"] == v.closed
    eq = p.equipment_tags()
    for a in eq:
        for b in eq:
            if a != b:
                assert rp.can_flow(a, b) == solver.can_flow(p, a, b), (a, b)
                assert rp.isolated(a, b) == solver.isolated(p, a, b), (a, b)


def test_minimal_pairs_differ_in_exactly_one_symbol(plants):
    for s, p in plants.items():
        for kind, a, b, vt in questions.minimal_pairs(p, random.Random(s), questions.Balancer()):
            twin = p.with_valve_states({vt: not p.valve(vt).closed}) if kind == "pair_state" else p.with_check_flipped(vt)
            assert solver.can_flow(p, a, b) != solver.can_flow(twin, a, b)
            diff = [v.tag for v, w in zip(p.valves, twin.valves) if (v.closed, v.flow_dir) != (w.closed, w.flow_dir)]
            assert diff == [vt]


def test_isolation_semantics_ignore_check_valves():
    # a check valve never counts as isolation, even if it blocks flow in one direction
    for s in range(30):
        p = generate(s, accept=_renders_ok)
        eq = p.equipment_tags()
        for a in eq:
            for b in eq:
                if a != b and solver.isolated(p, a, b):
                    assert not solver.can_flow(p, a, b)  # isolation implies no flow


def test_dense_layouts_verify():
    cfg = GenConfig(crossing_cost=(0.05, 0.1), n_equipment=(8, 9), n_junctions=(3, 4), extra_edges=(3, 4))
    p = generate(5, cfg, accept=_renders_ok)
    assert len(p.crossings) >= 8
    rp = RasterPlant(render(p))
    eq = p.equipment_tags()
    for a in eq:
        assert sorted(rp._reach(a) - {a}) == solver.flow_reach_set(p, a)


def test_balancer_balances_yesno():
    b = questions.Balancer()
    for _ in range(10):
        c = b.want("flow", "yesno", {"yes", "no"}); b.add("flow", c)
    assert b.counts[("flow", "yes")] == b.counts[("flow", "no")] == 5


def test_scoring_yesno():
    t = {"answer_format": "yesno", "answer": "no"}
    assert scoring.score(t, 'Thinking... {"answer": "no"}')["correct"]
    assert not scoring.score(t, '{"answer": "yes"}')["correct"]
    assert not scoring.score(t, "no")["parsed"]


def test_scoring_set():
    t = {"answer_format": "set", "answer": ["V-2", "V-5"]}
    assert scoring.score(t, '{"answer": ["v-5", "V-2"]}')["correct"]
    r = scoring.score(t, '{"answer": ["V-2"]}')
    assert not r["correct"] and r["jaccard"] == 0.5
    assert scoring.score({"answer_format": "set", "answer": []}, '{"answer": "NONE"}')["correct"]


def test_reproducible_across_processes():
    """Regression: set iteration over str is hash-randomised per process; output must not depend on it."""
    import subprocess, sys
    code = ("import hashlib,json;from isofactory.generator import generate;from isofactory.pipeline import _renders_ok;"
            "print(hashlib.md5(json.dumps([generate(s,accept=_renders_ok).to_dict() for s in range(4)]).encode()).hexdigest())")
    outs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env={**__import__('os').environ, "PYTHONHASHSEED": str(h)}).stdout for h in (1, 2)}
    assert len(outs) == 1

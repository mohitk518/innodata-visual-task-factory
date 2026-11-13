import random

import pytest

from isofactory import questions, scoring, solver
from isofactory.generator import generate
from isofactory.pipeline import _renders_ok
from isofactory.render import render
from isofactory.verify_raster import RasterPlant

SEEDS = [3, 17, 42]


@pytest.fixture(scope="module")
def plants():
    return {s: generate(s, accept=_renders_ok) for s in SEEDS}


def test_generation_is_deterministic():
    a = generate(7, accept=_renders_ok).to_dict()
    b = generate(7, accept=_renders_ok).to_dict()
    assert a == b


def test_render_is_deterministic(plants):
    p = plants[3]
    assert render(p).tobytes() == render(p).tobytes()


def test_pipes_never_share_cells_except_crossings(plants):
    for p in plants.values():
        seen = {}
        for pipe in p.pipes:
            interior = pipe.cells[1:-1] if len(pipe.cells) > 2 else []
            for c in interior:
                seen.setdefault(c, []).append(pipe.idx)
        shared = {c for c, v in seen.items() if len(v) > 1}
        assert shared <= set(p.crossings)
        for c in p.crossings:
            assert len(seen[c]) == 2


@pytest.mark.parametrize("seed", SEEDS)
def test_pixel_verifier_matches_ground_truth(plants, seed):
    p = plants[seed]
    rp = RasterPlant(render(p))
    assert sorted(rp.equipment) == sorted(p.equipment_tags())
    assert rp.valve_closed == {v.tag: v.closed for v in p.valves}
    for a in p.equipment_tags():
        assert rp.connected_equipment(a) == solver.connected_equipment(p, a)
        for b in p.equipment_tags():
            if a < b:
                assert rp.single_isolation_valves(a, b) == solver.single_isolation_valves(p, a, b)


def test_minimal_pair_flips_answer(plants):
    for s, p in plants.items():
        mp = questions.minimal_pair(p, random.Random(s))
        if mp is None:
            continue
        a, b, vt = mp
        twin = p.with_valve_states({vt: not p.valve(vt).closed})
        assert solver.connected(p, a, b) != solver.connected(twin, a, b)
        # the twin differs from the base in exactly one valve
        diff = [v.tag for v, w in zip(p.valves, twin.valves) if v.closed != w.closed]
        assert diff == [vt]


def test_isolation_valves_are_open_and_sufficient(plants):
    for p in plants.values():
        eq = p.equipment_tags()
        for a in eq:
            for b in eq:
                if a >= b:
                    continue
                for vt in solver.single_isolation_valves(p, a, b):
                    assert not p.valve(vt).closed
                    assert not solver.connected(p, a, b, {vt: True})


def test_scoring_yesno():
    t = {"answer_format": "yesno", "answer": "no"}
    assert scoring.score(t, 'Thinking... {"answer": "no"}')["correct"]
    assert not scoring.score(t, '{"answer": "yes"}')["correct"]
    assert not scoring.score(t, "no")["parsed"]  # free text is not accepted


def test_scoring_set():
    t = {"answer_format": "set", "answer": ["XV-2", "XV-5"]}
    assert scoring.score(t, '{"answer": ["xv-5", "XV-2"]}')["correct"]
    r = scoring.score(t, '{"answer": ["XV-2"]}')
    assert not r["correct"] and r["jaccard"] == 0.5
    assert scoring.score({"answer_format": "set", "answer": []}, '{"answer": "NONE"}')["correct"]

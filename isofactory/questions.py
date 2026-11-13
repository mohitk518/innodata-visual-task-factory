"""Question families. Each family exercises a different reasoning requirement over the same
visual evidence, rather than re-wording one question.

F1 reach      - trace whether an open path exists (line tracing, crossing vs junction, valve state)
F2 component  - enumerate everything connected to a unit (exhaustive search over the image)
F3 whatif     - counterfactual: apply a hypothetical valve closure, then trace
F4 isolate    - identify every single valve that cuts all paths (cut-set reasoning)
"""
from __future__ import annotations

import random
from collections import deque

from . import solver
from .generator import Plant

FAMILIES = ("reach", "component", "whatif", "isolate")

ANSWER_INSTRUCTIONS = {
    "yesno": 'Reply with JSON only: {"answer": "yes"} or {"answer": "no"}.',
    "set": 'Reply with JSON only: {"answer": ["TAG", ...]} (use [] if there are none).',
}


def _path_stats(plant: Plant, a: str, b: str):
    """Cells and crossings along the shortest pipe route a->b ignoring valve states."""
    adj = {}
    for p in plant.pipes:
        adj.setdefault(p.a, []).append((p.b, p))
        adj.setdefault(p.b, []).append((p.a, p))
    prev = {a: None}
    q = deque([a])
    while q:
        u = q.popleft()
        if u == b:
            break
        for w, p in adj.get(u, []):
            if w not in prev:
                prev[w] = (u, p)
                q.append(w)
    if b not in prev:
        return {"route_pipes": None, "route_cells": None, "route_crossings": None}
    cells, pipes, node = 0, 0, b
    crossings = set(plant.crossings)
    ncross = 0
    while prev[node] is not None:
        u, p = prev[node]
        cells += len(p.cells)
        ncross += sum(1 for c in p.cells if c in crossings)
        pipes += 1
        node = u
    return {"route_pipes": pipes, "route_cells": cells, "route_crossings": ncross}


def make_tasks(plant: Plant, rng: random.Random, image: str, families=FAMILIES):
    eq = plant.equipment_tags()
    tasks = []
    pairs = [(a, b) for i, a in enumerate(eq) for b in eq[i + 1:]]
    rng.shuffle(pairs)

    if "reach" in families:
        # balance yes / no
        want = rng.choice([True, False])
        pick = next(((a, b) for a, b in pairs if solver.connected(plant, a, b) == want), pairs[0])
        a, b = pick
        tasks.append(_task(plant, image, "reach",
                           f"With every valve in the position shown, is there an open flow path between {a} and {b}?",
                           "yesno", "yes" if solver.connected(plant, a, b) else "no", a, b))

    if "component" in families:
        a = rng.choice(eq)
        tasks.append(_task(plant, image, "component",
                           f"With every valve in the position shown, list every piece of equipment that has an open flow path to {a} (do not include {a} itself).",
                           "set", solver.connected_equipment(plant, a), a, None))

    if "whatif" in families:
        cands = []
        for a, b in pairs:
            if not solver.connected(plant, a, b):
                continue
            for v in plant.valves:
                if not v.closed:
                    cands.append((a, b, v.tag, solver.connected(plant, a, b, {v.tag: True})))
        if cands:
            want = rng.choice([True, False])
            pool = [c for c in cands if c[3] == want] or cands
            a, b, vt, ans = rng.choice(pool)
            t = _task(plant, image, "whatif",
                      f"Suppose valve {vt} is closed and every other valve stays in the position shown. Would there still be an open flow path between {a} and {b}?",
                      "yesno", "yes" if ans else "no", a, b)
            t["meta"]["hypothetical_valve"] = vt
            tasks.append(t)

    if "isolate" in families:
        conn = [(a, b) for a, b in pairs if solver.connected(plant, a, b)]
        if conn:
            with_cut = [(a, b) for a, b in conn if solver.single_isolation_valves(plant, a, b)]
            pool = with_cut if (with_cut and rng.random() < 0.75) else conn
            a, b = rng.choice(pool)
            tasks.append(_task(plant, image, "isolate",
                               f"{a} and {b} are currently connected. List every currently OPEN valve that, if it alone were closed, would cut off all flow between {a} and {b}.",
                               "set", solver.single_isolation_valves(plant, a, b), a, b))
    return tasks


def _task(plant, image, family, question, fmt, answer, a, b):
    meta = {"a": a, "b": b, "n_equipment": len(plant.equipment), "n_valves": len(plant.valves),
            "n_pipes": len(plant.pipes), "n_crossings": len(plant.crossings),
            "n_closed": sum(v.closed for v in plant.valves)}
    if b is not None:
        meta.update(_path_stats(plant, a, b))
    return {"family": family, "image": image, "question": question, "answer_format": fmt,
            "answer": answer, "plant_seed": plant.seed, "meta": meta}


def minimal_pair(plant: Plant, rng: random.Random):
    """Find (a, b, valve) such that flipping one valve flips connected(a, b)."""
    eq = plant.equipment_tags()
    pairs = [(a, b) for i, a in enumerate(eq) for b in eq[i + 1:]]
    rng.shuffle(pairs)
    for a, b in pairs:
        flips = solver.flip_valves_changing(plant, a, b)
        if flips:
            return a, b, rng.choice(flips)
    return None

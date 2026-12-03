"""Question families and a dataset-level answer balancer.

Each family exercises a different reasoning requirement over the same visual evidence:
  flow        directed trace: closed valves, check-valve direction, crossings vs junctions
  reach_set   exhaustive directed search: every unit reachable from a source
  whatif      counterfactual: apply a hypothetical valve closure, then trace
  isolated    LOTO judgement: are two units positively isolated? (check valves do not count)
  isolate_set cut-set reasoning: which single open valves would isolate two units
  pair_state  minimal pair: two images differing in ONE valve's open/closed state, answers differ
  pair_check  minimal pair: two images differing in ONE check valve's direction, answers differ
"""
from __future__ import annotations

import random
from collections import Counter, deque

from . import solver
from .generator import Plant

TEMPLATES = {
    "flow": "With every valve in the position shown, can fluid flow from {a} to {b}?",
    "reach_set": "With every valve in the position shown, list every piece of equipment that fluid leaving {a} can reach (do not include {a}).",
    "whatif": "Suppose valve {v} is closed and every other valve stays in the position shown. Could fluid still flow from {a} to {b}?",
    "isolated": "For maintenance, is {a} currently positively isolated from {b}, i.e. is every connection between them blocked by a closed isolation valve? Check valves do not count as isolation.",
    "isolate_set": "{a} must be isolated from {b} for maintenance. Check valves do not count as isolation. List every currently open isolation valve that, if it alone were closed, would leave no connection between {a} and {b} in either direction.",
    "double_block": "For maintenance, does every connection between {a} and {b} contain at least two closed isolation valves in series (double block isolation)? Check valves do not count as isolation.",
    "isolate_ops": "{a} must be isolated from {b} for maintenance. Check valves do not count as isolation, and a valve marked with an orange lock square must not be operated. List every currently open, unlocked isolation valve that, if it alone were closed, would leave no connection between {a} and {b} in either direction.",
}
PAIR_TEMPLATE = {"pair_state": "flow", "pair_check": "flow", "pair_legend": "flow", "pair_dbb": "double_block"}
V2_FAMILIES = ("flow", "reach_set", "whatif", "isolated", "isolate_set", "double_block", "isolate_ops")
FORMAT = {"flow": "yesno", "reach_set": "set", "whatif": "yesno", "isolated": "yesno", "isolate_set": "set",
          "double_block": "yesno", "isolate_ops": "set"}
ANSWER_INSTRUCTIONS = {
    "yesno": 'Reply with JSON only: {"answer": "yes"} or {"answer": "no"}.',
    "set": 'Reply with JSON only: {"answer": ["TAG", ...]} (use [] if there are none).',
}
EMPTY_SET_TARGET = 0.3   # target share of empty-set answers for set families


class Balancer:
    """Chooses, per family, the answer class that is currently under-represented in the dataset."""

    def __init__(self):
        self.counts = Counter()

    def want(self, family, fmt, available):
        if fmt == "yesno":
            order = sorted(available, key=lambda c: (self.counts[(family, c)], c))
            return order[0]
        n = self.counts[(family, "empty")] + self.counts[(family, "nonempty")]
        prefer = "empty" if self.counts[(family, "empty")] < EMPTY_SET_TARGET * (n + 1) else "nonempty"
        return prefer if prefer in available else sorted(available)[0]

    def skip_if_overrepresented(self, family, fmt, cls, slack=2):
        """True when only the majority class was available and it is already ahead by `slack`."""
        if fmt == "yesno":
            other = "no" if cls == "yes" else "yes"
            return self.counts[(family, cls)] - self.counts[(family, other)] >= slack
        # set families: never skip (rare empty sets would starve the family); the balancer still
        # prefers the minority class whenever it is available.
        return False

    def add(self, family, cls):
        self.counts[(family, cls)] += 1


def _cls(fmt, ans):
    return ans if fmt == "yesno" else ("empty" if not ans else "nonempty")


def _route_stats(plant: Plant, a: str, b: str):
    adj = {}
    for p in plant.pipes:
        adj.setdefault(p.a, []).append((p.b, p))
        adj.setdefault(p.b, []).append((p.a, p))
    prev, q = {a: None}, deque([a])
    while q:
        u = q.popleft()
        for w, p in adj.get(u, []):
            if w not in prev:
                prev[w] = (u, p); q.append(w)
    if b not in prev:
        return {"route_pipes": None, "route_crossings": None, "route_valves": None}
    cross, npipes, nval, node = set(plant.crossings), 0, 0, b
    ncross = 0
    while prev[node] is not None:
        u, p = prev[node]
        ncross += sum(1 for c in p.cells if c in cross)
        nval += len(p.valves)
        npipes += 1
        node = u
    return {"route_pipes": npipes, "route_crossings": ncross, "route_valves": nval}


def _candidates(plant: Plant, family: str):
    eq = plant.equipment_tags()
    ordered = [(a, b) for a in eq for b in eq if a != b]
    unordered = [(a, b) for i, a in enumerate(eq) for b in eq[i + 1:]]
    out = []
    if family == "flow":
        out = [({"a": a, "b": b}, "yes" if solver.can_flow(plant, a, b) else "no") for a, b in ordered]
    elif family == "reach_set":
        out = [({"a": a}, solver.flow_reach_set(plant, a)) for a in eq]
    elif family == "whatif":
        for a, b in ordered:
            if not solver.can_flow(plant, a, b):
                continue
            for v in plant.isolation_valves():
                if not v.closed and not v.locked:
                    out.append(({"a": a, "b": b, "v": v.tag},
                                "yes" if solver.can_flow(plant, a, b, {v.tag: True}) else "no"))
    elif family == "isolated":
        out = [({"a": a, "b": b}, "yes" if solver.isolated(plant, a, b) else "no") for a, b in unordered]
    elif family == "isolate_set":
        out = [({"a": a, "b": b}, solver.single_isolation_valves(plant, a, b))
               for a, b in unordered if not solver.isolated(plant, a, b)]
    elif family == "double_block":
        out = [({"a": a, "b": b}, "yes" if solver.double_block(plant, a, b) else "no") for a, b in unordered]
    elif family == "isolate_ops":
        for a, b in unordered:
            full = solver.single_isolation_valves(plant, a, b)
            ops = solver.single_isolation_valves_operable(plant, a, b)
            if ops != full:          # the lock must matter, otherwise the question is just isolate_set
                out.append(({"a": a, "b": b}, ops))
    return out


def _task(plant, image, family, slots, answer, fmt=None):
    fmt = fmt or FORMAT[family]
    q = TEMPLATES[PAIR_TEMPLATE.get(family, family)].format(**slots)
    meta = {**slots, "n_equipment": len(plant.equipment), "n_valves": len(plant.valves),
            "n_check": len(plant.check_valves()), "n_pipes": len(plant.pipes),
            "n_crossings": len(plant.crossings), "n_junctions": len(plant.junctions),
            "n_closed": sum(v.closed for v in plant.valves), "n_instruments": len(plant.instruments)}
    if "b" in slots:
        meta.update(_route_stats(plant, slots["a"], slots["b"]))
    return {"family": family, "image": image, "question": q, "answer_format": fmt, "answer": answer,
            "plant_seed": plant.seed, "meta": meta}


def make_tasks(plant: Plant, rng: random.Random, image: str, balancer: Balancer,
               families=("flow", "reach_set", "whatif", "isolated", "isolate_set")):
    tasks = []
    for fam in families:
        cands = _candidates(plant, fam)
        if not cands:
            continue
        fmt = FORMAT[fam]
        by = {}
        for slots, ans in cands:
            by.setdefault(_cls(fmt, ans), []).append((slots, ans))
        cls = balancer.want(fam, fmt, set(by))
        if balancer.skip_if_overrepresented(fam, fmt, cls):
            continue
        slots, ans = rng.choice(by[cls])
        balancer.add(fam, cls)
        tasks.append(_task(plant, image, fam, slots, ans))
    return tasks


PAIR_KINDS_V1 = ("pair_state", "pair_check")
PAIR_KINDS_V2 = ("pair_state", "pair_check", "pair_dbb")


def pair_answer(kind, plant, a, b):
    if kind == "pair_dbb":
        return "yes" if solver.double_block(plant, a, b) else "no"
    return "yes" if solver.can_flow(plant, a, b) else "no"


def legend_pair(plant: Plant, rng: random.Random, balancer: Balancer):
    """Same pixels, flipped legend: pick a flow question whose answer differs between the two legends.
    Returns (a, b, answer_standard, answer_flipped) or None."""
    inv = solver.legend_inverted(plant)
    eq = plant.equipment_tags()
    by = {}
    for a in eq:
        for b in eq:
            if a != b:
                s, f = solver.can_flow(plant, a, b), solver.can_flow(inv, a, b)
                if s != f:
                    by.setdefault("yes" if s else "no", []).append((a, b))
    if not by:
        return None
    cls = balancer.want("pair_legend", "yesno", set(by))
    balancer.add("pair_legend", cls)
    a, b = rng.choice(by[cls])
    return a, b, cls, "no" if cls == "yes" else "yes"


def minimal_pairs(plant: Plant, rng: random.Random, balancer: Balancer, kinds=PAIR_KINDS_V1):
    """Return up to len(kinds) pair specs: (kind, a, b, valve_tag). Balanced on the base answer."""
    eq = plant.equipment_tags()
    ordered = [(a, b) for a in eq for b in eq if a != b]
    rng.shuffle(ordered)
    out = []
    fns = {"pair_state": solver.state_flips, "pair_check": solver.check_flips, "pair_dbb": solver.dbb_flips}
    for kind in kinds:
        fn = fns[kind]
        by = {}
        for a, b in ordered:
            flips = fn(plant, a, b)
            if flips:
                by.setdefault(pair_answer(kind, plant, a, b), []).append((a, b, rng.choice(flips)))
        if not by:
            continue
        cls = balancer.want(kind, "yesno", set(by))
        balancer.add(kind, cls)
        out.append((kind,) + rng.choice(by[cls]))
    return out

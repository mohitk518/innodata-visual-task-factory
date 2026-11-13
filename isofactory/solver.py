"""Ground-truth semantics computed from the generator's graph (never from pixels)."""
from __future__ import annotations

from collections import defaultdict, deque

from .generator import Plant


def adjacency(plant: Plant, closed_override: dict | None = None):
    closed = {v.tag: v.closed for v in plant.valves}
    if closed_override:
        closed.update(closed_override)
    adj = defaultdict(set)
    for p in plant.pipes:
        if any(closed[t] for t in p.valves):
            continue
        adj[p.a].add(p.b)
        adj[p.b].add(p.a)
    return adj


def reachable(plant: Plant, src: str, closed_override: dict | None = None) -> set:
    adj = adjacency(plant, closed_override)
    seen, q = {src}, deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                q.append(w)
    return seen


def connected(plant: Plant, a: str, b: str, closed_override: dict | None = None) -> bool:
    return b in reachable(plant, a, closed_override)


def connected_equipment(plant: Plant, a: str, closed_override: dict | None = None) -> list:
    eq = set(plant.equipment_tags())
    return sorted((reachable(plant, a, closed_override) & eq) - {a})


def single_isolation_valves(plant: Plant, a: str, b: str) -> list:
    """Currently-open valves whose closure alone disconnects a from b (empty if a,b already apart)."""
    if not connected(plant, a, b):
        return []
    out = []
    for v in plant.valves:
        if v.closed:
            continue
        if not connected(plant, a, b, {v.tag: True}):
            out.append(v.tag)
    return sorted(out, key=lambda t: int(t.split("-")[1]))


def flip_valves_changing(plant: Plant, a: str, b: str) -> list:
    """Valves whose single state flip changes connected(a,b) - used to build minimal-pair twins."""
    base = connected(plant, a, b)
    out = []
    for v in plant.valves:
        if connected(plant, a, b, {v.tag: not v.closed}) != base:
            out.append(v.tag)
    return out

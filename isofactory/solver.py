"""Ground-truth semantics computed from the generator's graph (never from pixels).

Two semantics:
* flow (directed): closed isolation valves block; check valves pass only in their flow direction.
* isolation (LOTO): a unit is positively isolated only by closed isolation valves. Check valves are
  NOT accepted as isolation (they can leak / fail), so they are treated as passable both ways.
"""
from __future__ import annotations

from collections import defaultdict, deque

from .generator import OPP, Plant


def _closed_map(plant, override):
    closed = {v.tag: v.closed for v in plant.valves if v.kind != "check"}
    if override:
        closed.update(override)
    return closed


def adjacency(plant: Plant, closed_override: dict | None = None, mode: str = "flow"):
    closed = _closed_map(plant, closed_override)
    vmap = {v.tag: v for v in plant.valves}
    adj = defaultdict(set)
    for p in plant.pipes:
        vs = [vmap[t] for t in p.valves]
        if any(v.kind != "check" and closed[v.tag] for v in vs):
            continue
        checks = [v for v in vs if v.kind == "check"]
        if mode == "isolation" or not checks:
            fwd = bwd = True
        else:
            fwd = all(v.flow_dir == v.ab_dir for v in checks)
            bwd = all(v.flow_dir == OPP[v.ab_dir] for v in checks)
        if fwd:
            adj[p.a].add(p.b)
        if bwd:
            adj[p.b].add(p.a)
    return adj


def reachable(plant, src, closed_override=None, mode="flow"):
    adj = adjacency(plant, closed_override, mode)
    seen, q = {src}, deque([src])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in seen:
                seen.add(w); q.append(w)
    return seen


def can_flow(plant, a, b, closed_override=None):
    return b in reachable(plant, a, closed_override, "flow")


def flow_reach_set(plant, a, closed_override=None):
    eq = set(plant.equipment_tags())
    return sorted((reachable(plant, a, closed_override, "flow") & eq) - {a})


def isolated(plant, a, b, closed_override=None):
    return b not in reachable(plant, a, closed_override, "isolation")


def single_isolation_valves(plant, a, b):
    """Open isolation valves whose closure alone positively isolates a from b ([] if already isolated)."""
    if isolated(plant, a, b):
        return []
    out = [v.tag for v in plant.valves
           if v.kind != "check" and not v.closed and isolated(plant, a, b, {v.tag: True})]
    return sorted(out, key=_tag_key)


def _tag_key(t):
    pre, num = t.rsplit("-", 1)
    return (pre, int(num))


# -------- minimal pairs --------
def state_flips(plant, a, b):
    base = can_flow(plant, a, b)
    return [v.tag for v in plant.valves if v.kind != "check"
            and can_flow(plant, a, b, {v.tag: not v.closed}) != base]


def check_flips(plant, a, b):
    base = can_flow(plant, a, b)
    return [v.tag for v in plant.check_valves() if can_flow(plant.with_check_flipped(v.tag), a, b) != base]

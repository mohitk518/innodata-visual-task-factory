"""Procedural generator for synthetic P&ID-style isolation diagrams.

A Plant is a ground-truth graph (equipment, junctions, pipes with valves) together with a
grid layout and a per-diagram style. Pipes are routed orthogonally on a cell grid; they may
cross other pipes (drawn as a broken line, NOT a connection) but never overlap or touch otherwise.
"""
from __future__ import annotations

import heapq
import random
from dataclasses import asdict, dataclass, field
from typing import Optional

from . import spec

DIRS = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1)}
OPP = {"R": "L", "L": "R", "U": "D", "D": "U"}


@dataclass
class Equipment:
    tag: str
    x: int  # top-left cell
    y: int
    w: int = 2
    h: int = 2
    shape: str = "rect"


@dataclass
class Junction:
    tag: str
    x: int
    y: int


@dataclass
class Valve:
    tag: str
    pipe: int
    cell: tuple
    orient: str            # "H" or "V"
    closed: bool
    kind: str = "gate"     # gate | ball | check
    ab_dir: str = "R"      # travel direction at this cell when walking the pipe from a to b
    flow_dir: Optional[str] = None  # check valves: direction fluid may pass
    locked: bool = False   # locked in its current position (orange square): must not be operated


@dataclass
class Instrument:
    tag: str
    cell: tuple            # bubble cell
    pipe_cell: tuple       # tapped pipe cell
    d: str                 # direction from bubble towards pipe


@dataclass
class Pipe:
    idx: int
    a: str
    b: str
    cells: list
    a_dir: Optional[str] = None  # equipment ends: outward direction box -> cells[0]
    b_dir: Optional[str] = None  # equipment ends: outward direction box -> cells[-1]
    valves: list = field(default_factory=list)


@dataclass
class Plant:
    seed: int
    grid_w: int
    grid_h: int
    equipment: list
    junctions: list
    pipes: list
    valves: list
    crossings: list
    instruments: list = field(default_factory=list)
    style: dict = field(default_factory=dict)

    def valve(self, tag):
        return next(v for v in self.valves if v.tag == tag)

    def equipment_tags(self):
        return [e.tag for e in self.equipment]

    def isolation_valves(self):
        return [v for v in self.valves if v.kind != "check"]

    def check_valves(self):
        return [v for v in self.valves if v.kind == "check"]

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d):
        return Plant(
            seed=d["seed"], grid_w=d["grid_w"], grid_h=d["grid_h"],
            equipment=[Equipment(**e) for e in d["equipment"]],
            junctions=[Junction(**j) for j in d["junctions"]],
            pipes=[Pipe(**{**p, "cells": [tuple(c) for c in p["cells"]]}) for p in d["pipes"]],
            valves=[Valve(**{**v, "cell": tuple(v["cell"])}) for v in d["valves"]],
            crossings=[tuple(c) for c in d["crossings"]],
            instruments=[Instrument(**{**i, "cell": tuple(i["cell"]), "pipe_cell": tuple(i["pipe_cell"])})
                         for i in d.get("instruments", [])],
            style=dict(d.get("style", {})),
        )

    def with_valve_states(self, closed: dict):
        d = self.to_dict()
        for v in d["valves"]:
            if v["tag"] in closed:
                assert v["kind"] != "check"
                v["closed"] = closed[v["tag"]]
        return Plant.from_dict(d)

    def with_check_flipped(self, tag):
        d = self.to_dict()
        for v in d["valves"]:
            if v["tag"] == tag:
                assert v["kind"] == "check"
                v["flow_dir"] = OPP[v["flow_dir"]]
        return Plant.from_dict(d)


@dataclass
class GenConfig:
    grid_w: tuple = (18, 26)
    grid_h: tuple = (12, 17)
    n_equipment: tuple = (4, 9)
    n_junctions: tuple = (0, 4)
    extra_edges: tuple = (0, 4)
    valves_per_pipe: tuple = (0, 2)
    p_closed: float = 0.35
    p_check: float = 0.18
    p_ball: float = 0.3
    n_instruments: tuple = (0, 4)
    crossing_cost: tuple = (0.2, 2.0)   # sampled per plant; lower -> more crossings
    turn_cost: float = 1.0
    cells: tuple = (36, 40, 44)
    line_w: tuple = (2, 3, 4)
    palettes: tuple = ("classic",)      # visual styles drawn from (v2 profile adds more)
    p_locked: float = 0.0               # share of gate/ball valves drawn locked (v2 profile only)


class RoutingError(Exception):
    pass


class _Grid:
    """Occupancy: E equipment, J junction, B bend/port, H/V straight pipe, X crossing, Q valve, I instrument."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.occ = {}
        self.junction_used = {}

    def inb(self, c):
        return 0 <= c[0] < self.w and 0 <= c[1] < self.h

    def free(self, c):
        return self.inb(c) and c not in self.occ


def _equip_ports(e: Equipment):
    ports = []
    for i in range(e.w):
        ports.append(((e.x + i, e.y - 1), "U"))
        ports.append(((e.x + i, e.y + e.h), "D"))
    for j in range(e.h):
        ports.append(((e.x - 1, e.y + j), "L"))
        ports.append(((e.x + e.w, e.y + j), "R"))
    return ports


def _route(grid: _Grid, starts, goals, crossing_cost, turn_cost):
    pq, best, parent = [], {}, {}
    cnt = 0
    for cell, heading, kind in starts:
        st = (cell, heading)
        best[st] = 0.0
        parent[st] = None
        heapq.heappush(pq, (0.0, cnt, st, kind)); cnt += 1
    while pq:
        cost, _, st, kind = heapq.heappop(pq)
        if cost > best.get(st, 1e18):
            continue
        cell, heading = st
        for d, (dx, dy) in DIRS.items():
            if heading is not None and d == OPP[heading]:
                continue
            if kind == "X" and d != heading:
                continue
            if kind == "J" and d in grid.junction_used.get(cell, set()):
                continue
            nxt = (cell[0] + dx, cell[1] + dy)
            if not grid.inb(nxt):
                continue
            turn = heading is not None and d != heading and kind != "J"
            step = 1.0 + (turn_cost if turn else 0.0)
            if nxt in goals:
                gk, _ = goals[nxt]
                if gk == "J":
                    if OPP[d] in grid.junction_used.get(nxt, set()):
                        continue
                elif not grid.free(nxt):
                    continue
                nst = (nxt, d)
                parent[nst] = st
                return _backtrack(parent, nst)
            o = grid.occ.get(nxt)
            if o is None:
                nkind, extra = "F", 0.0
            elif (o == "H" and d in "UD") or (o == "V" and d in "LR"):
                nkind, extra = "X", crossing_cost
            else:
                continue
            nst = (nxt, d)
            nc = cost + step + extra
            if nc < best.get(nst, 1e18):
                best[nst] = nc; parent[nst] = st
                heapq.heappush(pq, (nc, cnt, nst, nkind)); cnt += 1
    raise RoutingError("no route")


def _backtrack(parent, st):
    path = []
    while st is not None:
        path.append(st)
        st = parent[st]
    return path[::-1]


def generate(seed: int, cfg: GenConfig = GenConfig(), max_tries: int = 300, accept=None) -> Plant:
    """Deterministic for a given (seed, cfg). `accept(plant) -> bool` lets callers reject layouts."""
    for attempt in range(max_tries):
        rng = random.Random(seed * 1000 + attempt)
        try:
            plant = _generate_once(rng, cfg, seed)
        except RoutingError:
            continue
        if plant is not None and (accept is None or accept(plant)):
            return plant
    raise RuntimeError(f"could not generate plant for seed {seed}")


def _pick(rng, v):
    return rng.randint(*v) if isinstance(v, tuple) and len(v) == 2 and all(isinstance(x, int) for x in v) else v


def _generate_once(rng: random.Random, cfg: GenConfig, seed: int) -> Optional[Plant]:
    gw, gh = rng.randint(*cfg.grid_w), rng.randint(*cfg.grid_h)
    grid = _Grid(gw, gh)
    style = {"cell": rng.choice(cfg.cells), "line_w": rng.choice(cfg.line_w),
             "font": rng.randrange(len(spec.FONTS)), "equip_font": rng.choice([13, 14, 15]),
             "valve_font": rng.choice([12, 13])}
    n_eq = rng.randint(*cfg.n_equipment)
    n_j = rng.randint(*cfg.n_junctions)
    crossing_cost = rng.uniform(*cfg.crossing_cost)

    # --- equipment ---
    equipment, used_tags = [], set()
    series = rng.choice([100, 200, 300])
    for _ in range(n_eq):
        pre = rng.choice(list(spec.EQUIP_TYPES))
        shape, sizes = spec.EQUIP_TYPES[pre]
        w, h = rng.choice(sizes)
        for _try in range(200):
            x = rng.randint(1, gw - w - 1)
            y = rng.randint(1, gh - h - 1)
            block = [(x + i, y + j) for i in range(-2, w + 2) for j in range(-2, h + 2)]
            if all(c not in grid.occ for c in block):
                break
        else:
            return None
        while True:
            tag = f"{pre}-{series + rng.randint(1, 99)}"
            if pre == "P" and rng.random() < 0.3:
                tag += rng.choice("AB")
            if tag not in used_tags:
                used_tags.add(tag); break
        e = Equipment(tag=tag, x=x, y=y, w=w, h=h, shape=shape)
        for i in range(w):
            for j in range(h):
                grid.occ[(x + i, y + j)] = "E"
        equipment.append(e)

    # --- junctions ---
    junctions = []
    for k in range(n_j):
        for _try in range(200):
            c = (rng.randint(1, gw - 2), rng.randint(1, gh - 2))
            nb = [(c[0] + i, c[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            if all(q not in grid.occ for q in nb):
                break
        else:
            return None
        grid.occ[c] = "J"
        grid.junction_used[c] = set()
        junctions.append(Junction(tag=f"J{k + 1}", x=c[0], y=c[1]))

    # --- topology ---
    nodes = [e.tag for e in equipment] + [j.tag for j in junctions]
    rng.shuffle(nodes)
    edges = set()
    for i in range(1, len(nodes)):
        a, b = nodes[i], nodes[rng.randrange(i)]
        edges.add(tuple(sorted((a, b))))
    jtags, eqtags = [j.tag for j in junctions], [e.tag for e in equipment]
    for jt in jtags:
        while sum(1 for e in edges if jt in e) < 3:
            edges.add(tuple(sorted((jt, rng.choice(eqtags)))))
    for _ in range(rng.randint(*cfg.extra_edges)):
        a, b = rng.sample(nodes, 2)
        edges.add(tuple(sorted((a, b))))
    edges = sorted(edges)          # sets of str are hash-randomised per process: sort for reproducibility
    rng.shuffle(edges)

    eq_by_tag = {e.tag: e for e in equipment}
    j_by_tag = {j.tag: j for j in junctions}
    used_ports = set()

    def terminals(tag):
        if tag in j_by_tag:
            j = j_by_tag[tag]
            return [((j.x, j.y), None, "J")]
        return [(c, d, "E") for c, d in _equip_ports(eq_by_tag[tag]) if c not in used_ports and grid.free(c)]

    pipes, crossings = [], []
    for (a, b) in edges:
        starts, goal_list = terminals(a), terminals(b)
        if not starts or not goal_list:
            raise RoutingError("no free ports")
        goals = {c: (("J", None) if k == "J" else ("E", d)) for c, d, k in goal_list}
        st_states = [(c, d, "P" if k == "E" else "J") for c, d, k in starts]
        path = _route(grid, st_states, goals, crossing_cost, cfg.turn_cost)
        cells = [c for c, _ in path]
        heads = [h for _, h in path]
        if len(cells) < 2:
            raise RoutingError("degenerate")
        for i, c in enumerate(cells):
            last = i == len(cells) - 1
            if (i == 0 and a in j_by_tag) or (last and b in j_by_tag):
                continue
            if i == 0 or last:
                grid.occ[c] = "B"; used_ports.add(c); continue
            din, dout = heads[i], heads[i + 1]
            if c in grid.occ:
                grid.occ[c] = "X"; crossings.append(c)
            elif din == dout:
                grid.occ[c] = "H" if din in "LR" else "V"
            else:
                grid.occ[c] = "B"
        if a in j_by_tag:
            grid.junction_used[cells[0]].add(heads[1])
        if b in j_by_tag:
            grid.junction_used[cells[-1]].add(OPP[heads[-1]])
        pipes.append(Pipe(idx=len(pipes), a=a, b=b, cells=cells,
                          a_dir=heads[0] if a in eq_by_tag else None,
                          b_dir=goals[cells[-1]][1] if b in eq_by_tag else None))

    for jt in jtags:
        if sum(1 for p in pipes if jt in (p.a, p.b)) < 3:
            return None

    # --- valves ---
    valves, vnum = [], rng.choice([1, 10, 100])
    iso_prefix = rng.choice(spec.VALVE_TAG_PREFIX["gate"])
    for p in pipes:
        k = rng.randint(*cfg.valves_per_pipe)
        cand = [i for i in range(1, len(p.cells) - 1) if grid.occ.get(p.cells[i]) in ("H", "V")]
        rng.shuffle(cand)
        chosen = []
        for i in cand:
            if len(chosen) >= k:
                break
            if any(abs(i - j) < 2 for j in chosen):
                continue
            chosen.append(i)
        for i in sorted(chosen):
            c = p.cells[i]
            heading = _dir(p.cells[i - 1], c)
            r = rng.random()
            kind = "check" if r < cfg.p_check else ("ball" if r < cfg.p_check + cfg.p_ball else "gate")
            prefix = "NRV" if kind == "check" else iso_prefix
            v = Valve(tag=f"{prefix}-{vnum}", pipe=p.idx, cell=c, orient=grid.occ[c],
                      closed=(kind != "check" and rng.random() < cfg.p_closed), kind=kind, ab_dir=heading,
                      flow_dir=(rng.choice([heading, OPP[heading]]) if kind == "check" else None))
            vnum += 1
            grid.occ[c] = "Q"
            valves.append(v)
            p.valves.append(v.tag)
    if sum(v.kind != "check" for v in valves) < 3:
        return None

    # --- instrument bubbles (distractors: no process connection) ---
    instruments = []
    straight = [(c, o) for c, o in grid.occ.items() if o in ("H", "V")]
    rng.shuffle(straight)
    want = rng.randint(*cfg.n_instruments)
    for c, o in straight:
        if len(instruments) >= want:
            break
        for d in (["U", "D"] if o == "H" else ["L", "R"]):
            dx, dy = DIRS[d]
            mid, cell = (c[0] + dx, c[1] + dy), (c[0] + 2 * dx, c[1] + 2 * dy)
            ring = [(cell[0] + i, cell[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            if grid.free(mid) and all(grid.free(q) for q in ring):
                grid.occ[mid] = "I"; grid.occ[cell] = "I"
                instruments.append(Instrument(tag=f"{rng.choice(spec.INSTRUMENT_TAGS)}", cell=cell,
                                              pipe_cell=c, d=OPP[d]))
                break

    if cfg.p_locked > 0:   # separate RNG stream: enabling locks never changes the v1 layouts
        lr = random.Random(seed * 7919 + 13)
        for v in valves:
            if v.kind != "check" and lr.random() < cfg.p_locked:
                v.locked = True
    if cfg.palettes != ("classic",):   # separate RNG stream again: layouts are identical across palettes
        style["palette"] = random.Random(seed * 104729 + 7).choice(cfg.palettes)
    return Plant(seed=seed, grid_w=gw, grid_h=gh, equipment=equipment, junctions=junctions, pipes=pipes,
                 valves=valves, crossings=crossings, instruments=instruments, style=style)


def _dir(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    for k, v in DIRS.items():
        if v == d:
            return k
    raise ValueError((a, b))

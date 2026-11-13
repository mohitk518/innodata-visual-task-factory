"""Procedural generator for synthetic P&ID-style isolation diagrams.

A Plant is a ground-truth graph (equipment, junctions, pipes with valves) together
with a grid layout. Pipes are routed orthogonally on a cell grid; they may cross other
pipes (drawn as a broken line, NOT a connection) but never overlap or touch otherwise.
"""
from __future__ import annotations

import heapq
import random
from dataclasses import dataclass, field, asdict
from typing import Optional

from . import spec

DIRS = {"R": (1, 0), "L": (-1, 0), "D": (0, 1), "U": (0, -1)}
OPP = {"R": "L", "L": "R", "U": "D", "D": "U"}


@dataclass
class Equipment:
    tag: str
    x: int  # top-left cell
    y: int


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
    orient: str  # "H" or "V"
    closed: bool


@dataclass
class Pipe:
    idx: int
    a: str  # node tag (equipment or junction)
    b: str
    cells: list  # list of (x, y) from a-side to b-side
    a_dir: Optional[str] = None  # for equipment ends: direction pointing OUT of the box into cells[0]
    b_dir: Optional[str] = None  # direction pointing OUT of the box into cells[-1]
    valves: list = field(default_factory=list)  # valve tags


@dataclass
class Plant:
    seed: int
    grid_w: int
    grid_h: int
    equipment: list
    junctions: list
    pipes: list
    valves: list
    crossings: list  # cells where two pipes cross without connecting

    # ---------- helpers ----------
    def valve(self, tag):
        return next(v for v in self.valves if v.tag == tag)

    def equipment_tags(self):
        return [e.tag for e in self.equipment]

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
        )

    def with_valve_states(self, closed: dict):
        """Copy of this plant with some valve states overridden (tag -> closed bool)."""
        d = self.to_dict()
        for v in d["valves"]:
            if v["tag"] in closed:
                v["closed"] = closed[v["tag"]]
        return Plant.from_dict(d)


@dataclass
class GenConfig:
    grid_w: int = 22
    grid_h: int = 15
    n_equipment: tuple = (5, 7)
    n_junctions: tuple = (1, 3)
    extra_edges: tuple = (1, 3)
    valves_per_pipe: tuple = (0, 2)
    p_closed: float = 0.35
    crossing_cost: float = 0.5  # lower -> more crossings (harder)
    turn_cost: float = 1.0


class RoutingError(Exception):
    pass


class _Grid:
    """Occupancy: E equipment, J junction, B bend/port (exclusive), H/V straight pipe, X crossing."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.occ = {}
        self.junction_used = {}  # (x,y) -> set of dirs used

    def inb(self, c):
        return 0 <= c[0] < self.w and 0 <= c[1] < self.h

    def free(self, c):
        return self.inb(c) and c not in self.occ


def _equip_ports(e: Equipment):
    n = spec.EQUIP_CELLS
    ports = []
    for i in range(n):
        ports.append(((e.x + i, e.y - 1), "U"))
        ports.append(((e.x + i, e.y + n), "D"))
        ports.append(((e.x - 1, e.y + i), "L"))
        ports.append(((e.x + n, e.y + i), "R"))
    return ports


def _route(grid: _Grid, starts, goals, cfg: GenConfig):
    """Dijkstra over (cell, heading). starts: list of (cell, heading, kind) where heading is the
    direction of travel when entering `cell`. For junction starts heading=None (cell is the junction).
    goals: dict mapping goal cell -> ('E', box_dir) or ('J', None)."""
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
        here = grid.occ.get(cell)
        crossing_here = kind == "X"
        for d, (dx, dy) in DIRS.items():
            if heading is not None and d == OPP[heading]:
                continue
            if crossing_here and d != heading:
                continue  # must go straight through a crossing
            if kind == "J":
                if d in grid.junction_used.get(cell, set()):
                    continue
            nxt = (cell[0] + dx, cell[1] + dy)
            if not grid.inb(nxt):
                continue
            turn = heading is not None and d != heading and kind != "J"
            step = 1.0 + (cfg.turn_cost if turn else 0.0)
            # goal?
            if nxt in goals:
                gk, gdir = goals[nxt]
                if gk == "J":
                    if OPP[d] in grid.junction_used.get(nxt, set()):
                        continue
                    nst = (nxt, d)
                    nc = cost + step
                    if nc < best.get(nst, 1e18):
                        best[nst] = nc; parent[nst] = st
                        return _backtrack(parent, nst)
                    continue
                else:  # equipment port cell: must be free
                    if not grid.free(nxt):
                        continue
                    nst = (nxt, d)
                    nc = cost + step
                    if nc < best.get(nst, 1e18):
                        best[nst] = nc; parent[nst] = st
                        return _backtrack(parent, nst)
                    continue
            o = grid.occ.get(nxt)
            if o is None:
                nkind = "F"
                extra = 0.0
            elif (o == "H" and d in "UD") or (o == "V" and d in "LR"):
                nkind = "X"
                extra = cfg.crossing_cost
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
    return path[::-1]  # list of (cell, heading)


def generate(seed: int, cfg: GenConfig = GenConfig(), max_tries: int = 200, accept=None) -> Plant:
    """Deterministic for a given (seed, cfg). `accept(plant) -> bool` lets callers reject
    layouts (e.g. the renderer could not place every tag legibly); the next attempt is tried."""
    for attempt in range(max_tries):
        rng = random.Random(seed * 1000 + attempt)
        try:
            plant = _generate_once(rng, cfg, seed)
        except RoutingError:
            continue
        if plant is not None and (accept is None or accept(plant)):
            return plant
    raise RuntimeError(f"could not generate plant for seed {seed}")


def _generate_once(rng: random.Random, cfg: GenConfig, seed: int) -> Optional[Plant]:
    grid = _Grid(cfg.grid_w, cfg.grid_h)
    n = spec.EQUIP_CELLS
    n_eq = rng.randint(*cfg.n_equipment)
    n_j = rng.randint(*cfg.n_junctions)

    # --- place equipment with clearance ---
    equipment = []
    counters = {}
    for _ in range(n_eq):
        for _try in range(200):
            x = rng.randint(1, cfg.grid_w - n - 1)
            y = rng.randint(1, cfg.grid_h - n - 1)
            block = [(x + i, y + j) for i in range(-2, n + 2) for j in range(-2, n + 2)]
            if all(c not in grid.occ for c in block):
                break
        else:
            return None
        pre = rng.choice(spec.EQUIP_PREFIXES)
        counters[pre] = counters.get(pre, 0) + 1
        e = Equipment(tag=f"{pre}-{100 + counters[pre]}", x=x, y=y)
        for i in range(n):
            for j in range(n):
                grid.occ[(x + i, y + j)] = "E"
        equipment.append(e)

    # --- place junctions ---
    junctions = []
    for k in range(n_j):
        for _try in range(200):
            c = (rng.randint(1, cfg.grid_w - 2), rng.randint(1, cfg.grid_h - 2))
            nb = [(c[0] + i, c[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            if all(q not in grid.occ for q in nb):
                break
        else:
            return None
        grid.occ[c] = "J"
        grid.junction_used[c] = set()
        junctions.append(Junction(tag=f"J{k + 1}", x=c[0], y=c[1]))

    # --- topology: spanning tree + extras; junctions need degree >= 3 ---
    nodes = [e.tag for e in equipment] + [j.tag for j in junctions]
    rng.shuffle(nodes)
    edges = set()
    for i in range(1, len(nodes)):
        a, b = nodes[i], nodes[rng.randrange(i)]
        edges.add(tuple(sorted((a, b))))
    jtags = [j.tag for j in junctions]
    eqtags = [e.tag for e in equipment]
    for jt in jtags:
        while sum(1 for e in edges if jt in e) < 3:
            other = rng.choice(eqtags)
            edges.add(tuple(sorted((jt, other))))
    for _ in range(rng.randint(*cfg.extra_edges)):
        a, b = rng.sample(nodes, 2)
        edges.add(tuple(sorted((a, b))))
    edges = list(edges)
    rng.shuffle(edges)

    eq_by_tag = {e.tag: e for e in equipment}
    j_by_tag = {j.tag: j for j in junctions}
    used_ports = set()

    def terminals(tag):
        if tag in j_by_tag:
            j = j_by_tag[tag]
            return [((j.x, j.y), None, "J")]
        out = []
        for cell, d in _equip_ports(eq_by_tag[tag]):
            if cell in used_ports or not grid.free(cell):
                continue
            out.append((cell, d, "E"))
        return out

    pipes = []
    crossings = []
    for (a, b) in edges:
        starts = terminals(a)
        goal_list = terminals(b)
        if not starts or not goal_list:
            raise RoutingError("no free ports")
        goals = {}
        for cell, d, kind in goal_list:
            goals[cell] = ("J", None) if kind == "J" else ("E", d)
        # equipment starts: heading = outward dir, the cell itself is the port (free)
        st_states = [(c, d, "P" if k == "E" else "J") for c, d, k in starts]
        path = _route(grid, st_states, goals, cfg)
        cells = [c for c, _ in path]
        heads = [h for _, h in path]
        if len(cells) < 2:
            raise RoutingError("degenerate")
        # direction at b end out of the box
        b_dir = goals[cells[-1]][1] if goals[cells[-1]][0] == "E" else None
        a_dir = heads[0] if a in eq_by_tag else None
        # mark occupancy
        for i, c in enumerate(cells):
            is_end = i == 0 or i == len(cells) - 1
            if (i == 0 and a in j_by_tag) or (i == len(cells) - 1 and b in j_by_tag):
                continue  # junction cell
            if is_end:
                grid.occ[c] = "B"
                used_ports.add(c)
                continue
            din = heads[i]
            dout = heads[i + 1]
            if c in grid.occ:  # crossing
                grid.occ[c] = "X"
                crossings.append(c)
            elif din == dout:
                grid.occ[c] = "H" if din in "LR" else "V"
            else:
                grid.occ[c] = "B"
        if a in j_by_tag:
            grid.junction_used[cells[0]].add(heads[1])
        if b in j_by_tag:
            grid.junction_used[cells[-1]].add(OPP[heads[-1]])
        pipes.append(Pipe(idx=len(pipes), a=a, b=b, cells=cells, a_dir=a_dir,
                          b_dir=(OPP[b_dir] if b_dir else None)))

    # b_dir stored as direction out of the box (box -> cell); goals stored the port's outward dir
    for p in pipes:
        if p.b in eq_by_tag:
            p.b_dir = OPP[p.b_dir]  # undo: keep outward direction

    # junction sanity: degree >= 3 so a dot always means a real branch
    for jt in jtags:
        if sum(1 for p in pipes if jt in (p.a, p.b)) < 3:
            return None

    # --- valves ---
    valves = []
    vcount = 0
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
            vcount += 1
            c = p.cells[i]
            v = Valve(tag=f"XV-{vcount}", pipe=p.idx, cell=c, orient=grid.occ[c],
                      closed=rng.random() < cfg.p_closed)
            grid.occ[c] = "Q"  # valve cell (exclusive)
            valves.append(v)
            p.valves.append(v.tag)
    if len(valves) < 3:
        return None

    return Plant(seed=seed, grid_w=cfg.grid_w, grid_h=cfg.grid_h, equipment=equipment,
                 junctions=junctions, pipes=pipes, valves=valves, crossings=crossings)

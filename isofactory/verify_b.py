"""Second, independently written checker for the P&ID domain ("checker B").

Deliberately different from verify_raster.py (checker A) and sharing none of its code; the only shared module is spec.py,
which is the PUBLIC drawing standard (palette colours, symbol size). Differences in method:
  * pixels are classified by nearest palette colour (A thresholds per colour channel);
  * valves are found by TEMPLATE MATCHING (FFT correlation with synthetic bow-tie / check-valve templates built from the
    legend geometry, penalising extra pixels); A uses connected components + morphology;
  * nets are connected components of the pipe-colour mask, equipment are closed blue outlines, valves attach to nets by
    probing the pixels just beyond the symbol along its axis; A builds a pixel adjacency graph with crossing bridges;
  * semantics are re-implemented from the question text with plain BFS / 0-1 Dijkstra over an explicit graph.
Input: PNG + question + palette name + legend flag only.
"""
from __future__ import annotations

import heapq
import re
from collections import deque

import numpy as np
import pytesseract
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

from . import spec

A_, W_ = spec.VALVE_HALF, spec.VALVE_HALF_W
CLASSES = ["bg", "pipe", "equip", "valve", "tag", "instr", "lock"]
_TEMPLATES = None


def _templates():
    """name -> (bool mask, meta). Built from the legend geometry only."""
    global _TEMPLATES
    if _TEMPLATES is not None:
        return _TEMPLATES
    size, c = 2 * A_ + 7, A_ + 3
    out = {}

    def canvas():
        im = Image.new("L", (size, size), 0)
        return im, ImageDraw.Draw(im)

    for orient in "HV":
        def P(u, n):
            return (c + u, c + n) if orient == "H" else (c + n, c + u)
        for filled in (False, True):
            for kind in ("gate", "ball"):
                im, d = canvas()
                for tri in ([P(-A_, -W_), P(-A_, W_), P(0, 0)], [P(A_, -W_), P(A_, W_), P(0, 0)]):
                    d.polygon(tri, fill=255 if filled else 0, outline=255, width=2)
                if kind == "ball":
                    d.ellipse([c - 4, c - 4, c + 4, c + 4], fill=255 if filled else 0, outline=255, width=2)
                out[(kind, orient, filled, 0)] = np.asarray(im) > 0
        for s in (1, -1):
            im, d = canvas()
            d.polygon([P(-A_ * s, -W_), P(-A_ * s, W_), P(8 * s, 0)], fill=255, outline=255)
            d.polygon([P(8 * s, -W_), P(A_ * s, -W_), P(A_ * s, W_), P(8 * s, W_)], fill=255, outline=255)
            out[("check", orient, True, s)] = np.asarray(im) > 0
    _TEMPLATES = out
    return out


def _classify(rgb, palette):
    pal = spec.PALETTES[palette]
    cols = np.array([pal[k] for k in CLASSES], dtype=float)
    d = np.abs(rgb[:, :, None, :] - cols[None, None]).sum(-1)
    cls, dist = d.argmin(-1), d.min(-1)
    cls = np.where(dist < 60, cls, -1)
    return cls, np.array(pal["bg"], dtype=float)


def _ink(rgb, bg):
    """Dark text on white for OCR, whatever the palette: distance from the page colour."""
    dist = np.abs(rgb - bg).sum(-1)
    return (255 - np.clip(dist * 1.2, 0, 255)).astype(np.uint8)


_FIX = str.maketrans("ILO", "110")


def _norm(t, kind):
    """Repair typical OCR slips using the public tag format (spec: prefix-NNN, pumps may end in A/B; valves XV/HV/NRV/V-N)."""
    t2 = re.sub(r"[^A-Z0-9]", "", t)
    if kind == "valve":
        m = re.fullmatch(r"(XV|HV|NRV|V)([0-9ILO]+)", t2)
        return f"{m[1]}-{m[2].translate(_FIX)}" if m else ""
    m = re.fullmatch(r"(TK|[CDEFPR])([0-9ILO]{3})([0-9A-Z]?)", t2)
    if not m:
        return ""
    tail = m[3]
    if tail.isdigit():
        tail = {"6": "B", "8": "B", "4": "A", "0": "D"}.get(tail, "") if m[1] == "P" else ""
    elif m[1] != "P":
        tail = ""
    return f"{m[1]}-{m[2].translate(_FIX)}{tail}"


def _votes(rgb, bg, box, rx, kind=None):
    """All valid readings over all OCR variants, with counts (used to resolve duplicate tags)."""
    from collections import Counter
    y0, y1, x0, x1 = box
    y0, x0 = max(0, y0), max(0, x0)
    crop = Image.fromarray(_ink(rgb[y0:y1, x0:x1], bg))
    c = Counter()
    for scale, thr in ((4, None), (4, 150), (6, None), (3, None), (5, 190), (8, None), (2, None)):
        im = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
        if thr:
            im = im.point(lambda v, t=thr: 255 if v > t else 0)
        im = Image.fromarray(np.pad(np.asarray(im), 12, constant_values=255))
        t = pytesseract.image_to_string(im, config="--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ-0123456789").strip().replace(" ", "")
        if re.fullmatch(rx, t):
            c[t] += 1
        elif kind:
            n = _norm(t, kind)
            if n and re.fullmatch(rx, n):
                c[n] += 1
    return c


def _read(rgb, bg, box, rx, kind=None):
    """Most frequent valid reading over OCR variants (ties: first seen). Variants with the character whitelist come first;
    variants without it are added because the whitelist makes Tesseract return nothing for some 6/8 glyphs (diagnosed on seed 98000)."""
    from collections import Counter
    y0, y1, x0, x1 = box
    y0, x0 = max(0, y0), max(0, x0)
    crop = Image.fromarray(_ink(rgb[y0:y1, x0:x1], bg))
    wl = "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ-0123456789"
    votes, order = Counter(), []
    for cfg in (wl, ""):
        for scale, thr in ((4, None), (4, 150), (6, None), (3, None), (5, 190)):
            im = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
            if thr:
                im = im.point(lambda v, t=thr: 255 if v > t else 0)
            im = Image.fromarray(np.pad(np.asarray(im), 12, constant_values=255))
            t = pytesseract.image_to_string(im, config=("--psm 7 " + cfg).strip()).strip().replace(" ", "")
            r = t if re.fullmatch(rx, t) else (_norm(t, kind) if kind else "")
            if r and re.fullmatch(rx, r):
                if r not in votes:
                    order.append(r)
                votes[r] += 1
    return max(order, key=lambda r: (votes[r], -order.index(r))) if order else ""


class CheckerB:
    def __init__(self, path_or_img, palette="classic"):
        img = Image.open(path_or_img) if isinstance(path_or_img, str) else path_or_img
        self.rgb = np.asarray(img.convert("RGB")).astype(float)
        self.cls, self.bg = _classify(self.rgb, palette)
        self.warn = []
        self._valves()
        self._nets()
        self._equipment()
        self._attach()

    # ---- valves by template matching
    def _valves(self):
        V = (self.cls == CLASSES.index("valve")).astype(float)
        found = []
        for key, T in _templates().items():
            tf = T.astype(float)
            corr = fftconvolve(V, tf[::-1, ::-1], mode="same")
            win = ndi.uniform_filter(V, size=T.shape) * T.size
            score = (corr - (win - corr)) / tf.sum()
            ys, xs = np.where(score > 0.72)
            for y, x in zip(ys, xs):
                found.append((float(score[y, x]), key, int(y), int(x)))
        found.sort(reverse=True)
        kept = []
        for sc, key, y, x in found:
            if all(abs(y - k[2]) > 12 or abs(x - k[3]) > 12 for k in kept):
                kept.append((sc, key, y, x))
        self.valves = []
        for sc, (kind, orient, filled, s), y, x in kept:
            self.valves.append({"kind": kind, "orient": orient, "filled": filled, "s": s, "c": (y, x), "tag": None,
                                "locked": False, "score": sc})

    # ---- nets of pipe-coloured pixels
    def _nets(self):
        P = self.cls == CLASSES.index("pipe")
        net, n = ndi.label(P, structure=np.ones((3, 3)))
        parent = list(range(n + 1))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        # crossings: a vertical pipe is drawn broken around a horizontal one (legend: "pipes cross WITHOUT connecting").
        # Scan every column for  pipe | gap | thin perpendicular run | gap | pipe  and join the two vertical pieces only.
        for x in range(P.shape[1]):
            col = P[:, x]
            if not col.any():
                continue
            idx = np.flatnonzero(np.diff(np.concatenate(([0], col.astype(np.int8), [0]))))
            runs = list(zip(idx[0::2], idx[1::2]))          # [start, end) of consecutive pipe pixels
            for (a0, a1), (b0, b1), (c0, c1) in zip(runs, runs[1:], runs[2:]):
                if 2 <= b0 - a1 <= 9 and 2 <= c0 - b1 <= 9 and (b1 - b0) <= 5 and (a1 - a0) >= 6 and (c1 - c0) >= 6:
                    la, lb, lc = net[a1 - 1, x], net[b0, x], net[c0, x]
                    if la and lc and lb and find(la) != find(lc):
                        parent[find(la)] = find(lc)
        lut = np.array([find(i) for i in range(n + 1)])
        self.net = lut[net]
        self.n_nets = int(self.net.max())

    # ---- equipment outlines + names
    def _equipment(self):
        E = self.cls == CLASSES.index("equip")
        lab, n = ndi.label(E, structure=np.ones((3, 3)))
        self.eq_lab = np.zeros_like(lab)
        self.equip = {}
        k = 0
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if min(h, w) < 30:
                continue
            k += 1
            self.eq_lab[lab == i] = k
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            tag = self._read_inside((y0, y1, x0, x1), E, lab, i)
            if not tag:
                self.warn.append(f"equipment OCR failed at {(y0, x0)}")
            self.equip[k] = tag

    def _read_inside(self, box, E, lab, own):
        """Equipment name: the equipment-coloured pixels inside the outline that are NOT part of the outline itself."""
        y0, y1, x0, x1 = box
        sub = (E & (lab != own))[y0 + 3:y1 - 3, x0 + 3:x1 - 3]
        ys, xs = np.where(sub)
        if len(ys) < 10:
            return ""
        crop = self.rgb[y0 + 3 + ys.min() - 3:y0 + 3 + ys.max() + 4, x0 + 3 + xs.min() - 3:x0 + 3 + xs.max() + 4]
        return _read(crop, self.bg, (0, crop.shape[0], 0, crop.shape[1]), r"[A-Z]{1,2}-\d+[A-Z]?", "equip")

    # ---- valve tags, locks, valve-to-node attachment
    def _attach(self):
        T = self.cls == CLASSES.index("tag")
        words, n = ndi.label(ndi.binary_dilation(T, structure=np.ones((3, 7)), iterations=1), structure=np.ones((3, 3)))
        taken = set()
        cand = []
        for i, sl in enumerate(ndi.find_objects(words), 1):
            if (sl[1].stop - sl[1].start) < 14:
                continue
            cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
            for vi, v in enumerate(self.valves):
                cand.append((np.hypot(cy - v["c"][0], cx - v["c"][1]), i, vi, sl))
        # globally optimal word-to-valve assignment (a label can sit nearer to the neighbouring valve)
        from scipy.optimize import linear_sum_assignment
        wid = sorted({c[1] for c in cand})
        if wid and self.valves:
            slc = {c[1]: c[3] for c in cand}
            cost = np.full((len(wid), len(self.valves)), 1e6)
            for dist, i, vi, sl in cand:
                if dist <= 70:
                    cost[wid.index(i), vi] = dist
            for r, c in zip(*linear_sum_assignment(cost)):
                if cost[r, c] >= 1e6:
                    continue
                sl = slc[wid[r]]
                tag = _read(self.rgb, self.bg, (sl[0].start - 2, sl[0].stop + 2, sl[1].start - 2, sl[1].stop + 2), r"(XV|HV|V|NRV)-\d+", "valve")
                self.valves[c]["tag"] = tag or None
                if not tag:
                    self.warn.append("valve tag OCR failed")
        # two words read as the same tag: re-read both with every OCR variant and give each word a distinct tag
        from collections import Counter
        from scipy.optimize import linear_sum_assignment as _lsa
        tags = [v["tag"] for v in self.valves if v["tag"]]
        dup = {t for t, k in Counter(tags).items() if k > 1}
        if dup:
            vs = [(v, slc[wid[r]]) for r, c in zip(*linear_sum_assignment(cost)) if cost[r, c] < 1e6 for v in [self.valves[c]]]
            vs = [(v, sl) for v, sl in vs if v["tag"] in dup]
            vote = [_votes(self.rgb, self.bg, (sl[0].start - 2, sl[0].stop + 2, sl[1].start - 2, sl[1].stop + 2),
                           r"(XV|HV|V|NRV)-\d+", "valve") for v, sl in vs]
            used = {t for t in tags if t not in dup}
            names = sorted({t for c in vote for t in c if t not in used})
            if names and len(names) >= len(vs):
                M = np.array([[-c.get(n, 0) for n in names] for c in vote], dtype=float)
                for i, j in zip(*_lsa(M)):
                    if M[i, j] < 0:
                        vs[i][0]["tag"] = names[j]
        L = self.cls == CLASSES.index("lock")
        ll, ln = ndi.label(L, structure=np.ones((3, 3)))
        for i, sl in enumerate(ndi.find_objects(ll), 1):
            cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
            best = min(self.valves, key=lambda v: np.hypot(cy - v["c"][0], cx - v["c"][1]), default=None)
            if best is not None and np.hypot(cy - best["c"][0], cx - best["c"][1]) < 32:
                best["locked"] = True
        for v in self.valves:
            y, x = v["c"]
            s = v["s"] or 1
            probe = [(0, -s * (A_ + 4)), (0, s * (A_ + 4))] if v["orient"] == "H" else [(-s * (A_ + 4), 0), (s * (A_ + 4), 0)]
            v["ends"] = [self._node_at(y + dy, x + dx) for dy, dx in probe]
            if None in v["ends"]:
                self.warn.append(f"valve {v['tag']} not attached on both sides")

    def _node_at(self, y, x):
        for r in (0, 1, 2, 3):
            ys, xs = slice(max(0, y - r), y + r + 1), slice(max(0, x - r), x + r + 1)
            e = self.eq_lab[ys, xs].max()
            if e:
                return ("E", int(e))
            n = self.net[ys, xs].max()
            if n:
                return ("N", int(n))
        return None

    # ---- graph
    def _graph(self, flipped, force_closed=()):
        adj = {}     # directed adjacency: u -> list of (v, valve or None)

        def add(u, v, valve=None):
            adj.setdefault(u, []).append((v, valve))
        # pipe nets touching an equipment outline are joined to it (both directions)
        touch = ndi.binary_dilation(self.eq_lab > 0, structure=np.ones((3, 3)), iterations=2)
        pairs = set(zip(self.net[touch & (self.net > 0)].tolist(), self.eq_lab_at_touch()))
        for n_, e_ in pairs:
            if e_:
                add(("N", n_), ("E", e_)); add(("E", e_), ("N", n_))
        for v in self.valves:
            a, b = v["ends"]
            if a is None or b is None:
                continue
            closed = self._closed(v, flipped) or v["tag"] in force_closed
            v["_closed"] = closed
            if v["kind"] == "check":
                add(a, b, v)             # ends[0] is the tail side, ends[1] the head side
            elif not closed:
                add(a, b, v); add(b, a, v)
        return adj

    def eq_lab_at_touch(self):
        # for every pipe pixel next to an equipment outline, the outline's id (nearest within 2 px)
        d = ndi.maximum_filter(self.eq_lab, size=5)
        touch = ndi.binary_dilation(self.eq_lab > 0, structure=np.ones((3, 3)), iterations=2)
        return d[touch & (self.net > 0)].tolist()

    @staticmethod
    def _closed(v, flipped):
        if v["kind"] == "check":
            return False
        return v["filled"] != bool(flipped)       # standard: solid = CLOSED; flipped: solid = OPEN

    def _bfs(self, adj, src):
        seen, dq = {src}, deque([src])
        while dq:
            u = dq.popleft()
            for v, _ in adj.get(u, ()):
                if v not in seen:
                    seen.add(v); dq.append(v)
        return seen

    def _eq(self, tag):
        for k, t in self.equip.items():
            if t == tag:
                return ("E", k)
        return None

    def _undirected(self, flipped, removed=()):
        """Connectivity for maintenance: check valves pass both ways, closed (or just-closed) isolation valves block."""
        adj = {}
        def add(u, v):
            adj.setdefault(u, []).append((v, None))
        for u, lst in self._graph(flipped).items():
            for v, valve in lst:
                if valve is None:
                    add(u, v); add(v, u)
        for v in self.valves:
            a, b = v["ends"]
            if a is None or b is None:
                continue
            if v["kind"] == "check" or (not self._closed(v, flipped) and v["tag"] not in removed):
                add(a, b); add(b, a)
        return adj

    def _min_closed(self, A, B, flipped):
        """0-1 Dijkstra: fewest closed isolation valves on any connection between A and B (inf if none)."""
        dist = {A: 0}
        pq = [(0, 0, A)]
        cnt = 0
        edges = {}
        for u, lst in self._graph(flipped).items():
            for v, valve in lst:
                if valve is None:
                    edges.setdefault(u, []).append((v, 0)); edges.setdefault(v, []).append((u, 0))
        for v in self.valves:
            a, b = v["ends"]
            if a is None or b is None:
                continue
            w = 1 if (v["kind"] != "check" and self._closed(v, flipped)) else 0
            edges.setdefault(a, []).append((b, w)); edges.setdefault(b, []).append((a, w))
        while pq:
            d, _, u = heapq.heappop(pq)
            if d > dist.get(u, 1e9):
                continue
            for v, w in edges.get(u, ()):
                nd = d + w
                if nd < dist.get(v, 1e9):
                    dist[v] = nd; cnt += 1; heapq.heappush(pq, (nd, cnt, v))
        return dist.get(B, float("inf"))

    # ---- questions
    def answer_question(self, q, legend="standard"):
        fl = legend == "flipped"
        eq = re.findall(r"\b((?:TK|[PCEFRD])-\d+[A-Z]?)\b", q)
        if q.startswith("With every valve in the position shown, can fluid flow from"):
            a, b = self._eq(eq[0]), self._eq(eq[1])
            return None if None in (a, b) else ("yes" if b in self._bfs(self._graph(fl), a) else "no")
        if q.startswith("With every valve in the position shown, list every piece"):
            a = self._eq(eq[0])
            if a is None:
                return None
            reach = self._bfs(self._graph(fl), a)
            return sorted(self.equip[k] for t, k in reach if t == "E" and (t, k) != a)
        if q.startswith("Suppose valve"):
            vt = re.search(r"valve ((?:XV|HV|V|NRV)-\d+)", q).group(1)
            a, b = self._eq(eq[0]), self._eq(eq[1])
            return None if None in (a, b) else ("yes" if b in self._bfs(self._graph(fl, force_closed=(vt,)), a) else "no")
        if q.startswith("For maintenance, is"):
            tgt, src = self._eq(eq[0]), self._eq(eq[1])
            return None if None in (src, tgt) else ("yes" if tgt not in self._bfs(self._undirected(fl), src) else "no")
        if q.startswith("For maintenance, does every connection"):
            a, b = self._eq(eq[0]), self._eq(eq[1])
            return None if None in (a, b) else ("yes" if self._min_closed(a, b, fl) >= 2 else "no")
        if "must be isolated from" in q:
            a, b = self._eq(eq[0]), self._eq(eq[1])
            if None in (a, b):
                return None
            skip_locked = "lock square must not be operated" in q
            out = []
            for v in self.valves:
                if v["kind"] == "check" or self._closed(v, fl) or v["tag"] is None or (skip_locked and v["locked"]):
                    continue
                if b not in self._bfs(self._undirected(fl, removed=(v["tag"],)), a):
                    out.append(v["tag"])
            return sorted(out)
        return None

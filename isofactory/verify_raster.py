"""Independent answer verification from pixels.

Reads only the PNG and the public drawing standard (spec.py). It never sees the
generator's graph, so agreement between this parser and the generator's ground truth is
evidence that (a) the renderer drew what the graph says and (b) the image alone holds
enough evidence to answer every question.
"""
from __future__ import annotations

from collections import defaultdict, deque

import numpy as np
import pytesseract
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment

from . import spec

RUN = 11                              # min straight run to count as a pipe stroke
BRIDGE = 2 * spec.CROSS_GAP + 3       # closes crossing gaps but not valve gaps (2*VALVE_HALF)
EIGHT = np.ones((3, 3), bool)


class RasterPlant:
    def __init__(self, path_or_img):
        img = Image.open(path_or_img) if isinstance(path_or_img, str) else path_or_img
        self.rgb = np.asarray(img.convert("RGB")).astype(int)
        self.adj = defaultdict(set)
        self.valve_nodes = {}   # tag -> node
        self.valve_closed = {}  # tag -> bool
        self.equipment = []
        self.warnings = []
        self._parse()

    # ------------------------------------------------------------------ parsing
    def _parse(self):
        r, g, b = self.rgb[..., 0], self.rgb[..., 1], self.rgb[..., 2]
        black = (r < 80) & (g < 80) & (b < 80)
        red = (r > 150) & (g < 80) & (b < 80)
        blue = (b > 150) & (r < 100) & (g < 130)
        gray = (abs(r - g) < 14) & (abs(g - b) < 14) & (r > 60) & (r < 225) & ~black

        H = ndi.binary_opening(black, structure=np.ones((1, RUN), bool))
        V = ndi.binary_opening(black, structure=np.ones((RUN, 1), bool))
        Vb = ndi.binary_closing(V, structure=np.ones((BRIDGE, 1), bool)) | V
        hlab, nh = ndi.label(H, EIGHT)
        vlab, nv = ndi.label(Vb, EIGHT)

        def node_h(i): return ("h", int(i))
        def node_v(i): return ("v", int(i))

        # stroke-to-stroke connections: original vertical pixels overlapping horizontal ones
        both = V & H
        for hv, vv in set(zip(hlab[both].tolist(), vlab[both].tolist())):
            if hv and vv:
                self._edge(node_h(hv), node_v(vv))

        def touching(mask, grow=2):
            d = ndi.binary_dilation(mask, structure=EIGHT, iterations=grow)
            out = set()
            out.update(node_h(i) for i in np.unique(hlab[d & H]) if i)
            out.update(node_v(i) for i in np.unique(vlab[d & Vb]) if i)
            return out

        # ---- valves ----
        vl, nvl = ndi.label(red, EIGHT)
        valves = []
        for k, sl in enumerate(ndi.find_objects(vl), start=1):
            m = vl[sl] == k
            if m.sum() < 25:
                continue
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            cx, cy = (x0 + x1 - 1) / 2, (y0 + y1 - 1) / 2
            horiz = (x1 - x0) >= (y1 - y0)
            off = spec.VALVE_HALF * 0.6
            pts = [(cx - off, cy), (cx + off, cy)] if horiz else [(cx, cy - off), (cx, cy + off)]
            fill = np.mean([red[int(round(py)) - 1:int(round(py)) + 2, int(round(px)) - 1:int(round(px)) + 2].mean()
                            for px, py in pts])
            full = np.zeros_like(red)
            full[sl] = m
            nbrs = touching(full)
            if len(nbrs) != 2:
                self.warnings.append(f"valve at ({cx:.0f},{cy:.0f}) touches {len(nbrs)} strokes")
            valves.append({"c": (cx, cy), "closed": bool(fill > 0.5), "nbrs": nbrs})

        # ---- valve tags (gray text) -> nearest valve via optimal assignment ----
        words_mask = ndi.binary_dilation(gray, structure=np.ones((5, 9), bool))
        wl, nw = ndi.label(words_mask)
        words = []
        for k, sl in enumerate(ndi.find_objects(wl), start=1):
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            if (x1 - x0) < 15:
                continue
            txt = _ocr(self.rgb[y0:y1, x0:x1], "XV-0123456789")
            if txt.startswith("XV-") and txt[3:].isdigit():
                words.append({"tag": txt, "c": ((x0 + x1) / 2, (y0 + y1) / 2)})
            else:
                self.warnings.append(f"unreadable valve tag OCR={txt!r}")
        if valves and words:
            cost = np.array([[np.hypot(v["c"][0] - w["c"][0], v["c"][1] - w["c"][1]) for w in words] for v in valves])
            ri, ci = linear_sum_assignment(cost)
            for i, j in zip(ri, ci):
                tag = words[j]["tag"]
                node = ("valve", tag)
                self.valve_nodes[tag] = node
                self.valve_closed[tag] = valves[i]["closed"]
                for n in valves[i]["nbrs"]:
                    self._edge(node, n)
        if len(words) != len(valves):
            self.warnings.append(f"{len(valves)} valve symbols but {len(words)} valve tags")

        # ---- equipment boxes ----
        bl, nb = ndi.label(blue, EIGHT)
        for k, sl in enumerate(ndi.find_objects(bl), start=1):
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            if (x1 - x0) < 50 or (y1 - y0) < 50:
                continue  # text glyphs
            tag = _ocr(self.rgb[y0 + 5:y1 - 5, x0 + 5:x1 - 5], "TKPERC-0123456789")
            if not tag:
                self.warnings.append("unreadable equipment tag")
                continue
            m = np.zeros_like(blue)
            m[sl] = bl[sl] == k
            node = ("eq", tag)
            self.equipment.append(tag)
            for n in touching(m):
                self._edge(node, n)

    def _edge(self, a, b):
        self.adj[a].add(b)
        self.adj[b].add(a)

    # ------------------------------------------------------------------ semantics
    def _reach(self, src, closed_override=None):
        closed = dict(self.valve_closed)
        if closed_override:
            closed.update(closed_override)
        start = ("eq", src)
        seen, q = {start}, deque([start])
        while q:
            u = q.popleft()
            for w in self.adj[u]:
                if w in seen:
                    continue
                if w[0] == "valve" and closed.get(w[1], True):
                    continue
                seen.add(w)
                q.append(w)
        return {n[1] for n in seen if n[0] == "eq"}

    def connected(self, a, b, closed_override=None):
        return b in self._reach(a, closed_override)

    def connected_equipment(self, a, closed_override=None):
        return sorted(self._reach(a, closed_override) - {a})

    def single_isolation_valves(self, a, b):
        if not self.connected(a, b):
            return []
        out = [t for t, c in self.valve_closed.items() if not c and not self.connected(a, b, {t: True})]
        return sorted(out, key=lambda t: int(t.split("-")[1]))

    def answer(self, task):
        f, m = task["family"], task["meta"]
        if f == "reach":
            return "yes" if self.connected(m["a"], m["b"]) else "no"
        if f == "component":
            return self.connected_equipment(m["a"])
        if f == "whatif":
            return "yes" if self.connected(m["a"], m["b"], {m["hypothetical_valve"]: True}) else "no"
        if f == "isolate":
            return self.single_isolation_valves(m["a"], m["b"])
        raise ValueError(f)


def _ocr(rgb_crop, whitelist):
    crop = np.asarray(rgb_crop, dtype=np.uint8)
    gray = Image.fromarray(crop).convert("L")
    gray = gray.resize((gray.width * 4, gray.height * 4), Image.LANCZOS)
    gray = gray.point(lambda p: 0 if p < 200 else 255)
    pad = Image.new("L", (gray.width + 40, gray.height + 40), 255)
    pad.paste(gray, (20, 20))
    txt = pytesseract.image_to_string(pad, config=f"--psm 7 -c tessedit_char_whitelist={whitelist}")
    return txt.strip().replace(" ", "")

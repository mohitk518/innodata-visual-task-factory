"""Independent pixel checker for the single-line-diagram domain.

Inputs: the PNG, the question text and the public legend only. It never reads the plant graph, the metadata or the stored
answer, and it does not import the generator's solver (the semantics are re-implemented below from the written rules).
Pipeline: colour masks -> devices (blue breakers, orange isolators, green earth switches, fill = state per legend) ->
nets = connected components of the black conductor mask -> sources (circle outlines), loads (rectangle outlines + OCR of
their name), device tags by OCR -> graph -> answer.
"""
from __future__ import annotations

import re
from collections import Counter

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from .verify_raster import _ocr

COL = {"breaker": (0, 70, 200), "isolator": (230, 120, 0), "earth": (0, 140, 60)}
_RX = {"load": re.compile(r"L-\d+"), "dev": re.compile(r"(CB|DS|ES)-\d+")}


def _near(rgb, c, tol=60):
    return (np.abs(rgb - np.array(c)).sum(-1) < tol)


def _read(rgb, box, kind, cache):
    y0, y1, x0, x1 = box
    key = (kind, box)
    if key in cache:
        return cache[key]
    crop = rgb[max(0, y0):y1, max(0, x0):x1]
    if kind == "dev":      # tags are grey text: drop black conductors and coloured device pixels that fall in the crop
        spread = crop.max(-1) - crop.min(-1)
        keep = (spread < 40) & (crop.min(-1) > 70)
        crop = np.where(keep[..., None], crop, 255)
    best = ""
    for kw in (dict(), dict(thresh=None), dict(thresh=None, scale=6), dict(thresh=170), dict(thresh=225)):
        t = _ocr(crop, "ABCDEFGHIJKLMNOPQRSTUVWXYZ-0123456789", **kw)
        if _RX[kind].fullmatch(t):
            best = t
            break
    cache[key] = best
    return best


class RasterSLD:
    def __init__(self, path_or_img, legend="standard"):
        img = Image.open(path_or_img) if isinstance(path_or_img, str) else path_or_img
        self.rgb = np.asarray(img.convert("RGB")).astype(int)
        self.legend = legend
        self._ocr = {}
        black = (self.rgb.max(-1) < 70)
        self.lab, n = ndi.label(black, structure=np.ones((3, 3)))
        self.devs = []
        for kind, c in COL.items():
            m = _near(self.rgb, c)
            lab, k = ndi.label(m, structure=np.ones((3, 3)))
            for i, sl in enumerate(ndi.find_objects(lab), 1):
                h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
                if not (12 <= h <= 24 and 12 <= w <= 24):
                    continue
                cy, cx = (sl[0].start + sl[0].stop) // 2, (sl[1].start + sl[1].stop) // 2
                centre = self.rgb[cy - 2:cy + 3, cx - 2:cx + 3].reshape(-1, 3).mean(0)
                filled = bool(np.abs(centre - np.array(c)).sum() < 90)
                closed = filled if legend == "standard" else (not filled)
                ring = set()
                pad = 4
                for yy, xx in ((slice(sl[0].start - pad, sl[0].start - 1), slice(cx - 1, cx + 2)),
                               (slice(sl[0].stop + 1, sl[0].stop + pad), slice(cx - 1, cx + 2)),
                               (slice(cy - 1, cy + 2), slice(sl[1].start - pad, sl[1].start - 1)),
                               (slice(cy - 1, cy + 2), slice(sl[1].stop + 1, sl[1].stop + pad))):
                    v = self.lab[max(0, yy.start):yy.stop, max(0, xx.start):xx.stop]
                    ring |= set(int(x) for x in np.unique(v) if x)
                self.devs.append({"kind": kind, "closed": closed, "box": (sl[0].start, sl[0].stop, sl[1].start, sl[1].stop),
                                  "c": (cy, cx), "nets": sorted(ring), "tag": None})
        # nodes: sources (circle outline) and loads (rectangle outline) are black components with a large interior hole
        self.sources, self.loads = set(), {}
        for lbl, sl in enumerate(ndi.find_objects(self.lab), 1):
            comp = self.lab[sl] == lbl
            if comp.shape[0] < 30 or comp.shape[1] < 30:
                continue
            holes, hn = ndi.label(ndi.binary_fill_holes(comp) & ~comp)
            for hs, hsl in zip(range(1, hn + 1), ndi.find_objects(holes)):
                hh, hw = hsl[0].stop - hsl[0].start, hsl[1].stop - hsl[1].start
                if hh < 22 or hw < 22:
                    continue
                fill = (holes[hsl] == hs).sum() / (hh * hw)
                if fill > 0.9:
                    box = (sl[0].start + hsl[0].start, sl[0].start + hsl[0].stop, sl[1].start + hsl[1].start, sl[1].start + hsl[1].stop)
                    self.loads[lbl] = box
                else:
                    self.sources.add(lbl)

    def _load_name(self, lbl):
        y0, y1, x0, x1 = self.loads[lbl]
        return _read(self.rgb, (y0, y1, x0, x1), "load", self._ocr)

    def _tag(self, d):
        if d["tag"] is None:
            y0, y1, x0, x1 = d["box"]
            cy = (y0 + y1) // 2
            # a neighbouring device on the same row (bypass isolator beside a breaker)
            # must not leak into the tag crop: stop the crop at its box
            rx, lx = x1 + 80, x0 - 80
            for o in self.devs:
                if o is d:
                    continue
                oy0, oy1, ox0, ox1 = o["box"]
                if oy0 < cy < oy1:
                    if ox0 >= x1 and ox0 - 2 < rx:
                        rx = ox0 - 2
                    if ox1 <= x0 and ox1 + 2 > lx:
                        lx = ox1 + 2
            d["tag"] = (_read(self.rgb, (cy - 9, cy + 9, x1 + 2, rx), "dev", self._ocr) if rx - x1 >= 30 else None) or \
                _read(self.rgb, (y1 + 2, y1 + 20, x0 - 30, x1 + 30), "dev", self._ocr) or \
                (_read(self.rgb, (cy - 9, cy + 9, lx, x0 - 2), "dev", self._ocr) if x0 - lx >= 30 else None)
        return d["tag"]

    # ---- semantics, re-implemented from the written rules
    def _reach(self, passable):
        adj = {}
        for d in self.devs:
            if d["kind"] == "earth" or len(d["nets"]) != 2 or not passable(d):
                continue
            a, b = d["nets"]
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        seen = set(self.sources)
        st = list(seen)
        while st:
            u = st.pop()
            for v in adj.get(u, ()):
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        return seen

    def _net_of_load(self, name):
        for lbl in self.loads:
            if self._load_name(lbl) == name:
                return lbl
        return None

    def energized(self, net, flip=None):
        return net in self._reach(lambda d: (False if d is flip else d["closed"]))      # "opened" = forced open, not toggled

    def isolated(self, net, flip=None):
        return net not in self._reach(lambda d: not (d["kind"] == "isolator" and (False if d is flip else d["closed"]) is False))

    def answer_question(self, q):
        m = re.search(r"(L-\d+)", q)
        if not m:
            return None
        net = self._net_of_load(m.group(1))
        if net is None:
            return None
        if q.startswith("With every device"):
            return "yes" if self.energized(net) else "no"
        if q.startswith("Suppose device"):
            t = re.search(r"device ((?:CB|DS|ES)-\d+)", q).group(1)
            d = next((d for d in self.devs if self._tag(d) == t), None)
            if d is None:
                return None
            return "yes" if self.energized(net, flip=d) else "no"
        if q.startswith("For maintenance"):
            return "yes" if self.isolated(net) else "no"
        if q.startswith("Is it safe"):
            es = [d for d in self.devs if d["kind"] == "earth" and net in d["nets"]]
            return "yes" if (self.isolated(net) and es and es[0]["closed"]) else "no"
        if "must be isolated for maintenance" in q:
            if self.isolated(net):
                return None
            out = []
            for d in self.devs:
                if d["kind"] == "isolator" and d["closed"] and self.isolated(net, flip=d):
                    out.append(self._tag(d))
            return sorted(out)
        return None

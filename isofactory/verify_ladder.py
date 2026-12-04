"""Independent pixel checker for the ladder-logic domain.

Inputs: the PNG, the question text and the public legend only. It never reads the plant, the metadata or the stored answer,
and it does not import the generator's evaluate(); the semantics are re-implemented here from the written rules.
Pipeline: colour masks -> contacts (pairs of blue bars; a slash in the middle strip = slash present), input squares (green/red
above a contact), coils (orange rings) -> nets = connected components of the black conductor mask (rails, rung wires, dots)
-> contact terminals found by probing along the rung -> tags by OCR -> Boolean evaluation rung by rung -> answer.
"""
from __future__ import annotations

import re

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from .verify_raster import _ocr

BLUE, ORANGE, GREEN, RED = (0, 70, 200), (230, 120, 0), (0, 160, 60), (200, 0, 0)
_RX = re.compile(r"[XY]\d+")


def _near(rgb, c, tol=70):
    return np.abs(rgb - np.array(c)).sum(-1) < tol


class RasterLadder:
    def __init__(self, path_or_img, legend="standard"):
        img = Image.open(path_or_img) if isinstance(path_or_img, str) else path_or_img
        self.rgb = np.asarray(img.convert("RGB")).astype(int)
        self.flipped = legend != "standard"
        black = self.rgb.max(-1) < 70
        self.lab, _ = ndi.label(black, structure=np.ones((3, 3)))
        self._find_rails()
        self._find_contacts()
        self._find_coils()

    # ---- helpers
    def _net_probe(self, y, x, step, reach=14):
        for k in range(reach):
            xx = x + step * k
            if 0 <= xx < self.lab.shape[1]:
                for dy in (0, -1, 1):
                    v = self.lab[y + dy, xx]
                    if v:
                        return int(v)
        return 0

    def _tag(self, box):
        y0, y1, x0, x1 = box
        crop = self.rgb[max(0, y0):y1, max(0, x0):x1]
        spread = crop.max(-1) - crop.min(-1)
        keep = (spread < 40) & (crop.min(-1) > 70)
        crop = np.where(keep[..., None], crop, 255)
        for kw in (dict(), dict(thresh=None), dict(thresh=None, scale=6), dict(thresh=170), dict(thresh=225)):
            t = _ocr(crop, "XY0123456789", **kw)
            if _RX.fullmatch(t):
                return t
        return ""

    # ---- structure
    def _find_rails(self):
        rails = []
        for i, sl in enumerate(ndi.find_objects(self.lab), 1):
            if sl[0].stop - sl[0].start > 400:
                rails.append((sl[1].start, i))
        rails.sort()
        self.rail_l, self.rail_r = rails[0][1], rails[-1][1]

    def _find_contacts(self):
        blue = _near(self.rgb, BLUE)
        closed = ndi.binary_closing(blue, structure=np.ones((5, 19)))   # also bridges a 3-row wire painted across the bars
        lab, _ = ndi.label(closed, structure=np.ones((3, 3)))
        green, red = _near(self.rgb, GREEN), _near(self.rgb, RED)
        sq = []
        for m, on in ((green, True), (red, False)):
            l2, _ = ndi.label(m, structure=np.ones((3, 3)))
            for s in ndi.find_objects(l2):
                h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
                if 8 <= h <= 12 and 8 <= w <= 12:
                    sq.append(((s[0].start + s[0].stop) / 2, (s[1].start + s[1].stop) / 2, on))
        self.contacts = []
        for s in ndi.find_objects(lab):
            h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
            if not (20 <= h <= 32 and 18 <= w <= 30):
                continue
            cy, cx = (s[0].start + s[0].stop) // 2, (s[1].start + s[1].stop) // 2
            slash = int(blue[cy - 12:cy + 13, cx - 5:cx + 6].sum()) > 8
            state = None
            for sy, sx, on in sq:
                if abs(sx - cx) <= 6 and cy - 38 <= sy <= cy - 18:
                    state = on
            self.contacts.append({
                "cy": cy, "cx": cx, "slash": slash, "state": state,
                "ref": self._tag((cy + 14, cy + 32, cx - 26, cx + 27)),
                "left": self._net_probe(cy, s[1].start - 1, -1), "right": self._net_probe(cy, s[1].stop, +1)})
        self.inputs = {}
        for c in self.contacts:
            if c["state"] is not None and c["ref"]:
                self.inputs.setdefault(c["ref"], c["state"])

    def _find_coils(self):
        lab, _ = ndi.label(_near(self.rgb, ORANGE), structure=np.ones((3, 3)))
        self.coils = []
        for s in ndi.find_objects(lab):
            h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
            if not (28 <= h <= 40 and 28 <= w <= 40):
                continue
            cy, cx = (s[0].start + s[0].stop) // 2, (s[1].start + s[1].stop) // 2
            self.coils.append({"cy": cy, "cx": cx, "tag": self._tag((cy + 20, cy + 38, cx - 26, cx + 27)),
                               "left": self._net_probe(cy, s[1].start - 1, -1), "right": self._net_probe(cy, s[1].stop, +1)})
        self.coils.sort(key=lambda c: c["cy"])

    # ---- semantics, re-implemented from the written rules
    def evaluate(self, override=None, flipped=None):
        flipped = self.flipped if flipped is None else flipped
        inputs = dict(self.inputs)
        inputs.update(override or {})
        out = {}
        for coil in self.coils:
            parent = {}

            def find(a):
                parent.setdefault(a, a)
                while parent[a] != a:
                    parent[a] = parent[parent[a]]
                    a = parent[a]
                return a
            for c in self.contacts:
                if abs(c["cy"] - coil["cy"]) > 80 or not c["left"] or not c["right"]:
                    continue
                normally_closed = c["slash"] != flipped
                st = inputs.get(c["ref"], out.get(c["ref"], False))
                if st != normally_closed:
                    parent[find(c["left"])] = find(c["right"])
            ok = bool(coil["left"]) and find(self.rail_l) == find(coil["left"]) and coil["right"] == self.rail_r
            out[coil["tag"]] = ok
        return out

    def answer_question(self, q):
        m = re.search(r"coil (Y\d+)", q)
        if not m:
            return None
        coil = m[1]
        if q.startswith("With every input as shown"):
            return "yes" if self.evaluate().get(coil) else "no"
        m2 = re.search(r"input (X\d+) is switched", q)
        if q.startswith("Suppose input") and m2:
            t = m2[1]
            if t not in self.inputs:
                return None
            return "yes" if self.evaluate({t: not self.inputs[t]}).get(coil) else "no"
        if q.startswith("List every input"):
            base = self.evaluate().get(coil)
            return sorted(t for t, v in self.inputs.items() if self.evaluate({t: not v}).get(coil) != base)
        return None

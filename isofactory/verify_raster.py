"""Independent answer verification from pixels.

Inputs: the PNG and the question TEXT. Knowledge: only the public drawing standard (spec.py).
It never sees the generator's graph, the task metadata or the gold answer. Agreement between
this parser and the generator's ground truth is evidence that (a) the renderer drew what the
graph says and (b) the image alone holds enough evidence to answer the question.
"""
from __future__ import annotations
import collections

import re
from collections import defaultdict, deque

import numpy as np
import pytesseract
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import linear_sum_assignment

from . import spec

RUN = 11                              # min straight run to count as a pipe stroke
BRIDGE = 2 * spec.CROSS_GAP + 3       # closes crossing gaps, never valve gaps (2*VALVE_HALF)
EIGHT = np.ones((3, 3), bool)
TAG = r"([A-Z]{1,3}-\d+[A-Z]?)"

# question text -> family (parsed from the public question wording, not from metadata)
_Q = [
    ("isolate_ops", re.compile(rf"^{TAG} must be isolated from {TAG}.*valve marked with a lock square")),
    ("double_block", re.compile(rf"does every connection between {TAG} and {TAG} contain at least two closed")),
    ("whatif", re.compile(rf"Suppose valve {TAG} is closed.*flow from {TAG} to {TAG}\?")),
    ("isolate_set", re.compile(rf"^{TAG} must be isolated from {TAG}")),
    ("isolated", re.compile(rf"is {TAG} currently positively isolated from {TAG}")),
    ("reach_set", re.compile(rf"fluid leaving {TAG} can reach")),
    ("flow", re.compile(rf"can fluid flow from {TAG} to {TAG}\?")),
]


def normalise_palette(rgb, palette):
    """Map a picture drawn in a public alternative palette onto the canonical (classic) colours by nearest legend colour.
    Pixels far from every legend colour (anti-aliased text edges) fall back to background."""
    P, C = spec.PALETTES[palette], spec.PALETTES["classic"]
    keys = ["bg", "pipe", "equip", "valve", "tag", "instr", "lock"]
    src = np.array([P[k] for k in keys], float); dst = np.array([C[k] for k in keys], int)
    d = ((rgb[:, :, None, :].astype(float) - src[None, None]) ** 2).sum(-1)
    idx = d.argmin(-1)
    idx[d.min(-1) > 90 ** 2] = 0
    return dst[idx]


def _ink_image(rgb, palette):
    """Grey image, 255 = background, 0 = full ink, from the distance to the palette background colour."""
    P = spec.PALETTES[palette]; bg = np.array(P["bg"], float)
    scale = 0.8 * min(np.linalg.norm(np.array(P[k], float) - bg) for k in ("tag", "equip"))
    ink = np.clip(np.linalg.norm(rgb - bg, axis=-1) / scale, 0, 1)
    g = (255 * (1 - ink)).astype(np.uint8)
    return np.stack([g, g, g], -1)


def _skew_angle(rgb, span=3.0, step=0.25):
    """Estimate a small page rotation (degrees) from the pipe strokes: the angle that makes row sums of the dark mask most peaked."""
    mask = Image.fromarray(((rgb.sum(-1) < 240).astype(np.uint8)) * 255)
    mask = mask.resize((max(1, mask.width // 2), max(1, mask.height // 2)))
    best, ang = -1.0, 0.0
    for a in np.arange(-span, span + 1e-9, step):
        rows = np.asarray(mask.rotate(float(a), resample=Image.BILINEAR)).astype(float).sum(1)
        v = float((rows ** 2).sum())
        if v > best:
            best, ang = v, float(a)
    return ang


def _despeckle(arr):
    """Remove isolated dark specks (pepper) and isolated light holes (salt) without eroding thin strokes."""
    a = arr.astype(np.uint8)
    flat = a.reshape(-1, 3)
    bg = np.array(collections.Counter(map(tuple, flat[::7])).most_common(1)[0][0])   # page colour (white, blueprint blue, warm paper)
    dark = np.abs(a.astype(int) - bg).sum(-1) > 90      # "ink": clearly different from the page colour
    k = np.ones((3, 3)); k[1, 1] = 0
    cnt = ndi.convolve(dark.astype(int), k, mode="nearest")
    med = np.stack([ndi.median_filter(a[..., c], size=3) for c in range(3)], -1)
    bad = (dark & (cnt <= 1)) | (~dark & (cnt >= 6))
    out = a.copy()
    out[bad] = med[bad]
    return out


def _unsharp(arr, radius=1.5, amount=2.0):
    a = arr.astype(float)
    blur = np.stack([ndi.gaussian_filter(a[..., c], radius) for c in range(3)], -1)
    return np.clip(a + amount * (a - blur), 0, 255).astype(np.uint8)


def _quality(arr):
    """(sharpness, page_noise): share of strong edges that are near full contrast (blur -> ~0; clean renders >= 0.3),
    and the std of pixels that sit near the page colour (0 on clean renders)."""
    a = arr.astype(int)
    bg = np.array(collections.Counter(map(tuple, a.reshape(-1, 3)[::7])).most_common(1)[0][0])
    d = np.abs(a - bg).sum(-1)
    ink = d[d > 90]
    if ink.size < 50:
        return 1.0, 0.0
    mc = np.percentile(ink, 90)
    g = np.concatenate([np.abs(np.diff(d, axis=1)).ravel(), np.abs(np.diff(d, axis=0)).ravel()])
    e = g > 30
    sharp = float((g[e] > 0.7 * mc).mean()) if e.any() else 1.0
    H, W = (d.shape[0] // 8) * 8, (d.shape[1] // 8) * 8
    blocks = d[:H, :W].reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 64)
    return sharp, float(np.percentile(blocks.std(1), 25))      # flat page blocks only: blur halos do not count as noise


def _robust_prepare(img, palette):
    """Opt-in pre-processing for scanned / noisy / slightly rotated inputs: deskew, median denoise, then the usual palette snapping.
    Never used on the clean PNG path, so clean results are unchanged."""
    bgc = tuple(spec.PALETTES[palette]["bg"])
    arr = np.asarray(img.convert("RGB"))
    ang = _skew_angle(arr.astype(int))
    if abs(ang) >= 1.5:          # small tilts are tolerated by the plain verifier; deskewing them only added errors
        img = img.convert("RGB").rotate(ang, resample=Image.BICUBIC, fillcolor=bgc)
    arr = _despeckle(np.asarray(img.convert("RGB")))
    sharp, noise = _quality(arr)
    filt = noise > 1.0 or sharp < 0.05      # grainy or blurred pages get the median + palette snap; tilted-only pages do not
    if noise > 3:                   # grainy scan: median-denoise first, then judge sharpness again
        arr = np.stack([ndi.median_filter(arr[..., c], size=3) for c in range(3)], -1)
        sharp, noise = _quality(arr)
    if sharp < 0.05 and noise <= 3:  # blurred: sharpen. Clean renders (sharp >= 0.3) are never touched.
        arr = _unsharp(arr)
    return Image.fromarray(arr), filt


class RasterPlant:
    def __init__(self, path_or_img, palette: str = "classic", robust: bool = False):
        img = Image.open(path_or_img) if isinstance(path_or_img, str) else path_or_img
        filt = False
        if robust:
            img, filt = _robust_prepare(img, palette)
        orig = np.asarray(img.convert("RGB")).astype(int)
        self.rgb = orig
        self.ocr_rgb = orig                        # text is always read from the (deskewed) ORIGINAL pixels, never from filtered ones
        geo = orig
        if robust and filt:                        # geometry only: median filter first
            arr = orig.astype(np.uint8)
            geo = np.stack([ndi.median_filter(arr[..., c], size=3) for c in range(3)], -1).astype(int)
        self.ocr_alt = None
        if robust:     # a median-denoised copy of the text pixels: used only as extra OCR votes next to the original reading
            ink = _ink_image(orig, palette) if palette != "classic" else orig
            self.ocr_alt = np.stack([ndi.median_filter(ink.astype(np.uint8)[..., c], size=3) for c in range(3)], -1).astype(int)
        if palette != "classic":      # the palette is part of the public legend shown with the question
            self.ocr_rgb = _ink_image(orig, palette)       # anti-aliasing intact
            self.rgb = normalise_palette(geo, palette)
        elif robust and filt:
            self.rgb = normalise_palette(geo, "classic")   # snap to the seven legend colours (kills JPEG/noise fringes)
        self.adj = defaultdict(set)     # undirected stroke/equipment graph
        self.valves = {}                # tag -> dict(kind, closed, sides=(setA,setB), flow=+1/-1 towards B)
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
        Vb = V | self._crossing_bridges(V, H)
        self.hlab, _ = ndi.label(H, EIGHT)
        self.vlab, _ = ndi.label(Vb, EIGHT)
        self.H, self.Vb = H, Vb

        both = V & H   # a real connection: the vertical stroke itself (unbridged) touches a horizontal one
        for hv, vv in set(zip(self.hlab[both].tolist(), self.vlab[both].tolist())):
            if hv and vv:
                self._edge(("h", hv), ("v", vv))

        self._parse_valves(red)
        self._parse_locks((r > 200) & (g > 100) & (g < 180) & (b < 70))
        self._parse_valve_tags(gray)
        self._parse_equipment(blue)

    @staticmethod
    def _crossing_bridges(V, H):
        """Close a gap in a vertical stroke only where a horizontal stroke runs through it (a drawn crossing).
        A bare gap with nothing crossing it is a real break and must not be bridged."""
        gaps = ndi.binary_closing(V, structure=np.ones((BRIDGE, 1), bool)) & ~V
        lab, n = ndi.label(gaps, EIGHT)
        out = np.zeros_like(V)
        for k, sl in enumerate(ndi.find_objects(lab), start=1):
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            pad = 2
            if H[max(0, y0 - pad):y1 + pad, max(0, x0 - 6):x1 + 6].any():
                out[sl] |= lab[sl] == k
        return out

    def _touching(self, mask, grow=2):
        d = ndi.binary_dilation(mask, structure=EIGHT, iterations=grow)
        out = {("h", int(i)) for i in np.unique(self.hlab[d & self.H]) if i}
        out |= {("v", int(i)) for i in np.unique(self.vlab[d & self.Vb]) if i}
        return out

    def _parse_valves(self, red):
        vl, _ = ndi.label(red, EIGHT)
        self._symbols = []
        for k, sl in enumerate(ndi.find_objects(vl), start=1):
            m = vl[sl] == k
            if m.sum() < 25:
                continue
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            horiz = (x1 - x0) >= (y1 - y0)
            prof = m.sum(axis=0) if horiz else m.sum(axis=1)       # red pixels per position along the pipe
            asym = np.abs(prof - prof[::-1]).sum() / max(1, prof.sum())
            cx, cy = (x0 + x1 - 1) / 2, (y0 + y1 - 1) / 2
            # end regions (where the pipe stubs attach)
            endA = np.zeros_like(red); endB = np.zeros_like(red)
            if horiz:
                endA[y0:y1, x0:x0 + 2] = True; endB[y0:y1, x1 - 2:x1] = True
            else:
                endA[y0:y0 + 2, x0:x1] = True; endB[y1 - 2:y1, x0:x1] = True
            sideA, sideB = self._touching(endA & red), self._touching(endB & red)
            if len(sideA) != 1 or len(sideB) != 1 or sideA == sideB:
                self.warnings.append(f"valve at ({cx:.0f},{cy:.0f}) sides {len(sideA)}/{len(sideB)}")
            if asym > 0.25:
                kind = "check"
                inner = prof[2:-2]
                flow = 1 if (np.argmin(inner) + 2) > len(prof) / 2 else -1   # apex/bar side = downstream
                closed = False
            else:
                off = spec.VALVE_HALF * 0.6
                pts = [(cx - off, cy), (cx + off, cy)] if horiz else [(cx, cy - off), (cx, cy + off)]
                fill = np.mean([red[int(round(py)) - 1:int(round(py)) + 2, int(round(px)) - 1:int(round(px)) + 2].mean()
                                for px, py in pts])
                kind, closed, flow = "isolation", bool(fill > 0.5), 0
            self._symbols.append({"c": (cx, cy), "kind": kind, "closed": closed, "flow": flow,
                                  "sides": (sideA, sideB), "locked": False})

    def _parse_locks(self, orange):
        """An orange marker belongs to the nearest valve symbol (they are attached by a short stem)."""
        lab, n = ndi.label(orange, EIGHT)
        for k, sl in enumerate(ndi.find_objects(lab), start=1):
            m = lab[sl] == k
            if m.sum() < 30:
                continue
            ys, xs = np.nonzero(m)
            cy, cx = ys.mean() + sl[0].start, xs.mean() + sl[1].start
            best = None
            for s in self._symbols:
                d = np.hypot(s["c"][0] - cx, s["c"][1] - cy)
                if d < 40 and (best is None or d < best[0]):
                    best = (d, s)
            if best:
                best[1]["locked"] = True
            else:
                self.warnings.append(f"orange marker at ({cx:.0f},{cy:.0f}) not attached to a valve")

    def _parse_valve_tags(self, gray):
        wl, _ = ndi.label(ndi.binary_dilation(gray, structure=np.ones((5, 9), bool)))
        words = []
        for k, sl in enumerate(ndi.find_objects(wl), start=1):
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            if (x1 - x0) < 15:
                continue
            crop = _strip_strays(self.ocr_rgb[y0:y1, x0:x1], gray[y0:y1, x0:x1])
            txt = _ocr_tag(crop, "valve", None if self.ocr_alt is None else self.ocr_alt[y0:y1, x0:x1])
            if re.fullmatch(r"[A-Z]{1,3}-\d+", txt):
                words.append({"tag": txt, "c": ((x0 + x1) / 2, (y0 + y1) / 2)})
            else:
                self.warnings.append(f"unreadable valve tag OCR={txt!r}")
        syms = self._symbols
        if len(words) != len(syms):
            self.warnings.append(f"{len(syms)} valve symbols but {len(words)} valve tags")
        if syms and words:
            cost = np.array([[np.hypot(s["c"][0] - w["c"][0], s["c"][1] - w["c"][1]) for w in words] for s in syms])
            for i, j in zip(*linear_sum_assignment(cost)):
                s, tag = syms[i], words[j]["tag"]
                self.valves[tag] = s
                for n in s["sides"][0] | s["sides"][1]:
                    self._edge(("valve", tag), n)

    def _parse_equipment(self, blue):
        bl, _ = ndi.label(blue, EIGHT)
        for k, sl in enumerate(ndi.find_objects(bl), start=1):
            y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
            if (x1 - x0) < 50 or (y1 - y0) < 50:
                continue  # glyphs
            outline = np.zeros_like(blue)
            outline[sl] = bl[sl] == k
            crop = self.ocr_rgb[y0:y1, x0:x1].copy()
            ring = ndi.binary_dilation(outline, structure=EIGHT, iterations=2)[sl]
            crop[ring] = 255
            # keep only the central band where the tag sits
            hgt = y1 - y0
            band = crop[max(0, hgt // 2 - 16):hgt // 2 + 16, 4:-4]
            alt = None
            if self.ocr_alt is not None:
                ac = self.ocr_alt[y0:y1, x0:x1].copy(); ac[ring] = 255
                alt = ac[max(0, hgt // 2 - 16):hgt // 2 + 16, 4:-4]
            tag = _ocr_tag(band, "equip", alt)
            if not re.fullmatch(r"[A-Z]{1,2}-\d+[A-Z]?", tag):
                self.warnings.append(f"unreadable equipment tag OCR={tag!r}")
                continue
            self.equipment.append(tag)
            for n in self._touching(outline):
                self._edge(("eq", tag), n)

    def _edge(self, a, b):
        self.adj[a].add(b)
        self.adj[b].add(a)

    # ------------------------------------------------------------------ semantics
    def _reach(self, src, closed_override=None, mode="flow"):
        start = ("eq", src)
        seen, q = {start}, deque([start])
        while q:
            u = q.popleft()
            for w in self.adj[u]:
                if w in seen:
                    continue
                if w[0] == "valve":
                    s = self.valves[w[1]]
                    closed = (closed_override or {}).get(w[1], self._closed(s))
                    if s["kind"] == "isolation" and closed:
                        continue
                    others = s["sides"][0] | s["sides"][1]
                    if s["kind"] == "check" and mode == "flow":
                        up = s["sides"][0] if s["flow"] > 0 else s["sides"][1]
                        down = s["sides"][1] if s["flow"] > 0 else s["sides"][0]
                        if u not in up:
                            continue
                        others = down
                    for n in others:            # pass through the valve
                        if n not in seen:
                            seen.add(n); q.append(n)
                    continue
                seen.add(w); q.append(w)
        return {n[1] for n in seen if n[0] == "eq"}

    invert = False   # legend variant: True when the prompt's legend reads hollow = CLOSED

    def _closed(self, s):
        return (not s["closed"]) if (self.invert and s["kind"] == "isolation") else s["closed"]

    def min_closed(self, a, b):
        """0-1 BFS: fewest closed isolation valves on any a-b connection (check valves are free). None if unreachable."""
        start, goal = ("eq", a), ("eq", b)
        dist, dq = {start: 0}, deque([start])
        while dq:
            u = dq.popleft()
            if u == goal:
                return dist[u]
            for w in self.adj[u]:
                c = 0
                if w[0] == "valve":
                    s = self.valves[w[1]]
                    c = 1 if (s["kind"] == "isolation" and self._closed(s)) else 0
                nd = dist[u] + c
                if nd < dist.get(w, 1e9):
                    dist[w] = nd
                    (dq.appendleft if c == 0 else dq.append)(w)
        return None

    def can_flow(self, a, b, override=None):
        return b in self._reach(a, override, "flow")

    def isolated(self, a, b, override=None):
        return b not in self._reach(a, override, "isolation")

    def answer_question(self, text: str, legend: str = "standard"):
        """Answer from the question wording and the (public) legend variant shown with it."""
        self.invert = legend == "flipped"
        for fam, rx in _Q:
            m = rx.search(text)
            if not m:
                continue
            g = m.groups()
            if fam == "flow":
                return "yes" if self.can_flow(g[0], g[1]) else "no"
            if fam == "reach_set":
                return sorted(self._reach(g[0]) - {g[0]})
            if fam == "whatif":
                return "yes" if self.can_flow(g[1], g[2], {g[0]: True}) else "no"
            if fam == "isolated":
                return "yes" if self.isolated(g[0], g[1]) else "no"
            if fam == "double_block":
                m2 = self.min_closed(g[0], g[1])
                return "yes" if (m2 is None or m2 >= 2) else "no"
            if fam == "isolate_ops":
                a, b = g
                if self.isolated(a, b):
                    return []
                out = [t for t, s in self.valves.items() if s["kind"] == "isolation" and not self._closed(s)
                       and not s["locked"] and self.isolated(a, b, {t: True})]
                return sorted(out, key=lambda t: (t.rsplit("-", 1)[0], int(t.rsplit("-", 1)[1])))
            if fam == "isolate_set":
                a, b = g
                if self.isolated(a, b):
                    return []
                out = [t for t, s in self.valves.items()
                       if s["kind"] == "isolation" and not self._closed(s) and self.isolated(a, b, {t: True})]
                return sorted(out, key=lambda t: (t.rsplit("-", 1)[0], int(t.rsplit("-", 1)[1])))
        raise ValueError(f"unrecognised question: {text}")


def _strip_strays(rgb_crop, ink):
    """Keep only the glyph ink of a tag box. The box is cut from the page, so it can contain pixels of a neighbouring
    pipe or symbol that are not part of the tag text; those are not in the tag's ink mask, so everything farther than
    2 px from the mask is set to the background colour. Mask components that are a thin (<= 2 px) sliver touching the left
    or right edge are dropped first (a hyphen never touches the edge)."""
    ink = np.asarray(ink, bool).copy()
    lab, n = ndi.label(ink, EIGHT)
    W = ink.shape[1]
    for k, sl in enumerate(ndi.find_objects(lab), start=1):
        if (sl[1].start == 0 or sl[1].stop == W) and (sl[1].stop - sl[1].start) <= 2:
            ink[lab == k] = False
    if not ink.any():
        return rgb_crop
    keep = ndi.binary_dilation(ink, iterations=2)
    out = np.array(rgb_crop, copy=True)
    bgc = np.median(out.reshape(-1, out.shape[-1]), axis=0).astype(out.dtype)
    out[~keep] = bgc
    return out


def _ocr(rgb_crop, whitelist, thresh=200, psm=7, scale=4):
    crop = np.asarray(rgb_crop, dtype=np.uint8)
    if crop.size == 0:
        return ""
    gray = Image.fromarray(crop).convert("L")
    gray = gray.resize((gray.width * scale, gray.height * scale), Image.LANCZOS)
    if thresh is not None:
        gray = gray.point(lambda p: 0 if p < thresh else 255)
    pad = Image.new("L", (gray.width + 40, gray.height + 40), 255)
    pad.paste(gray, (20, 20))
    txt = pytesseract.image_to_string(pad, config=f"--psm {psm} -c tessedit_char_whitelist={whitelist}")
    return txt.strip().replace(" ", "")


_TAG_RX = {"valve": re.compile(r"[A-Z]{1,3}-\d+"), "equip": re.compile(r"[A-Z]{1,2}-\d+[A-Z]?")}
_NODASH = re.compile(r"([A-Z]{1,3})(\d+)")


def _ocr_tag(rgb_crop, kind, alt=None):
    """OCR a tag. The first reading is the original one; only if it is not a well-formed tag do we retry with other
    thresholds and, last, repair a dropped dash (tags are always PREFIX-NUMBER). Never invents characters beyond the dash."""
    wl, rx = "ABCDEFGHIJKLMNOPQRSTUVWXYZ-0123456789", _TAG_RX[kind]
    first = _ocr(rgb_crop, wl)
    votes = collections.Counter()
    for kw in (dict(), dict(thresh=None), dict(thresh=None, scale=3), dict(thresh=None, scale=6),
               dict(thresh=170), dict(thresh=225), dict(thresh=140)):
        t = first if not kw else _ocr(rgb_crop, wl, **kw)
        if rx.fullmatch(t):
            votes[t] += 1
        if sum(votes.values()) >= 3 and votes.most_common(1)[0][1] >= 3:
            if alt is None: break          # three agreeing well-formed readings: stop early (robust mode keeps voting)
    if alt is not None:     # robust mode: denoised readings vote too (original first on ties)
        for kw in (dict(), dict(thresh=None), dict(thresh=None, scale=6), dict(thresh=170)):
            t = _ocr(alt, wl, **kw)
            if rx.fullmatch(t):
                votes[t] += 1
    if votes:
        top = votes.most_common()
        best = [t for t, n in top if n == top[0][1]]
        return first if first in best else best[0]
    for t in (first,) + tuple(_ocr(rgb_crop, wl, thresh=th) for th in (170, 225)):
        m = _NODASH.fullmatch(t)
        if m and rx.fullmatch(f"{m.group(1)}-{m.group(2)}"):
            return f"{m.group(1)}-{m.group(2)}"
    return first

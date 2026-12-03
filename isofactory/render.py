"""Rasterise a Plant to PNG following the drawing standard in spec.py."""
from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFont

from . import spec
from .generator import DIRS, OPP, Plant, _dir

INSET = 4


class LabelPlacementError(Exception):
    pass


class _R:
    def __init__(self, plant: Plant):
        st = plant.style or {}
        self.cell = st.get("cell", 40)
        self.lw = st.get("line_w", 3)
        font = spec.FONTS[st.get("font", 0)]
        self.efont = ImageFont.truetype(font, st.get("equip_font", 15))
        self.vfont = ImageFont.truetype(font, st.get("valve_font", 13))
        self.ifont = ImageFont.truetype(font, 10)
        self.vfs = st.get("valve_font", 13)

    def center(self, c):
        return (spec.MARGIN + c[0] * self.cell + self.cell // 2, spec.MARGIN + c[1] * self.cell + self.cell // 2)

    def block(self, e):
        x0 = spec.MARGIN + e.x * self.cell + INSET
        y0 = spec.MARGIN + e.y * self.cell + INSET
        x1 = spec.MARGIN + (e.x + e.w) * self.cell - INSET - 1
        y1 = spec.MARGIN + (e.y + e.h) * self.cell - INSET - 1
        return x0, y0, x1, y1


def _half(center, d, length):
    dx, dy = DIRS[d]
    return (center[0] + dx * length, center[1] + dy * length)


def render(plant: Plant, path: str | None = None, return_meta: bool = False):
    PAL = spec.PALETTES[plant.style.get("palette", "classic")]
    BG, PIPEC, EQUIPC, VALVEC, TAGC, INSTRC = PAL["bg"], PAL["pipe"], PAL["equip"], PAL["valve"], PAL["tag"], PAL["instr"]
    R = _R(plant)
    W = spec.MARGIN * 2 + plant.grid_w * R.cell
    H = spec.MARGIN * 2 + plant.grid_h * R.cell
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    half = R.cell // 2

    def line(p, q, color=None):
        color = color or PIPEC
        draw.line([p, q], fill=color, width=R.lw)

    valve_at = {v.cell: v for v in plant.valves}
    crossing = set(plant.crossings)
    eq = {e.tag: e for e in plant.equipment}

    # ---- pipes ----
    for p in plant.pipes:
        n = len(p.cells)
        for i, c in enumerate(p.cells):
            ctr = R.center(c)
            din = None if i == 0 else _dir(p.cells[i - 1], c)
            dout = None if i == n - 1 else _dir(c, p.cells[i + 1])
            if i == 0 and p.a in eq:   # run the line into the equipment centre; the shape's white fill hides the inside
                line(_into(R, eq[p.a], ctr, OPP[p.a_dir]), ctr)
                din = None
            if i == n - 1 and p.b in eq:
                line(ctr, _into(R, eq[p.b], ctr, OPP[p.b_dir]))
                dout = None
            v = valve_at.get(c)
            if v is not None:
                stop = spec.VALVE_HALF
            elif c in crossing and din in ("U", "D"):
                stop = spec.CROSS_GAP
            else:
                stop = 0
            if din is not None:
                line(_half(ctr, OPP[din], half), _half(ctr, OPP[din], stop))
            if dout is not None:
                line(_half(ctr, dout, stop), _half(ctr, dout, half))

    for j in plant.junctions:
        cx, cy = R.center((j.x, j.y))
        r = spec.DOT_R
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PIPEC)

    # ---- equipment (white fill hides port lines inside the outline) ----
    for e in plant.equipment:
        x0, y0, x1, y1 = R.block(e)
        if e.shape == "rect":
            draw.rectangle([x0, y0, x1, y1], fill=BG, outline=EQUIPC, width=3)
        elif e.shape == "circle":
            s = min(x1 - x0, y1 - y0)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            draw.ellipse([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], fill=BG, outline=EQUIPC, width=3)
        else:  # capsule (rounded square when the block is square, so tanks never look like pumps)
            rad = min(x1 - x0, y1 - y0) / 2 if e.w != e.h else 12
            draw.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=BG, outline=EQUIPC, width=3)
        # fit the tag inside the shape with clearance (chord width for circles)
        if e.shape == "circle":
            rr = min(x1 - x0, y1 - y0) / 2 - 3
            avail = 2 * math.sqrt(max(0.0, rr * rr - 10 * 10)) - 8
        else:
            avail = (x1 - x0) - 14
        size = R.efont.size
        font = R.efont
        while draw.textlength(e.tag, font=font) > avail and size > 9:
            size -= 1
            font = ImageFont.truetype(R.efont.path, size)
        tw = draw.textlength(e.tag, font=font)
        draw.text(((x0 + x1) / 2 - tw / 2, (y0 + y1) / 2 - size * 0.6), e.tag, fill=EQUIPC, font=font)

    # ---- valves ----
    for v in plant.valves:
        cx, cy = R.center(v.cell)
        a, w = spec.VALVE_HALF, spec.VALVE_HALF_W
        ax = (1, 0) if v.orient == "H" else (0, 1)
        nx = (0, 1) if v.orient == "H" else (1, 0)

        def P(u, n_):
            return (cx + ax[0] * u + nx[0] * n_, cy + ax[1] * u + nx[1] * n_)

        if v.kind == "check":
            s = 1 if v.flow_dir in ("R", "D") else -1
            tri = [P(-a * s, -w), P(-a * s, w), P(8 * s, 0)]
            draw.polygon(tri, fill=VALVEC, outline=VALVEC)
            bar = [P(8 * s, -w), P(a * s, -w), P(a * s, w), P(8 * s, w)]
            draw.polygon(bar, fill=VALVEC, outline=VALVEC)
        else:
            fill = VALVEC if v.closed else BG
            for t in ([P(-a, -w), P(-a, w), P(0, 0)], [P(a, -w), P(a, w), P(0, 0)]):
                draw.polygon(t, fill=fill, outline=VALVEC, width=2)
            if v.kind == "ball":
                draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=fill, outline=VALVEC, width=2)

    # ---- lock markers: orange square on a short stem, off the pipe axis (tags are placed afterwards) ----
    for v in plant.valves:
        if getattr(v, "locked", False):
            draw_lock(draw, *R.center(v.cell), v.orient, PAL['lock'])

    # ---- instrument bubbles + dashed signal lines (distractors) ----
    for ins in plant.instruments:
        bx, by = R.center(ins.cell)
        px, py = R.center(ins.pipe_cell)
        dx, dy = DIRS[ins.d]
        sx, sy = bx + dx * spec.BUBBLE_R, by + dy * spec.BUBBLE_R
        L = int(math.hypot(px - sx, py - sy)) - R.lw
        for t in range(2, L, 7):
            t2 = min(t + 4, L)
            draw.line([(sx + dx * t, sy + dy * t), (sx + dx * t2, sy + dy * t2)], fill=INSTRC, width=2)
        r = spec.BUBBLE_R
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=BG, outline=INSTRC, width=2)
        tw = draw.textlength(ins.tag, font=R.ifont)
        draw.text((bx - tw / 2, by - 6), ins.tag, fill=INSTRC, font=R.ifont)

    # ---- valve tags: placed only on blank space, never touching anything ----
    label_boxes = {}
    for v in plant.valves:
        cx, cy = R.center(v.cell)
        tw = draw.textlength(v.tag, font=R.vfont)
        th = R.vfs + 2
        cands = []
        if v.orient == "H":
            cands += [(cx - tw / 2, cy - spec.VALVE_HALF_W - th - 2), (cx - tw / 2, cy + spec.VALVE_HALF_W + 2)]
        else:
            cands += [(cx + spec.VALVE_HALF_W + 3, cy - th / 2), (cx - spec.VALVE_HALF_W - 3 - tw, cy - th / 2)]
        for dx, dy in ((12, -th - 10), (-tw - 12, -th - 10), (12, 10), (-tw - 12, 10),
                       (4, -th - 12), (-tw - 4, -th - 12), (4, 12), (-tw - 4, 12)):
            cands.append((cx + dx, cy + dy))
        for (lx, ly) in cands:
            box = (int(lx) - 2, int(ly) - 2, int(lx + tw) + 2, int(ly + th) + 2)
            if box[0] < 0 or box[1] < 0 or box[2] >= W or box[3] >= H:
                continue
            if _region_blank(img, box, BG) and not any(_overlap(_grow(box, 8), b) for b in label_boxes.values()):
                draw.text((lx, ly), v.tag, fill=TAGC, font=R.vfont)
                label_boxes[v.tag] = box
                break
        else:
            raise LabelPlacementError(v.tag)

    if path:
        img.save(path)
    if return_meta:
        return img, {"valve_label_boxes": label_boxes}
    return img


def draw_lock(draw, cx, cy, orient, fill=spec.LOCK):
    """Orange lock square on a short stem, off the pipe axis: above an H valve, left of a V valve."""
    if orient == "H":
        draw.line([(cx, cy - 5), (cx, cy - 14)], fill=fill, width=2)
        draw.rectangle([cx - 5, cy - 24, cx + 5, cy - 14], fill=fill)
    else:
        draw.line([(cx - 5, cy), (cx - 14, cy)], fill=fill, width=2)
        draw.rectangle([cx - 24, cy - 5, cx - 14, cy + 5], fill=fill)


def lock_box(cx, cy, orient):
    return (cx - 6, cy - 26, cx + 6, cy - 7) if orient == "H" else (cx - 26, cy - 6, cx - 7, cy + 6)


def _center_of(R, e):
    x0, y0, x1, y1 = R.block(e)
    return ((x0 + x1) / 2, (y0 + y1) / 2)


def _into(R, e, ctr, d):
    """Point well inside equipment e along direction d from the port centre (hidden by the shape fill)."""
    x0, y0, x1, y1 = R.block(e)
    depth = R.cell // 2 + INSET + R.cell // 2
    p = _half(ctr, d, depth)
    return (min(max(p[0], x0 + 6), x1 - 6), min(max(p[1], y0 + 6), y1 - 6))


def _region_blank(img, box, bg=(255, 255, 255)):
    return img.crop(box).getextrema() == tuple((c, c) for c in bg)


def _grow(b, k):
    return (b[0] - k, b[1] - k, b[2] + k, b[3] + k)


def _overlap(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])

"""Rasterise a Plant to PNG following the drawing standard in spec.py."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

from . import spec
from .generator import Plant, DIRS, OPP

INSET = 4


def _center(c):
    return (spec.MARGIN + c[0] * spec.CELL + spec.CELL // 2,
            spec.MARGIN + c[1] * spec.CELL + spec.CELL // 2)


def _box_rect(e):
    x0 = spec.MARGIN + e.x * spec.CELL + INSET
    y0 = spec.MARGIN + e.y * spec.CELL + INSET
    x1 = spec.MARGIN + (e.x + spec.EQUIP_CELLS) * spec.CELL - INSET - 1
    y1 = spec.MARGIN + (e.y + spec.EQUIP_CELLS) * spec.CELL - INSET - 1
    return x0, y0, x1, y1


def _line(draw, p, q):
    draw.line([p, q], fill=spec.PIPE, width=spec.LINE_W)


def _half(center, d, length):
    dx, dy = DIRS[d]
    return (center[0] + dx * length, center[1] + dy * length)


class LabelPlacementError(Exception):
    pass


def render(plant: Plant, path: str | None = None, return_meta: bool = False):
    W = spec.MARGIN * 2 + plant.grid_w * spec.CELL
    H = spec.MARGIN * 2 + plant.grid_h * spec.CELL
    img = Image.new("RGB", (W, H), spec.WHITE)
    draw = ImageDraw.Draw(img)
    efont = ImageFont.truetype(spec.FONT_PATH, spec.EQUIP_FONT)
    vfont = ImageFont.truetype(spec.FONT_PATH, spec.VALVE_FONT)
    half = spec.CELL // 2

    valve_at = {v.cell: v for v in plant.valves}
    crossing = set(plant.crossings)
    eq = {e.tag: e for e in plant.equipment}

    # ---- pipes ----
    for p in plant.pipes:
        n = len(p.cells)
        for i, c in enumerate(p.cells):
            ctr = _center(c)
            din = None if i == 0 else _dir(p.cells[i - 1], c)
            dout = None if i == n - 1 else _dir(c, p.cells[i + 1])
            # equipment ends: line from box edge to the port centre
            if i == 0 and p.a in eq:
                din = p.a_dir
                _line(draw, _half(ctr, OPP[din], half + INSET), ctr)
                din = None
            if i == n - 1 and p.b in eq:
                dout = OPP[p.b_dir]
                _line(draw, ctr, _half(ctr, dout, half + INSET))
                dout = None
            v = valve_at.get(c)
            is_cross_vertical = c in crossing and (din in ("U", "D"))
            if v is not None:
                stop = spec.VALVE_HALF
            elif is_cross_vertical:
                stop = spec.CROSS_GAP
            else:
                stop = 0
            if din is not None:  # entering half: from the edge we came from
                _line(draw, _half(ctr, OPP[din], half), _half(ctr, OPP[din], stop))
            if dout is not None:
                _line(draw, _half(ctr, dout, stop), _half(ctr, dout, half))

    # ---- junction dots ----
    for j in plant.junctions:
        cx, cy = _center((j.x, j.y))
        r = spec.DOT_R
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=spec.PIPE)

    # ---- equipment ----
    for e in plant.equipment:
        x0, y0, x1, y1 = _box_rect(e)
        draw.rectangle([x0, y0, x1, y1], outline=spec.EQUIP, width=3)
        tw = draw.textlength(e.tag, font=efont)
        draw.text(((x0 + x1) / 2 - tw / 2, (y0 + y1) / 2 - spec.EQUIP_FONT / 2 - 2), e.tag,
                  fill=spec.EQUIP, font=efont)

    # ---- valves ----
    for v in plant.valves:
        cx, cy = _center(v.cell)
        a, w = spec.VALVE_HALF, spec.VALVE_HALF_W
        if v.orient == "H":
            t1 = [(cx - a, cy - w), (cx - a, cy + w), (cx, cy)]
            t2 = [(cx + a, cy - w), (cx + a, cy + w), (cx, cy)]
        else:
            t1 = [(cx - w, cy - a), (cx + w, cy - a), (cx, cy)]
            t2 = [(cx - w, cy + a), (cx + w, cy + a), (cx, cy)]
        fill = spec.VALVE if v.closed else spec.WHITE
        for t in (t1, t2):
            draw.polygon(t, fill=fill, outline=spec.VALVE, width=2)

    # ---- valve tags: placed only where they touch nothing else ----
    label_boxes = {}
    for v in plant.valves:
        cx, cy = _center(v.cell)
        tw = draw.textlength(v.tag, font=vfont)
        th = spec.VALVE_FONT + 2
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
            if _region_blank(img, box) and not any(_overlap(_grow(box, 8), b) for b in label_boxes.values()):
                draw.text((lx, ly), v.tag, fill=spec.VALVE_TAG, font=vfont)
                label_boxes[v.tag] = box
                break
        else:
            raise LabelPlacementError(v.tag)

    if path:
        img.save(path)
    if return_meta:
        return img, {"valve_label_boxes": label_boxes}
    return img


def _dir(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    for k, v in DIRS.items():
        if v == d:
            return k
    raise ValueError((a, b))


def _region_blank(img, box):
    region = img.crop(box)
    return region.getextrema() == ((255, 255), (255, 255), (255, 255))


def _grow(b, k):
    return (b[0] - k, b[1] - k, b[2] + k, b[3] + k)


def _overlap(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])

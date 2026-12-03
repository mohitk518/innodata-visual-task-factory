"""Drawing standard (the public 'legend') shared by the renderer and the raster verifier.

The raster verifier may only use this legend and the PNG pixels; it never sees the
generator's graph. That separation is what makes the verification independent.
Per-diagram style (cell size, line width, font) varies; the symbol geometry below is
the fixed part of the legend.
"""

MARGIN = 40          # px border around the grid
CROSS_GAP = 7        # half-gap (px) left in the broken pipe at a crossing
VALVE_HALF = 13      # half-length of a valve symbol along the pipe
VALVE_HALF_W = 9     # half-height of a valve symbol across the pipe
DOT_R = 6            # junction dot radius
BUBBLE_R = 13        # instrument bubble radius

# Colours (RGB). Semantics come from the legend, as on a colour-coded P&ID.
WHITE = (255, 255, 255)
PIPE = (0, 0, 0)               # process lines and junction dots
EQUIP = (20, 60, 200)          # equipment outline + tag text
VALVE = (190, 0, 0)            # valve symbols (gate/ball: filled = CLOSED; check: always filled)
VALVE_TAG = (110, 110, 110)    # valve tag text
LOCK = (255, 140, 0)            # lock marker: valve is locked in its current position
INSTR = (0, 120, 60)           # instrument bubbles + dashed signal lines (not process connections)

FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]

# equipment prefix -> (shape, allowed sizes in cells (w, h))
EQUIP_TYPES = {
    "TK": ("capsule", [(2, 3), (2, 2)]),    # tank
    "P": ("circle", [(2, 2)]),              # pump
    "C": ("circle", [(2, 2)]),              # compressor
    "E": ("rect", [(3, 2), (2, 2)]),        # heat exchanger
    "R": ("capsule", [(2, 3)]),             # reactor
    "D": ("capsule", [(3, 2)]),             # drum (horizontal)
    "F": ("rect", [(2, 2)]),                # filter
}
INSTRUMENT_TAGS = ["PI", "TI", "FI", "LI", "PT", "FT"]
VALVE_TAG_PREFIX = {"gate": ["XV", "HV", "V"], "ball": ["XV", "HV", "V"], "check": ["NRV"]}

LEGEND_TEXT = (
    "Drawing conventions: black lines are process pipes. A filled black dot is a junction "
    "(pipes connect). Where one line is broken around another, the pipes cross WITHOUT "
    "connecting. Red bow-tie symbols are isolation valves (a small circle in the middle marks a "
    "ball valve): hollow = OPEN, solid red = CLOSED; a closed valve blocks flow in both directions. "
    "A red triangle with a bar is a check (non-return) valve: fluid can pass only in the direction "
    "the triangle points (towards the bar). Blue shapes are equipment. Green circles with dashed "
    "lines are instruments and signal lines; they carry no process fluid."
)


LOCK_TEXT = (" A small orange square attached to a valve marks it as LOCKED in its current position: "
             "it must not be operated.")


# ---- visual styles (palettes). The drawing STANDARD (geometry, fill convention) is identical; only colours differ.
PALETTES = {
    "classic":   {"bg": WHITE, "pipe": PIPE, "equip": EQUIP, "valve": VALVE, "tag": VALVE_TAG, "instr": INSTR, "lock": LOCK},
    "blueprint": {"bg": (16, 32, 72), "pipe": (235, 240, 255), "equip": (80, 200, 255), "valve": (255, 90, 90),
                  "tag": (170, 180, 200), "instr": (110, 230, 150), "lock": (255, 200, 40)},
    "warm":      {"bg": (250, 244, 230), "pipe": (60, 40, 30), "equip": (0, 128, 128), "valve": (200, 0, 120),
                  "tag": (130, 115, 100), "instr": (120, 60, 160), "lock": (230, 150, 0)},
}
COLOUR_NAMES = {   # words used in the legend text
    "classic":   {"bg": "white", "pipe": "black", "equip": "Blue", "valve": "red", "instr": "Green", "lock": "orange"},
    "blueprint": {"bg": "dark blue", "pipe": "white", "equip": "Cyan", "valve": "coral-red", "instr": "Green", "lock": "amber"},
    "warm":      {"bg": "cream", "pipe": "dark brown", "equip": "Teal", "valve": "magenta", "instr": "Purple", "lock": "orange"},
}


def legend_text(flipped: bool = False, locks: bool = False, palette: str = "classic") -> str:
    """The public legend as shown to a model. `flipped` inverts the fill convention for gate/ball valves
    (hollow = CLOSED, solid = OPEN); `palette` renames the colours for the other visual styles."""
    t = LEGEND_TEXT
    if flipped:
        old = "hollow = OPEN, solid red = CLOSED"
        assert old in t
        t = t.replace(old, "hollow = CLOSED, solid red = OPEN")
    if locks:
        t += LOCK_TEXT
    if palette != "classic":
        n = COLOUR_NAMES[palette]
        for old, new in (("black lines", f"{n['pipe']} lines"), ("filled black dot", f"filled {n['pipe']} dot"),
                         ("Red bow-tie", f"{n['valve'].capitalize()} bow-tie"), ("solid red", f"solid {n['valve']}"),
                         ("A red triangle", f"A {n['valve']} triangle"), ("Blue shapes", f"{n['equip']} shapes"),
                         ("Green circles", f"{n['instr']} circles"), ("orange square", f"{n['lock']} square")):
            assert old in t or old == "orange square" and not locks, old
            t = t.replace(old, new)
        t = f"The background is {n['bg']}. " + t
    return t

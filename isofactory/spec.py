"""Drawing standard (the public 'legend') shared by the renderer and the raster verifier.

The raster verifier may only use this legend and the PNG pixels; it never sees the
generator's graph. That separation is what makes the verification independent.
"""

CELL = 40            # px per routing grid cell
MARGIN = 40          # px border around the grid
LINE_W = 3           # pipe stroke width
CROSS_GAP = 7        # half-gap (px) left in the broken pipe at a crossing
VALVE_HALF = 13      # half-length of a valve symbol along the pipe
VALVE_HALF_W = 9     # half-height of a valve symbol across the pipe
DOT_R = 6            # junction dot radius
EQUIP_CELLS = 2      # equipment boxes are EQUIP_CELLS x EQUIP_CELLS cells

# Colours (RGB). Semantics come from the legend, as on a colour-coded P&ID.
WHITE = (255, 255, 255)
PIPE = (0, 0, 0)               # process lines and junction dots
EQUIP = (20, 60, 200)          # equipment outline + tag text
VALVE = (190, 0, 0)            # valve symbol (outline; filled = CLOSED)
VALVE_TAG = (110, 110, 110)    # valve tag text

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EQUIP_FONT = 15
VALVE_FONT = 13

EQUIP_PREFIXES = ["TK", "P", "E", "R", "C"]  # tank, pump, exchanger, reactor, compressor

LEGEND_TEXT = (
    "Drawing conventions: black lines are process pipes. A filled black dot is a "
    "junction (pipes connect). Where one line is broken around another, the pipes "
    "cross WITHOUT connecting. Red bow-tie symbols are valves: hollow = OPEN, "
    "solid red = CLOSED. A closed valve blocks flow. Blue boxes are equipment."
)

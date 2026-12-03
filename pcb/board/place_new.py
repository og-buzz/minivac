#!/usr/bin/env python3
"""Put footprints that `ato build` has just dropped somewhere sensible. NOT a layout.

atopile puts every new footprint on a row at y = 0, x = 0, 10, 20 ... mm (outside the board).
This script moves ONLY footprints still sitting exactly on such a place (y = 0, x a multiple
of 10 mm, not locked, not a mounting hole) into a holding area INSIDE the board outline (the real outline: arc and camera notch).
Parts are packed by their courtyard rectangles (the bounding box of the F.CrtYd / B.CrtYd polygon; the footprint's own box,
grown by 0.25 mm, when it has no courtyard), biggest first, from the rear edge towards the front, 0.5 mm apart. The free area is the
outline shrunk by 1.5 mm, minus the four mounting-boss circles (8.4 mm diameter, plus the gap), the two wire-slot rectangles and the
courtyards of every footprint that is not being moved. A footprint that has been moved by hand is never touched, so running this
again changes nothing.

    python3 place_new.py            park the footprints that are still at atopile's drop position
    python3 place_new.py --repark   re-park EVERY footprint that is not locked (the mounting holes are locked by outline.py),
                                    to redo a loose arrangement; this throws away hand placement, locked parts stay

Order of use:  ato build  ->  python3 pcb/outline.py  ->  python3 pcb/board/place_new.py [--repark]
(it needs the outline for the board edges).
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")
EDGE_MARGIN = 1.5   # mm from the board edge to a part
GAP = 0.5           # mm between parts (courtyard to courtyard)
NO_COURTYARD_GROW = 0.25   # mm added around the box of a footprint that has no courtyard
BOSS_SIZE = 8.4     # mounting boss diameter (cad/layout.py INSERT_BOSS_D); parts keep out of its circle
HOLE_ADDRESSES = ("h1", "h2", "h3", "h4")
REPARK = "--repark" in sys.argv[1:]
if [a for a in sys.argv[1:] if a != "--repark"]:
    sys.exit("usage: place_new.py [--repark]")


def mm(v):
    return pcbnew.ToMM(v)


def is_hole(fp):
    return fp.HasFieldByName("atopile_address") and \
        fp.GetFieldByName("atopile_address").GetText() in HOLE_ADDRESSES


def at_drop_position(fp):
    x, y = mm(fp.GetPosition().x), mm(fp.GetPosition().y)
    return abs(y) < 1e-3 and abs(x / 10.0 - round(x / 10.0)) < 1e-4 and not fp.IsLocked() \
        and not is_hole(fp)


def wanted(fp):
    """Does this footprint get parked?"""
    if fp.IsLocked() or is_hole(fp):
        return False
    return True if REPARK else at_drop_position(fp)


def rect(fp):
    """Courtyard box of the footprint as (x0, y0, x1, y1) in mm (union of both courtyard layers;
    the footprint's own box without text, grown a little, if it has none)."""
    boxes = []
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = fp.GetCourtyard(layer)
        if c.OutlineCount():
            boxes.append(c.BBox())
    if boxes:
        return (min(mm(b.GetLeft()) for b in boxes), min(mm(b.GetTop()) for b in boxes),
                max(mm(b.GetRight()) for b in boxes), max(mm(b.GetBottom()) for b in boxes))
    b = fp.GetBoundingBox(False)
    g = NO_COURTYARD_GROW
    return mm(b.GetLeft()) - g, mm(b.GetTop()) - g, mm(b.GetRight()) + g, mm(b.GetBottom()) + g


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


if not os.path.exists(BOARD_FILE):
    sys.exit("board not found: " + BOARD_FILE + "\nRun `ato build` in pcb/board first.")
board = pcbnew.LoadBoard(BOARD_FILE)

edge = [d for d in board.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
if not edge:
    sys.exit("no Edge.Cuts in the board: run `python3 pcb/outline.py` first.")
box = board.ComputeBoundingBox(True)  # edge cuts only
top_edge = mm(box.GetTop())

moving = sorted((fp for fp in board.GetFootprints() if wanted(fp)),
                key=lambda f: (f.GetReference()[:1], int("".join(c for c in f.GetReference() if c.isdigit()) or 0)))
if not moving:
    print("no footprint at atopile's drop position: nothing to do")
    sys.exit(0)

obstacles = []   # rectangles (x0, y0, x1, y1) that must stay clear, without the gap
circles = []     # (cx, cy, r): mounting bosses
moving_ids = {f.m_Uuid.AsString() for f in moving}
for fp in board.GetFootprints():
    if is_hole(fp):
        circles.append((mm(fp.GetPosition().x), mm(fp.GetPosition().y), BOSS_SIZE / 2))
    if fp.m_Uuid.AsString() in moving_ids:
        continue
    obstacles.append(rect(fp))

# The real outline (arc, camera notch) is shrunk by the edge margin; the wire slots through the deck are obstacles.
outline = pcbnew.SHAPE_POLY_SET()
board.GetBoardPolygonOutlines(outline)
outline.Deflate(pcbnew.FromMM(EDGE_MARGIN), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.01))
sys.path.insert(0, os.path.join(HERE, "..", "..", "cad"))
try:
    import layout as L
    for s_ in (1, -1):   # robot (X, Y) -> board (150 - Y, 150 - X), see outline.py
        ys = sorted((150 - s_ * L.WIRE_Y0, 150 - s_ * L.WIRE_Y1))
        obstacles.append((ys[0] - EDGE_MARGIN, 150 - L.WIRE_X1 - EDGE_MARGIN,
                          ys[1] + EDGE_MARGIN, 150 - L.WIRE_X0 + EDGE_MARGIN))
except ImportError:
    pass

SAMPLE = 0.25


def in_free_area(c):
    """Rectangle c lies inside the shrunk outline (its border sampled every 0.25 mm; the notch
    corners are caught because the shrunk outline has no feature smaller than that) and clear of the boss circles."""
    x0, y0, x1, y1 = c
    nx = max(1, int((x1 - x0) / SAMPLE + 0.999))
    ny = max(1, int((y1 - y0) / SAMPLE + 0.999))
    pts = [(x0 + (x1 - x0) * i / nx, y) for i in range(nx + 1) for y in (y0, y1)]
    pts += [(x, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for x in (x0, x1)]
    if not all(outline.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py))) for px, py in pts):
        return False
    for cx, cy, r in circles:
        r += GAP
        nx_ = min(max(cx, x0), x1)   # nearest point of the rectangle to the centre
        ny_ = min(max(cy, y0), y1)
        if (nx_ - cx) ** 2 + (ny_ - cy) ** 2 < r * r:
            return False
    return True


STEP = 0.25
# biggest first (bottom-left fill)
moving.sort(key=lambda f: (-(rect(f)[3] - rect(f)[1]), -(rect(f)[2] - rect(f)[0]), f.GetReference()))
left, right = mm(box.GetLeft()), mm(box.GetRight())
rear = mm(box.GetBottom())
placed = []
for fp in moving:
    x0, y0, x1, y1 = rect(fp)
    w, h = x1 - x0, y1 - y0
    found = None
    ybot = rear                                           # from the rear edge towards the front
    while ybot - h >= top_edge and found is None:
        xx = left
        while xx + w <= right + 1e-9:
            cand = (xx, ybot - h, xx + w, ybot)
            hit = next((o for o in obstacles
                        if overlaps(cand, (o[0] - GAP, o[1] - GAP, o[2] + GAP, o[3] + GAP))), None)
            if hit is not None:
                xx = max(xx + STEP, hit[2] + GAP)         # step past the obstacle
                continue
            if in_free_area(cand):
                found = cand
                break
            xx += STEP
        ybot -= STEP
    if found is None:
        sys.exit(f"no room left in the board for {fp.GetReference()}")
    cand = found
    dx, dy = cand[0] - x0, cand[1] - y0
    pos = fp.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(pos.x + pcbnew.FromMM(dx), pos.y + pcbnew.FromMM(dy)))
    obstacles.append(cand)
    placed.append(fp.GetReference())

board.Save(BOARD_FILE)
print(f"parked {len(placed)} footprints inside the board (a holding area, not a layout): "
      + " ".join(placed))

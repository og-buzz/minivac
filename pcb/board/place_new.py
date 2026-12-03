#!/usr/bin/env python3
"""Put footprints that `ato build` has just dropped somewhere sensible. NOT a layout.

atopile puts every new footprint on a row at y = 0, x = 0, 10, 20 ... mm (outside the board).
This script moves ONLY footprints still sitting exactly on such a place (y = 0, x a multiple
of 10 mm, not locked, not a mounting hole) into a holding area INSIDE the board outline (the real outline: arc, camera notch, wings, and without the round boss holes).
Parts are packed by their courtyard rectangles (the bounding box of the F.CrtYd / B.CrtYd polygon; the footprint's own box,
grown by 0.25 mm, when it has no courtyard), biggest first, from the rear edge towards the front, 0.5 mm apart. The free area is the
outline shrunk by 1.5 mm, minus the four mounting-boss circles (8.4 mm diameter, plus the gap), the round holes through the board (Edge.Cuts circles, grown by the margin), the two wire-slot rectangles and the
courtyards of every footprint that is not being moved. A footprint that has been moved by hand is never touched, so running this
again changes nothing.

When the board is full, the rest is parked in a HOLDING AREA OUTSIDE the outline, behind the rear edge (the edge toward the robot's
origin, the largest board y), in rows as wide as the board and starting HOLD_OFFSET mm behind it. The script prints how many footprints
ended inside and how many outside, and one figure that matters: the sum of all courtyard areas as a percentage of the board's area,
with the connectors and the parts over TALL_MM mm tall (height from the 3D model's extent, see model_height) listed separately:
those must go on the top side.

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
HOLD_OFFSET = 10.0  # mm from the rear edge to the first row of the holding area outside the outline
TALL_MM = 4.0       # parts taller than this (and all connectors) must be on the top side
# height by hand where there is no 3D model: Seeed's own figure for the XIAO with its camera expansion fitted (SPEC.md, vision processor)
HEIGHT_BY_HAND = {"Seeed Studio XIAO ESP32S3 Sense": 15.0}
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


_height_cache = {}


def model_height(fp):
    """Height of the part in mm: the z extent of the vertices of its first 3D model (STEP), 0.0 if there is none.
    Rough (the corners of the solid, unrotated model coordinates), good enough to tell a 1 mm chip from a 5 mm inductor."""
    import re
    part = (fp.GetFieldByName("Manufacturer").GetText() + " " + fp.GetFieldByName("Partnumber").GetText()).strip() \
        if fp.HasFieldByName("Manufacturer") else ""
    if part in HEIGHT_BY_HAND:
        return HEIGHT_BY_HAND[part]
    models = fp.Models()
    if not models.size():
        return 0.0
    path = models[0].m_Filename.replace("${KIPRJMOD}", os.path.join(HERE, "layouts", "default")) \
        .replace("${KICAD9_3DMODEL_DIR}", "/usr/share/kicad/3dmodels")
    if path in _height_cache:
        return _height_cache[path]
    h = 0.0
    if os.path.exists(path) and path.lower().endswith((".step", ".stp")):
        txt = open(path, errors="ignore").read().replace("\n", "")
        pts = {m.group(1): float(m.group(2)) for m in re.finditer(
            r"#(\d+)\s*=\s*CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*[-+0-9.eE]+\s*,\s*[-+0-9.eE]+\s*,\s*([-+0-9.eE]+)\s*\)", txt)}
        verts = {m.group(1) for m in re.finditer(r"VERTEX_POINT\s*\(\s*'[^']*'\s*,\s*#(\d+)\s*\)", txt)}
        zs = [z for i, z in pts.items() if i in verts]   # only the solid's corners, not the axis placements
        if zs:
            h = max(zs) - min(zs)
    _height_cache[path] = h
    return h


def poly_area(fp):
    """Courtyard area in mm2 (the polygon's own area; the grown box of the footprint when it has no courtyard)."""
    a = 0.0
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = fp.GetCourtyard(layer)
        if c.OutlineCount():
            a += c.Area() / 1e12
    if a:
        return a, True
    r = rect(fp)
    return (r[2] - r[0]) * (r[3] - r[1]), False


def report(board, left, right, top_edge, rear):
    """Counts inside/outside the outline and the courtyard area as a percentage of the board's area."""
    outl = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outl)
    board_area = outl.Area() / 1e12
    inside = outside = 0
    tot = conn = tall = 0.0
    n_conn, n_tall, n_cy, tall_list = 0, 0, 0, []
    for fp in board.GetFootprints():
        r = rect(fp)
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        if outl.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(cx), pcbnew.FromMM(cy))):
            inside += 1
        else:
            outside += 1
        a, has_cy = poly_area(fp)
        n_cy += has_cy
        tot += a
        ref = fp.GetReference()
        is_conn = ref.startswith("J")
        h = model_height(fp)
        if is_conn:
            conn += a
            n_conn += 1
            tall_list.append((ref, a, h, "connector"))
        elif h > TALL_MM:
            tall += a
            n_tall += 1
            tall_list.append((ref, a, h, "taller than %.0f mm" % TALL_MM))
    n = inside + outside
    print(f"footprints: {n}; inside the outline {inside}, outside (holding area) {outside}")
    print(f"courtyard area: {tot:.0f} mm2 = {100 * tot / board_area:.1f} % of the board's area ({board_area:.0f} mm2); "
          f"{n_cy} of {n} footprints have a courtyard, the others use their box grown by {NO_COURTYARD_GROW} mm")
    print(f"  connectors (J): {n_conn}, {conn:.0f} mm2 = {100 * conn / board_area:.1f} %;  other parts over {TALL_MM:.0f} mm tall: "
          f"{n_tall}, {tall:.0f} mm2 = {100 * tall / board_area:.1f} %  (all of these must go on the top side)")
    print("  top-side parts: " + ", ".join(f"{r} {a:.0f} mm2 {h:.1f} mm ({why})" for r, a, h, why in
                                           sorted(tall_list, key=lambda t: natural_key(t[0]))))


def natural_key(ref):
    import re
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ref)]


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
    report(board, mm(box.GetLeft()), mm(box.GetRight()), top_edge, mm(box.GetBottom()))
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

# The round holes through the board (Edge.Cuts circles: the two holes round the lid bosses) are obstacles too, grown by the edge margin
# (their rim is a board edge). The outline polygon below also has them as holes; the explicit circles make the keep-out certain.
n_edge_holes = 0
for d in edge:
    if d.GetShape() == pcbnew.SHAPE_T_CIRCLE:
        c = d.GetCenter()
        circles.append((mm(c.x), mm(c.y), mm(d.GetRadius()) + EDGE_MARGIN - GAP))   # in_free_area adds GAP
        n_edge_holes += 1

# The real outline (arc, camera notch, wing steps) is shrunk by the edge margin; the wire slots through the deck are obstacles.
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
print(f"obstacles: {len(circles) - n_edge_holes} mounting bosses, {n_edge_holes} round holes in the outline (Edge.Cuts circles)")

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
overflow = []
parked_outside = []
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
        overflow.append(fp)
        continue
    cand = found
    dx, dy = cand[0] - x0, cand[1] - y0
    pos = fp.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(pos.x + pcbnew.FromMM(dx), pos.y + pcbnew.FromMM(dy)))
    obstacles.append(cand)
    placed.append(fp.GetReference())

# The board is full: the rest goes into rows behind the rear edge, outside the outline (a holding area, as wide as the board).
# Biggest first (the list is already sorted that way); a new row starts when the next part does not fit the row's width.
if overflow:
    xx, row_top, row_h = left, rear + HOLD_OFFSET, 0.0
    for fp in overflow:
        x0, y0, x1, y1 = rect(fp)
        w, h = x1 - x0, y1 - y0
        if xx + w > right and row_h > 0:
            xx, row_top, row_h = left, row_top + row_h + GAP, 0.0
        dx, dy = xx - x0, row_top - y0
        pos = fp.GetPosition()
        fp.SetPosition(pcbnew.VECTOR2I(pos.x + pcbnew.FromMM(dx), pos.y + pcbnew.FromMM(dy)))
        xx += w + GAP
        row_h = max(row_h, h)
        parked_outside.append(fp.GetReference())

board.Save(BOARD_FILE)
print(f"parked {len(placed)} footprints inside the board (a holding area, not a layout): "
      + " ".join(placed))
if parked_outside:
    print(f"board full: parked {len(parked_outside)} footprints outside the outline, behind the rear edge, in rows: "
          + " ".join(parked_outside))
report(board, left, right, top_edge, rear)

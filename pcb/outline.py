#!/usr/bin/env python3
"""Draw the mechanical layers of the main board into the atopile board, from cad/layout.py.

Loads board/layouts/default/default.kicad_pcb (made by `ato build`) and
  * removes the drawings an earlier run made (their UUIDs are listed in the board's
    title-block comment 9, which `ato build` keeps, like the drawings themselves) and draws
    them again: board outline (Edge.Cuts), keep-out and reference markings and texts on the
    User layers. (A PCB group was tried first: `ato build` deletes the members of any named
    group it does not know, so the drawings vanished on every build.);
  * moves the four footprints whose `atopile_address` is h1...h4 (the M3 holes declared
    in board/main.ato) to cad/layout.py PCB_BOSS, locks them and hides their references;
  * sets the auxiliary origin to the robot origin (ato resets it on every build).
Footprints, tracks and zones are not touched otherwise. Order of use: `ato build`, then this.

Coordinate mapping (robot frame: X forward, Y left, Z up, origin on the centre line).
Viewed from above with the robot's front at the top of the screen:
    kicad_x = X_OFF - Y_robot        kicad_y = Y_OFF - X_robot     (KiCad y points down)
with X_OFF = Y_OFF = 150 mm so the board sits on an A4 sheet. The board's auxiliary
(drill/place) origin is set at the robot origin, which is outside the board (X = 0).

Run:  python3 pcb/outline.py        (from anywhere; after `ato build` in pcb/board)
"""
import os
import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
import layout as L  # noqa: E402
import pcbnew  # noqa: E402

# ------------------------------------------------------------ board-only numbers (mm)
REAR_X = 33.0       # rear edge of the board, 2.2 ahead of the fan scroll's front-most point (30.8)
HALF_W = 44.8       # the centre section (rear edge at REAR_X) ends at Y = +-HALF_W, where the edge steps forward to the wings
WING_X = 39.0       # wing rear edge: from |Y| = HALF_W outward to the front arc
WING_TRAY_CLEAR = 3.0   # minimum gap between the wing's rear edge and the cell trays' front walls
BOSS_HOLE_EXTRA = 1.0   # a lid boss that falls inside the outline gets a round hole of radius LID_BOSS_D / 2 + this
BOSS_COPPER_CLEAR = 1.0 # minimum gap between any boss and the board's copper area, unless the boss has a hole or a mounting hole
SCROLL_CLEAR = 2.0  # minimum gap between the rear edge and the fan scroll wall
CAM_NOTCH_X = 75.5  # camera notch removes X >= this ...
CAM_NOTCH_HW = 6.0  # ... and |Y| <= this (the camera module is X 76.5..83, |Y| <= 4)
FRONT_R = L.R_UP_IN - 1.0   # 82.4: front arc about the origin, 1.0 inside the Top's wall
HOLE_EDGE_MIN = 3.5 # minimum hole centre to board edge
# window sizes in the front wall / jack hole (from cad/SPEC.md item 9; layout.py has no names)
CAM_WIN_D, SENS_WIN_W, SENS_Y = 9.0, 10.0, -20.0
JACK_HOLE_D, JACK_Z = 8.2, 63.0

X_OFF = Y_OFF = 150.0
BOARD_FILE = os.path.join(HERE, "board", "layouts", "default", "default.kicad_pcb")
TAG_COMMENT = 8                      # title-block comment 9 holds "outline.py: <uuid>,<uuid>,..."
TAG_PREFIX = "outline.py: "
HOLE_ADDRESSES = ["h1", "h2", "h3", "h4"]   # atopile_address of the holes, in PCB_BOSS order


def to_kicad(x, y):
    """Robot (X, Y) in mm -> KiCad (x, y) in mm."""
    return X_OFF - y, Y_OFF - x


def pt(x, y):
    kx, ky = to_kicad(x, y)
    return pcbnew.VECTOR2I(pcbnew.FromMM(kx), pcbnew.FromMM(ky))


if not os.path.exists(BOARD_FILE):
    raise SystemExit("board not found: " + BOARD_FILE + "\nRun `ato build` in pcb/board first.")
board = pcbnew.LoadBoard(BOARD_FILE)
made = []   # the drawings made by this run
EDGE, DWG, CMT = pcbnew.Edge_Cuts, pcbnew.Dwgs_User, pcbnew.Cmts_User


def line(a, b, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(layer)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*b))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


def arc(a, mid, b, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetLayer(layer)
    s.SetArcGeometry(pt(*a), pt(*mid), pt(*b))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


def circle(c, r, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetLayer(layer)
    s.SetStart(pt(*c))
    s.SetEnd(pt(c[0] + r, c[1]))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


def poly(pts, layer):
    for i in range(len(pts)):
        line(pts[i], pts[(i + 1) % len(pts)], layer)


def text(s, at, layer=DWG, size=1.0, mirror_rot=0.0, left=True):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetLayer(layer)
    t.SetPosition(pt(*at))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * 0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if left else pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    t.SetTextAngle(pcbnew.EDA_ANGLE(mirror_rot, pcbnew.DEGREES_T))
    board.Add(t)
    made.append(t)


def mark(p, layer=DWG, r=0.8):
    line((p[0] - r, p[1]), (p[0] + r, p[1]), layer)
    line((p[0], p[1] - r), (p[0], p[1] + r), layer)


def polar(r, a_deg):
    return r * cos(radians(a_deg)), r * sin(radians(a_deg))


# ------------------------------------------------------------ geometry
# Outline, robot frame, going round: centre rear edge X = REAR_X for |Y| <= HALF_W; at |Y| = HALF_W a step forward to X = WING_X;
# the wing's rear edge runs outward along X = WING_X to the front arc (radius FRONT_R about the origin); the arc runs round the front to the camera notch.
y_wing = sqrt(FRONT_R ** 2 - WING_X ** 2)           # where the wing's rear edge meets the arc
x_notch = sqrt(FRONT_R ** 2 - CAM_NOTCH_HW ** 2)    # where the notch side meets the arc
a_wing = degrees(atan2(y_wing, WING_X))
a_notch = degrees(atan2(CAM_NOTCH_HW, x_notch))


def edge_xy(y):
    """X of the front edge at lateral position y (arc, or the notch floor inside the notch)."""
    return CAM_NOTCH_X if abs(y) <= CAM_NOTCH_HW else sqrt(FRONT_R ** 2 - y * y)


def in_board(x, y):
    """Point inside the outer outline (holes not subtracted)."""
    if hypot(x, y) > FRONT_R:
        return False
    if abs(y) <= CAM_NOTCH_HW and x >= CAM_NOTCH_X:
        return False
    return x >= (REAR_X if abs(y) <= HALF_W else WING_X)


# boundary pieces for distances: segments, arcs (about the origin, angle range in degrees) and the inner circles
SEGS = [((REAR_X, -HALF_W), (REAR_X, HALF_W)),
        ((REAR_X, HALF_W), (WING_X, HALF_W)), ((REAR_X, -HALF_W), (WING_X, -HALF_W)),
        ((WING_X, HALF_W), (WING_X, y_wing)), ((WING_X, -HALF_W), (WING_X, -y_wing)),
        ((x_notch, CAM_NOTCH_HW), (CAM_NOTCH_X, CAM_NOTCH_HW)), ((x_notch, -CAM_NOTCH_HW), (CAM_NOTCH_X, -CAM_NOTCH_HW)),
        ((CAM_NOTCH_X, -CAM_NOTCH_HW), (CAM_NOTCH_X, CAM_NOTCH_HW))]
ARCS = [(a_notch, a_wing), (-a_wing, -a_notch)]
# lid bosses that fall inside the new outline (hole round them)
BOSS_HOLES = [(bx, by) for bx, by in L.LID_BOSS_EDGE if in_board(bx, by)]
HOLE_R = L.LID_BOSS_D / 2 + BOSS_HOLE_EXTRA


def d_seg(p, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * vx + (p[1] - ay) * vy) / (vx * vx + vy * vy)))
    return hypot(p[0] - ax - t * vx, p[1] - ay - t * vy)


def d_arc(p, a0, a1):
    ang = degrees(atan2(p[1], p[0]))
    if a0 <= ang <= a1:
        return abs(hypot(*p) - FRONT_R)
    return min(hypot(p[0] - FRONT_R * cos(radians(a)), p[1] - FRONT_R * sin(radians(a))) for a in (a0, a1))


def dist_to_outer_edge(p):
    """Distance from p to the outer outline (rear, step, wings, arcs, notch), inside or outside."""
    return min([d_seg(p, a, b) for a, b in SEGS] + [d_arc(p, a0, a1) for a0, a1 in ARCS])


def dist_to_edge(p):
    """Distance from a point inside the board to the nearest edge, the edges of the boss holes included."""
    return min([dist_to_outer_edge(p)] + [hypot(p[0] - hx, p[1] - hy) - HOLE_R for hx, hy in BOSS_HOLES])


def copper_gap(p):
    """Distance from p to the copper area (the outline minus the boss holes): 0 inside the copper."""
    inside_holes = [HOLE_R - hypot(p[0] - hx, p[1] - hy) for hx, hy in BOSS_HOLES if hypot(p[0] - hx, p[1] - hy) < HOLE_R]
    if inside_holes:
        return min(inside_holes)
    return 0.0 if in_board(*p) else dist_to_outer_edge(p)


# ------------------------------------------------------------ assertions
print("Assertions")
def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ("  " + detail if detail else ""))
    if not cond:
        raise SystemExit("assertion failed: " + name)

scroll_front = L.FAN_C[0] + L.scroll_out(0.0)
gap = min(hypot(REAR_X - L.FAN_C[0], y - L.FAN_C[1]) -
          L.scroll_out(degrees(atan2(y - L.FAN_C[1], REAR_X - L.FAN_C[0])))
          for y in [-HALF_W + i * 2 * HALF_W / 400 for i in range(401)])
check("rear edge clear of the scroll wall", gap >= SCROLL_CLEAR - 1e-9,
      f"min gap {gap:.2f} >= {SCROLL_CLEAR} (scroll front-most point X = {scroll_front:.1f})")

# wing against the cell trays: the walls of the trays are THIN thick, the inner rectangles are (x0, x1, y0, y1)
for name, (tx0, tx1, ty0, ty1) in zip("ABC", L.tray_rects()):
    if max(abs(ty0), abs(ty1)) > HALF_W:     # the tray lies under a wing (Y beyond the centre section)
        wall_front = tx1 + L.THIN
        check(f"wing rear edge ahead of the front wall of tray {name}", WING_X - wall_front >= WING_TRAY_CLEAR - 1e-9,
              f"{WING_X - wall_front:.2f} >= {WING_TRAY_CLEAR} (wall front face X = {wall_front:.1f}, wing edge X = {WING_X:g})")

check("outline stays inside R_UP_IN", FRONT_R <= L.R_UP_IN - 1.0 + 1e-9,
      f"front arc radius {FRONT_R:.1f}, wall inner radius {L.R_UP_IN:.1f}: gap {L.R_UP_IN - FRONT_R:.2f} >= 1.0")
check("lid bosses inside the outline get a hole (two expected)", len(BOSS_HOLES) == 2,
      "at " + ", ".join(f"({x:g}, {y:g})" for x, y in BOSS_HOLES) + f", hole radius {HOLE_R:g}")

# every lid boss and every board boss: 1.0 from the copper unless it has a hole or a mounting hole
for bx, by in L.lid_bosses():
    has_hole = (bx, by) in BOSS_HOLES
    g = copper_gap((bx, by)) - L.LID_BOSS_D / 2
    check(f"lid boss ({bx:.1f}, {by:.1f}) {'has a hole' if has_hole else 'is clear of the copper'}",
          has_hole and HOLE_R - L.LID_BOSS_D / 2 >= BOSS_COPPER_CLEAR - 1e-9 or (not has_hole and g >= BOSS_COPPER_CLEAR - 1e-9),
          (f"hole radius {HOLE_R:g} - boss radius {L.LID_BOSS_D / 2:g} = {HOLE_R - L.LID_BOSS_D / 2:.2f}" if has_hole else f"gap {g:.2f}") + f" >= {BOSS_COPPER_CLEAR}")
check("every board boss (PCB_BOSS) carries a mounting hole", len(L.PCB_BOSS) == len(HOLE_ADDRESSES),
      f"{len(L.PCB_BOSS)} bosses, holes {', '.join(HOLE_ADDRESSES)} are placed on them below")

for hx, hy in L.PCB_BOSS:
    d = dist_to_edge((hx, hy))
    check(f"mounting hole ({hx:.0f}, {hy:.0f}) inside, edge distance", in_board(hx, hy) and d >= HOLE_EDGE_MIN, f"{d:.2f} >= {HOLE_EDGE_MIN}")

# ------------------------------------------------------------ outline (Edge.Cuts)
line((REAR_X, -HALF_W), (REAR_X, HALF_W), EDGE)                       # rear, centre section
for s_ in (1, -1):
    line((REAR_X, s_ * HALF_W), (WING_X, s_ * HALF_W), EDGE)          # step forward
    line((WING_X, s_ * HALF_W), (WING_X, s_ * y_wing), EDGE)          # wing rear edge
    am = radians((a_wing + a_notch) / 2)                              # front arc, wing to notch
    arc((WING_X, s_ * y_wing), (FRONT_R * cos(am), s_ * FRONT_R * sin(am)), (x_notch, s_ * CAM_NOTCH_HW), EDGE)
    line((x_notch, s_ * CAM_NOTCH_HW), (CAM_NOTCH_X, s_ * CAM_NOTCH_HW), EDGE)   # notch sides
line((CAM_NOTCH_X, -CAM_NOTCH_HW), (CAM_NOTCH_X, CAM_NOTCH_HW), EDGE)          # notch floor
for hx, hy in BOSS_HOLES:                                             # holes round the lid bosses
    circle((hx, hy), HOLE_R, EDGE)
# cut-outs over the deck's two wire slots (layout stage 2): the slots (cad/layout.py WIRE_X0..X1, |Y| WIRE_Y0..Y1) lie under the
# board, so the motor and floor-sensor leads that come up through them would meet the board's underside 6 mm higher. Each cut-out
# is the slot grown by SLOT_CUT_MARGIN on every side, corners rounded with SLOT_CUT_R (a routed inside corner needs a radius).
SLOT_CUT_MARGIN = 0.3   # mm: covers the board's position tolerance on its bosses; the leads are no wider than the deck's slot
SLOT_CUT_R = 1.0        # mm
for s_ in (1, -1):
    xa, xb = L.WIRE_X0 - SLOT_CUT_MARGIN, L.WIRE_X1 + SLOT_CUT_MARGIN
    ya, yb = s_ * (L.WIRE_Y0 - SLOT_CUT_MARGIN), s_ * (L.WIRE_Y1 + SLOT_CUT_MARGIN)
    y0c, y1c = min(ya, yb), max(ya, yb)
    r_ = SLOT_CUT_R
    line((xa + r_, y0c), (xb - r_, y0c), EDGE)
    line((xb, y0c + r_), (xb, y1c - r_), EDGE)
    line((xb - r_, y1c), (xa + r_, y1c), EDGE)
    line((xa, y1c - r_), (xa, y0c + r_), EDGE)
    k_ = r_ * (1 - 1 / sqrt(2))
    for (cx_, cy_), (a_, m_, b_) in (
            ((xa + r_, y0c + r_), ((xa + r_, y0c), (xa + k_, y0c + k_), (xa, y0c + r_))),
            ((xb - r_, y0c + r_), ((xb, y0c + r_), (xb - k_, y0c + k_), (xb - r_, y0c))),
            ((xb - r_, y1c - r_), ((xb - r_, y1c), (xb - k_, y1c - k_), (xb, y1c - r_))),
            ((xa + r_, y1c - r_), ((xa, y1c - r_), (xa + k_, y1c - k_), (xa + r_, y1c)))):
        arc(a_, m_, b_, EDGE)
    check(f"wire-slot cut-out at |Y| {L.WIRE_Y0:g}..{L.WIRE_Y1:g} inside the outline, clear of the mounting holes",
          all(in_board(x_, y_) and dist_to_outer_edge((x_, y_)) >= 2.0 for x_ in (xa, xb) for y_ in (y0c, y1c))
          and min(hypot(max(xa - hx, 0, hx - xb), max(y0c - hy, 0, hy - y1c)) for hx, hy in L.PCB_BOSS) >= HOLE_EDGE_MIN,
          f"X {xa:g}..{xb:g}, Y {y0c:g}..{y1c:g}, corner radius {r_:g}")

# area: polygon of the straight-sided shape plus the circular segments of the arcs, minus the boss holes
def seg_area(a0, a1, r):  # area between an arc and its chord, angles a0..a1 (deg)
    th = radians(a1 - a0)
    return r * r / 2 * (th - sin(th))
poly_pts = [(REAR_X, -HALF_W), (REAR_X, HALF_W), (WING_X, HALF_W), (WING_X, y_wing), (x_notch, CAM_NOTCH_HW),
            (CAM_NOTCH_X, CAM_NOTCH_HW), (CAM_NOTCH_X, -CAM_NOTCH_HW), (x_notch, -CAM_NOTCH_HW),
            (WING_X, -y_wing), (WING_X, -HALF_W)]
n_pts = len(poly_pts)
shoelace = abs(sum(poly_pts[i][0] * poly_pts[(i + 1) % n_pts][1] - poly_pts[(i + 1) % n_pts][0] * poly_pts[i][1]
                   for i in range(n_pts))) / 2
area_outer = shoelace + 2 * seg_area(a_notch, a_wing, FRONT_R)
cut_w, cut_h = L.WIRE_X1 - L.WIRE_X0 + 2 * SLOT_CUT_MARGIN, L.WIRE_Y1 - L.WIRE_Y0 + 2 * SLOT_CUT_MARGIN
cut_area = cut_w * cut_h - (4 - pi) * SLOT_CUT_R ** 2
area = area_outer - len(BOSS_HOLES) * pi * HOLE_R ** 2 - 2 * cut_area
print(f"\nBoard area: {area:.1f} mm2  ({area / 100:.1f} cm2)  = outer outline {area_outer:.1f} minus {len(BOSS_HOLES)} boss holes of {pi * HOLE_R ** 2:.1f} each"
      f" and 2 wire-slot cut-outs of {cut_area:.1f} ({cut_w:g} x {cut_h:g} mm)")

# ------------------------------------------------------------ erase the earlier run's drawings
tb = board.GetTitleBlock()
old = tb.GetComment(TAG_COMMENT)
old_ids = set(old[len(TAG_PREFIX):].split(",")) if old.startswith(TAG_PREFIX) else set()
removed = 0
for item in list(board.GetDrawings()):
    if item.m_Uuid.AsString() in old_ids:
        board.RemoveNative(item)
        removed += 1
for grp in [g for g in board.Groups() if g.GetName() == "outline.py drawings"]:   # left by a first version
    board.RemoveNative(grp)

# ------------------------------------------------------------ mounting holes (declared in main.ato)
holes = {}
for fp in board.GetFootprints():
    if fp.HasFieldByName("atopile_address"):
        addr = fp.GetFieldByName("atopile_address").GetText()
        if addr in HOLE_ADDRESSES:
            holes[addr] = fp
missing = [a for a in HOLE_ADDRESSES if a not in holes]
if missing:
    raise SystemExit("mounting hole footprint(s) missing from the board: " + ", ".join(missing) +
                     "\nDeclare h1...h4 in pcb/board/main.ato and run `ato build` in pcb/board first.")
for addr, (hx, hy) in zip(HOLE_ADDRESSES, L.PCB_BOSS):
    fp = holes[addr]
    fp.SetPosition(pt(hx, hy))
    fp.SetOrientationDegrees(0)
    fp.SetLocked(True)
    fp.Reference().SetVisible(False)
    # boss outline on the underside: nothing but the board touches the boss top
    circle((hx, hy), L.INSERT_BOSS_D / 2, DWG)
    text("boss: no parts on underside", (hx - 5.0, hy - 6.2 if hy > 0 else hy + 6.2), DWG, 0.8)

# ------------------------------------------------------------ markings (User layers)
# wire slots through the deck
for s in (1, -1):
    y0, y1 = sorted((s * L.WIRE_Y0, s * L.WIRE_Y1))
    poly([(L.WIRE_X0, y0), (L.WIRE_X1, y0), (L.WIRE_X1, y1), (L.WIRE_X0, y1)], DWG)
    text("wire slot", ((L.WIRE_X0 + L.WIRE_X1) / 2 - 0.5, (L.WIRE_Y0 + L.WIRE_Y1) / 2 * s + 4.0), DWG, 0.9, 0)

# fan motor wire notch (scroll wall at angle 0), behind the rear edge
mark((scroll_front, 0.0))
text(f"fan wire notch X={scroll_front:.1f}, Y=0 (3 wires)", (scroll_front - 3.0, 16.0), DWG, 1.0, 0)

# charge jack axis: ray from the origin at JACK_A; it meets the curved front edge (the arc) at radius FRONT_R
ja = L.JACK_A
ux, uy = cos(radians(ja)), sin(radians(ja))
jack_pt = (FRONT_R * ux, FRONT_R * uy)
check("charge jack axis meets the curved edge", in_board(jack_pt[0] - 1e-6 * ux, jack_pt[1] - 1e-6 * uy) and a_notch < abs(degrees(atan2(uy, ux))) < a_wing,
      f"axis at {ja:.0f} deg, the arc spans {a_notch:.1f}..{a_wing:.1f} deg either side of the centre line")
line(jack_pt, (L.R_UP_IN * ux, L.R_UP_IN * uy), DWG, 0.3)
mark(jack_pt, DWG, 1.5)
circle(((L.R_UP_IN) * ux, (L.R_UP_IN) * uy), JACK_HOLE_D / 2, DWG)
text("charge jack axis meets the edge here, hole centre Z 63", (jack_pt[0] - 12.0, jack_pt[1] - 3.0), DWG, 1.0, 0)
print(f"Charge jack: angle {ja:.0f} deg meets the front arc at X={jack_pt[0]:.1f}, Y={jack_pt[1]:.1f}")

# wings: no support beyond the four mounting holes
for s_ in (1, -1):
    wx, wy = 46.0, s_ * 62.0
    check(f"wing note position ({wx:g}, {wy:g}) inside the outline", in_board(wx, wy) and dist_to_edge((wx, wy)) >= 2.0,
          f"edge distance {dist_to_edge((wx, wy)):.1f}")
    mark((wx, wy), CMT, 1.5)
    text("needs a boss here", (wx - 4.0, wy + (2.5 if s_ > 0 else -2.5)), CMT, 1.0, 0)

# camera and distance-sensor windows on the front edge
cam_x = CAM_NOTCH_X
line((cam_x, -CAM_WIN_D / 2), (cam_x, CAM_WIN_D / 2), DWG, 0.3)
text(f"camera window dia {CAM_WIN_D:g}, Y=0", (86.0, 10.0), DWG, 1.0, 0)
line((cam_x + 1.0, 0.0), (84.8, 0.0), DWG, 0.1)
sx = edge_xy(SENS_Y)
line((sx, SENS_Y - SENS_WIN_W / 2), (sx, SENS_Y + SENS_WIN_W / 2), DWG, 0.3)
mark((sx, SENS_Y))
text(f"distance sensor window {SENS_WIN_W:g} wide, Y={SENS_Y:g}", (83.5, SENS_Y + 6.0), DWG, 1.0, 0)

# clearances and origin
cx, cy = to_kicad(0, 0)
text("board underside to deck top (Z_INLET 53.6): 6.0 mm", (44.0, 20.0), CMT, 0.9, 0)
text("board top to lid underside (Z_FANTOP 73.5): 12.3 mm", (46.5, 20.0), CMT, 0.9, 0)
text(f"board 1.6 thick, underside Z={L.PCB_BOSS_Z1:g}", (49.0, 20.0), CMT, 0.9, 0)
line((-3, 0), (3, 0), CMT, 0.2)
line((0, -3), (0, 3), CMT, 0.2)
text("robot origin (X=0, Y=0)", (-4.0, 4.0), CMT, 1.0, 0)

# ------------------------------------------------------------ tag, origin, save
tb.SetComment(TAG_COMMENT, TAG_PREFIX + ",".join(i.m_Uuid.AsString() for i in made))
board.GetDesignSettings().SetAuxOrigin(pt(0, 0))
board.Save(BOARD_FILE)
print(f"\n{removed} old drawings removed, {len(made)} drawn, 4 holes placed and locked, aux origin set")
print("saved", os.path.relpath(BOARD_FILE, os.path.join(HERE, "..")))

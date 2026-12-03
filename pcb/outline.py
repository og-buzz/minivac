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
from math import atan2, cos, degrees, hypot, radians, sin, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
import layout as L  # noqa: E402
import pcbnew  # noqa: E402

# ------------------------------------------------------------ board-only numbers (mm)
REAR_X = 33.0       # rear edge of the board, 2.2 ahead of the fan scroll's front-most point (30.8)
HALF_W = 44.8       # side edges at Y = +-HALF_W: lid bosses at (50, +-50) stay 1.0 outside
WALL_CLEAR = 1.0    # minimum gap between the board edge and a lid boss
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
x_side = sqrt(FRONT_R ** 2 - HALF_W ** 2)           # where the side edge meets the arc
x_notch = sqrt(FRONT_R ** 2 - CAM_NOTCH_HW ** 2)    # where the notch side meets the arc
a_side = degrees(atan2(HALF_W, x_side))
a_notch = degrees(atan2(CAM_NOTCH_HW, x_notch))


def edge_xy(y):
    """X of the front edge at lateral position y (arc, or the notch floor inside the notch)."""
    return CAM_NOTCH_X if abs(y) <= CAM_NOTCH_HW else sqrt(FRONT_R ** 2 - y * y)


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
for bx, by in L.LID_BOSS_EDGE[:2]:
    d = abs(by) - L.LID_BOSS_D / 2 - HALF_W
    # also against the front arc / rear edge: the boss is beside the side edge, so the side edge is the nearest
    check(f"lid boss ({bx:.0f}, {by:.0f}) outside the board", d >= WALL_CLEAR - 1e-9 and bx - REAR_X > 0
          and x_side > bx, f"{d:.2f} >= {WALL_CLEAR}")


def dist_to_edge(x, y):
    """Distance from a point inside the board to the nearest edge (rear, sides, arc, notch)."""
    d = [x - REAR_X, HALF_W - abs(y), FRONT_R - hypot(x, y)]
    if x > CAM_NOTCH_X - 1e-9:   # the point is beside the notch
        d.append(abs(y) - CAM_NOTCH_HW)
    d.append(hypot(max(CAM_NOTCH_X - x, 0.0), max(CAM_NOTCH_HW - abs(y), 0.0))
             if abs(y) < CAM_NOTCH_HW else 1e9)
    return min(d)

for hx, hy in L.PCB_BOSS:
    d = dist_to_edge(hx, hy)
    check(f"hole ({hx:.0f}, {hy:.0f}) inside, edge distance", d >= HOLE_EDGE_MIN, f"{d:.2f} >= {HOLE_EDGE_MIN}")

# ------------------------------------------------------------ outline (Edge.Cuts)
line((REAR_X, -HALF_W), (REAR_X, HALF_W), EDGE)                       # rear
line((REAR_X, HALF_W), (x_side, HALF_W), EDGE)                        # side +Y
line((REAR_X, -HALF_W), (x_side, -HALF_W), EDGE)                      # side -Y
for s in (1, -1):                                                     # front arcs
    am = radians((a_side + a_notch) / 2)
    arc((x_side, s * HALF_W), (FRONT_R * cos(am), s * FRONT_R * sin(am)),
        (x_notch, s * CAM_NOTCH_HW), EDGE)
    line((x_notch, s * CAM_NOTCH_HW), (CAM_NOTCH_X, s * CAM_NOTCH_HW), EDGE)   # notch sides
line((CAM_NOTCH_X, -CAM_NOTCH_HW), (CAM_NOTCH_X, CAM_NOTCH_HW), EDGE)          # notch floor

# area: polygon area of the straight-sided shape plus the circular segments of the arcs
def seg_area(a0, a1, r):  # sector minus triangle between angles a0..a1 (deg), area between arc and chord
    th = radians(a1 - a0)
    return r * r / 2 * (th - sin(th))
poly_pts = [(REAR_X, -HALF_W), (REAR_X, HALF_W), (x_side, HALF_W), (x_notch, CAM_NOTCH_HW),
            (CAM_NOTCH_X, CAM_NOTCH_HW), (CAM_NOTCH_X, -CAM_NOTCH_HW), (x_notch, -CAM_NOTCH_HW),
            (x_side, -HALF_W)]
shoelace = abs(sum(poly_pts[i][0] * poly_pts[(i + 1) % 8][1] - poly_pts[(i + 1) % 8][0] * poly_pts[i][1]
                   for i in range(8))) / 2
area = shoelace + 2 * seg_area(a_notch, a_side, FRONT_R)
print(f"\nBoard area: {area:.1f} mm2  ({area / 100:.1f} cm2)")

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

# charge jack axis: ray from the origin at JACK_A, hits the board edge
ja = L.JACK_A
ux, uy = cos(radians(ja)), sin(radians(ja))
t_arc = FRONT_R                                   # ray hits the arc at t = FRONT_R
t_side = HALF_W / abs(uy)                         # or the side edge at Y = +-HALF_W
t_hit = min(t_arc, t_side)
jack_pt = (t_hit * ux, t_hit * uy)
line(jack_pt, (L.R_UP_IN * ux, L.R_UP_IN * uy), DWG, 0.3)
mark(jack_pt)
circle(((L.R_UP_IN) * ux, (L.R_UP_IN) * uy), JACK_HOLE_D / 2, DWG)
text("charge jack axis, hole centre Z 63", (jack_pt[0] - 5.0, jack_pt[1] - 2.0), DWG, 1.0, 0)
print(f"Charge jack: angle {ja:.0f} deg hits the board edge at X={jack_pt[0]:.1f}, Y={jack_pt[1]:.1f} "
      f"({'side edge' if t_side < t_arc else 'front arc'})")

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

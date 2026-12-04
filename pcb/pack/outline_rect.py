#!/usr/bin/env python3
"""Draw the outline of the pack board into the atopile board, place its two holes, and label the wire pads.

The outline is a plain rectangle, 56.5 x 22.3 mm with 1 mm corner radius: the size the layout needs (see README
"The board"), long and narrow so it fits between the cells. The body of the robot has no fixed place for it yet;
if the body later asks for another shape, change the numbers below and the layout in layout_pack.py with them
(layout_pack.py checks that W and H here equal its own and stops otherwise).
The two M3 holes h1 and h2 sit at the two ends, between the two power wires of each end.

Loads layouts/default/default.kicad_pcb (made by `ato build`) and
  * removes the Edge.Cuts drawings an earlier run made (their UUIDs are kept in title-block comment 9,
    which `ato build` keeps, as in ../outline.py) and draws the rectangle again;
  * moves the footprints whose atopile_address is h1 and h2 (MountHoleM3 in main.ato) to HOLES,
    locks them and hides their references;
  * sets the Value text of the eight wire pads to their label (OUT+, OUT-, B+, B-, S+, C2, C1, S-), visible
    on F.SilkS, 2.6 mm above the pad, and hides their reference texts (ato leaves the Value empty; these are the
    only changes to those footprints); layout_pack.py then moves each label to its place beside its pad;
  * sets the auxiliary origin to the rectangle's top-left corner (ato resets it on every build; the Gerber,
    drill and placement files are made from it).
No other footprint is touched; running it again changes nothing.

Order of use:  ato build -> python3 outline_rect.py -> python3 layout_pack.py
"""
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")

X0, Y0 = 100.0, 100.0        # top-left corner of the rectangle, mm (KiCad y points down)
W, H = 56.5, 22.3            # size, mm
R = 1.0                      # corner radius, mm
HOLES = {"h1": (X0 + 4.2, Y0 + 11.0), "h2": (X0 + 52.95, Y0 + 11.0)}   # hole centres, mm
LABELS = {"w_outpos": "OUT+", "w_outneg": "OUT-", "w_bpos": "B+", "w_bneg": "B-",
          "w_spos": "S+", "w_c2": "C2", "w_c1": "C1", "w_sneg": "S-"}
LABEL_DY = -2.6              # label centre above the pad centre, mm
TAG_COMMENT = 8              # title-block comment 9 holds "outline_rect.py: <uuid>,<uuid>,..."
TAG_PREFIX = "outline_rect.py: "

if not os.path.exists(BOARD_FILE):
    raise SystemExit("board not found: " + BOARD_FILE + "\nRun `ato build` in this folder first.")
board = pcbnew.LoadBoard(BOARD_FILE)
made = []


def pt(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def line(a, b, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*b))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


def arc(a, mid, b, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetArcGeometry(pt(*a), pt(*mid), pt(*b))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


# erase the earlier run's drawings
tb = board.GetTitleBlock()
old = tb.GetComment(TAG_COMMENT)
old_ids = set(old[len(TAG_PREFIX):].split(",")) if old.startswith(TAG_PREFIX) else set()
for item in list(board.GetDrawings()):
    if item.m_Uuid.AsString() in old_ids:
        board.RemoveNative(item)

# the rectangle: four sides and four quarter-circle corners
x1, y1 = X0 + W, Y0 + H
k = R * (1 - 2 ** -0.5)      # a quarter circle's midpoint is this far in from the corner on each axis
line((X0 + R, Y0), (x1 - R, Y0))
line((x1, Y0 + R), (x1, y1 - R))
line((x1 - R, y1), (X0 + R, y1))
line((X0, y1 - R), (X0, Y0 + R))
arc((X0, Y0 + R), (X0 + k, Y0 + k), (X0 + R, Y0))
arc((x1 - R, Y0), (x1 - k, Y0 + k), (x1, Y0 + R))
arc((x1, y1 - R), (x1 - k, y1 - k), (x1 - R, y1))
arc((X0 + R, y1), (X0 + k, y1 - k), (X0, y1 - R))
tb.SetComment(TAG_COMMENT, TAG_PREFIX + ",".join(s.m_Uuid.AsString() for s in made))
print(f"outline: {W:g} x {H:g} mm, corner radius {R:g} mm, area {W * H - (4 - 3.141592653589793) * R * R:.1f} mm2")

# holes and labels
found = set()
for fp in board.GetFootprints():
    addr = fp.GetFieldByName("atopile_address").GetText() if fp.HasFieldByName("atopile_address") else ""
    if addr in HOLES:
        fp.SetPosition(pt(*HOLES[addr]))
        fp.SetOrientationDegrees(0)
        fp.SetLocked(True)
        fp.Reference().SetVisible(False)
        found.add(addr)
    elif addr in LABELS:
        v = fp.Value()
        fp.Reference().SetVisible(False)   # the reference would sit over the label
        v.SetText(LABELS[addr])
        v.SetLayer(pcbnew.F_SilkS)
        v.SetVisible(True)
        v.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        v.SetTextThickness(pcbnew.FromMM(0.15))
        v.SetPosition(pt(pcbnew.ToMM(fp.GetPosition().x), pcbnew.ToMM(fp.GetPosition().y) + LABEL_DY))
        found.add(addr)
missing = (set(HOLES) | set(LABELS)) - found
if missing:
    raise SystemExit("footprints missing from the board: " + ", ".join(sorted(missing)))

board.GetDesignSettings().SetAuxOrigin(pt(X0, Y0))
board.Save(BOARD_FILE)
print("holes h1, h2 placed and locked; 8 pad labels set; aux origin at the top-left corner")

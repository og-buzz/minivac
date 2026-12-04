#!/usr/bin/env python3
"""Draw the PROVISIONAL outline of the camera board and place its fixed footprints.

The real outline and the board's position come from the robot's body, which is not settled yet (the front of the robot,
where the camera window and the camera light sit, is open). Until then the board is a plain rectangle, W x H mm, with two M3 holes.
Change the numbers below when the body is known; nothing else needs to change.

Loads layouts/default/default.kicad_pcb (made by `ato build`) and
  * removes the drawings an earlier run made (their UUIDs are listed in the board's title-block comment 9, which `ato build`
    keeps, like the drawings; same scheme as ../outline.py) and draws them again: the rectangle on Edge.Cuts, a "provisional" note on Cmts.User;
  * places the XIAO module (atopile address cam.xiao) with its USB-C end at the board's left edge, and LOCKS it;
  * places the two mounting holes (h1, h2), locks them and hides their references.
Everything else (footprints, tracks, zones) is left alone. Re-running changes nothing.

Order of use:  ato build  ->  python3 outline_rect.py  ->  python3 layout_camera.py all  ->  python3 readback.py
"""
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")

# ------------------------------------------------------------ provisional numbers (mm)
X0, Y0 = 100.0, 100.0     # top-left corner of the rectangle on the KiCad sheet
W, H = 30.0, 26.0         # rectangle: the module is 20.955 x 17.78; its USB end is the left edge
USB_SHELL = 1.8           # the USB-C shell protrudes 1.80 mm beyond the module's edge (Seeed datasheet Table 7-5):
                          # the module's edge is set back by this, so the shell is flush with the board edge
BOTTOM_MARGIN = 1.3       # module body (its pad column 1..7 side) to the bottom edge: the pads stick out 0.54 mm and DRC wants 0.5 mm of clearance
HOLES = {"h1": (3.5, 2.5), "h2": (26.6, 12.0)}   # centres from the corner. h1 in the top-left corner; h2 at the right edge, between the light
                          # connector J2 (top-right corner, see layout_camera.py) and the module's 5 mm antenna-cable circle
# Module footprint (parts/XIAO-ESP32-S3-Sense-SMD.kicad_mod): origin at the pad-1 column, USB edge at local y = -21.037,
# antenna end at local y = -0.082, body x 0 .. 17.78. Rotated 90 degrees (KiCad: counter-clockwise on screen) the USB edge points to -x
# and the pad column 1..7 (with the U.FL connector) is at the bottom.
MOD_ROT = 90.0
USB_Y = -21.037

HOLE_ADDRESSES = ["h1", "h2"]
MODULE_ADDRESS = "cam.xiao"
TAG_COMMENT = 8           # title-block comment 9 holds "outline_rect.py: <uuid>,<uuid>,..."
TAG_PREFIX = "outline_rect.py: "


def pt(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))


if not os.path.exists(BOARD_FILE):
    raise SystemExit("board not found: " + BOARD_FILE + "\nRun `ato build` here first.")
board = pcbnew.LoadBoard(BOARD_FILE)
made = []
EDGE, DWG, CMT = pcbnew.Edge_Cuts, pcbnew.Dwgs_User, pcbnew.Cmts_User


def line(a, b, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(layer)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*b))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


def circle(c, r, layer, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetLayer(layer)
    s.SetStart(pt(*c))
    s.SetEnd(pt(c[0] + r, c[1]))
    s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)
    made.append(s)


def text(s, at, layer, size=0.8):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetLayer(layer)
    t.SetPosition(pt(*at))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * 0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    board.Add(t)
    made.append(t)


# ------------------------------------------------------------ erase the earlier run's drawings
tb = board.GetTitleBlock()
old = tb.GetComment(TAG_COMMENT)
old_ids = set(old[len(TAG_PREFIX):].split(",")) if old.startswith(TAG_PREFIX) else set()
removed = 0
for item in list(board.GetDrawings()):
    if item.m_Uuid.AsString() in old_ids:
        board.RemoveNative(item)
        removed += 1

# ------------------------------------------------------------ the footprints to place
by_addr = {fp.GetFieldByName("atopile_address").GetText(): fp
           for fp in board.GetFootprints() if fp.HasFieldByName("atopile_address")}
missing = [a for a in HOLE_ADDRESSES + [MODULE_ADDRESS] if a not in by_addr]
if missing:
    raise SystemExit("footprint(s) missing from the board: " + ", ".join(missing) + "\nRun `ato build` first.")

# rectangle
for a, b in [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]:
    line(a, b, EDGE)

# module: local origin -> board; rotation 90: board offset = (local y, -local x)
mod = by_addr[MODULE_ADDRESS]
anchor = (USB_SHELL - USB_Y, H - BOTTOM_MARGIN)       # where the footprint origin goes (board coordinates, from the corner)
mod.SetOrientationDegrees(MOD_ROT)
mod.SetPosition(pt(*anchor))
mod.SetLocked(True)
text("PROVISIONAL outline: the robot's front is not settled", (1.0, -1.2), CMT, 0.8)
text(f"{W:g} x {H:g} mm", (1.0, H + 1.2), CMT, 0.8)

# holes
for addr in HOLE_ADDRESSES:
    fp = by_addr[addr]
    fp.SetPosition(pt(*HOLES[addr]))
    fp.SetOrientationDegrees(0)
    fp.SetLocked(True)
    fp.Reference().SetVisible(False)

tb.SetComment(TAG_COMMENT, TAG_PREFIX + ",".join(i.m_Uuid.AsString() for i in made))
board.Save(BOARD_FILE)
print(f"{removed} old drawings removed, {len(made)} drawn; module placed (USB end at the left edge) and locked; "
      f"{len(HOLE_ADDRESSES)} holes placed and locked")

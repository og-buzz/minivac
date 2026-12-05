#!/usr/bin/env python3
"""Copper of the main board (layout stage 2): planes, pours, power tracks and vias drawn by script, the signal routing
imported from the stored autorouter result, zone fill. Used by `layout_main.py route` and `layout_main.py autoroute`.

Everything here is in KiCad millimetres (kicad_x = 150 - Y_robot, kicad_y = 150 - X_robot). A point is either (x, y) or
P(address, pad, dx, dy): the centre of a pad of the footprint with that atopile address, plus an offset, so that the copper
follows a part if the placement moves it a little.

The script owns all copper: `route` removes every track, via and zone and draws them again from the tables below and from
ROUTED_FILE (the autorouter's tracks and vias, stored as a plain table so that a rebuild needs no autorouter).
"""
import json
import math
import os
import re

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTED_FILE = os.path.join(HERE, "layout_routed.json")
# Motor outputs (driver underneath -> connector on top, 0.5 mm class): routed by script BEFORE the autorouter with the grid router
# of layout_finish.py on the pre-routed board (`layout_main.py preroute`), stored here and drawn locked like the tables below
PREROUTED_FILE = os.path.join(HERE, "layout_preroute.json")
PREROUTE_NETS = ["MOT_L_A", "MOT_L_B", "MOT_R_A", "MOT_R_B", "MOT_B_A", "MOT_B_B"]


def nm(v):
    return pcbnew.FromMM(v)


def mm(v):
    return pcbnew.ToMM(v)


class P:
    """A pad centre (address, pad number) plus an offset in mm."""
    def __init__(self, addr, pad, dx=0.0, dy=0.0):
        self.addr, self.pad, self.dx, self.dy = addr, str(pad), dx, dy

    def __repr__(self):
        return f"P({self.addr!r}, {self.pad!r}, {self.dx}, {self.dy})"


LAYERS = {"F": pcbnew.F_Cu, "In1": pcbnew.In1_Cu, "In2": pcbnew.In2_Cu, "In3": pcbnew.In3_Cu, "In4": pcbnew.In4_Cu, "B": pcbnew.B_Cu}
CU_ALL = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu]   # (stage 4) six copper layers
LAYER_BY_NAME = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "In3.Cu": pcbnew.In3_Cu,
                 "In4.Cu": pcbnew.In4_Cu, "B.Cu": pcbnew.B_Cu}
NAME_OF_LAYER = {v: k for k, v in LAYER_BY_NAME.items()}
GND_PLANES = ("GND plane In1", "GND plane In4", "GND pour top", "GND pour bottom")   # whole-board ground fills


class Board:
    def __init__(self, board):
        self.b = board
        self.fp = {}
        for f in board.GetFootprints():
            if f.HasFieldByName("atopile_address"):
                self.fp[f.GetFieldByName("atopile_address").GetText()] = f
        self.edge = pcbnew.SHAPE_POLY_SET()
        board.GetBoardPolygonOutlines(self.edge)

    def pads(self, addr, num):
        f = self.fp[addr]
        out = [p for p in f.Pads() if p.GetNumber() == str(num)]
        if not out:
            raise SystemExit(f"no pad {num} on {addr} ({f.GetReference()})")
        return out

    def xy(self, pt):
        if isinstance(pt, P):
            p = self.pads(pt.addr, pt.pad)[0].GetPosition()
            return mm(p.x) + pt.dx, mm(p.y) + pt.dy
        return float(pt[0]), float(pt[1])

    def padbox(self, addr, num, grow=0.0):
        bb = None
        for p in self.pads(addr, num):
            b = p.GetBoundingBox()
            box = (mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom()))
            bb = box if bb is None else (min(bb[0], box[0]), min(bb[1], box[1]), max(bb[2], box[2]), max(bb[3], box[3]))
        return bb[0] - grow, bb[1] - grow, bb[2] + grow, bb[3] + grow

    def net(self, name):
        n = self.b.FindNet(name)
        if n is None or n.GetNetCode() <= 0:
            raise SystemExit("net not on the board: " + name)
        return n


# ---------------------------------------------------------------------------------------------- shapes
def rect(x0, y0, x1, y1):
    return ("rect", x0, y0, x1, y1)


def poly(*pts):
    return ("poly", pts)


def padarea(addr, num, grow=0.3):
    """The bounding box of a pad, grown."""
    return ("pad", addr, num, grow)


def band(p0, p1, w):
    """A straight band of width w between two points (rectangle along the segment)."""
    return ("band", p0, p1, w)


# (fuses soldered again, 2026-12-05) The three fuses sat in holders (Littelfuse 01550900M, pads 4.24 x 3.81 mm at +/-3.185 mm) until
# now; the soldered 2410 fuses F1..F3 (pads 1.96 x 3.15 mm at +/-2.455 mm, same centres and angles) have their pads inside the
# holders' pads. The copper round them keeps the holders' pad boxes (board coordinates below, from the board with the holders), so it
# is as wide as before at every fuse; only the pads are smaller.
HOLDER_PAD = {("chg_in.f1", 1): (188.895, 93.295, 192.705, 97.535), ("chg_in.f1", 2): (188.895, 99.665, 192.705, 103.905),
              ("mot.f1", 1): (172.395, 102.815, 176.205, 107.055), ("mot.f1", 2): (172.395, 96.445, 176.205, 100.685),
              ("vf.f1", 1): (151.665, 101.295, 155.905, 105.105), ("vf.f1", 2): (145.295, 101.295, 149.535, 105.105)}


def holder_pad(addr, num, grow=0.0):
    """The box of the former fuse holder's pad, grown (like padarea on the holder)."""
    x0, y0, x1, y1 = HOLDER_PAD[(addr, num)]
    return rect(x0 - grow, y0 - grow, x1 + grow, y1 + grow)


def shape_set(bd, shapes):
    """Union of primitive shapes as a SHAPE_POLY_SET (KiCad nm)."""
    out = pcbnew.SHAPE_POLY_SET()
    for s in shapes:
        ps = pcbnew.SHAPE_POLY_SET()
        ps.NewOutline()
        if s[0] == "rect":
            _, x0, y0, x1, y1 = s
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        elif s[0] == "poly":
            pts = [bd.xy(p) for p in s[1]]
        elif s[0] == "pad":
            x0, y0, x1, y1 = bd.padbox(s[1], s[2], s[3])
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        elif s[0] == "band":
            (ax, ay), (bx, by), w = bd.xy(s[1]), bd.xy(s[2]), s[3]
            ln = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / ln, (by - ay) / ln
            nx_, ny_ = -uy * w / 2, ux * w / 2
            pts = [(ax + nx_, ay + ny_), (bx + nx_, by + ny_), (bx - nx_, by - ny_), (ax - nx_, ay - ny_)]
        else:
            raise ValueError(s)
        for x, y in pts:
            ps.Append(nm(x), nm(y))
        out.BooleanAdd(ps)
    out.Simplify()
    return out


# ---------------------------------------------------------------------------------------------- tables
# Zone kinds: "plane" (In1 ground), "pour" (outer-layer ground fill, lowest priority), "power" (a power net's copper),
# "gnd" (a local ground of a switching stage, above the power pours so that its returns stay on the stage's layer).
# Priority: larger fills first.
ZONES = []
VIAS = []      # (net, point, diameter, drill)
TRACKS = []    # (net, layer, width, [points])


# (stage 6) Distinct priorities. Pours of different nets and equal priority that overlap or come within clearance are settled by
# KiCad with the zones' random identifiers, so the fills differed from one `route` to the next. A zone's priority is now
# old priority x 100 + its place in POUR_ORDER (below: by old priority, then the order of the committed board's fills, where a later
# one wins a meeting). Every zone must be listed; a new zone is added at the place in its level where it is to win or yield.
POUR_ORDER = [
    "GND plane In4",
    "GND pour top",
    "GND pour bottom",
    "GND plane In1",
    "VMOT In4",
    "VMOT C44 (top)",
    "BAT shunt to ship FET",
    "VSYS 5V input (bottom)",
    "charger PMID",
    "PACK+ XT30 to shunt (top)",
    "VMOT U5 (bottom)",
    "VBUS_RAW top",
    "VBUS first 10 uF (bottom)",
    "VMOT U7 (bottom)",
    "VBUS top rear strip",
    "VBUS In4 right",
    "VSYS 3V3 second input cap (bottom)",
    "VBUS at TVS (bottom)",
    "charger SYS",
    "VMOT right top",
    "charger BAT_IC",
    "VSYS 3V3 input",
    "BAT taps (bottom)",
    "VSYS csys5 (bottom)",
    "VSYS top",
    "VBUS top at the fuse",
    "VFAN at the fuse",
    "BAT taps under the XT30 (top)",
    "+5V_VIS cout2 (bottom)",
    "PMID third capacitor (top)",
    "VMOT U6 (bottom)",
    "VSYS front strip In2",
    "VMOT C49 (top)",
    "PACK+ XT30 to shunt",
    "PACK+ test pad (bottom)",
    "VBUS at the charger (bottom)",
    "+5V_VIS at L3",
    "V5_SW",
    "+3V3_AON at L1",
    "AON_SW",
    "+5V_VIS to the camera lead",
    "charger SW1 at L2",
    "charger SW2 (In2)",
    "charger SW1 (In2)",
    "charger SW2 at L2",
    "SW2 at C12",
    "charger PGND",
]


def zone(name, net, layer, prio, shapes, kind="power", clearance=None, min_w=0.2):
    ZONES.append(dict(name=name, net=net, layer=layer, prio=prio, shapes=shapes, kind=kind, clearance=clearance, min_w=min_w))


def via(net, pt, dia=0.6, drill=0.3):
    VIAS.append((net, pt, dia, drill))


VIA_REQ = []   # (net, target point, how many, search radius, diameter, drill): placed at build time on free spots near the target
VIA_REQ_LATE = []   # (stage 3) the same, resolved after the escapes and pre-routes, each with a tie (pad, layers) drawn to the via


def vias_near(net, target, n=1, r=2.5, dia=0.6, drill=0.3, in_pad=None):
    """n vias of `net` on the free spots nearest `target` (no pad, track, via or hole of another net within the clearance, no pad
    of its own net under it, inside the board by the edge rule). Resolved in table order, each placed via an obstacle for the next."""
    VIA_REQ.append((net, target, n, r, dia, drill, in_pad))


def via_tie(net, pad, target, layers, r=1.5, width=0.4, dia=0.45, drill=0.2):
    """(stage 3) A via of `net` on the nearest free spot to `target` (after the escapes and pre-routes are drawn) and a straight
    track of `width` from the pad P to it on each of `layers`: a real second connection of a through-hole pad."""
    VIA_REQ_LATE.append((net, pad, target, layers, r, width, dia, drill))


TAPS = []      # (net, layer, width, [points], why): thin copper of a power net that carries no load current (sense taps)


def track(net, layer, width, *pts, tap=None):
    """A track through the points. tap: why a power-class track may be narrower than its class (a sense tap, a test pad, an
    IC pin's neck); such tracks are listed apart by the check, and KiCad's DRC still reports the ones its rules catch."""
    TRACKS.append((net, layer, width, list(pts)))
    if tap:
        TAPS.append((net, layer, width, list(pts), tap))


# ---- planes and pours (the board's whole area)
zone("GND plane In1", "GND", "In1", 0, [("board",)], kind="plane")
# (stage 4) the second ground plane, next to the bottom side (0.0994 mm above B.Cu); the VMOT and VBUS strips are islands in it
zone("GND plane In4", "GND", "In4", 0, [("board",)], kind="plane")
zone("GND pour top", "GND", "F", 0, [("board",)], kind="pour")
zone("GND pour bottom", "GND", "B", 0, [("board",)], kind="pour")

# ---- charger power stage (BQ25798 U2 underneath; data sheet 8.4.1 and Figure 8-21)
U2 = "chg.u1"
# Local power ground: GND pin 27 out between the 0.1 uF SYS and PMID capacitors to their ground pads, and on to the grounds of
# the second SYS and PMID capacitors; it fills before the SYS and PMID pours, so the high-frequency loops close on the bottom
# layer (8.4.1 item 1). The ground pads of the first 10 uF capacitors sit inside the SYS and PMID pours and go down by vias.
zone("charger PGND", "GND", "B", 30, [
    rect(167.1, 108.78, 176.6, 109.22),
    padarea("chg.csys_hf", 2, 0.25), padarea("chg.cpmid_hf", 2, 0.25), padarea("chg.csys2", 2, 0.3),
    rect(169.0, 107.6, 169.5, 110.4), rect(175.9, 108.78, 176.6, 116.0), rect(173.2, 114.4, 176.6, 116.0),
    padarea("chg.cpmid2", 2, 0.3)], kind="gnd")
vias_near("GND", (175.2, 115.2), 3, 1.5)    # the local power ground's vias to the In1 plane (8.4.1: cap grounds by 2 vias or more)
zone("charger SYS", "VSYS", "B", 20, [
    padarea(U2, 25, 0.0), rect(167.2, 107.95, 168.2, 108.25),
    padarea("chg.csys_hf", 1, 0.3), padarea("chg.csys1", 1, 0.4), padarea("chg.csys2", 1, 0.4), padarea("chg.csys4", 1, 0.4),
    rect(167.6, 106.75, 175.9, 108.55), rect(166.4, 101.3, 170.0, 103.25), rect(167.5, 103.25, 170.0, 104.9)])   # (stage 3) up to the VSYS vias, out of the SW2 strip
zone("charger PMID", "CHG_PMID", "B", 20, [
    padarea(U2, 29, 0.0), rect(167.2, 109.75, 168.2, 110.05),
    padarea("chg.cpmid_hf", 1, 0.3), padarea("chg.cpmid1", 1, 0.4), padarea("chg.cpmid2", 1, 0.4),
    rect(167.6, 109.45, 175.9, 111.25), rect(167.6, 109.45, 168.4, 112.7)])
zone("PMID third capacitor (top)", "CHG_PMID", "F", 20, [padarea("chg.cpmid3", 1, 0.3), rect(169.3, 110.35, 176.3, 111.25)])
# (stage 3) the third PMID capacitor's two vias at the left end of the top PMID zone: on In2 they stand inside the SW1 pour where
# it is 7.4 mm tall (holes of 1.0 mm), not in its 6 mm leg up to the inductor
via("CHG_PMID", (170.1, 110.85))
via("CHG_PMID", (170.9, 110.85))
zone("charger BAT_IC", "CHG_BAT_IC", "B", 20, [
    rect(163.95, 100.75, 165.95, 103.45), rect(159.4, 102.05, 164.3, 103.45), padarea("chg.cbat2", 1, 0.35),
    padarea("chg.cbat1", 1, 0.35), rect(165.5, 103.45, 166.75, 107.42)])
# SDRV (the ship FET's gate): from the IC's corner pin 24 out to a via, along In2, and up beside the FET's gate pad
via("CHG_SDRV", (167.6, 106.35), 0.45, 0.2)
track("CHG_SDRV", "B", 0.2, P(U2, 24, 0.5, 0.54), (167.6, 106.35))
track("CHG_SDRV", "In2", 0.25, (167.6, 106.35), (166.0, 106.35), (166.0, 102.05), (163.05, 102.05), (162.55, 101.55))   # (stage 3) west of the SW2 pour
via("CHG_SDRV", (162.55, 101.55), 0.45, 0.2)
track("CHG_SDRV", "B", 0.25, (162.55, 101.55), P("chg.q1", 4))
# SW1 and SW2: vias under the IC (8.4.1 item 2, Figure 8-21), then POURS on In2 to vias beside the inductor's pads (stage 3; stage 2
# had 2.0 mm tracks there, which IPC-2221 puts at about 100 C rise at a 3 A input on the 0.5 oz inner layer). Width: IPC-2221 internal
# layer (k = 0.024), 0.5 oz (0.598 mil), 20 C rise at 3 A needs A = 127 mil2, a strip 5.4 mm wide; each pour is at least that wide
# from where it leaves the IC's edge to the inductor's via field. Where each leaves the IC it is narrower for about 1.5 mm (SW2: SDRV's
# via and the INT via; SW1: the VBUS vias and C27's ground via); listed by the check as the IC-exit necks.
# Vias: under the IC two 0.45/0.2 per node (all the room there is: the QFN's pins on all four sides); IPC-2221 applied to the barrel
# (outer-layer k, 18 um of hole plating assumed, A = 19 mil2) gives about 19 C at 1.5 A each. At the inductor seven 0.6/0.3 vias for SW2
# (four between F2's pads on top, three left of them) and five for SW1, 0.43 to 0.6 A each (2 C to 4 C).
for net, pin, y in (("CHG_SW2", 26, 108.55), ("CHG_SW1", 28, 109.45)):
    track(net, "B", 0.2, P(U2, pin, -0.5, 0.0), (165.6, y), tap="neck at the QFN pin, to its via under the IC")
    via(net, (165.6, y), 0.45, 0.2)
via("CHG_SW2", (164.85, 108.3), 0.45, 0.2)
via("CHG_SW1", (164.85, 109.7), 0.45, 0.2)
track("CHG_SW2", "B", 0.3, (165.6, 108.55), (164.85, 108.3), tap="between vias under the IC")
track("CHG_SW1", "B", 0.3, (165.6, 109.45), (164.85, 109.7), tap="between vias under the IC")
SW2_IN2 = [rect(164.55, 107.95, 166.4, 108.8),      # under the IC, round its two vias
           rect(166.35, 106.75, 172.3, 108.8),      # IC exit (SDRV's In2 leg and via above it)
           rect(168.15, 103.4, 172.3, 108.5),       # the strip, 5.4 mm tall at x 168..172
           rect(170.4, 100.5, 173.4, 104.4)]        # the via field left of and between F2's pads (top)
SW1_IN2 = [rect(164.55, 109.2, 166.4, 110.2),       # under the IC, round its two vias
           rect(166.35, 109.2, 174.6, 115.9),       # the strip under the PMID/SYS capacitor column, 6.7 mm tall (PMID's vias in it)
           rect(174.4, 102.3, 180.1, 115.9),        # the leg up to the inductor, 5.7 mm wide (H2's hole on its right)
           rect(178.8, 102.3, 181.6, 104.3)]        # the via field under the inductor's SW1 pad
zone("charger SW2 (In2)", "CHG_SW2", "In2", 25, SW2_IN2)
zone("charger SW1 (In2)", "CHG_SW1", "In2", 25, SW1_IN2)
for xy in ((172.85, 101.35), (172.85, 102.15), (171.85, 101.75), (171.85, 100.95), (170.9, 103.0), (171.7, 103.0), (170.9, 103.8)):
    via("CHG_SW2", xy, 0.6, 0.3)
zone("charger SW2 at L2", "CHG_SW2", "B", 25, [padarea("chg.l1", 2, 0.05), rect(170.4, 100.55, 173.6, 103.75)])
for xy in ((179.4, 103.35), (180.2, 103.35), (181.0, 103.35), (177.8, 103.4), (178.6, 103.4)):
    via("CHG_SW1", xy, 0.6, 0.3)
zone("charger SW1 at L2", "CHG_SW1", "B", 25, [padarea("chg.l1", 1, 0.05), rect(177.3, 102.5, 181.4, 104.0)])
# the bootstrap capacitors' switch-node pads (BTST caps may be on either side with vias, 8.4.1 item 2): the switch-node pad of
# each sits on the outside, so the class-width (1.5 mm) track ends on its outer half
via("CHG_SW1", P("chg.cbtst1", 2, 1.55, 0.0), 0.6, 0.3)
track("CHG_SW1", "B", 1.5, P("chg.cbtst1", 2, 1.55, 0.0), P("chg.cbtst1", 2, 0.5, 0.0))
track("CHG_SW1", "In2", 1.5, (164.85, 109.7), P("chg.cbtst1", 2, 1.55, -1.6))
track("CHG_SW1", "In2", 1.5, P("chg.cbtst1", 2, 1.55, -1.6), P("chg.cbtst1", 2, 1.55, 0.0))
# (stage 3) its via left of the pad and the link on In2 above the charger's pins 12..15, so that those pins can leave to the left
via("CHG_SW2", P("chg.cbtst2", 2, -0.75, 0.0), 0.6, 0.3)
zone("SW2 at C12", "CHG_SW2", "B", 25, [padarea("chg.cbtst2", 2, 0.05), band(P("chg.cbtst2", 2), P("chg.cbtst2", 2, -0.75, 0.0), 0.6)])
track("CHG_SW2", "In2", 0.5, (164.85, 108.3), (164.4, 107.65), P("chg.cbtst2", 2, -0.75, 0.0), tap="bootstrap-capacitor link under the IC")
# CHG_INT (pin 21) has no way out on B.Cu: BAT_IC's band to pins 22/23 is on its right, PROG on its left, the BAT_IC pour above.
# It leaves inward, under the package, to a via between the pin rows (0.45/0.2, tented); the bootstrap link above is 0.5 mm (was
# 0.8) so that the via clears it on In2. The rest is routed from the via.
track("CHG_INT", "B", 0.15, P(U2, 21, 0.0, 0.2), P(U2, 21, 0.0, 0.7))
via("CHG_INT", P(U2, 21, 0.0, 0.7), 0.45, 0.2)
# (stage 4) CHG_STAT (corner pin 1) had no way out: the VBUS copper of pins 2/3 0.15 mm to its left, PMID to its right and C27's ground
# via below. With that via moved, a diagonal stub (the escape search only tries straight-then-sideways stubs, whose straight part
# would pass 0.15 mm from the VBUS copper) to a tented via between the VBUS and PMID copper.
track("CHG_STAT", "B", 0.15, P(U2, 1), P(U2, 1, 0.35, 0.65))
via("CHG_STAT", P(U2, 1, 0.35, 0.65), 0.45, 0.2)
# (stage 4) CHG_BTST1 (pin 4) to its capacitor C11 underneath: down between REGN (pin 5) and the VBUS copper of pins 2/3 and C27, left
# above C17 and down to C11's BTST pad. The grid router could not find it because it treats the VBUS pour's outline as fixed copper;
# KiCad's fill gives way to the track (checked with the DRC: no clearance error).
track("CHG_BTST1", "B", 0.15, P(U2, 4), P(U2, 4, -0.1, 0.45), P(U2, 4, -0.1, 2.5), P("chg.cbtst1", 1, 0.0, -1.15), P("chg.cbtst1", 1))
# (stage 3) ground of C21 (third SYS 10 uF, on top among the VSYS and PMID pours) and of C27 (VBUS 0.1 uF, 0402 beside U2): each
# had its ground pad on a pour island with no via. C21: a via above its ground pad, between the two switch-node pours on In2, into the
# bottom ground and the In1 plane, and a tie on top. C27: a via at its ground pad (below the corner pin STAT, left of the PMID pour).
via("GND", (173.0, 107.75))
track("GND", "F", 0.4, (173.0, 107.75), P("chg.csys3", 2, 0.0, -0.45))
# (stage 4) C27's ground via 0.5 mm further right and down (it stood in the only way out of the corner pin STAT, pin 1, which now
# escapes straight down between the VBUS and PMID copper)
via("GND", (167.35, 112.3))
track("GND", "B", 0.3, (167.35, 112.3), P("chg.cvbus_hf", 2))
# the first SYS 10 uF's ground pad (C19.2): its pour island lost its via to the SW2 copper; a via between the SW2 via field and
# C19, left of F2's VSYS pad on top, and a tie (on In2 it stands in the SW2 pour's via field, where the current already divides)
via("GND", (171.8, 104.25))
track("GND", "B", 0.4, (171.8, 104.25), P("chg.csys1", 2))
# the charger's PGND pin 27 joined to the local ground strip by a track along it (the strip alone may not reach the pin's end)
track("GND", "B", 0.2, P(U2, 27, 0.3, 0.0), (169.25, 109.0))
# (review fixes, 2026-12-05) pin 27 had no via of its own: the strip reached the In1 plane only through the three vias at the
# bottom right (175.2, 115.2), and the ground pads of C21, C15 and C22 reached pin 27 through 25..28 mm of copper. Two 0.6/0.3
# vias on the strip just past the pin's end, where it runs between the SYS and PMID pours underneath (0.2 mm to each): on top the
# first stands in the ground pour, the second between the ground and VSYS pours; on In2 both stand between the SW2 and SW1 pours
# (each cuts a notch of about 0.3 mm into their edges). Checked clear of every other net's pad, track and via on all six layers.
via("GND", (167.7, 109.0))
via("GND", (168.45, 109.0))
# the island of C21 (top, third SYS 10 uF) a second via, on the strip below its ground pad (in C20's ground pad underneath; In2
# free there between the SW2 and SW1 pours)
via("GND", (174.1, 109.0))
# the island of C15 and C22 (top: third PMID and fourth SYS 10 uF) had no via at all: one left of C15's ground pad (in C13's ground
# pad underneath) and one right of C22's (bottom ground pour); on In2 each leaves a hole of about 1.0 mm in the SW1 pour, which is
# 6.7 mm tall (the capacitor column) and 5.7 mm wide (the leg) there
via("GND", (171.75, 111.8))
via("GND", (177.1, 111.8))
# the island of C19 (bottom, first SYS 10 uF) a second via, left of its ground pad (top: VSYS pour; In2: a hole of about 1.0 mm in
# the SW2 strip, beside the via field where SW2 already divides)
via("GND", (171.1, 105.9))
# VSYS from the bottom SYS pour up to the top VSYS pour (and In2): six vias above the first SYS capacitor, clear of the XT30 peg
# (stage 3) in two rows at the top-left corner of the SYS pour (In2 beneath is clear of the SW2 strip there)
# five 0.6/0.3 (0.6 A each at 3 A), clear of the XT30's locating peg (169.28, 101.9) and of SDRV's In2 leg
for xy in ((166.7, 101.75), (167.5, 101.75), (166.7, 102.6), (167.5, 102.6), (168.3, 102.6)):
    via("VSYS", xy)

# ---- battery path: XT30 PACK+ -> shunt R20 -> BAT -> ship FET Q1 (drain) ; Kelvin pair from the shunt's inner pad edges
zone("PACK+ XT30 to shunt", "PACK+", "B", 20, [rect(165.85, 89.9, 168.3, 96.45), padarea("pk.cn_pwr", 2, 0.25)])
zone("PACK+ XT30 to shunt (top)", "PACK+", "F", 20, [padarea("pk.cn_pwr", 2, 0.4)])
zone("PACK+ test pad (bottom)", "PACK+", "B", 21, [padarea("tp_pack_pos", 1, 0.1), band(P("tp_pack_pos", 1), P("pk.cn_pwr", 2), 2.0)])
zone("BAT shunt to ship FET", "BAT", "B", 20, [rect(162.45, 94.45, 163.55, 98.3), padarea("mon.rs", 2, 0.2),
                                                padarea("chg.q1", 5, 0.25), rect(162.45, 97.9, 165.9, 100.62)])
track("BAT", "B", 0.25, (163.77, 95.5), (163.95, 95.68), (163.95, 97.35), (167.62, 97.35), P("mon.rfn", 1),
      tap="Kelvin sense line, shunt to the INA228's input filter")
track("PACK+", "B", 0.25, (165.62, 95.5), (165.45, 95.67), (165.45, 96.85), (169.49, 96.85), P("mon.rfp", 1),
      tap="Kelvin sense line, shunt to the INA228's input filter")
# BAT sense taps (no current): the BAT test pad and the BATP filter resistor (100 ohm to the charger's BATP pin, data sheet
# Figure 8-2) reach the BAT pour through vias at its left edge and a pour under the XT30's body on top
vias_near("BAT", (162.85, 97.3), 2, 0.8)
zone("BAT taps under the XT30 (top)", "BAT", "F", 20, [rect(157.9, 96.6, 163.6, 99.4)])
vias_near("BAT", (158.4, 98.4), 1, 0.8)
zone("BAT taps (bottom)", "BAT", "B", 20, [rect(156.9, 98.5, 158.95, 100.0), rect(153.0, 98.6, 157.0, 99.95),
                                          padarea("chg.rbatp", 2, 0.25), padarea("tp_bat", 1, 0.1)])
# the INA228's bus-voltage pin (VBUS, pin 8) on PACK+: a sense tap from the XT30's PACK+ pin across the top under the XT30's body
via("PACK+", (162.0, 96.0), 0.45, 0.2)
track("PACK+", "B", 0.25, P("mon.u1", 8), (161.5, 96.5), (162.0, 96.0), tap="INA228 bus-voltage pin (sense)")
track("PACK+", "F", 0.25, (162.0, 96.0), (164.2, 93.8), P("pk.cn_pwr", 2, -1.6, 1.6), tap="INA228 bus-voltage pin (sense)")
# filtered pair to the INA228's IN-/IN+ (pins 9, 10) and the filter capacitor, along In2 beside each other
via("SENSE_N", P("mon.rfn", 2, 0.0, 0.85), 0.45, 0.2)
via("SENSE_P", P("mon.rfp", 2, 0.0, 0.85), 0.45, 0.2)
track("SENSE_N", "B", 0.2, P("mon.rfn", 2), P("mon.rfn", 2, 0.0, 0.85))
track("SENSE_P", "B", 0.2, P("mon.rfp", 2), P("mon.rfp", 2, 0.0, 0.85))
track("SENSE_N", "In2", 0.2, P("mon.rfn", 2, 0.0, 0.85), (162.3, 100.49), (161.9, 100.09), (161.9, 98.4))
track("SENSE_P", "In2", 0.2, P("mon.rfp", 2, 0.0, 0.85), (168.95, 101.0), (160.6, 101.0), (160.6, 98.6))
via("SENSE_N", (161.9, 98.4), 0.45, 0.2)
via("SENSE_P", (160.6, 98.6), 0.45, 0.2)
track("SENSE_N", "B", 0.2, (161.9, 98.4), (161.9, 97.0), P("mon.u1", 9))
track("SENSE_N", "B", 0.2, (161.9, 98.4), (161.9, 99.3), P("mon.cf", 2))
track("SENSE_P", "B", 0.2, (160.6, 98.6), (161.0, 98.2), (161.0, 97.5))
track("SENSE_P", "B", 0.2, (160.6, 98.6), (159.75, 99.45), P("mon.cf", 1))

# ---- system rail VSYS: bottom SYS pour at the charger -> vias -> top VSYS pour (under the XT30's rear half, to the two fuses
# F2, F3 and the top SYS capacitors) -> a strip forward under the XT30's right side to the 5 V regulator -> In2 strip along the
# front to the 3.3 V regulator (each regulator's input pins on the top layer, TPS62933 data sheet 12.1)
zone("VSYS top", "VSYS", "F", 20, [rect(150.8, 100.5, 177.6, 107.0), holder_pad("mot.f1", 1), holder_pad("vf.f1", 1),
                                    rect(168.6, 107.0, 171.2, 110.3), rect(175.1, 107.0, 176.9, 108.5),
                                    rect(177.0, 103.5, 179.9, 107.0), padarea("tp_vsys", 1, 0.3),
                                    rect(168.3, 87.6, 171.4, 101.0), rect(169.9, 83.95, 172.0, 85.2),
                                    padarea("vis5.cin1", 1, 0.3), rect(170.9, 85.2, 174.9, 88.4)])
track("VSYS", "F", 0.22, P("vis5.u1", 3, 0.2, 0.0), P("vis5.cin_hf", 1), tap="neck at the SOT-583 VIN pin")   # VIN pin to its 0.1 uF (12.1), one segment from the pin
vias_near("VSYS", (173.2, 87.9), 3, 1.5)
zone("VSYS 5V input (bottom)", "VSYS", "B", 20, [padarea("vis5.cin2", 1, 0.3), rect(171.0, 85.0, 172.6, 87.0)])
vias_near("VSYS", (171.8, 86.2), 2, 1.0)
zone("VSYS front strip In2", "VSYS", "In2", 20, [rect(140.8, 75.4, 175.0, 77.6), rect(170.8, 75.4, 175.0, 88.6),
                                                  rect(140.8, 75.4, 143.8, 79.4)])
zone("VSYS 3V3 input", "VSYS", "F", 20, [rect(139.5, 79.55, 144.62, 80.42), padarea("aon.cin1", 1, 0.3),
                                         padarea("aon.cin_hf", 1, 0.25), rect(141.8, 78.2, 143.6, 80.0)])
vias_near("VSYS", (142.7, 78.9), 2, 1.2)
zone("VSYS 3V3 second input cap (bottom)", "VSYS", "B", 20, [padarea("aon.cin2", 1, 0.3), rect(140.9, 75.2, 143.2, 77.4)])
vias_near("VSYS", (142.2, 76.5), 2, 1.0)
# second-stage SYS capacitors and the divider of the VSYS reading, underneath beside the fan fuse F3
vias_near("VSYS", P("chg.csys5", 1, 0.4, -1.45), 2, 2.5)
zone("VSYS csys5 (bottom)", "VSYS", "B", 20, [padarea("chg.csys5", 1, 0.3), rect(152.2, 103.3, 155.9, 107.3),
                                              padarea("r_vs_t", 1, 0.25)])

# ---- fan rail VFAN: fuse F3 (pad 2) -> J18 pin 1 on top, 2 mm, from where the holder's pad centre was (147.415, 103.2), in a pour on
# the holder's pad box; its 10 uF underneath by a via
zone("VFAN at the fuse", "VFAN", "F", 20, [holder_pad("vf.f1", 2)])
track("VFAN", "F", 2.0, (147.415, 104.2), (147.415, 109.5), P("vf.j_fanpwr", 1, -0.6, 0.0))
via("VFAN", P("vf.cvf", 1, 0.0, -1.3), 0.6, 0.3)
track("VFAN", "B", 2.0, P("vf.cvf", 1, 0.0, -1.3), P("vf.cvf", 1, 0.0, -0.2))

# ---- motor rail VMOT: F2 pad 2 -> top pour to the right driver's bulk capacitor C67 -> vias -> the right driver (U7, underneath);
# (stage 4) a strip in the In4 ground plane west to the brush driver (U5) and the left driver (U6). It keeps In4 solid under the
# supervisor U12 (its courtyard), the charger's power stage (U2, L2 and their capacitors, the BAT capacitors included) and the two
# regulators, and it stays out of U12's escape vias (just outside its pin rows, all layers): from the vias north of L2 it runs west
# under the shunt and the ship FET (y 95.6..99), turns south at U12's bottom-right corner (between the corner, the last right-hand
# escapes and the XT30's left locating peg), runs west 1.5 mm behind U12's lower pin row (beyond its escape vias, y 100.75..104.5),
# down beside the fan fuse F3 and west behind the fan signal header J19's pins (y 104.3..107.6) to the drivers' vias. Stage 3 had
# it on In2, straight under U12's lower pin row.
zone("VMOT right top", "VMOT", "F", 20, [rect(172.3, 95.65, 181.2, 100.8), rect(181.0, 100.6, 188.6, 102.4), holder_pad("mot.f1", 2)])
vias_near("VMOT", (187.4, 101.6), 2, 1.0)
zone("VMOT U7 (bottom)", "VMOT", "B", 20, [rect(186.3, 100.75, 190.0, 103.6), padarea("mot.ch_r.cvm1", 1, 0.3),
                                         rect(186.4, 103.6, 187.7, 105.8), padarea("mot.ch_r.u", 5, 0.0)])
VMOT_IN4 = [rect(171.8, 95.6, 174.9, 97.2),       # round the vias between F2's VMOT pad and the slot cut-out (L2's courtyard from y 97.38)
            rect(157.2, 95.6, 173.3, 100.6),      # west under the shunt, the INA228's filter and the ship FET (5 mm: the sense and BAT tap
                                                  # vias of the tables stand in it at x 160.6..163.4 and take up to 1.7 mm of it)
            rect(155.3, 96.9, 159.5, 100.6),      # the turn: below U12's last right-hand escapes, between its corner and the XT30 peg
            rect(153.5, 99.3, 157.2, 102.9),      # past the corner (no escape vias there)
            rect(142.65, 100.75, 156.0, 104.5),   # west behind U12's lower escape vias, east of J19's pin 3, north of the BAT capacitors
            rect(142.65, 100.75, 146.5, 108.4),   # down between J19 and the VFAN via
            rect(111.5, 104.3, 146.5, 108.4),     # west behind J19's pins to the left driver's vias (south of U5 and U6); 4.1 mm
                                                  # because the autorouter's vias of other nets stand in it (each takes about 1.1 mm)
            rect(127.0, 103.3, 131.2, 104.3),     # the brush driver's bottom-pour vias
            rect(119.6, 100.4, 121.85, 104.3)]    # the brush driver's bulk capacitor (C44, top) vias
zone("VMOT In4", "VMOT", "In4", 18, VMOT_IN4)
vias_near("VMOT", (173.4, 96.0), 4, 1.5)          # (stage 4) four 0.6/0.3 (0.5 A each at 2 A) north of F2's VMOT pad, into the In4 strip
# brush driver U5 (bottom) and its bulk capacitor C44 (top)
zone("VMOT U5 (bottom)", "VMOT", "B", 20, [padarea("mot.ch_b.u", 5, 0.0), rect(126.4, 101.5, 130.4, 104.0),
                                         padarea("mot.ch_b.cvm1", 1, 0.3), rect(126.0, 103.9, 127.1, 105.4)])
vias_near("VMOT", (128.8, 104.4), 2, 1.5)
zone("VMOT C44 (top)", "VMOT", "F", 20, [padarea("mot.ch_b.cbulk", 1, 0.3), rect(120.4, 100.3, 122.6, 101.6)])
vias_near("VMOT", (121.3, 101.0), 2, 1.5)
# left driver U6 (bottom) and its bulk capacitor C49 (top)
zone("VMOT U6 (bottom)", "VMOT", "B", 20, [padarea("mot.ch_l.u", 5, 0.0), rect(111.5, 102.4, 113.0, 105.0),
                                         padarea("mot.ch_l.cvm1", 1, 0.3), padarea("mot.ch_l.cvm2", 1, 0.3),
                                         band(P("mot.ch_l.u", 5), P("mot.ch_l.cvm1", 1), 1.0), band(P("mot.ch_l.u", 5), P("mot.ch_l.cvm2", 1), 1.0)])
vias_near("VMOT", (112.6, 105.5), 2, 1.5)
zone("VMOT C49 (top)", "VMOT", "F", 20, [padarea("mot.ch_l.cbulk", 1, 0.3), rect(110.4, 104.6, 113.0, 106.8)])

# ---- charge input: USB-C VBUS_RAW -> fuse F1 (top); VBUS: fuse -> TVS D1 (bottom, under it) -> In4 (stage 4; In2 before) down the right side -> top
# strip along the rear edge (behind H2, under the XT30's plug) -> vias -> the charger's VBUS pins 2, 3 and their 0.1 uF
# The receptacle's pads lie in a row at 145 degrees; "behind" a pad (away from the plug) is (-0.573, 0.819). VBUS_RAW leaves the
# two VBUS pads straight behind them, 1.5 mm wide; the CC lines leave their pads behind too and go down by vias beside the bands
# to the 5.1 k, 47 k and the ESD diode underneath (TI ESD2CAN24 and the receptacle's own layout: short, no stubs).
BH = (-0.573, 0.819)
ROW = (0.819, 0.573)


def _j1(pad, back, along=0.0):
    return P("chg_in.j1", pad, back * BH[0] + along * ROW[0], back * BH[1] + along * ROW[1])


zone("VBUS_RAW top", "VBUS_RAW", "F", 20, [padarea("chg_in.j1", "A4", 0.1), padarea("chg_in.j1", "A9", 0.1),
                                          band(P("chg_in.j1", "A4"), _j1("A4", 5.0), 1.5), band(P("chg_in.j1", "A9"), _j1("A9", 4.0), 1.5),
                                          band(_j1("A9", 4.0), (189.6, 94.2), 1.5), holder_pad("chg_in.f1", 1, 0.3)])
track("CC1", "F", 0.2, P("chg_in.j1", "A5"), _j1("A5", 1.0))
via("CC1", _j1("A5", 1.0), 0.45, 0.2)
track("CC1", "B", 0.2, _j1("A5", 1.0), P("chg_in.desd", 1))
track("CC1", "B", 0.2, _j1("A5", 1.0), P("chg_in.rcc1", 1))
track("CC1", "B", 0.2, P("chg_in.desd", 1), P("chg_in.rsns1", 1))
track("CC2", "F", 0.2, P("chg_in.j1", "B5"), _j1("B5", 0.6), _j1("B5", 2.0, 0.7))
via("CC2", _j1("B5", 2.0, 0.7), 0.45, 0.2)
track("CC2", "B", 0.2, _j1("B5", 2.0, 0.7), P("chg_in.desd", 2))
track("CC2", "B", 0.2, _j1("B5", 2.0, 0.7), P("chg_in.rcc2", 1))
zone("VBUS top at the fuse", "VBUS", "F", 20, [holder_pad("chg_in.f1", 2, 0.3), rect(188.9, 103.8, 192.4, 105.0)])
vias_near("VBUS", (190.6, 104.4), 4, 1.5)
zone("VBUS at TVS (bottom)", "VBUS", "B", 20, [rect(190.5, 99.9, 191.35, 105.0), rect(188.9, 103.8, 192.4, 105.0),
                                             padarea("chg.cvbus2", 1, 0.3), padarea("chg.rsnub", 1, 0.3),
                                             rect(190.5, 97.9, 192.8, 99.95)])
zone("VBUS In4 right", "VBUS", "In4", 20, [rect(186.4, 103.6, 192.6, 116.3)])   # (stage 4) In4, was In2
zone("VBUS top rear strip", "VBUS", "F", 20, [rect(159.3, 113.9, 188.3, 116.4), rect(186.4, 112.0, 188.3, 116.4),
                                             rect(159.3, 112.2, 161.2, 113.9), rect(166.4, 113.0, 168.4, 113.9)])
vias_near("VBUS", (188.0, 114.6), 4, 1.6)
vias_near("VBUS", (167.2, 113.75), 2, 0.9)
zone("VBUS at the charger (bottom)", "VBUS", "B", 21, [rect(165.55, 110.9, 166.45, 112.9), rect(165.55, 112.9, 167.9, 114.3)])
zone("VBUS first 10 uF (bottom)", "VBUS", "B", 20, [padarea("chg.cvbus1", 1, 0.25), rect(159.4, 111.0, 161.0, 113.5)])
vias_near("VBUS", P("chg.cvbus1", 1, 0.0, 2.2), 1, 1.0)
track("VBUS", "B", 0.25, P(U2, 8, -0.05, 0.25), P("chg.cvbus1", 1), tap="charger VAC1/VAC2 sense pins")

# ---- 3.3 V and 5 V regulators (TPS62933, data sheet 12.1): switch node from pin 5 to the inductor on the top layer, output
# capacitors at the inductor's output end; feedback from the output capacitor
zone("AON_SW", "AON_SW", "F", 22, [padarea("aon.u1", 5, 0.0), rect(146.6, 80.55, 147.7, 80.95), padarea("aon.l1", 1, 0.2)])
zone("+3V3_AON at L1", "+3V3_AON", "F", 22, [padarea("aon.l1", 2, 0.3), padarea("aon.cout1", 1, 0.4), rect(152.2, 80.8, 155.9, 83.4)])
zone("V5_SW", "V5_SW", "F", 22, [padarea("vis5.u1", 5, 0.0), rect(166.6, 83.35, 167.7, 83.75), padarea("vis5.l1", 1, 0.2)])
zone("+5V_VIS at L3", "+5V_VIS", "F", 22, [padarea("vis5.l1", 2, 0.3), padarea("vis5.cout1", 1, 0.4), rect(155.9, 86.0, 160.8, 88.3)])
vias_near("+5V_VIS", (158.4, 87.0), 1, 1.0)
zone("+5V_VIS cout2 (bottom)", "+5V_VIS", "B", 20, [padarea("vis5.cout2", 1, 0.3), rect(157.9, 84.0, 158.9, 87.6)])
zone("+5V_VIS to the camera lead", "+5V_VIS", "F", 23, [padarea("vis5.l1", 2, 0.0), rect(158.9, 78.3, 160.3, 83.0),
                                                       padarea("vf.j_cam", 1, 0.0)])
# (stage 5) the regulators' BST and FB pins, drawn by hand (each was open after stage 4). Placement as TI's layout (bootstrap parts
# on the IC's side at BST/SW) has no free spot here: on top the inductor, the input capacitors and the supervisor's fan-out band
# leave no 0603 box (with its 0.2 mm gap) beside pins 5/6, and underneath U1 the sounder's body covers the whole area.
# U1 AON_BST: pin 6 out to a via in the 0.83 mm gap between U1's pins and L1's SW pad (0.22 mm to each), down on In2 to a via below
# the SW copper and up to R1's pad 1 on top. AON_SS (pin 7) moves to a second via in that gap, above the BST via.
track("AON_BST", "F", 0.15, P("aon.u1", 6), (147.05, 80.15))
via("AON_BST", (147.05, 80.15), 0.45, 0.2)
track("AON_BST", "In2", 0.15, (147.05, 80.15), (147.0, 81.9))
via("AON_BST", (147.0, 81.9), 0.45, 0.2)
track("AON_BST", "F", 0.2, (147.0, 81.9), P("aon.rbst", 1))
track("AON_SS", "F", 0.15, P("aon.u1", 7), (146.75, 79.75), (147.07, 79.42))
via("AON_SS", (147.07, 79.42), 0.45, 0.2)
track("AON_SS", "B", 0.2, (147.07, 79.42), (147.6, 79.95), (147.6, 83.3))       # down beside the BST vias, to the routed rest of SS
via("AON_SS", (147.6, 83.3), 0.45, 0.2)
track("AON_SS", "F", 0.2, (147.6, 83.3), (146.74, 83.3))
# U1 AON_FB: R3 (the divider's top resistor, underneath) pad 2 to a via beside it, then In2 below the 3.3 V regulator's VSYS vias to
# FB's escape via (the In3 +3V3_AON rail and the In2 VSYS strip leave this one way)
via("AON_FB", (141.55, 79.2), 0.45, 0.2)
track("AON_FB", "B", 0.2, (141.55, 79.2), P("aon.rfbt", 2))
track("AON_FB", "In2", 0.15, (141.55, 79.2), (142.25, 79.9), (145.95, 79.9), (146.34, 79.51), (146.34, 78.75))
# (review fixes, 2026-12-05) U1's ground pin 4 had no via: its copper (a 0.10 mm routed track to C4's ground pad and a top-pour
# island) reached the nearest ground via 7.0 mm away. No via fits beside the pin: underneath, the sounder's pad (1.5 x 4.5 mm)
# covers x 143.75..145.25 below the left pin row; between C4 and U1, In3 carries the +3V3_AON rail, DROP_R_SCL, DROP_R_SDA and
# MUX_RST; right of the pin the SW copper. So a 0.15 mm track from the pin into the gap between the pin rows, past the corner of
# VSYS pin 3 and the SW track (0.24 mm to each), and up to a 0.45/0.2 via under the body between pins 1 and 8 (top ground pour,
# In1, In4, bottom pour; 0.18 mm to pins 1 and 8; In2's AON_FB passes 0.25 mm from it).
track("GND", "F", 0.15, P("aon.u1", 4, 0.0, 0.03), (145.22, 80.78), (145.56, 80.45), (145.56, 79.6), (145.6, 79.35))
via("GND", (145.6, 79.35), 0.45, 0.2)
# (stage 6) U15 V5_BST: pin 6 leaves by its inner end, runs under U15's body between the pin rows (0.10 mm for 1.7 mm from the pin;
# 0.175 mm to the SS and FB pins) and comes out below the body to a 0.45/0.2 via IN pad 1 of the bootstrap resistor R109, which
# sits underneath there now (layout_main.py: R109 and C80 changed places). The via is clear of other nets' copper on all six layers
# (In3: 0.22 mm to CC2_SNS); the board is ordered with filled and capped vias (README.md).
# VIS_EN (pin 2) shares the gap between the pin rows: it goes up and out above the body, as its routed track did, drawn here 0.2 mm
# further right (0.205 mm to the VIN pin) so that both fit, to its via north of U15.
track("V5_BST", "F", 0.1, P("vis5.u1", 6), (168.2, 84.05), (168.42, 84.27), (168.42, 85.35))
track("V5_BST", "F", 0.2, (168.42, 85.35), (168.4, 85.9))
via("V5_BST", (168.4, 85.9), 0.45, 0.2)       # via in pad: R109 pad 1 (bottom side)
track("VIS_EN", "F", 0.1, P("vis5.u1", 2), (168.9, 84.55), (168.75, 84.4), (168.75, 82.75), (168.1612, 82.1505))
via("VIS_EN", (168.1612, 82.1505), 0.6, 0.3)  # (the via its routed copper had there; the In2 track to it is routed)
# the bootstrap capacitor C80 (now where R109 was): its V5_SW pad to the switch node's via beside it, at the class width (the
# pre-route's 0.8 mm track down to C80's old place is taken out of layout_preroute.json; the via and its top stub stay; the track
# starts inside the via's pad, 0.15 mm from its centre, to keep 0.28 mm from ENC_R_A's via above it), and C80 to R109 underneath
track("V5_SW", "B", 0.8, (167.2, 83.65), P("vis5.cbst", 2))
track("V5_BST_CAP", "B", 0.2, P("vis5.cbst", 1), (169.6, 85.0), (169.8, 85.2), P("vis5.rbst", 2))
# (stage 5) the charger's top pin row: pins 17 (ILIM) and 19 (BTST2) stood between the escape vias of 16 (NTC), 18 (BATP) and 20
# (PROG), 0.35 mm apart, with no way out. NTC's and PROG's escapes are redrawn here (ESCAPE_REDRAWN: their stored escapes are not
# drawn): NTC's via 0.15 mm left and 0.1 mm up, PROG's 0.1 mm right and 0.4 mm up (its stub clear of pin 21). ILIM then goes straight
# up between the NTC and BATP vias to a via below C8's ground pad; BTST2 goes up between the BATP and PROG vias to a via left of C8's
# BAT_IC pad, then on In2 above C8's ground via to a via above C12 and down to C12's BTST2 pad.
ESCAPE_REDRAWN = {"NTC", "CHG_PROG"}
track("NTC", "B", 0.15, P(U2, 16, 0.0, -0.3), (163.25, 106.35))
via("NTC", (163.25, 106.35), 0.45, 0.2)
track("CHG_PROG", "B", 0.15, P(U2, 20), P(U2, 20, 0.0, -0.3), (165.1, 106.05))
via("CHG_PROG", (165.1, 106.05), 0.45, 0.2)
track("CHG_ILIM", "B", 0.1, P(U2, 17), (163.75, 106.75), (163.75, 105.85))
via("CHG_ILIM", (163.75, 105.85), 0.45, 0.2)
track("CHG_BTST2", "B", 0.1, P(U2, 19), (164.65, 106.6), (164.65, 106.1), (164.5, 105.65))
via("CHG_BTST2", (164.5, 105.65), 0.45, 0.2)
track("CHG_BTST2", "In2", 0.15, (164.5, 105.65), (164.05, 105.2), (161.6, 105.2), (161.2, 105.6), (161.2, 106.05))
via("CHG_BTST2", (161.2, 106.05), 0.45, 0.2)
track("CHG_BTST2", "B", 0.2, (161.2, 106.05), P("chg.cbtst2", 1))
# ILIM's routed way out (layout_routed.json) took the spot of the ground via of C8's and C10's pour island: its via here instead
via("GND", (162.1, 106.25), 0.45, 0.2)

# ---- (stage 3) J19 pin 1 (fan signal ground, through hole): routed tracks close by cut its spokes into the bottom pour (KiCad's
# starved-thermal error). A ground via beside it and a 0.4 mm tie on both outer layers give it a real second connection.
via_tie("GND", P("vf.j_fansig", 1), P("vf.j_fansig", 1, -1.3, -1.3), ["B", "F"])

# ---- thermal pads of the three DRV8231A (8.5.1: the PowerPAD to the ground planes through vias): 2 x 3 vias in each
for drv in ("mot.ch_l.u", "mot.ch_b.u", "mot.ch_r.u"):
    vias_near("GND", P(drv, 9), 5, 1.3, 0.6, 0.3, in_pad=(drv, 9))


# ---------------------------------------------------------------------------------------------- build
def _outer_contour(bd):
    o = bd.edge.Outline(0)
    return [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]


def add_zone(bd, spec):
    b = bd.b
    z = pcbnew.ZONE(b)
    z.SetLayer(LAYERS[spec["layer"]])
    z.SetNet(bd.net(spec["net"]))
    z.SetZoneName(spec["name"])
    if spec["shapes"] == [("board",)]:
        ps = pcbnew.SHAPE_POLY_SET()
        ps.NewOutline()
        for x, y in _outer_contour(bd):
            ps.Append(nm(x), nm(y))
    else:
        ps = shape_set(bd, spec["shapes"])
    ol = z.Outline()            # copy the points in: z.SetOutline(ps) hands KiCad a set that Python frees (the fill then crashes)
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        ol.NewOutline()
        for k in range(o.PointCount()):
            ol.Append(o.CPoint(k).x, o.CPoint(k).y)
        for h in range(ps.HoleCount(i)):
            hh = ps.Hole(i, h)
            ol.NewHole()
            for k in range(hh.PointCount()):
                ol.Append(hh.CPoint(k).x, hh.CPoint(k).y, -1, -1)
    kind = spec["kind"]
    cl = spec["clearance"] if spec["clearance"] is not None else (0.25 if kind in ("plane", "pour") else 0.2)
    z.SetLocalClearance(nm(cl))
    z.SetMinThickness(nm(spec["min_w"]))
    # ground planes and pours: solid on SMD pads, spokes on through-hole pads (hand soldering); power copper: solid everywhere
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL if kind in ("plane", "pour") else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(nm(0.3))
    z.SetThermalReliefSpokeWidth(nm(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetAssignedPriority(spec["prio"] * 100 + POUR_ORDER.index(spec["name"]))   # distinct: see POUR_ORDER
    b.Add(z)
    return z


def add_track(bd, net, layer, width, a, b_, locked=True):
    t = pcbnew.PCB_TRACK(bd.b)
    x0, y0 = bd.xy(a)
    x1, y1 = bd.xy(b_)
    t.SetStart(pcbnew.VECTOR2I(nm(x0), nm(y0)))
    t.SetEnd(pcbnew.VECTOR2I(nm(x1), nm(y1)))
    t.SetWidth(nm(width))
    t.SetLayer(LAYERS[layer] if isinstance(layer, str) else layer)
    t.SetNet(bd.net(net))
    t.SetLocked(locked)
    bd.b.Add(t)
    return t


def add_via(bd, net, pt, dia, drill, locked=True):
    v = pcbnew.PCB_VIA(bd.b)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    x, y = bd.xy(pt)
    v.SetPosition(pcbnew.VECTOR2I(nm(x), nm(y)))
    v.SetDrill(nm(drill))
    v.SetWidth(nm(dia))
    v.SetNet(bd.net(net))
    v.SetLocked(locked)
    bd.b.Add(v)
    return v


class Obstacles:
    """Copper and holes a through via must clear (all layers): pads, tracks, vias, holes, the board edge."""
    CL = 0.2          # copper clearance to another net (the power classes' clearance)
    HOLE_HOLE = 0.25  # drill to drill
    EDGE = 0.3        # copper to board edge

    def __init__(self, bd):
        import numpy as np
        self.np = np
        b = bd.b
        pads = []
        for f in b.GetFootprints():
            for p in f.Pads():
                bb = p.GetBoundingBox()
                npth = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
                hole = mm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2 if p.HasHole() else 0.0
                pads.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), p.GetNetCode(), npth,
                             mm(p.GetPosition().x), mm(p.GetPosition().y), hole))
        # (fuses soldered again, 2026-12-05) the former fuse holders' pad boxes still count as pads of their nets here, so that the
        # vias these searches place (requests, stitching, islands, ties) stay where they were with the holders: with the smaller fuse
        # pads three groups (VMOT north of F2, VSYS by C23, VBUS south of F1) moved onto routed copper of other nets
        for (a, num), box in HOLDER_PAD.items():
            if a in bd.fp:
                pads.append((*box, bd.pads(a, num)[0].GetNetCode(), False, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 0.0))
        self.pads = pads
        self.P = np.array([q[:5] for q in pads]) if pads else np.zeros((0, 5))
        self.Pn = np.array([q[5] for q in pads])
        self.Ph = np.array([q[6:9] for q in pads])
        self.segs = []
        self.vias = []
        for tr in b.GetTracks():
            if tr.GetClass() == "PCB_VIA":
                self.vias.append((mm(tr.GetPosition().x), mm(tr.GetPosition().y), mm(tr.GetWidth(pcbnew.F_Cu)), tr.GetNetCode(),
                                  mm(tr.GetDrillValue())))
            else:
                self.segs.append((mm(tr.GetStart().x), mm(tr.GetStart().y), mm(tr.GetEnd().x), mm(tr.GetEnd().y), mm(tr.GetWidth()),
                                  tr.GetNetCode()))
        self.edge = bd.edge

    def ok(self, cx, cy, d, drill, net, in_pad=None):
        """Boolean array: the candidate via centres (arrays) are free."""
        np = self.np
        r = d / 2
        good = np.ones(cx.shape, bool)
        if len(self.P):
            x0, y0, x1, y1, nn = (self.P[:, k][None, :] for k in range(5))
            dx = np.maximum(np.maximum(x0 - cx[:, None], 0), cx[:, None] - x1)
            dy = np.maximum(np.maximum(y0 - cy[:, None], 0), cy[:, None] - y1)
            dist = np.hypot(dx, dy)
            need = np.where(nn == net, r + 0.05, r + self.CL)
            if in_pad is not None:      # thermal vias: allowed inside this one pad (its box), of the via's own net
                ix0, iy0, ix1, iy1 = in_pad
                inside = (np.abs(self.P[:, 0][None, :] - ix0) < 1e-3) & (np.abs(self.P[:, 1][None, :] - iy0) < 1e-3)
                need = np.where(inside, -1.0, need)
            need = np.where(self.Pn[None, :], r + 0.25, need)            # NPTH holes: hole clearance
            good &= (dist >= need).all(1)
            # drilled holes of pads: hole to hole
            hx, hy, hr = (self.Ph[:, k][None, :] for k in range(3))
            dh = np.hypot(cx[:, None] - hx, cy[:, None] - hy)
            good &= ((hr == 0) | (dh >= hr + drill / 2 + self.HOLE_HOLE)).all(1)
        for x0, y0, x1, y1, w, n in self.segs:
            vx, vy = x1 - x0, y1 - y0
            ln2 = vx * vx + vy * vy
            tt = np.clip(((cx - x0) * vx + (cy - y0) * vy) / ln2, 0, 1) if ln2 > 0 else np.zeros(cx.shape)
            dist = np.hypot(cx - x0 - tt * vx, cy - y0 - tt * vy)
            good &= dist >= (r + w / 2 + (0.0 if n == net else self.CL)) - (w / 2 + r if n == net else 0.0)
        for x, y, dd, n, dr in self.vias:
            dist = np.hypot(cx - x, cy - y)
            good &= dist >= (r + dd / 2 + self.CL if n != net else drill / 2 + dr / 2 + self.HOLE_HOLE)
        return good

    def inside(self, x, y):
        return self.edge.Contains(pcbnew.VECTOR2I(nm(float(x)), nm(float(y))))

    def place(self, cx, cy, d, net, drill):
        self.vias.append((cx, cy, d, net, drill))


def resolve_via_requests(bd):
    import numpy as np
    obs = Obstacles(bd)
    shr = pcbnew.SHAPE_POLY_SET(bd.edge)
    shr.Deflate(nm(0.3 + 0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
    obs.edge = shr
    placed = []
    for net, target, n, rad, dia, drill, in_pad in VIA_REQ:
        tx, ty = bd.xy(target)
        code = bd.net(net).GetNetCode()
        if in_pad is not None:
            in_pad = bd.padbox(*in_pad)
        k = int(rad / 0.05)
        off = np.arange(-k, k + 1) * 0.05
        ox, oy = np.meshgrid(off, off)
        dist = np.hypot(ox, oy).ravel()
        order = np.argsort(dist, kind="stable")
        cx = (tx + ox.ravel())[order]
        cy = (ty + oy.ravel())[order]
        dd = dist[order]
        keep = dd <= rad
        cx, cy = cx[keep], cy[keep]
        got = 0
        while got < n:
            okm = obs.ok(cx, cy, dia, drill, code, in_pad)
            idx = [j for j in np.nonzero(okm)[0][:400] if obs.inside(cx[j], cy[j])]
            if not idx:
                raise SystemExit(f"no free spot for a {net} via near {tx:.2f},{ty:.2f} (radius {rad})")
            i = idx[0]
            add_via(bd, net, (float(cx[i]), float(cy[i])), dia, drill)
            obs.place(float(cx[i]), float(cy[i]), dia, code, drill)
            placed.append((net, round(float(cx[i]), 3), round(float(cy[i]), 3)))
            got += 1
    return placed


def clear_copper(board):
    for t in list(board.GetTracks()):
        board.RemoveNative(t)
    for z in list(board.Zones()):
        board.RemoveNative(z)


# ---------------------------------------------------------------------------------------------- escapes (stage 3)
# A way out for every pin of the fine-pitch ICs, drawn before any routing and locked: a short stub from the pin and a 0.45/0.2 via
# (through, tented), staggered by a greedy search so that each via clears the pins, stubs and vias placed before it. Stored in
# ESCAPE_FILE by `layout_main.py escape` (run on the board with the tables only) and drawn by `route` like the tables. The router's
# copy gets a track keep-out over each IC's escape band on the IC's own layer, so that no passing track can box a pin in again.
ESCAPE_FILE = os.path.join(HERE, "layout_escape.json")
ESCAPE_ICS = ["sup.u1", "chg.u1", "sns.u2", "sns.u3", "vis5.u1", "aon.u1", "mot.ch_b.u", "mot.ch_l.u", "mot.ch_r.u"]   # (stage 4) + aon.u1
ESC_VIA = (0.45, 0.2)
ESC_SKIP_CLASSES = ("PWR_5A", "PWR_3A", "MOTOR_1A", "RAIL_2A")   # pours, motor-output pre-routes; the rails neck straight from the pad


def _escape_obstacles(board, classes):
    """Everything an escape must clear, as plain lists (mm): pads, tracks, vias, other nets' fills per layer, the edge."""
    pads = []
    for f in board.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            hole = mm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2 if p.HasHole() else 0.0
            lays = [L for L in (pcbnew.F_Cu, pcbnew.B_Cu) if p.IsOnLayer(L)]
            if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                lays = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu]
            pads.append(dict(box=(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), net=p.GetNetname(),
                             lays=lays, hole=hole, x=mm(p.GetPosition().x), y=mm(p.GetPosition().y), pad=p))
    segs, vias = [], []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append((mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)) / 2, t.GetNetname(), mm(t.GetDrillValue()) / 2))
        else:
            segs.append((t.GetLayer(), mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()) / 2, t.GetNetname()))
    fills = []
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for L in CU_ALL:
            if z.IsOnLayer(L) and z.HasFilledPolysForLayer(L):
                fills.append((L, z.GetNetname(), z.GetZoneName(), pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L))))
    return dict(pads=pads, segs=segs, vias=vias, fills=fills)


def _cl(classes, a, b):
    power = ("PWR_5A", "PWR_3A", "RAIL_2A", "MOTOR_1A")
    return 0.2 if (classes.get(a) in power or classes.get(b) in power) else 0.15


def _seg_pt(ax, ay, bx, by, px, py):
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
    return math.hypot(px - ax - t * vx, py - ay - t * vy)


def _seg_seg(a, b):
    """Distance between two segments ((x0, y0, x1, y1))."""
    def inter(p, q):
        (x1, y1, x2, y2), (x3, y3, x4, y4) = p, q
        d = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
        if abs(d) < 1e-12:
            return False
        t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / d
        u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / d
        return 0 <= t <= 1 and 0 <= u <= 1
    if inter(a, b):
        return 0.0
    return min(_seg_pt(*b, a[0], a[1]), _seg_pt(*b, a[2], a[3]), _seg_pt(*a, b[0], b[1]), _seg_pt(*a, b[2], b[3]))


def _box_seg(box, seg):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    # sample the segment finely (the stubs are short)
    n = max(2, int(math.hypot(seg[2] - seg[0], seg[3] - seg[1]) / 0.02) + 1)
    best = 1e9
    for k in range(n + 1):
        px = seg[0] + (seg[2] - seg[0]) * k / n
        py = seg[1] + (seg[3] - seg[1]) * k / n
        dx = max(abs(px - cx) - hx, 0.0)
        dy = max(abs(py - cy) - hy, 0.0)
        best = min(best, math.hypot(dx, dy))
    return best


ESC_WIDE = 3.0     # (stage 4) mm: an escape via may pass through another net's pour where the pour stays this wide both ways


def _wide_at(f, x, y, cut):
    """(stage 4) The pour f (filled polygons) is wide at (x, y): along x and along y its copper through the point, less the via's
    hole of `cut` mm (the via and its clearance), is at least ESC_WIDE mm. Then a via there leaves the pour wider than any class
    width (the widest, PWR_5A, is 2.0 mm). Measured by stepping out from the point in 0.1 mm steps."""
    def run(dx, dy):
        k = 0
        while k < 120 and f.Contains(pcbnew.VECTOR2I(nm(x + dx * 0.1 * (k + 1)), nm(y + dy * 0.1 * (k + 1)))):
            k += 1
        return 0.1 * k
    wx = run(1, 0) + run(-1, 0)
    wy = run(0, 1) + run(0, -1)
    return wx - cut >= ESC_WIDE and wy - cut >= ESC_WIDE


def escapes(board, classes, ics=None, log=print):
    """Compute the escapes on `board` (tables drawn and filled, no routes). Returns the dict stored in ESCAPE_FILE."""
    ob = _escape_obstacles(board, classes)
    edge = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge)
    fps = {f.GetFieldByName("atopile_address").GetText(): f for f in board.GetFootprints() if f.HasFieldByName("atopile_address")}
    ic_courts = []      # leadless packages (QFN, LGA, SON): no via under their bodies (pads underneath, no stand-off)
    for f in board.GetFootprints():
        if re.search(r"QFN|LGA|SON|DFN", str(f.GetFPID().GetLibItemName()), re.I):
            bb = f.GetBoundingBox(False)
            ic_courts.append((f.GetReference(), "B" if f.IsFlipped() else "F",
                              (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))))
    out = dict(tracks=[], vias=[], keepout=[], missed=[])
    vr, vdrill = ESC_VIA[0] / 2, ESC_VIA[1] / 2
    padcount = {}
    for p_ in board.GetPads():
        padcount[p_.GetNetname()] = padcount.get(p_.GetNetname(), 0) + 1

    inner = pcbnew.SHAPE_POLY_SET(edge)
    inner.Deflate(nm(0.3 + vr), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))

    def via_ok(x, y, net, ref):
        p = pcbnew.VECTOR2I(nm(x), nm(y))
        if not inner.Contains(p):
            return False
        for q in ob["pads"]:
            d = math.hypot(max(q["box"][0] - x, 0, x - q["box"][2]), max(q["box"][1] - y, 0, y - q["box"][3]))
            if q["net"] == net and q["net"]:
                if d < vr + 0.02:      # not on a pad of its own net (via in pad)
                    return False
            elif d < vr + _cl(classes, net, q["net"]):
                return False
            if q["hole"] and math.hypot(q["x"] - x, q["y"] - y) < q["hole"] + vdrill + 0.25:
                return False
        for L, x0, y0, x1, y1, hw, n in ob["segs"]:
            if n != net and _seg_pt(x0, y0, x1, y1, x, y) < vr + hw + _cl(classes, net, n):
                return False
        for vx, vy, r, n, dr in ob["vias"]:
            dd = math.hypot(vx - x, vy - y)
            if (n != net and dd < vr + r + _cl(classes, net, n)) or dd < vdrill + dr + 0.25:
                return False
        for L, n, zname, f in ob["fills"]:
            if n == net or (n == "GND" and net != "GND" and zname in GND_PLANES):
                continue
            if f.Contains(p) or f.SquaredDistance(p) < nm(vr + _cl(classes, net, n)) ** 2:
                if not _wide_at(f, x, y, 2 * (vr + _cl(classes, net, n))):
                    return False
        for r_, side, box in ic_courts:
            if r_ != ref and box[0] < x < box[2] and box[1] < y < box[3]:
                return False      # not under another IC's body
        return True

    def stub_ok(seg, layer, w, net, own_pad):
        hw = w / 2
        for q in ob["pads"]:
            if layer not in q["lays"] or q["pad"] is own_pad or (q["net"] == net and q["net"]):
                continue
            if _box_seg(q["box"], seg) < hw + _cl(classes, net, q["net"]):
                return False
        for L, x0, y0, x1, y1, h2, n in ob["segs"]:
            if L == layer and n != net and _seg_seg(seg, (x0, y0, x1, y1)) < hw + h2 + _cl(classes, net, n):
                return False
        for vx, vy, r, n, dr in ob["vias"]:
            if n != net and _seg_pt(*seg, vx, vy) < hw + r + _cl(classes, net, n):
                return False
        for L, n, zname, f in ob["fills"]:
            if L != layer or n == net or zname in ("GND pour top", "GND pour bottom"):
                continue
            for k in range(6):
                px = seg[0] + (seg[2] - seg[0]) * k / 5
                py = seg[1] + (seg[3] - seg[1]) * k / 5
                pt = pcbnew.VECTOR2I(nm(px), nm(py))
                if f.Contains(pt) or f.SquaredDistance(pt) < nm(hw + _cl(classes, net, n)) ** 2:
                    return False
        return True

    for a in (ics or ESCAPE_ICS):
        f = fps[a]
        ref = f.GetReference()
        layer = pcbnew.B_Cu if f.IsFlipped() else pcbnew.F_Cu
        lname = "B.Cu" if f.IsFlipped() else "F.Cu"
        pads = [p for p in f.Pads() if p.GetNetname()]
        xs = [mm(p.GetPosition().x) for p in pads]
        ys = [mm(p.GetPosition().y) for p in pads]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        hx, hy = max(1e-3, (max(xs) - min(xs)) / 2), max(1e-3, (max(ys) - min(ys)) / 2)
        # pads that need no escape: power-class nets (pours), pads already joined to locked copper of their net, big centre pads
        locked = [(t, mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)) for t in board.GetTracks()
                  if t.GetClass() != "PCB_VIA" and t.GetLayer() == layer]
        todo = []
        for p in pads:
            net = p.GetNetname()
            if classes.get(net) in ESC_SKIP_CLASSES or padcount.get(net, 0) < 2:
                continue      # (a net with one pad, a no-connect, needs no way out)
            px, py = mm(p.GetPosition().x), mm(p.GetPosition().y)
            bb = p.GetBoundingBox()
            if abs(px - cx) < 0.3 * hx and abs(py - cy) < 0.3 * hy:
                continue      # exposed / thermal pad in the middle (its vias are in the tables)
            if any(t.GetNetname() == net and p.HitTest(pcbnew.VECTOR2I(nm(x0), nm(y0)), 0) or
                   t.GetNetname() == net and p.HitTest(pcbnew.VECTOR2I(nm(x1), nm(y1)), 0) for t, x0, y0, x1, y1 in locked):
                continue      # already leaves by drawn copper (power necks, SDRV, INT, sense taps)
            u, v = (px - cx) / hx, (py - cy) / hy
            if abs(u) >= abs(v):
                d = (1.0 if u > 0 else -1.0, 0.0)
                tip = mm(bb.GetRight()) if u > 0 else mm(bb.GetLeft())
                tipxy = (tip, py)
                along = py
            else:
                d = (0.0, 1.0 if v > 0 else -1.0)
                tip = mm(bb.GetBottom()) if v > 0 else mm(bb.GetTop())
                tipxy = (px, tip)
                along = px
            todo.append((d, along, p, px, py, tipxy, net))
        todo.sort(key=lambda t: (t[0], t[1]))
        pitch = {}
        for d, along, p, *_ in todo:
            pitch.setdefault(d, []).append(along)
        n_ok = 0
        leadless = bool(re.search(r"QFN|LGA|SON|DFN", str(f.GetFPID().GetLibItemName()), re.I))
        for d, along, p, px, py, (tx, ty), net in todo:
            lst = sorted(pitch[d])
            gaps = [b_ - a_ for a_, b_ in zip(lst, lst[1:]) if b_ - a_ > 0.05]
            pt = min(gaps) if gaps else 1.0
            w = 0.15 if pt < 0.45 else 0.2
            perp = (-d[1], d[0])
            cands = []
            for dist in [0.35 + 0.05 * k for k in range(44)]:
                for lat in (0.0, 0.15, -0.15, 0.3, -0.3, 0.45, -0.45, 0.6, -0.6, 0.8, -0.8, 1.0, -1.0):
                    cands.append((dist + (0.0 if lat == 0.0 else 3.0 + abs(lat)), dist, lat))   # straight out first
            if leadless:
                # (stage 4) a leadless package (the charger's QFN) may also escape inward, to a tented via under its own body between
                # the pin rows, as CHG_INT does in the tables: tried after every outward spot
                bb_ = p.GetBoundingBox()
                inner_len = (mm(bb_.GetWidth()) if d[0] else mm(bb_.GetHeight()))
                for k in range(30):
                    dist = -(inner_len + 0.3 + 0.05 * k)
                    for lat in (0.0, 0.15, -0.15, 0.3, -0.3, 0.45, -0.45):
                        cands.append((100.0 + abs(dist) + abs(lat), dist, lat))
            cands.sort()
            done = False
            for cost, dist, lat in cands:
                vx = tx + d[0] * dist + perp[0] * lat
                vy = ty + d[1] * dist + perp[1] * lat
                if dist < 0:
                    segs = [(px, py, vx, vy)]     # inward: one straight stub from the pin's centre
                elif lat == 0.0:
                    segs = [(px, py, vx, vy)]
                else:
                    kx, ky = tx + d[0] * 0.15, ty + d[1] * 0.15
                    segs = [(px, py, kx, ky), (kx, ky, vx, vy)]
                if not via_ok(vx, vy, net, ref):
                    continue
                if not all(stub_ok(sg, layer, w, net, p) for sg in segs):
                    continue
                for sg in segs:
                    out["tracks"].append([net, lname, w, round(sg[0], 4), round(sg[1], 4), round(sg[2], 4), round(sg[3], 4)])
                    ob["segs"].append((layer, sg[0], sg[1], sg[2], sg[3], w / 2, net))
                out["vias"].append([net, round(vx, 4), round(vy, 4), ESC_VIA[0], ESC_VIA[1]])
                ob["vias"].append((vx, vy, vr, net, vdrill))
                if dist < 0:      # inward, under the body: nothing outside the pin row to keep free
                    n_ok += 1
                    done = True
                    break
                # keep-out (router's copy): from the pad's tip to beyond the via, the width of one pitch, on the IC's layer
                ex, ey = vx + d[0] * (vr + 0.15), vy + d[1] * (vr + 0.15)
                hw_ = max(pt / 2, abs(lat) + vr)
                xa, xb = sorted((tx, ex))
                ya, yb = sorted((ty, ey))
                if d[0] == 0:
                    xa, xb = px - hw_, px + hw_
                else:
                    ya, yb = py - hw_, py + hw_
                out["keepout"].append([lname, round(xa, 3), round(ya, 3), round(xb, 3), round(yb, 3), net])
                n_ok += 1
                done = True
                break
            if not done:
                out["missed"].append([ref, p.GetNumber(), net])
        log(f"   escape {ref} ({a}): {n_ok} of {len(todo)} pins escaped" +
            (f"; no room for: {', '.join(m[1] + ' ' + m[2] for m in out['missed'] if m[0] == ref)}" if n_ok < len(todo) else ""))
    return out


def draw_escapes(bd):
    if not os.path.exists(ESCAPE_FILE):
        return 0
    d = json.load(open(ESCAPE_FILE))
    lay = LAYER_BY_NAME
    for net, layer, w, x0, y0, x1, y1 in d["tracks"]:
        if net not in ESCAPE_REDRAWN:       # (stage 5) escapes redrawn in the tables
            add_track(bd, net, lay[layer], w, (x0, y0), (x1, y1))
    for net, x, y, dia, drill in d["vias"]:
        if net not in ESCAPE_REDRAWN:
            add_via(bd, net, (x, y), dia, drill)
    return len(d["vias"])


def draw_prerouted(bd):
    """Zones, power vias and power tracks of the tables above (the tracks and vias locked)."""
    for spec in ZONES:
        add_zone(bd, spec)
    for net, pt, dia, drill in VIAS:
        add_via(bd, net, pt, dia, drill)
    for net, layer, width, pts in TRACKS:
        for a, b_ in zip(pts, pts[1:]):
            add_track(bd, net, layer, width, a, b_)
    placed = resolve_via_requests(bd)     # (stage 3) before the escapes and pre-routes, so that their spots depend on the tables only
    draw_escapes(bd)
    if os.path.exists(PREROUTED_FILE):
        d = json.load(open(PREROUTED_FILE))
        lay = LAYER_BY_NAME
        for net, layer, w, x0, y0, x1, y1 in d["tracks"]:
            add_track(bd, net, lay[layer], w, (x0, y0), (x1, y1))
        for net, x, y, dia, drill in d["vias"]:
            add_via(bd, net, (x, y), dia, drill)
    placed += resolve_late(bd)
    return placed


def resolve_late(bd):
    """VIA_REQ_LATE: a via on the nearest spot to the target that is free of other nets' copper on every layer (pads, tracks, vias,
    holes) and from which a straight tie to the pad stays clear on each of its layers; then the ties."""
    import numpy as np
    obs = Obstacles(bd)
    shr = pcbnew.SHAPE_POLY_SET(bd.edge)
    shr.Deflate(nm(0.3 + 0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
    out = []
    for net, pad, target, layers, rad, width, dia, drill in VIA_REQ_LATE:
        tx, ty = bd.xy(target)
        px, py = bd.xy(pad)
        code = bd.net(net).GetNetCode()
        k = int(rad / 0.05)
        off = np.arange(-k, k + 1) * 0.05
        ox, oy = np.meshgrid(off, off)
        dist = np.hypot(ox, oy).ravel()
        order = np.argsort(dist, kind="stable")
        cx, cy = (tx + ox.ravel())[order], (ty + oy.ravel())[order]
        keep = dist[order] <= rad
        cx, cy = cx[keep], cy[keep]
        okm = obs.ok(cx, cy, dia, drill, code)
        done = False
        for j in np.nonzero(okm)[0]:
            x, y = float(cx[j]), float(cy[j])
            if not shr.Contains(pcbnew.VECTOR2I(nm(x), nm(y))):
                continue
            # the tie: sample it against other nets' pads, tracks and vias on its layers
            ts = np.linspace(0, 1, 30)
            xs, ys = px + (x - px) * ts, py + (y - py) * ts
            good = True
            for L in layers:
                lay = LAYERS[L]
                for f in bd.b.GetFootprints():
                    for p in f.Pads():
                        if p.GetNetCode() == code or not p.IsOnLayer(lay):
                            continue
                        bb = p.GetBoundingBox()
                        ddx = np.maximum(np.maximum(mm(bb.GetLeft()) - xs, 0), xs - mm(bb.GetRight()))
                        ddy = np.maximum(np.maximum(mm(bb.GetTop()) - ys, 0), ys - mm(bb.GetBottom()))
                        if (np.hypot(ddx, ddy) < width / 2 + 0.2).any():
                            good = False
                for t in bd.b.GetTracks():
                    if t.GetNetCode() == code:
                        continue
                    if t.GetClass() == "PCB_VIA":
                        if (np.hypot(xs - mm(t.GetPosition().x), ys - mm(t.GetPosition().y)) < width / 2 + mm(t.GetWidth(pcbnew.F_Cu)) / 2 + 0.2).any():
                            good = False
                    elif t.GetLayer() == lay:
                        a, b_ = t.GetStart(), t.GetEnd()
                        ax, ay, bx, by = mm(a.x), mm(a.y), mm(b_.x), mm(b_.y)
                        vx, vy = bx - ax, by - ay
                        l2 = vx * vx + vy * vy
                        tt = np.clip(((xs - ax) * vx + (ys - ay) * vy) / l2, 0, 1) if l2 > 0 else np.zeros(xs.shape)
                        if (np.hypot(xs - ax - tt * vx, ys - ay - tt * vy) < width / 2 + mm(t.GetWidth()) / 2 + 0.2).any():
                            good = False
                    if not good:
                        break
                if not good:
                    break
            if not good:
                continue
            add_via(bd, net, (x, y), dia, drill)
            obs.place(x, y, dia, code, drill)
            for L in layers:
                add_track(bd, net, L, width, (px, py), (x, y))
            out.append((net, round(x, 3), round(y, 3)))
            done = True
            break
        if not done:
            raise SystemExit(f"no free spot for a tied {net} via near {tx:.2f},{ty:.2f} (radius {rad})")
    return out


def draw_routed(bd, path=None):
    """The autorouter's tracks and vias, from the stored table (not locked)."""
    path = path or ROUTED_FILE
    if not os.path.exists(path):
        return 0, 0
    d = json.load(open(path))
    lay = LAYER_BY_NAME
    for net, layer, w, x0, y0, x1, y1 in d["tracks"]:
        add_track(bd, net, lay[layer], w, (x0, y0), (x1, y1), locked=False)
    for net, x, y, dia, drill in d["vias"]:
        add_via(bd, net, (x, y), dia, drill, locked=False)
    return len(d["tracks"]), len(d["vias"])


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


SENSE_TAP_AREA = "Sense taps PACK+ BAT"


def sense_tap_areas(bd):
    """(stage 3) Rule areas (nothing forbidden) named SENSE_TAP_AREA, hugging the PACK+ and BAT sense taps of TAPS (0.1 mm round each
    track): the .kicad_dru's sense-tap rule applies to the tracks entirely inside them."""
    for lname in ("F", "B"):
        shapes = []
        for net, layer, width, pts, why in TAPS:
            if net in ("PACK+", "BAT") and layer == lname:
                xy = [bd.xy(p) for p in pts]
                for a, b_ in zip(xy, xy[1:]):
                    shapes.append(band(a, b_, width + 0.2))
                    shapes.append(rect(a[0] - width / 2 - 0.1, a[1] - width / 2 - 0.1, a[0] + width / 2 + 0.1, a[1] + width / 2 + 0.1))
                    shapes.append(rect(b_[0] - width / 2 - 0.1, b_[1] - width / 2 - 0.1, b_[0] + width / 2 + 0.1, b_[1] + width / 2 + 0.1))
        if not shapes:
            continue
        ps = shape_set(bd, shapes)
        for i in range(ps.OutlineCount()):      # one rule area per outline (one zone keeps only its first outline here)
            z = pcbnew.ZONE(bd.b)
            z.SetIsRuleArea(True)
            z.SetDoNotAllowTracks(False)
            z.SetDoNotAllowVias(False)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowCopperPour(False)
            z.SetDoNotAllowFootprints(False)
            z.SetZoneName(SENSE_TAP_AREA)
            z.SetLayer(LAYERS[lname])
            ol = z.Outline()
            o = ps.Outline(i)
            ol.NewOutline()
            for k in range(o.PointCount()):
                ol.Append(o.CPoint(k).x, o.CPoint(k).y)
            bd.b.Add(z)


def build(board, routed=True, stitching=True):
    """Remove all copper, draw the pre-routed copper and (if routed) the stored autorouter result, fill. Returns counts."""
    clear_copper(board)
    bd = Board(board)
    draw_prerouted(bd)
    sense_tap_areas(bd)
    nt, nv = draw_routed(bd) if routed else (0, 0)
    ns = stitch(bd) if routed and nt and stitching else 0
    fill(board)
    ni = nties = 0
    lonely = []
    if routed and nt and stitching:
        for _ in range(3):
            k, lonely = island_vias(bd)
            if not k:
                break
            ni += k
            fill(board)
        nties = pad_ties(bd)
        if nties:
            fill(board)
    return dict(zones=len(ZONES), pre_vias=len(VIAS), pre_tracks=sum(len(p) - 1 for *_, p in TRACKS), routed_tracks=nt, routed_vias=nv,
                stitch=ns, island_vias=ni, pad_ties=nties, islands_without_via=lonely)


# ---------------------------------------------------------------------------------------------- autorouter
FR_CMD = os.path.expanduser("~/.local/bin/freerouting-offline")
AUTOROUTE_IGNORE = ["PWR_5A", "PWR_3A", "MOTOR_1A", "RAIL_2A"]   # drawn by script (tables; motor outputs and rails by `preroute`)
AUTOROUTE_PRIORITY = ["SENSE"]     # routed first in every pass, the others may not rip them up
ROUTABLE = (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu)   # (stage 4) In1 and In4 are the ground planes: no tracks


def autoroute(board_file, out, passes=10, threads=3, extra=(), store=True, resume=False):
    """Route the signals with Freerouting in a scratch copy `out` (outside the repository) and store the result in ROUTED_FILE.
    The copy holds the pre-routed copper (locked, so exported as fixed wiring), the In1 ground plane and the power pours as planes,
    but not the outer-layer ground pours (they are filled after routing; the router connects ground pads to In1 by vias).
    The tracks and vias the router adds (everything not locked after the SES import) are written to ROUTED_FILE."""
    import shutil
    import subprocess
    import time
    os.makedirs(out, exist_ok=True)
    base = os.path.splitext(board_file)[0]
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copy(base + ext, os.path.join(out, "ar" + ext))
    shutil.copy(os.path.join(os.path.dirname(board_file), "fp-lib-table"), os.path.join(out, "fp-lib-table"))
    pcb = os.path.join(out, "ar.kicad_pcb")
    pro = os.path.join(out, "ar.kicad_pro")
    d = json.load(open(pro))
    for c in d["net_settings"]["classes"]:
        c["clearance"] = round(c["clearance"] + 0.03, 3)      # a margin for the router only: its clearance model is not KiCad's
    json.dump(d, open(pro, "w"), indent=2)
    b = pcbnew.LoadBoard(pcb)
    clear_copper(b)
    bd = Board(b)
    draw_prerouted(bd)
    if resume:      # continue from the stored routes (drawn unlocked, so the router may rip them up and route them again)
        draw_routed(bd)
    for z in list(b.Zones()):
        if z.GetZoneName() in ("GND pour top", "GND pour bottom"):
            b.RemoveNative(z)
    # (stage 3) keep-outs over the escape bands (the router's copy only): no track and no via of any net on the IC's own layer
    # between a pin and its escape via, so that passing tracks cannot box a pin in (the locked stubs and vias stay, as fixed wiring)
    if os.path.exists(ESCAPE_FILE):
        for lname, x0, y0, x1, y1, _net in json.load(open(ESCAPE_FILE))["keepout"]:
            k = pcbnew.ZONE(b)
            k.SetIsRuleArea(True)
            k.SetDoNotAllowTracks(True)
            k.SetDoNotAllowVias(True)
            k.SetDoNotAllowPads(False)
            k.SetDoNotAllowCopperPour(False)
            k.SetDoNotAllowFootprints(False)
            k.SetLayer(pcbnew.F_Cu if lname == "F.Cu" else pcbnew.B_Cu)
            ol = k.Outline()
            ol.NewOutline()
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                ol.Append(nm(x), nm(y))
            b.Add(k)
    fill(b)
    # the router sees a zone by its outline: give each power zone the outline of its filled copper (holes cut open by
    # Fracture), so that the router's obstacle is the copper KiCad will keep, not the generous outline drawn in the tables
    for z in list(b.Zones()):
        if z.GetIsRuleArea() or z.GetZoneName() in ("GND plane In1", "GND plane In4"):
            continue
        lay = z.GetLayer()
        if not z.HasFilledPolysForLayer(lay):
            continue
        f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(lay))
        f.Fracture()
        ol = z.Outline()
        ol.RemoveAllContours()
        for i in range(f.OutlineCount()):
            o = f.Outline(i)
            ol.NewOutline()
            for k in range(o.PointCount()):
                ol.Append(o.CPoint(k).x, o.CPoint(k).y)
    b.Save(pcb)
    b = pcbnew.LoadBoard(pcb)
    dsn = os.path.join(out, "ar.dsn")
    ses = os.path.join(out, "ar.ses")
    if os.path.exists(ses):
        os.remove(ses)
    pcbnew.ExportSpecctraDSN(b, dsn)
    cmd = [FR_CMD, "-de", dsn + "+" + os.path.join(out, "ar.kicad_pro") + "+" + pcb, "-do", ses,
           f"--router.autorouter.max_passes={passes}", f"--router.max_threads={threads}",
           "--router.optimizer.enabled=false",
           "--router.autorouter.ignore_net_classes=" + ",".join(AUTOROUTE_IGNORE),
           "--router.autorouter.priority_net_classes=" + ",".join(AUTOROUTE_PRIORITY),
           "--router.plane_as_obstacle=true",
           "--router.layers.routable=" + ",".join("true" if L in ROUTABLE else "false" for L in CU_ALL),
           "--router.copper_to_edge_clearance_um=400"] + list(extra)
    t0 = time.time()
    with open(os.path.join(out, "freerouting.out"), "w") as log:
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
    print(f"freerouting exit {r.returncode}, {time.time() - t0:.0f} s; log {os.path.join(out, 'freerouting.out')}")
    if not os.path.exists(ses):
        raise SystemExit("no session file written")
    b = pcbnew.LoadBoard(pcb)
    pre = {(round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3), round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3))
           for t in b.GetTracks() if t.GetClass() != "PCB_VIA" and t.IsLocked()}
    pre_v = {(t.GetNetname(), round(mm(t.GetPosition().x), 3), round(mm(t.GetPosition().y), 3))
             for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.IsLocked()}
    pcbnew.ImportSpecctraSES(b, ses)
    tracks, vias = [], []
    names = NAME_OF_LAYER
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            if (t.GetNetname(), round(mm(t.GetPosition().x), 3), round(mm(t.GetPosition().y), 3)) in pre_v:
                continue
            vias.append([t.GetNetname(), round(mm(t.GetPosition().x), 4), round(mm(t.GetPosition().y), 4),
                         round(mm(t.GetWidth(pcbnew.F_Cu)), 4), round(mm(t.GetDrillValue()), 4)])
        else:
            key = (round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3), round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3))
            if key in pre or (key[2], key[3], key[0], key[1]) in pre:
                continue
            tracks.append([t.GetNetname(), names[t.GetLayer()], round(mm(t.GetWidth()), 4), round(mm(t.GetStart().x), 4),
                           round(mm(t.GetStart().y), 4), round(mm(t.GetEnd().x), 4), round(mm(t.GetEnd().y), 4)])
    tracks.sort()
    vias.sort()
    dest = ROUTED_FILE if store else os.path.join(out, "layout_routed.json")
    with open(dest, "w") as f:
        json.dump({"source": "Freerouting 2.6.0, " + " ".join(c for c in cmd[5:] if c.startswith("--router")),
                   "tracks": tracks, "vias": vias}, f, indent=0)
    print(f"stored {len(tracks)} track segments and {len(vias)} vias in {dest}")


# ---------------------------------------------------------------------------------------------- copper checks
# design current of each class (SPEC.md; layout_main.py NETCLASSES) and its class width
CLASS_CURRENT = {"PWR_5A": 3.0, "PWR_3A": 3.0, "RAIL_2A": 2.0, "MOTOR_1A": 1.0}
CU_THICK_MIL = {pcbnew.F_Cu: 1.378, pcbnew.B_Cu: 1.378, pcbnew.In1_Cu: 0.598, pcbnew.In2_Cu: 0.598,
                pcbnew.In3_Cu: 0.598, pcbnew.In4_Cu: 0.598}   # 1 oz outer, 0.5 oz inner


# the narrowest drawn width of each pour path (from the tables above), the current it carries (SPEC.md) and what it feeds
POUR_PATHS = [
    ("pack in: XT30 -> shunt", "PACK+", pcbnew.B_Cu, 2.4, 3.0, "3 A continuous, 5 A for a second"),
    ("shunt -> ship FET", "BAT", pcbnew.B_Cu, 1.1, 3.0, "beside the shunt's BAT pad, then 3.4 mm"),
    ("ship FET -> charger BAT pins", "CHG_BAT_IC", pcbnew.B_Cu, 1.25, 3.0, "band to pins 22/23, 2 mm elsewhere"),
    ("charger SYS -> top VSYS", "VSYS", pcbnew.B_Cu, 1.8, 3.0, "band under the SYS capacitors, six vias"),
    ("top VSYS to the fuses", "VSYS", pcbnew.F_Cu, 6.0, 3.0, "pour under the XT30's rear half"),
    ("VSYS forward to the 5 V regulator", "VSYS", pcbnew.F_Cu, 3.1, 1.0, "strip under the XT30's right side"),
    ("VSYS front strip to the 3.3 V regulator", "VSYS", pcbnew.In2_Cu, 2.2, 0.3, "In2"),
    ("fan rail", "VFAN", pcbnew.F_Cu, 2.0, 3.0, "track F3 -> J18"),
    ("motor rail right", "VMOT", pcbnew.F_Cu, 4.4, 1.0, "F2 -> C67, U7"),
    ("motor rail west", "VMOT", pcbnew.In4_Cu, 3.1, 2.0, "In4 strip to U5 and U6 (two drivers, 1 A limit each); 3.1 at the turn by U12's corner, "
     "3.75 to 5 elsewhere as drawn; other nets' vias in it leave 2.4 to 3.75 mm of copper across it (see NOTES.md)"),
    ("USB VBUS_RAW", "VBUS_RAW", pcbnew.F_Cu, 1.5, 3.0, "receptacle -> fuse"),
    ("USB VBUS down the right side", "VBUS", pcbnew.In4_Cu, 6.2, 3.0, "In4 under J7 (stage 4; In2 before)"),
    ("USB VBUS along the rear edge", "VBUS", pcbnew.F_Cu, 2.5, 3.0, "top strip behind H2 and under the XT30's plug"),
    ("charger PMID", "CHG_PMID", pcbnew.B_Cu, 1.8, 3.0, "band under the PMID capacitors"),
    ("charger SW2, IC to inductor", "CHG_SW2", pcbnew.In2_Cu, 5.4, 3.0, "In2 pour, 5.4 mm from the IC's edge to the via field"),
    ("charger SW1, IC to inductor", "CHG_SW1", pcbnew.In2_Cu, 5.4, 3.0, "In2 pour, 6.7 mm less PMID's vias along the capacitors, 5.7 mm leg"),
]


# (stage 4) parts under which In4 stays solid ground: the supervisor, the charger with its inductor and power-stage capacitors, and the
# two regulators with their inductors and input and output capacitors
IN4_SOLID = ["sup.u1", "chg.u1", "chg.l1", "chg.csys_hf", "chg.cpmid_hf", "chg.csys1", "chg.cpmid1", "chg.csys2", "chg.cpmid2",
             "chg.cbat1", "chg.cbat2", "chg.cvbus_hf", "chg.creg", "chg.cvbus1", "chg.cbtst1", "chg.cbtst2",
             "aon.u1", "aon.l1", "aon.cin_hf", "aon.cin1", "aon.cout1", "vis5.u1", "vis5.l1", "vis5.cin_hf", "vis5.cin1", "vis5.cout1"]


def ipc2221_rise(current, width_mm, layer):
    """Temperature rise (C) of a track by IPC-2221: I = k * dT^0.44 * A^0.725, A in mil2; k = 0.048 outer, 0.024 inner."""
    k = 0.048 if layer in (pcbnew.F_Cu, pcbnew.B_Cu) else 0.024
    area = width_mm / 0.0254 * CU_THICK_MIL[layer]
    return (current / (k * area ** 0.725)) ** (1 / 0.44)


def check_copper(board, classes):
    """classes: net name -> net class name (layout_main.NETCLASSES). Prints the copper checks; returns a dict of numbers."""
    import numpy as np
    res = {}
    tracks = [t for t in board.GetTracks() if t.GetClass() != "PCB_VIA"]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    on_in1 = [t for t in tracks if t.GetLayer() == pcbnew.In1_Cu]
    on_in4 = [t for t in tracks if t.GetLayer() == pcbnew.In4_Cu]
    print(f"\n7. Copper: {len(tracks)} track segments, {len(vias)} vias, {len(list(board.Zones()))} zones; tracks on In1 (the ground plane): "
          f"{len(on_in1)}; tracks on In4 (the second ground plane): {len(on_in4)}")
    by_layer = {}
    for t in tracks:
        by_layer[board.GetLayerName(t.GetLayer())] = by_layer.get(board.GetLayerName(t.GetLayer()), 0) + 1
    print("   track segments by layer: " + ", ".join(f"{board.GetLayerName(L)} {by_layer.get(board.GetLayerName(L), 0)}" for L in CU_ALL))
    res["tracks_in1"] = len(on_in1)
    res["tracks_in4"] = len(on_in4)
    sizes = {}
    for v in vias:
        k = (round(mm(v.GetWidth(pcbnew.F_Cu)), 2), round(mm(v.GetDrillValue()), 2))
        sizes[k] = sizes.get(k, 0) + 1
    print("   vias by size (pad / drill mm): " + ", ".join(f"{a}/{b}: {n}" for (a, b), n in sorted(sizes.items())))
    res["vias"] = len(vias)
    wmin = min(mm(t.GetWidth()) for t in tracks) if tracks else 0
    print(f"   narrowest track anywhere: {wmin:.3f} mm (board minimum 0.1 mm; JLCPCB 0.09 mm)")
    res["min_track"] = wmin
    # power nets: narrowest track outside the courtyards of the parts it connects, against the class width and current
    court = {}
    for fp in board.GetFootprints():
        for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            c = fp.GetCourtyard(lay)
            if c.OutlineCount():
                court.setdefault(fp.GetReference(), []).append(c)
    widths = {}
    for name, w, *_ in __import__("layout_main").NETCLASSES:
        widths[name] = w
    bd = Board(board)
    tapkeys = {}
    for net, layer, width, pts, why in TAPS:
        xy = [bd.xy(p) for p in pts]
        for a, b_ in zip(xy, xy[1:]):
            tapkeys[(net, round(a[0], 2), round(a[1], 2), round(b_[0], 2), round(b_[1], 2))] = why

    def tap_of(t):
        a, b_ = t.GetStart(), t.GetEnd()
        return tapkeys.get((t.GetNetname(), round(mm(a.x), 2), round(mm(a.y), 2), round(mm(b_.x), 2), round(mm(b_.y), 2)))
    print("   power nets (class width / design current): narrowest track that is not a sense tap, where, and the IPC-2221 rise of that")
    print("   width at the class current (outer layers 1 oz: k = 0.048; inner 0.5 oz: k = 0.024; dT = (I / (k A^0.725))^(1/0.44), A in mil2)")
    rows = []
    for net in sorted({t.GetNetname() for t in tracks if classes.get(t.GetNetname()) in CLASS_CURRENT}):
        cls = classes[net]
        ts = [t for t in tracks if t.GetNetname() == net and not tap_of(t)]
        if not ts:
            print(f"     {net:12s} {cls:9s}: pours only (no track except sense taps)")
            continue
        t = min(ts, key=lambda x: x.GetWidth())
        w = mm(t.GetWidth())
        inside = [r for r, cs in court.items() if any(c.Collide(pcbnew.SEG(t.GetStart(), t.GetEnd())) for c in cs)]
        rise = ipc2221_rise(CLASS_CURRENT[cls], w, t.GetLayer())
        rows.append((net, cls, w, t.GetLayer(), inside))
        where = f"within the courtyard of {', '.join(inside)}" if inside else "outside every courtyard"
        flag = "" if w >= widths[cls] - 1e-6 else ("  (neck at a pin)" if inside else "  (NARROWER THAN THE CLASS)")
        print(f"     {net:12s} {cls:9s} {widths[cls]:.1f} mm / {CLASS_CURRENT[cls]:.0f} A: {w:.2f} mm on {board.GetLayerName(t.GetLayer())}, "
              f"{where}; rise at {CLASS_CURRENT[cls]:.0f} A: {rise:.0f} C{flag}")
    res["power_rows"] = rows
    # (stage 3) necks of the regulator rails: every run of RAIL_2A copper narrower than the class width (escape stub, via, neck),
    # joined through vias, with the pad it starts at; the allowed ones are short necks at an IC's or a small part's pad
    rail_w = {n: widths[c] for n, c in classes.items() if c == "RAIL_2A"}
    thin = [t for t in tracks if t.GetNetname() in rail_w and mm(t.GetWidth()) < rail_w[t.GetNetname()] - 1e-6]
    rvias = [v for v in vias if v.GetNetname() in rail_w]
    parent = list(range(len(thin)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    ends = [((mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))) for t in thin]
    for i in range(len(thin)):
        for j in range(i + 1, len(thin)):
            if thin[i].GetNetname() != thin[j].GetNetname():
                continue
            if any(math.hypot(a[0] - b_[0], a[1] - b_[1]) < 0.06 for a in ends[i] for b_ in ends[j]) or any(
                    v.GetNetname() == thin[i].GetNetname() and
                    min(math.hypot(a[0] - mm(v.GetPosition().x), a[1] - mm(v.GetPosition().y)) for a in ends[i]) < 0.25 and
                    min(math.hypot(a[0] - mm(v.GetPosition().x), a[1] - mm(v.GetPosition().y)) for a in ends[j]) < 0.25 for v in rvias):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(thin)):
        groups.setdefault(find(i), []).append(i)
    pads = [p for p in board.GetPads() if p.GetNetname() in rail_w]
    necks = []
    for g in groups.values():
        ln = sum(mm(thin[i].GetLength()) for i in g)
        at = sorted({p.GetParentFootprint().GetReference() + "." + p.GetNumber() for p in pads for i in g for e in ends[i]
                     if p.GetNetname() == thin[i].GetNetname() and p.HitTest(pcbnew.VECTOR2I(nm(e[0]), nm(e[1])), nm(0.05))})
        necks.append((ln, thin[g[0]].GetNetname(), min(mm(thin[i].GetWidth()) for i in g), ",".join(at) or "(no pad: between vias)"))
    necks.sort(reverse=True)
    res["rail_necks"] = necks
    print(f"   regulator-rail necks (RAIL_2A copper narrower than 0.8 mm: escape stub, via and neck counted as one run): {len(necks)} runs, "
          f"longest {necks[0][0]:.2f} mm; over 1.0 mm: {sum(1 for n in necks if n[0] > 1.0)}" if necks else "   regulator-rail necks: none")
    for ln, net, w, at in necks:
        print(f"     {net:9s} {ln:4.2f} mm at {w:.2f} mm  from {at}{'  (OVER 1 mm)' if ln > 1.0 else ''}")
    taps = [t for t in tracks if tap_of(t)]
    print(f"   sense taps and pin necks of power nets (no load current; KiCad's track-width rule reports those outside the power ICs' courtyards): {len(taps)} segments")
    summ = {}
    for t in taps:
        k = (t.GetNetname(), tap_of(t))
        summ.setdefault(k, []).append(mm(t.GetWidth()))
    for (net, why), ws in sorted(summ.items()):
        print(f"     {net:10s} {len(ws)} x {min(ws):.2f} mm  {why}")
    print("   power pours (the high-current paths): narrowest drawn width of each path, its current and the IPC-2221 rise; the fill can be")
    print("   narrower locally where a via or pad of another net cuts it (the zones' minimum width is 0.2 mm)")
    for name, net, lay, w, cur, what in POUR_PATHS:
        print(f"     {name:34s} {net:9s} {board.GetLayerName(lay):6s} {w:4.1f} mm at {cur:.1f} A: rise {ipc2221_rise(cur, w, lay):3.0f} C  ({what})")
    # (stage 4) the In4 ground plane: one piece, and solid (no power strip) under the supervisor, the charger's power stage and the
    # two regulators (the courtyards of IN4_SOLID)
    fps4 = {fp.GetFieldByName("atopile_address").GetText(): fp for fp in board.GetFootprints() if fp.HasFieldByName("atopile_address")}
    gnd4 = [z for z in board.Zones() if z.GetZoneName() == "GND plane In4"]
    strips4 = [z for z in board.Zones() if not z.GetIsRuleArea() and z.IsOnLayer(pcbnew.In4_Cu) and z.GetNetname() != "GND"]
    if gnd4 and gnd4[0].HasFilledPolysForLayer(pcbnew.In4_Cu):
        g = gnd4[0].GetFilledPolysList(pcbnew.In4_Cu)
        pieces = sorted((pcbnew.SHAPE_POLY_SET(g.Outline(i)).Area() / 1e12 for i in range(g.OutlineCount())), reverse=True)
        print(f"   In4 ground plane: {g.OutlineCount()} piece(s), {g.Area() / 1e12:.0f} mm2 (largest {pieces[0]:.0f} mm2; the others "
              f"{', '.join(f'{a:.2f}' for a in pieces[1:]) or 'none'} mm2: rings round ground vias inside the strips); strips in it: " +
              ", ".join(f"{z.GetZoneName()} ({z.GetNetname()}, {z.GetFilledPolysList(pcbnew.In4_Cu).Area() / 1e12:.0f} mm2)" for z in strips4))
        res["in4_pieces"] = g.OutlineCount()
    bad4 = []
    for a in IN4_SOLID:
        fp = fps4.get(a)
        if fp is None:
            continue
        c = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
        if not c.OutlineCount():
            continue
        for z in strips4:
            inter = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(pcbnew.In4_Cu))
            inter.BooleanIntersection(c)
            if inter.Area() > 0:
                bad4.append(f"{z.GetZoneName()} under {fp.GetReference()} ({a}): {inter.Area() / 1e12:.2f} mm2")
    print(f"   In4 strips under the supervisor, the charger's power stage or the regulators (courtyards): {len(bad4)}" +
          "".join("\n     " + t for t in bad4))
    res["in4_under"] = bad4
    # (stage 6) vias on SMD pads (via in pad): the count, and the list in build/vias_on_pads.txt (README.md: the board is ordered
    # with filled and capped vias). One on a pad of another net would be a short; KiCad's DRC reports that as well.
    vip = vias_on_pads(board)
    vset = {(r[3], r[4], r[5], r[6], r[7]) for r in vip}
    inside = {(r[3], r[4], r[5], r[6], r[7]) for r in vip if r[9]}
    foreign = [r for r in vip if r[2] != r[3]]
    by_size = {}
    for k in vset:
        by_size[(k[3], k[4])] = by_size.get((k[3], k[4]), 0) + 1
    out = os.path.join(HERE, "build", "vias_on_pads.txt")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        for r in vip:
            f.write(f"{r[0] + '.' + r[1]:10s} {r[3]:14s} {r[4]:8.3f} {r[5]:8.3f}  {r[6]:.2f}/{r[7]:.2f}  "
                    f"{'centre in the pad' if r[9] else 'on the edge of the pad'}  {'drawn by the script (locked)' if r[8] else 'routed'}\n")
    print(f"   vias on SMD pads: {len(vset)} vias touch {len(vip)} pads, all of their own net: {len(foreign) == 0}; {len(inside)} have their centre "
          f"in the pad; by size " + ", ".join(f"{a_}/{b_}: {n}" for (a_, b_), n in sorted(by_size.items())) +
          f"; {sum(1 for k in vset if any(r[8] for r in vip if (r[3], r[4], r[5], r[6], r[7]) == k))} drawn by the script and locked "
          "(tables, escapes, pre-routes, ground ties: the drivers' thermal vias among them), the rest routed; list in build/vias_on_pads.txt")
    for r in foreign:
        print(f"     VIA ON A PAD OF ANOTHER NET: {r[3]} at {r[4]:.3f},{r[5]:.3f} on {r[0]}.{r[1]} ({r[2]})")
    res["vias_on_pads"] = len(vset)
    # Kelvin pair: the BAT and PACK+ tracks from the shunt's pads to the filter resistors
    fps = {fp.GetFieldByName("atopile_address").GetText(): fp for fp in board.GetFootprints() if fp.HasFieldByName("atopile_address")}
    rs = fps.get("mon.rs")
    if rs:
        print("   Kelvin pair from the shunt " + rs.GetReference() + ":")
        for net in ("BAT", "PACK+"):
            ts = [t for t in tracks if t.GetNetname() == net and mm(t.GetWidth()) < 0.5 and t.GetLayer() == pcbnew.B_Cu]
            ln = sum(mm(t.GetLength()) for t in ts)
            # does any pour of the same net touch the thin tracks away from the shunt pad?
            touch = 0
            pad = [p for p in rs.Pads() if p.GetNetname() == net][0]
            pb = pad.GetBoundingBox()
            for z in board.Zones():
                if z.GetNetname() != net or z.GetLayer() != pcbnew.B_Cu or not z.HasFilledPolysForLayer(pcbnew.B_Cu):
                    continue
                fpoly = z.GetFilledPolysList(pcbnew.B_Cu)
                for t in ts:
                    a, b = t.GetStart(), t.GetEnd()
                    for k in range(21):
                        x = a.x + (b.x - a.x) * k // 20
                        y = a.y + (b.y - a.y) * k // 20
                        p = pcbnew.VECTOR2I(int(x), int(y))
                        if pb.GetInflated(nm(0.25)).Contains(p):
                            continue
                        if fpoly.Collide(p, int(t.GetWidth() / 2)):
                            touch += 1
            print(f"     {net:6s}: {len(ts)} segments, {ln:.1f} mm, width {min((mm(t.GetWidth()) for t in ts), default=0):.2f} mm; "
                  f"points touching a {net} pour away from the shunt pad: {touch}")
            res["kelvin_" + net] = (ln, touch)
        for net in ("SENSE_P", "SENSE_N"):
            ts = [t for t in tracks if t.GetNetname() == net]
            print(f"     {net}: {len(ts)} segments, {sum(mm(t.GetLength()) for t in ts):.1f} mm (filter resistor to the INA228 and its capacitor)")
    # switch-node copper of the charger (radiating area, 8.4.1 item 2)
    for net in ("CHG_SW1", "CHG_SW2", "AON_SW", "V5_SW"):
        area = 0.0
        for z in board.Zones():
            if z.GetNetname() == net:
                for lay in CU_ALL:
                    if z.IsOnLayer(lay) and z.HasFilledPolysForLayer(lay):
                        area += z.GetFilledPolysList(lay).Area() / 1e12
        area += sum(mm(t.GetLength()) * mm(t.GetWidth()) for t in tracks if t.GetNetname() == net)
        print(f"   switch node {net}: about {area:.0f} mm2 of copper (pours and tracks, pads not counted)")
    return res


def vias_on_pads(board):
    """(stage 6) Vias whose copper touches an SMD pad: [(reference, pad, pad net, via net, x, y, diameter, drill, locked, centre in the
    pad)], one entry per via and pad, sorted. Pads are taken by their bounding boxes."""
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                bb = p.GetBoundingBox()
                pads.append((fp.GetReference(), p.GetNumber(), p.GetNetname(), mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
    out = []
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            continue
        x, y, r = mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)) / 2
        for ref, num, net, x0, y0, x1, y1 in pads:
            if math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) < r - 1e-6:
                out.append((ref, num, net, t.GetNetname(), round(x, 3), round(y, 3), round(2 * r, 2), round(mm(t.GetDrillValue()), 2), t.IsLocked(),
                            x0 <= x <= x1 and y0 <= y <= y1))
    return sorted(out, key=lambda r_: ([int(s_) if s_.isdigit() else s_ for s_ in re.split(r"(\d+)", r_[0])], r_[1], r_[4], r_[5]))


# ---------------------------------------------------------------------------------------------- ground stitching
STITCH_PITCH = 2.5      # mm grid of ground vias joining the outer ground pours to the In1 plane
STITCH_EDGE = 1.0       # mm from the board edge


def stitch(bd):
    """Ground vias on a regular grid wherever a 0.6/0.3 via fits: clear of every pad, track and via (all layers), of the board
    edge, and outside every power pour (so that no power pour is perforated). Deterministic. Returns the number placed."""
    import numpy as np
    obs = Obstacles(bd)
    shr = pcbnew.SHAPE_POLY_SET(bd.edge)
    shr.Deflate(nm(STITCH_EDGE), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
    keep_out = []
    for z in bd.b.Zones():
        if z.GetIsRuleArea() or z.GetNetname() == "GND":
            continue
        o = pcbnew.SHAPE_POLY_SET(z.Outline())
        o.Inflate(nm(0.5), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
        keep_out.append(o)
    bb = bd.edge.BBox()
    x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
    xs = np.arange(x0 + STITCH_EDGE, x1, STITCH_PITCH)
    ys = np.arange(y0 + STITCH_EDGE, y1, STITCH_PITCH)
    gx, gy = np.meshgrid(xs, ys)
    cx, cy = gx.ravel().round(3), gy.ravel().round(3)
    code = bd.net("GND").GetNetCode()
    n = 0
    for chunk in range(0, len(cx), 400):
        sx, sy = cx[chunk:chunk + 400], cy[chunk:chunk + 400]
        okm = obs.ok(sx, sy, 0.6, 0.3, code)
        for i in np.nonzero(okm)[0]:
            x, y = float(sx[i]), float(sy[i])
            p = pcbnew.VECTOR2I(nm(x), nm(y))
            if not shr.Contains(p) or any(k.Contains(p) for k in keep_out):
                continue
            # re-check against the vias placed in this chunk
            if not obs.ok(np.array([x]), np.array([y]), 0.6, 0.3, code)[0]:
                continue
            add_via(bd, "GND", (x, y), 0.6, 0.3)
            obs.place(x, y, 0.6, code, 0.3)
            n += 1
    return n


def island_vias(bd, rad=3.0):
    """After a fill: every island of an outer-layer ground pour that holds a ground pad but no ground via is joined to the In1 plane
    by a via inside the island (0.6/0.3 where it fits, else 0.45/0.2), clear of other nets' copper on every layer; it may pass
    through another net's pour only where that pour is at least 4 mm wide each way. Without it such an island and its pads hang on the pads alone (KiCad keeps islands that touch a pad). Returns the
    number placed; the caller fills again."""
    import numpy as np
    b = bd.b
    obs = Obstacles(bd)
    shr = pcbnew.SHAPE_POLY_SET(bd.edge)
    shr.Deflate(nm(0.3 + 0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
    code = bd.net("GND").GetNetCode()
    vias = [v for v in b.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetCode() == code]
    pads = [p for p in b.GetPads() if p.GetNetCode() == code]
    foreign = []        # other nets' fills, every copper layer
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetCode() == code:
            continue
        for L in CU_ALL:
            if z.IsOnLayer(L):
                foreign.append(z.GetFilledPolysList(L))
    placed = 0
    lonely = []
    # (review fixes, 2026-12-05) the outlines of the ground fills that hold a ground via, per layer: an island whose ground pad is
    # also covered by one of them (two ground zones filled onto the same pad, e.g. the bottom pour's sliver on the charger's pin 27
    # and the PGND strip with its vias) is joined through that pad and needs no via of its own
    with_via = {pcbnew.F_Cu: [], pcbnew.B_Cu: []}
    for z in b.Zones():
        if z.GetNetCode() != code or z.GetIsRuleArea():
            continue
        for L in with_via:
            if not z.IsOnLayer(L):
                continue
            f = z.GetFilledPolysList(L)
            for i in range(f.OutlineCount()):
                o = pcbnew.SHAPE_POLY_SET()
                o.AddOutline(f.Outline(i))
                if any(o.Contains(v.GetPosition()) for v in vias):
                    with_via[L].append((z, o))

    def wide(fp, x, y, half=2.0):
        """The pour covers a 4 x 4 mm square round the point: a via there leaves it more than 3 mm wide (above every class width)."""
        return all(fp.Contains(pcbnew.VECTOR2I(nm(float(x) + dx), nm(float(y) + dy)))
                   for dx in (-half, 0.0, half) for dy in (-half, 0.0, half))

    for z in b.Zones():
        if z.GetNetCode() != code:
            continue
        for L in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not z.IsOnLayer(L):
                continue
            f = z.GetFilledPolysList(L)
            for i in range(f.OutlineCount()):
                isl = pcbnew.SHAPE_POLY_SET()
                isl.AddOutline(f.Outline(i))
                for h in range(f.HoleCount(i)):
                    isl.AddHole(f.Hole(i, h))
                def near(pt, r):
                    return isl.Contains(pt) or isl.SquaredDistance(pt) <= (r + nm(0.01)) ** 2
                if any(near(v.GetPosition(), v.GetWidth(L) // 2) for v in vias):
                    continue
                mine = [p for p in pads if p.IsOnLayer(L) and near(p.GetPosition(), min(p.GetSize(L).x, p.GetSize(L).y) // 2)]
                if not mine:
                    continue        # no pad: a sliver that overlaps another ground pour
                joined = False
                for p in mine:
                    ps = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(ps, L, 0, nm(0.005), pcbnew.ERROR_INSIDE)
                    for z2, o2 in with_via[L]:
                        if z2 is z:
                            continue
                        both = pcbnew.SHAPE_POLY_SET(ps)
                        both.BooleanIntersection(o2)
                        if both.OutlineCount() and both.Area() > 0:
                            joined = True
                            break
                    if joined:
                        break
                if joined:
                    continue
                tx, ty = mm(mine[0].GetPosition().x), mm(mine[0].GetPosition().y)
                k = int(rad / 0.05)
                off = np.arange(-k, k + 1) * 0.05
                ox, oy = np.meshgrid(off, off)
                dist = np.hypot(ox, oy).ravel()
                order = np.argsort(dist, kind="stable")
                cx, cy = (tx + ox.ravel())[order], (ty + oy.ravel())[order]
                keep = dist[order] <= rad
                cx, cy = cx[keep], cy[keep]
                done = False
                for dia, drill in ((0.6, 0.3), (0.45, 0.2)):
                    okm = obs.ok(cx, cy, dia, drill, code)
                    for j in np.nonzero(okm)[0]:
                        p = pcbnew.VECTOR2I(nm(float(cx[j])), nm(float(cy[j])))
                        if not isl.Contains(p) or not shr.Contains(p):
                            continue
                        lim = (nm(dia / 2 + Obstacles.CL)) ** 2
                        if any((fp.Contains(p) or fp.SquaredDistance(p) < lim) and not wide(fp, cx[j], cy[j]) for fp in foreign):
                            continue      # it would cut a power pour where the pour is narrow
                        vias.append(add_via(bd, "GND", (float(cx[j]), float(cy[j])), dia, drill))
                        obs.place(float(cx[j]), float(cy[j]), dia, code, drill)
                        placed += 1
                        done = True
                        break
                    if done:
                        break
                if not done and not any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in mine):
                    lonely.append(f"{b.GetLayerName(L)} at {tx:.2f},{ty:.2f} "
                                  f"({' '.join(p.GetParentFootprint().GetReference() + '.' + p.GetNumber() for p in mine)})")
    return placed, lonely


TIE_W = 0.4     # mm, ground ties from through-hole pads


def pad_ties(bd, rad=2.5):
    """Every through-hole ground pad gets, on each outer layer, a short straight 0.4 mm track to the nearest ground via within
    `rad` that it reaches clear of other nets' copper (failing that, to a new 0.45/0.2 ground via put on the nearest free spot). Routed tracks that pass close to such a pad can cut its thermal spokes into
    the outer pours (KiCad's DRC then reports a starved thermal); the tie is a real connection besides the spokes, and KiCad counts
    it as one. Returns the number of ties drawn."""
    import numpy as np
    b = bd.b
    code = bd.net("GND").GetNetCode()
    vias = [(mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetWidth(pcbnew.F_Cu)))
            for v in b.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetCode() == code]
    n = 0
    obs = Obstacles(bd)
    shr = pcbnew.SHAPE_POLY_SET(bd.edge)
    shr.Deflate(nm(0.3 + 0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
    every = []        # other nets' fills, every copper layer (a new via must not cut a power pour)
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetNetCode() != code:
            for L2 in CU_ALL:
                if z.IsOnLayer(L2):
                    every.append(z.GetFilledPolysList(L2))

    def new_spots(px, py, pr):
        k = int(rad / 0.05)
        off = np.arange(-k, k + 1) * 0.05
        ox, oy = np.meshgrid(off, off)
        dist = np.hypot(ox, oy).ravel()
        order = np.argsort(dist, kind="stable")
        cx, cy, dd = (px + ox.ravel())[order], (py + oy.ravel())[order], dist[order]
        keep = (dd <= rad) & (dd >= pr + 0.3)
        cx, cy, dd = cx[keep], cy[keep], dd[keep]
        okm = obs.ok(cx, cy, 0.45, 0.2, code)
        out = []
        for j in np.nonzero(okm)[0]:
            p = pcbnew.VECTOR2I(nm(float(cx[j])), nm(float(cy[j])))
            if not shr.Contains(p):
                continue
            lim = (nm(0.225 + Obstacles.CL)) ** 2
            if any(fp.Contains(p) or fp.SquaredDistance(p) < lim for fp in every):
                continue
            out.append((float(dd[j]), float(cx[j]), float(cy[j]), 0.225, True))
            if len(out) >= 60:
                break
        return out

    for L in (pcbnew.F_Cu, pcbnew.B_Cu):
        # other nets' copper on this layer: pads (boxes), tracks, vias
        boxes, segs, circ = [], [], []
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetCode() != code and p.IsOnLayer(L):
                    bb = p.GetBoundingBox()
                    boxes.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
        for tr in b.GetTracks():
            if tr.GetNetCode() == code:
                continue
            if tr.GetClass() == "PCB_VIA":
                circ.append((mm(tr.GetPosition().x), mm(tr.GetPosition().y), mm(tr.GetWidth(pcbnew.F_Cu)) / 2))
            elif tr.GetLayer() == L:
                segs.append((mm(tr.GetStart().x), mm(tr.GetStart().y), mm(tr.GetEnd().x), mm(tr.GetEnd().y), mm(tr.GetWidth()) / 2))
        fills = [z.GetFilledPolysList(L) for z in b.Zones()
                 if not z.GetIsRuleArea() and z.GetNetCode() != code and z.IsOnLayer(L)]
        gap = TIE_W / 2 + 0.2 + 0.01
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetCode() != code or p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH or not p.IsOnLayer(L):
                    continue
                px, py = mm(p.GetPosition().x), mm(p.GetPosition().y)
                pr = min(mm(p.GetSize(L).x), mm(p.GetSize(L).y)) / 2
                cands = sorted(((math.hypot(vx - px, vy - py), vx, vy, vr, False) for vx, vy, vr in vias), key=lambda c: c[0])
                cands = [c for c in cands if c[0] <= rad + pr]
                tried_new = False
                k = 0
                while True:
                    if k >= len(cands):
                        if tried_new:
                            break
                        tried_new = True
                        cands += new_spots(px, py, pr)
                        if k >= len(cands):
                            break
                    dist, vx, vy, vr, is_new = cands[k]
                    k += 1
                    if dist < pr + vr:
                        continue            # the via touches the pad already
                    ts = np.linspace(0, 1, max(4, int(dist / 0.05)))
                    xs, ys = px + (vx - px) * ts, py + (vy - py) * ts
                    good = True
                    for x0, y0, x1, y1 in boxes:
                        dx = np.maximum(np.maximum(x0 - xs, 0), xs - x1)
                        dy = np.maximum(np.maximum(y0 - ys, 0), ys - y1)
                        if (np.hypot(dx, dy) < gap).any():
                            good = False
                            break
                    if good:
                        for x0, y0, x1, y1, w2 in segs:
                            vx_, vy_ = x1 - x0, y1 - y0
                            ln2 = vx_ * vx_ + vy_ * vy_
                            tt = np.clip(((xs - x0) * vx_ + (ys - y0) * vy_) / ln2, 0, 1) if ln2 > 0 else np.zeros(xs.shape)
                            if (np.hypot(xs - x0 - tt * vx_, ys - y0 - tt * vy_) < gap + w2).any():
                                good = False
                                break
                    if good:
                        for cx, cy, cr in circ:
                            if (np.hypot(xs - cx, ys - cy) < gap + cr).any():
                                good = False
                                break
                    if good:
                        for fp in fills:
                            lim = nm(gap) ** 2
                            if any(fp.Contains(pcbnew.VECTOR2I(nm(float(x)), nm(float(y)))) or
                                   fp.SquaredDistance(pcbnew.VECTOR2I(nm(float(x)), nm(float(y)))) < lim for x, y in zip(xs, ys)):
                                good = False
                                break
                    if good:
                        if is_new:
                            add_via(bd, "GND", (vx, vy), 0.45, 0.2)
                            obs.place(vx, vy, 0.45, code, 0.2)
                            vias.append((vx, vy, 0.45))
                        add_track(bd, "GND", L, TIE_W, (px, py), (vx, vy))
                        n += 1
                        break
    return n

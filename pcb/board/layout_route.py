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


LAYERS = {"F": pcbnew.F_Cu, "In1": pcbnew.In1_Cu, "In2": pcbnew.In2_Cu, "B": pcbnew.B_Cu}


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


def zone(name, net, layer, prio, shapes, kind="power", clearance=None, min_w=0.2):
    ZONES.append(dict(name=name, net=net, layer=layer, prio=prio, shapes=shapes, kind=kind, clearance=clearance, min_w=min_w))


def via(net, pt, dia=0.6, drill=0.3):
    VIAS.append((net, pt, dia, drill))


VIA_REQ = []   # (net, target point, how many, search radius, diameter, drill): placed at build time on free spots near the target


def vias_near(net, target, n=1, r=2.5, dia=0.6, drill=0.3, in_pad=None):
    """n vias of `net` on the free spots nearest `target` (no pad, track, via or hole of another net within the clearance, no pad
    of its own net under it, inside the board by the edge rule). Resolved in table order, each placed via an obstacle for the next."""
    VIA_REQ.append((net, target, n, r, dia, drill, in_pad))


TAPS = []      # (net, layer, width, [points], why): thin copper of a power net that carries no load current (sense taps)


def track(net, layer, width, *pts, tap=None):
    """A track through the points. tap: why a power-class track may be narrower than its class (a sense tap, a test pad, an
    IC pin's neck); such tracks are listed apart by the check, and KiCad's DRC still reports the ones its rules catch."""
    TRACKS.append((net, layer, width, list(pts)))
    if tap:
        TAPS.append((net, layer, width, list(pts), tap))


# ---- planes and pours (the board's whole area)
zone("GND plane In1", "GND", "In1", 0, [("board",)], kind="plane")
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
    rect(167.6, 106.75, 175.9, 108.55), rect(167.5, 102.55, 170.0, 104.9)])
zone("charger PMID", "CHG_PMID", "B", 20, [
    padarea(U2, 29, 0.0), rect(167.2, 109.75, 168.2, 110.05),
    padarea("chg.cpmid_hf", 1, 0.3), padarea("chg.cpmid1", 1, 0.4), padarea("chg.cpmid2", 1, 0.4),
    rect(167.6, 109.45, 175.9, 111.25), rect(167.6, 109.45, 168.4, 112.7)])
zone("PMID third capacitor (top)", "CHG_PMID", "F", 20, [padarea("chg.cpmid3", 1, 0.3), rect(169.3, 110.35, 176.3, 111.25)])
vias_near("CHG_PMID", (175.4, 111.0), 2, 1.5)
zone("charger BAT_IC", "CHG_BAT_IC", "B", 20, [
    rect(163.95, 100.75, 165.95, 103.45), rect(159.4, 102.05, 164.3, 103.45), padarea("chg.cbat2", 1, 0.35),
    padarea("chg.cbat1", 1, 0.35), rect(165.5, 103.45, 166.75, 107.42)])
# SDRV (the ship FET's gate): from the IC's corner pin 24 out to a via, along In2, and up beside the FET's gate pad
via("CHG_SDRV", (167.6, 106.35), 0.45, 0.2)
track("CHG_SDRV", "B", 0.2, P(U2, 24, 0.5, 0.54), (167.6, 106.35))
track("CHG_SDRV", "In2", 0.25, (167.6, 106.35), (166.9, 105.65), (166.9, 102.05), (163.05, 102.05), (162.55, 101.55))
via("CHG_SDRV", (162.55, 101.55), 0.45, 0.2)
track("CHG_SDRV", "B", 0.25, (162.55, 101.55), P("chg.q1", 4))
# SW1 and SW2: vias under the IC (8.4.1 item 2, Figure 8-21), along In2 to vias beside the inductor's pads. Through vias must
# miss the top-side pads above (XF2's two pads), so the SW2 vias stand between them, left of the inductor's SW2 pad.
for net, pin, y in (("CHG_SW2", 26, 108.55), ("CHG_SW1", 28, 109.45)):
    track(net, "B", 0.2, P(U2, pin, -0.5, 0.0), (165.6, y), tap="neck at the QFN pin, to its via under the IC")
    via(net, (165.6, y), 0.45, 0.2)
via("CHG_SW2", (164.85, 108.3), 0.45, 0.2)
via("CHG_SW1", (164.85, 109.7), 0.45, 0.2)
track("CHG_SW2", "B", 0.3, (165.6, 108.55), (164.85, 108.3), tap="between vias under the IC")
track("CHG_SW1", "B", 0.3, (165.6, 109.45), (164.85, 109.7), tap="between vias under the IC")
track("CHG_SW2", "In2", 0.4, (164.85, 108.3), (165.6, 108.55), (167.3, 107.9), tap="under the IC, between its vias")
track("CHG_SW1", "In2", 0.4, (164.85, 109.7), (165.6, 109.45), (167.3, 110.1), tap="under the IC, between its vias")
track("CHG_SW2", "In2", 2.0, (167.3, 107.9), (171.6, 107.9), (171.6, 102.2), (172.35, 101.75))
track("CHG_SW1", "In2", 2.0, (167.3, 110.25), (173.4, 110.25), (177.2, 106.3), (179.0, 104.4), (181.0, 103.4))
for xy in ((172.85, 101.35), (172.85, 102.15), (171.85, 101.75), (171.85, 100.95)):
    via("CHG_SW2", xy, 0.6, 0.3)
zone("charger SW2 at L2", "CHG_SW2", "B", 25, [padarea("chg.l1", 2, 0.05), rect(171.45, 100.55, 173.6, 102.6)])
zone("charger SW2 at L2 (In2)", "CHG_SW2", "In2", 25, [rect(171.45, 100.55, 173.3, 102.6)])
for x in (179.4, 180.2, 181.0):
    via("CHG_SW1", (x, 103.35), 0.6, 0.3)
zone("charger SW1 at L2", "CHG_SW1", "B", 25, [padarea("chg.l1", 1, 0.05), rect(179.0, 102.5, 181.4, 103.75)])
# the bootstrap capacitors' switch-node pads (BTST caps may be on either side with vias, 8.4.1 item 2): the switch-node pad of
# each sits on the outside, so the class-width (1.5 mm) track ends on its outer half
via("CHG_SW1", P("chg.cbtst1", 2, 1.55, 0.0), 0.6, 0.3)
track("CHG_SW1", "B", 1.5, P("chg.cbtst1", 2, 1.55, 0.0), P("chg.cbtst1", 2, 0.5, 0.0))
track("CHG_SW1", "In2", 1.5, (164.85, 109.7), P("chg.cbtst1", 2, 1.55, -1.6))
track("CHG_SW1", "In2", 1.5, P("chg.cbtst1", 2, 1.55, -1.6), P("chg.cbtst1", 2, 1.55, 0.0))
via("CHG_SW2", P("chg.cbtst2", 2, 0.3, 1.12), 0.6, 0.3)
track("CHG_SW2", "B", 1.5, P("chg.cbtst2", 2, 0.3, 1.12), P("chg.cbtst2", 2, 0.0, 0.5))
track("CHG_SW2", "In2", 0.5, (164.85, 108.3), (163.4, 108.3), P("chg.cbtst2", 2, 0.3, 1.12), tap="bootstrap-capacitor link under the IC")
# CHG_INT (pin 21) has no way out on B.Cu: BAT_IC's band to pins 22/23 is on its right, PROG on its left, the BAT_IC pour above.
# It leaves inward, under the package, to a via between the pin rows (0.45/0.2, tented); the bootstrap link above is 0.5 mm (was
# 0.8) so that the via clears it on In2. The rest is routed from the via.
track("CHG_INT", "B", 0.15, P(U2, 21, 0.0, 0.2), P(U2, 21, 0.0, 0.7))
via("CHG_INT", P(U2, 21, 0.0, 0.7), 0.45, 0.2)
# VSYS from the bottom SYS pour up to the top VSYS pour (and In2): six vias above the first SYS capacitor, clear of the XT30 peg
vias_near("VSYS", (168.6, 103.5), 6, 1.6)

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

# ---- system rail VSYS: bottom SYS pour at the charger -> vias -> top VSYS pour (under the XT30's rear half, to the two fuse
# holders and the top SYS capacitors) -> a strip forward under the XT30's right side to the 5 V regulator -> In2 strip along the
# front to the 3.3 V regulator (each regulator's input pins on the top layer, TPS62933 data sheet 12.1)
zone("VSYS top", "VSYS", "F", 20, [rect(150.8, 100.5, 177.6, 107.0), rect(168.6, 107.0, 171.2, 110.3), rect(175.1, 107.0, 176.9, 108.5),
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
# second-stage SYS capacitors and the divider of the VSYS reading, underneath beside the fan fuse holder
vias_near("VSYS", P("chg.csys5", 1, 0.4, -1.45), 2, 2.5)
zone("VSYS csys5 (bottom)", "VSYS", "B", 20, [padarea("chg.csys5", 1, 0.3), rect(152.2, 103.3, 155.9, 107.3),
                                              padarea("r_vs_t", 1, 0.25)])

# ---- fan rail VFAN: fuse holder XF3 (pad 2) -> J18 pin 1 on top, 2 mm; its 10 uF underneath by a via
track("VFAN", "F", 2.0, P("vf.f1", 2, 0.0, 1.0), P("vf.f1", 2, 0.0, 6.3), P("vf.j_fanpwr", 1, -0.6, 0.0))
via("VFAN", P("vf.cvf", 1, 0.0, -1.3), 0.6, 0.3)
track("VFAN", "B", 2.0, P("vf.cvf", 1, 0.0, -1.3), P("vf.cvf", 1, 0.0, -0.2))

# ---- motor rail VMOT: XF2 pad 2 -> top pour to the right driver's bulk capacitor C67 -> vias -> the right driver (U7, underneath);
# In2 strip west along the front of the charger and under the supervisor to the brush driver (U5) and the left driver (U6)
zone("VMOT right top", "VMOT", "F", 20, [rect(172.3, 95.65, 181.2, 100.8), rect(181.0, 100.6, 188.6, 102.4)])
vias_near("VMOT", (187.4, 101.6), 2, 1.0)
zone("VMOT U7 (bottom)", "VMOT", "B", 20, [rect(186.3, 100.75, 190.0, 103.6), padarea("mot.ch_r.cvm1", 1, 0.3),
                                         rect(186.4, 103.6, 187.7, 105.8), padarea("mot.ch_r.u", 5, 0.0)])
zone("VMOT In2", "VMOT", "In2", 18, [rect(106.5, 95.7, 183.0, 98.6), rect(176.0, 95.7, 183.0, 101.9),
                                     rect(120.0, 98.6, 131.0, 105.6), rect(106.5, 98.6, 113.5, 109.6)])
vias_near("VMOT", (177.8, 96.6), 4, 2.0)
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

# ---- charge input: USB-C VBUS_RAW -> fuse XF1 (top); VBUS: fuse -> TVS D1 (bottom, under it) -> In2 down the right side -> top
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
                                          band(_j1("A9", 4.0), (189.6, 94.2), 1.5), padarea("chg_in.f1", 1, 0.3)])
track("CC1", "F", 0.2, P("chg_in.j1", "A5"), _j1("A5", 1.0))
via("CC1", _j1("A5", 1.0), 0.45, 0.2)
track("CC1", "B", 0.2, _j1("A5", 1.0), P("chg_in.desd", 1))
track("CC1", "B", 0.2, _j1("A5", 1.0), P("chg_in.rcc1", 1))
track("CC1", "B", 0.2, P("chg_in.desd", 1), P("chg_in.rsns1", 1))
track("CC2", "F", 0.2, P("chg_in.j1", "B5"), _j1("B5", 0.6), _j1("B5", 2.0, 0.7))
via("CC2", _j1("B5", 2.0, 0.7), 0.45, 0.2)
track("CC2", "B", 0.2, _j1("B5", 2.0, 0.7), P("chg_in.desd", 2))
track("CC2", "B", 0.2, _j1("B5", 2.0, 0.7), P("chg_in.rcc2", 1))
zone("VBUS top at the fuse", "VBUS", "F", 20, [padarea("chg_in.f1", 2, 0.3), rect(188.9, 103.8, 192.4, 105.0)])
vias_near("VBUS", (190.6, 104.4), 4, 1.5)
zone("VBUS at TVS (bottom)", "VBUS", "B", 20, [rect(190.5, 99.9, 191.35, 105.0), rect(188.9, 103.8, 192.4, 105.0),
                                             padarea("chg.cvbus2", 1, 0.3), padarea("chg.rsnub", 1, 0.3),
                                             rect(190.5, 97.9, 192.8, 99.95)])
zone("VBUS In2 right", "VBUS", "In2", 20, [rect(186.4, 103.6, 192.6, 116.3)])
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
    z.SetAssignedPriority(spec["prio"])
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


def draw_prerouted(bd):
    """Zones, power vias and power tracks of the tables above (the tracks and vias locked)."""
    for spec in ZONES:
        add_zone(bd, spec)
    for net, pt, dia, drill in VIAS:
        add_via(bd, net, pt, dia, drill)
    for net, layer, width, pts in TRACKS:
        for a, b_ in zip(pts, pts[1:]):
            add_track(bd, net, layer, width, a, b_)
    if os.path.exists(PREROUTED_FILE):
        d = json.load(open(PREROUTED_FILE))
        lay = {"F.Cu": pcbnew.F_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}
        for net, layer, w, x0, y0, x1, y1 in d["tracks"]:
            add_track(bd, net, lay[layer], w, (x0, y0), (x1, y1))
        for net, x, y, dia, drill in d["vias"]:
            add_via(bd, net, (x, y), dia, drill)
    return resolve_via_requests(bd)


def draw_routed(bd, path=None):
    """The autorouter's tracks and vias, from the stored table (not locked)."""
    path = path or ROUTED_FILE
    if not os.path.exists(path):
        return 0, 0
    d = json.load(open(path))
    lay = {"F.Cu": pcbnew.F_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu, "B.Cu": pcbnew.B_Cu}
    for net, layer, w, x0, y0, x1, y1 in d["tracks"]:
        add_track(bd, net, lay[layer], w, (x0, y0), (x1, y1), locked=False)
    for net, x, y, dia, drill in d["vias"]:
        add_via(bd, net, (x, y), dia, drill, locked=False)
    return len(d["tracks"]), len(d["vias"])


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def build(board, routed=True, stitching=True):
    """Remove all copper, draw the pre-routed copper and (if routed) the stored autorouter result, fill. Returns counts."""
    clear_copper(board)
    bd = Board(board)
    draw_prerouted(bd)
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
AUTOROUTE_IGNORE = ["PWR_5A", "PWR_3A", "MOTOR_1A"]   # drawn by script (above, and the motor outputs by `preroute`)
AUTOROUTE_PRIORITY = ["SENSE"]     # routed first in every pass, the others may not rip them up


def autoroute(board_file, out, passes=20, threads=3, extra=(), store=True, resume=False):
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
    fill(b)
    # the router sees a zone by its outline: give each power zone the outline of its filled copper (holes cut open by
    # Fracture), so that the router's obstacle is the copper KiCad will keep, not the generous outline drawn in the tables
    for z in list(b.Zones()):
        if z.GetIsRuleArea() or z.GetZoneName() == "GND plane In1":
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
           "--router.layers.routable=true,false,true,true",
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
    names = {pcbnew.F_Cu: "F.Cu", pcbnew.In1_Cu: "In1.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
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
CU_THICK_MIL = {pcbnew.F_Cu: 1.378, pcbnew.B_Cu: 1.378, pcbnew.In1_Cu: 0.598, pcbnew.In2_Cu: 0.598}   # 1 oz outer, 0.5 oz inner


# the narrowest drawn width of each pour path (from the tables above), the current it carries (SPEC.md) and what it feeds
POUR_PATHS = [
    ("pack in: XT30 -> shunt", "PACK+", pcbnew.B_Cu, 2.4, 3.0, "3 A continuous, 5 A for a second"),
    ("shunt -> ship FET", "BAT", pcbnew.B_Cu, 1.1, 3.0, "beside the shunt's BAT pad, then 3.4 mm"),
    ("ship FET -> charger BAT pins", "CHG_BAT_IC", pcbnew.B_Cu, 1.25, 3.0, "band to pins 22/23, 2 mm elsewhere"),
    ("charger SYS -> top VSYS", "VSYS", pcbnew.B_Cu, 1.8, 3.0, "band under the SYS capacitors, six vias"),
    ("top VSYS to the fuses", "VSYS", pcbnew.F_Cu, 6.0, 3.0, "pour under the XT30's rear half"),
    ("VSYS forward to the 5 V regulator", "VSYS", pcbnew.F_Cu, 3.1, 1.0, "strip under the XT30's right side"),
    ("VSYS front strip to the 3.3 V regulator", "VSYS", pcbnew.In2_Cu, 2.2, 0.3, "In2"),
    ("fan rail", "VFAN", pcbnew.F_Cu, 2.0, 3.0, "track XF3 -> J18"),
    ("motor rail right", "VMOT", pcbnew.F_Cu, 4.4, 1.0, "XF2 -> C67, U7"),
    ("motor rail west", "VMOT", pcbnew.In2_Cu, 2.9, 2.0, "In2 strip to U5 and U6 (two drivers, 1 A limit each)"),
    ("USB VBUS_RAW", "VBUS_RAW", pcbnew.F_Cu, 1.5, 3.0, "receptacle -> fuse"),
    ("USB VBUS down the right side", "VBUS", pcbnew.In2_Cu, 6.2, 3.0, "In2 under J7"),
    ("USB VBUS along the rear edge", "VBUS", pcbnew.F_Cu, 2.5, 3.0, "top strip behind H2 and under the XT30's plug"),
    ("charger PMID", "CHG_PMID", pcbnew.B_Cu, 1.8, 3.0, "band under the PMID capacitors"),
    ("charger switch nodes", "CHG_SW1", pcbnew.In2_Cu, 2.0, 3.0, "In2 tracks to the inductor, 10 to 15 mm"),
    ("charger switch nodes at 1.5 A input", "CHG_SW1", pcbnew.In2_Cu, 2.0, 1.5, "the same at half the input current"),
]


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
    print(f"\n7. Copper: {len(tracks)} track segments, {len(vias)} vias, {len(list(board.Zones()))} zones; tracks on In1 (the ground plane): {len(on_in1)}")
    res["tracks_in1"] = len(on_in1)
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
                for lay in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
                    if z.IsOnLayer(lay) and z.HasFilledPolysForLayer(lay):
                        area += z.GetFilledPolysList(lay).Area() / 1e12
        area += sum(mm(t.GetLength()) * mm(t.GetWidth()) for t in tracks if t.GetNetname() == net)
        print(f"   switch node {net}: about {area:.0f} mm2 of copper (pours and tracks, pads not counted)")
    return res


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
        for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            if z.IsOnLayer(L):
                foreign.append(z.GetFilledPolysList(L))
    placed = 0
    lonely = []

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
            for L2 in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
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

"""Shared placement engine of the three boards of the split (pcb/SPLIT.md): POWER, DRIVES, CONTROL.

Imported by pcb/power/layout_power.py, pcb/drives/layout_drives.py and pcb/control/layout_control.py, which hold each board's tables.
The boards are script-owned in the way of pcb/camera/layout_camera.py: a build (`ato build`) adds and names the footprints, the
layout script then sets the outline, the holes, the fiducials and every part's side, place and rotation, writes the design rules,
checks the result and draws the pictures. Nothing here routes: this is the placement stage.

Coordinates: board-local millimetres, x along the long side (left to right as KiCad shows the top), y along the short side,
y = 0 at the FRONT edge (the cable headers' edge), y = H at the REAR edge. Each board has its own rectangular outline W x H (the
board table's "size"); the boards are ordered panelised by PCBWay ("Panel by PCBWay", pcb/PCBWAY.md on main), so the outline is
no longer held at the 100 x 50 mm minimum for assembly without a panel. The outline's top-left corner is at KiCad (X0, Y0) =
(100, 100). Rotations are KiCad's (degrees, counter-clockwise as seen from the top). All parts are on the top side.

How a part gets its place:
  1. FIXED (per board): connectors, ICs, inductors, fuses, large capacitors: (address -> x, y, rotation of the footprint origin).
  2. Every other part is placed by a deterministic greedy search (`auto_place`), in the order the board script gives: the target
     point is the nearest already-placed pad on each of its nets (ground and plane nets left out, or an explicit anchor part), the
     search walks outward from it on a 0.25 mm grid over the four rotations and keeps the place with the shortest connections that
     keeps GAP between courtyards, stays EDGE from the outline, clears the mounting holes and any keep-out of the board's table.
  Running the script twice gives the same board. (Before 2026-12-06 the POWER script alternated between two results: each footprint's
  box and pad offsets were read back from the board file the previous run had written, after KiCad had turned the part back to 0
  degrees, and carried float noise of about 1e-14 mm that depended on the part's previous place and rotation; equal-cost ties in the
  search then broke differently. The offsets are now rounded to 0.1 um when read, and the costs compared rounded.)

Checks (`check`): footprints inside the outline and EDGE from it (exceptions listed per board: the cable connectors and the USB-C
receptacle, whose mating faces are at an edge), no two courtyards overlapping, holes and fiducials clear, part-side fill, ratsnest
length (minimum spanning tree per net), ratsnest crossings, a RUDY routing-demand map against the routing supply of the board's signal
layers, the tallest parts, and KiCad's DRC (all but "unconnected items", since nothing is routed).

Cable version (pcb/SPLIT.md): the boards are no longer stacked. The cable connectors are right-angle headers in each board's FIXED
table with their mating face FACE_IN inside the FRONT edge (y = 0), so that the plug and its cable lie beyond the edge.
"""
import collections
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pcbnew

X0, Y0 = 100.0, 100.0              # KiCad position of the outline's top-left corner
# Edge margins (pcb/PCBWAY.md on main, "Panels"): PCBWay's layout guide asks for a component body at least 0.5 mm from the board edge,
# 0.5 to 1.0 mm from a V-cut, a pad 0.3 mm from a V-cut and a track 0.5 mm from the edge; panelised boards get break-away rails from
# PCBWay, which also meets their rule of rails where copper comes within 3.5 mm of an edge. So: courtyards 1.0 mm from the outline
# (bodies then 1.0 mm or more, the upper end of the V-cut range), copper 0.5 mm.
EDGE = 1.0                         # parts (courtyards) at least 1.0 mm from the outline
GAP = 0.3                          # courtyard to courtyard for the automatic placement (fixed parts are checked for overlap only)
# M3 mounting holes: centres 4 mm in from both edges at three corners, the fourth (rear right) 10 mm in from the right edge, so that a
# board turned by 180 degrees does not fit its mounting bosses. A board table may give its own ("holes").
HOLE_IN, HOLE_KEY_IN = 4.0, 10.0
HOLE_COPPER_R = 3.5                # no copper within 3.5 mm of a hole centre (rule area on every copper layer)
HOLE_PART_R = 4.0                  # no courtyard within 4.0 mm (M3 standoff, 5.5 mm across flats: 3.2 mm to its corners, plus margin)
FID_CLEAR_R = 2.0                  # no other part within 2 mm of a fiducial centre (the 2 mm mask opening plus 1 mm)
FID_EDGE = 5.5                     # fiducial centre at least 5.5 mm from every edge: the dot's edge 5 mm in (PCBWay design page)


def default_holes(w, h):
    return {"h1": (HOLE_IN, HOLE_IN), "h2": (w - HOLE_IN, HOLE_IN), "h3": (HOLE_IN, h - HOLE_IN), "h4": (w - HOLE_KEY_IN, h - HOLE_IN)}


# Cable connectors (pcb/SPLIT.md, "Cable joins"): right-angle through-hole headers at a board edge. FACE_IN: their mating face (the
# F.Fab outline's front line) this far inside the edge: 1.0 mm, the upper end of PCBWay's 0.5 to 1.0 mm from a component to a V-cut
# (until 2026-12-06 it was 0.5 mm, PCBWay's least body-to-edge distance, which leaves nothing for a panel's V-cut). Their courtyards
# reach 0.40 to 0.53 mm beyond the face (line width included), so they stay 0.45 mm or more from the edge (the board tables' edge_ok).
FACE_IN = 1.0
HEADER_EDGE = 0.45                 # edge_ok for the cable headers' courtyards (their bodies: FACE_IN)
IDC_FACE = 13.33                   # IDC-Header_2xNN_P2.54mm_Horizontal: F.Fab front line 13.33 mm from pin 1 (footprint +x)
IDC200_FACE = 9.0                  # XDJN200-2-10-W_2x10_P2.00mm_Horizontal (seam C): mating face 9.00 mm from pin 1 (footprint +x)
MICROFIT_FACE = 9.07               # Molex_Micro-Fit_3.0_43045-0400 Horizontal: F.Fab front line 9.07 mm from pin 1 (footprint -y)


def idc_front(pin1_x, face=IDC_FACE):
    """Fixed-table entry (x, y, rotation) of a right-angle box header at the front edge, pin 1 at board x = pin1_x. Rotation 90 turns
    the footprint's +x (toward the mating face) to the front (-y); the odd pins then run toward +x, each even pin one row pitch in front
    of its odd pin. face: the mating face's distance from pin 1 (IDC_FACE for the 2.54 mm headers, IDC200_FACE for seam C's 2.00 mm)."""
    return (pin1_x, FACE_IN + face, 90)


def microfit_front(pin1_x):
    """Fixed-table entry of the right-angle Micro-Fit header at the front edge (rotation 0: its mating face is the footprint's -y).
    Pins 1, 2 in the row nearer the face, pins 3, 4 3.0 mm behind them."""
    return (pin1_x, FACE_IN + MICROFIT_FACE, 0)


# PCBWay standard process, 1 oz copper (pcb/PCBWAY.md): track 0.127 mm, clearance 0.152 mm, via 0.60 / 0.30 mm (ring 0.15 mm)
RULES = {
    "min_clearance": 0.152,
    "min_track_width": 0.127,
    "min_via_diameter": 0.6,
    "min_through_hole_diameter": 0.3,
    "min_via_annular_width": 0.15,
    "min_copper_edge_clearance": 0.5,      # PCBWay layout guide: track to board edge 0.5 mm
    "min_hole_clearance": 0.25,
    "min_hole_to_hole": 0.5,
    "min_silk_clearance": 0.0,
    "min_text_height": 0.8,
    "min_text_thickness": 0.15,
    "solder_mask_to_copper_clearance": 0.0,
}
NETCLASSES = [
    # name, clearance, track width, via diameter, via drill
    ("Default", 0.152, 0.127, 0.6, 0.3),
    ("Power", 0.2, 0.5, 0.8, 0.4),
]
# Stackup written into the board file after every save (pcbnew's Python API cannot edit it). PCBWay's 4-layer 1.6 mm table, 1 oz outer
# and 35 um inner copper: dielectric 1-2 and 3-4 0.11 mm, Er 4.29; centre dielectric 2-3 1.13 mm, Er 3.96
# (https://www.pcbway.com/blog/Engineering_Technical/stackup___pcbway.html, labelled "Old version 2019", read 2026-12-08).
# NOT stated there: prepreg type, loss tangent, a separate core thickness. PCBWay's other page
# (https://www.pcbway.com/multi-layer-laminated-structure.html) lists many different 4-layer builds; which one is built is not fixed
# until the order. See pcb/PCBWAY.md, "Stackup". Material names and loss tangent are therefore left out.
STACKUP_4L = """(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01) (material "Solder mask") (epsilon_r 3.8) (loss_tangent 0))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.11) (epsilon_r 4.29))
			(layer "In1.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 2" (type "core") (thickness 1.13) (epsilon_r 3.96))
			(layer "In2.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 3" (type "prepreg") (thickness 0.11) (epsilon_r 4.29))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01) (material "Solder mask") (epsilon_r 3.8) (loss_tangent 0))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)"""


def write_stackup(path):
    """Replace the (stackup ...) block of the board file at path by STACKUP_4L (the file is saved text, the block is balanced)."""
    with open(path) as f:
        t = f.read()
    i = t.index("(stackup")
    d = 0
    for j in range(i, len(t)):
        d += (t[j] == "(") - (t[j] == ")")
        if d == 0:
            break
    with open(path, "w") as f:
        f.write(t[:i] + STACKUP_4L + t[j + 1:])


DRU_TEXT = """(version 1)
# Custom design rules of the split boards, written by the layout script (edit splitlib.py, not this file).
# PCBWay standard process, 1 oz outer copper (pcb/PCBWAY.md): track 0.127 mm, clearance 0.152 mm, via 0.60/0.30 mm, ring 0.15 mm.

(rule "via annular ring 0.15 mm"
    (constraint annular_width (min 0.15mm))
    (condition "A.Type == 'Via'"))

(rule "plated hole annular ring 0.15 mm"
    (constraint annular_width (min 0.15mm))
    (condition "A.Type == 'Pad' && A.Pad_Type == 'Through-hole'"))

(rule "no via on a pad: via copper 0.152 mm from every pad"
    (constraint physical_clearance (min 0.152mm))
    (condition "A.Type == 'Via' && B.Type == 'Pad'"))
"""
# Height (mm, mated where a plug goes in) of the parts that matter for the room between the boards. Sources as in
# pcb/board/layout_main.py (JST catalogues; STEP models where the repository had them); the rest are package classes.
HEIGHT_BY_FPID = {
    "JST_VH_S2P-VH_1x02_P3.96mm_Horizontal": 11.0, "JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical": 9.8,
    "CONN-TH_S2B-PH-K-S-LF-SN": 5.1, "CONN-SMD_SM06B-SRSS-TB-LF-SN": 2.9,
    "AMASS_XT30PW-M_1x02_P2.50mm_Horizontal": 5.5, "USB_C_Receptacle_HRO_TYPE-C-31-M-12": 3.3,
    "CAP-SMD_BD6.3-L6.6-W6.6-FD": 7.7, "IND-SMD_L7.1-W6.5-P5.60": 3.2,
    "IND-SMD_L7.7-W6.6_APS0650": 5.0, "IND-SMD_L7.7-W6.6_AAPS0650M": 5.0,     # 5.0: assumed from the series name, not measured
    "BUZ-SMD_2P-L12.0-W12.0-L_PKLCS1212E400": 3.0, "KEY-SMD_2P-L6.0-W3.8-LS7.30-L": 2.8,
    "IDC-Header_2x13_P2.54mm_Horizontal": 8.8,   # LCSC listing "height above board 8.8 mm"
    "XDJN200-2-10-W_2x10_P2.00mm_Horizontal": 5.7,   # maker's drawing: plastic height 5.7 mm (the socket sits inside the shroud)
    "Molex_Micro-Fit_3.0_43045-0400_2x02_P3.00mm_Horizontal": 10.0,   # assumed (Molex drawing not read: UNVERIFIED)
}
HEIGHT_SH_TOP = 6.0                # JST SH top-entry header with its plug (4.25 body from the model, plug estimated)
SIGNAL_PITCH = 0.127 + 0.152       # one track and one clearance


def mm(v):
    return pcbnew.ToMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))


def rel(p):
    return (mm(p.x) - X0, mm(p.y) - Y0)


def addr_of(fp):
    return fp.GetFieldByName("atopile_address").GetText() if fp.HasFieldByName("atopile_address") else ""


def rot_pt(x, y, rot):
    """A footprint-local point (at rotation 0) turned by rot degrees as KiCad turns it (y down, counter-clockwise on screen)."""
    a = math.radians(rot)
    c, s = round(math.cos(a), 12), round(math.sin(a), 12)
    return (x * c + y * s, -x * s + y * c)


def rot_box(b, rot):
    pts = [rot_pt(x, y, rot) for x in (b[0], b[2]) for y in (b[1], b[3])]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def overlap(a, b, gap=0.0):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def box_circle_dist(b, cx, cy):
    dx = max(b[0] - cx, 0.0, cx - b[2])
    dy = max(b[1] - cy, 0.0, cy - b[3])
    return math.hypot(dx, dy)


class Part:
    """One footprint: its address, its box and pads at rotation 0 relative to its origin, and where it ends up."""

    def __init__(self, fp):
        self.fp = fp
        self.ref = fp.GetReference()
        self.addr = addr_of(fp)
        self.fpid = str(fp.GetFPID().GetLibItemName())
        if fp.IsFlipped():
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(0)
        ox, oy = rel(fp.GetPosition())
        xs, ys = [], []
        crt = [d for d in fp.GraphicalItems() if d.GetLayer() == pcbnew.F_CrtYd]
        items = crt if crt else [d for d in fp.GraphicalItems() if d.GetLayer() in (pcbnew.F_Fab, pcbnew.F_SilkS)]
        for d in items:
            bb = d.GetBoundingBox()
            xs += [mm(bb.GetLeft()) - X0 - ox, mm(bb.GetRight()) - X0 - ox]
            ys += [mm(bb.GetTop()) - Y0 - oy, mm(bb.GetBottom()) - Y0 - oy]
        self.pads = []
        for p in fp.Pads():
            px, py = rel(p.GetPosition())
            sz = p.GetSize()
            hw, hh = mm(sz.x) / 2, mm(sz.y) / 2
            if not crt:
                xs += [px - ox - hw, px - ox + hw]
                ys += [py - oy - hh, py - oy + hh]
            self.pads.append((p.GetNumber(), p.GetNetname(), px - ox, py - oy, p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH))
        grow = 0.0 if crt else 0.25          # no courtyard: pads, body and silk grown by 0.25 mm
        self.box0 = (min(xs) - grow, min(ys) - grow, max(xs) + grow, max(ys) + grow) if xs else (-0.5, -0.5, 0.5, 0.5)
        # Offsets read back from a board file after KiCad turned the part to 0 degrees carry float noise (about 1e-14 mm) that depends on
        # where the previous run had put the part; rounded to 0.1 um so that equal-cost ties break the same way on every run.
        self.box0 = tuple(round(v, 4) for v in self.box0)
        self.pads = [(n, net, round(x, 4), round(y, 4), th) for n, net, x, y, th in self.pads]
        self.has_courtyard = bool(crt)
        self.x = self.y = None
        self.rot = 0
        self.how = None

    def box(self, x=None, y=None, rot=None):
        x = self.x if x is None else x
        y = self.y if y is None else y
        rot = self.rot if rot is None else rot
        b = rot_box(self.box0, rot)
        return (b[0] + x, b[1] + y, b[2] + x, b[3] + y)

    def pad_xy(self, num=None, x=None, y=None, rot=None):
        x = self.x if x is None else x
        y = self.y if y is None else y
        rot = self.rot if rot is None else rot
        out = []
        for n, net, lx, ly, th in self.pads:
            if num is None or n == num:
                dx, dy = rot_pt(lx, ly, rot)
                out.append((n, net, x + dx, y + dy, th))
        return out

    def area(self):
        b = self.box0
        return (b[2] - b[0]) * (b[3] - b[1])

    def height(self):
        if self.fpid in HEIGHT_BY_FPID:
            return HEIGHT_BY_FPID[self.fpid]
        if "SRSS" in self.fpid or "JST_SH" in self.fpid:
            return HEIGHT_SH_TOP
        return 1.6                        # chip parts, SOT, QFN, LQFP, TSSOP: 1.6 mm or less


class Layout:
    """One board's placement. cfg keys: name, here, size (W, H), layers, fixed, order, anchors, global_nets, keepouts, edge_ok, fids,
    planes, holes (optional: default_holes), moves (optional, see place_all)."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.W, self.H = cfg["size"]
        self.holes = dict(cfg.get("holes") or default_holes(self.W, self.H))
        self.here = cfg["here"]
        self.dir = os.path.join(self.here, "layouts", "default")
        self.board_file = os.path.join(self.dir, "default.kicad_pcb")
        self.pro_file = os.path.join(self.dir, "default.kicad_pro")
        self.dru_file = os.path.join(self.dir, "default.kicad_dru")
        self.board = pcbnew.LoadBoard(self.board_file)
        if self.board.GetCopperLayerCount() != cfg["layers"]:
            self.board.SetCopperLayerCount(cfg["layers"])
        self.parts = {}
        for fp in self.board.GetFootprints():
            p = Part(fp)
            if p.addr in self.parts:
                sys.exit(f"two footprints with the address {p.addr}")
            self.parts[p.addr] = p
        self.placed = []
        self.failed = []

    # ------------------------------------------------------------------------------------------- placement
    def put(self, addr, x, y, rot, how):
        p = self.parts[addr]
        p.x, p.y, p.rot, p.how = x, y, rot, how
        self.placed.append(p)

    # occupancy grid (RES mm cells): the EDGE margin, the holes, the fiducials, the keep-outs and every placed courtyard grown by
    # GAP (and by the part's halo) are taken; a candidate courtyard may not touch a taken cell.
    RES = 0.05

    def _cells(self, b, grow=0.0):
        r = self.RES
        return (int(math.floor((b[0] - grow) / r + 1e-6)), int(math.floor((b[1] - grow) / r + 1e-6)),
                int(math.ceil((b[2] + grow) / r - 1e-6)), int(math.ceil((b[3] + grow) / r - 1e-6)))

    def _take_box(self, b, grow=0.0):
        i0, j0, i1, j1 = self._cells(b, grow)
        self.occ[max(0, j0):max(0, j1), max(0, i0):max(0, i1)] = True

    def _take_circle(self, cx, cy, rad):
        r = self.RES
        ys, xs = np.mgrid[0:self.occ.shape[0], 0:self.occ.shape[1]]
        self.occ |= np.hypot((xs + 0.5) * r - cx, (ys + 0.5) * r - cy) < rad + r

    def base_occupancy(self):
        """The cells no part may take whatever is placed: the EDGE margin and the hole keep-outs."""
        r = self.RES
        self.occ = np.zeros((int(round(self.H / r)), int(round(self.W / r))), dtype=bool)
        e = int(round(EDGE / r))
        self.occ[:e, :] = True
        self.occ[-e:, :] = True
        self.occ[:, :e] = True
        self.occ[:, -e:] = True
        for hx, hy in self.holes.values():
            self._take_circle(hx, hy, HOLE_PART_R)
        return self.occ

    def build_occupancy(self):
        self.occ = self.base_occupancy()
        for fx, fy in self.fid_xy.values():
            self._take_circle(fx, fy, FID_CLEAR_R)
        for k in self.cfg.get("keepouts", []):
            self._take_box(k[:4])
        for q in self.placed:
            if q.how not in ("hole", "fiducial"):
                self._take_box(q.box(), GAP + self.cfg.get("halo", {}).get(q.addr, 0.0))

    def blocked(self, b):
        i0, j0, i1, j1 = self._cells(b)
        if i0 < 0 or j0 < 0 or i1 > self.occ.shape[1] or j1 > self.occ.shape[0]:
            return True
        return bool(self.occ[j0:j1, i0:i1].any())

    def net_points(self, net, exclude=None):
        pts = []
        for q in self.placed:
            if q is exclude:
                continue
            for n, nn, x, y, th in q.pad_xy():
                if nn == net:
                    pts.append((x, y))
        return pts

    def auto_place(self, p, anchor=None):
        gnets = self.cfg.get("global_nets", set())
        nets = sorted({nn for _, nn, *_ in p.pads if nn and nn not in gnets})
        targets = {}
        for net in nets:
            if anchor:
                pts = [(x, y) for q in self.placed if q.addr == anchor for _, nn, x, y, _ in q.pad_xy() if nn == net]
            else:
                pts = self.net_points(net)
            if pts:
                targets[net] = pts
        if not targets and anchor:
            # an anchor part sharing only global nets (decoupling): aim at its pads on those nets, else its centre
            a = self.parts[anchor]
            pts_by = collections.defaultdict(list)
            for _, nn, x, y, _ in a.pad_xy():
                if nn in {n for _, n, *_ in p.pads} and nn != "GND":
                    pts_by[nn].append((x, y))
            targets = dict(pts_by) or {"_centre": [((a.box()[0] + a.box()[2]) / 2, (a.box()[1] + a.box()[3]) / 2)]}
        if not targets:
            mod = p.addr.rsplit(".", 1)[0]
            pts = [((q.box()[0] + q.box()[2]) / 2, (q.box()[1] + q.box()[3]) / 2) for q in self.placed if q.addr.startswith(mod + ".")]
            targets = {"_centre": pts or [(self.W / 2, self.H / 2)]}
        def cost(x, y, rot):
            c = 0.0
            for n, nn, px, py, _ in p.pad_xy(None, x, y, rot):
                if nn in targets:
                    c += min(math.hypot(px - tx, py - ty) for tx, ty in targets[nn])
            if "_centre" in targets:
                tx, ty = targets["_centre"][0]
                c += math.hypot(x - tx, y - ty)
            return c

        # start point: of the target points and their mean, the one where the part (any rotation, room ignored) costs least
        allp = [pp for v in targets.values() for pp in v]
        starts = allp + [(sum(x for x, _ in allp) / len(allp), sum(y for _, y in allp) / len(allp))]
        sx, sy = min(starts, key=lambda s: (round(min(cost(s[0], s[1], r) for r in (0, 90, 180, 270)), 6), s))

        step = 0.25
        best = None
        found_ring = None
        for ring in range(0, int(max(self.W, self.H) / step) + 2):      # beyond that every candidate lies off the board
            if found_ring is not None and ring > found_ring + 8:
                break
            cands = []
            if ring == 0:
                cands = [(0, 0)]
            else:
                for i in range(-ring, ring + 1):
                    cands += [(i, -ring), (i, ring)]
                for j in range(-ring + 1, ring):
                    cands += [(-ring, j), (ring, j)]
            for i, j in cands:
                x, y = round(sx + i * step, 3), round(sy + j * step, 3)
                for rot in (0, 90, 180, 270):
                    b = p.box(x, y, rot)
                    if self.blocked(b):
                        continue
                    c = cost(x, y, rot)
                    if best is None or c < best[0] - 1e-9:
                        best = (c, x, y, rot)
                    if found_ring is None:
                        found_ring = ring
        if best is None:
            self.failed.append(p.ref)            # reported by place_all; the board is not written
            return
        self.put(p.addr, best[1], best[2], best[3], "auto")
        self._take_box(p.box(), GAP + self.cfg.get("halo", {}).get(p.addr, 0.0))

    def resolve(self, addr, spec):
        """A fixed-table entry: (x, y, rotation) of the footprint origin, or a dict that places the part by its courtyard: "rot", one of
        "x0" (left edge of the courtyard), "x1" (right edge), "cx" (centre) or "x" (origin), and one of "y0", "y1", "cy", "y"."""
        if not isinstance(spec, dict):
            return spec
        rot = spec.get("rot", 0)
        b = rot_box(self.parts[addr].box0, rot)
        def one(lo, hi, k0, k1, kc, ko):
            if k0 in spec:
                return spec[k0] - lo
            if k1 in spec:
                return spec[k1] - hi
            if kc in spec:
                return spec[kc] - (lo + hi) / 2
            return spec[ko]
        x = one(b[0], b[2], "x0", "x1", "cx", "x")
        y = one(b[1], b[3], "y0", "y1", "cy", "y")
        return (round(x, 4), round(y, 4), rot)

    def place_all(self):
        self.fid_xy = dict(self.cfg["fids"])
        for a, (x, y) in self.fid_xy.items():
            if min(x, y, self.W - x, self.H - y) < FID_EDGE - 1e-6:
                sys.exit(f"fiducial {a} at ({x}, {y}) is closer than {FID_EDGE} mm to an edge")
            for h, (hx, hy) in self.holes.items():
                if math.hypot(x - hx, y - hy) < HOLE_PART_R - 1e-6:      # the dot (copper) outside the hole's copper keep-out
                    sys.exit(f"fiducial {a} at ({x}, {y}) is within {HOLE_PART_R} mm of hole {h}")
        for a, (x, y) in self.holes.items():
            self.put(a, x, y, 0, "hole")
        for a, (x, y) in self.fid_xy.items():
            self.put(a, x, y, 0, "fiducial")
        for addr, spec in self.cfg["fixed"].items():
            self.put(addr, *self.resolve(addr, spec), "fixed")
        self.build_occupancy()
        done = {p.addr for p in self.placed}
        order = []
        for pat in self.cfg.get("order", []):
            for a in sorted(self.parts, key=natural_addr):
                if a not in done and a not in order and (a == pat or a.startswith(pat + ".") or re.fullmatch(pat, a)):
                    order.append(a)
        rest = [a for a in sorted(self.parts, key=natural_addr) if a not in done and a not in order]
        anchors = self.cfg.get("anchors", {})
        placed = {p.addr for p in self.placed}

        def place(a):
            if a in placed:
                return
            placed.add(a)
            anc = anchors.get(a)
            if anc and anc not in placed:
                place(anc)            # an anchor part goes first
            self.auto_place(self.parts[a], anc)
        for a in order + rest:
            place(a)
        # "moves" (board table): parts placed as above first, so that every other part keeps the place it had, then moved to the
        # given place (a fixed-table entry); the checks below catch an overlap. Used for changes to a routed board.
        for addr, spec in self.cfg.get("moves", {}).items():
            p = self.parts[addr]
            p.x, p.y, p.rot = self.resolve(addr, spec)
            p.how = "fixed"
        if self.failed:
            print(f"NO ROOM for {len(self.failed)} parts: {', '.join(self.failed)}")
        missing = set(self.parts) - {p.addr for p in self.placed}
        if missing and not self.cfg.get("trial"):
            sys.exit(f"not placed: {sorted(self.parts[a].ref for a in missing)}")

    # ------------------------------------------------------------------------------------------- board file
    def write_rules(self):
        with open(self.pro_file) as f:
            pro = json.load(f)
        ds = pro.setdefault("board", {}).setdefault("design_settings", {})
        rules = ds.setdefault("rules", {})
        rules.update(RULES)
        rules["solder_mask_min_width"] = 0.1
        ns = pro.setdefault("net_settings", {})
        template = dict(ns.get("classes", [{}])[0]) if ns.get("classes") else {}
        classes = []
        # a routed board names its own classes and the nets of each (board table "netclasses": name, clearance, width, via
        # diameter, via drill, [net names]); the others keep the placement stage's two classes
        table = self.cfg.get("netclasses") or [c + ([],) for c in NETCLASSES]
        for i, (name, clr, tw, vd, vdr, _nets) in enumerate(table):
            c = dict(template)
            c.update({"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
                      "priority": 2147483647 if name == "Default" else i})
            classes.append(c)
        ns["classes"] = classes
        if self.cfg.get("netclasses"):
            ns["netclass_patterns"] = [{"netclass": name, "pattern": n} for name, *_r, nets in table for n in nets]
        else:
            ns["netclass_patterns"] = [{"netclass": "Power", "pattern": n} for n in self.cfg.get("power_nets", [])]
        with open(self.pro_file, "w") as f:
            json.dump(pro, f, indent=2)
            f.write("\n")
        with open(self.dru_file, "w") as f:
            f.write(DRU_TEXT)

    def apply(self, save=True):
        """Outline, part places, hole keep-outs and plane outlines into the loaded board; with save, the rules and the board file are
        written (save=False: a trial, nothing on disk changes)."""
        b = self.board
        for d in list(b.GetDrawings()):
            b.RemoveNative(d)
        for z in list(b.Zones()):
            b.RemoveNative(z)
        for t in list(b.GetTracks()):
            b.RemoveNative(t)
        rect = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECTANGLE)
        rect.SetStart(pt(0, 0))
        rect.SetEnd(pt(self.W, self.H))
        rect.SetLayer(pcbnew.Edge_Cuts)
        rect.SetWidth(pcbnew.FromMM(0.1))
        b.Add(rect)
        for p in self.placed:
            fp = p.fp
            fp.SetLocked(False)
            fp.SetOrientationDegrees(p.rot)
            fp.SetPosition(pt(p.x, p.y))
            fp.Reference().SetVisible(False)
            if p.how in ("hole", "fiducial", "fixed"):
                fp.SetLocked(True)
        # self-check: the engine's pad positions equal pcbnew's
        worst = 0.0
        for p in self.placed:
            mine = {(n, round(x, 3), round(y, 3)) for n, _, x, y, _ in p.pad_xy()}
            for pad in p.fp.Pads():
                x, y = rel(pad.GetPosition())
                d = min(math.hypot(x - mx, y - my) for n, mx, my in mine if n == pad.GetNumber())
                worst = max(worst, d)
        if worst > 0.01:
            sys.exit(f"pad positions disagree with pcbnew by {worst:.3f} mm")
        # copper keep-out round each hole, every copper layer
        lset = pcbnew.LSET()
        for layer in self.copper_layers():
            lset.AddLayer(layer)
        for a, (hx, hy) in self.holes.items():
            z = pcbnew.ZONE(b)
            z.SetIsRuleArea(True)
            z.SetLayerSet(lset)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowCopperPour(True)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            z.SetZoneName(f"hole keep-out {a}")
            ol = z.Outline()
            ol.NewOutline()
            for k in range(48):
                ang = 2 * math.pi * k / 48
                ol.Append(pcbnew.FromMM(X0 + hx + HOLE_COPPER_R * math.cos(ang)), pcbnew.FromMM(Y0 + hy + HOLE_COPPER_R * math.sin(ang)))
            b.Add(z)
        # planes (unfilled outlines over the whole board; their nets as in the board table)
        for layer_name, net in self.cfg.get("planes", []):
            layer = b.GetLayerID(layer_name)
            ni = b.FindNet(net)
            if ni is None:
                sys.exit(f"plane net {net} not on the board")
            z = pcbnew.ZONE(b)
            z.SetLayer(layer)
            z.SetNet(ni)
            z.SetZoneName(f"plane {net}")
            z.SetLocalClearance(pcbnew.FromMM(0.3))
            z.SetMinThickness(pcbnew.FromMM(0.2))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            ol = z.Outline()
            ol.NewOutline()
            m = 0.5
            for x, y in ((m, m), (self.W - m, m), (self.W - m, self.H - m), (m, self.H - m)):
                ol.Append(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
            b.Add(z)
        ds = b.GetDesignSettings()
        ds.SetAuxOrigin(pt(0, self.H))
        ds.SetGridOrigin(pt(0, 0))
        if save:
            self.write_rules()
            b.Save(self.board_file)
            write_stackup(self.board_file)
            self.saved = self.board_file
        else:
            os.makedirs(os.path.join(self.here, "build"), exist_ok=True)
            self.saved = os.path.join(self.here, "build", "trial.kicad_pcb")
            b.Save(self.saved)
            write_stackup(self.saved)

    def copper_layers(self):
        n = self.board.GetCopperLayerCount()
        names = ["F.Cu"] + [f"In{i}.Cu" for i in range(1, n - 1)] + ["B.Cu"]
        return [self.board.GetLayerID(s) for s in names]

    # ------------------------------------------------------------------------------------------- checks
    def check(self, quiet=False):
        out = []
        problems = 0
        parts = [p for p in self.placed]
        real = [p for p in parts if p.how not in ("hole", "fiducial")]
        W, H = self.W, self.H
        # outline and edge
        edge_ok = self.cfg.get("edge_ok", {})
        for p in real:
            b = p.box()
            lim = edge_ok.get(p.addr, EDGE)
            if b[0] < lim - 1e-6 or b[1] < lim - 1e-6 or b[2] > W - lim + 1e-6 or b[3] > H - lim + 1e-6:
                problems += 1
                out.append(f"  EDGE: {p.ref} ({p.addr}) box {tuple(round(v, 2) for v in b)} is closer than {lim} mm to the outline")
        for p in real:
            for hx, hy in self.holes.values():
                if box_circle_dist(p.box(), hx, hy) < HOLE_PART_R - 1e-6:
                    problems += 1
                    out.append(f"  HOLE: {p.ref} within {HOLE_PART_R} mm of the hole at ({hx}, {hy})")
            for fx, fy in self.fid_xy.values():
                if box_circle_dist(p.box(), fx, fy) < FID_CLEAR_R - 1e-6:
                    problems += 1
                    out.append(f"  FIDUCIAL: {p.ref} within {FID_CLEAR_R} mm of the fiducial at ({fx}, {fy})")
        n_ov = 0
        for i, p in enumerate(real):
            for q in real[i + 1:]:
                if overlap(p.box(), q.box(), -1e-6):
                    n_ov += 1
                    out.append(f"  OVERLAP: {p.ref} and {q.ref}")
        problems += n_ov
        exceptions = [f"{self.parts[a].ref} {lim} mm" for a, lim in edge_ok.items()]
        if self.failed:
            problems += len(self.failed)
            out.append(f"  NOT PLACED (no room): {', '.join(self.failed)}")
        # fill
        area = sum(p.area() for p in real)
        # usable area: the board inside the EDGE margin, less the hole keep-outs (counted on the occupancy grid)
        occ = self.occ
        usable = float((~self.base_occupancy()).sum()) * self.RES ** 2
        self.occ = occ
        stats = {"parts": len(real), "fill_board": area / (W * H), "fill_usable": area / usable, "area": area, "usable": usable}
        out.append(f"outline {W:g} x {H:g} mm ({W * H:.0f} mm2); placement: {len(real)} parts + {len(self.holes)} holes + "
                   f"{len(self.fid_xy)} fiducials, all on top; {n_ov} courtyard overlaps; edge exceptions: {', '.join(exceptions) or 'none'}")
        out.append(f"fill: courtyards {area:.0f} mm2 = {100 * area / (W * H):.0f} % of the board, "
                   f"{100 * area / usable:.0f} % of the area inside the {EDGE:g} mm margin and clear of the holes ({usable:.0f} mm2)")
        rs = ratsnest(self.placed, self.cfg.get("plane_nets", {"GND"}), set(self.cfg.get("pour_nets", ())))
        stats.update(rs["stats"])
        out += rs["lines"]
        congestion = rudy(rs["edges"], self.cfg["signal_layers"], W, H)
        stats.update(congestion["stats"])
        out += congestion["lines"]
        # room for the fan-out of the fine-pitch parts: parts whose courtyard enters the ring that escape_trial.py's worst case
        # (every pin to its own via) needs beyond the pad ends
        for addr, ring in self.cfg.get("fanout", {}).items():
            ic = self.parts[addr]
            pads = ic.pad_xy()
            px = [x for _, _, x, _, _ in pads]
            py = [y for _, _, _, y, _ in pads]
            ext = []
            for p in ic.fp.Pads():
                bb = p.GetBoundingBox()
                ext.append((mm(bb.GetLeft()) - X0, mm(bb.GetTop()) - Y0, mm(bb.GetRight()) - X0, mm(bb.GetBottom()) - Y0))
            pe = (min(e[0] for e in ext), min(e[1] for e in ext), max(e[2] for e in ext), max(e[3] for e in ext))
            zone = (pe[0] - ring, pe[1] - ring, pe[2] + ring, pe[3] + ring)
            inside = [q.ref for q in real if q is not ic and overlap(q.box(), zone, -1e-6)]
            out.append(f"fan-out room round {ic.ref}: {ring} mm beyond the pad ends; parts inside: "
                       + (", ".join(sorted(inside, key=lambda r: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', r)])) or "none"))
            stats[f"fanout_{ic.ref}"] = inside
        # heights
        hl = self.height_report()
        out += hl
        stats["problems"] = problems
        self.stats = stats
        self.rs = rs
        if not quiet:
            print("\n".join(out))
        return stats, out

    def height_report(self):
        """The tallest parts (mm above the board, mated where a plug goes in). The boards are not stacked (cable version): the room
        above each board is the body's (pcb/SPLIT.md)."""
        tall = sorted(((p.height(), p) for p in self.placed if p.how not in ("hole", "fiducial")), key=lambda t: -t[0])
        top = [f"{p.ref} {h:.1f}" for h, p in tall[:6]]
        return [f"heights: tallest {', '.join(top)} mm (no board above; the room is the body's, see pcb/SPLIT.md)"]

    # ------------------------------------------------------------------------------------------- DRC and pictures
    def run_drc(self):
        out = os.path.join(self.here, "build", "drc.json")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        r = subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", out, self.board_file],
                           capture_output=True, text=True)
        if not os.path.exists(out):
            sys.exit("kicad-cli pcb drc failed:\n" + r.stdout + r.stderr)
        with open(out) as f:
            rep = json.load(f)
        kinds = collections.Counter((v.get("severity"), v.get("type")) for v in rep.get("violations", []))
        return kinds, len(rep.get("unconnected_items", [])), rep

    def pictures(self, name, routed=False):
        """The placement picture name.png (courtyards, references, the ratsnest as lines); for a routed board instead the top
        tracks, vias and pads with the references (name.png) and the bottom's (name_bottom.png, seen from the top), the zones
        left out."""
        tmp = os.path.join(self.here, "build")
        os.makedirs(tmp, exist_ok=True)
        # a copy with the ratsnest drawn as lines on User.Drawings (kicad-cli does not draw the ratsnest)
        b = pcbnew.LoadBoard(self.saved)
        if routed:
            for z in b.Zones():      # tracks and vias only: the ground pours would hide them
                z.UnFill()
        for (net, (x1, y1), (x2, y2)) in ([] if routed else self.rs["edges"]):
            s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(pt(x1, y1))
            s.SetEnd(pt(x2, y2))
            s.SetLayer(pcbnew.Dwgs_User)
            s.SetWidth(pcbnew.FromMM(0.06))
            b.Add(s)
        for p in self.placed:
            for fp in b.GetFootprints():
                if fp.GetReference() == p.ref:
                    fp.Reference().SetVisible(True)
                    fp.Reference().SetLayer(pcbnew.F_Fab)
                    fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
                    fp.Reference().SetTextThickness(pcbnew.FromMM(0.1))
                    fp.Reference().SetPosition(fp.GetPosition())
        scratch = os.path.join(tmp, "picture.kicad_pcb")
        b.Save(scratch)
        svg = os.path.join(tmp, name + ".svg")
        layers = "Edge.Cuts,F.Cu,F.Fab" if routed else "Edge.Cuts,F.Cu,F.Courtyard,F.Fab,User.Drawings"
        run(["kicad-cli", "pcb", "export", "svg", "--layers", layers, "--mode-single",
             "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", svg, scratch])
        run(["inkscape", svg, "-o", os.path.join(self.here, name + ".png"), "-w", str(int(round(20 * self.W))), "-b", "white"])
        os.remove(svg)
        if routed:
            svg = os.path.join(tmp, name + "_bottom.svg")
            run(["kicad-cli", "pcb", "export", "svg", "--layers", "Edge.Cuts,B.Cu", "--mode-single",
                 "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", svg, scratch])
            run(["inkscape", svg, "-o", os.path.join(self.here, name + "_bottom.png"), "-w", str(int(round(20 * self.W))),
                 "-b", "white"])
            os.remove(svg)
        os.remove(scratch)
        return os.path.join(self.here, name + ".png")


def natural_addr(a):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", a)]


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("failed: " + " ".join(args) + "\n" + r.stdout + r.stderr)


# ----------------------------------------------------------------------------------------------- measures
def _mst(points):
    n = len(points)
    if n < 2:
        return []
    inside = {0}
    best = {i: (math.hypot(points[i][0] - points[0][0], points[i][1] - points[0][1]), 0) for i in range(1, n)}
    edges = []
    while best:
        i = min(best, key=lambda k: best[k][0])
        d, j = best.pop(i)
        edges.append((points[j], points[i]))
        inside.add(i)
        for k in best:
            dk = math.hypot(points[k][0] - points[i][0], points[k][1] - points[i][1])
            if dk < best[k][0]:
                best[k] = (dk, i)
    return edges


def _cross(a, b, c, d):
    def orient(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    if {a, b} & {c, d}:
        return False
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return o1 * o2 < 0 and o3 * o4 < 0


def ratsnest(placed, plane_nets, pour_nets=frozenset()):
    """Minimum spanning tree per net over the pads of the placed parts, plane nets left out (they go to a plane by a via).
    Returns the edges, the total length, the number of crossings between edges of different nets."""
    by_net = collections.defaultdict(list)
    for p in placed:
        for n, net, x, y, th in p.pad_xy():
            if net and net not in plane_nets:
                by_net[net].append((round(x, 4), round(y, 4)))
    edges = []
    for net, pts in by_net.items():
        pts = sorted(set(pts))
        for a, b in _mst(pts):
            edges.append((net, a, b))
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for _, a, b in edges)
    crossings = 0
    sig_crossings = 0                     # crossings where neither net is a top-layer pour (pour_nets)
    pairs = set()                         # distinct pairs of signal nets that cross at least once
    for i in range(len(edges)):
        n1, a, b = edges[i]
        for j in range(i + 1, len(edges)):
            n2, c, d = edges[j]
            if n1 != n2 and _cross(a, b, c, d):
                crossings += 1
                if n1 not in pour_nets and n2 not in pour_nets:
                    sig_crossings += 1
                    pairs.add(tuple(sorted((n1, n2))))
    longest = sorted(edges, key=lambda e: -math.hypot(e[2][0] - e[1][0], e[2][1] - e[1][1]))[:5]
    lines = [f"ratsnest (planes {', '.join(sorted(plane_nets))} left out): {len(by_net)} nets, {len(edges)} connections, "
             f"total {total:.0f} mm, {crossings} crossings between different nets"
             + (f" ({sig_crossings} without the pours {', '.join(sorted(pour_nets))})" if pour_nets else "")
             + f", {len(pairs)} distinct pairs of nets crossing; longest: "
             + ", ".join(f"{n} {math.hypot(b[0] - a[0], b[1] - a[1]):.1f}" for n, a, b in longest)]
    return {"edges": edges, "lines": lines, "stats": {"nets": len(by_net), "connections": len(edges), "length": total,
                                                       "crossings": crossings, "sig_crossings": sig_crossings, "net_pairs": len(pairs)}}


def rudy(edges, signal_layers, W, H, cell=2.5):
    """RUDY routing-demand estimate: each connection spreads its Manhattan length evenly over its bounding box (at least one cell
    wide). Demand is wire length per area (mm/mm2); supply is signal layers / (track + clearance). The ratio per cell is a
    congestion estimate: below about 0.5 everywhere is usually routable by hand, near 1 is full."""
    nx, ny = int(math.ceil(W / cell)), int(math.ceil(H / cell))
    grid = [[0.0] * nx for _ in range(ny)]
    for _, a, b in edges:
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        w, h = max(x1 - x0, cell), max(y1 - y0, cell)
        dens = (abs(b[0] - a[0]) + abs(b[1] - a[1])) / (w * h)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        for j in range(max(0, int(y0 // cell)), min(ny, int(math.ceil(y1 / cell)))):
            for i in range(max(0, int(x0 // cell)), min(nx, int(math.ceil(x1 / cell)))):
                ox = max(0.0, min(x1, (i + 1) * cell) - max(x0, i * cell))
                oy = max(0.0, min(y1, (j + 1) * cell) - max(y0, j * cell))
                grid[j][i] += dens * ox * oy / (cell * cell)
    supply = signal_layers / SIGNAL_PITCH
    ratios = sorted((grid[j][i] / supply for j in range(ny) for i in range(nx)), reverse=True)
    peak = ratios[0]
    p95 = ratios[int(0.05 * len(ratios))]
    hot = max(((grid[j][i] / supply, (i + 0.5) * cell, (j + 0.5) * cell) for j in range(ny) for i in range(nx)))
    over = sum(1 for r in ratios if r > 0.5)
    lines = [f"routing demand (RUDY, {cell} mm cells, supply {signal_layers} signal layers at {SIGNAL_PITCH:.3f} mm pitch): "
             f"peak {peak:.2f} of the supply at ({hot[1]:.1f}, {hot[2]:.1f}), 95th percentile {p95:.2f}, cells over 0.5: {over} of {len(ratios)}"]
    return {"grid": grid, "lines": lines, "stats": {"rudy_peak": peak, "rudy_p95": p95, "rudy_over_half": over}}


def run_board(make_cfg, size, picture):
    """Command line of the three layout scripts:
        python3 layout_<board>.py                 place, write the board and its rules, (routed boards: draw the copper,
                                                  splitroute.py), check, DRC, picture
        python3 layout_<board>.py --no-pictures
        python3 layout_<board>.py --trial [--size WxH]    place and check only; the board file is not touched (a copy goes to
                                                          build/trial.kicad_pcb, the picture to build/<picture>_trial.png)
        python3 layout_<board>.py autoroute DIR [PASSES] [--reuse]
                                                  (routed boards) Freerouting on a copy in DIR -> layout_routed.json; then run
                                                  the script without arguments to draw it; --reuse reads DIR's session again
        python3 layout_<board>.py adopt           (routed boards) store the copper of the board file (hand routing in KiCad)
    Exit status 1 if a placement check fails, or (routed boards) if the DRC shows an error or an unconnected item."""
    args = sys.argv[1:]
    if "--size" in args:
        size = tuple(float(v) for v in args[args.index("--size") + 1].lower().split("x"))
    trial = "--trial" in args
    cfg = make_cfg(*size)
    cfg["trial"] = trial
    routed = bool(cfg.get("route")) and not trial
    if args and args[0] in ("autoroute", "adopt"):
        import splitroute
        if not cfg.get("route"):
            sys.exit(f"{cfg['name']} has no routing tables")
        if args[0] == "autoroute":
            if len(args) < 2:
                sys.exit("autoroute needs a scratch folder outside the repository: autoroute DIR")
            nums = [a for a in args[2:] if a.isdigit()]
            splitroute.autoroute(cfg, args[1], passes=int(nums[0]) if nums else None, reuse="--reuse" in args)
        else:
            def placed():
                lay0 = Layout(make_cfg(*size))
                lay0.place_all()
                return lay0
            splitroute.adopt(cfg, placed)
        return None
    lay = Layout(cfg)
    lay.place_all()
    lay.apply(save=not trial)
    stats, _ = lay.check()
    drc_bad = 0
    if routed:
        import splitroute
        stats["copper"] = splitroute.run(lay, cfg)
    if not trial:
        kinds, unconnected, _ = lay.run_drc()
        other = {k: v for k, v in kinds.items() if k[1] not in ("unconnected_items",)}
        errors = {k: v for k, v in other.items() if k[0] == "error"}
        warnings = {k: v for k, v in other.items() if k[0] != "error"}
        if routed:
            print(f"DRC: {unconnected} unconnected items, {sum(errors.values())} errors"
                  + (" (" + ", ".join(f"{t} {n}" for (sev, t), n in sorted(errors.items())) + ")" if errors else "")
                  + f", {sum(warnings.values())} warnings"
                  + (" (" + ", ".join(f"{t} {n}" for (sev, t), n in sorted(warnings.items())) + ")" if warnings else ""))
            drc_bad = unconnected + sum(errors.values())
        else:
            print(f"DRC: {sum(other.values())} violations other than unconnected items: "
                  + (", ".join(f"{t} {n}" for (sev, t), n in sorted(other.items())) or "none") + f"; {unconnected} unconnected (nothing routed)")
    if "--no-pictures" not in args:
        name = picture + ("_trial" if trial else "")
        png = lay.pictures(name, routed=routed)
        if trial:
            os.replace(png, os.path.join(lay.here, "build", name + ".png"))
            png = os.path.join(lay.here, "build", name + ".png")
        print("picture:", os.path.relpath(png, lay.here))
    print(f"placement checks: {stats['problems']} problems")
    if stats["problems"] or drc_bad:
        sys.exit(1)
    return lay

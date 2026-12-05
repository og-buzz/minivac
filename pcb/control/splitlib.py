"""Shared placement engine of the three boards of the split (pcb/SPLIT.md): POWER, DRIVES, CONTROL.

Imported by pcb/power/layout_power.py, pcb/drives/layout_drives.py and pcb/control/layout_control.py, which hold each board's tables.
The boards are script-owned in the way of pcb/camera/layout_camera.py: a build (`ato build`) adds and names the footprints, the
layout script then sets the outline, the holes, the fiducials and every part's side, place and rotation, writes the design rules,
checks the result and draws the pictures. Nothing here routes: this is the placement stage.

Coordinates: board-local millimetres, x along the 100 mm side (left to right as KiCad shows the top), y along the 50 mm side,
y = 0 at the FRONT edge (toward the bumper), y = 50 at the REAR edge (toward the fan). The outline's top-left corner is at KiCad
(X0, Y0) = (100, 100). Rotations are KiCad's (degrees, counter-clockwise as seen from the top). All parts are on the top side.

How a part gets its place:
  1. FIXED (per board): connectors, ICs, inductors, fuses, large capacitors: (address -> x, y, rotation of the footprint origin).
  2. Every other part is placed by a deterministic greedy search (`auto_place`), in the order the board script gives: the target
     point is the nearest already-placed pad on each of its nets (ground and plane nets left out, or an explicit anchor part), the
     search walks outward from it on a 0.25 mm grid over the four rotations and keeps the place with the shortest connections that
     keeps GAP between courtyards, stays EDGE from the outline, clears the mounting holes and any keep-out of the board's table.
  Running the script twice gives the same board.

Checks (`check`): footprints inside the outline and EDGE from it (exceptions listed per board), no two courtyards overlapping, holes
clear, part-side fill, ratsnest length (minimum spanning tree per net), ratsnest crossings, a RUDY routing-demand map against the
routing supply of the board's signal layers, heights against the room under the board above, and KiCad's DRC (all but
"unconnected items", since nothing is routed).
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

W, H = 100.0, 50.0                 # outline (mm): at PCBWay's 50 x 100 mm minimum for machine assembly, so no panel
X0, Y0 = 100.0, 100.0              # KiCad position of the outline's top-left corner
EDGE = 3.0                         # parts (courtyards) at least 3 mm from the outline
GAP = 0.3                          # courtyard to courtyard for the automatic placement (fixed parts are checked for overlap only)
# M3 mounting holes, the same on all three boards (the stack's standoffs pass through them). Not a rectangle: the rear-right hole
# sits 6 mm in from the corner, so a board turned by 180 degrees does not fit the standoffs (keying, with the seam columns).
HOLES = {"h1": (4.0, 4.0), "h2": (96.0, 4.0), "h3": (4.0, 46.0), "h4": (90.0, 46.0)}
HOLE_COPPER_R = 3.5                # no copper within 3.5 mm of a hole centre (rule area on every copper layer)
HOLE_PART_R = 4.0                  # no courtyard within 4.0 mm (M3 standoff, 5.5 mm across flats: 3.2 mm to its corners, plus margin)
FIDS = {"fid1": (5.5, 12.0), "fid2": (94.5, 12.0), "fid3": (5.5, 38.0)}   # default places (board tables override); dot edge 5 mm from the edges
FID_CLEAR_R = 2.0                  # no other part within 2 mm of a fiducial centre (the 2 mm mask opening plus 1 mm)

# Seam columns (pcb/SPLIT.md, "Seams"): pin 1 position and rotation of the 2-row socket footprint, the same on every board that
# carries the column, so pin k of one board sits over pin k of the board below. Rotation 90 puts the odd pins in the front row
# (y = PIN1_Y) running toward +x and the even pins 2.54 mm behind them.
PIN1_Y = 5.0
COLUMNS = {
    "A": {"pin1": (10.00, PIN1_Y), "rot": 90, "pins": 6},    # POWER - DRIVES: J20 / J22 (left)
    "B": {"pin1": (22.00, PIN1_Y), "rot": 90, "pins": 24},   # DRIVES - CONTROL: J23 / J25 (left of the middle)
    "C": {"pin1": (59.84, PIN1_Y), "rot": 90, "pins": 20},   # POWER - CONTROL through DRIVES: J21 / J24 / J26 (right)
}

# PCBWay standard process, 1 oz copper (pcb/PCBWAY.md): track 0.127 mm, clearance 0.152 mm, via 0.60 / 0.30 mm (ring 0.15 mm)
RULES = {
    "min_clearance": 0.152,
    "min_track_width": 0.127,
    "min_via_diameter": 0.6,
    "min_through_hole_diameter": 0.3,
    "min_via_annular_width": 0.15,
    "min_copper_edge_clearance": 0.3,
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
    "PinSocket_2x03_P2.54mm_Vertical": 11.05, "PinSocket_2x10_P2.54mm_Vertical": 11.05, "PinSocket_2x12_P2.54mm_Vertical": 11.05,
}
HEIGHT_SH_TOP = 6.0                # JST SH top-entry header with its plug (4.25 body from the model, plug estimated)
BOARD_PITCH = 15.24                # top of one board to top of the next (PC/104 spacing of the ESQ-1xx-14 stackthrough sockets)
BOARD_T = 1.6
TAIL_BELOW = 3.0                   # room taken under a board by the tails of its own through-hole parts (assumed, solder side)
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
    """One board's placement. cfg keys: name, here, layers, fixed, order, anchors, global_nets, keepouts, edge_ok, fids, planes."""

    def __init__(self, cfg):
        self.cfg = cfg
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

    # ------------------------------------------------------------------------------------------- placement
    def put(self, addr, x, y, rot, how):
        p = self.parts[addr]
        p.x, p.y, p.rot, p.how = x, y, rot, how
        self.placed.append(p)

    # occupancy grid (RES mm cells): the 3 mm margin, the holes, the fiducials, the keep-outs and every placed courtyard grown by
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

    def build_occupancy(self):
        r = self.RES
        self.occ = np.zeros((int(round(H / r)), int(round(W / r))), dtype=bool)
        e = int(round(EDGE / r))
        self.occ[:e, :] = True
        self.occ[-e:, :] = True
        self.occ[:, :e] = True
        self.occ[:, -e:] = True
        for hx, hy in HOLES.values():
            self._take_circle(hx, hy, HOLE_PART_R)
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
            targets = {"_centre": pts or [(W / 2, H / 2)]}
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
        sx, sy = min(starts, key=lambda s: (min(cost(s[0], s[1], r) for r in (0, 90, 180, 270)), s))

        step = 0.25
        best = None
        found_ring = None
        for ring in range(0, 400):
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
            sys.exit(f"no room for {p.ref} ({p.addr})")
        self.put(p.addr, best[1], best[2], best[3], "auto")
        self._take_box(p.box(), GAP + self.cfg.get("halo", {}).get(p.addr, 0.0))

    def place_all(self):
        self.fid_xy = dict(self.cfg.get("fids", FIDS))
        for a, (x, y) in HOLES.items():
            self.put(a, x, y, 0, "hole")
        for a, (x, y) in self.fid_xy.items():
            self.put(a, x, y, 0, "fiducial")
        for col, addr in self.cfg.get("columns", {}).items():
            c = COLUMNS[col]
            self.put(addr, c["pin1"][0], c["pin1"][1], c["rot"], "seam")
        for addr, (x, y, rot) in self.cfg["fixed"].items():
            self.put(addr, x, y, rot, "fixed")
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
        missing = set(self.parts) - {p.addr for p in self.placed}
        if missing:
            sys.exit(f"not placed: {sorted(missing)}")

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
        for i, (name, clr, tw, vd, vdr) in enumerate(NETCLASSES):
            c = dict(template)
            c.update({"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
                      "priority": 2147483647 if name == "Default" else i})
            classes.append(c)
        ns["classes"] = classes
        ns["netclass_patterns"] = [{"netclass": "Power", "pattern": n} for n in self.cfg.get("power_nets", [])]
        with open(self.pro_file, "w") as f:
            json.dump(pro, f, indent=2)
            f.write("\n")
        with open(self.dru_file, "w") as f:
            f.write(DRU_TEXT)

    def apply(self):
        b = self.board
        for d in list(b.GetDrawings()):
            b.RemoveNative(d)
        for z in list(b.Zones()):
            b.RemoveNative(z)
        for t in list(b.GetTracks()):
            b.RemoveNative(t)
        rect = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECTANGLE)
        rect.SetStart(pt(0, 0))
        rect.SetEnd(pt(W, H))
        rect.SetLayer(pcbnew.Edge_Cuts)
        rect.SetWidth(pcbnew.FromMM(0.1))
        b.Add(rect)
        for p in self.placed:
            fp = p.fp
            fp.SetLocked(False)
            fp.SetOrientationDegrees(p.rot)
            fp.SetPosition(pt(p.x, p.y))
            fp.Reference().SetVisible(False)
            if p.how in ("hole", "fiducial", "seam", "fixed"):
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
        for a, (hx, hy) in HOLES.items():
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
            for x, y in ((m, m), (W - m, m), (W - m, H - m), (m, H - m)):
                ol.Append(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
            b.Add(z)
        ds = b.GetDesignSettings()
        ds.SetAuxOrigin(pt(0, H))
        ds.SetGridOrigin(pt(0, 0))
        self.write_rules()
        b.Save(self.board_file)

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
        # outline and edge
        edge_ok = self.cfg.get("edge_ok", {})
        for p in real:
            b = p.box()
            lim = edge_ok.get(p.addr, EDGE)
            if b[0] < lim - 1e-6 or b[1] < lim - 1e-6 or b[2] > W - lim + 1e-6 or b[3] > H - lim + 1e-6:
                problems += 1
                out.append(f"  EDGE: {p.ref} ({p.addr}) box {tuple(round(v, 2) for v in b)} is closer than {lim} mm to the outline")
        for p in real:
            for hx, hy in HOLES.values():
                if box_circle_dist(p.box(), hx, hy) < HOLE_PART_R - 1e-6:
                    problems += 1
                    out.append(f"  HOLE: {p.ref} within {HOLE_PART_R} mm of the hole at ({hx}, {hy})")
        n_ov = 0
        for i, p in enumerate(real):
            for q in real[i + 1:]:
                if overlap(p.box(), q.box(), -1e-6):
                    n_ov += 1
                    out.append(f"  OVERLAP: {p.ref} and {q.ref}")
        problems += n_ov
        exceptions = [f"{self.parts[a].ref} {lim} mm" for a, lim in edge_ok.items()]
        # fill
        area = sum(p.area() for p in real)
        usable = (W - 2 * EDGE) * (H - 2 * EDGE) - len(HOLES) * math.pi * HOLE_PART_R ** 2 / 4   # quarter discs inside the margin, roughly
        stats = {"parts": len(real), "fill_board": area / (W * H), "fill_usable": area / usable, "area": area}
        out.append(f"placement: {len(real)} parts + {len(HOLES)} holes + {len(self.fid_xy)} fiducials, all on top; "
                   f"{n_ov} courtyard overlaps; edge exceptions: {', '.join(exceptions) or 'none'}")
        out.append(f"fill: courtyards {area:.0f} mm2 = {100 * area / (W * H):.0f} % of the board, "
                   f"{100 * area / usable:.0f} % of the area inside the 3 mm margin and clear of the holes ({usable:.0f} mm2)")
        rs = ratsnest(self.placed, self.cfg.get("plane_nets", {"GND"}), set(self.cfg.get("pour_nets", ())))
        stats.update(rs["stats"])
        out += rs["lines"]
        congestion = rudy(rs["edges"], self.cfg["signal_layers"])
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
        """Room between this board's top and the board above (cfg "above": that board's folder name). A part has the full gap
        (BOARD_PITCH - BOARD_T) unless a through-hole pad of the board above lies within 1 mm of its box, where the tails under the
        board above take TAIL_BELOW. The seam sockets mate with the board above and are not counted. The top board: tallest only."""
        tall = sorted(((p.height(), p) for p in self.placed if p.how not in ("hole", "fiducial")), key=lambda t: -t[0])
        top = [f"{p.ref} {h:.1f}" for h, p in tall[:6]]
        above = self.cfg.get("above")
        if not above:
            return [f"heights: tallest {', '.join(top)} mm (top of the stack: the room above is the body's, see pcb/SPLIT.md)"]
        path = os.path.join(self.here, "..", above, "layouts", "default", "default.kicad_pcb")
        ub = pcbnew.LoadBoard(path)
        outl = pcbnew.SHAPE_POLY_SET()
        ub.GetBoardPolygonOutlines(outl)
        bb = outl.BBox()
        if abs(mm(bb.GetLeft()) - X0) > 0.05 or abs(mm(bb.GetWidth()) - W) > 0.05:
            return [f"heights: tallest {', '.join(top)} mm; the {above.upper()} board is not placed yet: run its layout script first"]
        tht = [rel(pd.GetPosition()) for fp in ub.GetFootprints() for pd in fp.Pads()
               if pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and fp.GetFieldByName("atopile_address").GetText() not in ("j_pd", "j_pc", "j_dc")]
        gap = BOARD_PITCH - BOARD_T
        over, worst = [], None
        for h, p in tall:
            if p.how == "seam" or h <= 1.6:
                continue
            b = p.box()
            under = any(b[0] - 1 <= x <= b[2] + 1 and b[1] - 1 <= y <= b[3] + 1 for x, y in tht)
            room = gap - (TAIL_BELOW if under else 0.0)
            margin = room - h
            if worst is None or margin < worst[0]:
                worst = (margin, p.ref, h, room)
            if margin < 0:
                over.append(f"{p.ref} {h:.1f} > {room:.2f}")
        return [f"heights: tallest {', '.join(top)} mm (seam sockets mate with the board above); gap to the {above.upper()} board "
                f"{gap:.2f} mm, {gap - TAIL_BELOW:.2f} under its through-hole tails; least margin {worst[0]:.2f} mm ({worst[1]} "
                f"{worst[2]:.1f} in {worst[3]:.2f})" + (f"; OVER: {', '.join(over)}" if over else "; none over")]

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

    def pictures(self, name):
        tmp = os.path.join(self.here, "build")
        os.makedirs(tmp, exist_ok=True)
        # a copy with the ratsnest drawn as lines on User.Drawings (kicad-cli does not draw the ratsnest)
        b = pcbnew.LoadBoard(self.board_file)
        for (net, (x1, y1), (x2, y2)) in self.rs["edges"]:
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
        run(["kicad-cli", "pcb", "export", "svg", "--layers", "Edge.Cuts,F.Cu,F.Courtyard,F.Fab,User.Drawings", "--mode-single",
             "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", svg, scratch])
        run(["inkscape", svg, "-o", os.path.join(self.here, name + ".png"), "-w", "2000", "-b", "white"])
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


def rudy(edges, signal_layers, cell=2.5):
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

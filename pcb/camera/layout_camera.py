#!/usr/bin/env python3
"""Lay out the camera board from the tables below: rules, placement on both sides, tracks, vias, pours, checks, pictures, order files.

    python3 layout_camera.py place      # design rules, every footprint's side, place and rotation, silkscreen texts, aux origin
    python3 layout_camera.py route      # REMOVES every track, via and zone and draws them again from the tables; fills the pours
    python3 layout_camera.py check      # KiCad DRC (all severities) by kind, and the checks DRC does not make (see check())
    python3 layout_camera.py pictures   # layout_top.png, layout_bottom.png, layout_3d.png
    python3 layout_camera.py fab        # fab/: Gerbers, drill, zip, BOM, placement; refuses while DRC shows an unconnected item or an error
    python3 layout_camera.py all        # place, route, check

Order of use:  ato build  ->  python3 outline_rect.py  ->  python3 layout_camera.py all  ->  python3 readback.py
               ->  python3 layout_camera.py pictures  ->  python3 layout_camera.py fab
outline_rect.py draws the outline and places and locks the module U1 and the holes H1, H2; this script takes their places
from the board and stops if the outline is not the one it expects (W, H below must equal outline_rect.py's).

The copper of this board belongs to this script: a track drawn by hand is lost on the next `route`. Change the tables.
Coordinates in the tables: mm from the outline's top-left corner, y down, seen from the top (the bottom side is not mirrored).
A point of a track is (x, y) or "REF.PAD" (that pad's centre, read from the board).
"""
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT_DIR = os.path.join(HERE, "layouts", "default")
BOARD_FILE = os.path.join(LAYOUT_DIR, "default.kicad_pcb")
PRO_FILE = os.path.join(LAYOUT_DIR, "default.kicad_pro")
DRU_FILE = os.path.join(LAYOUT_DIR, "default.kicad_dru")
FAB = os.path.join(HERE, "fab")
GERBER_DIR = os.path.join(FAB, "gerber")

X0, Y0 = 100.0, 100.0          # top-left corner of the outline (outline_rect.py)
W, H = 30.0, 26.0              # outline size (outline_rect.py)

# ---------------------------------------------------------------------------------------------
# Design rules: PCBWay 2-layer, 1 oz outer copper (their capabilities page, read 2026-12-05; ../PCBWAY.md): track 5 mil (0.127 mm), space 6 mil
# (0.152 mm), annular ring 0.15 mm, drill 0.30 mm. The nets' own clearance (net classes below) stays 0.2 mm, so the DRC holds the layout to more than PCBWay asks.
# ---------------------------------------------------------------------------------------------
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
    "min_text_height": 1.0,
    "min_text_thickness": 0.15,
    "solder_mask_to_copper_clearance": 0.0,
}
SOLDER_MASK_MIN_WIDTH = 0.1
NETCLASSES = [
    # name, clearance, track width, via diameter, via drill
    ("Default", 0.2, 0.25, 0.6, 0.3),
    ("Power", 0.2, 0.5, 0.8, 0.4),
]
# the module's supply (0.4 A peak) and the light's current path (65 mA): tracks of these nets are 0.5 mm or wider (checked)
POWER_NETS = ["+5V_VIS", "XIAO_5V", "CAM_LED_A", "CAM_LED_K"]
POWER_MIN_WIDTH = 0.5
DRU_TEXT = """(version 1)
# Custom design rules for the camera board, written by layout_camera.py (edit DRU_TEXT there, not here).
# Source: PCBWay capabilities, 2-layer, 1 oz (see ../PCBWAY.md): ring 0.15 mm, drill 0.30 mm; the net classes keep 0.2 mm clearance.

(rule "plated hole annular ring 0.2 mm"
    (constraint annular_width (min 0.2mm))
    (condition "A.Type == 'Pad' && A.Pad_Type == 'Through-hole'"))

(rule "via annular ring 0.15 mm"
    (constraint annular_width (min 0.15mm))
    (condition "A.Type == 'Via'"))

(rule "non-plated holes 0.5 mm or more"
    (constraint hole_size (min 0.5mm))
    (condition "A.Type == 'Pad' && A.Pad_Type == 'NPTH, mechanical'"))

(rule "silkscreen 0.15 mm from pads"
    (layer outer)
    (constraint silk_clearance (min 0.15mm))
    (condition "B.Type == 'Pad'"))
"""

# ---------------------------------------------------------------------------------------------
# Placement: reference -> (atopile address, side "F" or "B", x, y, rotation in degrees as KiCad shows it).
# U1, H1 and H2 are placed by outline_rect.py and are not in this table.
# ---------------------------------------------------------------------------------------------
FIXED = {"U1": "cam.xiao", "H1": "h1", "H2": "h2"}
PLACE = {
    # top side, in the strip between the top edge and the module: lead connector, four test pads, light connector
    "J1": ("cam.j_lead", "F", 11.6, 3.055, 0),      # top entry; pins 1..5 from the left, facing the module
    "TP1": ("cam.tp_5v_vis", "F", 18.2, 4.3, 0),
    "TP2": ("cam.tp_gnd", "F", 18.2, 1.6, 0),
    "TP3": ("cam.tp_rx", "F", 20.9, 4.3, 0),
    "TP4": ("cam.tp_tx", "F", 20.9, 1.6, 0),
    "J2": ("cam.j_led", "F", 26.6, 6.625, 0),       # side entry: the plug goes in from the top edge
    # bottom side, under the module's supply corner: diode and decoupling at pad 14
    "C1": ("cam.cv1", "B", 3.2, 12.79, 270),
    "C2": ("cam.cv2", "B", 5.7, 12.79, 270),
    "C3": ("cam.cv3", "B", 7.75, 11.9, 270),
    "D1": ("cam.d1", "B", 10.1, 9.26, 90),
    # bottom side, under the lead connector: the light's three resistors
    "R3": ("cam.rl1", "B", 8.3, 3.2, 90),
    "R4": ("cam.rl2", "B", 9.9, 3.2, 90),
    "R5": ("cam.rl3", "B", 11.5, 3.2, 90),
    # bottom side, under the test pads: the light's switch
    "R1": ("cam.rg_pd", "B", 18.05, 3.4, 180),
    "R2": ("cam.rg", "B", 18.05, 5.0, 0),
    "Q1": ("cam.q_led", "B", 21.5, 4.6, 0),
}
# Where the pads must end up (a guard against a wrong rotation of a mirrored part): "REF.PAD" -> (x, y)
EXPECT = {
    "C1.1": (3.2, 11.2), "C2.1": (5.7, 11.2), "C3.1": (7.75, 11.2), "D1.1": (10.1, 11.22), "D1.2": (10.1, 7.3),
    "R3.1": (8.3, 3.95), "R4.1": (9.9, 3.95), "R5.1": (11.5, 3.95), "R3.2": (8.3, 2.45),
    "R1.1": (18.8, 3.4), "R1.2": (17.3, 3.4), "R2.1": (17.3, 5.0), "R2.2": (18.8, 5.0),
    "Q1.1": (20.5625, 5.55), "Q1.2": (20.5625, 3.65), "Q1.3": (22.4375, 4.6),
    "J1.1": (9.6, 4.38), "J1.5": (13.6, 4.38), "J2.1": (27.6, 6.625), "J2.2": (25.6, 6.625),
    "U1.14": (4.717, 7.7), "U1.8": (19.957, 7.7), "U1.7": (19.957, 23.865),
}

# ---------------------------------------------------------------------------------------------
# Tracks: (net, width, layer, [points])
# ---------------------------------------------------------------------------------------------
SIG, GW, PW, BUS = 0.25, 0.3, 0.5, 0.8
YV = 5.6                       # the row of vias between the lead connector's pins and the module's pads 9..14
TRACKS = [
    # --- lead connector J1: each pin drops to a via in the row at y = YV
    ("+5V_VIS", PW, "F", ["J1.1", (9.6, YV)]),
    ("GND", GW, "F", ["J1.2", (10.6, YV)]),
    ("VIS_MOD_RX", SIG, "F", ["J1.3", (11.6, YV)]),
    ("VIS_MOD_TX", SIG, "F", ["J1.4", (12.6, YV)]),
    ("CAM_LED", SIG, "F", ["J1.5", (13.6, YV)]),
    # --- supply: +5V_VIS via -> D1 anode; D1 cathode -> C3, C2, C1 -> two vias -> module pad 14
    ("+5V_VIS", PW, "B", [(9.6, YV), (9.6, 7.3), "D1.2"]),
    ("XIAO_5V", BUS, "B", ["D1.1", (10.1, 11.2), "C3.1", "C2.1"]),
    ("XIAO_5V", BUS, "B", ["C2.1", (5.7, 10.1), (5.3, 9.7), (4.2, 9.7), (3.2, 10.7), "C1.1"]),
    ("XIAO_5V", 0.6, "F", [(4.2, 8.6), (4.2, 9.7)]),
    ("XIAO_5V", 0.6, "F", [(5.3, 8.6), (5.3, 9.7)]),
    # --- light: +5V_VIS -> R3, R4, R5 -> CAM_LED_A along the top edge -> J2 pin 1; J2 pin 2 -> Q1 drain
    ("+5V_VIS", PW, "B", [(9.6, YV), (9.6, 3.95)]),
    ("+5V_VIS", PW, "B", ["R3.1", "R4.1", "R5.1", (16.05, 3.95)]),      # on to the via of test pad TP1
    ("+5V_VIS", PW, "F", [(16.05, 3.95), (17.7, 3.95)]),
    ("CAM_LED_A", PW, "B", ["R3.2", "R4.2", "R5.2", (12.75, 1.2), (27.6, 1.2), "J2.1"]),
    ("CAM_LED_K", PW, "B", ["Q1.3", (24.6, 4.6), (25.6, 5.6), "J2.2"]),
    # --- light: gate
    ("CAM_LED", SIG, "B", [(13.6, YV), (14.2, 5.0), "R2.1"]),
    ("CAM_LED_G", SIG, "B", ["R2.2", (19.3, 5.0), (19.85, 5.55), "Q1.1"]),
    ("CAM_LED_G", SIG, "B", ["R2.2", "R1.1"]),
    # --- serial: RX to module pad 8 (via under the module) and test pad TP3; TX to pad 7 and test pad TP4
    ("VIS_MOD_RX", SIG, "B", [(11.6, YV), (11.6, 6.6), (12.0, 7.0), (19.0, 7.0), (19.957, 7.957), (19.957, 9.9)]),
    ("VIS_MOD_RX", SIG, "F", [(19.957, 9.9), (19.957, 8.5)]),
    ("VIS_MOD_RX", SIG, "F", ["TP3.1", (20.9, 5.7), (20.4, 6.2), (20.4, 7.2)]),
    ("VIS_MOD_TX", SIG, "B", [(12.6, YV), (12.6, 6.2), (12.9, 6.5), (21.7, 6.5), (22.3, 5.9)]),
    ("VIS_MOD_TX", SIG, "B", [(22.3, 5.9), (22.3, 19.057), (19.957, 21.4)]),
    ("VIS_MOD_TX", SIG, "F", [(19.957, 21.4), (19.957, 23.0)]),
    ("VIS_MOD_TX", SIG, "F", [(22.3, 5.9), (22.3, 2.3), (21.6, 1.6), "TP4.1"]),
    # --- ground: the module's ground pads and the connector's tabs to their vias (the pours join them as well)
    ("GND", GW, "F", [(7.257, YV), (7.257, 7.0)]),                      # module pad 13
    ("GND", GW, "F", [(6.245, 14.54), (7.515, 15.81)]),                 # module pad 18
    ("GND", GW, "F", [(10.05, 20.255), (8.6, 20.255)]),                 # module pad 24
    ("GND", GW, "F", [(14.337, 14.69), (14.337, 16.8)]),                # module pad 25 (thermal)
    ("GND", GW, "F", [(8.3, 1.855), (7.2, 2.0)]),                       # J1 left tab
    ("GND", GW, "F", [(14.9, 1.855), (16.2, 1.855), (17.6, 1.6)]),      # J1 right tab to test pad TP2
    ("GND", GW, "F", [(16.2, 1.855), (16.2, 2.6)]),
]

# Vias: (net, x, y, drill, diameter)
V6, V8 = (0.3, 0.6), (0.4, 0.8)
VIAS = [
    ("+5V_VIS", 9.6, YV) + V8, ("GND", 10.6, YV) + V6, ("VIS_MOD_RX", 11.6, YV) + V6,
    ("VIS_MOD_TX", 12.6, YV) + V6, ("CAM_LED", 13.6, YV) + V6,
    ("XIAO_5V", 4.2, 9.7) + V8, ("XIAO_5V", 5.3, 9.7) + V8,
    ("+5V_VIS", 16.05, 3.95) + V8,
    ("VIS_MOD_RX", 19.957, 9.9) + V6,
    ("VIS_MOD_TX", 22.3, 5.9) + V6, ("VIS_MOD_TX", 19.957, 21.4) + V6,
    ("GND", 7.257, YV) + V6, ("GND", 7.515, 15.81) + V6, ("GND", 4.975, 15.81) + V6, ("GND", 8.6, 20.255) + V6,
    ("GND", 14.337, 16.8) + V6, ("GND", 7.2, 2.0) + V6, ("GND", 16.2, 2.6) + V6, ("GND", 13.6, 2.6) + V6,
]

# Pours: ground on both layers over the whole board (0.3 mm inside the edge by the edge rule).
# "solid": pads joined without spokes (bottom: reflowed parts); "relief": thermal spokes on pads (top: the module's and the
# connector's ground pads may be soldered by hand).
ZONES = [
    ("GND top", "GND", "F", "relief"),
    ("GND bottom", "GND", "B", "solid"),
]
HOLE_KEEPOUT_R = 3.2           # no copper within this radius of a hole centre (M3 screw head 5.6 mm plus margin), as on the pack board
# ASSUMPTION (Seeed states no copper keep-out for this module, which has no antenna of its own, only a U.FL connector for an
# off-board antenna; it gives a 5.0 mm cable bend clearance round that connector and "away from ... large copper areas" for the
# antenna): no copper POUR on either layer inside the footprint's 5 mm circle round the U.FL connector. Tracks may cross it.
ANT_KEEPOUT_R = 5.0
UFL_LOCAL = (4.039, -1.631)    # U.FL centre in the module footprint's own coordinates (gen_xiao_fp.py)

# Fiducials (PCBWay assembly: 1.0 mm copper dot, 2.0 mm solder-mask opening, three per assembled side; both sides are fitted here).
# Places found by a search for spots 1.3 mm clear of every pad, track and via, 1.1 mm of every part outline and silkscreen, the antenna
# circle and the screw-head circles, and 1.5 mm of the edge (README "Fiducials"). They lie in the ground pour: a rule area keeps the pour
# 1.05 mm from the centre, so the mask opening shows bare board round the dot. A fiducial is a footprint without a net, left out of the
# BOM and the placement files. Top: only a strip 2 mm wide is free (lower right), so the three stand in a narrow triangle; bottom: an L.
FIDUCIALS = {"FID1": ("F", 26.5, 17.0), "FID2": ("F", 28.0, 21.0), "FID3": ("F", 26.5, 24.5),
             "FID4": ("B", 2.5, 18.0), "FID5": ("B", 2.5, 24.0), "FID6": ("B", 6.0, 24.0)}
FID_DOT, FID_OPENING = 1.0, 2.0

# Silkscreen: text put on the Value field of a footprint: reference -> (text, dx, dy, rotation)
LABELS = {
    "TP1": ("5V", -1.5, 0.0, 90), "TP2": ("0V", -1.5, 0.0, 90),
    "TP3": ("RX", 1.6, 0.0, 90), "TP4": ("TX", 1.6, 0.0, 90),
}
REFS_SHOWN = {}                # every reference is hidden (no room at 1.0 mm text height); the pictures and README name the parts

# Order files: parts soldered by hand, not in the assembly files
HAND_SOLDERED = {"U1": "the module (not an LCSC part)", "J2": "through hole"}
COMMENT = {   # Comment column of the BOM, by LCSC number (from the part lines in camera.ato)
    "C12891": "22uF 25V X5R 1206 CL31A226KAHNNNE",
    "C14663": "100nF 50V X7R 0603",
    "C2480": "SS14",
    "C20917": "AO3400A",
    "C22775": "100R 1% 0603",
    "C25803": "100k 1% 0603",
    "C160391": "BM05B-SRSS-TB(LF)(SN)",
    "C173752": "S2B-PH-K-S(LF)(SN)",
}


# =============================================================================================
def mm(v):
    return pcbnew.ToMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))


def rel(p):
    return (mm(p.x) - X0, mm(p.y) - Y0)


def addr_of(fp):
    return fp.GetFieldByName("atopile_address").GetText() if fp.HasFieldByName("atopile_address") else ""


def natural(ref):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ref)]


def load():
    if not os.path.exists(BOARD_FILE):
        sys.exit("board not found: " + BOARD_FILE + "\nRun `ato build` and outline_rect.py first.")
    board = pcbnew.LoadBoard(BOARD_FILE)
    ds = board.GetDesignSettings()
    if board.GetCopperLayerCount() != 2 or abs(mm(ds.GetBoardThickness()) - 1.6) > 1e-6:
        sys.exit("expected a 2-layer, 1.6 mm board")
    outl = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outl)
    bb = outl.BBox()
    got = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
    want = (X0, Y0, X0 + W, Y0 + H)
    if any(abs(a - b) > 0.06 for a, b in zip(got, want)):
        sys.exit(f"outline {got} is not the expected {want}: run outline_rect.py first (and keep its W, H equal to this script's)")
    fps = {fp.GetReference(): fp for fp in board.GetFootprints() if not fp.GetReference().startswith("FID")}
    table = dict(FIXED)
    table.update({r: v[0] for r, v in PLACE.items()})
    missing, extra = set(table) - set(fps), set(fps) - set(table)
    if missing or extra:
        sys.exit(f"footprints differ from the tables: missing {sorted(missing)}, not in the tables {sorted(extra)}")
    for ref, addr in table.items():
        if addr_of(fps[ref]) != addr:
            sys.exit(f"{ref} is {addr_of(fps[ref])!r} on the board, the table expects {addr!r}")
    return board, fps


def pad_xy(fps, name):
    ref, num = name.split(".")
    pads = [p for p in fps[ref].Pads() if p.GetNumber() == num]
    if len(pads) != 1:
        sys.exit(f"{name}: {len(pads)} pads of that number")
    return rel(pads[0].GetPosition())


def ufl_xy(fps):
    """U.FL centre on the board, from the module's place and rotation."""
    u = fps["U1"]
    a = math.radians(u.GetOrientationDegrees())
    ux, uy = rel(u.GetPosition())
    lx, ly = UFL_LOCAL
    return (ux + lx * math.cos(a) + ly * math.sin(a), uy - lx * math.sin(a) + ly * math.cos(a))


# ---------------------------------------------------------------------------------------------
def write_rules():
    with open(PRO_FILE) as f:
        pro = json.load(f)
    ds = pro.setdefault("board", {}).setdefault("design_settings", {})
    rules = ds.setdefault("rules", {})
    rules.update(RULES)
    rules["solder_mask_min_width"] = SOLDER_MASK_MIN_WIDTH
    d = ds.setdefault("defaults", {})
    d.update({"silk_line_width": 0.15, "silk_text_size_h": 1.0, "silk_text_size_v": 1.0, "silk_text_thickness": 0.15})
    ns = pro.setdefault("net_settings", {})
    template = dict(ns.get("classes", [{}])[0]) if ns.get("classes") else {}
    classes = []
    for i, (name, clr, tw, vd, vdr) in enumerate(NETCLASSES):
        c = dict(template)
        c.update({"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
                  "priority": 2147483647 if name == "Default" else i})
        classes.append(c)
    ns["classes"] = classes
    ns["netclass_patterns"] = [{"netclass": "Power", "pattern": n} for n in POWER_NETS]
    with open(PRO_FILE, "w") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")
    with open(DRU_FILE, "w") as f:
        f.write(DRU_TEXT)


def place():
    write_rules()
    board, fps = load()
    for ref, (addr, side, x, y, rot) in PLACE.items():
        fp = fps[ref]
        fp.SetLocked(False)
        if fp.IsFlipped() != (side == "B"):
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pt(x, y))
    for ref in FIXED:
        if fps[ref].IsFlipped():
            sys.exit(f"{ref} is on the bottom side: run outline_rect.py on a fresh build")
    bad = []
    for name, (x, y) in EXPECT.items():
        gx, gy = pad_xy(fps, name)
        if abs(gx - x) > 0.02 or abs(gy - y) > 0.02:
            bad.append(f"{name} at ({gx:.3f}, {gy:.3f}), expected ({x}, {y})")
    if bad:
        sys.exit("pads are not where the tables expect them (rotation of a part?):\n  " + "\n  ".join(bad))

    # silkscreen texts
    for ref, fp in fps.items():
        side_silk = pcbnew.B_SilkS if fp.IsFlipped() else pcbnew.F_SilkS
        r = fp.Reference()
        if ref in REFS_SHOWN:
            r.SetVisible(True)
        else:
            r.SetVisible(False)
        v = fp.Value()
        if ref in LABELS:
            text, dx, dy, rot = LABELS[ref]
            x, y = rel(fp.GetPosition())
            v.SetText(text)
            v.SetLayer(side_silk)
            v.SetVisible(True)
            v.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
            v.SetTextThickness(pcbnew.FromMM(0.15))
            v.SetPosition(pt(x + dx, y + dy))
            v.SetTextAngleDegrees(rot)
            v.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            v.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        elif v.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            v.SetVisible(False)
    # auxiliary origin at the outline's top-left corner (a build resets it): the order files count from it
    board.GetDesignSettings().SetAuxOrigin(pt(0, 0))
    board.Save(BOARD_FILE)
    nb = sum(1 for v in PLACE.values() if v[1] == "B")
    print(f"place: rules written; {len(PLACE)} footprints placed ({len(PLACE) - nb} on top, {nb} underneath), "
          f"{len(EXPECT)} pad positions as expected; U1, H1, H2 left where outline_rect.py put them")


# ---------------------------------------------------------------------------------------------
def circle_poly(cx, cy, r, n=48):
    s = pcbnew.SHAPE_POLY_SET()
    s.NewOutline()
    for i in range(n):
        a = 2 * math.pi * i / n
        s.Append(pcbnew.FromMM(X0 + cx + r * math.cos(a)), pcbnew.FromMM(Y0 + cy + r * math.sin(a)))
    return s


def add_fiducials(board, fps):
    """Remove any fiducial of an earlier run and add the ones in FIDUCIALS (each with its no-pour rule area)."""
    for fp in list(board.GetFootprints()):
        if fp.GetReference().startswith("FID"):
            board.RemoveNative(fp)
    for ref, (side, x, y) in FIDUCIALS.items():
        fp = pcbnew.FOOTPRINT(board)
        fp.SetReference(ref)
        fp.SetValue("Fiducial")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
        pad = pcbnew.PAD(fp)
        pad.SetNumber("")
        pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        pad.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(FID_DOT), pcbnew.FromMM(FID_DOT)))
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ls.AddLayer(pcbnew.F_Mask)
        pad.SetLayerSet(ls)
        pad.SetLocalSolderMaskMargin(pcbnew.FromMM((FID_OPENING - FID_DOT) / 2))
        fp.Add(pad)
        board.Add(fp)
        fp.SetPosition(pt(x, y))
        if side == "B":
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        k = pcbnew.ZONE(board)
        k.SetIsRuleArea(True)
        k.SetZoneName("no pour: " + ref)
        k.SetLayer(pcbnew.F_Cu if side == "F" else pcbnew.B_Cu)
        k.SetDoNotAllowCopperPour(True)
        k.SetDoNotAllowTracks(True)
        k.SetDoNotAllowVias(True)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        k.Outline().Append(circle_poly(x, y, FID_OPENING / 2 + 0.05))
        board.Add(k)


def route():
    write_rules()                       # before loading, so that the zone filler uses these rules
    board, fps = load()
    for t in list(board.GetTracks()):
        board.RemoveNative(t)
    for z in list(board.Zones()):
        board.RemoveNative(z)

    def net(name):
        n = board.FindNet(name)
        if n is None:
            sys.exit("net not on the board: " + name)
        return n

    layer = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}
    nseg = 0
    for name, width, lay, pts in TRACKS:
        xy = [pad_xy(fps, p) if isinstance(p, str) else p for p in pts]
        for a, b in zip(xy, xy[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pt(*a))
            t.SetEnd(pt(*b))
            t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(layer[lay])
            t.SetNet(net(name))
            board.Add(t)
            nseg += 1
    for name, x, y, drill, dia in VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(pt(x, y))
        v.SetDrill(pcbnew.FromMM(drill))
        v.SetWidth(pcbnew.FromMM(dia))
        v.SetNet(net(name))
        board.Add(v)
    for prio, (zname, name, lay, kind) in enumerate(ZONES):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer[lay])
        z.SetNet(net(name))
        z.SetZoneName(zname)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in ((0, 0), (W, 0), (W, H), (0, H)):
            ol.Append(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
        z.SetLocalClearance(pcbnew.FromMM(0.25))
        z.SetMinThickness(pcbnew.FromMM(0.25))
        if kind == "solid":
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        else:
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetThermalReliefGap(pcbnew.FromMM(0.25))
            z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(len(ZONES) - prio)
        board.Add(z)

    def rule_area(zname, cx, cy, r, tracks_too):
        k = pcbnew.ZONE(board)
        k.SetIsRuleArea(True)
        k.SetZoneName(zname)
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ls.AddLayer(pcbnew.B_Cu)
        k.SetLayerSet(ls)
        k.SetDoNotAllowCopperPour(True)
        k.SetDoNotAllowTracks(tracks_too)
        k.SetDoNotAllowVias(tracks_too)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        k.Outline().Append(circle_poly(cx, cy, r))
        board.Add(k)

    for ref in ("H1", "H2"):
        hx, hy = rel(fps[ref].GetPosition())
        rule_area("keep-out " + ref, hx, hy, HOLE_KEEPOUT_R, True)
    ux, uy = ufl_xy(fps)
    rule_area("no pour: antenna connector", ux, uy, ANT_KEEPOUT_R, False)

    add_fiducials(board, fps)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(BOARD_FILE)
    print(f"route: {nseg} track segments, {len(VIAS)} vias, {len(ZONES)} pours filled, 3 rule areas "
          f"(two holes r {HOLE_KEEPOUT_R} mm; no pour r {ANT_KEEPOUT_R} mm round the U.FL connector at ({ux:.2f}, {uy:.2f}))")


# ---------------------------------------------------------------------------------------------
def run_drc():
    """KiCad's DRC, all severities. Returns (violations by (severity, type), unconnected count, list of lines)."""
    out = os.path.join(HERE, "build", "drc.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    r = subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", out, BOARD_FILE],
                       capture_output=True, text=True)
    if not os.path.exists(out):
        sys.exit("kicad-cli pcb drc failed:\n" + r.stdout + r.stderr)
    with open(out) as f:
        rep = json.load(f)
    kinds = {}
    for v in rep.get("violations", []):
        k = (v.get("severity", "?"), v.get("type", "?"))
        kinds[k] = kinds.get(k, 0) + 1
    unconnected = len(rep.get("unconnected_items", []))
    return kinds, unconnected, rep


def box_poly(fp):
    """Courtyard of the footprint's own side where it has one, else its box without texts."""
    s = pcbnew.SHAPE_POLY_SET()
    for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = fp.GetCourtyard(lay)
        if c.OutlineCount():
            s.Append(c)
    if s.OutlineCount():
        return s
    b = fp.GetBoundingBox(False)
    s.NewOutline()
    for x, y in ((b.GetLeft(), b.GetTop()), (b.GetRight(), b.GetTop()), (b.GetRight(), b.GetBottom()), (b.GetLeft(), b.GetBottom())):
        s.Append(x, y)
    return s


def silk_report(board):
    """As ../pack/check_pack.py: KiCad's report names the wrong copy of a footprint (atopile gives every copy the same UUIDs),
    so the silk is measured here and each finding is put to its footprint."""
    clr, edge_clr = pcbnew.FromMM(0.15), pcbnew.FromMM(0.3)
    inner = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(inner)
    inner.Deflate(edge_clr, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.01))
    for silk_l, mask_l, side in ((pcbnew.F_SilkS, pcbnew.F_Mask, "top"), (pcbnew.B_SilkS, pcbnew.B_Mask, "bottom")):
        silk, pads = [], []
        for fp in board.GetFootprints():
            ref = fp.GetReference()
            for g in fp.GraphicalItems():
                if g.GetLayer() == silk_l:
                    silk.append((ref, f"{ref} drawing", g.GetEffectiveShape(silk_l)))
            for f in fp.GetFields():
                if f.IsVisible() and f.GetLayer() == silk_l:
                    silk.append((ref, f"{ref} text {f.GetText()!r}", f.GetEffectiveShape(silk_l)))
            for p in fp.Pads():
                if p.IsOnLayer(mask_l):
                    pads.append((ref, p.GetEffectiveShape(mask_l)))
        own, cross = {}, []
        for i, (oa, da, sa) in enumerate(silk):
            for ob, db, sb in silk[i + 1:]:
                if oa != ob and sa.Collide(sb, 0):
                    cross.append(f"silk on silk: {da} / {db}")
            for ob, sb in pads:
                if sa.Collide(sb, clr):
                    if oa == ob:
                        own[oa] = own.get(oa, 0) + 1
                    else:
                        cross.append(f"silk near a pad: {da} / pad of {ob}")
            bb = sa.BBox()
            corners = [(bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetLeft(), bb.GetBottom()),
                       (bb.GetRight(), bb.GetBottom())]
            if not all(inner.Contains(pcbnew.VECTOR2I(int(x), int(y))) for x, y in corners):
                cross.append(f"silk within 0.3 mm of the edge (or off the board): {da}")
        print(f"  silkscreen {side}: {sum(own.values())} places where a footprint's own silk is within 0.15 mm of its own pads: "
              + (", ".join(f"{k} {v}" for k, v in sorted(own.items(), key=lambda kv: natural(kv[0]))) or "none"))
        cross = sorted(set(cross))
        print(f"  silkscreen {side}: {len(cross)} other findings" + (":" if cross else ""))
        for c in cross:
            print("    " + c)


def fiducial_check(board, x0, y0, fids, dot, opening, keep_circles=()):
    """Measure every fiducial on the board file (not the table): per side the count; for each one the dot and opening size, that it is in the
    placement-file exclusions, and the distance from its centre to the nearest copper (pad, track, via, pour) of anything else, to the nearest
    part outline (courtyard, or the fab box) and silkscreen, to the board edge and to each circle in keep_circles (name, cx, cy, r: screw
    heads, antenna). Returns (problems, lines)."""
    lines, problems = [], 0
    found = {fp.GetReference(): fp for fp in board.GetFootprints() if fp.GetReference().startswith("FID")}
    if set(found) != set(fids):
        return 1, [f"FAIL  fiducials on the board {sorted(found)} differ from the table {sorted(fids)}"]
    outl = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outl)

    for ref in sorted(fids):
        fp = found[ref]
        side = "B" if fp.IsFlipped() else "F"
        cu = pcbnew.B_Cu if side == "B" else pcbnew.F_Cu
        sk = pcbnew.B_SilkS if side == "B" else pcbnew.F_SilkS
        cy_l = pcbnew.B_CrtYd if side == "B" else pcbnew.F_CrtYd
        c = fp.GetPosition()
        pads = list(fp.Pads())
        ok_attr = fp.IsExcludedFromBOM() and fp.IsExcludedFromPosFiles()
        size = pcbnew.ToMM(pads[0].GetSize(cu).x)
        mask = size + 2 * pcbnew.ToMM(pads[0].GetLocalSolderMaskMargin())
        copper, other = pcbnew.SHAPE_POLY_SET(), pcbnew.SHAPE_POLY_SET()
        for t in board.GetTracks():
            if t.IsOnLayer(cu):
                ps = pcbnew.SHAPE_POLY_SET()
                t.TransformShapeToPolygon(ps, cu, 0, pcbnew.FromMM(0.02), pcbnew.ERROR_INSIDE)
                copper.Append(ps)
        for q in board.GetFootprints():
            if q.GetReference() == ref:
                continue
            for p in q.Pads():
                if p.IsOnLayer(cu) or p.HasHole():
                    ps = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(ps, cu, 0, pcbnew.FromMM(0.02), pcbnew.ERROR_INSIDE)
                    copper.Append(ps)
            cyd = q.GetCourtyard(cy_l)
            if cyd.OutlineCount():
                other.Append(cyd)
            else:
                bb = q.GetBoundingBox(False)
                box = pcbnew.SHAPE_POLY_SET()
                box.NewOutline()
                for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
                    box.Append(x, y)
                if q.GetLayer() == cu:
                    other.Append(box)
            for g in q.GraphicalItems():
                if g.GetLayer() == sk:
                    ps = pcbnew.SHAPE_POLY_SET()
                    g.TransformShapeToPolygon(ps, sk, 0, pcbnew.FromMM(0.02), pcbnew.ERROR_INSIDE)
                    other.Append(ps)
            for f in q.GetFields():
                if f.IsVisible() and f.GetLayer() == sk:
                    bb = f.GetBoundingBox()
                    box = pcbnew.SHAPE_POLY_SET()
                    box.NewOutline()
                    for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())):
                        box.Append(x, y)
                    other.Append(box)
        pour = pcbnew.SHAPE_POLY_SET()
        for z in board.Zones():
            if not z.GetIsRuleArea() and z.IsOnLayer(cu):
                pour.Append(z.GetFilledPolysList(cu))

        def d(ps):
            if ps.OutlineCount() == 0:
                return 99.0
            return 0.0 if ps.Contains(c) else pcbnew.ToMM(math.sqrt(ps.SquaredDistance(c)))

        dc, do, dp = d(copper), d(other), d(pour)
        edge = pcbnew.ToMM(math.sqrt(min(outl.Outline(i).SquaredDistance(c, True) for i in range(outl.OutlineCount()))))
        cx, cy = pcbnew.ToMM(c.x) - x0, pcbnew.ToMM(c.y) - y0
        kc = [(n, math.hypot(cx - kx, cy - ky) - kr) for n, kx, ky, kr in keep_circles]
        good = (abs(size - dot) < 1e-6 and abs(mask - opening) < 1e-6 and ok_attr and dc >= opening / 2 + 0.1 and do >= opening / 2 + 0.05
                and dp >= opening / 2 and all(v >= 0 for _, v in kc))
        problems += 0 if good else 1
        lines.append(f"{'ok  ' if good else 'FAIL'}  {ref} {side} at ({cx:.2f}, {cy:.2f}): dot {size:g} mm, mask opening {mask:g} mm, out of BOM and placement file {ok_attr}; "
                     f"nearest other copper {dc:.2f} mm, pour {dp:.2f} mm, part outline or silk {do:.2f} mm, edge {edge:.2f} mm"
                     + "".join(f"; {n} {v:+.2f} mm outside" for n, v in kc))
    for side in ("F", "B"):
        n = sum(1 for fp in found.values() if fp.IsFlipped() == (side == "B"))
        lines.append(f"      {n} fiducial(s) on the {'top' if side == 'F' else 'bottom'} side")
    return problems, lines


def check():
    board, fps = load()
    problems = 0

    def result(ok, text):
        nonlocal problems
        if not ok:
            problems += 1
        print(("  ok    " if ok else "  FAIL  ") + text)

    print("KiCad DRC (kicad-cli pcb drc --severity-all):")
    kinds, unconnected, _ = run_drc()
    errors = sum(n for (sev, _), n in kinds.items() if sev == "error")
    warnings = sum(n for (sev, _), n in kinds.items() if sev == "warning")
    print(f"  {unconnected} unconnected items, {errors} errors, {warnings} warnings")
    for (sev, typ), n in sorted(kinds.items()):
        print(f"    {sev}: {typ} x {n}")
    result(unconnected == 0 and errors == 0, "no unconnected item, no error")

    print("Placement:")
    polys = {r: box_poly(fp) for r, fp in fps.items()}
    side = {r: ("B" if fp.IsFlipped() else "F") for r, fp in fps.items()}
    tht = {r for r, fp in fps.items() if any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) for p in fp.Pads())}
    refs = sorted(polys, key=natural)
    overlaps = []
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if side[a] == side[b]:
                pa, pb = polys[a], polys[b]
            elif a in tht or b in tht:
                # a through-hole part's pads (and a hole) take room on the other side too
                t, o = (a, b) if a in tht else (b, a)
                pa = pcbnew.SHAPE_POLY_SET()
                for p in fps[t].Pads():
                    p.TransformShapeToPolygon(pa, pcbnew.F_Cu, pcbnew.FromMM(0.2), pcbnew.FromMM(0.005), pcbnew.ERROR_OUTSIDE)
                pb = polys[o]
            else:
                continue
            inter = pa.CloneDropTriangulation()
            inter.BooleanIntersection(pb)
            if inter.OutlineCount() and inter.Area() > 1e6:      # more than 0.001 mm2
                bb = inter.BBox()
                overlaps.append(f"{a} / {b}: {mm(bb.GetWidth()):.2f} x {mm(bb.GetHeight()):.2f} mm")
    result(not overlaps, f"part outlines (courtyard, or the box where a footprint has none; per side; through-hole pads on both): "
           f"{len(overlaps)} overlaps" + "".join("\n          " + o for o in overlaps))
    outl = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outl)
    outside = []
    for r in refs:
        if r in ("H1", "H2"):
            continue            # the stock hole footprint's courtyard circle (r 3.5 mm) may pass the edge; the hole itself is checked by DRC
        out = polys[r].CloneDropTriangulation()
        out.BooleanSubtract(outl)
        if out.OutlineCount() and out.Area() > 1e6:
            bb = out.BBox()
            outside.append(f"{r} by {mm(bb.GetWidth()):.2f} x {mm(bb.GetHeight()):.2f} mm")
    # the module's courtyard includes the USB-C shell, which ends at the board edge (0.3 mm of courtyard margin beyond it)
    allowed = [o for o in outside if o.startswith("U1 ")]
    result(len(outside) == len(allowed), "outline: every part outline inside the board"
           + (f" (U1's courtyard margin at the USB end passes the edge: {allowed[0]})" if allowed else "")
           + "".join("\n          " + o for o in outside if o not in allowed))
    # the antenna connector's 5 mm circle: no part on top but the module, no pour on either layer
    ux, uy = ufl_xy(fps)
    circ = circle_poly(ux, uy, ANT_KEEPOUT_R)
    inside = []
    for r in refs:
        if r == "U1" or side[r] != "F":
            continue
        inter = polys[r].CloneDropTriangulation()
        inter.BooleanIntersection(circ)
        if inter.OutlineCount() and inter.Area() > 1e6:
            inside.append(r)
    result(not inside, f"antenna end: no top-side part inside the {ANT_KEEPOUT_R:g} mm cable circle round the U.FL connector "
           f"at ({ux:.2f}, {uy:.2f})" + (": " + ", ".join(inside) if inside else ""))
    pour_in = 0.0
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            if z.IsOnLayer(lay):
                f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(lay))
                c = circle_poly(ux, uy, ANT_KEEPOUT_R - 0.01)
                c.BooleanIntersection(f)
                pour_in += c.Area() / 1e12 if c.OutlineCount() else 0.0
    result(pour_in < 0.01, f"antenna end: {pour_in:.2f} mm2 of pour inside that circle (both layers)")
    # connectors at an edge, the USB end at the edge
    for ref, what, e in (("J1", "lead connector (top entry)", "top"), ("J2", "light connector (the plug goes in from this edge)", "top"),
                         ("U1", "module (USB-C end)", "left")):
        bb = polys[ref].BBox()
        d = {"left": mm(bb.GetLeft()) - X0, "top": mm(bb.GetTop()) - Y0,
             "right": X0 + W - mm(bb.GetRight()), "bottom": Y0 + H - mm(bb.GetBottom())}
        result(d[e] <= 0.5, f"{what} {ref}: its outline is {d[e]:.2f} mm from the {e} edge")
    tps = sorted((r for r in refs if r.startswith("TP")), key=natural)
    result(len({side[r] for r in tps}) == 1, f"test pads {', '.join(tps)}: all on the {'top' if side[tps[0]] == 'F' else 'bottom'} side")
    # decoupling at the module's 5 V pad
    px, py = pad_xy(fps, "U1.14")
    dist = {}
    for name in ("C1.1", "C2.1", "C3.1", "D1.1"):
        x, y = pad_xy(fps, name)
        dist[name] = math.hypot(x - px, y - py)
    result(max(dist.values()) <= 7.0, "pad centre to the centre of module pad 14 (5 V), in the board plane (the parts are on the other side, "
           "1.6 mm through the vias): " + ", ".join(f"{k} {v:.1f} mm" for k, v in dist.items()))

    print("Copper:")
    narrow, minw = [], {}
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            continue
        n, w = t.GetNetname(), mm(t.GetWidth())
        minw[n] = min(minw.get(n, 99), w)
        if w < (POWER_MIN_WIDTH if n in POWER_NETS else 0.2) - 1e-6:
            narrow.append(f"{n} {w:g} mm")
    result(not narrow, "track widths: " + ", ".join(f"{n} {minw[n]:g}" for n in sorted(minw)) + " mm at the narrowest"
           + f"; power nets ({', '.join(POWER_NETS)}) need {POWER_MIN_WIDTH} mm")
    ntr = sum(1 for t in board.GetTracks() if t.GetClass() != "PCB_VIA")
    nvia = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
    result(nvia == len(VIAS), f"{ntr} track segments, {nvia} vias on the board ({len(VIAS)} in the table)")
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            if z.IsOnLayer(lay):
                f = z.GetFilledPolysList(lay)
                print(f"        pour {z.GetZoneName()!r}: {f.Area() / 1e12:.0f} mm2 in {f.OutlineCount()} piece(s)")
    silk_report(board)
    print("Fiducials:")
    ux, uy = ufl_xy(fps)
    bad, lines = fiducial_check(board, X0, Y0, FIDUCIALS, FID_DOT, FID_OPENING,
                                [("screw head " + r, rel(fps[r].GetPosition())[0], rel(fps[r].GetPosition())[1], HOLE_KEEPOUT_R) for r in ("H1", "H2")]
                                + [("antenna circle", ux, uy, ANT_KEEPOUT_R)])
    for ln in lines:
        print("  " + ln)
    result(bad == 0, "fiducials: 1.0 mm dot, 2.0 mm opening, out of the parts and placement files, clear of copper, parts, silk, screw heads and the antenna circle")
    print(f"check: {problems} problem(s)")
    return problems


# ---------------------------------------------------------------------------------------------
def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("failed: " + " ".join(args) + "\n" + r.stdout + r.stderr)


def pictures():
    tmp = os.path.join(HERE, "build")
    os.makedirs(tmp, exist_ok=True)
    for name, layers in (("layout_top", "Edge.Cuts,F.Cu,F.Silkscreen,F.Fab,User.Drawings"),
                         ("layout_bottom", "Edge.Cuts,B.Cu,B.Silkscreen,B.Fab")):
        svg = os.path.join(tmp, name + ".svg")
        run(["kicad-cli", "pcb", "export", "svg", "--layers", layers, "--mode-single", "--page-size-mode", "2",
             "--exclude-drawing-sheet", "-o", svg, BOARD_FILE])
        run(["inkscape", svg, "-o", os.path.join(HERE, name + ".png"), "-w", "1400", "-b", "white"])
    run(["kicad-cli", "pcb", "render", "--side", "top", "--rotate", "-35,0,20", "--perspective", "--quality", "high",
         "--background", "opaque", "-w", "1600", "-h", "900", "-o", os.path.join(HERE, "layout_3d.png"), BOARD_FILE])
    print("pictures: layout_top.png, layout_bottom.png (seen from the top, not mirrored), layout_3d.png")


def fab():
    kinds, unconnected, _ = run_drc()
    errors = sum(n for (sev, _), n in kinds.items() if sev == "error")
    if unconnected or errors:
        sys.exit(f"fab: refused: DRC shows {unconnected} unconnected items and {errors} errors (run `check`)")
    board, fps = load()

    def field(fp, name):
        return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""

    def assembled(fp):
        return (re.fullmatch(r"C\d+", field(fp, "LCSC")) is not None and fp.GetReference() not in HAND_SOLDERED
                and not (fp.IsExcludedFromBOM() or fp.IsExcludedFromPosFiles() or fp.IsDNP()))

    if os.path.isdir(GERBER_DIR):
        shutil.rmtree(GERBER_DIR)
    os.makedirs(GERBER_DIR)
    run(["kicad-cli", "pcb", "export", "gerbers", "--layers",
         "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts", "--subtract-soldermask", "--no-x2",
         "--no-netlist", "--use-drill-file-origin", "-o", GERBER_DIR + os.sep, BOARD_FILE])
    run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "plot",
         "--excellon-units", "mm", "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate",
         "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", "-o", GERBER_DIR + os.sep, BOARD_FILE])
    with zipfile.ZipFile(os.path.join(FAB, "camera-gerber.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(GERBER_DIR)):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            with open(os.path.join(GERBER_DIR, name), "rb") as f:
                z.writestr(info, f.read(), zipfile.ZIP_DEFLATED)

    groups = {}
    for fp in fps.values():
        if assembled(fp):
            key = (field(fp, "LCSC"), fp.GetFPID().GetLibItemName().wx_str())
            groups.setdefault(key, []).append(fp.GetReference())
    with open(os.path.join(FAB, "camera-bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, fpname), refs in sorted(groups.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0])):
            w.writerow([COMMENT.get(lcsc, lcsc), ",".join(sorted(refs, key=natural)), fpname, lcsc])

    tmp = os.path.join(FAB, "kicad-pos.csv")
    run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
         "--use-drill-file-origin", "--exclude-dnp", "-o", tmp, BOARD_FILE])
    keep = {fp.GetReference() for fp in fps.values() if assembled(fp)}
    rows = []
    with open(tmp) as f:
        for r in csv.DictReader(f):
            if r["Ref"] in keep:
                rows.append([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm",
                             "Top" if r["Side"] == "top" else "Bottom", f"{float(r['Rot']) % 360:g}"])
    os.remove(tmp)
    missing = keep - {r[0] for r in rows}
    if missing:
        sys.exit("not in KiCad's position file: " + ", ".join(sorted(missing)))
    with open(os.path.join(FAB, "camera-cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in sorted(rows, key=lambda r: natural(r[0])):
            w.writerow(r)
    sys.path.insert(0, os.path.join(HERE, ".."))
    import pcbway_fab
    pcbway_fab.write(board, BOARD_FILE, FAB, "camera", os.path.join(FAB, "camera-gerber.zip"), dict(HAND_SOLDERED))
    ntop = sum(1 for r in rows if r[3] == "Top")
    print(f"fab/: {len(os.listdir(GERBER_DIR))} Gerber and drill files, camera-gerber.zip, camera-bom.csv ({len(groups)} lines, "
          f"{len(keep)} parts), camera-cpl.csv ({ntop} on top, {len(rows) - ntop} underneath); by hand, not in the assembly files: "
          + ", ".join(f"{r} ({why})" for r, why in sorted(HAND_SOLDERED.items())))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) == 2 else ""
    if cmd == "place":
        place()
    elif cmd == "route":
        route()
    elif cmd == "check":
        sys.exit(1 if check() else 0)
    elif cmd == "pictures":
        pictures()
    elif cmd == "fab":
        fab()
    elif cmd == "all":
        place()
        route()
        sys.exit(1 if check() else 0)
    else:
        sys.exit(__doc__)

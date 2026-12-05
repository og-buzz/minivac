#!/usr/bin/env python3
"""Lay out the pack board: design rules, placement of every footprint, tracks, vias, zones, zone fill.

Order of use:  ato build  ->  python3 outline_rect.py  ->  python3 layout_pack.py
               (then, as needed: python3 readback.py, python3 check_pack.py, python3 fab_pack.py)
outline_rect.py draws the outline and places and locks the holes h1 and h2; this script checks that the
outline is the one it expects and stops otherwise. Run it after every `ato build`: a build keeps the tracks,
vias and zones but not the zone fills' match with changed pads, and it resets the labels (README "Rebuild").

What it does, every run, from whatever state the board is in:
  * writes the design rules: the rule values and net classes into layouts/default/default.kicad_pro, and
    custom rules into layouts/default/default.kicad_dru (both from the RULES below, see README "Design rules");
  * moves every footprint to its place in PLACE (it stops if a footprint is missing, extra, or belongs to
    another atopile address than the table says);
  * sets the visible silkscreen texts: labels of the wire pads and test pads, references of the larger parts;
  * REMOVES EVERY TRACK, VIA AND ZONE ON THE BOARD and draws its own again: the copper of this board belongs to
    this script, so a track added by hand is lost on the next run (change the tables below instead);
  * removes the drawings an earlier run made (UUIDs kept in title-block comment 8, as outline_rect.py does with
    comment 9); since the holder was dropped (2026-12-05) it draws none;
  * fills the zones, saves, and prints the overlap check of the part outlines (courtyard where a footprint has
    one, its box otherwise).
Running it twice gives the same board (only the UUIDs of the new items differ).
"""
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT_DIR = os.path.join(HERE, "layouts", "default")
BOARD_FILE = os.path.join(LAYOUT_DIR, "default.kicad_pcb")
PRO_FILE = os.path.join(LAYOUT_DIR, "default.kicad_pro")
DRU_FILE = os.path.join(LAYOUT_DIR, "default.kicad_dru")

X0, Y0 = 100.0, 100.0          # top-left corner of the outline (outline_rect.py)
W, H = 56.5, 22.3              # outline size (outline_rect.py)
TAG_COMMENT = 7                # title-block comment 8: "layout_pack.py: <uuid>,<uuid>,..."
TAG_PREFIX = "layout_pack.py: "

# ---------------------------------------------------------------------------------------------
# Design rules: PCBWay 2-layer, 2 oz outer copper, with margin (README "Design rules"; ../PCBWAY.md has their figures and pages).
# The edge, hole-to-hole, text and mask lines keep the JLCPCB figures of the first layout (PCBWay figures for them were not read).
# ---------------------------------------------------------------------------------------------
RULES = {
    "min_clearance": 0.21,            # PCBWay 70 um outer row: 8 mil (0.203 mm) spacing
    "min_track_width": 0.21,          # PCBWay 70 um outer row: 7 mil (0.178 mm) track
    "min_via_diameter": 0.7,          # smallest via used: 0.2 mm hole + 2 x 0.25 mm ring
    "min_through_hole_diameter": 0.2,  # PCBWay: drill at least 0.20 mm (0.30 preferred); also the smallest drilled hole here
    "min_via_annular_width": 0.25,    # this board's 2 oz rule (PCBWay: ring at least 0.15 mm)
    "min_copper_edge_clearance": 0.3,  # JLCPCB: 0.2 mm copper to a routed edge
    "min_hole_clearance": 0.25,       # hole to copper of another net
    "min_hole_to_hole": 0.5,          # JLCPCB: 0.45 mm pad hole to pad hole, 0.2 mm via to via
    "min_silk_clearance": 0.0,        # silk to silk (silk to pads is in the .kicad_dru)
    "min_text_height": 1.0,           # JLCPCB: 1.0 mm text height
    "min_text_thickness": 0.15,       # JLCPCB: 0.15 mm silk line width
    "solder_mask_to_copper_clearance": 0.0,
}
SOLDER_MASK_MIN_WIDTH = 0.1           # JLCPCB: 0.10 mm solder mask bridge (green)
NETCLASSES = [
    # name, clearance, track width, via diameter, via drill
    ("Default", 0.21, 0.25, 0.85, 0.3),
    ("Power", 0.21, 0.5, 0.85, 0.3),   # power nets get their width from zones; the clearance stays 0.21 because
                                      # PACK- reaches U1 pins 0.25 mm from their neighbours
]
POWER_NETS = ["PACK+", "PACK-", "OUT+", "OUT-", "PROT_FET_MID", "PROT_SNS_OUT"]
DRU_TEXT = """(version 1)
# Custom design rules for the pack board, written by layout_pack.py (edit RULES / DRU_TEXT there, not here).
# Source: PCBWay capabilities, 2-layer, 2 oz (see README "Design rules" and ../PCBWAY.md); values with margin.

(rule "plated hole annular ring 0.2 mm"
    (constraint annular_width (min 0.2mm))
    (condition "A.Type == 'Pad' && A.Pad_Type == 'Through-hole'"))

(rule "via annular ring 0.25 mm"
    (constraint annular_width (min 0.25mm))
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
# Placement: reference -> (atopile address, x, y, rotation in degrees); x, y in mm from the
# outline's top-left corner, y down. Every footprint of the board is listed; the script stops
# if the board has one more or one less, or if a reference belongs to another address.
# ---------------------------------------------------------------------------------------------
XU, YU = 23.6, 10.0            # U1 centre
XF, YF = 37.0, 6.0             # fuse F1 centre (Littelfuse 0451015.MRL, 6.1 x 2.69 mm, pads 1.96 x 3.15 mm at +-2.455 mm)
PLACE = {
    # left end: the two power wires from the cells, hole h1 between them, test pads PACK+ and PACK-
    "W2": ("w_bpos", 2.4, 2.6, 0),        # B+
    "W1": ("w_bneg", 2.3, 19.6, 0),       # B-
    "H1": ("h1", 4.2, 11.0, 0),
    "TP6": ("tp_pack_pos", 2.3, 6.0, 0),
    "TP5": ("tp_pack_neg", 1.9, 15.65, 0),
    # sense wires along the top edge, S- C1 C2 S+ from the left
    "W7": ("w_sneg", 7.8, 1.2, 0),       # S-
    "W3": ("w_c1", 10.9, 1.2, 0),        # C1
    "W4": ("w_c2", 14.0, 1.2, 0),        # C2
    "W8": ("w_spos", 17.1, 1.2, 0),      # S+
    # cell-input filter resistors RIN (pad 1 up, at the wire pad)
    "R6": ("prot.rin0", 7.8, 5.6, 270),
    "R7": ("prot.rin1", 10.9, 5.6, 270),
    "R8": ("prot.rin2", 14.0, 5.6, 270),
    "R9": ("prot.rin3", 16.9, 5.6, 270),
    # cell-input filter capacitors CIN
    "C4": ("prot.cin_32", 15.55, 8.0, 180),
    "C3": ("prot.cin_21", 12.45, 8.0, 180),
    "C2": ("prot.cin_1g", 9.35, 7.95, 180),
    "C5": ("prot.cin_g0", 9.35, 10.0, 180),
    # the protector IC and its supply parts
    "U1": ("prot.u1", XU, YU, 0),
    "C1": ("prot.cavdd", 24.9, 4.2, 90),
    "C9": ("prot.cvdd", 22.2, 4.65, 0),
    "R17": ("prot.rvdd", 22.2, 2.7, 180),
    # current sense filter (SRP, SRN): the resistors right above the sense resistor
    "R13": ("prot.rs_p", 8.7, 14.6, 90),
    "R12": ("prot.rs_n", 10.4, 14.6, 90),
    "C8": ("prot.cs_p", 12.7, 13.09, 0),
    "C6": ("prot.cs_n", 16.4, 13.72, 0),
    "C7": ("prot.cs_pn", 18.85, 12.6, 270),
    # power path: sense resistor and the two MOSFETs
    "R14": ("prot.rsns", 9.2, 19.2, 0),
    "Q2": ("prot.q_dsg", 17.5, 19.1, 0),
    "Q1": ("prot.q_chg", 24.4, 19.1, 180),
    # gate drive, in the row between U1 and the MOSFETs
    "R4": ("prot.rgs_d", 15.0, 15.33, 180),
    "R2": ("prot.rdsg", 18.15, 15.33, 180),
    "D1": ("prot.d_chg", 24.0, 15.45, 0),
    "R1": ("prot.rchg", 27.4, 15.45, 0),
    "R3": ("prot.rgs_c", 29.0, 18.6, 270),
    "D2": ("prot.z_chg", 31.0, 19.0, 270),
    # configuration resistors right of U1
    "R5": ("prot.rhib", 29.25, 7.3, 180),
    "R15": ("prot.rts_pu", 29.25, 8.9, 0),
    "R16": ("prot.rts", 20.95, 15.2, 180),   # NTC thermistor: pad 1 (TS) right, pad 2 (PACK-) left; above the gap between Q2 and Q1, see README
    "R11": ("prot.rocd", 29.25, 12.1, 0),
    "R10": ("prot.rld", 29.25, 13.7, 0),
    # gate test pads
    "TP2": ("tp_dsg_g", 6.4, 15.7, 0),
    "TP1": ("tp_chg_g", 32.65, 14.6, 0),
    # the soldered pack fuse (README "The pack fuse")
    "F1": ("f1", XF, YF, 0),
    # right end: the lead to the main board, hole h2 between its two wires, test pads OUT+ and OUT-
    "W6": ("w_outpos", 54.2, 2.5, 0),     # OUT+
    "W5": ("w_outneg", 54.2, 19.5, 0),    # OUT-
    "H2": ("h2", 52.95, 11.0, 0),
    "TP4": ("tp_out_pos", 54.2, 6.0, 0),
    "TP3": ("tp_out_neg", 54.2, 16.0, 0),
}

# ---------------------------------------------------------------------------------------------
# Tracks: (net, width, layer "F" or "B", [points]); points in mm from the outline's corner.
# ---------------------------------------------------------------------------------------------
SIG, MID, LINK = 0.25, 0.3, 0.5
TRACKS = [
    # sense wires to the cell-input filter resistors
    ("PACK-_SNS", MID, "F", [(7.8, 1.2), (7.8, 4.85)]),
    ("CELL1", MID, "F", [(10.9, 1.2), (10.9, 4.85)]),
    ("CELL2", MID, "F", [(14.0, 1.2), (14.0, 4.85)]),
    ("PACK+_SNS", MID, "F", [(17.1, 1.2), (17.1, 3.4), (16.9, 3.8), (16.9, 4.85)]),
    # filtered cell inputs to U1 (nested, each turns right into its pin)
    ("PROT_VC0", SIG, "F", [(7.8, 6.35), (7.8, 10.975), (20.3, 10.975)]),
    ("PROT_VC0", SIG, "F", [(8.65, 10.0), (7.8, 10.0)]),
    ("PROT_VC1", SIG, "F", [(10.9, 6.35), (10.9, 10.325), (20.3, 10.325)]),
    ("PROT_VC1", SIG, "F", [(10.05, 7.95), (11.1, 7.95), (11.75, 8.0)]),
    ("PROT_VC2", SIG, "F", [(14.0, 6.35), (14.0, 9.675), (20.3, 9.675)]),
    ("PROT_VC2", SIG, "F", [(13.15, 8.0), (14.85, 8.0)]),
    ("PROT_VC3", SIG, "F", [(16.9, 6.35), (16.9, 9.025), (20.3, 9.025)]),
    ("PROT_VC3", SIG, "F", [(16.25, 8.0), (16.9, 8.0)]),
    ("PROT_VC3", SIG, "F", [(20.3, 7.725), (20.3, 9.025)]),          # VC5 and VC4 tied to VC3 at the pins
    ("PACK-", MID, "F", [(8.65, 7.95), (9.35, 9.03), (10.05, 10.0)]),  # C2 and C5 to their via
    # supply of U1
    # AVDD: C1 sits right of the supply parts (its ground pad in the quiet zone); the supply line crosses under the
    # VDD wall on the bottom layer: pin 2 -> via -> bottom track -> via -> C1 (see README "PACK+ route")
    # (2026-12-05) the via on the left of the pins moved to the right of pin 2's pad, under the IC body, so that the PACK+ strip's
    # lower edge does not step up at x 18.6; the bottom track crosses under the VDD wall and the top track goes up to C1
    ("PROT_AVDD", MID, "F", [(20.7, 7.08), (22.1, 7.08)]),
    ("PROT_AVDD", MID, "B", [(22.1, 7.08), (24.4, 7.08)]),
    ("PROT_AVDD", MID, "F", [(24.4, 7.08), (24.4, 5.0), (24.7, 4.9)]),
    ("PROT_VDD", MID, "F", [(21.2, 6.4), (21.2, 5.3), (21.5, 5.0), (21.5, 2.7)]),
    ("PACK+", 0.4, "F", [(22.95, 2.7), (22.95, 1.6)]),
    # U1 ground pins into the zone under U1
    ("PACK-", MID, "F", [(21.2, 11.625), (22.1, 11.625)]),
    ("PACK-", MID, "F", [(26.0, 11.625), (25.1, 11.625)]),
    ("PACK-", MID, "F", [(26.0, 9.025), (25.1, 9.025)]),
    ("PACK-", MID, "F", [(26.0, 7.075), (25.4, 7.075)]),
    ("PACK-", MID, "F", [(26.0, 6.425), (26.0, 7.075)]),   # pins 24 and 23 joined
    # configuration pins
    ("PROT_PRES", SIG, "F", [(26.9, 7.725), (27.7, 7.725), (28.15, 7.3)]),
    ("PACK+", 0.4, "F", [(30.0, 7.3), (30.0, 5.4)]),
    ("PROT_VTB", SIG, "F", [(26.9, 9.675), (27.55, 9.675), (28.1, 9.125), (28.5, 8.9)]),
    ("PROT_TS", SIG, "F", [(26.9, 10.325), (27.6, 10.325), (28.1, 10.5), (28.5, 10.5)]),
    ("PROT_TS", SIG, "F", [(30.0, 8.9), (30.85, 8.9), (30.85, 9.7), (28.5, 9.7), (28.5, 10.5)]),
    # TS to the thermistor R16 beside Q2: down through a via at (28.5, 10.5) and along the bottom layer (the thermistor has no
    # room for a top-layer track past U1's CHG and DSG tracks); the bottom quiet zone gives way to the track
    ("PROT_TS", SIG, "B", [(28.5, 10.5), (28.5, 15.3), (22.4, 15.3), (21.7, 16.25)]),
    ("PROT_TS", SIG, "F", [(21.7, 15.2), (21.7, 16.25)]),                         # R16 pad 1 to its via, below the pad
    ("PACK-", SIG, "F", [(20.2, 15.2), (20.45, 14.45), (21.9, 14.15), (21.9, 13.8)]),  # R16 pad 2 up into the top quiet zone
    ("PROT_OCDP", SIG, "F", [(26.9, 10.975), (27.6, 10.975), (27.6, 12.1), (28.5, 12.1)]),
    ("PROT_LD", SIG, "F", [(26.9, 12.925), (27.7, 12.925), (27.7, 13.7), (28.5, 13.7)]),
    ("PACK-", MID, "F", [(30.0, 11.3), (30.0, 12.1)]),
    ("PACK-", MID, "F", [(30.0, 11.3), (30.85, 11.3)]),
    ("OUT-", MID, "F", [(30.0, 13.7), (30.0, 14.8)]),
    # CHG gate: U1 CHG -> R1 parallel D1 -> gate of Q1; zener D2, R3 and TP1 on the gate
    ("PROT_CHG", MID, "F", [(26.65, 13.7), (26.65, 15.45)]),
    ("PROT_CHG", MID, "F", [(25.17, 15.45), (26.65, 15.45)]),
    ("PROT_CHG_G", MID, "F", [(22.83, 15.45), (22.83, 16.25), (32.65, 16.25), (32.65, 14.6)]),
    ("PROT_CHG_G", MID, "F", [(27.2, 16.25), (27.2, 17.195)]),
    ("PROT_CHG_G", MID, "F", [(28.15, 16.25), (28.15, 15.45)]),
    ("PROT_CHG_G", MID, "F", [(29.0, 16.25), (29.0, 17.85)]),
    ("PROT_CHG_G", MID, "F", [(31.0, 16.25), (31.0, 17.31)]),
    # DSG gate: U1 DSG -> R2 -> via, bottom layer to the gate of Q2 (boxed in by the power copper on top)
    # R4 and R2 moved left (2026-12-05) to leave the place above the gap between Q2 and Q1 to the thermistor R16
    ("PROT_DSG", MID, "F", [(20.3, 13.7), (19.75, 14.3), (18.9, 14.75), (18.9, 15.33)]),
    ("PROT_DSG_G", MID, "F", [(15.75, 15.33), (17.4, 15.33)]),
    ("PROT_DSG_G", MID, "F", [(16.6, 15.33), (16.6, 16.28)]),
    ("PROT_DSG_G", MID, "B", [(16.6, 16.28), (14.05, 16.3), (13.75, 16.6), (13.75, 21.2)]),
    ("PROT_DSG_G", MID, "F", [(13.75, 21.2), (14.7, 21.005)]),
    ("PROT_DSG_G", MID, "B", [(13.75, 16.6), (13.5, 16.85), (7.8, 16.85), (7.3, 16.75)]),      # to test pad TP2
    ("PROT_DSG_G", MID, "F", [(7.3, 16.75), (6.6, 16.15)]),
    ("PROT_SNS_OUT", MID, "F", [(14.25, 15.33), (14.25, 16.9), (14.7, 17.195)]),
    # current sense: Kelvin pair taken off the inner edges of the sense resistor's pads (into the 1.27 mm gap
    # between them), up to the 100 ohm filter resistors, then SRP and SRN side by side to U1;
    # C8, C6 to the quiet ground, C7 across the pair at the pins
    ("PACK-", MID, "F", [(8.3, 19.2), (8.8, 19.2), (8.8, 16.5), (8.7, 16.0), (8.7, 15.35)]),
    ("PROT_SNS_OUT", MID, "F", [(10.1, 19.2), (9.6, 19.2), (9.6, 16.5), (10.4, 15.7), (10.4, 15.35)]),
    ("PROT_SRP", SIG, "F", [(8.7, 13.85), (8.7, 12.275), (20.3, 12.275)]),
    ("PROT_SRP", SIG, "F", [(12.0, 13.09), (12.0, 12.275)]),
    ("PROT_SRN", SIG, "F", [(10.4, 13.85), (10.4, 13.9), (15.7, 13.9), (15.7, 12.925), (20.3, 12.925)]),
    ("PACK-", MID, "F", [(13.4, 13.09), (14.4, 13.09)]),
    ("PACK-", MID, "F", [(17.1, 13.72), (17.55, 14.3), (18.0, 14.3)]),
    # the quiet ground's one link to the power ground, at the B- pad (TI: "use BAT- as the mutual point")
    ("PACK-", MID, "B", [(9.35, 9.03), (9.35, 10.1)]),                # C2/C5 ground via to the bottom quiet zone
    ("PACK-", LINK, "B", [(8.8, 11.6), (6.6, 13.8), (3.0, 17.4), (2.4, 18.7)]),
    ("PACK-", 2.0, "B", [(2.3, 19.6), (4.6, 19.6)]),               # B- pad to the bottom copper under R14
]

# Vias: (net, x, y, drill, diameter)
V6, V8 = (0.3, 0.85), (0.3, 0.85)     # 0.3 mm hole (PCBWay: drill at least 0.20, 0.30 preferred), ring 0.275 mm (the board's 2 oz rule asks 0.25)
V_SMALL = (0.2, 0.7)                  # the five places where 0.85 does not fit (DRC clearance 0.21): 0.2 mm hole, ring 0.25 mm
VIAS = [
    # quiet ground (PACK- of U1 and its capacitors) to the bottom-layer quiet zone
    ("PACK-", 9.35, 9.03) + V_SMALL, ("PACK-", 14.4, 13.09) + V6, ("PACK-", 18.0, 14.3) + V_SMALL,
    ("PACK-", 30.85, 11.3) + V6,
    ("PROT_TS", 28.5, 10.5) + V6, ("PROT_TS", 21.7, 16.25) + V_SMALL,   # thermistor R16
    ("PACK-", 23.6, 8.3) + V6, ("PACK-", 23.6, 9.6) + V6, ("PACK-", 23.6, 11.8) + V6, ("PACK-", 23.6, 13.6) + V6,
    # DSG gate through the bottom layer
    ("PROT_DSG_G", 16.6, 16.28) + V_SMALL, ("PROT_DSG_G", 7.3, 16.75) + V_SMALL, ("PROT_DSG_G", 13.75, 21.2) + V6,
    # AVDD under the VDD wall
    ("PROT_AVDD", 22.1, 7.08) + V6, ("PROT_AVDD", 24.4, 7.08) + V6,
    # power ground B- to R14: the bottom-layer copper under them
    ("PACK-", 4.5, 19.4) + V6, ("PACK-", 4.5, 20.6) + V6, ("PACK-", 6.2, 21.4) + V6, ("PACK-", 7.9, 21.4) + V6,
    # OUT-: Q1 sources, R10, D2, R3 to the bottom layer; stitching under the fuse
    ("OUT-", 30.0, 14.8) + V6,
    ("OUT-", 27.95, 19.1) + V6, ("OUT-", 27.95, 20.3) + V6, ("OUT-", 27.95, 21.4) + V6,
    ("OUT-", 30.0, 21.3) + V6, ("OUT-", 32.4, 19.0) + V6, ("OUT-", 32.4, 20.2) + V6, ("OUT-", 32.4, 21.3) + V6,
] + [("OUT-", x, y) + V8 for x in (35.5, 38.0, 40.5, 43.0, 45.5) for y in (15.0, 17.5, 20.0)] + [
    ("OUT-", x, y) + V8 for x, y in ((48.5, 16.0), (48.5, 21.3), (51.0, 16.0), (51.0, 21.3))] + [
    # PACK+: top copper to the bottom-layer PACK+ zone
    ("PACK+", 19.4, 1.5) + V8, ("PACK+", 20.6, 1.5) + V8, ("PACK+", 25.0, 1.5) + V8,
    ("PACK+", 18.5, 4.4) + V8, ("PACK+", 19.9, 4.4) + V8,
    ("PACK+", 27.0, 1.5) + V8, ("PACK+", 29.0, 1.5) + V8, ("PACK+", 31.0, 1.5) + V8,
    ("PACK+", 27.6, 4.2) + V8, ("PACK+", 29.0, 4.2) + V8, ("PACK+", 31.0, 4.2) + V8,
    ("PACK+", 32.9, 3.2) + V8, ("PACK+", 32.9, 4.0) + V8, ("PACK+", 32.9, 7.0) + V8, ("PACK+", 34.5, 2.0) + V8, ("PACK+", 34.5, 8.2) + V8,
    ("PACK+", 4.6, 1.5) + V8, ("PACK+", 4.6, 4.5) + V8,
    # OUT+: stitching
    ("OUT+", 41.5, 3.5) + V8, ("OUT+", 41.5, 6.0) + V8, ("OUT+", 41.5, 8.5) + V8, ("OUT+", 44.0, 3.0) + V8, ("OUT+", 44.0, 6.0) + V8,
    ("OUT+", 44.0, 9.0) + V8, ("OUT+", 47.5, 3.0) + V8, ("OUT+", 47.5, 6.0) + V8, ("OUT+", 47.5, 9.0) + V8, ("OUT+", 49.6, 1.5) + V8,
]

# Zones: (name, net, layer, outline, kind); kind "power": 0.3 mm clearance, thermal spokes on through-hole
# pads (they are hand soldered), solid on SMD pads; kind "quiet": 0.25 mm, solid.
ZONES = [
    # top layer. PACK+ keeps 1.0 mm from the board edge, from the sense pads S-, C1, C2 and from PACK-, OUT+ and OUT- copper
    ("PACK+ left end", "PACK+", "F", [(1.0, 1.0), (5.95, 1.0), (5.95, 7.5), (1.0, 7.5)], "power"),
    ("PACK+ top strip", "PACK+", "F", [(18.3, 1.0), (27.0, 1.0), (27.0, 1.95), (20.75, 1.95), (20.75, 5.9), (17.65, 5.9),
                                       (17.65, 2.95), (18.3, 2.95)], "power"),
    ("PACK+ fuse", "PACK+", "F", [(26.8, 1.0), (36.2, 1.0), (36.2, 9.0), (32.4, 9.0), (32.4, 5.7), (28.2, 5.7),
                                  (28.2, 5.2), (26.8, 5.2)], "power"),
    ("OUT+ fuse", "OUT+", "F", [(37.2, 0.3), (56.2, 0.3), (56.2, 7.5), (49.6, 7.5), (49.6, 10.0), (37.2, 10.0)], "power"),
    ("OUT- fuse", "OUT-", "F", [(26.8, 17.8), (33.8, 17.8), (33.8, 14.6), (49.6, 14.6), (49.6, 14.5), (56.2, 14.5),
                                (56.2, 22.0), (26.8, 22.0)], "power"),
    ("FET_MID", "PROT_FET_MID", "F", [(15.5, 16.6), (26.5, 16.6), (26.5, 22.0), (15.5, 22.0)], "power"),
    ("SNS_OUT bridge", "PROT_SNS_OUT", "F", [(11.6, 17.0), (15.3, 17.0), (15.3, 20.35), (11.6, 20.35)], "power"),
    ("PACK- B- to R14", "PACK-", "F", [(0.3, 14.6), (4.9, 14.6), (4.9, 17.0), (8.45, 17.0), (8.45, 22.0), (0.3, 22.0)], "power"),
    ("PACK- quiet, under U1", "PACK-", "F", [(21.75, 4.15), (24.1, 4.15), (24.1, 3.9), (24.4, 3.9), (24.4, 3.0), (25.7, 3.0), (25.7, 14.0),
                                             (21.75, 14.0)], "quiet"),
    # bottom layer
    ("PACK+ bottom", "PACK+", "B", [(1.0, 1.0), (5.95, 1.0), (5.95, 3.05), (15.85, 3.05), (15.85, 2.4), (18.3, 2.4),
                                    (18.3, 1.0), (36.2, 1.0), (36.2, 9.0), (32.4, 9.0), (32.4, 6.6), (21.4, 6.6),
                                    (21.4, 8.9), (10.3, 8.9), (10.3, 8.2), (8.4, 8.2), (8.4, 8.9), (1.0, 8.9)], "power"),
    ("PACK- quiet, bottom", "PACK-", "B", [(8.4, 9.9), (22.4, 9.9), (22.4, 7.8), (31.3, 7.8), (31.3, 12.6), (28.6, 12.6),
                                           (28.6, 15.6), (8.4, 15.6)], "quiet"),
    ("OUT- bottom", "OUT-", "B", [(27.3, 16.9), (29.4, 16.9), (29.4, 14.2), (31.6, 14.2), (31.6, 14.6), (49.6, 14.6),
                                  (49.6, 14.5), (56.2, 14.5), (56.2, 22.0), (27.3, 22.0)], "power"),
    ("OUT+ bottom", "OUT+", "B", [(37.2, 0.3), (56.2, 0.3), (56.2, 7.5), (49.6, 7.5), (49.6, 10.0), (37.2, 10.0)], "power"),
    ("PACK- B- to R14, bottom", "PACK-", "B", [(4.0, 18.6), (9.6, 18.6), (9.6, 22.0), (4.0, 22.0)], "power"),
]
SPOKE = {"PACK+": 1.6}          # thermal spoke width per net, mm (default 1.2); PACK+ wider: B+ has room for two spokes per layer only
# Fiducials (PCBWay assembly: 1.0 mm copper dot, 2.0 mm solder-mask opening, three per assembled side; top side only here).
# Places found by a search for spots 1.3 mm clear of every pad, track and via, 1.1 mm of every part outline and silkscreen, 3.2 mm of the screw
# holes and 1.5 mm of the edge; none lies in a copper pour (README "Fiducials"). A fiducial is a footprint without a net, left out of the BOM
# and the placement files; a rule area keeps the pour 1.05 mm from its centre so that the mask opening shows bare board round the dot.
FIDUCIALS = {"FID1": ("F", 36.0, 10.5), "FID2": ("F", 41.5, 13.5), "FID3": ("F", 48.0, 13.5)}
FID_DOT, FID_OPENING = 1.0, 2.0
KEEPOUT_R = 3.2                # no copper within this radius of a hole centre (M3 screw head 5.6 mm plus margin)

LABELS = {   # silkscreen text: reference -> (text, dx, dy, rotation) from the footprint position
    "W2": ("B+", 2.9, 0.0, 0), "W1": ("B-", 0.0, -2.15, 0),
    "W7": ("S-", 0.0, 1.75, 0), "W3": ("C1", 0.0, 1.75, 0), "W4": ("C2", 0.0, 1.75, 0), "W8": ("S+", 0.0, 1.75, 0),
    "W6": ("OUT+", -3.9, 0.0, 0), "W5": ("OUT-", -3.9, 0.0, 0),
    "TP6": ("P+", 2.4, 0.0, 0), "TP5": ("P-", 0.0, -1.9, 0), "TP4": ("O+", -2.4, 0.0, 0), "TP3": ("O-", -2.4, 0.0, 0),
    "TP1": ("GC", 0.0, 2.0, 0), "TP2": ("GD", 0.0, -2.1, 0),
}
REFS_SHOWN = {"U1": (0.0, 0.0, 90), "F1": (0.0, -2.9, 0)}  # reference -> (dx, dy, rotation); the other references are hidden


def mm(v):
    return pcbnew.ToMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))


def addr_of(fp):
    return fp.GetFieldByName("atopile_address").GetText() if fp.HasFieldByName("atopile_address") else ""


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


def add_fiducials(board):
    """Remove any fiducial of an earlier run and add the ones in FIDUCIALS (each with its no-pour rule area)."""
    for fp in list(board.GetFootprints()):
        if fp.GetReference() in FIDUCIALS or fp.GetReference().startswith("FID"):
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
        lay = pcbnew.F_Cu if side == "F" else pcbnew.B_Cu
        k.SetLayer(lay)
        k.SetDoNotAllowCopperPour(True)
        k.SetDoNotAllowTracks(True)
        k.SetDoNotAllowVias(True)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        o = k.Outline()
        o.NewOutline()
        for i in range(32):
            a = 2 * math.pi * i / 32
            o.Append(pcbnew.FromMM(X0 + x + (FID_OPENING / 2 + 0.05) * math.cos(a)), pcbnew.FromMM(Y0 + y + (FID_OPENING / 2 + 0.05) * math.sin(a)))
        board.Add(k)


def main():
    if not os.path.exists(BOARD_FILE):
        sys.exit("board not found: " + BOARD_FILE)
    write_rules()                       # before loading, so the zone filler uses these rules
    board = pcbnew.LoadBoard(BOARD_FILE)
    ds = board.GetDesignSettings()
    if board.GetCopperLayerCount() != 2 or abs(mm(ds.GetBoardThickness()) - 1.6) > 1e-6:
        sys.exit("expected a 2-layer, 1.6 mm board")

    # the outline must be the one outline_rect.py draws
    box = board.ComputeBoundingBox(True)
    ob = (mm(box.GetLeft()), mm(box.GetTop()), mm(box.GetRight()), mm(box.GetBottom()))
    want = (X0, Y0, X0 + W, Y0 + H)
    if any(abs(a - b) > 0.06 for a, b in zip(ob, want)):
        sys.exit(f"outline {ob} is not the expected {want}: run outline_rect.py first (and keep its W, H equal to this script's)")

    # --- placement (fiducials of an earlier run are removed first: they are not in the table)
    for fp in list(board.GetFootprints()):
        if fp.GetReference().startswith("FID"):
            board.RemoveNative(fp)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    missing = set(PLACE) - set(fps)
    extra = set(fps) - set(PLACE)
    if missing or extra:
        sys.exit(f"footprints differ from the placement table: missing {sorted(missing)}, not in the table {sorted(extra)}")
    for ref, (addr, x, y, rot) in PLACE.items():
        fp = fps[ref]
        if addr_of(fp) != addr:
            sys.exit(f"{ref} is {addr_of(fp)!r} on the board, the table expects {addr!r}")
        if fp.IsFlipped():
            sys.exit(f"{ref} is on the bottom side")
        locked = fp.IsLocked()
        fp.SetLocked(False)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pt(x, y))
        fp.SetLocked(locked)

    # --- silkscreen texts
    for ref, fp in fps.items():
        r = fp.Reference()
        if ref in REFS_SHOWN:
            dx, dy, rot = REFS_SHOWN[ref]
            r.SetVisible(True)
            r.SetLayer(pcbnew.F_SilkS)
            r.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
            r.SetTextThickness(pcbnew.FromMM(0.15))
            r.SetPosition(pt(PLACE[ref][1] + dx, PLACE[ref][2] + dy))
            r.SetTextAngleDegrees(rot)
            r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        else:
            r.SetVisible(False)
        v = fp.Value()
        if ref in LABELS:
            text, dx, dy, rot = LABELS[ref]
            v.SetText(text)
            v.SetLayer(pcbnew.F_SilkS)
            v.SetVisible(True)
            v.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
            v.SetTextThickness(pcbnew.FromMM(0.15))
            v.SetPosition(pt(PLACE[ref][1] + dx, PLACE[ref][2] + dy))
            v.SetTextAngleDegrees(rot)
            v.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            v.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        elif v.GetLayer() == pcbnew.F_SilkS:
            v.SetVisible(False)

    # --- remove the copper of earlier runs (all of it: this script owns the board's copper) and our drawings
    for t in list(board.GetTracks()):
        board.RemoveNative(t)
    for z in list(board.Zones()):
        board.RemoveNative(z)
    tb = board.GetTitleBlock()
    old = tb.GetComment(TAG_COMMENT)
    old_ids = set(old[len(TAG_PREFIX):].split(",")) if old.startswith(TAG_PREFIX) else set()
    for item in list(board.GetDrawings()):
        if item.m_Uuid.AsString() in old_ids:
            board.RemoveNative(item)

    def net(name):
        n = board.FindNet(name)
        if n is None:
            sys.exit("net not on the board: " + name)
        return n

    layer = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}
    for name, width, lay, pts in TRACKS:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pt(*a))
            t.SetEnd(pt(*b))
            t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(layer[lay])
            t.SetNet(net(name))
            board.Add(t)
    for name, x, y, drill, dia in VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(pt(x, y))
        v.SetDrill(pcbnew.FromMM(drill))
        v.SetWidth(pcbnew.FromMM(dia))
        v.SetNet(net(name))
        board.Add(v)
    for prio, (zname, name, lay, poly, kind) in enumerate(ZONES):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer[lay])
        z.SetNet(net(name))
        z.SetZoneName(zname)
        ol = z.Outline()
        ol.NewOutline()
        for x, y in poly:
            ol.Append(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
        if kind == "power":
            z.SetLocalClearance(pcbnew.FromMM(0.3))
            z.SetMinThickness(pcbnew.FromMM(0.3))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
            z.SetThermalReliefGap(pcbnew.FromMM(0.5))
            z.SetThermalReliefSpokeWidth(pcbnew.FromMM(SPOKE.get(name, 1.2)))
        else:
            z.SetLocalClearance(pcbnew.FromMM(0.25))
            z.SetMinThickness(pcbnew.FromMM(0.25))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(len(ZONES) - prio)
        board.Add(z)
    # no copper round the two screw holes
    for ref in ("H1", "H2"):
        cx, cy = PLACE[ref][1], PLACE[ref][2]
        k = pcbnew.ZONE(board)
        k.SetIsRuleArea(True)
        k.SetZoneName("keep-out " + ref)
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ls.AddLayer(pcbnew.B_Cu)
        k.SetLayerSet(ls)
        k.SetDoNotAllowCopperPour(True)
        k.SetDoNotAllowTracks(True)
        k.SetDoNotAllowVias(True)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        ol = k.Outline()
        ol.NewOutline()
        for i in range(32):
            a = 2 * math.pi * i / 32
            ol.Append(pcbnew.FromMM(X0 + cx + KEEPOUT_R * math.cos(a)), pcbnew.FromMM(Y0 + cy + KEEPOUT_R * math.sin(a)))
        board.Add(k)

    add_fiducials(board)

    # --- no drawings since the holder was dropped; clear the tag of the old ones
    tb.SetComment(TAG_COMMENT, TAG_PREFIX)

    # --- fill and save
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    board.Save(BOARD_FILE)
    print(f"placed {len(PLACE)} footprints; {sum(len(p) - 1 for _, _, _, p in TRACKS)} track segments, "
          f"{len(VIAS)} vias, {len(ZONES)} zones, 2 keep-outs; zones filled")
    report(board, fps)
    bad, lines = fiducial_check(board, X0, Y0, FIDUCIALS, FID_DOT, FID_OPENING,
                                [("screw head " + r, PLACE[r][1], PLACE[r][2], KEEPOUT_R) for r in ("H1", "H2")])
    print("fiducials:")
    for ln in lines:
        print("  " + ln)
    if bad:
        sys.exit("fiducials: a check failed")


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
        kc = [(n, math.hypot(cx - kx, cy - ky) - kr - opening / 2) for n, kx, ky, kr in keep_circles]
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


def keepbox(fp):
    """The footprint's courtyard as a polygon set (both courtyard layers); its box without text if it has none
    (the supplier footprints draw their silk outline round the pads, so the box is that outline)."""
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


def report(board, fps):
    polys = {r: keepbox(fp) for r, fp in fps.items()}
    refs = sorted(polys)
    n = 0
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            inter = polys[a].CloneDropTriangulation()
            inter.BooleanIntersection(polys[b])
            if inter.OutlineCount() and inter.Area() > 1e6:      # more than 0.001 mm2
                bb = inter.BBox()
                print(f"overlap {a} {b}: {mm(bb.GetWidth()):.2f} x {mm(bb.GetHeight()):.2f} mm")
                n += 1
    outl = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outl)
    for r in refs:
        out = polys[r].CloneDropTriangulation()
        out.BooleanSubtract(outl)
        if out.OutlineCount() and out.Area() > 1e6:
            bb = out.BBox()
            print(f"outside the outline: {r} by {mm(bb.GetWidth()):.2f} x {mm(bb.GetHeight()):.2f} mm")
    print(f"{n} overlaps of part outlines")


if __name__ == "__main__":
    main()

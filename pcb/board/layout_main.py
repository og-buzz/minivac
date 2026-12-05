#!/usr/bin/env python3
"""Stage 1 of the main board's layout: stackup, design rules and the placement of every footprint.

    python3 layout_main.py place    set the 6-layer stackup, write the net classes and rules into the project
                                    (layouts/default/default.kicad_pro and default.kicad_dru), and place all
                                    footprints but the four holes (outline.py's) on both sides from the tables
                                    below; saves the board
    python3 layout_main.py check    read the board and print the checks (overlaps, outline, keep-outs,
                                    heights, decoupling distances, ratsnest, area per side), then run
                                    `kicad-cli pcb drc` and print what it found
    python3 layout_main.py pictures layout_top.png and layout_bottom.png
    python3 layout_main.py probe <dir>         scratch copy for a Freerouting routability probe (outside the repository)
    python3 layout_main.py probe-result <dir>  unrouted connections after the router has written <dir>/probe.ses

Order of use:  ato build  ->  python3 ../outline.py  ->  python3 layout_main.py place  ->  python3 layout_main.py check
`place` gives the same board however often it is run and from whatever arrangement the footprints are in
(it sets side, rotation and position of every footprint absolutely). It needs the outline (outline.py).

How placement works
  1. FIXED: the parts whose place decides whether the circuit or the robot works (connectors at their leads,
     fuses, ICs, inductors, bulk capacitors, shunt) have an absolute place, side and rotation in the table
     FIXED below, in KiCad millimetres (kicad_x = 150 - Y_robot, kicad_y = 150 - X_robot: front at the top).
  2. AUTO: every other footprint is placed by a deterministic greedy search, in the order of the table AUTO:
     each one goes to the free spot (0.25 mm grid, rotations 0/90/180/270, the sides it may use) where the
     weighted length of its connections to already placed pads is smallest. For a decoupling or power-stage
     part the connections that count are named in the table (its pad -> an IC pin), so it lands at that pin.
     A spot is free when the part's box clears every placed box on that side by GAP, stays EDGE_MARGIN inside
     the outline and clears the keep-outs (mounting bosses, the wire slots, the plug zones of the connectors) and the
     fan-out bands round the fine-pitch ICs (ESCAPE; only their decoupling may go there).
  3. HOLD (stage 6): a part of AUTO, or of neither table, named there takes the place given, at its own turn in that order
     (not first, as a FIXED part does), so that the parts placed after it see the same board as before.
Boxes: the courtyard where the footprint has one, else the footprint's own box (pads and drawings, no text)
grown by NO_COURTYARD_GROW. Through-hole pads block the other side as well.
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT_DIR = os.path.join(HERE, "layouts", "default")
# LAYOUT_BOARD=<path to a copy of the .kicad_pcb, with its .kicad_pro next to it> runs on a scratch copy instead
BOARD_FILE = os.environ.get("LAYOUT_BOARD", os.path.join(LAYOUT_DIR, "default.kicad_pcb"))
PRO_FILE = os.path.splitext(BOARD_FILE)[0] + ".kicad_pro"
DRU_FILE = os.path.splitext(BOARD_FILE)[0] + ".kicad_dru"
sys.path.insert(0, os.path.join(HERE, "..", "..", "cad"))
import layout as L  # noqa: E402  (cad/layout.py: bosses, wire slots, heights)

# ------------------------------------------------------------------------------------------------ numbers
EDGE_MARGIN = 1.0        # mm, part box to board edge (JLCPCB asks 0.3 for parts and 0.2 for copper; 1.0 leaves room for the edge copper rule)
GAP = 0.2                # mm, smallest gap between two part boxes on the same side
NO_COURTYARD_GROW = 0.1  # mm added round the box of a footprint without courtyard
BOSS_KEEP_R = L.INSERT_BOSS_D / 2 + 0.5     # 4.7 mm underneath: the boss under each mounting hole (dia 8.4) touches the board
SCREW_KEEP_R = 3.75                          # on top: an M3 pan or cap head (dia 5.5..6) plus 0.75 mm
WING_BOSS = [(46.0, 62.0), (46.0, -62.0)]   # outline.py marks "needs a boss here" on each wing: kept free for that boss
SLOT_MARGIN = 1.0        # mm round the deck's wire slots; since stage 2 the board has a cut-out over each slot (slot + 0.3, outline.py),
                         # so parts keep 0.7 mm from the cut-out's edge (JLCPCB asks 0.3 mm from a routed edge; copper keeps the 0.3 mm edge rule)
BOARD_TOP_Z = L.PCB_BOSS_Z1 + 1.6            # 61.2
TOP_ROOM = L.Z_FANTOP - BOARD_TOP_Z          # 12.3 mm board top to lid underside
BOTTOM_ROOM = L.PCB_BOSS_Z1 - L.Z_INLET      # 6.0 mm board underside to deck top
TOP_MAX_H = TOP_ROOM - 0.5                   # tallest allowed on top, mated plug included
BOTTOM_MAX_H = 3.5                           # tallest allowed underneath: leaves 2.5 mm of air above the deck
DECAP_MAX = 3.0          # mm, decoupling capacitor pad to IC supply pin: listed when over this
RES = 0.1                # mm, occupancy grid of the auto placement
GX0, GY0, GX1, GY1 = 74.0, 64.0, 226.0, 120.0   # grid extent (KiCad mm): the board is x 77.4..222.6, y 67.6..117


def K(X, Y):
    """Robot (X forward, Y left) -> KiCad (x, y), as outline.py."""
    return 150.0 - Y, 150.0 - X


HOLES = [K(x, y) for x, y in L.PCB_BOSS]                      # (118,110) (182,110) (128,78) (172,78)
WING_RES = [K(x, y) for x, y in WING_BOSS]                    # (88,104) (212,104)
SLOTS = []
for s_ in (1, -1):
    xa, ya = K(L.WIRE_X1, s_ * L.WIRE_Y0)
    xb, yb = K(L.WIRE_X0, s_ * L.WIRE_Y1)
    SLOTS.append((min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)))   # left (114,89,128,95), right (172,89,186,95)

# Plug and lead zones on the TOP side: where a mated plug lies over the board or something stands in front of the board. Rectangles (KiCad mm).
TOP_ZONES = {
    "XT30 plug and pack lead": (158.75, 105.6, 168.65, 117.0),    # the plug lies on the board from the receptacle face to the rear edge
    "left drive-motor plug": (98.5, 106.5, 105.3, 111.0),        # J6 opens toward +Y over the left wing
    "right drive-motor plug": (194.7, 106.5, 201.5, 111.0),      # J7 mirrored
    "forward-sensor carrier behind its window (Y = -20)": (164.0, 66.0, 176.0, 74.5),
    # J18 (JST S2P-VH, side entry) opens toward robot +Y: the mated VHR-2N housing (13.3 long, its face against the header's base
    # 2.5 mm ahead of the pin row, so it ends 15.8 mm from the pins) and 3 mm of straight 18 AWG wire lie on the board beyond the
    # header's courtyard (which ends 13.9 mm from the pins). Width: the housing's 7.86 mm, centred on the two pins.
    "fan power plug and lead": (137.2, 107.55, 142.0, 115.41),
}

# (stage 2) Areas kept free of AUTO-placed parts because the copper drawn by layout_route.py needs them: the charger's power-stage
# pours, vias and switch-node stubs underneath (only the FIXED capacitors and the inductor sit there). Rectangles (KiCad mm) per side.
RESERVED = {
    "B": [(167.4, 104.3, 176.7, 116.0),     # SYS / PGND / PMID pours of the BQ25798 and their via fields
          (171.3, 96.5, 173.45, 104.3),     # SW2 vias beside the inductor, between the XT30 peg and L2
          (163.5, 94.4, 170.6, 98.0),       # the Kelvin pair from the shunt's inner pad edges to the filter resistors
          (146.0, 104.4, 148.8, 107.6),     # VFAN via and stub to its 10 uF
          (116.9, 103.3, 125.9, 104.2),     # corridor of the brush motor's output MOT_B_A under the driver's pins to J5
          (106.8, 104.1, 110.4, 109.6)],    # corridor of the left drive motor's outputs from U6's pins toward J6
    "F": [(159.2, 113.7, 188.5, 116.6),     # the VBUS strip along the rear edge on top (behind H2, under the XT30's plug)
          # (stage 6) where the two test pads of spare channel 7 stood (TP16 at 117.863, 77.475 and TP17 at 117.863, 80.575, taken out
          # because MUX7_SCL could not be routed): their boxes with the gap, kept empty so that every part placed after them finds the
          # board as before and stays under its routed copper
          (116.268, 75.88, 119.458, 82.17)],
}

# Height when mated (connectors) or of the body, where the 3D model is missing or a mated plug adds height (mm).
# Sources: JST catalogues (VH "mounting height of 16.5 mm" for top entry; XH "assembled board height of 9.8 mm";
# PH side entry: body 5.05 from the model); SH vertical: header 4.25 from the model plus the plug, estimated 6.0.
HEIGHT_BY_PART = {
    "JST S2P-VH(LF)(SN)": 11.0, "JST B3B-XH-A(LF)(SN)": 9.8, "JST S2B-PH-K-S(LF)(SN)": 5.1,
    "JST BM03B-SRSS-TB(LF)(SN)": 6.0, "JST BM04B-SRSS-TB(LF)(SN)": 6.0, "JST BM05B-SRSS-TB(LF)(SN)": 6.0,
    "JST BM06B-SRSS-TB(LF)(SN)": 6.0, "JST BM07B-SRSS-TB(LF)(SN)": 6.0, "JST SM06B-SRSS-TB(LF)(SN)": 2.9,
    "AMASS XT30PW-M": 5.5, "Korean Hroparts Elec TYPE-C-31-M-12": 3.3, "Tag-Connect TC2030-IDC-NL": 0.0,
}
HEIGHT_BY_FP = {  # footprints whose model file is missing here: package height from the package name / data sheet class
    "SOT-583-8": 0.6, "LQFP-64_10x10mm_P0.5mm": 1.6, "Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm": 1.0,
    "VSSOP-10_3x3mm_P0.5mm": 1.1, "TSSOP-24_4.4x7.8mm_P0.65mm": 1.2, "SOT-23": 1.1,
    "TestPoint_Pad_1.5x1.5mm": 0.0, "MountingHole_3.2mm_M3": 0.0,
}

# ------------------------------------------------------------------------------------------------ placement tables
# FIXED: (atopile address, side, kicad x, kicad y, rotation in degrees). Comments say why.
FIXED = [
    # --- leads that leave at the board's edges (robot frame in brackets)
    # USB-C at the shell wall on the jack axis (325 deg): opening (footprint +y) turned to point radially out, front face on the edge.
    ("chg_in.j1", "F", 195.16, 85.49, 145),
    # XT30 for the pack lead: mating face toward the rear. It cannot sit at the rear edge (the H1/H2 bosses leave 6.6 of the 14.4 mm
    # it needs at |Y| > 27; nearer the centre the fan scroll is 2.2..6 mm behind the edge), so the plug lies on the board (TOP_ZONES)
    # and the lead leaves over the rear edge at Y = -14 (about 5 mm to the scroll). Pins: GND at kicad x 161.2, PACK+ at 166.2.
    ("pk.cn_pwr", "F", 161.28, 91.9, 180),
    # drive-motor connectors (side entry) at the steps of the outline, opening outward: the leads come forward between scroll and trays
    ("mot.port_l.j", "F", 108.44, 111.35, 270),
    ("mot.port_r.j", "F", 191.56, 111.35, 90),
    # thermistor and second-button leads (side entry, opening at the rear edge; 8.3 and 4.6..6.2 mm to the scroll behind)
    ("chg.j_ntc", "F", 125.6, 109.58, 180),
    ("vf.j_btn", "F", 132.3, 109.58, 180),
    # fan speed controller: signal (XH) and power (VH) at the rear edge, near the fan's wire notch (Y = 0)
    # fan power J18: JST S2P-VH side entry (layout stage 2; the top-entry B2P-VH stood 16.5 mm mated in a 12.3 mm bay). The plug may not
    # point rearward off the edge (the scroll wall is 2.2 mm behind it), so it opens toward robot +Y along the rear edge, left of the
    # XT30's plug, and its plug and lead lie on the board ("fan power plug and lead" in TOP_ZONES). Pins at kicad x 156.0, y 109.5/113.46.
    ("vf.j_fanpwr", "F", 156.0, 109.5, 270),
    ("vf.j_fansig", "F", 136.6, 102.8, 0),          # fan signal (XH, top entry, 9.8 mm mated) in front of J18's plug
    ("vf.cvf", "B", 147.41, 108.5, 270),
    ("r_vs_t", "B", 152.6, 102.9, 90), 
    # (stage 2) the BAT test pad and the BATP filter resistor underneath, left of the INA228's filter capacitor: BAT reaches them
    # through a pour under the XT30's body on top (layout_route.py), the shunt's BAT pad being boxed in by the INA228 and the FET
    ("chg.rbatp", "B", 156.4, 100.3, 90),          # BAT pad (2) up, into the BAT tap pour
    ("tp_bat", "B", 153.5, 99.4, 0),             # VSYS divider's top resistor: VSYS pad (1) inside csys5's VSYS pour underneath            # VFAN's 10 uF under the VFAN track (layout_route.py), VFAN pad (1) toward the fuse
    # (stage 2) test pads of the power nets where their copper is: PACK+ in front of the XT30's PACK+ pin, VBUS on the rear-edge
    # VBUS strip, VSYS beside the top SYS capacitors
    ("tp_vbus", "F", 186.5, 114.7, 0),
    ("vf.f1", "F", 150.6, 103.2, 180),              # fan fuse F3 (VSYS -> VFAN), on top (a holder until 2026-12-05); VSYS end (pad 1) toward the VSYS pour
    # leads through the left deck slot: brush motor (side entry, opening over the slot) with its bulk capacitor and driver beside it
    ("mot.j_brush", "F", 117.03, 102.55, 0),
    ("mot.ch_b.cbulk", "F", 125.02, 99.75, 0),
    ("mot.ch_l.cbulk", "F", 110.0, 100.6, 90),      # left drive motor's bulk capacitor, between the slot and J6
    # sensor leads through the left slot (vertical SH): drop sensors left and centre above it, bumpers and duct barometer at its end
    ("sns.j_dl", "F", 110.55, 85.05, 0),
    ("sns.j_dc", "F", 118.75, 85.05, 0),
    ("sns.j_bl", "F", 133.0, 91.25, 0),
    ("sns.j_br", "F", 133.0, 96.7, 0),
    ("sns.j_bd", "F", 133.95, 85.55, 0),
    # sensor leads through the right slot: drop sensor right and flow sensor, above it
    ("sns.j_dr", "F", 181.0, 80.25, 0),
    ("sns.j_flow", "F", 181.1, 85.65, 0),
    # front: forward distance sensor (lead under 8 cm) and camera lead, either side of the notch
    ("sns.j_tof", "F", 138.4, 76.6, 0),
    ("vf.j_cam", "F", 161.45, 77.35, 0),
    # charge-input fuse F1 beside the right slot, VBUS_RAW end (pad 1) up toward the receptacle
    ("chg_in.f1", "F", 190.8, 98.6, 270),
    # motor fuse F2 in the strip between the XT30 and H2; right drive motor's bulk capacitor beside it
    ("mot.f1", "F", 174.3, 101.75, 90),
    ("mot.ch_r.cbulk", "F", 181.9, 99.8, 0),
    # supervisor at the centre of the four bosses
    ("sup.u1", "F", 148.5, 92.5, 0),
    # always-on 3.3 V regulator in front of the supervisor (TPS62933 12.1: input capacitor at VIN/GND, inductor at SW, same layer)
    ("aon.u1", "F", 145.6, 80.0, 0),
    ("aon.l1", "F", 151.7, 79.1, 0),
    ("aon.cin_hf", "F", 143.0, 80.75, 270),          # 0.1 uF right at VIN/GND (pins 3, 4)
    ("aon.cin1", "F", 140.5, 82.0, 270),            # 10 uF beside it
    ("aon.cout1", "F", 151.25, 84.1, 180),          # 22 uF under the inductor, on the output side
    # switched 5 V regulator beside it, under the camera connector it feeds
    ("vis5.l1", "F", 162.6, 84.3, 180),
    ("vis5.u1", "F", 168.6, 84.3, 180),
    ("vis5.cin_hf", "F", 171.25, 83.8, 90),         # 0.1 uF right at VIN/GND
    ("vis5.cin1", "F", 173.85, 84.75, 90),          # 10 uF beside it
    # (stage 6) the bootstrap pair underneath changes places: the resistor R109 goes below U15's lower end, its pad 1 under the
    # spot where a via of V5_BST is clear on all layers (the via is in that pad: layout_route.py), and the capacitor C80 goes where the
    # resistor was, its V5_SW pad (2) beside the switch node's via (C80's place is in HOLD below). Stage 4 had the resistor at
    # (168.9, 83.6), beside pin 6, and the greedy search had put the capacitor at (168.755, 85.825).
    ("vis5.rbst", "B", 169.05, 85.9, 0),
    ("vis5.cout1", "F", 156.8, 85.75, 90),          # 22 uF at the inductor's output end
    # --- underneath
    # charger power stage (BQ25798 8.4.1 and Figure 8-21): IC, inductor and every capacitor on one side; SW1/SW2 reach the inductor
    # through vias under the IC; power pins (PMID, SW1, GND, SW2, SYS) face the inductor, VBUS pins face the rear, BAT pins face the
    # ship FET and the shunt
    # (layout stage 2) as BQ25798 Figure 8-21: the 0.1 uF PMID and SYS capacitors on the IC's side, perpendicular to its power-pin edge, PMID
    # and SYS pads at the pins and their ground ends joined back to the GND pin between them; the first 10 uF of each beside them, the same
    # way round; SW1/SW2 leave through vias under the IC to an inner-layer trace and come back up at the inductor beyond the capacitors.
    # The IC sits 3 mm further toward the rear than in stage 1 so that the first SYS 10 uF clears the XT30's locating peg and the
    # first BAT 10 uF fits between the IC and the ship FET.
    ("chg.u1", "B", 165.0, 109.0, 90),
    ("chg.l1", "B", 177.3, 100.9, 180),             # beyond the capacitor column, clear of the H2 boss and the right wire slot; SW2 pad (2) nearer
    ("chg.q1", "B", 164.5, 99.86, 90),              # ship FET between the shunt and the charger's BAT pins
    ("chg.csys_hf", "B", 168.75, 107.85, 0),        # 0.1 uF SYS (pad 1, at pin 25) to GND (8.4.1 item 1)
    ("chg.cpmid_hf", "B", 168.75, 110.15, 0),       # 0.1 uF PMID (pad 1, at pin 29) to GND; GND pin 27 joins both between them
    ("chg.csys1", "B", 170.44, 105.7, 0),           # first SYS 10 uF beside the 0.1 uF, the same way round (pad 1 toward the IC)
    ("chg.cpmid1", "B", 170.44, 112.3, 0),          # first PMID 10 uF
    ("chg.csys2", "B", 174.67, 107.58, 270),        # second SYS and PMID 10 uF in the column beyond, between the inductor and H2
    ("chg.cpmid2", "B", 174.67, 113.26, 270),
    ("chg.cbat1", "B", 164.5, 104.53, 180),         # BAT 10 uF between the IC and the ship FET, its BAT_IC pad (1) at pins 22/23 (8.4.1 item 5)
    ("chg.cbat2", "B", 158.8, 104.53, 180),
    ("chg.cvbus_hf", "B", 166.25, 112.4, 0),        # 0.1 uF at VBUS pins 2/3 (item 4)
    ("chg.creg", "B", 163.3, 112.65, 180),          # REGN at pin 5 (item 3)
    ("chg.cvbus1", "B", 160.2, 112.45, 270),        # first VBUS 10 uF at pins 8/9
    ("chg.cbtst1", "B", 163.4, 114.55, 0),          # bootstrap capacitors: BTST pad toward the pin, switch-node pad on the outside so
                                                    # that the 1.5 mm switch-node track can end on it (the class width)
    # (stage 4) the SW2 bootstrap capacitor C12 lies above the IC's top-left corner, BTST2 pad (1) toward pin 19, its switch-node pad
    # and via to the west: stage 3 had it left of the corner, beside pins 14 and 15, whose way out it blocked
    ("chg.cbtst2", "B", 160.7, 106.68, 180),        # (0.2 mm box gap to the BAT capacitors C8, C9 above it)
    # pack monitor: shunt right under the XT30's PACK+ pin; INA228 beside it, its sense pins toward the shunt (Kelvin)
    ("mon.rs", "B", 164.7, 95.5, 180),
    ("mon.u1", "B", 158.5, 96.5, 0),
    # (stage 2) the two input-filter resistors side by side just behind the shunt: the Kelvin pair leaves the shunt's inner pad edges
    # (BAT tap left, PACK+ tap right), runs as a pair to them, and the filtered pair goes on to IN+/IN- through the inner layer
    ("mon.rfn", "B", 167.62, 98.893, 270),          # BAT -> SENSE_N, the nearer one
    ("mon.rfp", "B", 169.49, 98.893, 270),          # PACK+ -> SENSE_P
    ("mon.cf", "B", 160.45, 99.75, 0),              # across IN+/IN- under the INA228's input pins: SENSE_P pad (1) on the left
    # motor drivers under their bulk capacitors (DRV8231A 8.5.1: bulk and bypass close; thermal pad to the ground planes)
    ("mot.ch_l.u", "B", 110.0, 100.6, 0),
    ("mot.ch_b.u", "B", 125.0, 99.75, 0),
    ("mot.ch_r.u", "B", 184.7, 100.2, 0),           # beside its bulk capacitor C67 (VM through vias), right of the charger's inductor
    # sounder under the front of the board (3.0 mm tall), I2C switch near the sensor connectors, gyro at the centre
    ("sup.bz1", "B", 150.0, 81.9, 0),
    ("sns.u2", "B", 137.0, 84.0, 0),
    ("sns.u3", "B", 150.0, 95.5, 0),
    # bay barometer on top at the left end of the left slot, far from the charger, regulators and drivers
    ("sns.u4", "F", 108.5, 91.5, 0),
]

# (stage 6) HOLD: parts of AUTO, or of neither table, that take the place given here instead of the place the greedy search would
# choose. Each is put down at its own turn in the order (a FIXED part is put down first, which changes what every later part sees),
# so the parts placed after it find the board as it was. Used to move one small part and to keep the others, whose copper is routed,
# exactly where they were. (address: side, kicad x, kicad y, rotation)
HOLD = {
    "vis5.cbst": ("B", 168.9, 83.75, 180),          # C80, moved in stage 6 (see vis5.rbst in FIXED)
    # MUX_RST went from pin 33 to pin 55 of the supervisor: without this line its pull-down R86 moves 0.04 mm
    "sns.r_rst_pd": ("F", 134.656, 72.513, 90),
    # the exchange of R109 and C80 at U15 would move these twelve, placed after them, by 0.003 to 0.5 mm (R90 and R95 to the other side)
    "vis5.cin2": ("B", 173.59, 84.3, 0),            # C82
    "vis5.rfbt": ("B", 165.033, 84.952, 0),         # R111
    "sns.r_dr_scl": ("B", 162.207, 83.091, 270),    # R76
    "sns.r_dr_sda": ("F", 159.323, 70.405, 0),      # R77
    "sns.r_fl_cs": ("B", 172.438, 86.958, 0),       # R80
    "sns.r_fl_cs_pu": ("B", 177.721, 81.846, 180),  # R79
    "sns.r_fl_int": ("B", 175.95, 86.845, 180),     # R81
    "sns.r_fl_mosi": ("B", 178.65, 86.402, 90),     # R83
    "sns.r_tof_scl": ("B", 114.433, 78.751, 0),     # R89
    "sns.r_tof_sda": ("B", 109.819, 86.465, 0),     # R90
    "sup.r_swclk": ("F", 113.375, 80.505, 270),     # R95
    "tp_5v_vis": ("F", 161.505, 72.975, 0),         # TP24
    # beside the place of the removed test pad TP17 (RESERVED): the reserved rectangle is not cell for cell the pad's box, and
    # without this line R116 moves 0.25 mm (and six parts placed after it by 0.001 to 0.003 mm)
    "sns.r_dis_pu": ("F", 115.429, 80.4, 270),      # R116
    # (review fixes, 2026-12-05) the thermistor lead's ESD clamp D3 and 100 ohm R23 (charger.ato), in the free pocket under the board
    # beside J2 pin 1 (the only free place within reach of the pin; found with the placer's own occupancy grid on the finished board)
    "chg.d_ntc": ("B", 125.0, 111.5, 270),          # D3, pin 1 0.9 mm below J2 pin 1
    "chg.r_ntc": ("B", 123.25, 113.5, 270),         # R23
    # the same fixes changed the nets of R63 pin 1 (+3V3_AON -> MOT_VREF_EN), of U17 pin 4 (-> SW_FAULT) and of J2 pin 1 (NTC -> NTC_LEAD),
    # which moves the placer's targets of these parts (and, through them, of the parts placed after them): each stays where it was
    "sns.u1": ("B", 137.571, 94.787, 0),            # U17
    "tp_ntc": ("F", 131.7, 106.258, 0),             # TP8
    "mot.rvr_t": ("B", 134.093, 103.699, 90),       # R63
    "r_scl_pu": ("B", 158.355, 81.721, 180),        # R38
    "r_sda_pu": ("B", 143.966, 107.461, 0),         # R39
    "sns.r_imu_cs": ("B", 144.081, 109.617, 0),     # R85
    "sup.r_led": ("B", 140.466, 112.876, 180),      # R92
    "sup.r_qon_pu": ("B", 136.557, 110.862, 0),     # R94
    "vf.d_thr": ("B", 166.835, 72.835, 180),        # D20
    # (fuses soldered again, 2026-12-05) the smaller fuse footprints at F1..F3 move the placer's targets of the parts placed by
    # connection to them (the charge input's TVS D1, the VSYS test pad TP14), and the room they free would draw two SYS capacitors (C21,
    # C22) 1 mm closer to the charger and, through those, six other parts: each stays where it was
    "chg_in.d1": ("B", 192.05, 101.035, 270),               # D1
    "tp_vsys": ("F", 178.8, 105.185, 0),                    # TP14
    "chg.csys3": ("F", 171.45, 109.1, 0),                   # C21
    "chg.csys4": ("F", 175.95, 110.6, 270),                 # C22
    "mot.port_r.d_blk": ("B", 199.07, 108.7, 180),          # D14
    "mot.port_r.rpd_enc": ("B", 189.5, 107.817, 90),        # R113
    "mot.port_r.rpu_a": ("B", 190.685, 114.958, 0),         # R58
    "mot.port_r.rpu_b": ("F", 189.754, 105.447, 0),         # R59
    "mot.port_r.rs_a": ("B", 169.545, 92.74, 90),           # R60
    "mot.port_r.rs_b": ("B", 169.564, 89.322, 90),          # R61
}

# ESCAPE: bands kept free round the pins of the fine-pitch ICs for their fan-out (address, side, grow, inner shrink or None,
# allowed: True = parts whose rule names the IC may sit in the band, or the list of the only parts that may).
ESCAPE = [
    ("sup.u1", "F", 1.8, None, True),     # LQFP-64: 1.8 mm round its pins on top (1.0 in stage 1; widened in stage 2 for the fan-out)
    ("sup.u1", "B", 1.5, 2.0, True),      # and underneath, the band under its pin rows (vias), its own capacitors allowed
    ("sns.u2", "B", 0.8, None, True),     # TSSOP-24 I2C switch
    ("chg.u1", "B", 0.9, None, ["chg.creg", "chg.cvbus_hf", "chg.cbtst1", "chg.cbtst2", "chg.cbatp", "chg.cbat1", "chg.cvbus1"]),   # BQ25798:
                                          # 0.9 mm round its pins kept for vias; only the capacitors that must sit at a pin go there
]                                         # (added after the first routability probe: see NOTES.md "Layout")

# AUTO: (atopile address, sides in order of preference, rule). Rules:
#   ("pins", [(own pad, other address, other pad, weight), ...])   cost = weighted distance between those pads
#   ("net",)                                                        cost = weighted distance to the nearest placed pad of each net
# Footprints in neither table are placed last by ("net",), bottom first, in address order.
def _pins(*t):
    return ("pins", list(t))


def _reg(p):
    """A TPS62933 stage (data sheet 12.1): input capacitors at VIN/GND and output capacitor at the inductor on the IC's side; the
    second input and output capacitors, bootstrap parts, soft start and the feedback divider (near FB, away from SW) on either side."""
    u = p + ".u1"
    return [   # cin_hf, cin1 and cout1 are in FIXED
        (p + ".rbst", ["F", "B"], _pins(("1", u, "6", 2.0))),
        (p + ".cbst", ["F", "B"], _pins(("2", u, "5", 2.0), ("1", p + ".rbst", "2", 2.0))),
        (p + ".rfbb", ["F", "B"], _pins(("1", u, "8", 2.0))),
        (p + ".rfbt", ["F", "B"], _pins(("2", u, "8", 2.0), ("1", p + ".l1", "2", 0.3))),
        (p + ".css", ["F", "B"], _pins(("1", u, "7", 2.0))),
        (p + ".cin2", ["F", "B"], _pins(("1", u, "3", 1.0), ("2", u, "4", 1.0))),
        (p + ".cout2", ["F", "B"], _pins(("1", p + ".l1", "2", 1.0))),
    ]


def _esd(a, conns):
    """An ESD array at its connector (TPD4E001 / ESD2CAN24 / TVS2200 layout guidelines: as close to the connector as possible)."""
    return (a, ["B", "F"], _pins(*[(own, ca, cp, 1.0) for own, ca, cp in conns]))


AUTO = (
    _reg("aon") + _reg("vis5") + [
    # pack monitor: supply capacitor at VS; filter resistors from the shunt's own pads to IN+/IN-, capacitor across IN+/IN- (INA228 10.1)
    ("mon.cvs", ["B"], _pins(("1", "mon.u1", "6", 3.0), ("2", "mon.u1", "7", 1.0))),
    # charger (BQ25798 8.4.1, in its order of priority): 0.1 uF PMID and SYS capacitors on the IC's side right at the pins, one 10 uF
    # beside each; REGN capacitor close; 0.1 uF at VBUS; BAT capacitors at BAT; the BTST capacitors may sit on the other side
    ("chg.cbatp", ["B"], _pins(("1", "chg.u1", "18", 3.0))),
    ("chg.cpmid3", ["F", "B"], _pins(("1", "chg.cpmid1", "1", 1.0))),   # third PMID 10 uF: on top above the PMID pour if no room underneath
    ("chg.csys3", ["B", "F"], _pins(("1", "chg.u1", "25", 1.0))),
    ("chg.csys4", ["B", "F"], _pins(("1", "chg.u1", "25", 1.0))),
    ("chg.csys5", ["B", "F"], _pins(("1", "chg.u1", "25", 1.0))),
    ("chg.rilim_bot", ["B"], _pins(("1", "chg.u1", "17", 2.0))),      # ILIM, PROG, TS dividers at their pins, away from SW1/SW2
    ("chg.rilim_top", ["B"], _pins(("2", "chg.u1", "17", 2.0))),
    ("chg.rprog", ["B"], _pins(("1", "chg.u1", "20", 2.0))),
    ("chg.rt2", ["B"], _pins(("1", "chg.u1", "16", 2.0))),
    ("chg.rt1", ["B"], _pins(("2", "chg.u1", "16", 2.0))),
    # sensing ICs' decoupling
    ("sns.c_mux", ["B"], _pins(("1", "sns.u2", "24", 3.0), ("2", "sns.u2", "21", 1.0))),
    ("sns.c_imu1", ["B"], _pins(("1", "sns.u3", "8", 3.0), ("2", "sns.u3", "6", 1.0))),
    ("sns.c_imu2", ["B"], _pins(("1", "sns.u3", "5", 3.0), ("2", "sns.u3", "6", 1.0))),
    ("sns.c_bar1", ["F", "B"], _pins(("1", "sns.u4", "1", 3.0), ("2", "sns.u4", "3", 1.0))),
    ("sns.c_bar2", ["F", "B"], _pins(("1", "sns.u4", "6", 3.0), ("2", "sns.u4", "5", 1.0))),
    # supervisor decoupling at pins 6..9 (DS13560 Figure 15: as close as possible, "or below the pins on the underside")
    ("sup.c_vdd_a", ["B", "F"], _pins(("1", "sup.u1", "8", 3.0), ("2", "sup.u1", "9", 3.0))),
    ("sup.c_vref", ["B", "F"], _pins(("1", "sup.u1", "7", 3.0), ("2", "sup.u1", "9", 1.0))),
    ("sup.c_vdd_b", ["B", "F"], _pins(("1", "sup.u1", "8", 2.0), ("2", "sup.u1", "9", 1.0))),
    ("sup.c_nrst", ["B", "F"], _pins(("1", "sup.u1", "12", 2.0))),
    ("sup.c_cc1", ["B", "F"], _pins(("1", "sup.u1", "18", 2.0))),      # ADC filter capacitors at their pins
    ("sup.c_cc2", ["B", "F"], _pins(("1", "sup.u1", "29", 2.0))),
    ("c_vs", ["B", "F"], _pins(("1", "sup.u1", "23", 2.0))),
    ("r_vs_b", ["B", "F"], _pins(("1", "c_vs", "1", 1.0))),
    # motor drivers (DRV8231A 8.5.1): VM capacitors as close as possible; IPROPI resistor and VREF capacitor at their pins
    ] + [x for ch in ("l", "r", "b") for x in (
        (f"mot.ch_{ch}.cvm1", ["B"], _pins(("1", f"mot.ch_{ch}.u", "5", 3.0), ("2", f"mot.ch_{ch}.u", "7", 2.0))),
        (f"mot.ch_{ch}.cvm2", ["B"], _pins(("1", f"mot.ch_{ch}.u", "5", 2.0), ("2", f"mot.ch_{ch}.u", "7", 1.0))),
        (f"mot.ch_{ch}.cvref", ["B"], _pins(("1", f"mot.ch_{ch}.u", "4", 2.0))),
        (f"mot.ch_{ch}.ripropi", ["B"], _pins(("1", f"mot.ch_{ch}.u", "1", 2.0))),
        (f"mot.ch_{ch}.rpd1", ["B"], _pins(("1", f"mot.ch_{ch}.u", "3", 1.0))),
        (f"mot.ch_{ch}.rpd2", ["B"], _pins(("1", f"mot.ch_{ch}.u", "2", 1.0))),
    )] + [
    # motor current readings: RC filter at the supervisor's ADC pins (17 left, 24 right, 31 brush)
    ("mot.ch_l.cf", ["B", "F"], _pins(("1", "sup.u1", "17", 2.0))),
    ("mot.ch_r.cf", ["B", "F"], _pins(("1", "sup.u1", "24", 2.0))),
    ("mot.ch_b.cf", ["B", "F"], _pins(("1", "sup.u1", "31", 2.0))),
    ("mot.ch_l.rf", ["B", "F"], _pins(("2", "mot.ch_l.cf", "1", 1.0))),
    ("mot.ch_r.rf", ["B", "F"], _pins(("2", "mot.ch_r.cf", "1", 1.0))),
    ("mot.ch_b.rf", ["B", "F"], _pins(("2", "mot.ch_b.cf", "1", 1.0))),
    # ESD arrays and clamps at their connectors
    _esd("chg_in.desd", [("1", "chg_in.j1", "A5"), ("2", "chg_in.j1", "B5")]),
    ("chg_in.d1", ["F", "B"], _pins(("4", "chg_in.f1", "2", 1.0))),     # TVS2200 on VBUS, after the fuse (charger side)
    ("chg.cvbus2", ["B"], _pins(("1", "chg_in.d1", "4", 1.0))),     # (stage 2) second VBUS 10 uF and the RC snubber at the TVS,
    ("chg.rsnub", ["B"], _pins(("1", "chg_in.d1", "4", 1.0))),      # on the VBUS path from the fuse
    ("chg.csnub", ["B"], _pins(("1", "chg.rsnub", "2", 1.0))),
    _esd("sns.u6", [("1", "sns.j_tof", "3"), ("3", "sns.j_tof", "4"), ("4", "sns.j_tof", "6"), ("6", "sns.j_tof", "5")]),
    _esd("sns.u7", [("1", "sns.j_dl", "3"), ("3", "sns.j_dl", "4"), ("4", "sns.j_dc", "4"), ("6", "sns.j_dc", "3")]),
    _esd("sns.u8", [("1", "sns.j_dr", "3"), ("3", "sns.j_dr", "4"), ("4", "sns.j_flow", "4"), ("6", "sns.j_flow", "3")]),
    _esd("sns.u9", [("1", "sns.j_flow", "5"), ("3", "sns.j_flow", "6"), ("6", "sns.j_flow", "7")]),
    _esd("sns.u5", [("1", "sns.j_bl", "3"), ("3", "sns.j_br", "3"), ("4", "sns.j_bd", "4"), ("6", "sns.j_bd", "3")]),
    _esd("vf.u_esd", [("1", "vf.j_cam", "1"), ("3", "vf.j_cam", "3"), ("4", "vf.j_cam", "5"), ("6", "vf.j_cam", "4")]),
    _esd("vf.d2", [("1", "vf.j_fansig", "2"), ("2", "vf.j_fansig", "3")]),
    _esd("vf.d3", [("1", "vf.j_btn", "1")]),
    ("sns.c_esd", ["B", "F"], _pins(("1", "sns.u5", "5", 2.0))),
    ("sns.c_esd6", ["B", "F"], _pins(("1", "sns.u6", "5", 2.0))),
    ("sns.c_esd7", ["B", "F"], _pins(("1", "sns.u7", "5", 2.0))),
    ("sns.c_esd8", ["B", "F"], _pins(("1", "sns.u8", "5", 2.0))),
    ("sns.c_esd9", ["B", "F"], _pins(("1", "sns.u9", "5", 2.0))),
    ("vf.cesd", ["B", "F"], _pins(("1", "vf.u_esd", "5", 2.0))),
    # charge input: CC resistors at the receptacle
    ("chg_in.rcc1", ["B", "F"], _pins(("1", "chg_in.j1", "A5", 1.0))),
    ("chg_in.rcc2", ["B", "F"], _pins(("1", "chg_in.j1", "B5", 1.0))),
    ("chg_in.rsns1", ["B", "F"], _pins(("1", "chg_in.j1", "A5", 1.0))),
    ("chg_in.rsns2", ["B", "F"], _pins(("1", "chg_in.j1", "B5", 1.0))),
    # fan: VFAN capacitor at the fan connector, telemetry buffer and its supply capacitor
    ("vf.u_tlm", ["B", "F"], ("net",)),
    ("vf.cbuf", ["B", "F"], _pins(("1", "vf.u_tlm", "5", 3.0))),
    # sensor-rail switch (TPS2553) and encoder-supply switches with their input capacitors
    ("sns.u1", ["B", "F"], ("net",)),
    ("sns.cin1", ["B", "F"], _pins(("1", "sns.u1", "1", 3.0))),
    ("sns.cout2", ["B", "F"], _pins(("1", "sns.u1", "6", 3.0))),
    ("sns.cout1", ["B", "F"], _pins(("1", "sns.u1", "6", 2.0))),
    ("sns.rilim", ["B", "F"], _pins(("1", "sns.u1", "5", 2.0))),
    ("mot.port_l.u_sw", ["B", "F"], _pins(("6", "mot.port_l.j", "4", 1.0))),
    ("mot.port_r.u_sw", ["B", "F"], _pins(("6", "mot.port_r.j", "4", 1.0))),
    ("mot.port_l.cin_sw", ["B", "F"], _pins(("1", "mot.port_l.u_sw", "1", 3.0))),
    ("mot.port_r.cin_sw", ["B", "F"], _pins(("1", "mot.port_r.u_sw", "1", 3.0))),
    # test pads, debug pads, status lights and the button: on top (reachable from one side with the lid off)
    ("sup.j_dbg", ["F"], ("net",)),     # Tag-Connect, on top (reachable with the lid off), near the supervisor's debug pins
    ("tp_vsys", ["F"], _pins(("1", "mot.f1", "1", 1.0))),
    # (stage 2) the PACK+ and BAT test pads go UNDERNEATH, beside their copper: on top every spot near the XT30 and the shunt is taken
    # (the XT30's body and plug, the 5 V regulator, the VSYS strip); they are for bring-up with the board out of the robot
    ("tp_pack_pos", ["B"], _pins(("1", "pk.cn_pwr", "2", 1.0))),
    ] + [(a, ["F"], ("net",)) for a in (
        "sup.tp_dbg_tx", "sup.tp_dbg_rx", "sup.tp_dbg_gnd", "sup.tp_nrst", "sup.tp_nrst_gnd",
        "tp_3v3_aon", "tp_5v_vis", "tp_gnd1", "tp_gnd2",
        "tp_sda", "tp_scl", "tp_ntc", "tp_chg_int", "tp_mon_alert", "sns.tp_sns",
        "sns.tp_s6_sda", "sns.tp_s6_scl",       # (the two pads of spare channel 7 were taken out in stage 6: RESERVED keeps their places empty)
        "sup.led1", "chg.led1", "chg.s_qon")]
)

# ------------------------------------------------------------------------------------------------ helpers
def mm(v):
    return pcbnew.ToMM(v)


def nm(v):
    return pcbnew.FromMM(v)


def addr(fp):
    return fp.GetFieldByName("atopile_address").GetText() if fp.HasFieldByName("atopile_address") else ""


def field(fp, name):
    return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""


def rot_pt(x, y, deg):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return x * c + y * s, -x * s + y * c


def set_side(fp, side, board):
    want_flip = side == "B"
    if fp.IsFlipped() != want_flip:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)


def local_geometry(fp):
    """Box and pads of the footprint in its own frame at rotation 0 on its current side.
    Returns (box (x0,y0,x1,y1), [(pad number, net, dx, dy, is_tht, half-size x, half-size y)])."""
    pos = fp.GetPosition()
    o = fp.GetOrientationDegrees()
    fp.SetOrientationDegrees(0)
    p0 = fp.GetPosition()
    lay = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    c = fp.GetCourtyard(lay)
    if c.OutlineCount():
        b = c.BBox()
        box = (mm(b.GetLeft() - p0.x), mm(b.GetTop() - p0.y), mm(b.GetRight() - p0.x), mm(b.GetBottom() - p0.y))
    else:
        b = fp.GetBoundingBox(False)
        g = NO_COURTYARD_GROW
        box = (mm(b.GetLeft() - p0.x) - g, mm(b.GetTop() - p0.y) - g, mm(b.GetRight() - p0.x) + g, mm(b.GetBottom() - p0.y) + g)
    pads = []
    for p in fp.Pads():
        q = p.GetPosition()
        bb = p.GetBoundingBox()
        pads.append((p.GetNumber(), p.GetNetname(), mm(q.x - p0.x), mm(q.y - p0.y),
                     p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH),
                     mm(bb.GetWidth()) / 2, mm(bb.GetHeight()) / 2))
    fp.SetOrientationDegrees(o)
    fp.SetPosition(pos)
    return box, pads


def rect_poly(box, x, y, deg):
    """World corners of a local box placed at (x, y) turned by deg."""
    x0, y0, x1, y1 = box
    return [(x + px, y + py) for px, py in (rot_pt(a, b, deg) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))]


def poly_aabb(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def sat_gap(pa, pb):
    """Separation between two convex polygons (positive: gap along the best axis; negative: overlap depth)."""
    best = -1e9
    for poly in (pa, pb):
        n = len(poly)
        for i in range(n):
            ex, ey = poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1]
            ln = math.hypot(ex, ey)
            if ln < 1e-12:
                continue
            ax, ay = -ey / ln, ex / ln
            a = [p[0] * ax + p[1] * ay for p in pa]
            b = [p[0] * ax + p[1] * ay for p in pb]
            best = max(best, max(min(b) - max(a), min(a) - max(b)))
    return best


# ------------------------------------------------------------------------------------------------ outline raster
def board_outline(board):
    """The board's outline as a SHAPE_POLY_SET with its holes, except the two cut-outs over the deck's wire slots (outline.py, stage 2):
    parts keep EDGE_MARGIN from the outer edge and the boss holes, but only SLOT_MARGIN from the slots (0.7 mm from the cut-outs)."""
    ps = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ps)
    out = pcbnew.SHAPE_POLY_SET()
    for i in range(ps.OutlineCount()):
        out.AddOutline(ps.Outline(i))
        for h in range(ps.HoleCount(i)):
            hh = ps.Hole(i, h)
            bb = hh.BBox()
            cx, cy = mm(bb.Centre().x), mm(bb.Centre().y)
            if any(sx0 <= cx <= sx1 and sy0 <= cy <= sy1 for sx0, sy0, sx1, sy1 in SLOTS):
                continue
            out.AddHole(hh, i)
    return out


def outline_polys(board, shrink):
    """The board outline (with its holes, without the slot cut-outs) shrunk by `shrink` mm, as a list of (outer, [holes]) point lists."""
    ps = board_outline(board)
    if shrink:
        ps.Deflate(nm(shrink), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        outer = [(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]
        holes = []
        for h in range(ps.HoleCount(i)):
            hh = ps.Hole(i, h)
            holes.append([(mm(hh.CPoint(k).x), mm(hh.CPoint(k).y)) for k in range(hh.PointCount())])
        out.append((outer, holes))
    return out, ps


def raster_polys(polys, shape):
    """Boolean grid (True inside) by scanline, even-odd over all rings."""
    ny, nx = shape
    g = np.zeros(shape, dtype=bool)
    rings = []
    for outer, holes in polys:
        rings.append(outer)
        rings.extend(holes)
    edges = []
    for r in rings:
        for i in range(len(r)):
            edges.append((r[i], r[(i + 1) % len(r)]))
    xs_grid = GX0 + (np.arange(nx) + 0.5) * RES
    for j in range(ny):
        y = GY0 + (j + 0.5) * RES
        xi = []
        for (x0, y0), (x1, y1) in edges:
            if (y0 <= y < y1) or (y1 <= y < y0):
                xi.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xi.sort()
        for a, b in zip(xi[0::2], xi[1::2]):
            g[j] |= (xs_grid >= a) & (xs_grid <= b)
    return g


def fill_poly(grid, pts, value=True):
    """Mark a convex polygon (world mm) on the grid."""
    ny, nx = grid.shape
    x0, y0, x1, y1 = poly_aabb(pts)
    j0, j1 = max(0, int((y0 - GY0) / RES)), min(ny, int(math.ceil((y1 - GY0) / RES)) + 1)
    i0, i1 = max(0, int((x0 - GX0) / RES)), min(nx, int(math.ceil((x1 - GX0) / RES)) + 1)
    if j0 >= j1 or i0 >= i1:
        return
    yy, xx = np.mgrid[j0:j1, i0:i1]
    px = GX0 + (xx + 0.5) * RES
    py = GY0 + (yy + 0.5) * RES
    inside = np.ones(px.shape, dtype=bool)
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        inside &= sgn * ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) >= -1e-9
    grid[j0:j1, i0:i1][inside] = value


def fill_rect(grid, x0, y0, x1, y1, value=True):
    ny, nx = grid.shape
    j0, j1 = max(0, int(math.floor((y0 - GY0) / RES))), min(ny, int(math.ceil((y1 - GY0) / RES)))
    i0, i1 = max(0, int(math.floor((x0 - GX0) / RES))), min(nx, int(math.ceil((x1 - GX0) / RES)))
    if j0 < j1 and i0 < i1:
        grid[j0:j1, i0:i1] = value


def fill_circle(grid, cx, cy, r):
    ny, nx = grid.shape
    j0, j1 = max(0, int((cy - r - GY0) / RES)), min(ny, int((cy + r - GY0) / RES) + 2)
    i0, i1 = max(0, int((cx - r - GX0) / RES)), min(nx, int((cx + r - GX0) / RES) + 2)
    yy, xx = np.mgrid[j0:j1, i0:i1]
    px = GX0 + (xx + 0.5) * RES
    py = GY0 + (yy + 0.5) * RES
    grid[j0:j1, i0:i1][(px - cx) ** 2 + (py - cy) ** 2 <= r * r] = True


def rect_free(grid, x0, y0, x1, y1):
    ny, nx = grid.shape
    j0, j1 = int(math.floor((y0 - GY0) / RES)), int(math.ceil((y1 - GY0) / RES))
    i0, i1 = int(math.floor((x0 - GX0) / RES)), int(math.ceil((x1 - GX0) / RES))
    if j0 < 0 or i0 < 0 or j1 > ny or i1 > nx:
        return False
    return not grid[j0:j1, i0:i1].any()


# ------------------------------------------------------------------------------------------------ heights
_step_cache = {}


def model_height(fp):
    """Height above the board in mm: a mated or catalogue figure from HEIGHT_BY_PART, else the top of the STEP model
    (largest z of its solid's vertices), else HEIGHT_BY_FP, else 0. Rough, as in place_new.py."""
    part = (field(fp, "Manufacturer") + " " + field(fp, "Partnumber")).strip()
    for k, v in HEIGHT_BY_PART.items():
        if part.endswith(k.split(" ", 1)[1]) and part.startswith(k.split(" ", 1)[0]):
            return v
    models = fp.Models()
    if models.size():
        path = models[0].m_Filename.replace("${KIPRJMOD}", LAYOUT_DIR)   # the parts' models, relative to the project.replace("${KICAD9_3DMODEL_DIR}", "/usr/share/kicad/3dmodels")
        if path not in _step_cache:
            h = None
            if os.path.exists(path) and path.lower().endswith((".step", ".stp")):
                txt = open(path, errors="ignore").read().replace("\n", "")
                pts = {m.group(1): float(m.group(2)) for m in re.finditer(
                    r"#(\d+)\s*=\s*CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*[-+0-9.eE]+\s*,\s*[-+0-9.eE]+\s*,\s*([-+0-9.eE]+)\s*\)", txt)}
                verts = {m.group(1) for m in re.finditer(r"VERTEX_POINT\s*\(\s*'[^']*'\s*,\s*#(\d+)\s*\)", txt)}
                zs = [z for i, z in pts.items() if i in verts]
                if zs:
                    h = max(zs) + models[0].m_Offset.z
            _step_cache[path] = h
        if _step_cache[path] is not None:
            return _step_cache[path]
    return HEIGHT_BY_FP.get(str(fp.GetFPID().GetLibItemName()), 0.0)


# ------------------------------------------------------------------------------------------------ placement engine
class Placer:
    def __init__(self, board):
        self.board = board
        self.fps = {}
        for fp in board.GetFootprints():
            self.fps[addr(fp)] = fp
        self.shape = (int(round((GY1 - GY0) / RES)), int(round((GX1 - GX0) / RES)))
        inside = raster_polys(outline_polys(board, EDGE_MARGIN + RES)[0], self.shape)
        base = ~inside
        for x0, y0, x1, y1 in SLOTS:
            fill_rect(base, x0 - SLOT_MARGIN, y0 - SLOT_MARGIN, x1 + SLOT_MARGIN, y1 + SLOT_MARGIN)
        self.grid = {"F": base.copy(), "B": base.copy()}
        for hx, hy in HOLES + WING_RES:
            fill_circle(self.grid["F"], hx, hy, SCREW_KEEP_R + RES)
            fill_circle(self.grid["B"], hx, hy, BOSS_KEEP_R + RES)
        for z in TOP_ZONES.values():
            fill_rect(self.grid["F"], *z)
        for side, rects in RESERVED.items():
            for z in rects:
                fill_rect(self.grid[side], *z)
        self.sat = {}
        self.ring = {"F": np.zeros(self.shape, dtype=bool), "B": np.zeros(self.shape, dtype=bool)}
        self.ring_owner = []
        self.ring_allowed = set()
        self.netpads = {}      # net -> list of (x, y) of placed pads
        self.padpos = {}       # address -> {pad number: [(x, y), ...]}
        self.done = {}         # address -> (side, x, y, rot)
        self._geom = {}

    def geom(self, a, side):
        key = (a, side)
        if key not in self._geom:
            fp = self.fps[a]
            set_side(fp, side, self.board)
            self._geom[key] = local_geometry(fp)
        return self._geom[key]

    def _sat(self, side, ring=False):
        key = (side, ring)
        if key not in self.sat:
            g = self.grid[side] | self.ring[side] if ring else self.grid[side]
            g = g.astype(np.int32)
            s = np.zeros((g.shape[0] + 1, g.shape[1] + 1), dtype=np.int32)
            s[1:, 1:] = g.cumsum(0).cumsum(1)
            self.sat[key] = s
        return self.sat[key]

    def escape_ring(self, a, side, grow, inner=None, allowed=True):
        """Keep the band round an IC's pins free for its fan-out (tracks and vias) on `side`: the box of its pads grown by `grow`,
        minus the box shrunk by `inner` if given. allowed = True: parts whose rule names this IC (its decoupling) may still go
        there; allowed = a list of addresses: only those (and parts placed before, from FIXED)."""
        pts = [q for lst in self.padpos[a].values() for q in lst]
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
        r = np.zeros(self.shape, dtype=bool)
        fill_rect(r, x0 - grow, y0 - grow, x1 + grow, y1 + grow)
        if inner is not None:
            fill_rect(r, x0 + inner, y0 + inner, x1 - inner, y1 - inner, False)
        self.ring[side] |= r
        if allowed is True:
            self.ring_owner.append(a)
        else:
            self.ring_allowed.update(allowed)
        self.sat = {}

    def put(self, a, side, x, y, rot):
        fp = self.fps[a]
        set_side(fp, side, self.board)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(nm(x), nm(y)))
        box, pads = self.geom(a, side)
        g = GAP + RES   # one grid cell more, so that a box placed against it keeps GAP after rounding to the grid
        gb = (box[0] - g, box[1] - g, box[2] + g, box[3] + g)
        fill_poly(self.grid[side], rect_poly(gb, x, y, rot))
        other = "B" if side == "F" else "F"
        pp = {}
        for num, net, dx, dy, tht, hx, hy in pads:
            wx, wy = rot_pt(dx, dy, rot)
            wx, wy = x + wx, y + wy
            pp.setdefault(num, []).append((wx, wy))
            if net:
                self.netpads.setdefault(net, []).append((wx, wy))
            if tht:   # a through-hole pad (or a hole) blocks the other side too
                r = max(hx, hy) + GAP + 0.2
                fill_rect(self.grid[other], wx - r, wy - r, wx + r, wy + r)
        self.padpos[a] = pp
        self.sat = {}
        self.done[a] = (side, x, y, rot)

    def auto(self, a, sides, rule, rmax=16.0):
        fp = self.fps[a]
        h = model_height(fp)
        sides = [s for s in sides if not (s == "B" and h > BOTTOM_MAX_H)]
        # targets
        terms = []      # (own pad number or None, target x, target y, weight)
        if rule[0] == "pins":
            for own, ica, icp, w in rule[1]:
                if ica not in self.padpos:
                    raise SystemExit(f"table order: {a} refers to {ica}, which is not placed yet")
                for tx, ty in self.padpos[ica][icp][:1]:
                    terms.append((own, tx, ty, w))
            tgt = (sum(t[1] * t[3] for t in terms) / sum(t[3] for t in terms),
                   sum(t[2] * t[3] for t in terms) / sum(t[3] for t in terms))
        else:
            pts = []
            box, pads = self.geom(a, sides[0])
            for num, net, *_ in pads:
                if net and net != "GND" and net in self.netpads:
                    arr = self.netpads[net]
                    pts.append((sum(p[0] for p in arr) / len(arr), sum(p[1] for p in arr) / len(arr)))
            tgt = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) if pts else (150.0, 95.0)
            if len(rule) > 1 and rule[1]:
                tgt = rule[1]
        best = None
        use_ring = not (a in self.ring_allowed or (rule[0] == "pins" and any(t_[1] in self.ring_owner for t_ in rule[1])))
        for radius in (rmax, 2.5 * rmax, 120.0):
            n = int(radius / 0.25)
            off = np.arange(-n, n + 1) * 0.25
            ox, oy = np.meshgrid(off, off)
            keep = ox ** 2 + oy ** 2 <= radius ** 2
            cx = tgt[0] + ox[keep]
            cy = tgt[1] + oy[keep]
            for si, side in enumerate(sides):
                box, pads = self.geom(a, side)
                s = self._sat(side, use_ring)
                for rot in (0, 90, 180, 270):
                    pr = rect_poly(box, 0.0, 0.0, rot)
                    bx0, by0, bx1, by1 = poly_aabb(pr)
                    i0 = np.floor((cx + bx0 - GX0) / RES).astype(int)
                    i1 = np.ceil((cx + bx1 - GX0) / RES).astype(int)
                    j0 = np.floor((cy + by0 - GY0) / RES).astype(int)
                    j1 = np.ceil((cy + by1 - GY0) / RES).astype(int)
                    ok = (i0 >= 0) & (j0 >= 0) & (i1 < s.shape[1]) & (j1 < s.shape[0])
                    i0c, i1c, j0c, j1c = [np.clip(v, 0, s.shape[1 if k < 2 else 0] - 1) for k, v in enumerate((i0, i1, j0, j1))]
                    tot = s[j1c, i1c] - s[j0c, i1c] - s[j1c, i0c] + s[j0c, i0c]
                    ok &= tot == 0
                    # (stage 2) a through-hole pad or hole needs the OTHER side free under it as well
                    so = self._sat("B" if side == "F" else "F")
                    for num, net, dx, dy, tht, hx, hy in pads:
                        if not tht or not ok.any():
                            continue
                        wx, wy = rot_pt(dx, dy, rot)
                        r = max(hx, hy) + GAP
                        a0 = np.clip(np.floor((cx + wx - r - GX0) / RES).astype(int), 0, so.shape[1] - 1)
                        a1 = np.clip(np.ceil((cx + wx + r - GX0) / RES).astype(int), 0, so.shape[1] - 1)
                        b0 = np.clip(np.floor((cy + wy - r - GY0) / RES).astype(int), 0, so.shape[0] - 1)
                        b1 = np.clip(np.ceil((cy + wy + r - GY0) / RES).astype(int), 0, so.shape[0] - 1)
                        ok &= (so[b1, a1] - so[b0, a1] - so[b1, a0] + so[b0, a0]) == 0
                    if not ok.any():
                        continue
                    px, py = cx[ok], cy[ok]
                    cost = np.zeros(px.shape)
                    padoff = {}
                    for num, net, dx, dy, *_ in pads:
                        padoff.setdefault(num, []).append(rot_pt(dx, dy, rot) + (net,))
                    if rule[0] == "pins":
                        for own, tx, ty, w in terms:
                            dx, dy, _n = padoff[own][0]
                            cost += w * np.hypot(px + dx - tx, py + dy - ty)
                    else:
                        for num, lst in padoff.items():
                            for dx, dy, net in lst[:1]:
                                if not net or net not in self.netpads:
                                    continue
                                arr = np.array(self.netpads[net])
                                w = 0.2 if net == "GND" else 1.0
                                d = np.sqrt(((px[:, None] + dx - arr[None, :, 0]) ** 2 + (py[:, None] + dy - arr[None, :, 1]) ** 2).min(1))
                                cost += w * d
                    cost += 2.0 * si + 0.01 * np.hypot(px - tgt[0], py - tgt[1]) + 0.001 * (rot / 90)
                    k = int(np.argmin(cost))
                    if best is None or cost[k] < best[0] - 1e-9:
                        best = (float(cost[k]), side, float(px[k]), float(py[k]), rot)
            if best is not None:
                break
        if best is None:
            raise SystemExit(f"no room for {a} ({fp.GetReference()}) near {tgt}")
        _, side, x, y, rot = best
        x, y = round(x, 3), round(y, 3)
        self.put(a, side, x, y, rot)
        return best


# ------------------------------------------------------------------------------------------------ stackup and rules
# (stage 4) Six copper layers. JLCPCB's 6-layer 1.6 mm build for an order that names no stackup ("No requirement" on
# https://jlcpcb.com/impedance, read 2026-12-04; the named stackup JLC06161H-3313 has the same layers with a 0.1088 mm middle prepreg):
# 1 oz outer (0.035), 0.5 oz inner (0.0152); 3313 prepreg 0.0994 (Er 4.1) under each outer layer, two 0.55 cores (Er 4.6), one 2116
# prepreg 0.1164 (Er 4.16) in the middle. Layer plan (NOTES.md, "Layout, stage 4"): In1.Cu solid ground under the top side, no track;
# In2.Cu and In3.Cu signals (and the charger's switch-node pours on In2); In4.Cu the second ground plane, over the bottom side, with the
# long power strips (VMOT, VBUS) as islands of copper inside it.
STACKUP = """(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01) (material "Solder mask") (epsilon_r 3.8) (loss_tangent 0))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.0994) (material "3313") (epsilon_r 4.1) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 2" (type "core") (thickness 0.55) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 3" (type "prepreg") (thickness 0.1164) (material "2116") (epsilon_r 4.16) (loss_tangent 0.02))
			(layer "In3.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 4" (type "core") (thickness 0.55) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In4.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 5" (type "prepreg") (thickness 0.0994) (material "3313") (epsilon_r 4.1) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01) (material "Solder mask") (epsilon_r 3.8) (loss_tangent 0))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)"""

# Net classes. Widths: IPC-2221 external-layer chart, 1 oz (35 um), 10 C rise at the continuous current; SPEC.md currents.
#   3 A continuous (system rail, fan; 5 A for a second) -> 1.4 mm; 2.0 mm used (5 A steady would rise about 20 C).
#   USB input 3 A, inductor and PMID of the charger -> 1.4 mm; 1.5 used.  Motor rail 3 x 1 A limit -> 1.5.
#   motor outputs 1 A -> 0.3 mm; 0.5 used.  Regulator outputs and switch nodes (loads under 2 A) -> 0.8.
# Clearances: JLCPCB multilayer minimum 0.09 mm (1 oz); 0.15 default and 0.2 on the power classes leave margin.
NETCLASSES = [
    # name, track, clearance, via diameter, via drill, nets
    ("PWR_5A", 2.0, 0.2, 0.6, 0.3, ["PACK+", "BAT", "CHG_BAT_IC", "VSYS", "VFAN"]),
    ("PWR_3A", 1.5, 0.2, 0.6, 0.3, ["VBUS_RAW", "VBUS", "CHG_PMID", "CHG_SW1", "CHG_SW2", "VMOT"]),
    ("RAIL_2A", 0.8, 0.2, 0.6, 0.3, ["AON_SW", "V5_SW", "+3V3_AON", "+5V_VIS"]),
    ("MOTOR_1A", 0.5, 0.2, 0.6, 0.3, ["MOT_L_A", "MOT_L_B", "MOT_R_A", "MOT_R_B", "MOT_B_A", "MOT_B_B"]),
    ("SENSE", 0.2, 0.15, 0.45, 0.2, ["SENSE_P", "SENSE_N", "MOT_L_IPROPI", "MOT_R_IPROPI", "MOT_B_IPROPI",
                                    "MOT_L_ISNS", "MOT_R_ISNS", "MOT_B_ISNS", "VSYS_SNS", "NTC", "CHG_BATP"]),
]
DEFAULT_CLASS = (0.2, 0.15, 0.6, 0.3)
RULES = {   # board-wide minimums (JLCPCB capabilities page, multilayer, 1 oz outer, 1.6 mm board; read again 2026-12-04 for 6 layers:
            # the multilayer figures are the same for 4 and 6 layers)
    "min_clearance": 0.1,             # pad to track 0.1 mm (0.09 track to track)
    "min_track_width": 0.1,           # 0.09 mm multilayer
    "min_via_diameter": 0.45,         # 0.2 mm hole with a pad under 0.45 mm costs more
    "min_through_hole_diameter": 0.2, # preferred minimum via hole 0.2 mm (0.15 possible at extra cost)
    "min_via_annular_width": 0.1,     # via pad >= hole + 0.1 mm
    "min_hole_to_hole": 0.25,         # via hole to hole 0.2 mm
    "min_hole_clearance": 0.2,        # via hole to track 0.2 mm
    "min_copper_edge_clearance": 0.3, # 0.2 mm routed edge; 0.3 mm asked for assembly
    "min_silk_clearance": 0.15,       # pad to silkscreen 0.15 mm
    "min_text_height": 1.0,           # silkscreen text 1.0 mm
    "min_text_thickness": 0.15,       # silkscreen line 0.15 mm
}
DRU_TEXT = """(version 1)
# Rules written by layout_main.py (stage 1; stage 4: six layers, inner-layer hole rule). Sources: JLCPCB PCB capabilities page
# (multilayer, 1 oz outer copper; "Inner layer via hole to copper clearance 0.2mm", "Inner layer PTH pad hole to copper clearance 0.3mm");
# widths from SPEC.md currents, see NETCLASSES in layout_main.py.
(rule "JLCPCB: PTH annular ring 0.15 mm minimum (0.20 recommended)"
	(condition "A.Type == 'Pad' && A.isPlated()")
	(constraint annular_width (min 0.15mm)))
(rule "JLCPCB: plated hole to track 0.28 mm"
	(condition "A.Type == 'Pad' && A.isPlated() && B.Type == 'Track'")
	(constraint hole_clearance (min 0.28mm)))
(rule "JLCPCB: inner layers, PTH pad hole to copper 0.3 mm"
	(layer inner)
	(condition "A.Type == 'Pad' && A.isPlated()")
	(constraint hole_clearance (min 0.3mm)))
(rule "JLCPCB: pad hole to pad hole 0.45 mm"
	(condition "A.Type == 'Pad' && B.Type == 'Pad'")
	(constraint hole_to_hole (min 0.45mm)))
(rule "Power 5 A tracks at least 2.0 mm outside the IC fan-out"
	(condition "A.NetClass == 'PWR_5A' && !A.intersectsCourtyard('{ics}')")
	(constraint track_width (min 2.0mm)))
(rule "Power 3 A tracks at least 1.5 mm outside the IC fan-out"
	(condition "A.NetClass == 'PWR_3A' && !A.intersectsCourtyard('{ics}')")
	(constraint track_width (min 1.5mm)))
(rule "Motor outputs at least 0.5 mm"
	(condition "A.NetClass == 'MOTOR_1A' && !A.intersectsCourtyard('{ics}')")
	(constraint track_width (min 0.5mm)))
# (stage 3) The sense taps of PACK+ and BAT (the shunt's Kelvin pair and the INA228's bus-voltage pin) carry no load current: they are
# meant to be 0.25 mm. layout_route.py draws a rule area "Sense taps PACK+ BAT" that hugs exactly those tracks (0.1 mm round each);
# a PACK+ or BAT track entirely inside it is a sense tap and must be at least 0.25 mm. Any other PACK+ or BAT track keeps the 2.0 mm rule
# above (this rule comes later in the file, so it takes precedence only for the tracks it matches).
(rule "PACK+ and BAT sense taps (no load current) at least 0.25 mm"
	(condition "A.Type == 'Track' && (A.NetName == 'PACK+' || A.NetName == 'BAT') && A.enclosedByArea('Sense taps PACK+ BAT')")
	(constraint track_width (min 0.25mm)))
"""


def setup_board(board):
    board.SetCopperLayerCount(6)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)     # solid ground under the top side
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_SIGNAL)    # signals (and the charger's switch-node pours)
    board.SetLayerType(pcbnew.In3_Cu, pcbnew.LT_SIGNAL)    # signals
    board.SetLayerType(pcbnew.In4_Cu, pcbnew.LT_POWER)     # ground over the bottom side, with the VMOT and VBUS strips in it


def patch_stackup_text():
    txt = open(BOARD_FILE).read()
    i = txt.index("(stackup")
    depth = 0
    for k in range(i, len(txt)):
        if txt[k] == "(":
            depth += 1
        elif txt[k] == ")":
            depth -= 1
            if depth == 0:
                break
    txt = txt[:i] + STACKUP + txt[k + 1:]
    open(BOARD_FILE, "w").write(txt)


def write_project_rules(ics):
    d = json.load(open(PRO_FILE))
    ns = d.setdefault("net_settings", {})
    base = None
    for c in ns.get("classes", []):
        if c.get("name") == "Default":
            base = dict(c)
    if base is None:
        base = {"bus_width": 12, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0,
                "microvia_diameter": 0.3, "microvia_drill": 0.1, "name": "Default", "pcb_color": "rgba(0, 0, 0, 0.000)",
                "priority": 2147483647, "schematic_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6}
    classes = []
    dflt = dict(base)
    dflt.update({"name": "Default", "track_width": DEFAULT_CLASS[0], "clearance": DEFAULT_CLASS[1],
                 "via_diameter": DEFAULT_CLASS[2], "via_drill": DEFAULT_CLASS[3], "priority": 2147483647})
    classes.append(dflt)
    patterns = []
    for prio, (name, tw, cl, vd, vdr, nets) in enumerate(NETCLASSES):
        c = dict(base)
        c.update({"name": name, "track_width": tw, "clearance": cl, "via_diameter": vd, "via_drill": vdr, "priority": prio})
        classes.append(c)
        patterns += [{"netclass": name, "pattern": n} for n in nets]
    ns["classes"] = classes
    ns["netclass_patterns"] = patterns
    ds = d["board"]["design_settings"]
    ds["rules"].update(RULES)
    ds["track_widths"] = [0.0, 0.15, 0.2, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0]
    ds["via_dimensions"] = [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.45, "drill": 0.2},
                            {"diameter": 0.6, "drill": 0.3}, {"diameter": 0.8, "drill": 0.4}]
    json.dump(d, open(PRO_FILE, "w"), indent=2, sort_keys=True)
    open(PRO_FILE, "a").write("\n")
    # one intersectsCourtyard() term per power IC: a power track may neck down inside an IC's courtyard
    open(DRU_FILE, "w").write(DRU_TEXT.replace(" && !A.intersectsCourtyard('{ics}')",
                                               "".join(f" && !A.intersectsCourtyard('{r}')" for r in ics)))


def tidy_reference(fp):
    """Reference text at the middle of the part, 1.0 mm high (JLCPCB minimum), upright along the part's long side."""
    box, _ = local_geometry(fp)
    o = fp.GetOrientationDegrees()
    cx, cy = rot_pt((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, o)
    p = fp.GetPosition()
    t = fp.Reference()
    t.SetPosition(pcbnew.VECTOR2I(p.x + nm(cx), p.y + nm(cy)))
    t.SetTextSize(pcbnew.VECTOR2I(nm(1.0), nm(1.0)))
    t.SetTextThickness(nm(0.15))
    w, h = box[2] - box[0], box[3] - box[1]
    vertical = (h > w) != (round(o) % 180 == 90)
    t.SetTextAngleDegrees(90 if vertical else 0)
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)


# ------------------------------------------------------------------------------------------------ checks
# decoupling and power-stage capacitors: (capacitor, IC, IC pin) -- distance from the capacitor's pad on that pin's net to the pin
DECAPS = [
    ("aon.cin_hf", "aon.u1", "3"), ("aon.cin1", "aon.u1", "3"), ("aon.cin2", "aon.u1", "3"), ("aon.cbst", "aon.u1", "5"), ("aon.css", "aon.u1", "7"),
    ("vis5.cin_hf", "vis5.u1", "3"), ("vis5.cin1", "vis5.u1", "3"), ("vis5.cin2", "vis5.u1", "3"), ("vis5.cbst", "vis5.u1", "5"), ("vis5.css", "vis5.u1", "7"),
    ("chg.cpmid_hf", "chg.u1", "29"), ("chg.csys_hf", "chg.u1", "25"), ("chg.cvbus_hf", "chg.u1", "2"), ("chg.creg", "chg.u1", "5"),
    ("chg.cbtst1", "chg.u1", "4"), ("chg.cbtst2", "chg.u1", "19"), ("chg.cbatp", "chg.u1", "18"), ("chg.cbat1", "chg.u1", "22"), ("chg.cbat2", "chg.u1", "23"),
    ("chg.cpmid1", "chg.u1", "29"), ("chg.csys1", "chg.u1", "25"), ("chg.cvbus1", "chg.u1", "8"),
    ("mon.cvs", "mon.u1", "6"), ("mon.cf", "mon.u1", "10"),
    ("sup.c_vdd_a", "sup.u1", "8"), ("sup.c_vdd_b", "sup.u1", "8"), ("sup.c_vref", "sup.u1", "7"), ("sup.c_nrst", "sup.u1", "12"),
    ("sup.c_cc1", "sup.u1", "18"), ("sup.c_cc2", "sup.u1", "29"), ("c_vs", "sup.u1", "23"),
    ("sns.c_mux", "sns.u2", "24"), ("sns.c_imu1", "sns.u3", "8"), ("sns.c_imu2", "sns.u3", "5"),
    ("sns.c_bar1", "sns.u4", "1"), ("sns.c_bar2", "sns.u4", "6"), ("sns.cin1", "sns.u1", "1"), ("sns.cout2", "sns.u1", "6"),
    ("sns.c_esd", "sns.u5", "5"), ("sns.c_esd6", "sns.u6", "5"), ("sns.c_esd7", "sns.u7", "5"), ("sns.c_esd8", "sns.u8", "5"), ("sns.c_esd9", "sns.u9", "5"),
    ("mot.ch_l.cvm1", "mot.ch_l.u", "5"), ("mot.ch_l.cvm2", "mot.ch_l.u", "5"), ("mot.ch_l.cvref", "mot.ch_l.u", "4"),
    ("mot.ch_r.cvm1", "mot.ch_r.u", "5"), ("mot.ch_r.cvm2", "mot.ch_r.u", "5"), ("mot.ch_r.cvref", "mot.ch_r.u", "4"),
    ("mot.ch_b.cvm1", "mot.ch_b.u", "5"), ("mot.ch_b.cvm2", "mot.ch_b.u", "5"), ("mot.ch_b.cvref", "mot.ch_b.u", "4"),
    ("mot.port_l.cin_sw", "mot.port_l.u_sw", "1"), ("mot.port_r.cin_sw", "mot.port_r.u_sw", "1"),
    ("vf.cbuf", "vf.u_tlm", "5"), ("vf.cesd", "vf.u_esd", "5"),
]
# where a part may sit at the edge (its plug enters there): allowed distance from the box to the edge instead of EDGE_MARGIN
EDGE_EXEMPT = {"chg_in.j1": -0.8, "mot.port_l.j": 0.15, "mot.port_r.j": 0.15, "chg.j_ntc": 0.15, "vf.j_btn": 0.15}


def footprint_records(board):
    recs = []
    for fp in board.GetFootprints():
        box, pads = local_geometry(fp)
        o = fp.GetOrientationDegrees()
        p = fp.GetPosition()
        x, y = mm(p.x), mm(p.y)
        poly = rect_poly(box, x, y, o)
        tht = []
        for num, net, dx, dy, is_tht, hx, hy in pads:
            if is_tht:
                wx, wy = rot_pt(dx, dy, o)
                r = max(hx, hy)
                tht.append([(x + wx - r, y + wy - r), (x + wx + r, y + wy - r), (x + wx + r, y + wy + r), (x + wx - r, y + wy + r)])
        recs.append({"fp": fp, "ref": fp.GetReference(), "addr": addr(fp), "side": "B" if fp.IsFlipped() else "F",
                     "poly": poly, "aabb": poly_aabb(poly), "tht": tht, "h": model_height(fp),
                     "area": (box[2] - box[0]) * (box[3] - box[1])})
    return recs


def mst_edges(pts):
    """Prim's minimum spanning tree over points: list of (length, i, j)."""
    n = len(pts)
    if n < 2:
        return []
    a = np.array(pts)
    inside = np.zeros(n, bool)
    inside[0] = True
    d = np.hypot(a[:, 0] - a[0, 0], a[:, 1] - a[0, 1])
    par = np.zeros(n, int)
    out = []
    for _ in range(n - 1):
        dd = np.where(inside, np.inf, d)
        j = int(np.argmin(dd))
        out.append((float(dd[j]), int(par[j]), j))
        inside[j] = True
        nd = np.hypot(a[:, 0] - a[j, 0], a[:, 1] - a[j, 1])
        upd = nd < d
        d = np.where(upd, nd, d)
        par = np.where(upd, j, par)
    return out


def check(board, run_drc=True):
    allrecs = footprint_records(board)
    by_addr = {r["addr"]: r for r in allrecs}
    recs = [r for r in allrecs if r["addr"] not in ("h1", "h2", "h3", "h4")]   # the holes are checked through the boss keep-outs
    ps = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ps)
    board_area = ps.Area() / 1e12
    problems = 0
    print(f"Board: {board_area:.0f} mm2 per side; {len(recs)} footprints")
    print(f"Rules of this check: box gap >= {GAP} mm on the same side (boxes: courtyard, else the footprint box + {NO_COURTYARD_GROW} mm); "
          f"box >= {EDGE_MARGIN} mm inside the outline; clear of the mounting bosses and the wing boss places (r {BOSS_KEEP_R:.1f} mm underneath, "
          f"r {SCREW_KEEP_R} mm on top for the screw head), "
          f"the wire slots + {SLOT_MARGIN} mm and, on top, the plug zones; top <= {TOP_MAX_H:.1f} mm (mated), bottom <= {BOTTOM_MAX_H} mm")
    # 1 overlaps
    over = []
    for i in range(len(recs)):
        a = recs[i]
        for j in range(i + 1, len(recs)):
            b = recs[j]
            ax0, ay0, ax1, ay1 = a["aabb"]
            bx0, by0, bx1, by1 = b["aabb"]
            if a["side"] == b["side"]:
                if ax0 - GAP > bx1 or bx0 - GAP > ax1 or ay0 - GAP > by1 or by0 - GAP > ay1:
                    continue
                g = sat_gap(a["poly"], b["poly"])
                if g < GAP - 1e-6:
                    over.append((g, a["ref"], b["ref"], a["side"]))
            else:   # through-hole pads of one against the box of a part on the other side
                for p1, p2 in ((a, b), (b, a)):
                    for t in p1["tht"]:
                        g = sat_gap(t, p2["poly"])
                        if g < GAP - 1e-6:
                            over.append((g, p1["ref"] + " (through-hole pad)", p2["ref"], p2["side"]))
    print(f"\n1. Overlaps (gap under {GAP} mm, same side; through-hole pads against the other side): {len(over)}")
    for g, ra, rb, s in sorted(over)[:40]:
        print(f"   {ra} - {rb} ({s}): {g:+.2f} mm")
    problems += len(over)
    # 2 outline and keep-outs
    shr = {}
    def shrunk(m):
        if m not in shr:
            q = board_outline(board)
            if m > 0:
                q.Deflate(nm(m), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
            elif m < 0:
                q.Inflate(nm(-m), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.01))
            shr[m] = q
        return shr[m]
    outl = []
    keep = []
    for r in recs:
        m = EDGE_EXEMPT.get(r["addr"], EDGE_MARGIN)
        q = shrunk(m)
        pts = []
        poly = r["poly"]
        for k in range(4):
            (x0, y0), (x1, y1) = poly[k], poly[(k + 1) % 4]
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.25))
            pts += [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n) for t in range(n)]
        bad = [p for p in pts if not q.Contains(pcbnew.VECTOR2I(nm(p[0]), nm(p[1])))]
        if bad:
            outl.append((r["ref"], m, len(bad)))
        # keep-outs
        kr = SCREW_KEEP_R if r["side"] == "F" else BOSS_KEEP_R
        for (hx, hy) in HOLES + WING_RES:
            # distance from the circle's centre to the box (a point in the box counts 0)
            x0, y0, x1, y1 = r["aabb"]
            if abs(r["fp"].GetOrientationDegrees() % 90) < 1e-6:
                d = math.hypot(max(x0 - hx, 0, hx - x1), max(y0 - hy, 0, hy - y1))
            else:
                d = min(math.hypot(px - hx, py - hy) for px, py in pts)
            if d < kr - 1e-6:
                keep.append((r["ref"], f"{'screw head' if r['side'] == 'F' else 'boss'} keep-out at ({hx:.0f},{hy:.0f}) r {kr}", d - kr))
        for sx0, sy0, sx1, sy1 in SLOTS:
            sq = [(sx0 - SLOT_MARGIN, sy0 - SLOT_MARGIN), (sx1 + SLOT_MARGIN, sy0 - SLOT_MARGIN), (sx1 + SLOT_MARGIN, sy1 + SLOT_MARGIN), (sx0 - SLOT_MARGIN, sy1 + SLOT_MARGIN)]
            g = sat_gap(sq, poly)
            if g < 0:
                keep.append((r["ref"], "wire slot", g))
        if r["side"] == "F":
            for name, (zx0, zy0, zx1, zy1) in TOP_ZONES.items():
                g = sat_gap([(zx0, zy0), (zx1, zy0), (zx1, zy1), (zx0, zy1)], poly)
                if g < 0:
                    keep.append((r["ref"], name, g))
    print(f"\n2. Outside the outline shrunk by {EDGE_MARGIN} mm (edge connectors: {', '.join(f'{k} {v:+.1f}' for k, v in EDGE_EXEMPT.items())}): {len(outl)}")
    for ref, m, n in outl:
        print(f"   {ref}: {n} border points outside (margin {m} mm)")
    print(f"   keep-out violations (bosses r {BOSS_KEEP_R:.1f}, wing boss places, slots + {SLOT_MARGIN}, top plug zones): {len(keep)}")
    for ref, what, g in keep:
        print(f"   {ref}: {what} ({g:+.2f} mm)")
    problems += len(outl) + len(keep)
    # 3 heights
    hp = [(r["ref"], r["side"], r["h"]) for r in recs if (r["side"] == "F" and r["h"] > TOP_MAX_H) or (r["side"] == "B" and r["h"] > BOTTOM_MAX_H)]
    tallb = max((r["h"], r["ref"]) for r in recs if r["side"] == "B") if any(r["side"] == "B" for r in recs) else (0, "-")
    print(f"\n3. Heights: room {TOP_ROOM:.1f} mm above the board, {BOTTOM_ROOM:.1f} mm below; limits top {TOP_MAX_H:.1f}, bottom {BOTTOM_MAX_H}. "
          f"Tallest underneath: {tallb[1]} {tallb[0]:.1f} mm. Over the limit: {len(hp)}")
    for ref, s, h in hp:
        print(f"   {ref} on {'top' if s == 'F' else 'bottom'}: {h:.1f} mm")
    problems += len(hp)
    # 4 decoupling
    print(f"\n4. Decoupling / power-stage capacitors: distance from the capacitor's pad to the IC pin (listed when over {DECAP_MAX} mm)")
    far = []
    dl = []
    for ca, ia, pin in DECAPS:
        if ca not in by_addr or ia not in by_addr:
            print(f"   missing {ca} or {ia}")
            continue
        cfp, ifp = by_addr[ca]["fp"], by_addr[ia]["fp"]
        ipads = [p for p in ifp.Pads() if p.GetNumber() == pin]
        net = ipads[0].GetNetname()
        best = 1e9
        for ip in ipads:
            for cp in cfp.Pads():
                if cp.GetNetname() == net:
                    best = min(best, math.hypot(mm(cp.GetPosition().x - ip.GetPosition().x), mm(cp.GetPosition().y - ip.GetPosition().y)))
        dl.append(best)
        tag = f"{by_addr[ca]['ref']} ({ca}) -> {by_addr[ia]['ref']} pin {pin} {net}: {best:.2f} mm ({'same side' if by_addr[ca]['side'] == by_addr[ia]['side'] else 'other side'})"
        if best > DECAP_MAX:
            far.append(tag)
    print(f"   {len(dl)} pairs, median {np.median(dl):.2f} mm, largest {max(dl):.2f} mm; over {DECAP_MAX} mm: {len(far)}")
    for t in far:
        print("   " + t)
    # 5 ratsnest
    nets = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            n = p.GetNetname()
            if n:
                q = p.GetPosition()
                nets.setdefault(n, []).append((mm(q.x), mm(q.y), fp.GetReference() + "." + p.GetNumber()))
    edges = []
    total = total_ng = 0.0
    for n, pts in nets.items():
        e = mst_edges([(a, b) for a, b, _ in pts])
        for ln, i, j in e:
            edges.append((ln, n, pts[i][2], pts[j][2]))
            total += ln
            if n != "GND":
                total_ng += ln
    edges.sort(reverse=True)
    print(f"\n5. Ratsnest (minimum spanning tree per net, straight lines): total {total / 1000:.2f} m, without GND (the inner plane) {total_ng / 1000:.2f} m, "
          f"{len(edges)} connections. The 20 longest:")
    for ln, n, a, b in [e for e in edges if e[1] != "GND"][:20]:
        print(f"   {ln:6.1f} mm  {n:14s} {a} - {b}")
    # 6 sides
    print("\n6. Footprints and area per side (box areas; board area per side {:.0f} mm2)".format(board_area))
    for s, name in (("F", "top"), ("B", "bottom")):
        rs = [r for r in recs if r["side"] == s]
        a = sum(r["area"] for r in rs)
        print(f"   {name:6s}: {len(rs):3d} footprints, {a:6.0f} mm2 = {100 * a / board_area:4.1f} %")
    print(f"\nPlacement problems found: {problems}")
    import layout_route as R
    classes = {n: c[0] for c in NETCLASSES for n in c[5]}
    R.check_copper(board, classes)
    if run_drc:
        drc(board)
    return problems


def drc(board):
    out = os.path.join(HERE, "build", "layout_drc.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", out, BOARD_FILE],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = json.load(open(out))
    cnt = {}
    for v in d.get("violations", []):
        cnt[(v["severity"], v["type"])] = cnt.get((v["severity"], v["type"]), 0) + 1
    un = len(d.get("unconnected_items", []))
    print(f"\nkicad-cli pcb drc: {un} unconnected items; violations by kind:")
    for (sev, t), n in sorted(cnt.items()):
        print(f"   {sev:8s} {t:28s} {n}")
    other = [v for v in d.get("violations", []) if v["severity"] == "error" and not v["type"].startswith("silk")]
    print(f"   errors other than unconnected items and silk: {len(other)}")
    for v in other[:30]:
        print("     ", v["type"], "|", v["description"], "|", "; ".join(i.get("description", "") for i in v.get("items", [])))
    for v in d.get("schematic_parity", [])[:3]:
        pass


# ------------------------------------------------------------------------------------------------ pictures
PICTURES = [
    # (file, side drawn, layers, title)
    ("layout_top", "F", "F.Mask,F.SilkS,F.Fab,Edge.Cuts,Dwgs.User,Cmts.User",
     "Main board, top side assembly view (pads, silkscreen, outlines), seen from above (robot front at the top)"),
    ("layout_bottom", "B", "B.Mask,B.SilkS,B.Fab,Edge.Cuts,Dwgs.User,Cmts.User",
     "Main board, bottom side assembly view, seen from below (front at the top, robot left on the right)"),
    ("copper_1_top", "F", "F.Cu,Edge.Cuts", "Copper layer 1, F.Cu (top), seen from above"),
    ("copper_2_in1", "F", "In1.Cu,Edge.Cuts", "Copper layer 2, In1.Cu (ground plane), seen from above"),
    ("copper_3_in2", "F", "In2.Cu,Edge.Cuts", "Copper layer 3, In2.Cu (signals, charger switch nodes), seen from above"),
    ("copper_4_in3", "F", "In3.Cu,Edge.Cuts", "Copper layer 4, In3.Cu (signals), seen from above"),
    ("copper_5_in4", "F", "In4.Cu,Edge.Cuts", "Copper layer 5, In4.Cu (ground plane with the VMOT and VBUS strips), seen from above"),
    ("copper_6_bottom", "F", "B.Cu,Edge.Cuts", "Copper layer 6, B.Cu (bottom), seen from above through the board"),
]


def pictures():
    """PICTURES: kicad-cli pcb export svg of the layers, the page cropped to the board, a title added, then inkscape to a
    2000 px wide PNG on white (the assembly views of the bottom drawn as seen from below; the copper layers all seen from
    above, so that they lie over each other). Then a 3D render of each side (kicad-cli pcb render; models where the parts
    have them) into render_top.png and render_bottom.png."""
    board = pcbnew.LoadBoard(BOARD_FILE)
    bb = board.ComputeBoundingBox(True)   # Edge.Cuts only
    x0, y0, x1, y1 = mm(bb.GetLeft()) - 6, mm(bb.GetTop()) - 9, mm(bb.GetRight()) + 9, mm(bb.GetBottom()) + 3
    tmp = os.path.join(HERE, "build")
    os.makedirs(tmp, exist_ok=True)
    for name, side, layers, title in PICTURES:
        svg = os.path.join(tmp, name + ".svg")
        cmd = ["kicad-cli", "pcb", "export", "svg", "--layers", layers, "--mode-single", "--page-size-mode", "0",
               "--exclude-drawing-sheet", "-o", svg, BOARD_FILE]
        if side == "B":
            cmd.insert(-3, "--mirror")
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        s = open(svg).read()
        m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', s)
        vx, vy, vw, vh = map(float, m.groups())
        k = vw / 297.0                                    # SVG units per mm (A4 landscape page)
        a0, a1 = (x0, x1) if side == "F" else (297.0 - x1, 297.0 - x0)
        s = s.replace(m.group(0), f'viewBox="{vx + a0 * k:.4f} {vy + y0 * k:.4f} {(a1 - a0) * k:.4f} {(y1 - y0) * k:.4f}"', 1)
        s = re.sub(r'width="[\d.]+\w*" height="[\d.]+\w*"', f'width="{a1 - a0:.2f}mm" height="{y1 - y0:.2f}mm"', s, count=1)
        label = (f'<text x="{vx + (a0 + 2) * k:.3f}" y="{vy + (y0 + 4.5) * k:.3f}" font-family="sans-serif" '
                 f'font-size="{2.6 * k:.3f}" fill="#000000">{title}</text></svg>')
        s = s[:s.rindex("</svg>")] + label
        open(svg, "w").write(s)
        png = os.path.join(HERE, name + ".png")
        subprocess.run(["inkscape", svg, "-o", png, "-w", "2000", "-b", "white"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True)
        print("wrote", os.path.relpath(png, HERE))
    for side in ("top", "bottom"):
        png = os.path.join(HERE, f"render_{side}.png")
        r = subprocess.run(["kicad-cli", "pcb", "render", "--side", side, "--width", "2000", "--height", "900", "--zoom", "2.3", "--background",
                            "opaque", "--quality", "high", "-o", png, BOARD_FILE], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        print("wrote" if r.returncode == 0 else "FAILED", os.path.relpath(png, HERE))


# ------------------------------------------------------------------------------------------------ routability probe
def probe(out):
    """Write a scratch copy for Freerouting into `out` (keep it outside the repository): GND zone on In1.Cu, power classes thinned
    to 0.4 mm (the router cannot neck down at a pin), DSN export. Then run, for example:
      freerouting-offline -de <out>/probe.dsn -do <out>/probe.ses --router.autorouter.max_passes=8 --router.max_threads=2 \
          --router.optimizer.enabled=false
    and `python3 layout_main.py probe-result <out>`. Nothing goes back into the repository's board."""
    import shutil
    os.makedirs(out, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copy(os.path.splitext(BOARD_FILE)[0] + ext, os.path.join(out, "probe" + ext))
    shutil.copy(os.path.join(os.path.dirname(BOARD_FILE), "fp-lib-table"), os.path.join(out, "fp-lib-table"))
    pro = os.path.join(out, "probe.kicad_pro")
    d = json.load(open(pro))
    for c in d["net_settings"]["classes"]:
        if c["name"] != "Default":
            c["track_width"] = min(c["track_width"], 0.4)
    json.dump(d, open(pro, "w"), indent=2)
    b = pcbnew.LoadBoard(os.path.join(out, "probe.kicad_pcb"))
    outl = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outl)
    z = pcbnew.ZONE(b)
    z.SetLayer(pcbnew.In1_Cu)
    z.SetNet(b.FindNet("GND"))
    o = outl.Outline(0)
    z.Outline().NewOutline()
    for k in range(o.PointCount()):
        z.Outline().Append(o.CPoint(k).x, o.CPoint(k).y)
    z.SetLocalClearance(nm(0.3))
    z.SetMinThickness(nm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(os.path.join(out, "probe.kicad_pcb"))
    print("DSN written:", pcbnew.ExportSpecctraDSN(b, os.path.join(out, "probe.dsn")), os.path.join(out, "probe.dsn"))


def probe_result(out):
    """Import <out>/probe.ses into the scratch copy, refill, DRC, print the unrouted connections by net."""
    b = pcbnew.LoadBoard(os.path.join(out, "probe.kicad_pcb"))
    pcbnew.ImportSpecctraSES(b, os.path.join(out, "probe.ses"))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    routed = os.path.join(out, "probe_routed.kicad_pcb")
    b.Save(routed)
    js = os.path.join(out, "probe_drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", js, routed],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    un = json.load(open(js)).get("unconnected_items", [])
    nets = {}
    for u in un:
        m = re.findall(r"\[([^\]]+)\]", " ".join(i.get("description", "") for i in u.get("items", [])))
        nets[m[0] if m else "?"] = nets.get(m[0] if m else "?", 0) + 1
    print(f"unrouted connections: {len(un)}")
    print(", ".join(f"{k} {v}" for k, v in sorted(nets.items(), key=lambda kv: (-kv[1], kv[0]))))


# ------------------------------------------------------------------------------------------------ main
def place():
    board = pcbnew.LoadBoard(BOARD_FILE)
    setup_board(board)
    pl = Placer(board)
    missing = [a for a, *_ in FIXED if a not in pl.fps] + [a for a, *_ in AUTO if a not in pl.fps]
    if missing:
        raise SystemExit("not in the board: " + ", ".join(missing))
    for a, side, x, y, rot in FIXED:
        pl.put(a, side, x, y, rot)
    for a, side, grow, inner, allowed in ESCAPE:
        pl.escape_ring(a, side, grow, inner, allowed)
    listed = {a for a, *_ in FIXED}
    unknown = [a for a in HOLD if a not in pl.fps or a in listed]
    if unknown:
        raise SystemExit("HOLD: not in the board, or also in FIXED: " + ", ".join(unknown))
    for a, sides, rule, *rest in AUTO:
        if a in listed:
            continue          # (stage 4) a part given a FIXED place keeps it (vis5.rbst)
        if a in HOLD:
            pl.put(a, *HOLD[a])                # (stage 6) at its turn, at the place given
        else:
            pl.auto(a, sides, rule, *rest)
        listed.add(a)
    # every footprint not in the two tables (small passives): by connections, bottom first, in a fixed order (block, then address)
    rest = sorted(a for a in pl.fps if a not in listed and a not in ("h1", "h2", "h3", "h4"))
    for a in rest:
        if a in HOLD:
            pl.put(a, *HOLD[a])
        else:
            pl.auto(a, ["B", "F"], ("net",))
    for fp in board.GetFootprints():
        if addr(fp) not in ("h1", "h2", "h3", "h4"):
            tidy_reference(fp)
            # (stage 2) the silkscreen keeps the references of the parts a person handles or probes (ICs, connectors, fuses
            # (holders until 2026-12-05), inductors, transistors, switches, lights, test pads); the small resistors, capacitors and diodes, whose
            # 1 mm text cannot sit beside them on this board, have it hidden (netlist.md and fab/main-cpl.csv give their places)
            ref = fp.GetReference()
            fp.Reference().SetVisible(not re.match(r"^(R|C|D)\d", ref))
    ics = sorted(pl.fps[a].GetReference() for a in ("chg.u1", "chg.q1", "aon.u1", "vis5.u1", "mot.ch_l.u", "mot.ch_r.u", "mot.ch_b.u"))
    board.Save(BOARD_FILE)
    patch_stackup_text()
    write_project_rules(ics)
    print(f"placed {len(pl.done)} footprints ({len(FIXED)} from FIXED, {len(AUTO)} from AUTO, {len(rest)} by connections; {len(HOLD)} of the last two "
          f"groups at a place held in HOLD); holes h1..h4 left to outline.py")


def route():
    """Copper: remove every track, via and zone, draw the pre-routed copper of layout_route.py, add the stored autorouter
    result (layout_routed.json), fill the zones, save."""
    import layout_route as R
    board = pcbnew.LoadBoard(BOARD_FILE)
    n = R.build(board)
    board.Save(BOARD_FILE)
    print("route: {zones} zones, {pre_vias} pre-routed vias, {pre_tracks} pre-routed track segments, "
          "{routed_tracks} routed track segments and {routed_vias} routed vias from layout_routed.json, "
          "{stitch} ground stitching vias, {island_vias} island vias, {pad_ties} ground ties; filled".format(**n))
    for s in n["islands_without_via"]:
        print(f"   ground-pour island with no room for a via: {s}")


def unique_uuids(path):
    """atopile copies the UUIDs of a footprint's pads and drawings into every copy of the footprint, so KiCad's DRC report names
    the wrong copy (and the wrong place) of an item. For a report that must locate items, give every repeated UUID a fresh one
    (only in scratch copies; the board itself keeps atopile's)."""
    import uuid
    txt = open(path).read()
    seen = set()

    def rep(m):
        u = m.group(1)
        if u in seen:
            return f'(uuid "{uuid.uuid4()}")'
        seen.add(u)
        return m.group(0)
    open(path, "w").write(re.sub(r'\(uuid "([0-9a-f-]+)"\)', rep, txt))


def preroute():
    """The motor outputs (layout_route.PREROUTE_NETS) by the grid router of layout_finish.py on the board with the pre-routed copper
    of layout_route.py only (no autorouter tracks), 0.5 mm wide (MOTOR_1A) with 0.6/0.3 mm vias; written to layout_preroute.json,
    which `route` then draws locked. Run it after `place` when the placement changed, then `route` and `autoroute`."""
    import shutil
    import tempfile
    import layout_route as R
    import layout_finish as F
    if os.path.exists(R.PREROUTED_FILE):
        os.remove(R.PREROUTED_FILE)
    tmpd = tempfile.mkdtemp(prefix="preroute-")
    base = os.path.join(tmpd, "pre")
    board = pcbnew.LoadBoard(BOARD_FILE)
    saved = R.ROUTED_FILE
    R.ROUTED_FILE = os.path.join(tmpd, "none.json")
    R.build(board)
    R.ROUTED_FILE = saved
    board.Save(base + ".kicad_pcb")
    unique_uuids(base + ".kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copy(os.path.splitext(BOARD_FILE)[0] + ext, base + ext)
    js = base + "_drc.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--units", "mm", "-o", js, base + ".kicad_pcb"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    json.dump({"tracks": [], "vias": []}, open(R.PREROUTED_FILE, "w"))
    power = {n for c in NETCLASSES if c[0] in ("PWR_5A", "PWR_3A", "RAIL_2A", "MOTOR_1A") for n in c[5]}
    ok, bad = F.finish(base + ".kicad_pcb", js, lambda n: 0.5, R.PREROUTED_FILE, only_nets=set(R.PREROUTE_NETS), power=power,
                       via_of=lambda n: (0.6, 0.3))
    shutil.rmtree(tmpd)
    print(f"preroute: {ok} motor-output connections routed, {len(bad)} open: {bad}")
    # (stage 3) the regulator rails (RAIL_2A) at their class width 0.8 mm with 0.6/0.3 vias, on the board with the tables, the
    # escapes and the motor outputs; within F.NECK_R of a pin or escape via the track may neck to F.NECK_W where 0.8 does not fit
    # (listed by `check`). Rounds until nothing more is routed. The autorouter and the finisher leave these nets alone.
    rails = {n for c in NETCLASSES if c[0] == "RAIL_2A" for n in c[5]}
    allnecks = []
    for rnd in range(6):
        tmpd = tempfile.mkdtemp(prefix="rails-")
        base = os.path.join(tmpd, "rails")
        board = pcbnew.LoadBoard(BOARD_FILE)
        saved = R.ROUTED_FILE
        R.ROUTED_FILE = os.path.join(tmpd, "none.json")
        R.build(board, routed=False)
        R.ROUTED_FILE = saved
        board.Save(base + ".kicad_pcb")
        unique_uuids(base + ".kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            shutil.copy(os.path.splitext(BOARD_FILE)[0] + ext, base + ext)
        js = base + "_drc.json"
        subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--units", "mm", "-o", js, base + ".kicad_pcb"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        n_open = sum(1 for u in json.load(open(js))["unconnected_items"]
                     if re.findall(r"\[([^\]]+)\]", u["items"][0]["description"])[:1] and
                     re.findall(r"\[([^\]]+)\]", u["items"][0]["description"])[0] in rails)
        if not n_open:
            shutil.rmtree(tmpd)
            break
        F.MARGIN = 6.0 + 3.0 * rnd
        ok, bad, necks = F.finish_rails(base + ".kicad_pcb", js, rails, lambda n: 0.8, R.PREROUTED_FILE, power=power, log=lambda s_: None)
        allnecks += necks
        shutil.rmtree(tmpd)
        print(f"preroute, rails round {rnd + 1}: {n_open} open before, {ok} routed, {len(bad)} failed")
        if not ok:
            break
    print(f"preroute, rails: {len(allnecks)} necked runs: " + ", ".join(f"{n} {l} {ln} mm" for n, l, ln in allnecks))


def escape():
    """(stage 3) The escapes of the fine-pitch ICs (layout_route.escapes): computed on the board with the tables and the motor-output
    pre-routes only, written to layout_escape.json, which `route` draws locked. Run after `place` when the placement changed, before
    `preroute` (rails) and `autoroute`."""
    import layout_route as R
    if os.path.exists(R.ESCAPE_FILE):
        os.remove(R.ESCAPE_FILE)
    board = pcbnew.LoadBoard(BOARD_FILE)
    R.build(board, routed=False)
    classes = {n: c[0] for c in NETCLASSES for n in c[5]}
    d = R.escapes(board, classes)
    json.dump(d, open(R.ESCAPE_FILE, "w"), indent=0)
    print(f"escape: {len(d['vias'])} pins escaped (stub and via), {len(d['missed'])} without room: "
          + ", ".join(f"{r}.{n} {net}" for r, n, net in d["missed"]))


def _drop_reported(data, items):
    """Remove from the stored routes (data) the tracks and vias that DRC items describe: a via by net and position, a track by
    net, layer, an end at the reported position and its length (KiCad reports a track at one end; its neighbours share that point).
    Returns the number removed."""
    vias, tracks = set(), []
    for it in items:
        d = it["description"]
        m = re.match(r"(Via|Track) \[([^\]]+)\] on ([^\s,]+)(?: - [^\s,]+)?(?:, length ([\d.]+) mm)?", d)   # (stage 3: no comma in the layer)
        if not m:
            continue
        x, y = it["pos"]["x"], it["pos"]["y"]
        if m.group(1) == "Via":
            vias.add((m.group(2), round(x, 2), round(y, 2)))
        else:
            tracks.append((m.group(2), m.group(3), x, y, float(m.group(4) or 0)))
    n0 = len(data["tracks"]) + len(data["vias"])
    # (stage 3) KiCad reports some items (copper-to-edge, for example) at their nearest point, not at an end: such a track is found
    # by net, layer and length when exactly one stored track of that net and layer has that length and lies under the point
    def under(tr, x, y):
        vx, vy = tr[5] - tr[3], tr[6] - tr[4]
        l2 = vx * vx + vy * vy
        t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - tr[3]) * vx + (y - tr[4]) * vy) / l2))
        return math.hypot(x - tr[3] - t * vx, y - tr[4] - t * vy) <= tr[2] / 2 + 0.01

    def hit(tr):
        ln = math.hypot(tr[5] - tr[3], tr[6] - tr[4])
        for net, lay, x, y, l in tracks:
            if tr[0] == net and tr[1] == lay and abs(ln - l) < 0.002 and (
                    math.hypot(tr[3] - x, tr[4] - y) < 0.006 or math.hypot(tr[5] - x, tr[6] - y) < 0.006 or under(tr, x, y)):
                return True
        return False
    data["tracks"] = [tr for tr in data["tracks"] if not hit(tr)]
    data["vias"] = [v for v in data["vias"] if (v[0], round(v[1], 2), round(v[2], 2)) not in vias]
    return n0 - len(data["tracks"]) - len(data["vias"])


def finish():
    """Close what the autorouter left open: route the board (layout_route.build with the stored autorouter result), list the open
    connections with KiCad's DRC, route each with the grid router of layout_finish.py (signals 0.2 mm; ground pads by a short track
    to a via into the In1 plane), append the result to layout_routed.json and route again. Since stage 3 it never routes a net of
    the power, rail or motor classes (those are drawn by the tables and `preroute` at their class widths; one left open is reported).
    Repeatable: a second run finds nothing to do."""
    import shutil
    import tempfile
    import layout_route as R
    import layout_finish as F
    power = {n for c in NETCLASSES if c[0] in ("PWR_5A", "PWR_3A", "RAIL_2A", "MOTOR_1A") for n in c[5]}
    rail = {n for c in NETCLASSES if c[0] == "RAIL_2A" for n in c[5]}
    widths = [(0.8, 6.0), (0.8, 12.0)]   # (RAIL_2A width, search margin) of the free passes (stage 4: a second, wider search for
                                         # the connections that need a detour); the rip-up passes use 0.4 mm
    # repair: routed (stored) tracks and vias that DRC finds too close to other copper are taken out of layout_routed.json, so that
    # the grid router routes their connections again (after a change of the drawn copper, for example). Done before the passes and
    # inside each, so that every state measured (and the one kept) is free of such conflicts.
    def drc_of(stitching):
        board = pcbnew.LoadBoard(BOARD_FILE)
        R.build(board, stitching=stitching)
        board.Save(BOARD_FILE)
        tmpd = tempfile.mkdtemp(prefix="finish-")
        base = os.path.join(tmpd, "fin")
        shutil.copy(BOARD_FILE, base + ".kicad_pcb")
        unique_uuids(base + ".kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            shutil.copy(os.path.splitext(BOARD_FILE)[0] + ext, base + ext)
        js = base + "_drc.json"
        subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--units", "mm", "-o", js, base + ".kicad_pcb"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return board, tmpd, base, js

    def repair(stitching=True):
        total = 0
        for rep in range(4):
            board, tmpd, base, js = drc_of(stitching)
            viol = [v for v in json.load(open(js))["violations"] if v["type"] in ("clearance", "shorting_items", "tracks_crossing",
                                                                                    "hole_clearance", "copper_edge_clearance", "hole_to_hole")]
            data = json.load(open(R.ROUTED_FILE))
            removed = _drop_reported(data, [it for v in viol for it in v["items"]])
            if not removed:
                return board, tmpd, base, js, total
            shutil.rmtree(tmpd)
            json.dump(data, open(R.ROUTED_FILE, "w"), indent=0)
            total += removed
        board, tmpd, base, js = drc_of(stitching)
        return board, tmpd, base, js, total

    board, tmpd, base, js, removed = repair()
    shutil.rmtree(tmpd)
    if removed:
        print(f"repair: {removed} stored tracks and vias in conflict with other copper taken out")
    # signals first, on the board without the ground stitching vias (they are placed after routing, in the free spots; with them in
    # place the grid router finds the escape room taken); then ground, on the complete board.
    # Passes: free routing at the RAIL_2A widths, then up to eight rip-up passes (a connection with no free way goes through other
    # nets' routed copper near the connection's two ends, which is taken out and routed again in the next pass; cells ripped through
    # before cost more each time, so the routes spread out: negotiated congestion); the state with the fewest open connections is kept.
    def open_connections(stitching):
        board, tmpd, base, js, removed = repair(stitching)
        dd = json.load(open(js))
        gnd = [u for u in dd["unconnected_items"] if "[GND]" in u["items"][0]["description"]]
        if removed:
            print(f"   repair: {removed} routed tracks and vias in conflict taken out")
        return board, tmpd, base, js, len(dd["unconnected_items"]) - len(gnd), len(gnd)

    allnets = None
    n_rip = int(os.environ.get("FINISH_RIP_PASSES", "8"))       # FINISH_RIP_PASSES=0: repair, the free passes, ground, tidy
    F.RIP_NETS = int(os.environ.get("FINISH_RIP_NETS", str(F.RIP_NETS)))   # (stage 4) victims a rip-up may take out (default 1)
    F.R_LOCAL = float(os.environ.get("FINISH_R_LOCAL", str(F.R_LOCAL)))   # (stage 4) mm from the ends where it may rip (default 2.5)
    passes = [(wr, m, False) for wr, m in widths] + [(0.4, 8.0, True)] * n_rip
    best, best_n, stale = None, None, 0
    for attempt, (wr, F.MARGIN, rip) in enumerate(passes):
        board, tmpd, base, js, n_open, _ = open_connections(False)
        if best_n is None or n_open < best_n:
            best, best_n, stale = json.load(open(R.ROUTED_FILE)), n_open, 0
        else:
            stale += 1
        if not n_open:
            shutil.rmtree(tmpd)
            break
        allnets = allnets or {str(k) for k in board.GetNetsByName().keys()}
        ok, bad = F.finish(base + ".kicad_pcb", js, lambda n: wr if n in rail else 0.2, R.ROUTED_FILE, power=power,
                           log=lambda s: None, only_nets=allnets - {"GND"} - power, ripup=rip)   # (stage 3) never the power, rail or motor nets
        what = (f"rip-up, search margin {F.MARGIN} mm" if rip else f"free routing, search margin {F.MARGIN} mm")
        print(f"finish pass {attempt + 1} (signals, {what}): {n_open} open before, {ok} routed, {len(bad)} still open")
        shutil.rmtree(tmpd)
    else:
        board, tmpd, base, js, n_open, _ = open_connections(False)      # the state after the last pass
        shutil.rmtree(tmpd)
        print(f"after the last pass: {n_open} open")
        if n_open < best_n:
            best, best_n = json.load(open(R.ROUTED_FILE)), n_open
    if best is not None:
        json.dump(best, open(R.ROUTED_FILE, "w"), indent=0)
        print(f"kept the state with {best_n} open signal connections")
    # ground: on the complete board (stitching, island vias, ties)
    board, tmpd, base, js, _, n_gnd = open_connections(True)
    if n_gnd:
        F.MARGIN = 6.0
        ok, bad = F.finish(base + ".kicad_pcb", js, lambda n: 0.2, R.ROUTED_FILE, power=power, log=lambda s: None, only_nets={"GND"})
        print(f"finish, ground: {n_gnd} open before, {ok} routed, {len(bad)} still open")
    shutil.rmtree(tmpd)
    # tidy the stored routes: zero-length tracks, repeated vias (same net, centres within 0.1 mm), and routed tracks and vias that
    # KiCad's DRC reports as dangling (a stub that leads nowhere), until there are none
    data = json.load(open(R.ROUTED_FILE))
    n0 = len(data["tracks"]) + len(data["vias"])
    data["tracks"] = [tr for tr in data["tracks"] if (tr[3], tr[4]) != (tr[5], tr[6])]
    kept = []
    for v in data["vias"]:
        if not any(k[0] == v[0] and math.hypot(k[1] - v[1], k[2] - v[2]) < 0.1 for k in kept):
            kept.append(v)
    data["vias"] = kept
    json.dump(data, open(R.ROUTED_FILE, "w"), indent=0)
    for rep in range(4):
        board = pcbnew.LoadBoard(BOARD_FILE)
        R.build(board)
        board.Save(BOARD_FILE)
        tmpd = tempfile.mkdtemp(prefix="tidy-")
        base = os.path.join(tmpd, "tidy")
        shutil.copy(BOARD_FILE, base + ".kicad_pcb")
        unique_uuids(base + ".kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            shutil.copy(os.path.splitext(BOARD_FILE)[0] + ext, base + ext)
        js = base + "_drc.json"
        subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--units", "mm", "-o", js, base + ".kicad_pcb"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dang = [v for v in json.load(open(js))["violations"] if v["type"] in ("track_dangling", "via_dangling")]
        shutil.rmtree(tmpd)
        data = json.load(open(R.ROUTED_FILE))
        if not _drop_reported(data, [it for v in dang for it in v["items"]]):
            break
        json.dump(data, open(R.ROUTED_FILE, "w"), indent=0)
    data = json.load(open(R.ROUTED_FILE))
    print(f"tidy: {n0 - len(data['tracks']) - len(data['vias'])} stored tracks and vias removed (zero length, repeated, dangling)")
    board = pcbnew.LoadBoard(BOARD_FILE)
    R.build(board)
    board.Save(BOARD_FILE)


def _copper_items(board):
    """Every track and via of the board as {key: [(record, locked), ...]} (one entry per item; identical items repeat); key = kind, net, layer, size and coordinates in nm (a track's
    two ends in sorted order, so that its direction does not matter)."""
    import layout_route as R
    out = {}
    for t in board.GetTracks():
        net = t.GetNetname()
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            w, dr = t.GetWidth(pcbnew.F_Cu), t.GetDrillValue()
            out.setdefault(("V", net, p.x, p.y, w, dr), []).append((["V", net, p.x, p.y, w, dr], t.IsLocked()))
        else:
            a, b = (t.GetStart().x, t.GetStart().y), (t.GetEnd().x, t.GetEnd().y)
            lay = R.NAME_OF_LAYER[t.GetLayer()]
            out.setdefault(("T", net, lay, t.GetWidth()) + tuple(sorted((a, b))), []).append(
                (["T", net, lay, t.GetWidth(), a[0], a[1], b[0], b[1]], t.IsLocked()))
    return out


def _built_items(R, routed_file, routed=True):
    """The copper `route` would draw with this stored-routes file (a scratch board from the file on disk; nothing is saved)."""
    board = pcbnew.LoadBoard(BOARD_FILE)
    saved = R.ROUTED_FILE
    R.ROUTED_FILE = routed_file
    try:
        R.build(board, routed=routed)
    finally:
        R.ROUTED_FILE = saved
    return _copper_items(board)


def _placement_signature(board):
    """Footprints (address, reference, side, position, angle, pad nets) and the net names of a board."""
    sig = {}
    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        sig[addr(fp) + "|" + fp.GetReference()] = (
            fp.GetLayer(), round(mm(pos.x), 3), round(mm(pos.y), 3), round(fp.GetOrientationDegrees() % 360, 2),
            tuple(sorted((p.GetNumber(), p.GetNetname()) for p in fp.Pads())))
    return sig, sorted(str(n) for n in board.GetNetsByName().keys())


def adopt():
    """Read the copper of the board as it stands (hand routing in KiCad) and rewrite layout_routed.json from it, so that `route`
    redraws it. Refused, nothing changed, when the footprints or nets differ from what `place` makes.
    What is routed copper and what is scripted: `route` draws (1) tables, escapes, pre-routes (all locked), (2) the stored routes
    (unlocked), (3) from the result: ground stitching vias, island vias and ground ties (locked). Step 1 is rebuilt on a scratch
    copy without any stored routes. Every track and via of the board that is not in that copy is routed copper, except the locked
    ones that steps 3 produce: those are found by building the board again, once from the unlocked remainder and once from the old
    file; a locked item in neither build is locked, hand-drawn copper and is stored too (drawn unlocked by `route`)."""
    import collections
    import datetime
    import shutil
    import tempfile
    import layout_route as R
    tmpd = tempfile.mkdtemp(prefix="adopt-")
    try:
        # 1 placement and nets must be what `place` makes
        scratch = os.path.join(tmpd, "board")
        os.makedirs(scratch)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            shutil.copy(os.path.splitext(BOARD_FILE)[0] + ext, os.path.join(scratch, "default" + ext))
        shutil.copy(os.path.join(os.path.dirname(BOARD_FILE), "fp-lib-table"), os.path.join(scratch, "fp-lib-table"))
        env = dict(os.environ, LAYOUT_BOARD=os.path.join(scratch, "default.kicad_pcb"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "layout_main.py"), "place"], env=env, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("adopt: `place` failed on the scratch copy, nothing changed:\n" + r.stdout[-500:] + r.stderr[-500:])
        sig_real, nets_real = _placement_signature(pcbnew.LoadBoard(BOARD_FILE))
        sig_place, nets_place = _placement_signature(pcbnew.LoadBoard(env["LAYOUT_BOARD"]))
        diff = sorted(k for k in set(sig_real) | set(sig_place) if sig_real.get(k) != sig_place.get(k))
        if diff or nets_real != nets_place:
            raise SystemExit("adopt refused, nothing changed: the footprints or nets differ from what `place` produces "
                             f"({len(diff)} footprints: {', '.join(diff[:8])}{' ...' if len(diff) > 8 else ''}; "
                             f"nets equal: {nets_real == nets_place}). A hand edit may touch copper only.")
        # 2 scripted copper and routed copper
        none = os.path.join(tmpd, "none.json")
        real = _copper_items(pcbnew.LoadBoard(BOARD_FILE))
        s0 = _built_items(R, none, routed=False)
        old = json.load(open(R.ROUTED_FILE)) if os.path.exists(R.ROUTED_FILE) else {"tracks": [], "vias": []}
        unlocked = [(k, r) for k, v in real.items() if k not in s0 for r, lk in v if not lk]
        locked = [(k, r) for k, v in real.items() if k not in s0 for r, lk in v if lk]

        def mmv(n):
            """nm -> mm with 4 decimals (the file's precision) unless the board holds a finer value than that (KiCad's own 1 nm grid)"""
            r = round(n / 1e6, 4)
            return r if abs(round(r * 1e6) - n) <= 1 else round(n / 1e6, 6)

        def table(recs):
            tracks, vias = [], []
            for rec in recs:
                if rec[0] == "V":
                    vias.append([rec[1], mmv(rec[2]), mmv(rec[3]), mmv(rec[4]), mmv(rec[5])])
                else:
                    tracks.append([rec[1], rec[2], mmv(rec[3])] + [mmv(c) for c in rec[4:8]])
            return tracks, vias

        part = os.path.join(tmpd, "part.json")
        t, v = table([r for _, r in unlocked])
        json.dump({"tracks": t, "vias": v}, open(part, "w"), indent=0)
        made = set(_built_items(R, part)) | set(_built_items(R, R.ROUTED_FILE if os.path.exists(R.ROUTED_FILE) else none))
        hand = [(k, r) for k, r in locked if k not in made]
        stitched = len(locked) - len(hand)
        routed = [r for _, r in unlocked] + [r for _, r in hand]
        tracks, vias = table(routed)
        # keep the old file's order for what stays (so that an unchanged board gives an unchanged file); the rest sorted, after it
        def in_order(new, olds):
            pos = {}
            for i, o in enumerate(olds):
                pos.setdefault(json.dumps(o), []).append(i)
            first, rest = [], []
            for rec in sorted(new):
                q = pos.get(json.dumps(rec))
                (first.append((q.pop(0), rec)) if q else rest.append(rec))
            return [r for _, r in sorted(first, key=lambda x: x[0])] + rest
        tracks, vias = in_order(tracks, old["tracks"]), in_order(vias, old["vias"])
        # 3 the file
        prev = old.get("source", "")
        m = re.search(r"last autorouter run: (.*)$", prev)
        auto = m.group(1) if m else (prev if prev.startswith("Freerouting") else "")
        source = ("adopted from the board file (hand routing in KiCad) on " + datetime.date.today().isoformat() +
                  ("; last autorouter run: " + auto if auto else "; the autorouter's run is not known"))
        data = dict(old)
        data.update({"source": source, "tracks": tracks, "vias": vias})
        ordered = {k: data[k] for k in ("source", "tracks", "vias")}
        ordered.update({k: x for k, x in data.items() if k not in ordered})
        def keys(tr, vi):
            kk = collections.Counter()
            for n, l, w, x0, y0, x1, y1 in tr:
                kk[("T", n, l, round(w * 1e6)) + tuple(sorted(((round(x0 * 1e6), round(y0 * 1e6)), (round(x1 * 1e6), round(y1 * 1e6)))))] += 1
            for n, x, y, d, dr in vi:
                kk[("V", n, round(x * 1e6), round(y * 1e6), round(d * 1e6), round(dr * 1e6))] += 1
            return kk
        k_old, k_new = keys(old["tracks"], old["vias"]), keys(tracks, vias)
        with open(R.ROUTED_FILE, "w") as f:
            json.dump(ordered, f, indent=0)
        by = {}
        for k, c in (k_new - k_old).items():
            by.setdefault(k[1], [0, 0])[0] += c
        for k, c in (k_old - k_new).items():
            by.setdefault(k[1], [0, 0])[1] += c
        print(f"adopt: stored {len(tracks)} track segments and {len(vias)} vias in layout_routed.json "
              f"(before: {len(old['tracks'])} and {len(old['vias'])})")
        print(f"  scripted copper left out: {sum(len(v) for v in real.values()) - len(unlocked) - len(locked)} items from the tables, escapes and pre-routes, "
              f"{stitched} locked stitching, island vias and ties")
        print(f"  locked but not scripted (hand-drawn, stored; `route` draws them unlocked): {len(hand)}")
        print(f"  new {sum((k_new - k_old).values())}, gone {sum((k_old - k_new).values())} against the old file")
        for n, (a, g) in sorted(by.items()):
            print(f"    {n or '(no net)'}: {a} new, {g} gone")
        print("  next: python3 layout_main.py route; python3 layout_main.py check")
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)


def fab():
    """Manufacturing files into fab/ (layout_fab.py); refused, with nothing written, while KiCad's DRC shows any unconnected item
    or any error."""
    import layout_fab
    layout_fab.main(BOARD_FILE)


COMMANDS = {"place": place, "check": None, "pictures": pictures, "route": route, "fab": fab, "preroute": preroute,
            "finish": finish, "escape": escape, "adopt": adopt}

if __name__ == "__main__":
    if not ((len(sys.argv) == 2 and sys.argv[1] in COMMANDS) or
            (len(sys.argv) == 3 and sys.argv[1] in ("probe", "probe-result", "autoroute"))):
        raise SystemExit("usage: layout_main.py place | escape | preroute | route | adopt | autoroute <scratch dir> | finish | check | pictures | fab | probe <scratch dir> | "
                         "probe-result <scratch dir>")
    if sys.argv[1] == "probe":
        probe(os.path.abspath(sys.argv[2]))
    elif sys.argv[1] == "probe-result":
        probe_result(os.path.abspath(sys.argv[2]))
    elif sys.argv[1] == "autoroute":
        import layout_route as R
        R.autoroute(BOARD_FILE, os.path.abspath(sys.argv[2]))
    elif sys.argv[1] == "check":
        b = pcbnew.LoadBoard(BOARD_FILE)
        check(b)
    else:
        COMMANDS[sys.argv[1]]()

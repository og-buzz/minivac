#!/usr/bin/env python3
"""Placement and copper of the POWER board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like
pcb/drives/layout_drives.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_power.py        # outline, holes, fiducials, every part placed, rules, copper, checks, DRC, pictures
    python3 layout_power.py --no-pictures
    python3 layout_power.py autoroute DIR            # Freerouting (offline wrapper) on a copy in DIR -> layout_routed.json
    python3 layout_power.py adopt                    # store the board file's copper (after work by hand in KiCad)
    python3 layout_power.py --trial --size 80x48     # a trial outline: writes build/trial.kicad_pcb, leaves the board file alone

The engines are shared by the three boards: ../control/splitlib.py (outline, search, checks) and ../control/splitroute.py (copper).
Board-local coordinates in mm, x to the right, y from the FRONT edge (0) to the REAR edge (H); all parts on the top side; 4 copper
layers (In1 GND plane, In2 VSYS plane, both untouched by tracks).

Charger (BQ25798, U2) layout rules, from TI's layout guidance as carried in pcb/board/charger.ato and NOTES.md; the placement below
and the copper in route_table() keep them:
  C1  U2 turned 180 degrees: its power pins (VSYS 25, SW2 26, GND 27, SW1 28, PMID 29) face the rear, the inductor L2 sits behind it,
      SW1 and SW2 run straight back to L2's pads; the PMID capacitors sit right of that path at pin 29, the SYS capacitors left of it
      at pin 25 (the 0.1 uF C24 and the 10 uF C19 behind it, so L2's pads start 9.8 mm behind the pin ends), so both loops
      (PMID - high-side switch - GND, SYS - low-side - GND) are short and close on the top layer.
  C2  Ground: GND pins 10, 11 and 27 are joined on the top layer under U2's body (inner pad ends; no pins there) and go down to the
      In1 ground plane through five vias under the body (NO via on any pad, PCBWay rule); pin 27 has no tongue between SW1 and
      SW2. Each PMID, SYS, BAT, VBUS, REGN capacitor has its own ground via at its ground pad, not under the switch nodes; the
      PMID and SYS 0.1 uF (C16, C24) two each, the SYS 10 uF C19 three. That island is closed on top (signal pins on three sides, SW1 and SW2 0.2 mm apart
      round pin 27), so the capacitors' grounds meet it through In1.
  C3  Nothing sensitive under or beside the switch nodes: the corridor between U2's rear pins and L2 takes no part; the bottom
      layer under SW1, SW2 and L2 is a ground pour that the router treats as copper, so only the two BTST return links (SW nets
      themselves) run there; on top a ground block round L2's body keeps the routing away from its sides; In1 under them is
      solid ground, In2 is the VSYS plane. The regulators' inductors L1 and L3 have the same bottom ground block.
  C4  VBUS capacitors (C25, C26 and the 0.1 uF) and the snubber at the VBUS pins (right side of U2, toward the USB-C input);
      BAT capacitors at pins 22/23 (left side, toward the BATFET Q1 and the pack input); REGN, BTST capacitors at their pins.
  C5  The setting pins leave on the left side, away from the power stage, in the 2.7 mm between U2 and Q1's gate pad: NTC, ILIM
      and BATP drop to the bottom layer at once (three vias in front of the pins) and run left under their parts; BTST2 goes to
      C12 in front of the gap; PROG and INT straight forward to R12 and R10. The I2C, QON and CE lines leave on the front side
      toward J21. BTST2 swings with SW2 (rule 7 keeps BATP and TS away from the switch nodes): at 0.4 mm pitch BATP and PROG run
      beside it at 0.2 mm along the pads; beyond the pad ends BATP turns away after 0.55 mm and PROG keeps 0.4 mm from BTST2's
      line forward (the In1 plane lies between them and the bottom layer).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "control"))
import splitlib as S  # noqa: E402
import splitroute as R  # noqa: E402

SIZE = (76.0, 46.0)                      # outline W x H (mm); panelised by PCBWay (pcb/SPLIT.md, section 4)
UX, UY = 34.0, 18.0                      # charger U2: J21 (seam C) centred in front of it, its front side 6.8 mm behind J21's courtyard
LY = UY + 13.7                           # charger inductor L2's centre: its pads' front ends 9.8 mm behind U2's rear pin ends, room
                                         # for a SYS 10 uF at pin 25 (3.2 mm further back than until 2026-12-08)


def u(dx, dy):
    """A point given from U2's centre (board-local mm)."""
    return (round(UX + dx, 4), round(UY + dy, 4))


def make_cfg(W, H):
    """The board table for an outline W x H. Places are tied to the edges they serve (cable headers at the front edge y = 0, pack
    input at the left end, USB-C at the right end, fan power at the rear) or to the charger U2 at (UX, UY). The charger's power
    stage is placed part by part (C1..C5 above), so that the copper drawn in route_table() meets its pads."""
    keep_sw = (UX - 1.4, UY + 2.6, UX + 1.4, LY - 3.8)    # C3: between U2's rear pins and L2, between the SYS and PMID copper
    keep_sig = (UX - 2.6, UY - 6.5, UX + 2.4, UY - 2.8)   # C5: in front of U2, kept for the I2C, QON and CE lines to J21
    keep_set = (19.3, 11.2, UX - 2.5, UY - 0.5)           # C5: the setting parts' rows and their lines to U2's left pins
    keep_pwr = [(UX - 5.0, UY + 2.4, UX - 1.6, LY - 3.8),   # the SYS copper, its vias and the SYS 10 uF C19 (route_table)
                (UX + 1.4, UY + 4.4, UX + 4.1, LY - 3.6),   # right of SW1 in front of L2: kept empty, as when L2 stood there
                (38.4, 26.3, 41.3, 31.8),                   # C19's place until 2026-12-08: kept empty
                (UX + 1.6, UY + 2.4, UX + 12.2, UY + 4.4),  # the PMID copper
                (UX + 2.4, UY - 4.2, UX + 24.0, UY + 2.4),  # the VBUS copper, U2 to the fuse F1
                (UX - 10.2, UY - 0.2, UX - 2.2, UY + 2.6)]  # the BAT_IC copper, Q1 to U2
    return {
        "name": "POWER",
        "here": HERE,
        "size": (W, H),
        "layers": 4,
        "signal_layers": 2,                   # F.Cu and B.Cu (In1 GND, In2 VSYS)
        "planes": [("In1.Cu", "GND"), ("In2.Cu", "VSYS")],
        "plane_nets": {"GND", "VSYS"},
        "power_nets": ["VSYS", "VMOT", "VFAN", "VBUS", "VBUS_RAW", "PACK+", "BAT", "CHG_BAT_IC", "CHG_PMID", "CHG_SW1", "CHG_SW2",
                       "+5V_VIS", "+3V3_AON", "V5_SW", "AON_SW"],
        "global_nets": {"GND", "VSYS", "+3V3_AON"},
        "fanout": {"chg.u1": 2.3},           # clear ring beyond the pad ends that the worst-case fan-out needs (escape_trial.py)
        "fids": {"fid1": (5.5, 10.0), "fid2": (W - 5.5, 12.0), "fid3": (12.5, H - 5.5)},   # an L over the board; dots 5 mm in
        "keepouts": [keep_sw, keep_sig, keep_set] + keep_pwr + KEEP_POURS,
        "edge_ok": {"chg_in.j1": -0.5,        # USB-C: its front face on the right edge (the receptacle must meet the shell's opening)
                    "j_pd": S.HEADER_EDGE, "j_pc": S.HEADER_EDGE},   # the cable headers: mating face 1.0 mm inside the front edge
        "halo": {"chg.u1": 0.5},              # room round the 0.4 mm QFN for its fan-out (pcb/control/escape_trial.py)
        "height_ok": (),
        "fixed": {
            # cable headers at the front edge (right angle)
            "j_pd": S.microfit_front(12.2),   # seam A, power cable to DRIVES: VMOT pins (1, 2) in the row nearer the edge
            "j_pc": S.idc_front(UX - 9.0, S.IDC200_FACE),   # seam C, 2.00 mm 2 x 10 to CONTROL, centred in front of U2
            # leads at the edges
            "pk.cn_pwr": {"rot": 90, "x0": 1.0, "y0": 14.8},    # XT30 pack input, left end, mating face toward -x
            "chg.j_ntc": {"rot": 90, "x0": 1.0, "y0": 29.6},    # pack thermistor lead (PH side entry), left end below the XT30
            "chg_in.j1": {"rot": 90, "x": W - 3.7, "cy": 20.0},  # USB-C, right end, mouth toward +x, front face on the edge
            "vf.j_fanpwr": {"rot": 90, "x1": W - 1.0, "cy": 32.6},   # fan power (VH side entry), right end behind USB-C and SW1, mating face toward +x
            # pack path: XT30 -> shunt -> BATFET -> charger; the pack monitor behind the shunt, its Kelvin lines from the shunt's pads
            "mon.rs": {"rot": 0, "x0": 17.4, "cy": 24.5},       # 1206 shunt between PACK+ (left, from J3 pin 2) and BAT (right)
            "mon.u1": (20.1, 31.5, 0),
            "mon.rfp": (19.1, 27.8, 270), "mon.rfn": (21.2, 27.8, 270),   # the sense filter resistors, each fed by a Kelvin tap
            "mon.cf": (24.4, 28.9, 270), "mon.cvs": (24.4, 32.45, 90),       # filter capacitor and supply 0.1 uF at U3's right pins
            "chg.d_ntc": (10.0, 31.2, 90), "chg.r_ntc": (12.6, 32.4, 0),      # NTC lead clamp and series resistor at J2
            "chg.q1": (27.0, 19.4, 180),                         # BATFET: drain (BAT) toward the shunt, sources toward U2's BAT pins
            "chg.cbat1": (25.07, 24.25, 270),                    # BAT capacitors behind Q1, on the BAT_IC copper from Q1's sources
            "chg.cbat2": (27.9, 24.25, 270),
            # charger power stage (C1..C5 above)
            "chg.u1": (UX, UY, 180),
            "chg.l1": (UX, LY, 180),
            # SYS (pin 25): the 0.1 uF C24 across the island right behind the BAT copper, its VSYS pad toward the pin; the 10 uF C19
            # behind it on the island, its VSYS pad toward the pin, its ground pad toward L2 (both boxes touch C9's, U2's, Q1's and
            # L2's; that is what sets LY)
            "chg.csys_hf": (30.51, 21.31, 180),
            "chg.csys1": (31.465, 25.025, 270),
            "chg.cpmid_hf": u(2.0, 3.7) + (270,),                # PMID 0.1 uF at pin 29
            "chg.cpmid1": u(5.5, 4.9) + (270,),                  # PMID 10 uF, on the PMID copper right of SW1
            "chg.cpmid2": u(8.33, 4.9) + (270,),
            "chg.cpmid3": u(11.16, 4.9) + (270,),
            "chg.cbtst1": u(3.7, 0.55) + (0,),                   # BTST1 47 nF right of pin 4, its SW1 end down to the bottom layer
            "chg.creg": u(4.3, -1.36) + (0,),                    # REGN 4.7 uF right of pin 5
            "chg.cvbus_hf": u(3.7, -3.3) + (0,),                 # VBUS 0.1 uF at the VBUS corner (pins 8, 9)
            "chg.cbtst2": (30.15, 15.5, 90),                      # BTST2 47 nF left in front of U2, its SW2 end by the bottom layer
            # C5: the charger's setting parts in three rows left in front of U2, next to the left-side pins they serve (NTC, ILIM,
            # BATP, PROG, INT), away from the power stage; REGN reaches them by the bottom layer in front of U2
            # setting parts (C5): front row NTC divider, INT pull-up, PROG; second row ILIM divider and the BATP capacitor;
            # the BATP resistor with its BAT end in the BAT copper
            "chg.rt2": (21.05, 12.25, 180), "chg.rt1": (24.5, 12.25, 180), "chg.rint_pu": (27.95, 12.25, 0),
            "chg.rprog": (31.4, 12.25, 0),
            "chg.cbatp": (20.6, 14.24, 0), "chg.rilim_top": (23.67, 14.24, 180), "chg.rilim_bot": (27.12, 14.24, 180),
            "chg.rbatp": (21.4, 17.5, 270),
            # the other 10 uF on VSYS (all the same part, CL31A106KAHNNNE): C20 right of L2 on a VSYS pour with two vias; each
            # regulator's own 10 uF (C2 for U1, C81 for U15) sits on its VIN pin's copper, 5.4 and 4.8 mm from the pin; SYS
            # capacitors C22, C23 take the places the search gave C2 and C81
            "chg.csys2": (44.6, 27.7, 0),
            "aon.cin1": (17.155, 41.57, 270),                    # on a track from F2's VSYS pour, which also feeds U1's VIN
            "vis5.cin1": (43.11, 34.45, 90),                     # on a track to C83 and U15's VIN
            "chg.csys4": (50.76, 28.55, 0), "chg.csys5": (58.36, 26.2, 0),
            "chg.cvbus1": u(9.0, 0.6) + (0,),                    # VBUS 10 uF on the VBUS copper
            "chg.cvbus2": u(9.0, -2.23) + (0,),
            "chg_in.d1": u(14.6, -0.4) + (90,),                  # VBUS clamp, on the charger side of the fuse
            "chg.rsnub": u(13.0, -4.6) + (90,),                  # VBUS snubber, in front of the VBUS copper
            "chg.csnub": u(16.9, -5.35) + (0,),
            "chg_in.f1": (58.92, 16.0, 180),                     # VBUS fuse, VBUS_RAW toward J1
            # regulators: always-on 3.3 V rear left, switched 5 V rear right; each IC with its switch pin facing its inductor's pad
            "aon.l1": (25.0, H - 4.675, 0),
            "aon.u1": (22.0, H - 9.7, 0),
            "vis5.l1": (45.0, H - 4.675, 180),
            "vis5.u1": (48.6, H - 10.3, 0),
            # each regulator's 0.1 uF across its VIN and GND pins (left side), the output capacitors in the gap between the two
            # inductors, next to each output pad; the 10 uF input capacitors are placed by the search (VSYS is the In2 plane)
            "aon.cin_hf": (19.55, H - 10.12, 270), "vis5.cin_hf": (46.0, H - 10.15, 270),
            # 3.3 V: the bootstrap pair right of U1 (BST and SW pins), SS and FB leaving upward past it to C7, R2, R3
            "aon.rbst": (24.65, H - 10.07, 90), "aon.cbst": (26.75, H - 10.12, 270),
            "aon.rfbt": (28.0, H - 12.9, 180), "aon.rfbb": (28.0, H - 14.9, 0), "aon.css": (28.0, H - 17.0, 0),
            "aon.cout1": (31.45, H - 4.7, 90), "aon.cout2": (34.3, H - 4.7, 90),
            "vis5.cout1": (38.55, H - 4.7, 90), "vis5.cout2": (39.55, H - 11.3, 90),   # C85 right of L2's box
            "vis5.rbst": (51.34, H - 10.8, 90), "vis5.cbst": (51.59, H - 6.8, 90), "vis5.rfbt": (48.84, H - 13.8, 270),
            "vis5.rfbb": (52.09, H - 14.05, 0), "vis5.css": (46.34, H - 14.05, 90), "vis5.rpd": (53.86, H - 10.8, 90),
            # fuses: VSYS (pad 1) from the In2 plane through vias, so each fuse sits at the lead it feeds
            "mot.f1": (14.7, 36.32, 180),                        # motor fuse F2, VMOT (pad 2) on its left, to J20 by the bottom layer
            "vf.f1": (58.075, 39.58, 0),                         # fan fuse F3, VFAN (pad 2) toward J18 pin 1
            "vf.cvf": (57.0, 33.0, 90),                          # the fan's 10 uF on the VFAN copper, left of J18
            # the charge status LED and its resistor in front of the VBUS copper
            "chg.led1": (38.25, 12.3, 0), "chg.rled": (41.75, 12.3, 180),
            # test pads, each at the copper it serves
            "tp_bat": (23.67, 20.0, 0), "tp_pack_pos": (15.6, 30.55, 0), "tp_vbus": (53.0, 15.4, 0), "tp_vsys": (52.0, H - 2.6, 0),
            "tp_3v3_aon": (32.4, H - 9.2, 0), "tp_5v_vis": (35.3, H - 9.2, 0),   # behind L2
            "tp_gnd1": (9.6, H - 2.6, 0),
            "tp_mon_alert": (15.6, 33.15, 0),
            "tp_ntc": (9.0, 37.65, 0),                           # the NTC test pad, behind the NTC lead J2
        },
        "order": [
            "chg.csys3",
            "chg.rce_pd", "chg.rstat_pu",
            "aon.cin2", "vis5.cin2",
            "chg", "chg_in", "mon", "aon", "vis5", "vf", "chg.s_qon", "r_vs_t", "tp_.*"],
        "anchors": {
            "chg.rstat_pu": "chg.u1", "chg.csys3": "vf.f1", "aon.cin2": "aon.u1", "vis5.cin2": "vis5.u1",
            "tp_gnd2": "chg_in.j1", "tp_chg_int": "chg.u1",
        },
        "netclasses": NETCLASSES,
        "route": route_table(),
    }


# ---------------------------------------------------------------------------------------------------------------- routing
# Net classes (name, clearance, track width, via diameter, via drill, nets). The currents of the power paths run in the pours and
# wide tracks drawn by route_table() (below); a class width is what the router may use for the rest of a net (a test pad, a sense
# line, a tie to a plane), so it is small enough to meet a 0.4 or 0.5 mm pitch pin. Clearance 0.2 mm on the switch nets and round
# every drawn pour, PCBWay's 0.152 mm elsewhere (U2's corner pins leave between power pins 0.25 mm apart). Currents and temperature rises of the drawn copper: README.md, "Copper".
POWER_NETS = ["VSYS", "VBUS", "VBUS_RAW", "PACK+", "BAT", "CHG_BAT_IC", "CHG_PMID", "VMOT", "VFAN", "+3V3_AON", "+5V_VIS",
              "CHG_VBUS_SNUB"]
SWITCH_NETS = ["CHG_SW1", "CHG_SW2", "AON_SW", "V5_SW"]
NETCLASSES = [
    ("Default", 0.152, 0.2, 0.6, 0.3, []),
    ("Ground", 0.152, 0.3, 0.6, 0.3, ["GND"]),
    ("Power", 0.152, 0.3, 0.6, 0.3, POWER_NETS),
    ("Switch", 0.2, 0.25, 0.6, 0.3, SWITCH_NETS),
]
VIA = (0.6, 0.3)                          # every drawn via: PCBWay's smallest standard via; about 1 A each (README.md, "Copper")
# no automatic placement inside the pours drawn below (the parts that belong in them are fixed)
KEEP_POURS = [(20.4, 17.7, 28.0, 21.6), (20.4, 21.6, 24.0, 25.6),   # BAT, Q1 to the shunt
              (12.6, 22.4, 17.4, 26.6),                              # PACK+, J3 to the shunt
              (9.6, 34.4, 13.4, 38.2), (15.9, 34.4, 19.6, 38.2),     # F2's pads: VMOT and its vias, VSYS and its vias
              (53.2, 37.6, 56.8, 41.4), (55.8, 33.4, 62.8, 37.6),    # F3's VSYS vias, VFAN to J18
              (60.0, 13.6, 69.0, 18.2), (63.2, 15.8, 67.4, 23.3)]    # VBUS_RAW, F1 to J1, and its vias to the bottom

# a ground via beside each ground pad that the routing leaves without one (address, pad, via x, y, bends of the link)
GND_VIAS = [("chg.rt2", 2, 19.43, 12.75), ("chg.rilim_bot", 2, 26.21, 13.35), ("chg.cbatp", 2, 21.16, 15.03),
            ("chg.cbat1", 2, 25.07, 27.04), ("chg.cbat2", 2, 27.9, 27.04), ("chg.cpmid1", 2, 39.5, 25.69),
            ("chg.cpmid2", 2, 42.33, 23.29), ("chg.cpmid3", 2, 45.16, 23.29), ("chg.csys2", 2, 45.95, 29.08),
            ("chg.csnub", 2, 53.69, 12.65), ("chg.d_ntc", 2, 11.1, 30.85), ("mon.cvs", 2, 24.74, 30.81),
            ("mon.u1", 7, 20.98, 32.48, [(21.2, 32.0)]), ("aon.u1", 4, 21.61, 37.66), ("vis5.u1", 4, 48.1, 37.11),
            ("aon.rfbb", 2, 29.5, 30.3), ("vis5.css", 2, 46.18, 30.36), ("vis5.cout1", 2, 38.32, 40.99), ("vis5.cout2", 2, 39.55, 31.7),
            ("vis5.cin2", 2, 54.9, 21.95), ("vis5.rpd", 2, 54.76, 34.45)]


def poly(*pts):
    return [tuple(round(v, 4) for v in p) for p in pts]


def charger_copper():
    """The BQ25798's power stage (C1..C5 in the module text), drawn round U2's pads; returns (pours, tracks, vias). Every via is
    0.6 / 0.3 mm and at least 0.152 mm from every pad (no via in a pad, PCBWay)."""
    pours, tracks, vias = [], [], []

    def pour(name, net, pts, clearance=0.2, min_width=0.2, layer="F.Cu"):
        pours.append({"name": name, "net": net, "layer": layer, "outline": poly(*pts), "connect": "solid",
                      "clearance": clearance, "min_width": min_width})

    def via(net, x, y):
        vias.append((net, (round(x, 4), round(y, 4))) + VIA)

    # ground under U2: the inner ends of GND pins 10, 11 and 27 joined on top under the body (no pins there), five vias to In1
    # (all that fit: 0.152 mm from every pad, 0.5 mm hole to hole, clear of the SW2 link at x = UX - 0.45 and the STAT line at
    # x = UX + 1.62 on B.Cu)
    pour("U2 ground", "GND", [u(-1.55, -1.7), u(1.55, -1.7), u(1.55, 1.25), u(-1.55, 1.25)], clearance=0.2, min_width=0.2)
    for dx, dy in ((0.19, -1.14), (1.01, -1.14), (0.19, -0.32), (1.01, -0.32), (0.19, 0.5)):
        via("GND", *u(dx, dy))
    # the two corner pins boxed in by the power pins leave inward, under the body, to a via each (SDRV to Q1's gate, STAT)
    tracks.append(("CHG_SDRV", "F.Cu", 0.15, [u(-1.35, 1.57), u(-1.14, 0.65)]))
    via("CHG_SDRV", *u(-1.14, 0.65))
    # SDRV to Q1's gate on the bottom layer behind U2's left pins (their fan-out keeps the room in front of it), up beside the gate
    tracks.append(("CHG_SDRV", "B.Cu", 0.2, [u(-1.14, 0.65), (32.2, 19.3), (29.2, 19.3), (28.435, 18.535), (28.435, 17.6)]))
    via("CHG_SDRV", 28.435, 17.6)
    tracks.append(("CHG_SDRV", "F.Cu", 0.2, [(28.435, 17.6), R.P("chg.q1", 4)]))
    # left-side pins 16..21 (C5): Q1 leaves 2.7 mm between U2 and its gate pad, so the six lines fan out in that gap. NTC, ILIM
    # and BATP drop at once to the bottom layer (three vias in front of the pins) and run left under the setting parts; BTST2
    # goes to its capacitor C12 in front of the gap; PROG and INT go straight forward to R12 and R10 in the front row.
    tracks.append(("NTC", "F.Cu", 0.2, [R.P("chg.u1", 16), (32.2, 15.4)]))
    via("NTC", 32.2, 15.4)
    tracks.append(("NTC", "B.Cu", 0.2, [(32.2, 15.4), (32.05, 15.25), (23.0, 15.25), (22.77, 15.02), (22.77, 13.2)]))
    via("NTC", 22.77, 13.2)
    tracks.append(("NTC", "F.Cu", 0.2, [(22.77, 13.2), (22.77, 12.25)]))
    tracks.append(("NTC", "F.Cu", 0.2, [R.P("chg.rt2", 1), R.P("chg.rt1", 2)]))
    tracks.append(("CHG_ILIM", "F.Cu", 0.2, [R.P("chg.u1", 17), (31.65, 16.8), (31.25, 16.4), (31.25, 15.85)]))
    via("CHG_ILIM", 31.25, 15.85)
    tracks.append(("CHG_ILIM", "B.Cu", 0.2, [(31.25, 15.85), (27.87, 15.85)]))
    via("CHG_ILIM", 27.87, 15.85)
    tracks.append(("CHG_ILIM", "F.Cu", 0.2, [(27.87, 15.85), R.P("chg.rilim_bot", 1)]))
    tracks.append(("CHG_ILIM", "F.Cu", 0.2, [(27.87, 15.85), (27.37, 15.35), (22.92, 15.35), R.P("chg.rilim_top", 2)]))
    # BATP (rule 7) turns away from BTST2 as soon as ILIM's line above it has gone up, 0.55 mm beyond the pad end
    tracks.append(("CHG_BATP", "F.Cu", 0.2, [R.P("chg.u1", 18), (31.25, 17.2), (30.9, 16.85)]))
    via("CHG_BATP", 30.9, 16.85)
    tracks.append(("CHG_BATP", "B.Cu", 0.2, [(30.9, 16.85), (30.8, 16.75), (22.35, 16.75)]))
    via("CHG_BATP", 22.35, 16.75)
    tracks.append(("CHG_BATP", "F.Cu", 0.2, [(22.35, 16.75), R.P("chg.rbatp", 1)]))
    tracks.append(("CHG_BATP", "F.Cu", 0.2, [R.P("chg.rbatp", 1), (20.18, 15.53), R.P("chg.cbatp", 1)]))
    # BTST2 turns forward on C12's own line, straight into it: 0.4 mm of gap to PROG's line beside it (it was 0.2 mm)
    tracks.append(("CHG_BTST2", "F.Cu", 0.2, [R.P("chg.u1", 19), (30.15, 17.6), R.P("chg.cbtst2", 1)]))
    tracks.append(("CHG_PROG", "F.Cu", 0.2, [R.P("chg.u1", 20), (29.55, 18.0), (29.55, 13.3), R.P("chg.rprog", 1)]))
    tracks.append(("CHG_INT", "F.Cu", 0.2, [R.P("chg.u1", 21), (29.15, 18.4), (29.15, 12.25), R.P("chg.rint_pu", 2)]))
    tracks.append(("CHG_STAT", "F.Cu", 0.15, [u(1.35, 1.57), u(1.14, 0.65)]))
    via("CHG_STAT", *u(1.14, 0.65))
    # switch nodes: SW2 (pin 26) and SW1 (pin 28) straight back from the pins, widening to L2's pads (pad 2 SW2 left, pad 1 SW1
    # right); 0.2 mm apart behind GND pin 27, which has its ground under the body. SW2's outer edge turns 0.5 mm later than
    # SW1's, to keep 0.2 mm from C19's ground pad beside it
    L = LY - UY
    pour("SW2", "CHG_SW2", [u(-0.65, 1.95), u(-0.1, 1.95), u(-0.1, L - 3.5), u(-1.7, L - 1.9), u(-1.7, L - 1.1), u(-3.9, L - 1.1),
                            u(-3.9, L - 2.0), u(-1.4, L - 4.0), u(-1.4, 3.2), u(-0.65, 3.2)])
    pour("SW1", "CHG_SW1", [u(0.1, 1.95), u(0.65, 1.95), u(0.65, 3.2), u(1.4, 3.2), u(1.4, L - 4.5), u(3.9, L - 2.0),
                            u(3.9, L - 1.1), u(1.7, L - 1.1), u(1.7, L - 1.9), u(0.1, L - 3.5)])
    # SYS (pin 25): out behind the SDRV corner, then left of SW2 over the island (DS 8.4.1 rule 1): the 0.1 uF C24 first, the
    # 10 uF C19 behind it, both VSYS pads toward the pin; nine vias to the In2 plane in two columns left of C19, none between
    # the pin and the capacitors (the ground return under them in In1 stays whole)
    pour("VSYS at U2", "VSYS", [u(-1.05, 1.95), u(-0.8, 1.95), u(-0.8, 3.0), u(-1.6, 3.0), u(-1.6, 7.61), u(-5.0, 7.61),
                                u(-5.0, 2.85), u(-2.2, 2.85), u(-2.2, 2.4), u(-1.05, 2.4)])
    for x in (29.3, 30.12):
        for y in (22.91, 23.71, 24.51, 25.31):
            via("VSYS", x, y)
    via("VSYS", 31.05, 22.2)
    via("GND", 29.3, 21.31)                        # C24's ground: two vias, left of and behind its ground pad
    via("GND", 30.09, 22.06)
    tracks.append(("GND", "F.Cu", 0.3, [R.P("chg.csys_hf", 2), (29.3, 21.31)]))
    tracks.append(("GND", "F.Cu", 0.3, [R.P("chg.csys_hf", 2), (30.09, 22.06)]))
    # C19's ground pad: a top pour joined to C9's ground pad on its left, three vias to In1 (two left, one behind toward L2,
    # outside L2's body and 0.3 mm from SW2's edge)
    pour("GND at C19", "GND", [(28.5, 25.81), (32.35, 25.81), (32.35, 27.45), (31.5, 28.2), (28.5, 28.2)])
    for x, y in ((29.3, 26.6), (30.12, 26.6), (31.5, 27.85)):
        via("GND", x, y)
    # PMID (pin 29): out behind the STAT corner, then right of SW1: the 0.1 uF (C16) and the three 10 uF
    pour("PMID", "CHG_PMID", [u(0.85, 1.95), u(1.1, 1.95), u(1.1, 2.4), u(2.0, 2.4), u(2.0, 2.6), u(12.2, 2.6), u(12.2, 4.3),
                              u(1.6, 4.3), u(1.6, 3.0), u(0.85, 3.0)])
    via("GND", *u(2.0, 4.85))                      # C16's ground, two vias
    via("GND", *u(2.0, 5.67))
    tracks.append(("GND", "F.Cu", 0.3, [R.P("chg.cpmid_hf", 2), u(2.0, 4.85), u(2.0, 5.67)]))
    # the SYS 10 uF C20 right of L2: its VSYS pad on a pour with two vias to In2 (its ground has its own via, GND_VIAS)
    pour("VSYS at C20", "VSYS", [(40.9, 26.8), (43.85, 26.8), (43.85, 28.6), (40.9, 28.6)])
    via("VSYS", 41.49, 27.25)
    via("VSYS", 41.49, 28.1)
    # BAT (pins 22, 23) to Q1's sources and, behind Q1, to the BAT capacitors C8, C9
    pour("BAT_IC", "CHG_BAT_IC", [u(-5.05, 0.6), u(-2.0, 0.6), u(-2.0, 1.35), u(-2.4, 1.35), u(-2.4, 2.6), u(-5.2, 2.6),
                                  u(-5.2, 5.5), u(-9.9, 5.5), u(-9.9, 3.7), u(-6.0, 3.7), u(-6.0, 0.85), u(-5.05, 0.85)])
    # VBUS (pins 2, 3 and 8, 9): round the REGN / BTST1 island to the 10 uF, the clamp, the snubber and the fuse F1
    pour("VBUS", "VBUS", [u(1.25, -3.55), u(5.55, -3.55), u(5.55, -4.8), u(23.55, -4.8), u(23.55, -1.55), u(13.9, -1.55),
                          u(13.9, 2.4), u(2.2, 2.4), u(2.2, 1.45), u(1.95, 1.45), u(1.95, 0.62), u(2.45, 0.62), u(2.45, 1.0),
                          u(6.45, 1.0), u(6.45, -2.0), u(2.6, -2.0), u(2.6, -1.0), u(1.25, -1.0)])
    # REGN (pin 5) to C17 and a via; BTST1 (pin 4) to C11, whose SW1 end goes down and back under the PMID copper into SW1
    tracks.append(("CHG_REGN", "F.Cu", 0.2, [u(2.0, 0.0), u(2.7, 0.0), u(3.45, -1.0)]))
    tracks.append(("CHG_REGN", "F.Cu", 0.3, [R.P("chg.creg", 1), u(3.6, -0.3)]))
    via("CHG_REGN", *u(3.6, -0.3))
    tracks.append(("CHG_REGN", "B.Cu", 0.25, [u(3.6, -0.3), u(3.6, -3.3), (42.9, 14.7), (43.4, 14.2), (43.4, 12.3)]))
    via("CHG_REGN", 43.4, 12.3)
    tracks.append(("CHG_REGN", "F.Cu", 0.25, [(43.4, 12.3), R.P("chg.rled", 1)]))
    via("GND", *u(5.9, -1.75))                     # C17's ground, two vias (TI 8.4.1 item 3)
    via("GND", *u(5.9, -0.9))
    tracks.append(("GND", "F.Cu", 0.4, [R.P("chg.creg", 2), u(5.9, -1.36)]))
    tracks.append(("GND", "F.Cu", 0.4, [u(5.9, -1.75), u(5.9, -0.9)]))
    tracks.append(("CHG_BTST1", "F.Cu", 0.2, [u(2.0, 0.4), u(3.0, 0.4)]))
    tracks.append(("CHG_BTST1", "F.Cu", 0.3, [u(3.0, 0.4), R.P("chg.cbtst1", 1)]))
    tracks.append(("CHG_SW1", "F.Cu", 0.3, [R.P("chg.cbtst1", 2), u(4.85, 1.2)]))
    via("CHG_SW1", *u(4.85, 1.2))
    tracks.append(("CHG_SW1", "B.Cu", 0.3, [u(4.85, 1.2), u(0.75, 4.0)]))
    via("CHG_SW1", *u(0.75, 4.0))
    # BTST2: C12 in front of U2's left side; its SW2 end down, along the bottom in front of the NTC / ILIM vias and back under U2
    # (between the SDRV via and the ground vias) into SW2
    tracks.append(("CHG_SW2", "F.Cu", 0.3, [R.P("chg.cbtst2", 2), (30.2, 14.3)]))
    via("CHG_SW2", 30.2, 14.3)
    tracks.append(("CHG_SW2", "B.Cu", 0.25, [(30.2, 14.3), u(-0.45, -3.7), u(-0.45, 4.0)]))
    via("CHG_SW2", *u(-0.45, 4.0))
    # VBUS 0.1 uF ground (two vias, TI 8.4.1 item 4); the VBUS 10 uF share one via between their ground pads
    via("GND", *u(4.12, -4.05))
    via("GND", *u(4.95, -4.05))
    tracks.append(("GND", "F.Cu", 0.3, [R.P("chg.cvbus_hf", 2), u(4.12, -4.05), u(4.95, -4.05)]))
    tracks.append(("GND", "F.Cu", 0.6, [R.P("chg.cvbus2", 2), R.P("chg.cvbus1", 2)]))
    via("GND", *u(10.59, -0.815))
    via("GND", *u(16.4, -0.8))                     # the clamp's ground side
    via("GND", *u(16.4, 0.05))
    tracks.append(("GND", "F.Cu", 0.3, [R.P("chg_in.d1", 2), u(16.4, -0.4)]))
    tracks.append(("GND", "F.Cu", 0.3, [u(16.4, -0.8), u(16.4, 0.05)]))
    # snubber: R13 to C18
    tracks.append(("CHG_VBUS_SNUB", "F.Cu", 0.5, [R.P("chg.rsnub", 2), R.P("chg.csnub", 1)]))
    return pours, tracks, vias


def feeds_copper(W, H):
    """Pack input, BATFET drain, USB-C to the fuse, the motor and fan feeds: pours and tracks with their vias."""
    pours, tracks, vias = [], [], []

    def pour(name, net, pts, layer="F.Cu", clearance=0.2):
        pours.append({"name": name, "net": net, "layer": layer, "outline": poly(*pts), "connect": "solid",
                      "clearance": clearance, "min_width": 0.25})

    def via(net, x, y):
        vias.append((net, (round(x, 4), round(y, 4))) + VIA)

    # pack: J3 pin 2 to the shunt R20; the shunt to Q1's drain
    pour("PACK+", "PACK+", [(12.6, 22.5), (19.3, 22.5), (19.3, 24.9), (18.7, 24.9), (18.7, 26.2), (12.6, 26.2)])
    # Kelvin taps: from the inner rear corner of each shunt pad to its filter resistor (R18 PACK+, R17 BAT), apart from the pours
    tracks.append(("PACK+", "F.Cu", 0.3, [R.P("mon.rs", 1, 0.4, 0.6), (19.1, 26.4), R.P("mon.rfp", 1)]))
    tracks.append(("BAT", "F.Cu", 0.3, [R.P("mon.rs", 2, -0.4, 0.6), (21.2, 26.4), R.P("mon.rfn", 1)]))
    pour("BAT", "BAT", [(20.5, 17.9), (27.75, 17.9), (27.75, 21.5), (23.9, 21.5), (23.9, 25.6), (20.5, 25.6)])
    # USB-C: VBUS_RAW from the front VBUS pins (A9/B4) to the fuse on top; the rear pins (A4/B9) by the bottom layer, under CC1/CC2
    pour("VBUS_RAW", "VBUS_RAW", [(60.3, 14.3), (67.25, 14.3), (67.25, 17.2), (68.3, 17.2), (68.3, 17.9), (60.3, 17.9)])
    tracks.append(("VBUS_RAW", "F.Cu", 0.5, [R.P("chg_in.j1", "A4"), (65.45, 22.45)]))
    via("VBUS_RAW", 66.3, 22.45)
    via("VBUS_RAW", 65.45, 22.45)
    tracks.append(("VBUS_RAW", "B.Cu", 1.0, [(66.3, 22.45), (65.45, 22.45), (64.0, 21.0), (64.0, 16.45)]))
    via("VBUS_RAW", 64.0, 17.3)
    via("VBUS_RAW", 64.0, 16.45)
    # motor feed: F2 pad 2 (VMOT) down three vias, along the bottom left of J2 and J3 to J20 pins 1 and 2 (through-hole)
    pour("VMOT at F2", "VMOT", [(10.0, 34.6), (13.3, 34.6), (13.3, 38.0), (10.0, 38.0)])
    for y in (35.3, 36.32, 37.34):
        via("VMOT", 10.55, y)
    tracks.append(("VMOT", "B.Cu", 2.0, [(10.55, 37.34), (10.55, 35.3), (9.6, 34.35), (9.6, 10.07), R.P("j_pd", 1), R.P("j_pd", 2)]))
    # F2 pad 1 and F3 pad 1 (VSYS) from the In2 plane, four vias each; F2's copper also takes the VSYS pad of the 3.3 V
    # regulator's 0.1 uF (C4), the vias between F2's pad and C4's pads
    pour("VSYS at F2", "VSYS", [(16.0, 34.6), (20.65, 34.6), (20.65, 35.75), (18.95, 35.75), (18.95, 38.0), (16.0, 38.0)])
    for y in (35.1, 35.95, 36.8, 37.65):
        via("VSYS", 18.62, y)
    pour("VSYS at F3", "VSYS", [(53.4, 37.8), (56.8, 37.8), (56.8, 41.3), (53.4, 41.3)])
    for y in (38.3, 39.15, 40.0, 40.85):
        via("VSYS", 53.95, y)
    # each regulator's 0.1 uF across VIN and GND on the top layer, the ground pin and the capacitor down one via to In1, the VIN
    # side to the VSYS copper (3.3 V: F2's VSYS pour; 5 V: one via to In2)
    tracks.append(("VSYS", "F.Cu", 0.3, [R.P("aon.u1", 3), R.P("aon.u1", 3, -0.71, 0.0), (20.55, 35.6)]))
    tracks.append(("GND", "F.Cu", 0.3, [R.P("aon.u1", 4), (19.55, 37.05), (19.55, 37.5)]))
    via("GND", 19.55, 37.5)
    tracks.append(("VSYS", "F.Cu", 0.3, [R.P("vis5.u1", 3), R.P("vis5.u1", 3, -0.86, 0.0), R.P("vis5.cin_hf", 1, 0.0, 0.2)]))
    tracks.append(("VSYS", "F.Cu", 0.3, [R.P("vis5.cin_hf", 1), (46.0, 34.25)]))
    via("VSYS", 46.0, 34.25)
    tracks.append(("GND", "F.Cu", 0.3, [R.P("vis5.u1", 4), R.P("vis5.cin_hf", 2, 0.0, -0.1)]))
    tracks.append(("GND", "F.Cu", 0.3, [R.P("vis5.cin_hf", 2), (46.0, 37.45)]))
    via("GND", 46.0, 37.45)
    # each regulator's switch node: SW pin straight back to the inductor's pad, the bootstrap capacitor's SW end joined to it
    tracks.append(("AON_SW", "F.Cu", 0.3, [R.P("aon.u1", 5), (22.9, 37.35)]))
    tracks.append(("AON_SW", "F.Cu", 0.5, [(22.9, 37.35), (22.9, 40.4)]))
    tracks.append(("AON_SW", "F.Cu", 0.3, [R.P("aon.cbst", 2), (26.75, 37.45), (23.2, 37.45), (22.9, 37.35)]))
    tracks.append(("V5_SW", "F.Cu", 0.3, [R.P("vis5.u1", 5), (48.95, 36.84)]))
    tracks.append(("V5_SW", "F.Cu", 0.5, [(48.95, 36.84), (48.95, 40.4)]))
    tracks.append(("V5_SW", "F.Cu", 0.3, [R.P("vis5.cbst", 2), (48.95, 38.5)]))
    # fan feed: F3 pad 2 to J18 pin 1 and its 10 uF
    pour("VFAN", "VFAN", [(56.1, 33.6), (62.6, 33.6), (62.6, 41.3), (59.3, 41.3), (59.3, 37.6), (56.1, 37.6)])
    # a ground via of its own beside the ground pad of the capacitors, regulators and setting parts that the routing left more
    # than 1.2 mm from one (the spots: the nearest free place, found on the routed board); joined to the pad by a short track
    for addr, pad, x, y, *bends in GND_VIAS:
        tracks.append(("GND", "F.Cu", 0.3, [R.P(addr, pad)] + (bends[0] if bends else []) + [(x, y)]))
        via("GND", x, y)
    # bottom ground under the switch nodes and the inductors: no other net may be routed there (the router sees it as copper)
    pour("GND under charger SW", "GND", [(29.6, 19.9), (38.4, 19.9), (38.4, LY + 3.9), (29.6, LY + 3.9)], layer="B.Cu")
    # and on top round L2's body, behind the SW copper and along both sides of it (its edges parallel to the SW copper, so the
    # fill leaves no slivers): no other net passes beside or under L2
    pour("GND round L2", "GND", [(29.3, UY + 7.81), (29.9, UY + 7.81), (29.9, LY - 0.9), (38.1, LY - 0.9), (38.1, UY + 5.0),
                                 (38.7, UY + 5.0), (38.7, LY + 3.9), (29.3, LY + 3.9)])
    pour("GND under L1", "GND", [(19.9, 37.5), (30.1, 37.5), (30.1, H - 0.8), (19.9, H - 0.8)], layer="B.Cu")
    pour("GND under L3", "GND", [(39.9, 37.5), (50.1, 37.5), (50.1, H - 0.8), (39.9, H - 0.8)], layer="B.Cu")
    return pours, tracks, vias


def route_table():
    """The copper of POWER (../control/splitroute.py): the power paths drawn here (charger_copper, feeds_copper), everything else
    from the stored routes (layout_routed.json, Freerouting with the costs below), then ground pours on both outer layers and
    stitching vias. In1 (ground) and In2 (VSYS) are splitlib's planes; no track runs on them."""
    W, H = SIZE
    p1, t1, v1 = charger_copper()
    p2, t2, v2 = feeds_copper(W, H)
    return {
        "routed_file": os.path.join(HERE, "layout_routed.json"),
        "gnd": "GND",
        "plane_layer": "In1.Cu",
        "pours": p2 + p1,                     # later = higher priority: the charger's pours over the bottom ground blocks
        "tracks": t1 + t2,
        "vias": v1 + v2,
        "gnd_pour_layers": ["F.Cu", "B.Cu"],
        "stitch": {"pitch": 2.5, "dia": 0.6, "drill": 0.3, "margin": 0.1},
        "router": {"layer_cost": {"F.Cu": 1.0, "B.Cu": 2.0, "In1.Cu": 100.0, "In2.Cu": 100.0}, "via_cost": 30,
                   "plane_via_cost": 5, "ripup_cost": 100, "passes": 12, "optimizer": False},
        # design currents for the copper report: (net, A, why); the power paths themselves are pours (README.md)
        "currents": [("VMOT", 2.3, "three bridges and the side brush at their limits"), ("VMOT", 5.0, "fuse rating, fault only"),
                     ("+3V3_AON", 0.5, "regulator design point"), ("+5V_VIS", 0.4, "regulator design point")],
    }


def main():
    S.run_board(make_cfg, SIZE, "layout_power")


if __name__ == "__main__":
    main()

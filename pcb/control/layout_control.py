#!/usr/bin/env python3
"""Placement and copper of the CONTROL board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like
pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_control.py      # outline, holes, fiducials, every part placed, rules, all copper (tables, stored routes,
                                   # pours, stitching), checks, DRC, plane and decoupling report, pictures
    python3 layout_control.py --no-pictures
    python3 layout_control.py autoroute DIR    # Freerouting on a copy in DIR (outside the repository) -> layout_routed.json
    python3 layout_control.py adopt            # after hand routing in KiCad: the board file's copper -> layout_routed.json
    python3 layout_control.py planes           # the plane and decoupling report of the board file as it stands
    python3 layout_control.py --trial --size 80x48   # a trial outline: writes build/trial.kicad_pcb, leaves the board file alone

The engines are shared by the three boards: splitlib.py (placement, checks) and splitroute.py (copper), both in this folder.
Board-local coordinates in mm, x to the right, y from the FRONT edge (0) to the REAR edge (H); all parts on the top side.
4 copper layers: F.Cu parts and signals, In1.Cu solid ground (no track), In2.Cu the +3V3_AON plane (no signal), B.Cu signals;
both outer layers carry a ground pour over their free room, joined by stitching vias.

Placement intent:
  - the two flat-cable headers (right angle) along the FRONT edge, mating faces 1.0 mm inside it: J25 (seam B, to DRIVES) on the
    left, J26 (seam C, to POWER) on the right;
  - the supervisor (LQFP-64) in the middle, turned 180 degrees so that its pins 17..32 (current readings, CC and VSYS readings,
    charger lines) face the two headers, with a halo for its fan-out;
  - the encoder-line series resistors and clamps between J25 and the supervisor's encoder pins;
  - the sensor connectors (JST SH, top entry) at the ends and the rear edge with their ESD arrays and pull-ups beside them,
    the I2C switch among them; the camera lead at the right end, the forward (time-of-flight) sensor lead at the left, behind J25;
  - the fan's signal connector at the rear left (the fan's power lead goes to the POWER board's J18);
  - the sounder at the right end in front of the camera lead, the gyro left of the supervisor.
Where the sensor leads attach depends on the body revision (pcb/SPLIT.md); the connector places are the assumption made here.
"""
import collections
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import splitlib as S  # noqa: E402
import splitroute as R  # noqa: E402

SIZE = (87.0, 50.0)                      # outline W x H (mm); panelised by PCBWay (pcb/SPLIT.md, section 4)


def make_cfg(W, H):
    """The board table for an outline W x H. Both flat-cable headers along the front edge (y = 0) set the width: J25 and J26 side by
    side between the front holes' keep-outs; the sensor leads along the left end and the rear edge, the camera lead and the sounder at
    the right end."""
    UX, UY = 46.5, 25.5                  # supervisor, its fan-out ring (2.2 mm beyond the pad ends) clear of J25's courtyard
    return {
        "name": "CONTROL",
        "here": HERE,
        "size": (W, H),
        "layers": 4,
        "signal_layers": 2,
        "planes": [("In1.Cu", "GND"), ("In2.Cu", "+3V3_AON")],
        "plane_nets": {"GND", "+3V3_AON"},
        "power_nets": ["+5V_VIS", "+3V3_SNS"],
        "global_nets": {"GND", "+3V3_AON", "+3V3_SNS"},
        "fanout": {"sup.u1": 2.2, "sns.u3": 1.4},  # clear ring beyond the pad ends that the worst-case fan-out needs (escape_trial.py)
        "fids": {"fid1": (12.0, H - 9.0), "fid2": (W - 5.5, 38.0), "fid3": (W - 22.0, 14.5)},   # dots 5 mm or more from the edges
        "edge_ok": {"j_dc": S.HEADER_EDGE, "j_pc": S.HEADER_EDGE},   # the cable headers: mating face 1.0 mm inside the front edge
        "halo": {"sup.u1": 1.9, "sns.u2": 0.3, "sns.u3": 1.1},   # U12: the worst-case fan-out of escape_trial.py needs 2.2 mm beyond its pad ends
        "fixed": {
            "j_dc": S.idc_front(13.7),          # seam B, 2.54 mm 2 x 13 to DRIVES
            "j_pc": S.idc_front(55.3, S.IDC200_FACE),   # seam C, 2.00 mm 2 x 10 to POWER
            "sup.u1": (UX, UY, 180),            # supervisor
            "sup.j_dbg": {"rot": 90, "cx": UX - 13.0, "cy": UY},   # Tag-Connect beside the SWD pins (pins 45, 46 face left after the turn)
            "sup.bz1": {"rot": 0, "x1": W - 1.0, "y0": 12.0},      # sounder, right end
            "vf.j_cam": {"rot": 90, "x1": W - 1.0, "y0": 25.6},    # camera lead (SH 5-pin), right end
            "vf.j_fansig": {"rot": 0, "x0": 21.0, "y1": H - 1.0},  # fan signal (XH, vertical), rear edge
            "vf.j_btn": {"rot": 180, "x0": 32.5, "y1": H - 1.0},   # second-button lead (PH side entry), rear edge, mating face toward +y
            # sensor connectors (SH, top entry), grouped by the ESD array they share (sensing.ato): the places are assumptions
            "sns.j_dl": {"rot": 90, "x0": 1.0, "y0": 8.0},         # drop left  } one ESD array (D17); left end
            "sns.j_dc": {"rot": 90, "x0": 1.0, "y0": 16.3},        # drop centre}
            "sns.j_dr": {"rot": 90, "x0": 1.0, "y0": 24.6},        # drop right } one ESD array with the flow sensor's SCK/MOSI (D18)
            "sns.j_tof": {"rot": 0, "x0": 8.6, "y0": 16.1},        # forward time-of-flight sensor, behind J25 (top entry)
            "sns.j_flow": {"rot": 0, "x0": 9.0, "y1": H - 1.0},    # optical flow sensor, rear left
            "sns.j_bd": {"rot": 0, "x0": 50.5, "y1": H - 1.0},     # barometer (dust bin) } one ESD array (D5)
            "sns.j_bl": {"rot": 0, "x0": 58.8, "y1": H - 1.0},     # bump left            }
            "sns.j_br": {"rot": 0, "x0": 65.6, "y1": H - 1.0},     # bump right           }
            "sns.u2": {"rot": 90, "x0": 41.0, "y1": H - 1.0},      # I2C switch, rear middle, among the sensor connectors
            "sns.u3": {"rot": 270, "cx": UX - 13.0, "cy": UY + 8.0},   # gyro, left of the supervisor below J16, its 1.4 mm ring clear
        },
        "order": [
            "sup.c_vdd_a", "sup.c_vdd_b", "sup.c_vref", "sup.c_nrst", "sns.u3", "sns.c_imu1", "sns.c_imu2", "sup", "mot", "sns.u1", "sns.cin1", "sns.cout1", "sns.cout2",
            "sns.u3", "sns.u4", "sns.u5", "sns.u6", "sns.u7", "sns.u8", "sns.u9", "sns", "vf", "r_.*", "c_vs", "tp_.*"],
        # Review fixes of 2026-12-08 (README.md, "Review fixes"): ESD clamps at the connectors they protect, so that the track from
        # the connector pin meets the clamp first; the NRST capacitor at the supervisor's pin; the throttle clamp beside the 1 k.
        # Moved after the greedy placement, so that every other part keeps the place the routing was made for.
        "moves": {
            "sns.u7": (8.12, 22.8, 180),        # D17, drop sensors J12 and J11: right of J11, below J15 (no room nearer J12)
            "sns.u6": (12.35, 23.12, 90),       # D16, 0.1 mm right to make room for D17
            "vf.d2": (27.7, 40.4, 270),         # D9, fan signal: in front of J19 pins 2 and 3
            "vf.d3": (33.9, 38.85, 270),        # D10, second button: in front of J17 pin 1
            "sup.c_nrst": (54.1, 23.3, 90),     # C71, 100 nF at U12 pin 12 (NRST), in line with the pin, beyond the pad end
            "sns.c_esd7": (7.4, 27.2, 270),     # C89, D17's 100 nF, below it in R72's place
            "sns.c_esd6": (9.6, 27.2, 270),     # C88, D16's 100 nF (its old place is D17's), beside C89
            "sns.r_dc_scl": (12.5, 28.8, 180),  # R72, DROP_C_SCL pull-up, out of their way, between R73 and R77
            "sns.c_imu2": (30.7, 36.4, 270),    # C62 at U10, turned, its supply pad 2 mm from the gyro (was 3.3), to make room for D10
            "vf.d_thr": (15.9, 34.7, 0),        # D20, FAN_THR clamp, beside the MCU side of the 1 k R106 (was 57 mm away)
        },
        "anchors": {
            "sup.c_vdd_a": "sup.u1", "sup.c_vdd_b": "sup.u1", "sup.c_vref": "sup.u1",
            "sns.c_imu1": "sns.u3", "sns.c_imu2": "sns.u3", "sns.c_mux": "sns.u2", "sns.cin1": "sns.u1", "sns.cout1": "sns.u1",
            "sns.cout2": "sns.u1", "sns.c_bar1": "sns.u4", "sns.c_bar2": "sns.u4", "sns.c_esd": "sns.u5", "sns.c_esd6": "sns.u6",
            "sns.c_esd7": "sns.u7", "sns.c_esd8": "sns.u8", "sns.c_esd9": "sns.u9", "sns.tp_sns": "sns.u1", "vf.cbuf": "vf.u_tlm",
            "sns.u3": "sup.u1", "vf.cesd": "vf.u_esd",
        },
        "netclasses": NETCLASSES,
        "route": route_table(),
    }


# ---------------------------------------------------------------------------------------------------------------- routing
# Net classes (name, clearance, track width, via diameter, via drill, nets). 1 oz outer copper (PCBWay standard); temperature
# rises by IPC-2221, outer layer, for the class width; currents from pcb/SPLIT.md (seam C table) unless marked:
#   Vis5    0.5 mm, clearance 0.2: +5V_VIS from J26 pins 19, 20 to the camera lead J4 and its ESD array, 0.4 A peak (the camera
#           board's module) -> 0.5 C.
#   Rail    0.3 mm: +3V3_AON 0.43 A peak for the whole rail (sensor rail at its 245 mA budget, two encoder supplies at their 75 mA
#           typical limit, the supervisor and the rest taken as 30 mA); it enters on J26 pins 6, 7 (through-hole, straight into
#           the In2 plane), so a track of it carries one part's share: U17's input at most, 0.245 A. +3V3_SNS: U17's output,
#           the 245 mA budget -> 0.4 C. (0.43 A on 0.3 mm would be 1.5 C.)
#   Ground  0.3 mm: ties from ground pads to vias; not wider, so that a tie can leave a 0.5 mm pitch pin (0.4 mm would come
#           within 0.15 mm of the next pad).
#   Default 0.15 mm, clearance 0.152 (PCBWay's minimum): signals and readings, milliamps. Above PCBWay's 0.127 mm; 0.2 mm
#           was tried first (2026-12-06): Freerouting closed it only in its fallback strategy, with longer and more tangled
#           routes (its optimizer score -123 against +41 at 0.15 mm before optimizing), and its optimizer ran for over 25
#           minutes without a result, so it was stopped.
# Vias 0.6 / 0.3 mm everywhere (PCBWay's standard, ring 0.15 mm).
NETCLASSES = [
    ("Default", 0.152, 0.15, 0.6, 0.3, []),
    ("Vis5", 0.2, 0.5, 0.6, 0.3, ["+5V_VIS"]),
    ("Rail", 0.152, 0.3, 0.6, 0.3, ["+3V3_AON", "+3V3_SNS"]),
    ("Ground", 0.152, 0.3, 0.6, 0.3, ["GND"]),
]


U12, U10, J26 = "sup.u1", "sns.u3", "j_pc"
C_VDD, C_VREF = "sup.c_vdd_a", "sup.c_vref"


def supply_tables():
    """Copper drawn by script before the router, locked (board-local mm; P = a pad centre plus an offset):
    - U12 (STM32, turned 180 degrees, pins 1..16 on its right side, pad ends at x + 0.775): VBAT, VREF+ and VDD (pins 6, 7, 8)
      joined just outside the pad ends and run straight on F.Cu to the 100 nF C72 at the same height as pin 8; a +3V3_AON via
      between C72 and the VREF+ 100 nF C74 (both supply pads to it) and a ground via beside their ground pads; VSS (pin 9) to a
      ground via under the package body, right over the In1 ground plane. The 4.7 uF C73 is left to the router (its own vias).
    - U10 (gyro): its ground pins 2, 3 and 6, 7 each pair to one ground via just outside the pads.
    - J26 (seam C) pins 6 and 7 (+3V3_AON, 0.21 A each) on In2: joined diagonally (between pins 5 and 8) and tied from pin 6
      forward into the plane in front of the header. The 2.00 mm pin field's anti-pads meet, so the plane between the pins is
      cut into small islands; the tie (which KiCad counts as a spoke) reaches the whole plane. It runs between the 2.5 mm
      grid points of the stitching vias, which do not look at the inner layers.
    - DECAP_VIAS: a via beside a decoupling pad (or an IC ground pin) whose nearest via of its plane net was 2 mm or more away
      once routed, joined to the pad by a short track; spots found clear of the routed copper (added after routing)."""
    pin_end = 0.775 + 0.35                     # pad half-length + 0.35 mm: the bar's centre line beyond the pad ends
    bar = [R.P(U12, "6", pin_end, 0), R.P(U12, "8", pin_end, 0)]
    tracks = [
        ("+3V3_AON", "F.Cu", 0.3, [R.P(U12, "6"), R.P(U12, "6", pin_end, 0)]),
        ("+3V3_AON", "F.Cu", 0.3, [R.P(U12, "7"), R.P(U12, "7", pin_end, 0)]),
        ("+3V3_AON", "F.Cu", 0.3, [R.P(U12, "8"), R.P(U12, "8", pin_end, 0), R.P(C_VDD, "1")]),
        ("+3V3_AON", "F.Cu", 0.3, bar),
        ("+3V3_AON", "F.Cu", 0.3, [R.P(C_VREF, "1"), R.P(C_VREF, "1", 0, 1.0), R.P(C_VDD, "1")]),
        ("GND", "F.Cu", 0.3, [R.P(C_VREF, "2"), R.P(C_VREF, "2", 0.5, 1.0), R.P(C_VDD, "2")]),
        ("GND", "F.Cu", 0.3, [R.P(U12, "9"), R.P(U12, "9", -1.6, 0)]),
        ("GND", "F.Cu", 0.3, [R.P(U10, "2"), R.P(U10, "2", -0.25, -1.1)]),
        ("GND", "F.Cu", 0.3, [R.P(U10, "3"), R.P(U10, "2", -0.25, -1.1)]),
        ("GND", "F.Cu", 0.3, [R.P(U10, "6"), R.P(U10, "6", -1.15, 0.25)]),
        ("GND", "F.Cu", 0.3, [R.P(U10, "7"), R.P(U10, "6", -1.15, 0.25)]),
        ("+3V3_AON", "In2.Cu", 0.4, [R.P(J26, "7"), R.P(J26, "6"), R.P(J26, "6", 0.5, -1.3)]),
    ]
    vias = [
        ("+3V3_AON", R.P(C_VREF, "1", 0, 1.0), 0.6, 0.3),
        ("GND", R.P(C_VREF, "2", 0.5, 1.0), 0.6, 0.3),
        ("GND", R.P(U12, "9", -1.6, 0), 0.6, 0.3),
        ("GND", R.P(U10, "2", -0.25, -1.1), 0.6, 0.3),
        ("GND", R.P(U10, "6", -1.15, 0.25), 0.6, 0.3),
    ]
    for addr, pin, net, dx, dy in DECAP_VIAS:
        tracks.append((net, "F.Cu", 0.3, [R.P(addr, pin), R.P(addr, pin, dx, dy)]))
        vias.append((net, R.P(addr, pin, dx, dy), 0.6, 0.3))
    t, v = clamp_tables()
    return tracks + t, vias + v


D17, D16, D9, D10 = "sns.u7", "sns.u6", "vf.d2", "vf.d3"
J11, J12, J19, J17 = "sns.j_dc", "sns.j_dl", "vf.j_fansig", "vf.j_btn"


def clamp_tables():
    """Copper drawn by script before the router, locked (review fixes of 2026-12-08, README.md):
    - ESD clamps: the track from each protected connector pin runs to the clamp pin first; the router goes on from the clamp.
      Each clamp's ground pin has its own via beside it (0.3 mm track, 0.6 / 0.3 via).
    - D17 (turned 180 degrees: drop-left pins 3, 2, 1 on top toward J12, drop-centre pins 4, 5, 6 below): J11's SCL and SDA
      run down between J11 and D17 to pins 4 and 6 from below (SDA under pins 4 and 5); J12's SCL down to pin 3 from above
      and J12's SDA, which must cross it, on B.Cu (a via at each end); the supply pin 5 under the body to D16 pin 5 and down between the
      two arrays to their 100 nF capacitors C88 and C89. Pin 4 is walled in by those lines, so its way on to U9 starts with
      a via under D17's body.
    - D9 and D10 straight from J19 pins 2, 3 and J17 pin 1.
    - C71 (NRST, 100 nF) straight from U12 pin 12, its ground via beyond it."""
    F, S1, RAIL, G = "F.Cu", 0.15, 0.3, 0.3
    tracks = [
        ("GND", F, G, [R.P(D17, "2"), R.P(D17, "2", 0, -1.25)]),
        ("DROP_C_SCL", F, S1, [R.P(J11, "4"), R.P(J11, "4", 1.55, 0), R.P(D17, "4", -0.67, 0.35), R.P(D17, "4")]),
        ("DROP_C_SCL", F, S1, [R.P(D17, "4"), R.P(D17, "4", 0, -1.15)]),
        ("DROP_C_SDA", F, S1, [R.P(J11, "3"), R.P(J11, "3", 1.05, 0), R.P(D17, "6", -3.07, 1.15), R.P(D17, "6", 0, 1.15),
                               R.P(D17, "6")]),
        ("DROP_L_SCL", F, S1, [R.P(J12, "4"), R.P(J12, "4", 2.0, 0), R.P(D17, "3", -0.22, -0.75), R.P(D17, "3")]),
        ("DROP_L_SDA", F, S1, [R.P(J12, "3"), R.P(J12, "3", 1.35, 0)]),
        ("DROP_L_SDA", "B.Cu", S1, [R.P(J12, "3", 1.35, 0), R.P(J12, "3", 1.35, 4.58), R.P(D17, "1", 1.13, -1.75),
                                    R.P(D17, "1", 1.13, -0.15)]),
        ("DROP_L_SDA", F, S1, [R.P(D17, "1", 1.13, -0.15), R.P(D17, "1")]),
        ("+3V3_SNS", F, RAIL, [R.P(D17, "5"), R.P(D17, "5", 0, -1.15), R.P(D16, "5", -1.2, -0.32), R.P(D16, "5", -1.2, 0),
                               R.P(D16, "5")]),
        ("+3V3_SNS", F, RAIL, [R.P(D16, "5", -1.2, 0), R.P("sns.c_esd6", "1", 0.4, -0.8), R.P("sns.c_esd6", "1"),
                               R.P("sns.c_esd7", "1")]),
        ("FAN_THR_OUT", F, S1, [R.P(J19, "2"), R.P(D9, "1", 0, 2.6), R.P(D9, "1")]),
        ("FAN_TLM_IN", F, S1, [R.P(J19, "3"), R.P(D9, "2", 0, 2.6), R.P(D9, "2")]),
        ("GND", F, G, [R.P(D9, "3"), R.P(D9, "3", 0, -1.05)]),
        ("QON_LEAD", F, S1, [R.P(J17, "1"), R.P(D10, "1", 0, 0.65), R.P(D10, "1")]),
        ("GND", F, G, [R.P(D10, "3"), R.P(D10, "3", 0, -1.05)]),
        ("NRST", F, S1, [R.P(U12, "12"), R.P("sup.c_nrst", "1")]),
        ("GND", F, G, [R.P("sup.c_nrst", "2"), R.P("sup.c_nrst", "2", 0, -0.83)]),
    ]
    vias = [
        ("GND", R.P(D17, "2", 0, -1.25), 0.6, 0.3),
        ("GND", R.P(D9, "3", 0, -1.05), 0.6, 0.3),
        ("GND", R.P(D10, "3", 0, -1.05), 0.6, 0.3),
        ("GND", R.P("sup.c_nrst", "2", 0, -0.83), 0.6, 0.3),
        ("DROP_L_SDA", R.P(J12, "3", 1.35, 0), 0.6, 0.3),
        ("DROP_L_SDA", R.P(D17, "1", 1.13, -0.15), 0.6, 0.3),
        ("DROP_C_SCL", R.P(D17, "4", 0, -1.15), 0.6, 0.3),
    ]
    return tracks, vias


# (part, pad, net, dx, dy): a 0.6/0.3 via at the pad centre + (dx, dy) mm, on the plane net, joined by 0.3 mm F.Cu
DECAP_VIAS = [
    ("sup.c_vdd_b", "1", "+3V3_AON", 0.0, -0.9),       # C73, 4.7 uF at U12
    ("sns.c_imu1", "1", "+3V3_AON", 1.55, -0.35),      # C61 at the IMU (gyro) U10
    ("sns.c_imu1", "2", "GND", 0.95, 0.0),
    ("sns.c_imu2", "1", "+3V3_AON", 1.0, 0.0),         # C62 at U10
    ("sns.c_mux", "1", "+3V3_AON", 0.0, 0.95),         # C63 at the I2C mux U9
    ("sns.c_bar2", "2", "GND", 0.1, 0.9),              # C57 at the barometer U11
    ("sns.cin1", "1", "+3V3_AON", 0.95, 0.0),          # C64, input of the sensor-rail switch U17
    ("sns.cout1", "2", "GND", 0.0, 1.25),              # C65, its output
    ("sns.cout2", "2", "GND", 0.9, -0.45),             # C66, its output
    ("vf.cbuf", "1", "+3V3_AON", 0.0, -0.95),          # C75 at the fan-signal buffer U13
    ("vf.u_tlm", "3", "GND", -0.8, 0.0),               # U13's ground pin
    ("sns.u1", "2", "GND", 0.0, 1.05),                 # U17's ground pin
    # after the full re-route of 2026-12-08 (review fixes): ground pads of C62, C63, C56, C75 left 1.9 to 4.1 mm from a via
    ("sns.c_imu2", "2", "GND", 0.95, 0.55),            # C62
    ("sns.c_mux", "2", "GND", 0.0, 1.0),               # C63
    ("sns.c_bar1", "2", "GND", 1.0, 0.0),              # C56 at the barometer U11
    ("vf.cbuf", "2", "GND", -0.55, -0.95),             # C75
]


def route_table():
    """The copper of CONTROL (splitroute.py): the supply tables above, the stored routes, ground pours on both outer layers
    and stitching vias."""
    tracks, vias = supply_tables()
    return {
        "routed_file": os.path.join(HERE, "layout_routed.json"),
        "gnd": "GND",
        "plane_layer": "In1.Cu",
        "tracks": tracks,
        "vias": vias,
        "pours": [],
        "gnd_pour_layers": ["F.Cu", "B.Cu"],
        "stitch": {"pitch": 2.5, "dia": 0.6, "drill": 0.3, "margin": 0.1},
        # review of 2026-12-08 (the router's copy only): keepaway: the reset line and the thermostat input routed 0.25 mm
        # from other nets (the rule is 0.152 mm; 0.25 still lets a track leave a 0.5 mm pitch pin of U12); apart: the reset
        # line 0.5 mm from the PWM lines (motor driver inputs, buzzer); join_at: the router joins each protected connector
        # line at its clamp, and NRST at C71, never onto the table copper before it
        "router": {"layer_cost": {"F.Cu": 1.0, "In1.Cu": 1000.0, "In2.Cu": 1000.0, "B.Cu": 1.0}, "via_cost": 40,
                   "plane_via_cost": 5, "ripup_cost": 100, "passes": 40, "optimizer": True,
                   "keepaway": {"NRST": 0.25, "FAN_THR": 0.25},
                   "apart": [(["NRST"], [f"MOT_{m}_IN{k}" for m in "BLRS" for k in (1, 2)] + ["BUZZ"], 0.5)],
                   "join_at": [(J11, "3", D17, "6"), (J11, "4", D17, "4"), (J12, "3", D17, "1"), (J12, "4", D17, "3"),
                               (J19, "2", D9, "1"), (J19, "3", D9, "2"), (J17, "1", D10, "1"), (U12, "12", "sup.c_nrst", "1")]},
        "currents": [("+5V_VIS", 0.4, "camera module peak"), ("+3V3_SNS", 0.245, "sensor rail budget"),
                     ("+3V3_AON", 0.43, "all of the rail, J26 to the plane")],
    }


REFERENCE = {"F.Cu": ("In1.Cu", "GND"), "In2.Cu": ("In1.Cu", "GND"), "B.Cu": ("In2.Cu", "+3V3_AON")}
GAP_MIN = 1.0          # a run of a track this long or longer with no plane copper under it counts as a gap crossing (via
                       # anti-pads, about 1.2 mm across, are crossed for less than that by a track that keeps its clearance)
OWN_HOLE = 0.35        # the anti-pad around a track's own via or pin (pad radius + the plane's 0.3 mm + 0.05) is not a gap


def plane_report(board_file):
    """Inner layers: the pieces of the two planes, the signal runs on In2 (In1 has none), and the tracks that cross a gap in the
    plane next to them (REFERENCE: F.Cu and In2 over the In1 ground, B.Cu over the In2 +3V3_AON plane). Printed; returns stats."""
    import pcbnew
    b = pcbnew.LoadBoard(board_file)
    out, stats = [], {}
    for lname, net in (("In1.Cu", "GND"), ("In2.Cu", "+3V3_AON")):
        f = R._filled(b, net, R.LAYER[lname])
        f.Simplify()
        pieces = []
        for i in range(f.OutlineCount()):
            a = (abs(f.Outline(i).Area()) - sum(abs(f.Hole(i, h).Area()) for h in range(f.HoleCount(i)))) / 1e12
            c = S.rel(f.Outline(i).BBox().Centre())
            pieces.append((a, c))
        pieces.sort(reverse=True)
        areas = [a for a, _c in pieces]
        small = [f"{a:.1f} at ({c[0]:.1f}, {c[1]:.1f})" for a, c in pieces[1:]]
        out.append(f"plane {net} on {lname}: {len(areas)} pieces, {sum(areas):.0f} mm2 ({100 * sum(areas) / (SIZE[0] * SIZE[1]):.0f} % "
                   f"of the board), largest {areas[0] if areas else 0:.0f} mm2" + (f"; the others (mm2): {', '.join(small)}" if small else ""))
        stats[f"pieces_{lname}"] = len(areas)
    tracks = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    for lname in ("In1.Cu", "In2.Cu"):
        on = [t for t in tracks if t.GetLayer() == R.LAYER[lname] and t.GetNetname() != "+3V3_AON"]
        nets = sorted({t.GetNetname() for t in on})
        out.append(f"signal tracks on {lname}: {len(on)} segments, {sum(R.mm(t.GetLength()) for t in on):.0f} mm"
                   + (f", nets {', '.join(nets)}" if nets else ""))
        stats[f"tracks_{lname}"] = len(on)
    planes = {k: R._filled(b, net, R.LAYER[lay]) for k, (lay, net) in REFERENCE.items()}
    own, pins = collections.defaultdict(list), []        # own: holes per net (x, y, anti-pad radius); pins: through-hole pads
    for v in b.GetTracks():
        if v.GetClass() == "PCB_VIA":
            x, y = S.rel(v.GetPosition())
            own[v.GetNetname()].append((x, y, R.mm(v.GetWidth(R.LAYER["F.Cu"])) / 2 + OWN_HOLE))
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                x, y = S.rel(pad.GetPosition())
                own[pad.GetNetname()].append((x, y, R.mm(max(pad.GetSize().x, pad.GetSize().y)) / 2 + OWN_HOLE))
                pins.append((fp.GetReference(), x, y))
    gaps = []
    for t in tracks:
        lname, net = R.LAYER_NAME[t.GetLayer()], t.GetNetname()
        if lname not in REFERENCE or net in ("GND", "+3V3_AON"):      # the plane nets' own ties and stubs
            continue
        a, c = S.rel(t.GetStart()), S.rel(t.GetEnd())
        n = max(1, int(math.hypot(c[0] - a[0], c[1] - a[1]) / 0.05))
        run = 0.0
        for k in range(n + 1):
            x, y = a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n
            if planes[lname].Contains(S.pt(x, y)) or any(math.hypot(x - hx, y - hy) <= r for hx, hy, r in own[net]):
                run = 0.0
                continue
            run += math.hypot(c[0] - a[0], c[1] - a[1]) / n
            if run >= GAP_MIN:
                near = min(((math.hypot(x - px, y - py), ref) for ref, px, py in pins), default=(99, ""))
                gaps.append((net, lname, round(x, 1), round(y, 1), near[1] if near[0] < 1.6 else "vias"))
                break
    where = collections.Counter(g[4] for g in gaps)
    out.append(f"tracks over a gap of {GAP_MIN} mm or more in the plane beside them (own pin and via anti-pads left out): "
               f"{len(gaps)}" + (" (" + ", ".join(f"{k} {v}" if k == "vias" else f"in the {k} pin field {v}"
                                                  for k, v in where.most_common()) + ")" if gaps else ""))
    for g in gaps:
        out.append(f"  {g[0]} on {g[1]} at ({g[2]}, {g[3]}), " + ("between vias" if g[4] == "vias" else f"between {g[4]} pins"))
    stats["gap_crossings"] = gaps
    print("\n".join(out))
    return stats


# decoupling capacitors and the part they serve (copper report: track from each pad to the part's pin and to the nearest via)
DECOUPLING = [("sup.c_vdd_a", "sup.u1"), ("sup.c_vref", "sup.u1"), ("sup.c_vdd_b", "sup.u1"), ("sns.c_imu1", "sns.u3"),
              ("sns.c_imu2", "sns.u3"), ("sns.c_mux", "sns.u2"), ("sns.c_bar1", "sns.u4"), ("sns.c_bar2", "sns.u4"),
              ("sns.cin1", "sns.u1"), ("sns.cout1", "sns.u1"), ("sns.cout2", "sns.u1"), ("vf.cbuf", "vf.u_tlm")]


def decoupling_report(board_file):
    """For each decoupling capacitor: on each of its two nets, the length of track from its pad to the nearest pin of that net
    on the part it serves (along tracks and vias, not through a plane or pour), and to the nearest via of the net."""
    import heapq
    import pcbnew
    b = pcbnew.LoadBoard(board_file)
    fps = {S.addr_of(f): f for f in b.GetFootprints()}
    items = collections.defaultdict(list)            # net -> [(kind, obj)]
    for t in b.GetTracks():
        items[t.GetNetname()].append(t)

    def path(pad, targets):
        """Shortest track length from pad to any of targets (pads) or, with targets None, to any via of the net."""
        net = pad.GetNetname()
        segs = [t for t in items[net] if t.GetClass() != "PCB_VIA"]
        vias = [t for t in items[net] if t.GetClass() == "PCB_VIA"]
        nodes = {}

        def key(p):
            return (round(p.x / 1000), round(p.y / 1000))
        adj = collections.defaultdict(list)
        for t in segs:
            a, c = key(t.GetStart()), key(t.GetEnd())
            adj[a].append((c, R.mm(t.GetLength()), t.GetLayer()))
            adj[c].append((a, R.mm(t.GetLength()), t.GetLayer()))
            nodes[a], nodes[c] = t.GetStart(), t.GetEnd()
        for k, p in list(nodes.items()):             # a track that ends on the middle of another (a T): join it to both ends
            for t in segs:
                a, c = t.GetStart(), t.GetEnd()
                if k in (key(a), key(c)):
                    continue
                ax, ay, cx, cy = R.mm(a.x), R.mm(a.y), R.mm(c.x), R.mm(c.y)
                px, py = R.mm(p.x), R.mm(p.y)
                ln2 = (cx - ax) ** 2 + (cy - ay) ** 2
                u = max(0.0, min(1.0, ((px - ax) * (cx - ax) + (py - ay) * (cy - ay)) / ln2)) if ln2 else 0.0
                if math.hypot(ax + u * (cx - ax) - px, ay + u * (cy - ay) - py) <= R.mm(t.GetWidth()) / 2:
                    da, dc = math.hypot(px - ax, py - ay), math.hypot(px - cx, py - cy)
                    adj[k] += [(key(a), da, t.GetLayer()), (key(c), dc, t.GetLayer())]
                    adj[key(a)].append((k, da, t.GetLayer()))
                    adj[key(c)].append((k, dc, t.GetLayer()))
        via_at = {key(v.GetPosition()): v for v in vias}
        start = [k for k, p in nodes.items() if pad.HitTest(p)]
        dist = {k: 0.0 for k in start}
        heap = [(0.0, k) for k in start]
        while heap:
            d, k = heapq.heappop(heap)
            if d > dist.get(k, 1e9):
                continue
            p = nodes[k]
            if targets is None and k in via_at:
                return d
            if targets is not None and any(q.HitTest(p) for q in targets):
                return d
            for k2, w, _l in adj[k]:
                if d + w < dist.get(k2, 1e9):
                    dist[k2] = d + w
                    heapq.heappush(heap, (d + w, k2))
        return None

    pour = {lay: R._filled(b, "GND", R.LAYER[lay]) for lay in ("F.Cu", "B.Cu")}
    out = []
    for cap, ic in DECOUPLING:
        c, u = fps[cap], fps[ic]
        lay = R.LAYER_NAME[c.GetLayer()]
        parts = []
        for pad in sorted(c.Pads(), key=lambda p: p.GetNumber()):
            net = pad.GetNetname()
            pins = [q for q in u.Pads() if q.GetNetname() == net]
            to_pin = path(pad, pins)
            to_via = path(pad, None)
            vs = [v for v in items[net] if v.GetClass() == "PCB_VIA"]
            near = min((math.hypot(R.mm(v.GetPosition().x - pad.GetPosition().x), R.mm(v.GetPosition().y - pad.GetPosition().y))
                        for v in vs), default=None)
            poured = False
            if net == "GND":                  # does the outer ground pour reach the pad (its thermal spokes)?
                shape = pcbnew.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(shape, R.LAYER[lay], pcbnew.FromMM(0.05), pcbnew.FromMM(0.01), pcbnew.ERROR_INSIDE)
                shape.BooleanIntersection(pour[lay])
                poured = shape.OutlineCount() > 0
            via_txt = (f"via after {to_via:.1f} mm of track" if to_via is not None else "no via on its tracks") + (
                f", nearest via {near:.1f} mm" if near is not None else "") + (" (pad in the pour)" if poured else "")
            pin_txt = f"track to {u.GetReference()} {to_pin:.1f} mm" if to_pin is not None else "to the pin through the plane"
            parts.append(f"{net}: {pin_txt}, {via_txt}")
        out.append(f"  {c.GetReference()} ({u.GetReference()}): " + "; ".join(parts))
    print("decoupling (track lengths from each capacitor pad):\n" + "\n".join(out))


def inner_pictures(board_file):
    """layout_control_in1.png and layout_control_in2.png: the inner layers as filled (planes, anti-pads, In2's tracks)."""
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    for lname, name in (("In1.Cu", "layout_control_in1"), ("In2.Cu", "layout_control_in2")):
        svg = os.path.join(build, name + ".svg")
        S.run(["kicad-cli", "pcb", "export", "svg", "--layers", f"Edge.Cuts,{lname}", "--mode-single", "--page-size-mode", "2",
               "--exclude-drawing-sheet", "-o", svg, board_file])
        S.run(["inkscape", svg, "-o", os.path.join(HERE, name + ".png"), "-w", str(int(round(20 * SIZE[0]))), "-b", "white"])
        os.remove(svg)


def main():
    board_file = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")
    args = sys.argv[1:]
    if args and args[0] in ("autoroute", "adopt", "planes"):
        if args[0] == "planes":
            plane_report(board_file)
            decoupling_report(board_file)
            return
        S.run_board(make_cfg, SIZE, "layout_control")
        return
    try:
        S.run_board(make_cfg, SIZE, "layout_control")
        status = 0
    except SystemExit as e:
        status = e.code
    if "--trial" not in args:
        plane_report(board_file)
        decoupling_report(board_file)
        if "--no-pictures" not in args:
            inner_pictures(board_file)
    sys.exit(status)


if __name__ == "__main__":
    main()

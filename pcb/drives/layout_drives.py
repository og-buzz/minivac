#!/usr/bin/env python3
"""Placement of the DRIVES board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_drives.py       # outline, holes, fiducials, every part placed, rules, checks, DRC, picture layout_drives.png
    python3 layout_drives.py --no-pictures
    python3 layout_drives.py --trial --size 80x48    # a trial outline: writes build/trial.kicad_pcb, leaves the board file alone

The engine is shared by the three boards: ../control/splitlib.py. Board-local coordinates in mm, x to the right, y from the FRONT
edge (0) to the REAR edge (H); all parts on the top side; 2 copper layers: F.Cu for the parts and the signals, B.Cu a ground plane
(crossed only by short jumps where a signal must pass under another).

Placement intent:
  - the two cable headers (right angle) along the FRONT edge, mating faces 1.0 mm inside it: J22 (seam A, Micro-Fit power cable
    from POWER) at the left, J23 (seam B, 2 x 13 flat cable to CONTROL) in the middle;
  - each DRV8231A sits between its inputs and its motor lead: the left and right drivers turned so that their outputs (pins 5..8)
    face the drive-motor connector at their end of the board and their inputs face the middle; the brush-roll driver in the middle
    and the side-brush driver (U18, may be left unfitted) right of it, both with their outputs toward their leads (J5 at the left end, J27 at the right end, behind J6 and J7);
  - each driver's 0.1 and 10 uF at its VM pin, the IPROPI resistor and the 10 k / 10 nF filter at pin 1; the four 100 uF bulk
    capacitors (cans 6.6 mm across, 7.7 mm tall) in a row along the rear edge beside the brush and side-brush leads, each with its
    VMOT pad toward its own driver (on the compact outline there is no room for the cans beside the drivers);
  - the encoder-supply switch, its blocking diode, the pull-ups and the 1 uF beside each drive-motor connector;
  - VMOT from J22 (front left) runs to the four drivers behind the input lines (routing stage), the brush, side-brush and right
    drivers' share along the rear.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "control"))
import splitlib as S  # noqa: E402
import splitroute as R  # noqa: E402

SIZE = (71.0, 44.0)                      # outline W x H (mm); panelised by PCBWay (pcb/SPLIT.md, section 4)


def make_cfg(W, H):
    """The board table for an outline W x H: the cable headers at the front edge (y = 0), the drive-motor leads at the two ends, the
    brush and side-brush leads at the rear edge, the four drivers in a row between them."""
    yc = 22.0                                 # centre line of the driver row
    return {
        "name": "DRIVES",
        "here": HERE,
        "size": (W, H),
        "layers": 2,
        "signal_layers": 1,                   # F.Cu only for the estimate (B.Cu is the ground plane)
        "planes": [("B.Cu", "GND")],
        "plane_nets": {"GND"},
        "pour_nets": ["VMOT"],                # VMOT: a top-layer pour from J22 to the drivers (routing stage)
        "power_nets": ["VMOT", "MOT_L_A", "MOT_L_B", "MOT_R_A", "MOT_R_B", "MOT_B_A", "MOT_B_B", "MOT_S_A", "MOT_S_B"],
        "global_nets": {"GND", "VMOT", "+3V3_AON", "+3V3_SNS", "MOT_VREF"},
        "fids": {"fid1": (5.5, 12.0), "fid2": (65.5, 15.0), "fid3": (35.0, H - 5.5)},   # dots 5 mm or more from the edges
        # M3 holes: the front-right one 10 mm back from the front edge (not a rectangle: a board turned by 180 degrees does not fit
        # its bosses), so that the rear row keeps its width for the bulk capacitors
        "holes": {"h1": (4.0, 4.0), "h2": (W - 4.0, 10.0), "h3": (4.0, H - 4.0), "h4": (W - 4.0, H - 4.0)},
        "edge_ok": {"j_pd": S.HEADER_EDGE, "j_dc": S.HEADER_EDGE},   # the cable headers: mating face 1.0 mm inside the front edge
        "halo": {"mot.ch_l.u": 0.3, "mot.ch_r.u": 0.3, "mot.ch_b.u": 0.3, "mot.ch_s.u": 0.3},
        "fixed": {
            "j_pd": S.microfit_front(12.2),       # seam A, power cable from POWER
            "j_dc": S.idc_front(25.5),            # seam B, 2 x 13 to CONTROL, the lines ordered left to right as the drivers sit
            "mot.port_l.j": {"rot": 270, "x0": 1.0, "cy": yc},    # left drive motor (SH side entry), left end, mating face toward -x
            "mot.port_r.j": {"rot": 90, "x1": W - 1.0, "cy": yc}, # right drive motor, right end, mating face toward +x
            "mot.ch_l.u": {"rot": 90, "cx": 16.5, "cy": yc},      # outputs toward J6, inputs toward the middle
            "mot.ch_b.u": {"rot": 180, "cx": 28.5, "cy": yc + 1.0},   # inputs toward the front, outputs toward J5 (left end)
            "mot.ch_s.u": {"rot": 180, "cx": 41.5, "cy": yc + 1.0},   # side brush: inputs toward the front, outputs toward J27
            "mot.ch_r.u": {"rot": 270, "cx": W - 16.5, "cy": yc}, # outputs toward J7
            "mot.j_brush": {"rot": 270, "x0": 1.0, "cy": 31.6},   # brush motor (PH side entry), left end behind J6, mating face toward -x
            "mot.j_side": {"rot": 90, "x1": W - 1.0, "cy": 31.6},     # side-brush motor (PH side entry), right end behind J7, mating face toward +x
            # the rear row: the four 100 uF bulk capacitors beside the two leads, each VMOT pad toward its driver's VM pin
            "mot.ch_l.cbulk": {"rot": 180, "x0": 8.0, "y1": H - 1.0},
            "mot.ch_b.cbulk": {"rot": 180, "x1": 27.2, "y1": H - 1.0},
            "mot.ch_s.cbulk": {"rot": 0, "x1": 53.2, "y1": H - 1.0},
            "mot.ch_r.cbulk": {"rot": 0, "x1": 62.9, "y1": H - 1.0},
        },
        "order": [
            "mot.ch_l.cvm1", "mot.ch_r.cvm1", "mot.ch_b.cvm1", "mot.ch_s.cvm1", "mot.ch_l.cbulk", "mot.ch_r.cbulk", "mot.ch_b.cbulk",
            "mot.ch_s.cbulk", "mot.ch_l.cvm2", "mot.ch_r.cvm2", "mot.ch_b.cvm2", "mot.ch_s.cvm2", "mot.ch_l", "mot.ch_r", "mot.ch_b",
            "mot.ch_s", "mot.port_l", "mot.port_r", "mot"],
        "anchors": {
            **{f"mot.ch_{c}.{k}": f"mot.ch_{c}.u" for c in "lrbs" for k in ("cvm1", "cvm2", "cbulk", "cvref")},
            **{f"mot.port_{c}.{k}": f"mot.port_{c}.j" for c in "lr" for k in ("u_sw", "d_blk", "cenc", "rpd_enc", "rpu_a", "rpu_b")},
            "mot.port_l.cin_sw": "mot.port_l.u_sw", "mot.port_r.cin_sw": "mot.port_r.u_sw",
            "mot.rvr_t": "mot.ch_b.u", "mot.rvr_b": "mot.ch_b.u",
        },
        "netclasses": NETCLASSES,
        "route": route_table(),
    }


# ---------------------------------------------------------------------------------------------------------------- routing
# Net classes (name, clearance, track width, via diameter, via drill, nets). 1 oz outer copper (PCBWay standard); temperature
# rises by IPC-2221 (outer layer), for the narrowest track of the class:
#   VMOT   1.0 mm: 2.3 A worst in all (three bridges at their 0.65 A limit and the side brush at 0.33 A, SPLIT.md seam A) ->
#          about 9 C; 5 A (the rating of the fuse on POWER; reached only if a driver fails, as each bridge limits its own
#          current) would give about 53 C, for the time the fuse takes to open.
#          Via 1.0 / 0.5 mm: a jump of VMOT under other lines carries up to 1.6 A (three bridges); a 0.5 mm barrel plated
#          about 25 um (61 mil2) takes 1.3 A for 10 C by IPC-2221's inner-layer constant, 2.6 A by the outer one (a 1.6 mm
#          barrel between two copper areas cools better than a track; the plating thickness is PCBWay's usual, not read).
#   Motor  0.6 mm: one bridge at its limit, 0.65 A (0.52..0.65 A over tolerances, motor_drive.ato; side brush 0.33 A) ->
#          about 1 C. A start or stall is held at that limit by the driver's current regulation.
#   Ground 0.4 mm: the router's ties from ground pads to the plane (the drivers' ground leaves by the necks drawn below).
#   Rail   0.3 mm: +3V3_AON 0.2 A when both encoder switches sit at their 100 mA limit (22 mA in use), the switched encoder
#          supplies 0.1 A each -> under 1 C.
#   Default 0.2 mm: signals and readings, milliamps.
# Clearance 0.2 mm on the power classes (PCBWay's minimum is 0.152 mm, used for the signals).
MOTOR_NETS = [f"MOT_{c}_{ab}" for c in "LBSR" for ab in "AB"]
NETCLASSES = [
    ("Default", 0.152, 0.2, 0.6, 0.3, []),
    ("VMOT", 0.2, 1.0, 1.0, 0.5, ["VMOT"]),
    ("Motor", 0.2, 0.6, 0.8, 0.4, MOTOR_NETS),
    ("Ground", 0.152, 0.4, 0.6, 0.3, ["GND"]),
    ("Rail", 0.152, 0.3, 0.6, 0.3, ["+3V3_AON", "+3V3_ENC_L", "+3V3_ENC_R", "ENC_L_SW", "ENC_R_SW"]),
]
DRIVERS = {"mot.ch_l.u": 90, "mot.ch_b.u": 180, "mot.ch_s.u": 180, "mot.ch_r.u": 270}


def driver_ground(u, rot):
    """The ground of one DRV8231A, drawn by script: pin 7 (GND) to the thermal pad (pin 9) on top, and a 1.0 mm neck from the
    thermal pad out through both package ends (between the pin rows) to two vias at each end, outside the pins. No via in a pad:
    PCBWay's rule keeps via copper 0.152 mm from every pad (PCBWAY.md). Footprint-local offsets from the thermal pad's centre,
    turned with the part (the pins at local y = -2.7 (5..8) and +2.7 (1..4), the ends at local x = +/-3.0)."""
    def at(lx, ly):
        dx, dy = S.rot_pt(lx, ly, rot)
        return R.P(u, "9", round(dx, 4), round(dy, 4))
    tracks = [("GND", "F.Cu", 0.6, [R.P(u, "7"), at(-0.635, 0.0)]),
              ("GND", "F.Cu", 1.0, [at(-3.0, 0.0), at(-0.635, 0.0), at(0.0, 0.0), at(3.0, 0.0)])]
    vias = []
    for e in (-3.0, 3.0):
        tracks.append(("GND", "F.Cu", 0.6, [at(e, -0.6), at(e, 0.0), at(e, 0.6)]))
        vias += [("GND", at(e, -0.6), 0.6, 0.3), ("GND", at(e, 0.6), 0.6, 0.3)]
    return tracks, vias


def route_table():
    """The copper of DRIVES (../control/splitroute.py): the drivers' ground drawn here, everything else from the stored routes
    (layout_routed.json, Freerouting with the costs below), then a top ground pour and stitching vias."""
    tracks, vias = [], []
    for u, rot in DRIVERS.items():
        t, v = driver_ground(u, rot)
        tracks += t
        vias += v
    return {
        "routed_file": os.path.join(HERE, "layout_routed.json"),
        "gnd": "GND",
        "plane_layer": "B.Cu",
        "tracks": tracks,
        "vias": vias,
        "pours": [],
        "gnd_pour_layers": ["F.Cu"],          # the top's free room joined to ground (the bottom is splitlib's plane)
        "stitch": {"pitch": 2.5, "dia": 0.6, "drill": 0.3, "margin": 0.1},
        "class_via_nets": ["VMOT"],          # stored vias of these nets take their class's via whatever the router drew
        # B.Cu costs 20 times the top per mm: signals stay on top and pass under other copper in short jumps only
        # (tried on 2026-12-06: B.Cu 10 / via 150 gave 32 jumps but 353 mm of them; 20 / 80 with the optimizer 36 and 210 mm;
        # VMOT held to the top left 4 connections unrouted; 20 / 40 without the optimizer 45 and 174 mm)
        "router": {"layer_cost": {"F.Cu": 1.0, "B.Cu": 20.0}, "via_cost": 40, "plane_via_cost": 5, "ripup_cost": 100,
                   "passes": 40, "optimizer": True},
        # design currents for the copper report: (net, A, why)
        "currents": [("VMOT", 2.3, "all bridges at their limit"), ("VMOT", 5.0, "fuse rating, fault only")]
        + [(n, 0.65, "bridge limit") for n in MOTOR_NETS if not n.startswith("MOT_S")]
        + [(n, 0.33, "side-brush limit") for n in MOTOR_NETS if n.startswith("MOT_S")]
        + [("+3V3_AON", 0.2, "both encoder switches at their limit")],
    }


def main():
    S.run_board(make_cfg, SIZE, "layout_drives")


if __name__ == "__main__":
    main()

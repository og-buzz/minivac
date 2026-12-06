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
    }


def main():
    S.run_board(make_cfg, SIZE, "layout_drives")


if __name__ == "__main__":
    main()

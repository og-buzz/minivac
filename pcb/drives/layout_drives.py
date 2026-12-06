#!/usr/bin/env python3
"""Placement of the DRIVES board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_drives.py       # outline, holes, fiducials, every part placed, rules, checks, DRC, picture layout_drives.png
    python3 layout_drives.py --no-pictures

The engine is shared by the three boards: ../control/splitlib.py. Board-local coordinates in mm, x to the right, y from the FRONT
edge (0) to the REAR edge (50); all parts on the top side; 2 copper layers: F.Cu for the parts and the signals, B.Cu a ground plane
(crossed only by short jumps where a signal must pass under another).

Placement intent:
  - the two cable headers (right angle) along the FRONT edge, mating faces 0.5 mm inside it: J22 (seam A, Micro-Fit power cable
    from POWER) at the left, J23 (seam B, 2 x 13 flat cable to CONTROL) in the middle;
  - each DRV8231A sits between its inputs and its motor lead: the left and right drivers turned so that their outputs (pins 5..8)
    face the drive-motor connector at their end of the board and their inputs face the middle; the brush-roll driver in the middle
    and the side-brush driver (U18, may be left unfitted) right of it, both with their outputs toward their leads (J5, J27) at the
    rear edge;
  - each driver's 100 uF bulk capacitor and 0.1/10 uF at its VM pin, the IPROPI resistor and the 10 k / 10 nF filter at pin 1;
  - the encoder-supply switch, its blocking diode, the pull-ups and the 1 uF beside each drive-motor connector;
  - VMOT from J22 (front left) runs to the four drivers behind the input lines (routing stage), the brush, side-brush and right
    drivers' share along the rear.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "control"))
import splitlib as S  # noqa: E402

CFG = {
    "name": "DRIVES",
    "here": HERE,
    "layers": 2,
    "signal_layers": 1,                   # F.Cu only for the estimate (B.Cu is the ground plane)
    "planes": [("B.Cu", "GND")],
    "plane_nets": {"GND"},
    "pour_nets": ["VMOT"],                # VMOT: a top-layer pour from J22 to the drivers (routing stage)
    "power_nets": ["VMOT", "MOT_L_A", "MOT_L_B", "MOT_R_A", "MOT_R_B", "MOT_B_A", "MOT_B_B", "MOT_S_A", "MOT_S_B"],
    "global_nets": {"GND", "VMOT", "+3V3_AON", "+3V3_SNS", "MOT_VREF"},
    "fids": {"fid1": (24.2, 5.5), "fid2": (94.5, 12.0), "fid3": (5.5, 38.0)},   # dot edge 5 mm from the board edges (PCBWay design page)
    "edge_ok": {"j_pd": 0.0, "j_dc": 0.0},   # the cable headers: mating face 0.5 mm inside the front edge
    "halo": {"mot.ch_l.u": 0.3, "mot.ch_r.u": 0.3, "mot.ch_b.u": 0.3, "mot.ch_s.u": 0.3},
    "fixed": {
        "j_pd": S.microfit_front(12.2),       # seam A, power cable from POWER: x 8.1 .. 19.3
        "j_dc": S.idc_front(34.6),            # seam B, 2 x 13 to CONTROL: x 29.0 .. 70.7
        "mot.port_l.j": (6.2, 25.0, 270),     # left drive motor (SH side entry), left end, mating face toward -x
        "mot.port_r.j": (93.8, 25.0, 90),     # right drive motor, right end, mating face toward +x
        "mot.j_brush": (50.0, 40.4, 180),     # brush motor (PH side entry), rear edge, mating face toward +y
        "mot.ch_l.u": (21.0, 25.0, 90),       # outputs toward J6, inputs toward the middle
        "mot.ch_r.u": (79.0, 25.0, 270),      # outputs toward J7
        "mot.ch_b.u": (50.0, 28.0, 180),      # inputs toward the front, outputs toward J5 at the rear
        "mot.ch_s.u": (64.0, 28.0, 180),      # side brush: inputs toward the front, outputs toward J27 at the rear
        "mot.j_side": (64.0, 40.4, 180),      # side-brush motor (PH side entry), rear edge, mating face toward +y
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
    lay = S.Layout(CFG)
    lay.place_all()
    lay.apply()
    lay.check()
    kinds, unconnected, _ = lay.run_drc()
    other = {k: v for k, v in kinds.items() if k[1] not in ("unconnected_items",)}
    print(f"DRC: {sum(other.values())} violations other than unconnected items: "
          + (", ".join(f"{t} {n}" for (sev, t), n in sorted(other.items())) or "none") + f"; {unconnected} unconnected (nothing routed)")
    if "--no-pictures" not in sys.argv:
        print("picture:", os.path.relpath(lay.pictures("layout_drives"), HERE))


if __name__ == "__main__":
    main()

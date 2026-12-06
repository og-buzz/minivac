#!/usr/bin/env python3
"""Placement of the CONTROL board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_control.py      # outline, holes, fiducials, every part placed, rules, checks, DRC, picture layout_control.png
    python3 layout_control.py --no-pictures
    python3 layout_control.py --trial --size 80x48   # a trial outline: writes build/trial.kicad_pcb, leaves the board file alone

The engine is shared by the three boards: splitlib.py (this folder). Board-local coordinates in mm, x to the right, y from the FRONT
edge (0) to the REAR edge (H); all parts on the top side; 4 copper layers (In1 GND plane, In2 +3V3_AON plane).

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
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import splitlib as S  # noqa: E402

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
        "anchors": {
            "sup.c_vdd_a": "sup.u1", "sup.c_vdd_b": "sup.u1", "sup.c_vref": "sup.u1",
            "sns.c_imu1": "sns.u3", "sns.c_imu2": "sns.u3", "sns.c_mux": "sns.u2", "sns.cin1": "sns.u1", "sns.cout1": "sns.u1",
            "sns.cout2": "sns.u1", "sns.c_bar1": "sns.u4", "sns.c_bar2": "sns.u4", "sns.c_esd": "sns.u5", "sns.c_esd6": "sns.u6",
            "sns.c_esd7": "sns.u7", "sns.c_esd8": "sns.u8", "sns.c_esd9": "sns.u9", "sns.tp_sns": "sns.u1", "vf.cbuf": "vf.u_tlm",
            "sns.u3": "sup.u1", "vf.cesd": "vf.u_esd",
        },
    }


def main():
    S.run_board(make_cfg, SIZE, "layout_control")


if __name__ == "__main__":
    main()

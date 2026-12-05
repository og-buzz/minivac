#!/usr/bin/env python3
"""Placement of the CONTROL board (top of the three-board stack, pcb/SPLIT.md). Script-owned, like pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_control.py      # outline, holes, fiducials, every part placed, rules, checks, DRC, picture layout_control.png
    python3 layout_control.py --no-pictures

The engine is shared by the three boards: splitlib.py (this folder). Board-local coordinates in mm, x to the right, y from the FRONT
edge (0) to the REAR edge (50); all parts on the top side; 4 copper layers (In1 GND plane, In2 +3V3_AON plane).

Placement intent:
  - the supervisor (LQFP-64) in the middle, turned 180 degrees so that its pins 17..32 (current readings, CC and VSYS readings,
    charger lines) face the two seam sockets at the front edge, with a halo for its fan-out;
  - the encoder-line series resistors and clamps between the seam socket J25 and the supervisor's encoder pins;
  - the sensor connectors (JST SH, top entry) at the ends and the rear edge with their ESD arrays and pull-ups beside them,
    the I2C switch among them; the camera lead at the right end, the forward (time-of-flight) sensor lead at the front left;
  - the fan's signal connector above the POWER board's fan power connector (rear left), so the two fan leads arrive together;
  - the sounder at the rear right, the gyro near the middle of the board.
Where the sensor leads attach depends on the body revision (pcb/SPLIT.md); the connector places are the assumption made here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import splitlib as S  # noqa: E402

CFG = {
    "name": "CONTROL",
    "here": HERE,
    "layers": 4,
    "above": None,
    "signal_layers": 2,
    "planes": [("In1.Cu", "GND"), ("In2.Cu", "+3V3_AON")],
    "plane_nets": {"GND", "+3V3_AON"},
    "power_nets": ["+5V_VIS", "+3V3_SNS"],
    "global_nets": {"GND", "+3V3_AON", "+3V3_SNS"},
    "fanout": {"sup.u1": 2.2, "sns.u3": 1.4},  # clear ring beyond the pad ends that the worst-case fan-out needs (escape_trial.py)
    "columns": {"B": "j_dc", "C": "j_pc"},
    "fids": {"fid1": (55.0, 5.5), "fid2": (94.5, 12.0), "fid3": (5.5, 11.0)},   # dot edge 5 mm from the board edges (PCBWay design page)
    "halo": {"sup.u1": 1.9, "sns.u2": 0.3, "sns.u3": 1.1},   # U12: the worst-case fan-out of escape_trial.py needs 2.2 mm beyond its pad ends
    "fixed": {
        "sup.u1": (50.0, 26.5, 180),        # supervisor
        "sup.j_dbg": (35.0, 26.5, 90),      # Tag-Connect beside the SWD pins (pins 45, 46 face left after the turn)
        "sup.bz1": (86.5, 31.0, 0),         # sounder, right end
        "vf.j_fansig": (30.0, 42.0, 0),     # fan signal (XH, vertical), over the POWER board's J18
        "vf.j_btn": (42.0, 40.4, 180),      # second-button lead (PH side entry), rear edge, mating face toward +y
        "vf.j_cam": (90.0, 16.0, 90),       # camera lead (SH 5-pin), right end
        # sensor connectors (SH, top entry), grouped by the ESD array they share (sensing.ato): the places are assumptions
        "sns.j_tof": (13.0, 6.8, 0),        # forward time-of-flight sensor, front left (this board has no A column)
        "sns.j_dl": (8.0, 18.5, 90),        # drop left  } one ESD array (D17)
        "sns.j_dc": (8.0, 28.0, 90),        # drop centre}
        "sns.j_dr": (8.0, 37.5, 90),        # drop right } one ESD array with the flow sensor's SCK/MOSI (D18)
        "sns.j_flow": (19.0, 43.5, 0),      # optical flow sensor, rear left
        "sns.j_bd": (64.0, 43.5, 0),        # barometer (dust bin) } one ESD array (D5)
        "sns.j_bl": (73.0, 43.5, 0),        # bump left            }
        "sns.j_br": (81.5, 43.5, 0),        # bump right           }
        "sns.u2": (53.0, 40.5, 90),         # I2C switch, rear middle, among the sensor connectors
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
    lay = S.Layout(CFG)
    lay.place_all()
    lay.apply()
    lay.check()
    kinds, unconnected, _ = lay.run_drc()
    other = {k: v for k, v in kinds.items() if k[1] not in ("unconnected_items",)}
    print(f"DRC: {sum(other.values())} violations other than unconnected items: "
          + (", ".join(f"{t} {n}" for (sev, t), n in sorted(other.items())) or "none") + f"; {unconnected} unconnected (nothing routed)")
    if "--no-pictures" not in sys.argv:
        print("picture:", os.path.relpath(lay.pictures("layout_control"), HERE))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Placement of the POWER board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_power.py        # outline, holes, fiducials, every part placed, rules, checks, DRC, picture layout_power.png
    python3 layout_power.py --no-pictures
    python3 layout_power.py --trial --size 80x48     # a trial outline: writes build/trial.kicad_pcb, leaves the board file alone

The engine (outline, search, checks) is shared by the three boards: ../control/splitlib.py. Board-local coordinates in mm, x to the
right, y from the FRONT edge (0) to the REAR edge (H); all parts on the top side; 4 copper layers (In1 GND plane, In2 VSYS plane).

Charger (BQ25798, U2) placement constraints, from TI's layout guidance as carried in pcb/board/charger.ato and NOTES.md, written here
as the rules this placement keeps and the routing stage must keep:
  C1  U2 turned 180 degrees: its power pins (VSYS 25, SW2 26, GND 27, SW1 28, PMID 29) face the rear, the inductor L2 sits behind it,
      SW1 and SW2 run straight back to L2's pads; the PMID capacitors sit right of that path at pin 29, the SYS capacitors left of it
      at pin 25, so both loops (PMID - high-side switch - GND, SYS - low-side - GND) are short and close on the top layer.
  C2  Ground: pin 27 (PGND) is fed by a copper tongue straight out between SW1 and SW2 to a group of ground vias beyond the pad end
      (NO via on any pad, PCBWay rule); the PMID, SYS, BAT and VBUS capacitors return to the same top-layer ground area and through
      their own vias to the In1 ground plane, the via group sitting at the capacitors' ground pads, not under the switch nodes.
  C3  Nothing sensitive under or beside the switch nodes: the corridor between U2's rear pins and L2 (KEEP_SW below) takes no part,
      and the routing stage puts no signal under SW1/SW2 on In2 or the bottom; In1 under them stays solid ground.
  C4  VBUS capacitors (C25, C26 and the 0.1 uF) and the snubber at the VBUS pins (right side of U2, toward the USB-C input);
      BAT capacitors at pins 22/23 (left side, toward the BATFET Q1 and the pack input); REGN, BTST capacitors at their pins.
  C5  The NTC, ILIM, PROG and the I2C lines leave on the front and left sides, away from the power stage.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "control"))
import splitlib as S  # noqa: E402

SIZE = (76.0, 46.0)                      # outline W x H (mm); panelised by PCBWay (pcb/SPLIT.md, section 4)


def make_cfg(W, H):
    """The board table for an outline W x H. Places are tied to the edges they serve (cable headers at the front edge y = 0, pack
    input at the left end, USB-C at the right end, fan power at the rear) or to the charger U2 at (UX, UY)."""
    UX, UY = 34.0, 18.0                  # charger U2: J21 (seam C) centred in front of it, its front side 6.8 mm behind J21's courtyard
    keep_sw = (UX - 3.4, UY + 2.6, UX + 3.4, UY + 7.6)    # C3: switch-node corridor between U2's rear pins and L2, no parts
    keep_sig = (UX - 3.0, UY - 6.5, UX + 3.5, UY - 2.8)   # C5: in front of U2, kept for the I2C, QON and CE lines to J21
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
        "keepouts": [keep_sw, keep_sig],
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
            "vf.j_fanpwr": {"rot": 0, "x0": 17.4, "y1": H - 1.0},   # fan power (VH side entry), rear edge, mating face toward +y
            # pack path: XT30 -> shunt -> BATFET -> charger
            "mon.rs": {"rot": 0, "x0": 17.4, "cy": 24.5},       # 1206 shunt between PACK+ (left, from J3 pin 2) and BAT (right)
            "mon.u1": {"rot": 0, "x0": 17.4, "y1": 22.6},       # pack monitor, Kelvin lines from the shunt's inner pad edges
            "chg.q1": {"rot": 0, "cx": 26.5, "cy": 24.5},       # BATFET
            # charger power stage (C1..C5 above)
            "chg.u1": (UX, UY, 180),
            "chg.l1": (UX, UY + 11.5, 180),
            # regulators, rear right
            "aon.l1": {"rot": 0, "x0": 40.0, "y1": H - 1.0},
            "aon.u1": {"rot": 0, "cx": 42.5, "cy": H - 13.0},
            "vis5.l1": {"rot": 0, "x0": 52.0, "y0": 26.5},
            "vis5.u1": {"rot": 0, "cx": 56.0, "cy": 36.0},
            "chg.s_qon": {"rot": 0, "x1": W - 1.0, "y0": 27.0},  # charger QON button: bench use (J17 on CONTROL is the button in use)
        },
        "order": [
            "chg.cpmid_hf", "chg.csys_hf", "chg.cbtst1", "chg.cbtst2", "chg.creg", "chg.cpmid1", "chg.cpmid2", "chg.cpmid3",
            "chg.csys1", "chg.csys2", "chg.csys3", "chg.csys4", "chg.csys5", "chg.cvbus_hf", "chg.cvbus1", "chg.cvbus2", "chg.csnub",
            "chg.rsnub", "chg.cbat1", "chg.cbat2", "chg.cbatp", "chg.rbatp", "chg", "chg_in", "mot.f1", "vf.f1", "mon", "aon.cin_hf",
            "aon", "vis5.cin_hf", "vis5", "vf", "r_vs_t", "tp_.*"],
        "anchors": {
            "chg.csys_hf": "chg.u1", "chg.csys1": "chg.u1", "chg.csys2": "chg.u1", "chg.csys3": "chg.u1", "chg.csys4": "chg.u1",
            "chg.csys5": "chg.u1", "chg.cvbus_hf": "chg.u1", "chg.cvbus1": "chg.u1", "chg.cvbus2": "chg.u1", "chg.csnub": "chg.u1",
            "chg.rsnub": "chg.u1", "chg.cbat1": "chg.u1", "chg.cbat2": "chg.u1", "chg.creg": "chg.u1",
            "aon.cin_hf": "aon.u1", "aon.cin1": "aon.u1", "aon.cin2": "aon.u1", "aon.cout1": "aon.l1", "aon.cout2": "aon.l1",
            "vis5.cin_hf": "vis5.u1", "vis5.cin1": "vis5.u1", "vis5.cin2": "vis5.u1", "vis5.cout1": "vis5.l1", "vis5.cout2": "vis5.l1",
            "mon.cvs": "mon.u1", "chg.rint_pu": "chg.u1", "chg.rstat_pu": "chg.u1", "vf.f1": "vf.j_fanpwr", "vf.cvf": "vf.j_fanpwr",
            "tp_gnd1": "pk.cn_pwr", "tp_gnd2": "chg_in.j1", "tp_vsys": "mot.f1", "tp_3v3_aon": "aon.l1",
        },
    }


def main():
    S.run_board(make_cfg, SIZE, "layout_power")


if __name__ == "__main__":
    main()

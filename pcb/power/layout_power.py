#!/usr/bin/env python3
"""Placement of the POWER board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_power.py        # outline, holes, fiducials, every part placed, rules, checks, DRC, picture layout_power.png
    python3 layout_power.py --no-pictures

The engine (outline, search, checks) is shared by the three boards: ../control/splitlib.py. Board-local coordinates in mm, x to the
right, y from the FRONT edge (0) to the REAR edge (50); all parts on the top side; 4 copper layers (In1 GND plane, In2 VSYS plane).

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

KEEP_SW = (43.6, 24.6, 50.4, 29.6)        # C3: switch-node corridor between U2's rear pins and L2, no parts
KEEP_SIG = (44.0, 15.5, 50.5, 19.2)       # C5: in front of U2, kept for the I2C, QON and CE lines to J21 (no capacitor there)

CFG = {
    "name": "POWER",
    "here": HERE,
    "layers": 4,
    "signal_layers": 2,                   # F.Cu and B.Cu (In1 GND, In2 VSYS)
    "planes": [("In1.Cu", "GND"), ("In2.Cu", "VSYS")],
    "plane_nets": {"GND", "VSYS"},
    "power_nets": ["VSYS", "VMOT", "VFAN", "VBUS", "VBUS_RAW", "PACK+", "BAT", "CHG_BAT_IC", "CHG_PMID", "CHG_SW1", "CHG_SW2",
                   "+5V_VIS", "+3V3_AON", "V5_SW", "AON_SW"],
    "global_nets": {"GND", "VSYS", "+3V3_AON"},
    "fanout": {"chg.u1": 2.3},           # clear ring beyond the pad ends that the worst-case fan-out needs (escape_trial.py)
    "fids": {"fid1": (24.8, 5.5), "fid2": (91.0, 11.0), "fid3": (14.5, 44.5)},   # dot edge 5 mm or more from the board edges
    "keepouts": [KEEP_SW, KEEP_SIG],
    "edge_ok": {"chg_in.j1": -0.5,        # USB-C: its front face on the right edge (the receptacle must meet the shell's opening)
                "j_pd": 0.0, "j_pc": 0.0},  # the cable headers: mating face 0.5 mm inside the front edge
    "halo": {"chg.u1": 0.5},              # room round the 0.4 mm QFN for its fan-out (pcb/control/escape_trial.py)
    "height_ok": (),
    "fixed": {
        # cable headers at the front edge (right angle)
        "j_pd": S.microfit_front(12.2),   # seam A, power cable to DRIVES: x 8.1 .. 19.3, VMOT pins (1, 2) in the row nearer the edge
        "j_pc": S.idc_front(35.6),        # seam C, 2 x 10 to CONTROL: x 30.0 .. 64.1, in front of U2 (its I2C, QON, CE pins face it)
        # leads at the edges
        "pk.cn_pwr": (16.7, 24.0, 90),    # XT30 pack input, left end, mating face toward -x (3.5 mm in from the edge)
        "chg.j_ntc": (9.6, 38.5, 90),     # pack thermistor lead (PH side entry), left end below the XT30, mating face toward -x
        "chg_in.j1": (96.3, 20.0, 90),    # USB-C, right end, mouth toward +x, front face on the edge
        "vf.j_fanpwr": (31.0, 33.0, 0),   # fan power (VH side entry), rear edge, mating face toward +y (toward the fan)
        "chg.s_qon": (93.0, 30.0, 90),    # charger QON button: bench use (J17 on CONTROL is the button in use)
        # pack path: XT30 -> shunt -> BATFET -> charger
        "mon.rs": (22.5, 29.0, 0),        # 1206 shunt between PACK+ (left, from J3 pin 2) and BAT (right)
        "mon.u1": (24.0, 37.0, 0),        # pack monitor, Kelvin lines from the shunt's inner pad edges
        "chg.q1": (33.0, 25.0, 0),        # BATFET
        # charger power stage (C1..C5 above)
        "chg.u1": (47.0, 22.0, 180),
        "chg.l1": (47.0, 33.5, 180),
        # feeds that leave the board
        "vf.f1": (40.2, 39.5, 90),        # VSYS -> VFAN, beside J18
        # regulators, rear right
        "aon.u1": (62.0, 35.0, 0),
        "aon.l1": (68.0, 41.5, 0),
        "vis5.u1": (78.0, 32.0, 0),
        "vis5.l1": (82.0, 39.0, 0),
    },
    "order": [
        "chg.cpmid_hf", "chg.csys_hf", "chg.cbtst1", "chg.cbtst2", "chg.creg", "chg.cpmid1", "chg.cpmid2", "chg.cpmid3",
        "chg.csys1", "chg.csys2", "chg.csys3", "chg.csys4", "chg.csys5", "chg.cvbus_hf", "chg.cvbus1", "chg.cvbus2", "chg.csnub",
        "chg.rsnub", "chg.cbat1", "chg.cbat2", "chg.cbatp", "chg.rbatp", "chg", "chg_in", "mot.f1", "mon", "aon.cin_hf", "aon", "vis5.cin_hf",
        "vis5", "vf", "r_vs_t", "tp_.*"],
    "anchors": {
        "chg.csys_hf": "chg.u1", "chg.csys1": "chg.u1", "chg.csys2": "chg.u1", "chg.csys3": "chg.u1", "chg.csys4": "chg.u1",
        "chg.csys5": "chg.u1", "chg.cvbus_hf": "chg.u1", "chg.cvbus1": "chg.u1", "chg.cvbus2": "chg.u1", "chg.csnub": "chg.u1",
        "chg.rsnub": "chg.u1", "chg.cbat1": "chg.u1", "chg.cbat2": "chg.u1", "chg.creg": "chg.u1",
        "aon.cin_hf": "aon.u1", "aon.cin1": "aon.u1", "aon.cin2": "aon.u1", "aon.cout1": "aon.l1", "aon.cout2": "aon.l1",
        "vis5.cin_hf": "vis5.u1", "vis5.cin1": "vis5.u1", "vis5.cin2": "vis5.u1", "vis5.cout1": "vis5.l1", "vis5.cout2": "vis5.l1",
        "mon.cvs": "mon.u1", "chg.rint_pu": "chg.u1", "chg.rstat_pu": "chg.u1",
        "tp_gnd1": "pk.cn_pwr", "tp_gnd2": "chg_in.j1", "tp_vsys": "mot.f1", "tp_3v3_aon": "aon.l1",
    },
}


def main():
    lay = S.Layout(CFG)
    lay.place_all()
    lay.apply()
    stats, _ = lay.check()
    kinds, unconnected, _ = lay.run_drc()
    other = {k: v for k, v in kinds.items() if k[1] not in ("unconnected_items",)}
    print(f"DRC: {sum(other.values())} violations other than unconnected items: "
          + (", ".join(f"{t} {n}" for (sev, t), n in sorted(other.items())) or "none") + f"; {unconnected} unconnected (nothing routed)")
    if "--no-pictures" not in sys.argv:
        print("picture:", os.path.relpath(lay.pictures("layout_power"), HERE))


if __name__ == "__main__":
    main()

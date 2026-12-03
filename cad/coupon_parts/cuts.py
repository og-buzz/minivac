"""Coupons cut out of the real part generators: roll end, roll-motor pocket, drive-motor cradle.

Each function returns the command steps to run on top of the real generator's own steps (the Base
steps come from parts/base.py, the roll's from parts/roll.py), so the geometry is the real one:
a box body is intersected with the built body and the rest is gone.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *

# ---- roll end: the +Y end of the roll, Y 20 .. 36 (16 long)
ROLL_END_Y0 = 20.0
# ---- roll-motor pocket: kept box in the base's own coordinates
PK_X0, PK_X1, PK_Y0, PK_Y1, PK_Z0, PK_Z1 = 31.4, 52.9, 36.5, 68.0, Z_GND - 0.1, 22.0
# the guard boss (55.2, 46.5) is not part of the pocket: its left edge (X 51.0) reaches into the box
PK_BOSS_CUT = (PK_X1 - 2.0, PK_X1 + 3.0, GUARD_BOSS[1] - 5.0, GUARD_BOSS[1] + 5.0, Z_F, 17.0)
# ---- drive-motor cradle (the +Y one)
CR_X0, CR_X1, CR_Y0, CR_Y1, CR_Z0, CR_Z1 = -17.0, 17.0, 47.8, 76.0, Z_GND - 0.1, BR_Z1 + 1.0
# the dust cup's magnet boss (-13.1, 44.5) dia 10 reaches Y 49.5: not part of the cradle; its pocket ends at Y 47.6
CR_BOSS_CUT = (CYC_C[0] - 6.0, CYC_C[0] + 5.6, CR_Y0 - 0.1, 49.6, Z_F, 12.0)


def _box(name, x0, x1, y0, y1, z0, z1, op, body=None, new_name=None):
    p = dict(name=name, corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0, operation=op)
    if op == "new":
        p["body_name"] = new_name
    else:
        p["targets"] = [body]
    return {"command": "solid.box", "params": p}


def _intersect(body, box, x0, x1, y0, y1, z0, z1):
    return [_box("coupon_keep_box", x0, x1, y0, y1, z0, z1, "new", new_name="Keep"),
            {"command": "solid.combine", "params": {"name": "coupon_keep", "target": body, "tools": ["Keep"],
                                                     "operation": "intersect"}}]


def _finish(body, new_name, dz=0.0):
    S = [{"command": "body.rename", "params": {"body": body, "name": new_name}}]
    if dz:
        S.append({"command": "solid.move", "params": {"bodies": [new_name], "translate": [0, 0, dz], "name": "coupon_down"}})
    return S


def roll_end_steps():
    """Run after roll.steps(). Cut away Y < 20, stand the piece on its cut face with the socket up."""
    S = [_box("coupon_cut_roll", ROLL_X - 20, ROLL_X + 20, ROLL_Y0 - 5, ROLL_END_Y0, ROLL_Z - 20, ROLL_Z + 20, "cut", "Roll")]
    S += _finish("Roll", "coupon_roll_end")
    # turn about the X axis so that +Y is up: (x, y, z) -> (x, -z, y); then the roll axis to X = Y = 0, cut face to Z = 0
    S.append({"command": "solid.move", "params": {"bodies": ["coupon_roll_end"], "axis": [1, 0, 0], "angle": 90,
              "origin": [0, 0, 0], "translate": [-ROLL_X, ROLL_Z, -ROLL_END_Y0], "name": "coupon_stand_up"}})
    return S


def motor_pocket_steps():
    """Run after the base steps."""
    S = [_box("coupon_cut_guardboss", *PK_BOSS_CUT, "cut", "Base")]
    S += _intersect("Base", None, PK_X0, PK_X1, PK_Y0, PK_Y1, PK_Z0, PK_Z1)
    S += _finish("Base", "coupon_motor_pocket", -Z_GND)
    return S


def cradle_steps():
    """Run after the base steps."""
    S = [_box("coupon_cut_cupboss", *CR_BOSS_CUT, "cut", "Base")]
    S += _intersect("Base", None, CR_X0, CR_X1, CR_Y0, CR_Y1, CR_Z0, CR_Z1)
    S += _finish("Base", "coupon_cradle", -Z_GND)
    return S

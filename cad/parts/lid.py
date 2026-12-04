import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi

HOLES = lid_bosses()
MOTOR_M3 = [(FAN_C[0] + dx, FAN_C[1] + dy) for dx, dy in ((FANMOTOR_M3_X / 2, 0), (-FANMOTOR_M3_X / 2, 0), (0, FANMOTOR_M3_Y / 2), (0, -FANMOTOR_M3_Y / 2))]
CENTRE_D = 7.0


def steps():
    S = []

    def add(cmd, **p):
        S.append({"command": cmd, "params": p})

    add("sketch.create", plane="XY", offset=Z_FANTOP, name="Lid_sk_disc")
    add("sketch.circle.center", center=[0, 0], radius=R_UP)
    add("sketch.finish")
    add("solid.extrude", distance=T_LID, operation="new", body_name="Lid", name="Lid_disc")
    # countersunk screw holes from the top; depth given so nothing below is drilled
    add("sketch.create", plane="XY", offset=Z_TOP, name="Lid_sk_screws")
    for p in HOLES:
        add("sketch.point", point=list(p))
    add("sketch.finish")
    add("solid.hole", sketch="Lid_sk_screws", diameter=SCREW_D, type="countersink", cs_diameter=CS_D, cs_angle=90,
        depth=T_LID, targets=["Lid"], name="Lid_screw_holes")
    # fan motor pattern: four countersunk holes, plain centre hole
    add("sketch.create", plane="XY", offset=Z_TOP, name="Lid_sk_motor")
    for p in MOTOR_M3:
        add("sketch.point", point=list(p))
    add("sketch.finish")
    add("solid.hole", sketch="Lid_sk_motor", diameter=SCREW_D, type="countersink", cs_diameter=CS_D, cs_angle=90,
        depth=T_LID, targets=["Lid"], name="Lid_motor_holes")
    add("sketch.create", plane="XY", offset=Z_FANTOP, name="Lid_sk_centre")
    add("sketch.circle.center", center=list(FAN_C), diameter=CENTRE_D)
    add("sketch.finish")
    add("solid.extrude", distance=T_LID, operation="cut", targets=["Lid"], name="Lid_centre_hole")
    add("body.print_face", body="Lid", point=[0, 0, Z_FANTOP])
    return S


def expected_volume():
    def csink(d0, d1):
        r0, r1 = d0 / 2, d1 / 2
        hh = r1 - r0
        return pi * hh / 3 * (r0 * r0 + r0 * r1 + r1 * r1) - pi * r0 * r0 * hh
    v = pi * R_UP ** 2 * T_LID
    v -= 12 * (pi * (SCREW_D / 2) ** 2 * T_LID + csink(SCREW_D, CS_D))
    v -= pi * (CENTRE_D / 2) ** 2 * T_LID
    return v


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "lid.json"), "w"), indent=1)
    print("expected volume", expected_volume())

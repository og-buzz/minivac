import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi

B = "MotorCap_L"
CS_DEPTH = (CS_D - SCREW_D) / 2     # 1.3: 90 degree countersink
Z_TOP_CAP = CAP_Z0 + CAP_T


def steps():
    S = []
    S.append({"command": "solid.box", "params": {
        "corner": [-CAP_X, CAP_Y0, CAP_Z0], "length": 2 * CAP_X, "width": CAP_Y1 - CAP_Y0, "height": CAP_T,
        "operation": "new", "body_name": B, "name": "MotorCap_plate"}})
    S.append({"command": "sketch.create", "params": {"plane": "XY", "offset": CAP_Z0 - 0.5, "name": "MotorCap_sk_holes"}})
    for sx in (1, -1):
        S.append({"command": "sketch.circle.center", "params": {"center": [sx * CAP_SCREW[0], CAP_SCREW[1]], "diameter": SCREW_D}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": CAP_T + 1.0, "operation": "cut", "targets": [B],
              "direction": "positive", "name": "MotorCap_holes"}})
    # countersinks from the top: cone from dia SCREW_D at depth 1.3 to dia CS_D at the top face,
    # carried 0.5 above the face at the same 45 degrees
    for sx in (1, -1):
        S.append({"command": "solid.cone", "params": {
            "name": f"MotorCap_cs{'p' if sx > 0 else 'n'}", "operation": "cut", "targets": [B],
            "base": [sx * CAP_SCREW[0], CAP_SCREW[1], Z_TOP_CAP - CS_DEPTH], "axis": "Z",
            "radius": SCREW_D / 2, "top_radius": SCREW_D / 2 + CS_DEPTH + 0.5, "height": CS_DEPTH + 0.5}})
    S.append({"command": "body.print_face", "params": {"body": B, "point": [0, (CAP_Y0 + CAP_Y1) / 2, CAP_Z0]}})
    return S


def expected_volume():
    rc, rs = SCREW_D / 2, CS_D / 2
    plate = 2 * CAP_X * (CAP_Y1 - CAP_Y0) * CAP_T
    bore = pi * rc ** 2 * CAP_T
    sink = pi * CS_DEPTH / 3 * (rs ** 2 + rs * rc + rc ** 2) - pi * rc ** 2 * CS_DEPTH
    return plate - 2 * bore - 2 * sink


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "motorcap.json"), "w"), indent=1)
    print("expected volume", expected_volume())

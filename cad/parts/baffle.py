import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi

B = "Baffle"
CX, CY = CYC_C


def steps():
    st = [{"command": "sketch.create", "params": {"plane": "XY", "offset": BAFFLE_Z0, "name": "Baffle_sk_ring"}},
          {"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": 2 * BAFFLE_R}},
          {"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": 2 * BAFFLE_HOLE_R}},
          {"command": "sketch.finish", "params": {}},
          {"command": "solid.extrude", "params": {"name": "Baffle_ring", "operation": "new", "body_name": B,
                                                  "distance": BAFFLE_Z1 - BAFFLE_Z0, "direction": "positive"}},
          # sleeve under the disc: annulus r BAFFLE_HOLE_R..BAFFLE_SLEEVE_R, Z FC_POST_Z0..BAFFLE_Z0 (0.2 into the disc so it fuses)
          {"command": "sketch.create", "params": {"plane": "XY", "offset": FC_POST_Z0, "name": "Baffle_sk_sleeve"}},
          {"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": 2 * BAFFLE_SLEEVE_R}},
          {"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": 2 * BAFFLE_HOLE_R}},
          {"command": "sketch.finish", "params": {}},
          {"command": "solid.extrude", "params": {"name": "Baffle_sleeve", "operation": "join", "targets": [B],
                                                  "distance": BAFFLE_Z0 - FC_POST_Z0 + 0.2, "direction": "positive"}},
          # prints disc down: the disc's top face
          {"command": "body.print_face", "params": {"body": B, "point": [CX + 10, 0, BAFFLE_Z1]}}]
    return st


def expected_volume():
    return (pi * (BAFFLE_R ** 2 - BAFFLE_HOLE_R ** 2) * (BAFFLE_Z1 - BAFFLE_Z0)
            + pi * (BAFFLE_SLEEVE_R ** 2 - BAFFLE_HOLE_R ** 2) * (BAFFLE_Z0 - FC_POST_Z0))


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    json.dump(steps(), open(os.path.join(d, "baffle.json"), "w"), indent=1)
    print("expected volume", expected_volume())

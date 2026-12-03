import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi

CH = 1.0   # chamfer round the bottom edge, 1 x 45 degrees
CT = 0.5   # chamfer round the stem's top edge, 0.5 x 45 degrees
# (body, centre, top of disc)
GLIDES = [("Glide_F", GLIDE_F, 6.0), ("Glide_R", GLIDE_R, 4.0)]


def steps():
    S = []
    for name, (cx, cy), zd in GLIDES:
        R, r = GLIDE_D / 2, GLIDE_STEM_D / 2
        zs = zd + GLIDE_STEM
        # XZ sketch at Y = cy: sketch x = X, sketch y = -Z. Revolve the half profile about the vertical axis X = cx.
        P = lambda rr, z: [cx + rr, -z]
        S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": cy, "name": f"{name}_sk"}})
        S.append({"command": "sketch.line", "params": {"points": [[cx, -(GLIDE_Z0 - 1)], [cx, -(zs + 1)]], "construction": True,
                  "ids": [f"{name}_axis"]}})
        S.append({"command": "sketch.line", "params": {"points": [P(0, GLIDE_Z0), P(R - CH, GLIDE_Z0), P(R, GLIDE_Z0 + CH),
                  P(R, zd), P(r, zd), P(r, zs - CT), P(r - CT, zs), P(0, zs), P(0, GLIDE_Z0)]}})
        S.append({"command": "sketch.finish", "params": {}})
        S.append({"command": "solid.revolve", "params": {"sketch": f"{name}_sk", "axis": f"{name}_axis", "angle": 360,
                  "operation": "new", "body_name": name, "name": f"{name}_rev"}})
        S.append({"command": "body.print_face", "params": {"body": name, "point": [cx + 2.0, cy, GLIDE_Z0]}})
    return S


def expected_volumes():
    R, r = GLIDE_D / 2, GLIDE_STEM_D / 2
    out = {}
    for name, c, zd in GLIDES:
        disc = pi * R ** 2 * (zd - GLIDE_Z0)
        ring = 2 * pi * (R - CH / 3) * (CH * CH / 2)     # chamfer triangle swept round (Pappus)
        ring_t = 2 * pi * (r - CT / 3) * (CT * CT / 2)
        out[name] = disc - ring + pi * r ** 2 * GLIDE_STEM - ring_t
    return out


def expected_volume():
    return sum(expected_volumes().values())


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "glide.json"), "w"), indent=1)
    print("expected volume", expected_volumes())

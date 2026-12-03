import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi, hypot, atan2

BLADE_T = IMP_BLADE_T


def blade_poly(a):
    """Closed outline of one blade: the centre line from impeller_blade() turned by a degrees,
    offset BLADE_T/2 to each side, ends closed square."""
    c = [pol(r, th + a, FAN_C) for r, th in impeller_blade()]
    left, right = [], []
    for i, (x, y) in enumerate(c):
        x0, y0 = c[max(i - 1, 0)]
        x1, y1 = c[min(i + 1, len(c) - 1)]
        d = hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        left.append((x + nx * BLADE_T / 2, y + ny * BLADE_T / 2))
        right.append((x - nx * BLADE_T / 2, y - ny * BLADE_T / 2))
    return left + right[::-1]


def steps():
    S = []
    def ring(name, z, r_out, r_in, h, op, body=None, extra=None):
        S.append({"command": "sketch.create", "params": {"plane": "XY", "offset": z, "name": name + "_sk"}})
        S.append({"command": "sketch.circle.center", "params": {"center": list(FAN_C), "radius": r_out}})
        if r_in:
            S.append({"command": "sketch.circle.center", "params": {"center": list(FAN_C), "radius": r_in}})
        S.append({"command": "sketch.finish", "params": {}})
        p = {"distance": h, "operation": op, "name": name}
        if body: p["body_name"] = body
        else: p["targets"] = ["Impeller"]
        S.append({"command": "solid.extrude", "params": p})

    ring("Impeller_backplate", IMP_Z_BP0, IMP_R, IMP_CUP_R0, IMP_Z_BP1 - IMP_Z_BP0, "new", body="Impeller")
    ring("Impeller_cupwall", IMP_Z_END0, IMP_CUP_R1, IMP_CUP_R0, IMP_Z_BP1 - IMP_Z_END0, "join")
    # end plate with the 5.2 centre hole
    ring("Impeller_endplate", IMP_Z_END0, IMP_CUP_R1, 2.6, IMP_Z_END1 - IMP_Z_END0, "join")
    # blades: all nine in one sketch; run 0.2 into the back plate so they fuse with it
    S.append({"command": "sketch.create", "params": {"plane": "XY", "offset": IMP_Z_BL0, "name": "Impeller_sk_blades"}})
    for i in range(N_BLADES):
        S.append({"command": "sketch.line", "params": {"points": [list(p) for p in blade_poly(360.0 * i / N_BLADES)],
                  "closed": True}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": IMP_Z_BL1 - IMP_Z_BL0 + 0.2, "operation": "join",
              "targets": ["Impeller"], "name": "Impeller_blades"}})
    # trim the rounded blade tips back to r = 32
    ring("Impeller_tiptrim", IMP_Z_BL0 - 0.1, 40.0, IMP_R, IMP_Z_BP1 - IMP_Z_BL0 + 0.2, "cut")
    S.append({"command": "body.print_face", "params": {"body": "Impeller", "point": [FAN_C[0] + 20, FAN_C[1], IMP_Z_BP1]}})
    return S


def expected_volume():
    v = pi * (IMP_R**2 - IMP_CUP_R0**2) * (IMP_Z_BP1 - IMP_Z_BP0)
    v += pi * (IMP_CUP_R1**2 - IMP_CUP_R0**2) * (IMP_Z_BP0 - IMP_Z_END1)   # wall above the end plate
    v += pi * (IMP_CUP_R1**2 - 2.6**2) * (IMP_Z_END1 - IMP_Z_END0)
    c = impeller_blade()
    L = sum(hypot(*(a - b for a, b in zip(pol(*c[k + 1]), pol(*c[k])))) for k in range(len(c) - 1))
    area = L * BLADE_T - 0.4   # flat ends; less ~0.4 mm2 trimmed off the tip corners at r 32
    v += N_BLADES * area * (IMP_Z_BL1 - IMP_Z_BL0)
    return v, L


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "impeller.json"), "w"), indent=1)
    print("expected volume, blade length", expected_volume())

import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi

B = "Guard"
T = GUARD_Z1 - GUARD_Z0          # plate thickness 4.8
RAIL_X1 = GUARD_RAIL[1][0]       # 33.0
NECK_Y0, NECK_Y1 = -56.2, 37.2   # between the pads
# plate rectangles: rear rail, -Y pad, +Y pad, two tabs (x0, x1, y0, y1)
PLATE_RECTS = [(GUARD_X0, RAIL_X1, GUARD_Y0, GUARD_Y1), (GUARD_X0, GUARD_PAD_X1_N, GUARD_Y0, NECK_Y0),
               (GUARD_X0, GUARD_PAD_X1_P, NECK_Y1, GUARD_Y1), (18.5, GUARD_X0, 46.0, 56.0), (18.5, GUARD_X0, -56.0, -46.0)]
# boxes joined on the pads: (x0, x1, y0, y1, z0, z1)
POST = (ROLL_X - 1.5, ROLL_X + 1.5, -61.3, NECK_Y0, 6.0, GUARD_POST_Z1)
CRADLE = (ROLL_X - GUARD_CRADLE_X, ROLL_X + GUARD_CRADLE_X, GUARD_CRADLE_Y0, GUARD_CRADLE_Y1, 6.0, GUARD_CRADLE_Z1)
STOP = (ROLL_X - 5.9, ROLL_X + 5.9, GUARD_STOP_Y0, GUARD_STOP_Y1, 6.0, GUARD_STOP_Z1)
NOTCH = (ROLL_X - 3.7, ROLL_X + 3.7, 9.5, GUARD_STOP_Z1)   # |X - ROLL_X| <= 3.7, Z 9.5..16
OV = 0.2   # posts start this far inside the plate so the join fuses (same volume: the plate is solid there)


def box(name, x0, x1, y0, y1, z0, z1, op):
    p = {"name": name, "corner": [x0, y0, z0], "length": x1 - x0, "width": y1 - y0, "height": z1 - z0, "operation": op}
    if op == "new":
        p["body_name"] = B
    else:
        p["targets"] = [B]
    return {"command": "solid.box", "params": p}


def steps():
    S = []
    # 1. plate: union of rectangles, then trimmed to R GUARD_R
    for i, (x0, x1, y0, y1) in enumerate(PLATE_RECTS):
        S.append(box(f"Guard_plate{i}", x0, x1, y0, y1, GUARD_Z0, GUARD_Z1, "new" if i == 0 else "join"))
    S.append({"command": "sketch.create", "params": {"plane": "XY", "offset": GUARD_Z0 - 0.5, "name": "Guard_sk_trim"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [0, 0], "radius": GUARD_R}})
    S.append({"command": "sketch.circle.center", "params": {"center": [0, 0], "radius": 150.0}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": T + 1.0, "direction": "positive", "operation": "cut",
              "targets": [B], "name": "Guard_trim"}})
    # 2. ramp behind the roll: cut what lies above GUARD_RAIL's sloping line, between the pads
    r = GUARD_RAIL
    top = GUARD_Z1 + 0.5
    ramp = [r[2], r[3], r[4], (r[4][0], top), (r[1][0] + 0.5, top), (r[1][0] + 0.5, r[2][1]), r[2]]
    ramp = [[x, -z] for x, z in ramp]
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": NECK_Y0, "name": "Guard_sk_ramp"}})
    S.append({"command": "sketch.line", "params": {"points": ramp}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": NECK_Y1 - NECK_Y0, "direction": "positive",
              "operation": "cut", "targets": [B], "name": "Guard_ramp"}})
    # 3. rod post on the -Y pad
    x0, x1, y0, y1, z0, z1 = POST
    S.append(box("Guard_rod_post", x0, x1, y0, y1, z0 - OV, z1, "join"))
    # 4. motor cradle on the +Y pad
    x0, x1, y0, y1, z0, z1 = CRADLE
    S.append(box("Guard_cradle", x0, x1, y0, y1, z0 - OV, z1, "join"))
    # 5. motor stop wall with its terminal notch
    x0, x1, y0, y1, z0, z1 = STOP
    S.append(box("Guard_stop", x0, x1, y0, y1, z0 - OV, z1, "join"))
    nx0, nx1, nz0, nz1 = NOTCH
    S.append(box("Guard_stop_notch", nx0, nx1, y0 - 0.1, y1 + 0.1, nz0, nz1 + 0.5, "cut"))
    # 6. four screw holes dia SCREW_D, countersunk from below (dia CS_D, 90 deg)
    S.append({"command": "sketch.create", "params": {"plane": "XY", "offset": GUARD_Z0, "name": "Guard_sk_screws"}})
    for p in GUARD_SCREWS:
        S.append({"command": "sketch.point", "params": {"point": list(p)}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.hole", "params": {"sketch": "Guard_sk_screws", "diameter": SCREW_D, "type": "countersink",
              "cs_diameter": CS_D, "cs_angle": 90, "depth": T, "targets": [B], "name": "Guard_screw_holes"}})
    S.append({"command": "body.print_face", "params": {"body": B, "point": [30.0, -60.0, GUARD_Z0]}})
    return S


def expected_volume():
    import numpy as np
    n = 2400
    x0, x1, y0, y1 = 15.0, 63.0, -70.0, 72.0
    xs = np.linspace(x0, x1, n, endpoint=False) + (x1 - x0) / n / 2
    ys = np.linspace(y0, y1, n, endpoint=False) + (y1 - y0) / n / 2
    X, Y = np.meshgrid(xs, ys)
    cell = (x1 - x0) / n * (y1 - y0) / n
    u = np.zeros(X.shape, bool)
    for r in PLATE_RECTS:
        u |= (X >= r[0]) & (X <= r[1]) & (Y >= r[2]) & (Y <= r[3])
    u &= X * X + Y * Y <= GUARD_R ** 2
    v = u.sum() * cell * T
    # ramp: area above the line in the X-Z section, over the neck length (shoelace)
    pts = [GUARD_RAIL[2], GUARD_RAIL[3], GUARD_RAIL[4], (GUARD_RAIL[4][0], GUARD_Z1), (GUARD_RAIL[1][0], GUARD_Z1), GUARD_RAIL[2]][:-1]
    A = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % 5][1] - pts[(i + 1) % 5][0] * pts[i][1] for i in range(5)))
    v -= A * (NECK_Y1 - NECK_Y0)
    for x0_, x1_, y0_, y1_, z0_, z1_ in (POST, CRADLE, STOP):
        v += (x1_ - x0_) * (y1_ - y0_) * (z1_ - z0_)
    v -= (NOTCH[1] - NOTCH[0]) * (STOP[3] - STOP[2]) * (NOTCH[3] - NOTCH[2])
    rc, rs = CS_D / 2, SCREW_D / 2
    dcs = rc - rs                                   # 90 degree countersink: depth = radius difference
    cone = pi * dcs / 3 * (rc ** 2 + rc * rs + rs ** 2) - pi * rs ** 2 * dcs
    v -= len(GUARD_SCREWS) * (pi * rs ** 2 * T + cone)
    return v


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "guard.json"), "w"), indent=1)
    print("expected volume", expected_volume())

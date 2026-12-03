import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json

B = "Cup"
CX, CY = CYC_C
EAR_Y0 = 30.0   # ears start inside the cup; the cavity cut then trims them back to the wall


def circles(name, z, dias):
    s = [{"command": "sketch.create", "params": {"plane": "XY", "offset": z, "name": name}}]
    for d in dias:
        s.append({"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": d}})
    s.append({"command": "sketch.finish", "params": {}})
    return s


def rect(name, z, x0, x1, y0, y1):
    return [{"command": "sketch.create", "params": {"plane": "XY", "offset": z, "name": name}},
            {"command": "sketch.line", "params": {"points": [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]}},
            {"command": "sketch.finish", "params": {}}]


def ext(name, op, dist, direction="positive"):
    return {"command": "solid.extrude", "params": {"name": name, "operation": op, "distance": dist,
                                                   "direction": direction, "targets": [B]}}


def steps():
    st = circles("Cup_sk_outer", CUP_Z0, [2 * CUP_RO])
    st.append({"command": "solid.extrude", "params": {"name": "Cup_outer", "operation": "new", "body_name": B,
                                                      "distance": CUP_Z1 - CUP_Z0, "direction": "positive"}})
    # sealing flange: disc r 39.5, Z 2.8..6 (the cavity cut later leaves only the annulus under the wall)
    st += circles("Cup_sk_flange", CUP_Z0, [2 * CUP_FLANGE_R])
    st.append(ext("Cup_flange", "join", Z_GND - CUP_Z0))
    # two ears, X within CUP_EAR_X of the axis, out to |Y| = CUP_EAR_Y
    for sgn, nm in ((1, "pos"), (-1, "neg")):
        y0, y1 = sorted((sgn * EAR_Y0, sgn * CUP_EAR_Y))
        st += rect(f"Cup_sk_ear_{nm}", CUP_Z0, CX - CUP_EAR_X, CX + CUP_EAR_X, y0, y1)
        st.append(ext(f"Cup_ear_{nm}", "join", Z_GND - CUP_Z0))
    # flat on the +X side of the flange
    st += rect("Cup_sk_flat", CUP_Z0 - 0.5, CUP_FLANGE_X1, CX + CUP_FLANGE_R + 1.0, -CUP_FLANGE_R - 1, CUP_FLANGE_R + 1)
    st.append(ext("Cup_flat", "cut", 2.0 + Z_GND - CUP_Z0 + 0.5))
    # hollow: open at the top, floor CUP_FLOOR
    st += circles("Cup_sk_cavity", CUP_Z0 + CUP_FLOOR, [2 * CUP_RI])
    st.append(ext("Cup_cavity", "cut", CUP_Z1 - CUP_Z0 - CUP_FLOOR + 1.0))
    # magnet pockets from the ears' top faces (Z 6 down 2.2)
    st.append({"command": "sketch.create", "params": {"plane": "XY", "offset": Z_GND + 0.5, "name": "Cup_sk_mag"}})
    for sgn in (1, -1):
        st.append({"command": "sketch.circle.center", "params": {"center": [CX, sgn * CUP_MAG_Y], "diameter": MAG_D}})
    st.append({"command": "sketch.finish", "params": {}})
    st.append(ext("Cup_mag", "cut", 0.5 + MAG_DEPTH, "negative"))
    st.append({"command": "body.print_face", "params": {"body": B, "point": [CX, 0, CUP_Z0]}})
    return st


def expected_volume():
    from math import pi, sqrt
    floor = pi * CUP_RO ** 2 * CUP_FLOOR
    wall = pi * (CUP_RO ** 2 - CUP_RI ** 2) * (CUP_Z1 - CUP_Z0 - CUP_FLOOR)
    t = Z_GND - CUP_Z0
    d = CUP_FLANGE_X1 - CX
    fl_ann = (pi * (CUP_FLANGE_R ** 2 - CUP_RO ** 2) - seg_area(CUP_FLANGE_R, d)) * t
    n = 4000
    ear = 0.0
    for i in range(n):
        x = -CUP_EAR_X + (i + 0.5) * 2 * CUP_EAR_X / n
        ear += (CUP_EAR_Y - sqrt(CUP_FLANGE_R ** 2 - x * x)) * 2 * CUP_EAR_X / n
    ear *= t * 2
    pockets = 2 * pi * (MAG_D / 2) ** 2 * MAG_DEPTH
    return floor + wall + fl_ann + ear - pockets


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    json.dump(steps(), open(os.path.join(d, "cup.json"), "w"), indent=1)
    print("expected volume", expected_volume())

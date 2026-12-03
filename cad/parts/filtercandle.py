import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi, radians, cos, sin

B = "FilterCandle"
CX, CY = CYC_C


def circles(name, z, dias):
    s = [{"command": "sketch.create", "params": {"plane": "XY", "offset": z, "name": name}}]
    for d in dias:
        s.append({"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": d}})
    s.append({"command": "sketch.finish", "params": {}})
    return s


def ext(name, op, dist):
    return {"command": "solid.extrude", "params": {"name": name, "operation": op, "distance": dist,
                                                   "direction": "positive", "targets": [B]}}


def steps():
    # hollow 45 degree cone first (new body): revolve the section about the cyclone axis.
    # XZ sketch at Y = CY: sketch x = X, sketch y = -Z.
    P = lambda r, z: [CX + r, -z]
    pts = [P(FC_R_RIB, FC_BASE_Z1), P(FC_CONE_R1, FC_CONE_Z1), P(FC_CONE_R1 - FC_CONE_T, FC_CONE_Z1),
           P(FC_R_RIB - FC_CONE_T, FC_BASE_Z1), P(FC_R_RIB, FC_BASE_Z1)]
    st = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": CY, "name": "FilterCandle_sk_cone"}},
          {"command": "sketch.line", "params": {"points": [[CX, -(FC_CONE_Z1 - 1)], [CX, -(FC_BASE_Z1 + 1)]], "construction": True,
                                                "ids": ["FilterCandle_axis"]}},
          {"command": "sketch.line", "params": {"points": pts}},
          {"command": "sketch.finish", "params": {}},
          {"command": "solid.revolve", "params": {"sketch": "FilterCandle_sk_cone", "axis": "FilterCandle_axis", "angle": 360,
                                                  "operation": "new", "body_name": B, "name": "FilterCandle_cone"}}]
    # post closes the cone's bottom: Z FC_POST_Z0..FC_CONE_Z1, its top face against the cone's bottom annulus
    st.append({"command": "solid.cylinder", "params": {
        "name": "FilterCandle_post", "operation": "join", "targets": [B], "base": [CX, CY, FC_POST_Z0],
        "axis": "Z", "radius": FC_POST_R, "height": FC_CONE_Z1 - FC_POST_Z0}})
    # ten ribs standing on the cone's rim (Z FC_BASE_Z1), 0.2 into the top ring above
    h = FC_RIB_W / 2
    a1 = sqrt(FC_R_RIB ** 2 - h * h)
    st.append({"command": "sketch.create", "params": {"plane": "XY", "offset": FC_BASE_Z1, "name": "FilterCandle_sk_ribs"}})
    for k in range(FC_RIBS):
        ang = radians(360.0 / FC_RIBS * k)
        c, s = cos(ang), sin(ang)
        Q = lambda u, v: [CX + u * c - v * s, CY + u * s + v * c]
        pts = [Q(FC_R_IN, -h), Q(a1, -h), Q(a1, h), Q(FC_R_IN, h), Q(FC_R_IN, -h)]
        st.append({"command": "sketch.line", "params": {"points": pts}})
    st.append({"command": "sketch.finish", "params": {}})
    st.append(ext("FilterCandle_ribs", "join", FC_TOP_Z0 + 0.2 - FC_BASE_Z1))
    st += circles("FilterCandle_sk_top", FC_TOP_Z0, [2 * FC_R_TOP, 2 * FC_R_IN])
    st.append(ext("FilterCandle_top", "join", FC_TOP_Z1 - FC_TOP_Z0))
    st.append({"command": "body.print_face", "params": {"body": B, "point": [CX + 18.0, 0, FC_TOP_Z1]}})
    return st


def expected_volume():
    top = pi * (FC_R_TOP ** 2 - FC_R_IN ** 2) * (FC_TOP_Z1 - FC_TOP_Z0)
    h = FC_RIB_W / 2
    rib_len = sqrt(FC_R_RIB ** 2 - h * h) - FC_R_IN
    ribs = FC_RIBS * FC_RIB_W * rib_len * (FC_TOP_Z0 - FC_BASE_Z1)
    hc = FC_BASE_Z1 - FC_CONE_Z1
    fr = lambda R, r: pi * hc / 3 * (R * R + R * r + r * r)
    cone = fr(FC_R_RIB, FC_CONE_R1) - fr(FC_R_RIB - FC_CONE_T, FC_CONE_R1 - FC_CONE_T)
    post = pi * FC_POST_R ** 2 * (FC_CONE_Z1 - FC_POST_Z0)
    return top + ribs + cone + post


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    json.dump(steps(), open(os.path.join(d, "filtercandle.json"), "w"), indent=1)
    print("expected volume", expected_volume())

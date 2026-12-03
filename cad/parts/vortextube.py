import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi

B = "VortexTube"
CX, CY = CYC_C
TAB_U1 = 21.6   # tabs run out to here: past the bore wall (r 21), inside the tube/flange material


def circles(name, z, dias):
    s = [{"command": "sketch.create", "params": {"plane": "XY", "offset": z, "name": name}}]
    for d in dias:
        s.append({"command": "sketch.circle.center", "params": {"center": [CX, CY], "diameter": d}})
    s.append({"command": "sketch.finish", "params": {}})
    return s


def ext(name, op, dist, direction="positive"):
    return {"command": "solid.extrude", "params": {"name": name, "operation": op, "distance": dist,
                                                   "direction": direction, "targets": [B]}}


def steps():
    st = circles("VortexTube_sk_tube", VT_Z0, [2 * VT_RO, 2 * VT_RI])
    st.append({"command": "solid.extrude", "params": {"name": "VortexTube_tube", "operation": "new", "body_name": B,
                                                      "distance": VT_FLANGE_Z1 - VT_Z0, "direction": "positive"}})
    st += circles("VortexTube_sk_flange", VT_FLANGE_Z0, [2 * VT_FLANGE_R, 2 * VT_RI])
    st.append(ext("VortexTube_flange", "join", VT_FLANGE_Z1 - VT_FLANGE_Z0))
    # three locating ribs under the flange; they run 0.2 into the flange so the join fuses
    h = VT_RIB_SPAN / 2
    for k, a in enumerate(VT_RIB_A):
        st.append({"command": "sketch.create", "params": {"plane": "XY", "offset": VT_RIB_Z0, "name": f"VortexTube_sk_rib{k}"}})
        p0, p1 = pol(VT_RIB_R1, a - h, CYC_C), pol(VT_RIB_R1, a + h, CYC_C)
        q0, q1 = pol(VT_RIB_R0, a - h, CYC_C), pol(VT_RIB_R0, a + h, CYC_C)
        st.append({"command": "sketch.arc.center_point", "params": {"center": [CX, CY], "start": list(p0), "end": list(p1), "clockwise": False}})
        st.append({"command": "sketch.line", "params": {"points": [list(p1), list(q1)]}})
        st.append({"command": "sketch.arc.center_point", "params": {"center": [CX, CY], "start": list(q1), "end": list(q0), "clockwise": True}})
        st.append({"command": "sketch.line", "params": {"points": [list(q0), list(p0)]}})
        st.append({"command": "sketch.finish", "params": {}})
        st.append(ext(f"VortexTube_rib{k}", "join", VT_FLANGE_Z0 - VT_RIB_Z0 + 0.2))
    # three stop tabs inside the top of the bore
    from math import radians, cos, sin
    for k, a in enumerate(VT_TAB_A):
        c, s = cos(radians(a)), sin(radians(a))
        P = lambda u, v: [CX + u * c - v * s, CY + u * s + v * c]
        w = VT_TAB_W / 2
        pts = [P(VT_TAB_R0, -w), P(TAB_U1, -w), P(TAB_U1, w), P(VT_TAB_R0, w), P(VT_TAB_R0, -w)]
        st.append({"command": "sketch.create", "params": {"plane": "XY", "offset": VT_FLANGE_Z0, "name": f"VortexTube_sk_tab{k}"}})
        st.append({"command": "sketch.line", "params": {"points": pts}})
        st.append({"command": "sketch.finish", "params": {}})
        st.append(ext(f"VortexTube_tab{k}", "join", VT_FLANGE_Z1 - VT_FLANGE_Z0))
    st.append({"command": "body.print_face", "params": {"body": B, "point": [CX + 30, 0, VT_FLANGE_Z1]}})
    return st


def expected_volume():
    tube = pi * (VT_RO ** 2 - VT_RI ** 2) * (VT_FLANGE_Z0 - VT_Z0)
    flange = pi * (VT_FLANGE_R ** 2 - VT_RI ** 2) * (VT_FLANGE_Z1 - VT_FLANGE_Z0)
    ribs = len(VT_RIB_A) * VT_RIB_SPAN / 360 * pi * (VT_RIB_R1 ** 2 - VT_RIB_R0 ** 2) * (VT_FLANGE_Z0 - VT_RIB_Z0)
    # tab area inside the bore: |v| <= W/2, u >= R0, u^2 + v^2 < RI^2
    n = 20000
    w = VT_TAB_W / 2
    area = 0.0
    for i in range(n):
        v = -w + (i + 0.5) * 2 * w / n
        area += max(0.0, sqrt(VT_RI ** 2 - v * v) - VT_TAB_R0) * 2 * w / n
    tabs = len(VT_TAB_A) * area * (VT_FLANGE_Z1 - VT_FLANGE_Z0)
    return tube + flange + ribs + tabs


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    json.dump(steps(), open(os.path.join(d, "vortextube.json"), "w"), indent=1)
    print("expected volume", expected_volume())

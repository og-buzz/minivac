import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json


def ring_sketch(name, y, dias):
    s = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": y, "name": name}}]
    for d in dias:
        # XZ sketch: y is -Z, so the axle at Z = AXLE_Z sits at sketch y = -AXLE_Z
        s.append({"command": "sketch.circle.center", "params": {"center": [0, -AXLE_Z], "diameter": d}})
    s.append({"command": "sketch.finish", "params": {}})
    return s


def steps():
    st = []
    st += ring_sketch("wheel_core_sk", WHEEL_Y0, [WHEEL_CORE_D])
    st.append({"command": "solid.extrude", "params": {"name": "wheel_core", "operation": "new", "body_name": "Wheel_L",
               "distance": WHEEL_Y1 - WHEEL_Y0, "direction": "positive"}})
    # small hub boss on the inner face, Y 75.0..75.2 (WHEEL_HUB_T thick)
    st += ring_sketch("wheel_hub_sk", WHEEL_Y0 - WHEEL_HUB_T, [2 * WHEEL_HUB_R])
    st.append({"command": "solid.extrude", "params": {"name": "wheel_hub", "operation": "join", "targets": ["Wheel_L"],
               "distance": WHEEL_HUB_T + 0.2, "direction": "positive"}})
    # D bore right through: dia BORE_D circle, flat BORE_FLAT from the axis on the +Z side
    # (XZ sketch: sketch y = -Z, so the flat is at sketch y = -AXLE_Z - BORE_FLAT)
    r, d = BORE_D / 2, BORE_FLAT
    h = sqrt(r * r - d * d)
    c = (0, -AXLE_Z)
    A, B = [-h, c[1] - d], [h, c[1] - d]
    st.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": WHEEL_Y0 - WHEEL_HUB_T - 0.25, "name": "wheel_bore_sk"}})
    st.append({"command": "sketch.arc.center_point", "params": {"center": list(c), "start": B, "end": A, "clockwise": False}})
    st.append({"command": "sketch.line", "params": {"points": [A, B]}})
    st.append({"command": "sketch.finish", "params": {}})
    st.append({"command": "solid.extrude", "params": {"name": "wheel_bore", "operation": "cut", "targets": ["Wheel_L"],
               "distance": WHEEL_Y1 - WHEEL_Y0 + WHEEL_HUB_T + 0.5, "direction": "positive"}})
    st += ring_sketch("wheel_tyre_sk", WHEEL_Y0, [WHEEL_D, TYRE_ID])
    st.append({"command": "solid.extrude", "params": {"name": "wheel_tyre", "operation": "new", "body_name": "Tyre_L",
               "distance": WHEEL_Y1 - WHEEL_Y0, "direction": "positive"}})
    st.append({"command": "body.print_face", "params": {"body": "Wheel_L", "point": [0, WHEEL_Y1, AXLE_Z]}})
    st.append({"command": "body.print_face", "params": {"body": "Tyre_L", "point": [24.2, WHEEL_Y1, AXLE_Z]}})
    return st


def expected_volume():
    """Wheel_L plus Tyre_L (both bodies)."""
    from math import pi, acos
    r, d = BORE_D / 2, BORE_FLAT
    cap = r * r * acos(d / r) - d * sqrt(r * r - d * d)
    bore = pi * r * r - cap
    w = WHEEL_Y1 - WHEEL_Y0
    return ((pi / 4 * WHEEL_CORE_D ** 2 - bore) * w + (pi * WHEEL_HUB_R ** 2 - bore) * WHEEL_HUB_T,
            pi / 4 * (WHEEL_D ** 2 - TYRE_ID ** 2) * w)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "build", "wheel.json")
    json.dump(steps(), open(out, "w"), indent=1)
    print("expected volumes (Wheel_L, Tyre_L)", expected_volume())

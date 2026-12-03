import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi, acos, cos, sin, radians

B = "RollHub"
CZ = -ROLL_Z    # XZ sketch: sketch y = -Z, sketch x = X; extrude "positive" runs towards +Y
CH = 0.6        # chamfer on the hexagon's -Y end


def steps():
    S = []
    # 1. hexagon, corners along +-X, Y HUB_Y0..HUB_Y1
    Rc = HUB_AF / sqrt(3)
    pts = [[ROLL_X + Rc * cos(radians(60 * i)), CZ + Rc * sin(radians(60 * i))] for i in range(6)]
    pts.append(pts[0])
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": HUB_Y0, "name": "RollHub_sk_hex"}})
    S.append({"command": "sketch.line", "params": {"points": pts}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": HUB_Y1 - HUB_Y0, "direction": "positive",
              "operation": "new", "body_name": B, "name": "RollHub_hex"}})
    S.append({"command": "solid.chamfer", "params": {"edges": [[ROLL_X + HUB_AF / 2 * cos(radians(30 + 60 * i)), HUB_Y0,
              ROLL_Z + HUB_AF / 2 * sin(radians(30 + 60 * i))] for i in range(6)],
              "distance": CH, "body": B, "tangent_chain": False, "name": "RollHub_chamfer"}})
    # 2. collar
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": HUB_Y1, "name": "RollHub_sk_collar"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "diameter": HUB_COLLAR_D}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": HUB_COLLAR_Y1 - HUB_Y1, "direction": "positive",
              "operation": "join", "targets": [B], "name": "RollHub_collar"}})
    # 3. D bore, flat on the +Z side (sketch y = -Z - BORE_FLAT)
    r, d = BORE_D / 2, BORE_FLAT
    hh = sqrt(r * r - d * d)
    A, Bp = [ROLL_X - hh, CZ - d], [ROLL_X + hh, CZ - d]
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": HUB_Y0 - 0.25, "name": "RollHub_sk_bore"}})
    S.append({"command": "sketch.arc.center_point", "params": {"center": [ROLL_X, CZ], "start": Bp, "end": A, "clockwise": False}})
    S.append({"command": "sketch.line", "params": {"points": [A, Bp]}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": HUB_COLLAR_Y1 - HUB_Y0 + 0.5, "direction": "positive",
              "operation": "cut", "targets": [B], "name": "RollHub_bore"}})
    S.append({"command": "body.print_face", "params": {"body": B, "point": [ROLL_X + 6.0, HUB_COLLAR_Y1, ROLL_Z]}})
    return S


def expected_volume():
    r, d = BORE_D / 2, BORE_FLAT
    cap = r * r * acos(d / r) - d * sqrt(r * r - d * d)
    a_bore = pi * r * r - cap
    hexa = lambda af: sqrt(3) / 2 * af * af
    a0, a1 = hexa(HUB_AF - 2 * CH), hexa(HUB_AF)
    v_ch = CH * (a0 + a1 + sqrt(a0 * a1)) / 3           # frustum
    v = v_ch + a1 * (HUB_Y1 - HUB_Y0 - CH) + pi * (HUB_COLLAR_D / 2) ** 2 * (HUB_COLLAR_Y1 - HUB_Y1)
    return v - a_bore * (HUB_COLLAR_Y1 - HUB_Y0)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(out, exist_ok=True)
    json.dump(steps(), open(os.path.join(out, "rollhub.json"), "w"), indent=1)
    print("expected volume", expected_volume())

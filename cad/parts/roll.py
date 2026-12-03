import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import pi, sin, cos, radians

B = "Roll"
CZ = -ROLL_Z    # XZ sketch: sketch y = -Z, sketch x = X; extrude "positive" runs towards +Y
FLARE_Y0 = ROLL_HUB_Y0 - (ROLL_HUB_R - ROLL_CORE_R)   # 23.5: 45 degree flare from r 4 to r 7
FLARE_IN = 1.0     # the flare's section overlaps the core by this much so the join fuses


def steps():
    S = []
    # 1. core
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_Y0, "name": "Roll_sk_core"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "radius": ROLL_CORE_R}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": ROLL_HUB_Y0 - ROLL_Y0, "direction": "positive",
              "operation": "new", "body_name": B, "name": "Roll_core"}})
    # 2. hub end
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_HUB_Y0, "name": "Roll_sk_hub"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "radius": ROLL_HUB_R}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": ROLL_Y1 - ROLL_HUB_Y0, "direction": "positive",
              "operation": "join", "targets": [B], "name": "Roll_hub"}})
    # flare: revolve a section (r, Y) about the roll axis; sketch on the XY plane at Z = ROLL_Z
    r0, r1 = ROLL_CORE_R, ROLL_HUB_R
    S.append({"command": "sketch.create", "params": {"plane": "XY", "offset": ROLL_Z, "name": "Roll_sk_flare"}})
    S.append({"command": "sketch.line", "params": {"points": [[ROLL_X, 20.0], [ROLL_X, 30.0]], "construction": True,
              "ids": ["Roll_axis"]}})
    S.append({"command": "sketch.line", "params": {"points": [[ROLL_X + r0 - FLARE_IN, FLARE_Y0], [ROLL_X + r0, FLARE_Y0],
              [ROLL_X + r1, ROLL_HUB_Y0 + 0.0], [ROLL_X + r0 - FLARE_IN, ROLL_HUB_Y0], [ROLL_X + r0 - FLARE_IN, FLARE_Y0]]}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.revolve", "params": {"sketch": "Roll_sk_flare", "axis": "Roll_axis", "angle": 360,
              "operation": "join", "targets": [B], "name": "Roll_flare"}})
    # 3. fins: each fin's section extruded along Y, joined (starts inside the core)
    for k in range(ROLL_FINS):
        pts = [[x, -z] for x, z in roll_fin_poly(k)]
        pts.append(pts[0])
        S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_FIN_Y0, "name": f"Roll_sk_fin{k}"}})
        S.append({"command": "sketch.line", "params": {"points": pts}})
        S.append({"command": "sketch.finish", "params": {}})
        S.append({"command": "solid.extrude", "params": {"distance": ROLL_FIN_Y1 - ROLL_FIN_Y0, "direction": "positive",
                  "operation": "join", "targets": [B], "name": f"Roll_fin{k}"}})
    # trim everything outside r ROLL_R about the roll axis (annulus cut)
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_Y0 - 0.5, "name": "Roll_sk_trim"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "radius": ROLL_R}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "radius": 40.0}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": ROLL_Y1 - ROLL_Y0 + 1.0, "direction": "positive",
              "operation": "cut", "targets": [B], "name": "Roll_trim"}})
    # 4. hexagonal drive socket in the +Y end: corners along +-X, flats at Z = ROLL_Z +- AF/2
    Rc = ROLL_SOCKET_AF / sqrt(3)
    hexpts = [[ROLL_X + Rc * cos(radians(60 * i)), CZ + Rc * sin(radians(60 * i))] for i in range(6)]
    hexpts.append(hexpts[0])
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_SOCKET_Y0, "name": "Roll_sk_socket"}})
    S.append({"command": "sketch.line", "params": {"points": hexpts}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": ROLL_Y1 - ROLL_SOCKET_Y0 + 0.5, "direction": "positive",
              "operation": "cut", "targets": [B], "name": "Roll_socket"}})
    # lead-in chamfer 1 x 45 round the socket's mouth (six edges, picked at their midpoints)
    S.append({"command": "solid.chamfer", "params": {"edges": [[ROLL_X + ROLL_SOCKET_AF / 2 * cos(radians(30 + 60 * i)), ROLL_Y1,
              ROLL_Z + ROLL_SOCKET_AF / 2 * sin(radians(30 + 60 * i))] for i in range(6)],
              "distance": 1.0, "body": B, "tangent_chain": False, "name": "Roll_socket_chamfer"}})
    # shaft hole dia 4 from the socket floor on to Y 27.5
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_SHAFT_HOLE_Y0, "name": "Roll_sk_shaft"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "diameter": ROLL_SHAFT_HOLE_D}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": ROLL_SOCKET_Y0 - ROLL_SHAFT_HOLE_Y0 + 0.5, "direction": "positive",
              "operation": "cut", "targets": [B], "name": "Roll_shaft_hole"}})
    # 5. rod bore from the -Y end, Y -55..26 (81 deep)
    bore = ROLL_ROD_Y1 - ROLL_Y0
    S.append({"command": "sketch.create", "params": {"plane": "XZ", "offset": ROLL_Y0 - 0.5, "name": "Roll_sk_bore"}})
    S.append({"command": "sketch.circle.center", "params": {"center": [ROLL_X, CZ], "diameter": ROLL_ROD_BORE}})
    S.append({"command": "sketch.finish", "params": {}})
    S.append({"command": "solid.extrude", "params": {"distance": bore + 0.5, "direction": "positive",
              "operation": "cut", "targets": [B], "name": "Roll_rod_bore"}})
    S.append({"command": "body.print_face", "params": {"body": B, "point": [ROLL_X + 2.0, ROLL_Y0, ROLL_Z + 2.0]}})
    return S


def expected_volume():
    """Cross-section area integrated along Y on a grid (core, flare, hub, fins, slot, bore)."""
    import numpy as np
    n = 1400
    ext = 14.5
    g = (np.arange(n) + 0.5) / n * 2 * ext - ext
    U, W = np.meshgrid(g, g)           # U along X, W along Z (relative to the axis)
    cell = (2 * ext / n) ** 2
    R = np.hypot(U, W)
    fins = np.zeros(U.shape, bool)
    for k in range(ROLL_FINS):
        P = [(x - ROLL_X, z - ROLL_Z) for x, z in roll_fin_poly(k)]
        m = np.ones(U.shape, bool)
        for i in range(4):
            (ax, az), (bx, bz) = P[i], P[(i + 1) % 4]
            cr = (bx - ax) * (W - az) - (bz - az) * (U - ax)
            m &= (cr >= 0) if k >= 0 and ((P[1][0]-P[0][0])*(P[2][1]-P[0][1])-(P[1][1]-P[0][1])*(P[2][0]-P[0][0])) > 0 else (cr <= 0)
        fins |= m
    fins &= R <= ROLL_R
    def hexmask(af):
        m = np.ones(U.shape, bool)
        for i in range(6):
            t = radians(90 + 60 * i)
            m &= (U * cos(t) + W * sin(t)) <= af / 2
        return m
    v = 0.0
    N = 1820
    dy = (ROLL_Y1 - ROLL_Y0) / N
    for y in ROLL_Y0 + (np.arange(N) + 0.5) * dy:
        if y < FLARE_Y0:
            rr = ROLL_CORE_R
        elif y < ROLL_HUB_Y0:
            rr = ROLL_CORE_R + (y - FLARE_Y0)
        else:
            rr = ROLL_HUB_R
        m = (R <= rr)
        if ROLL_FIN_Y0 <= y <= ROLL_FIN_Y1:
            m |= fins
        if y >= ROLL_SOCKET_Y0:
            m &= ~(hexmask(ROLL_SOCKET_AF + 2 * max(0.0, y - (ROLL_Y1 - 1.0))))
        elif y >= ROLL_SHAFT_HOLE_Y0:
            m &= ~(R <= ROLL_SHAFT_HOLE_D / 2)
        if y <= ROLL_ROD_Y1:
            m &= ~(R <= ROLL_ROD_BORE / 2)
        v += m.sum() * cell * dy
    return v


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "roll.json"), "w"), indent=1)
    print("expected volume", expected_volume())

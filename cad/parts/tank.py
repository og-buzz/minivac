import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json

# outside
X_OUT, NOTCH_X, NOTCH_Y = TANK_X1, TANK_NOTCH_X, TANK_NOTCH_Y
# cavity: everything 1.6 smaller on every face
R_CAV, X_CAV = R_OUT - WALL, TANK_X1 - WALL
NOTCH_X_CAV, NOTCH_Y_CAV = TANK_NOTCH_X - WALL, TANK_NOTCH_Y + WALL
Z0_CAV, Z1_CAV = TANK_Z0 + WALL, TANK_Z1 - WALL
PIL_X0, PIL_X1, PIL_Y0, PIL_Y1 = -35.2, X_CAV, 47.0, 55.0
BOSS_D, BOSS_Z1 = 9.0, 12.0     # glide boss inside the cavity: dia 9, from the cavity floor to Z 12
GLIDE_HOLE_DEPTH = 5.5          # Z 4..9.5, ends inside the boss
MAG_POCKET = MAG_DEPTH
OV = 0.4   # pillars and ribs run this far into the floor, roof and front wall so the joins fuse


def horseshoe(name, z, r, xf, nx, ny):
    """Disc of radius r kept where X <= xf, less the block X >= nx, |Y| <= ny; sketched at height z."""
    y = chord_y(r, xf)
    return [{"command": "sketch.create", "params": {"plane": "XY", "offset": z, "name": name}},
            {"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [xf, y], "end": [xf, -y]}},
            {"command": "sketch.line", "params": {"points": [[xf, -y], [xf, -ny], [nx, -ny], [nx, ny], [xf, ny], [xf, y]]}},
            {"command": "sketch.finish", "params": {}}]


def cut_circles(name, plane, off, pts, dia, dist, direction):
    st = [{"command": "sketch.create", "params": {"plane": plane, "offset": off, "name": name + "_sk"}}]
    for p in pts:
        st.append({"command": "sketch.circle.center", "params": {"center": list(p), "diameter": dia}})
    st.append({"command": "sketch.finish", "params": {}})
    st.append({"command": "solid.extrude", "params": {"name": name, "operation": "cut", "targets": ["Tank"],
                                                      "distance": dist, "direction": direction}})
    return st


def steps():
    st = horseshoe("tank_outer_sk", TANK_Z0, R_OUT, X_OUT, NOTCH_X, NOTCH_Y)
    st.append({"command": "solid.extrude", "params": {"name": "tank_outer", "operation": "new", "body_name": "Tank",
                                                      "distance": TANK_Z1 - TANK_Z0, "direction": "positive"}})
    st += horseshoe("tank_cavity_sk", Z0_CAV, R_CAV, X_CAV, NOTCH_X_CAV, NOTCH_Y_CAV)
    st.append({"command": "solid.extrude", "params": {"name": "tank_cavity", "operation": "cut", "targets": ["Tank"],
                                                      "distance": Z1_CAV - Z0_CAV, "direction": "positive"}})
    for sgn, nm in ((1, "pos"), (-1, "neg")):
        y0, y1 = sorted((sgn * PIL_Y0, sgn * PIL_Y1))
        st.append({"command": "solid.box", "params": {"name": f"tank_pillar_{nm}", "operation": "join", "targets": ["Tank"],
                   "corner": [PIL_X0, y0, Z0_CAV - OV], "length": PIL_X1 + OV - PIL_X0, "width": y1 - y0,
                   "height": Z1_CAV - Z0_CAV + 2 * OV}})
    # ribs of tank_ribs(): (y, x_front, x_rear), mirrored when y > 0; each runs OV into whatever it meets
    for k, (ry, xf, xr) in enumerate(tank_ribs()):
        for sgn in ((1, -1) if ry > 0 else (1,)):
            yc = sgn * ry
            st.append({"command": "solid.box", "params": {"name": f"tank_rib{k}{'p' if sgn > 0 else 'n'}", "operation": "join",
                       "targets": ["Tank"], "corner": [xr, yc - THIN / 2, Z0_CAV - OV], "length": xf + OV - xr,
                       "width": THIN, "height": Z1_CAV - Z0_CAV + 2 * OV}})
    # glide boss inside the cavity: from the floor up to Z 12 (starts 0.4 into the floor so it fuses)
    st += [{"command": "sketch.create", "params": {"plane": "XY", "offset": Z0_CAV - OV, "name": "tank_boss_sk"}},
           {"command": "sketch.circle.center", "params": {"center": list(GLIDE_R), "diameter": BOSS_D}},
           {"command": "sketch.finish", "params": {}},
           {"command": "solid.extrude", "params": {"name": "tank_glide_boss", "operation": "join", "targets": ["Tank"],
                                                   "distance": BOSS_Z1 - Z0_CAV + OV, "direction": "positive"}}]
    ys = (PIN_Y, -PIN_Y)
    # front faces (X = TANK_X1), cut along -X; YZ sketch has x = Y, y = Z
    st += cut_circles("tank_dowel", "YZ", TANK_X1, [(y, PIN_Z) for y in ys], DOWEL_HOLE_D, DOWEL_HOLE_DEPTH, "negative")
    st += cut_circles("tank_magnet", "YZ", TANK_X1, [(y, MAG_Z) for y in ys], MAG_D, MAG_POCKET, "negative")
    # fill port: start inside the cavity (X = -72), cut out through the wall (to -76)
    st += cut_circles("tank_fill", "YZ", -R_CAV + 1.4, [(0, 44.0)], 10.0, 4.0, "negative")
    # outlets: sketched below the floor, up into the cavity
    st += cut_circles("tank_outlet", "XY", TANK_Z0 - 1, [(TANK_OUTLET[0], TANK_OUTLET[1]), (TANK_OUTLET[0], -TANK_OUTLET[1])],
                      1.5, WALL + 1 + 0.3, "positive")
    # glide hole from below, 5.5 deep: Z 4..9.5, ends inside the boss (sketched 0.5 below the floor)
    st += cut_circles("tank_glide_hole", "XY", TANK_Z0 - 0.5, [GLIDE_R], GLIDE_HOLE_D, GLIDE_HOLE_DEPTH + 0.5, "positive")
    st.append({"command": "body.print_face", "params": {"body": "Tank", "point": [-66, 0, TANK_Z0]}})
    return st


def expected_volume():
    import numpy as np
    from math import pi
    n = 3000
    xs = np.linspace(-88, -27, n, endpoint=False) + 61 / n / 2
    ys = np.linspace(-84, 84, n, endpoint=False) + 168 / n / 2
    X, Y = np.meshgrid(xs, ys)
    cell = 61 / n * 168 / n

    def shape(r, xf, nx, ny):
        return (X * X + Y * Y <= r * r) & (X <= xf) & ~((X >= nx) & (np.abs(Y) <= ny))

    outer = shape(R_OUT, X_OUT, NOTCH_X, NOTCH_Y)
    cav = shape(R_CAV, X_CAV, NOTCH_X_CAV, NOTCH_Y_CAV)
    solids = ((X >= PIL_X0) & (X <= PIL_X1) & (np.abs(Y) >= PIL_Y0) & (np.abs(Y) <= PIL_Y1))
    for ry, xf, xr in tank_ribs():
        solids |= (X >= xr) & (X <= xf) & (np.abs(np.abs(Y) - ry) <= THIN / 2) if ry > 0 else \
                  (X >= xr) & (X <= xf) & (np.abs(Y) <= THIN / 2)
    boss = ((X - GLIDE_R[0]) ** 2 + (Y - GLIDE_R[1]) ** 2 <= (BOSS_D / 2) ** 2) & cav & ~solids
    v = outer.sum() * cell * (TANK_Z1 - TANK_Z0) - (cav & ~solids).sum() * cell * (Z1_CAV - Z0_CAV)
    v += boss.sum() * cell * (BOSS_Z1 - Z0_CAV)                       # boss standing in the cavity
    v -= 2 * pi * (DOWEL_HOLE_D / 2) ** 2 * DOWEL_HOLE_DEPTH + 2 * pi * (MAG_D / 2) ** 2 * MAG_POCKET   # dowel and magnet holes
    v -= pi * 5 ** 2 * WALL                                          # fill port through the wall
    v -= 2 * pi * 0.75 ** 2 * WALL                                   # outlets
    v -= pi * (GLIDE_HOLE_D / 2) ** 2 * GLIDE_HOLE_DEPTH             # glide hole (floor 1.6 + 3.9 into the boss)
    return v


if __name__ == "__main__":
    json.dump(steps(), open(os.path.join(os.path.dirname(__file__), "..", "build", "tank.json"), "w"), indent=1)
    print("expected volume", expected_volume())

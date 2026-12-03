"""coupon_fits: a plate of graded fit features (rigid plastic), printed as it lies (Z = 0 is the bed).

Marked corner: the large chamfer at X = 0, Y = 0. In every row the sizes rise towards +X.
The design value in each row has a 1.5 mm dimple beside it; a row has as many small dots at its
left end as its number (insert row 1, magnet row 2, glide row 3, dowel row 4).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *

B = "coupon_fits"
T_P = 3.6        # plate under the insert and magnet rows (magnet pocket 2.2 deep leaves 1.4)
T_S = 7.0        # thicker strip under the glide and dowel rows (5.5 and 6.0 deep leave 1.5 and 1.0)
CHAMFER = 6.0    # marks the start corner
BOSS_H = INSERT_DEPTH + 1.0     # boss stands this high above the plate: the hole leaves 1.0 of floor
DOWEL_DEPTH = DOWEL_HOLE_DEPTH   # DOWEL_HOLE_D and DOWEL_HOLE_DEPTH come from layout.py
GLIDE_DEPTH = 5.5                       # base.py and tank.py: 5.5 deep
DIMPLE_D, DIMPLE_DEPTH = 1.5, 0.8
DOT_D, DOT_DEPTH = 1.2, 0.6

ROWS = {  # name: (y centre, [x of each feature], [diameters], design diameter)
    "insert": (8.0, [12.0, 23.0, 34.0, 45.0], [3.8, 4.0, 4.2, 4.4], INSERT_D),
    "magnet": (19.0, [12.0, 22.0, 32.0, 42.0], [6.0, 6.1, 6.2, 6.3], MAG_D),
    "glide": (29.5, [12.0, 21.0, 30.0], [4.9, 5.0, 5.1], GLIDE_HOLE_D),
    "dowel": (37.3, [12.0, 20.0, 28.0], [4.1, 4.2, 4.3], DOWEL_HOLE_D),
}
# seat: leg block, tab over the boss, boss column standing on the bed
LEG_X0, LEG_X1, Y_STRIP0, Y_MAX = 38.0, 44.0, 24.0, 43.0
SEAT = (51.5, 34.5)              # boss and screw axis
TAB_X1, TAB_Y0, TAB_Y1 = 58.0, 28.8, 40.2
Z_TAB0 = INSERT_DEPTH            # underside of the tab = top of the insert hole
Z_TAB1 = Z_TAB0 + T_LID          # 10.0: the lid's thickness under the head
X_PLATE = 51.0
LEG_Z1 = Z_TAB1


def design_index(row):
    ds = ROWS[row][2]
    return min(range(len(ds)), key=lambda i: abs(ds[i] - ROWS[row][3]))


def steps():
    S = []

    def add(cmd, **p):
        S.append({"command": cmd, "params": p})

    def box(name, x0, x1, y0, y1, z0, z1, op="join"):
        p = dict(name="fits_" + name, corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0, operation=op)
        if op == "new":
            p["body_name"] = B
        else:
            p["targets"] = [B]
        add("solid.box", **p)

    def cyl(name, x, y, z0, h, d, op="cut"):
        add("solid.cylinder", name="fits_" + name, base=[x, y, z0], diameter=d, height=h, operation=op, targets=[B])

    # plate, strip, leg
    box("plate", 0, X_PLATE, 0, Y_STRIP0, 0, T_P, "new")
    box("strip", 0, LEG_X1, Y_STRIP0 - 0.2, Y_MAX, 0, T_S)
    box("leg", LEG_X0, LEG_X1, Y_STRIP0 - 0.2, Y_MAX, 0, LEG_Z1)
    # marked corner: the large chamfer
    c = CHAMFER
    add("sketch.create", plane="XY", offset=-1.0, name="fits_sk_chamfer")
    add("sketch.line", points=[[-1, -1], [c + 1, -1], [-1, c + 1], [-1, -1]])
    add("sketch.finish")
    add("solid.extrude", name="fits_chamfer", distance=T_S + 2.0, operation="cut", targets=[B], direction="positive")

    # row 1: insert bosses and holes
    yc, xs, ds, dv = ROWS["insert"]
    for x in xs:
        cyl(f"boss{x:g}", x, yc, T_P - 0.2, BOSS_H + 0.2, INSERT_BOSS_D, "join")
    top = T_P + BOSS_H
    for x, d in zip(xs, ds):
        cyl(f"inserthole{d:g}", x, yc, top - INSERT_DEPTH, INSERT_DEPTH + 0.5, d)
    # row 2: magnet pockets, open upward
    yc, xs, ds, dv = ROWS["magnet"]
    for x, d in zip(xs, ds):
        cyl(f"magnet{d:g}", x, yc, T_P - MAG_DEPTH, MAG_DEPTH + 0.5, d)
    # row 3: glide stem holes
    yc, xs, ds, dv = ROWS["glide"]
    for x, d in zip(xs, ds):
        cyl(f"glide{d:g}", x, yc, T_S - GLIDE_DEPTH, GLIDE_DEPTH + 0.5, d)
    # row 4: dowel pin holes
    yc, xs, ds, dv = ROWS["dowel"]
    for x, d in zip(xs, ds):
        cyl(f"dowel{d:g}", x, yc, T_S - DOWEL_DEPTH, DOWEL_DEPTH + 0.5, d)

    # dimples beside the design value, on the -Y side of the hole, and the row dots
    for k, (row, (yc, xs, ds, dv)) in enumerate(ROWS.items()):
        i = design_index(row)
        r = INSERT_BOSS_D / 2 if row == "insert" else ds[-1] / 2
        zt = T_S if row in ("glide", "dowel") else T_P
        cyl(f"dimple_{row}", xs[i], yc - r - 1.5, zt - DIMPLE_DEPTH, DIMPLE_DEPTH + 0.5, DIMPLE_D)
        for j in range(k + 1):
            cyl(f"dot_{row}{j}", 4.0, yc + (j - k / 2.0) * 2.0, zt - DOT_DEPTH, DOT_DEPTH + 0.5, DOT_D)

    # the lid seat: boss column on the bed with the insert hole opening downward, a 2 mm tab on top of it,
    # joined to the leg. The countersunk hole is the lid's.
    sx, sy = SEAT
    box("tab", LEG_X0, TAB_X1, TAB_Y0, TAB_Y1, Z_TAB0, Z_TAB1)
    cyl("seatboss", sx, sy, 0.0, Z_TAB0 + 0.2, INSERT_BOSS_D, "join")
    cyl("seathole", sx, sy, -0.5, INSERT_DEPTH + 0.5, INSERT_D)
    add("sketch.create", plane="XY", offset=Z_TAB1, name="fits_sk_screw")
    add("sketch.point", point=[sx, sy])
    add("sketch.finish")
    add("solid.hole", sketch="fits_sk_screw", diameter=SCREW_D, type="countersink", cs_diameter=CS_D, cs_angle=90,
        depth=T_LID, targets=[B], name="fits_screw_hole")
    add("body.print_face", body=B, point=[2.0, 20.0, 0.0])
    return S

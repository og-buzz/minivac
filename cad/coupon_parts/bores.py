"""coupon_bores: three short hubs on a strip, each with the wheel's D bore in three sizes.

Printed as the wheel is, with the bore axis vertical. The D's flat is on the +Y side.
Marked corner: the chamfer at X = 0, Y = -7. Sizes rise towards +X. The design hub (middle) has a
1.5 mm dimple on the strip beside it.
Sizes: the whole D outline is moved 0.05 mm inwards (tight) or outwards (loose) all round: the
diameter changes by 0.1 and the flat's distance from the axis by 0.05.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *

B = "coupon_bores"
HUB_D = 2 * WHEEL_HUB_R           # 8.0, the wheel's hub boss
HUB_H = WHEEL_W + WHEEL_HUB_T     # 8.2, the wheel's bore length (rim plus hub boss)
STRIP_T = WALL                    # 1.6
STEP = 0.05                       # offset of the D outline, each way
XS = [10.0, 22.0, 34.0]
STRIP_X1, STRIP_Y = 44.0, 7.0
CHAMFER = 4.0
SIZES = [(BORE_D - 2 * STEP, BORE_FLAT - STEP), (BORE_D, BORE_FLAT), (BORE_D + 2 * STEP, BORE_FLAT + STEP)]


def steps():
    S = []

    def add(cmd, **p):
        S.append({"command": cmd, "params": p})

    add("solid.box", name="bores_strip", operation="new", body_name=B, corner=[0, -STRIP_Y, 0],
        length=STRIP_X1, width=2 * STRIP_Y, height=STRIP_T)
    for i, x in enumerate(XS):
        add("solid.cylinder", name=f"bores_hub{i}", operation="join", targets=[B], base=[x, 0, STRIP_T - 0.2],
            diameter=HUB_D, height=HUB_H - STRIP_T + 0.2)
    c = CHAMFER
    add("sketch.create", plane="XY", offset=-1.0, name="bores_sk_chamfer")
    add("sketch.line", points=[[-1, -STRIP_Y - 1], [c + 1, -STRIP_Y - 1], [-1, c - STRIP_Y + 1], [-1, -STRIP_Y - 1]])
    add("sketch.finish")
    add("solid.extrude", name="bores_chamfer", distance=3.0, operation="cut", targets=[B], direction="positive")
    add("sketch.create", plane="XY", offset=-0.5, name="bores_sk_bore")
    for x, (d, f) in zip(XS, SIZES):
        r = d / 2
        h = sqrt(r * r - f * f)
        A, Bp = [x - h, f], [x + h, f]          # flat on the +Y side
        add("sketch.arc.center_point", center=[x, 0], start=A, end=Bp)   # counter-clockwise from A: round the -Y side
        add("sketch.line", points=[Bp, A])
    add("sketch.finish")
    add("solid.extrude", name="bores_bore", distance=HUB_H + 1.0, operation="cut", targets=[B], direction="positive")
    add("solid.cylinder", name="bores_dimple", operation="cut", targets=[B],
        base=[XS[1], -(HUB_D / 2 + 1.5), STRIP_T - 0.8], diameter=1.5, height=1.3)
    add("body.print_face", body=B, point=[2.0, 0.0, 0.0])
    return S


def d_area(d, f):
    from math import acos
    r = d / 2
    return pi * r * r - (r * r * acos(f / r) - f * sqrt(r * r - f * f))


def expected_volume():
    v = 2 * STRIP_Y * STRIP_X1 * STRIP_T - CHAMFER ** 2 / 2 * STRIP_T
    v += 3 * pi * (HUB_D / 2) ** 2 * (HUB_H - STRIP_T)
    v -= sum(d_area(d, f) * HUB_H for d, f in SIZES)
    v -= pi * 0.75 ** 2 * 0.8
    return v

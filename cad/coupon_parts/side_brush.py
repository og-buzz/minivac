"""Side-brush bench pieces: a nine-arm side brush (TPU), its adapter onto an N20 shaft (PETG), and a sled (PETG)
that carries one brush on its motor along a wall by hand. Bench-test pieces, not parts of the robot yet: see
docs/side-brush-test.md. Built and checked by cad/side_brush.py.

Each *_steps(..., pose="print") builds a piece lying on the bed as it prints (Z = 0 is the bed), like the other
fit-test pieces; pose="use" builds it where it sits on the sled, for the clash check.

Frames
  brush frame: Z along the motor axis, pointing up towards the motor; Z = 0 is the brush's floor face (its print
    face); the axis is the origin. The brush turns counter-clockwise seen from above, as a brush on the robot's
    right side does (the tips at the front of its circle move inward, away from the wall), and its arms trail.
    The hexagons have two corners on +-X; the D bore's flat is on the +Y side.
  sled frame (in use): X forward (the way the sled is pushed), Y left, Z up, floor at Z = 0, the wall on the
    right (-Y). The motor axis meets the brush's floor face at H = (0, 0, z_c) and leans TILT degrees towards the
    azimuth TILT_AZ, which is where the brush's floor face is lowest (front right). rot() turns the brush frame
    into the sled frame about H.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
from math import acos, asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

# ------------------------------------------------------------------ brush (TPU 95A, printed floor side down)
TIP_DS = (54.0, 59.0, 66.0)   # tip circle diameters generated
N_ARMS = 9
ARM_W = 1.2                   # arm width in the plane of the brush: three 0.4 mm lines
ARM_W_WIDE = 1.6              # the stiffer variant (four lines), generated at TIP_D_WIDE only
TIP_D_WIDE = 59.0
ARM_H0, ARM_H1 = 2.0, 1.2     # arm height at the root (the hub rim) and at the tip, linear in the radius
SWEEP = 25.0                  # angle between an arm's centre line and the radius at its root, trailing
HUB_R = 9.0                   # hub rim (hub dia 18); the arms leave it here
ARM_R0 = 7.0                  # each arm starts at this radius, inside the hub's base, so that the two fuse
T_WEB = T_LID                 # 2.0: the floor-side web under the screw head, as under every countersunk head
Z_HT = 12.0                   # top of the hub's cone and of its hexagonal bore
SKIRT_T, SKIRT_H = THIN, 3.0  # skirt ring standing on the hub's top: 1.2 thick, 3 tall
HEX_AF = 7.0                  # the brush's hexagonal bore and the adapter's hexagon, across flats: line to line
GAP = SEAL                    # 0.5 running gap: skirt in its groove, hub under the sled's block, adapter in its hole
BEAD, BEAD_LAND = 0.3, 0.4    # snap bead on the brush's bore: 0.3 high, 45 degree flanks, 0.4 land

# ------------------------------------------------------------------ adapter (PETG)
GROOVE, GROOVE_LAND = 0.4, 0.6     # the bead's groove round the adapter's hexagon: 0.4 deep, 45 degree flanks
ADAPTER_CH = 0.5                   # lead-in chamfer round the hexagon's lower end
Z_INS1 = T_WEB + INSERT_DEPTH      # 10.0: top of the heat-set insert hole (4.2 x 8, from the lower end)
Z_PLUG1 = 11.5                     # top of the solid plug = floor of the D bore, where the shaft's tip stops
Z_BEAD = (Z_INS1 + Z_PLUG1) / 2    # 10.75: bead and groove sit in the plug, clear of both holes
BORE_LEN = WHEEL_W + WHEEL_HUB_T   # 8.2: the wheel's D bore length, the one coupon_bores tries
Z_AT = Z_PLUG1 + BORE_LEN          # 19.7: top of the adapter
NECK_D = HEX_AF                    # round neck above the hexagon, round the D bore
Z_GF = Z_PLUG1 + SHAFT_LEN         # 21.5: the gearbox face, with a 10 mm shaft bottomed in the bore

# ------------------------------------------------------------------ sled (PETG)
TILT = 6.8            # degrees the motor axis leans (0 is allowed)
TILT_AZ = -45.0       # azimuth of the brush's low side: front right
PRELOAD = 1.5         # the low side of the tip circle reaches this far below the floor
WALL_GAP = 2.0        # the sled's right edge (the robot's side) runs this far from the wall
REACH = 3.0           # the tips reach this far past the wall line
INTAKE_IN = 9.5       # the roll's intake edge lies this far inboard of the brush circle's inner edge
POCKET_X = RM_X1 - RM_X0      # 12.2: the roll motor's pocket across the gearbox's 12 side
POCKET_Y = 2 * CRADLE_X       # 10.3: the drive cradle's channel across its 10 side
POCKET_DEPTH = 7.0    # of the gearbox's 9 mm, this much stands in the pocket
T_PLATE = 3.0
BLOCK_R = 10.0        # the block round the motor axis that hangs under the plate
Z_BU = Z_HT + GAP                      # 12.5: block underside, 0.5 over the hub's top
Z_LEDGE0 = Z_GF - THIN                 # 20.3: the ledge the gearbox face rests on is 1.2 thick
LEDGE_HOLE_D = SHAFT_SLOT_W            # 5.0: for the shaft and the bushing round it, as the cradle's U slot
NECK_HOLE_R = NECK_D / 2 + GAP         # 4.0
SKIRT_R0 = NECK_HOLE_R + GAP + THIN    # 5.7: inner face of the skirt (1.2 of block between neck hole and groove)
HUB_R_TOP = SKIRT_R0 + SKIRT_T         # 6.9: the cone ends here and the skirt's outer face carries on up
GROOVE_R0, GROOVE_R1 = SKIRT_R0 - GAP, HUB_R_TOP + GAP   # 5.2 .. 7.4
Z_GROOVE1 = Z_HT + SKIRT_H + GAP       # 15.5: top of the groove
Z_PT = Z_GF + POCKET_DEPTH             # 28.5: plate top, along the axis
LEG_W, LEG_L, LEG_CH = 6.0, 14.0, 2.0  # legs: 6 across, 14 along the travel, 2 x 45 degree skid ends
LEG_CLEAR = 3.5       # legs stand this far outside the tip circle
LEFT_LEG_IN = 20.0    # the rear left leg runs this far inboard of the intake line, so its skid does not plough the
                      # strip just inside the line, where test (a) reads where the debris lands
FENCE_T, FENCE_Z0 = WALL, 6.0          # the right edge is a fence 1.6 thick from Z 6 up: the arms pass under it
BUMP_L, BUMP_IN = 4.0, 6.0             # two pads on the fence, WALL_GAP proud, 6 in from its ends
NOTCH = 4.0           # V notches at the intake line, in the plate's front and rear edges
STRING_D = 4.0        # hole for the pulling string, in the front right corner


# ------------------------------------------------------------------ geometry
def hexagon(af, c=(0.0, 0.0)):
    rc = af / sqrt(3)
    p = [[c[0] + rc * cos(radians(60 * i)), c[1] + rc * sin(radians(60 * i))] for i in range(6)]
    return p + [p[0]]


def hex_area(af):
    return sqrt(3) / 2 * af * af


def arm_h(r, tip_r):
    """top of an arm at radius r (its underside is Z = 0)"""
    return ARM_H0 - (ARM_H0 - ARM_H1) * (r - HUB_R) / (tip_r - HUB_R)


def arm_axis(k):
    """root point on the hub rim and unit direction of arm k: the radius turned back by SWEEP"""
    th = radians(360.0 * k / N_ARMS)
    return (HUB_R * cos(th), HUB_R * sin(th)), (cos(th - radians(SWEEP)), sin(th - radians(SWEEP)))


def arm_s(r):
    """distance along an arm's centre line from its root point to radius r"""
    b = HUB_R * cos(radians(SWEEP))
    return -b + sqrt(b * b + r * r - HUB_R ** 2)


def arm_poly(k, tip_r, w):
    (px, py), (dx, dy) = arm_axis(k)
    nx, ny = -dy, dx
    s0, s1 = arm_s(ARM_R0), arm_s(tip_r + 1.5)
    p = [[px + s * dx + t * nx, py + s * dy + t * ny] for s, t in ((s0, -w / 2), (s1, -w / 2), (s1, w / 2), (s0, w / 2))]
    return p + [p[0]]


def tip_angle(tip_r):
    """polar angle of an arm's tip (on its centre line) behind its root, degrees"""
    (px, py), (dx, dy) = arm_axis(0)
    s = arm_s(tip_r)
    return -degrees(atan2(py + s * dy, px + s * dx))


def brush_bbox(tip_r, w):
    """X and Y extent of the brush: the tips are arcs of the tip circle"""
    lo, hi = [0.0, 0.0], [0.0, 0.0]
    for k in range(N_ARMS):
        (px, py), (dx, dy) = arm_axis(k)
        nx, ny = -dy, dx
        angs = []
        for t in (-w / 2, w / 2):
            # side line p0 + t n + s d meets the circle tip_r
            ox, oy = px + t * nx, py + t * ny
            b = ox * dx + oy * dy
            s = -b + sqrt(b * b - (ox * ox + oy * oy - tip_r ** 2))
            angs.append(atan2(oy + s * dy, ox + s * dx))
        a0, a1 = min(angs), max(angs)
        pts = [(tip_r * cos(a), tip_r * sin(a)) for a in (a0, a1)]
        for ax in (0.0, pi / 2, pi, -pi / 2, 3 * pi / 2, -pi):
            if a0 <= ax <= a1:
                pts.append((tip_r * cos(ax), tip_r * sin(ax)))
        for x, y in pts:
            lo = [min(lo[0], x), min(lo[1], y)]
            hi = [max(hi[0], x), max(hi[1], y)]
    return lo, hi


def d_bore_area():
    r, f = BORE_D / 2, BORE_FLAT
    return pi * r * r - (r * r * acos(f / r) - f * sqrt(r * r - f * f))


def tilt_frame(tilt=TILT, tilt_az=TILT_AZ):
    """axis a and the rotation matrix that turns the brush frame into the sled frame (about H)"""
    b, f = radians(tilt), radians(tilt_az)
    a = (-sin(f), cos(f), 0.0)
    c, s = cos(b), sin(b)

    def rot(v):
        ax = (a[1] * v[2] - a[2] * v[1], a[2] * v[0] - a[0] * v[2], a[0] * v[1] - a[1] * v[0])
        ad = a[0] * v[0] + a[1] * v[1] + a[2] * v[2]
        return [v[i] * c + ax[i] * s + a[i] * ad * (1 - c) for i in range(3)]
    M = [rot((1, 0, 0)), rot((0, 1, 0)), rot((0, 0, 1))]     # columns: e1, e2, u
    return a, M


def sled_geom(tip_d, tilt=TILT, tilt_az=TILT_AZ, wall_gap=WALL_GAP):
    """every derived number of the sled for one brush size, in the sled frame"""
    g = dict(tip_d=tip_d, tip_r=tip_d / 2, tilt=tilt, tilt_az=tilt_az, wall_gap=wall_gap)
    rt = tip_d / 2
    a, M = tilt_frame(tilt, tilt_az)
    e1, e2, u = M
    g.update(axis=a, e1=e1, e2=e2, u=u)
    z_c = max(rt * sin(radians(tilt)) - PRELOAD, 0.0)
    g["z_c"] = z_c
    g["H"] = [0.0, 0.0, z_c]
    g["preload"] = rt * sin(radians(tilt)) - z_c
    half_y = rt * sqrt(1 - u[1] ** 2)            # the tilted tip circle's half extent across the travel
    g["y_tips"] = -half_y
    g["y_wall"] = -half_y + REACH
    g["y_side"] = g["y_wall"] + wall_gap
    g["y_int"] = half_y + INTAKE_IN
    yi = g["y_side"] + LEG_W
    rr = rt + LEG_CLEAR
    g["x_in"] = sqrt(rr * rr - yi * yi) if rr > abs(yi) else 0.0
    g["X1"] = g["x_in"] + LEG_L
    g["X0"] = -g["X1"]
    g["y_leg_l"] = g["y_int"] + LEFT_LEG_IN
    g["y_left"] = g["y_leg_l"] + LEG_W
    g["string"] = (g["X1"] - 5.0, g["y_side"] + LEG_W + 6.0)
    g["bumps"] = [(g["X1"] - BUMP_IN - BUMP_L, g["X1"] - BUMP_IN), (g["X0"] + BUMP_IN, g["X0"] + BUMP_IN + BUMP_L)]

    def P(q):         # brush frame -> sled frame
        return [g["H"][i] + q[0] * e1[i] + q[1] * e2[i] + q[2] * u[i] for i in range(3)]
    g["P"] = P
    top0 = P((0, 0, Z_PT))

    def z_top(x, y):  # the plate's top plane above (x, y)
        return top0[2] - (u[0] * (x - top0[0]) + u[1] * (y - top0[1])) / u[2]
    g["z_top"] = z_top
    return g


def plane_at(g, z):
    """a sketch plane square to the motor axis at brush-frame height z: sketch x along e1, y along e2, normal u"""
    return {"origin": [round(v, 9) for v in g["P"]((0, 0, z))], "x_dir": [round(v, 12) for v in g["e1"]],
            "y_dir": [round(v, 12) for v in g["e2"]]}


# ------------------------------------------------------------------ names
def brush_name(tip_d, w=ARM_W):
    return f"side_brush_d{tip_d:g}" + ("" if abs(w - ARM_W) < 1e-9 else f"_w{w * 10:g}")


ADAPTER = "side_brush_adapter"


def sled_name(tip_d, tilt=TILT, wall_gap=WALL_GAP):
    n = f"side_brush_sled_d{tip_d:g}"
    if abs(tilt - TILT) > 1e-9:
        n += f"_tilt{tilt:g}"
    if abs(wall_gap - WALL_GAP) > 1e-9:
        n += f"_gap{wall_gap:g}"
    return n


# ------------------------------------------------------------------ step helpers
class Steps(list):
    def add(self, cmd, **p):
        self.append({"command": cmd, "params": p})

    def poly(self, name, plane, pts, offset=None):
        p = dict(plane=plane, name=name)
        if offset is not None:
            p["offset"] = offset
        self.add("sketch.create", **p)
        self.add("sketch.line", points=[[round(x, 9), round(y, 9)] for x, y in pts])
        self.add("sketch.finish")


def _move_to_use(S, body, g):
    """a body built in the brush frame, turned and moved onto the sled"""
    if g["tilt"]:
        S.add("solid.move", bodies=[body], axis=g["axis"], angle=g["tilt"], origin=[0, 0, 0], translate=g["H"],
              name=f"{body}_to_sled")
    elif g["z_c"]:
        S.add("solid.move", bodies=[body], translate=g["H"], name=f"{body}_to_sled")


# ------------------------------------------------------------------ brush
def brush_steps(tip_d, w=ARM_W, pose="print", g=None):
    B = brush_name(tip_d, w)
    rt = tip_d / 2
    S = Steps()
    # hub: revolve its half section (sketch on XZ: sketch x = X = radius, sketch y = -Z)
    sec = [(0, 0), (HUB_R, 0), (HUB_R, ARM_H0), (HUB_R_TOP, Z_HT), (HUB_R_TOP, Z_HT + SKIRT_H),
           (SKIRT_R0, Z_HT + SKIRT_H), (SKIRT_R0, Z_HT), (0, Z_HT), (0, 0)]
    S.add("sketch.create", plane="XZ", name=f"{B}_sk_hub")
    S.add("sketch.line", points=[[0, 1.0], [0, -(Z_HT + SKIRT_H + 1.0)]], construction=True, ids=[f"{B}_axis"])
    S.add("sketch.line", points=[[r, -z] for r, z in sec])
    S.add("sketch.finish")
    S.add("solid.revolve", sketch=f"{B}_sk_hub", axis=f"{B}_axis", angle=360, operation="new", body_name=B,
          name=f"{B}_hub")
    # arms: nine flat bars from inside the hub's base to past the tip circle, ARM_H0 tall
    S.add("sketch.create", plane="XY", name=f"{B}_sk_arms")
    for k in range(N_ARMS):
        S.add("sketch.line", points=[[round(x, 9), round(y, 9)] for x, y in arm_poly(k, rt, w)])
    S.add("sketch.finish")
    S.add("solid.extrude", distance=ARM_H0, direction="positive", operation="join", targets=[B], name=f"{B}_arms")
    # taper: cut away everything above Z = arm_h(r) outside the hub rim (a revolved cut)
    r1 = rt + 2.0
    sec = [(HUB_R, ARM_H0), (r1, arm_h(r1, rt)), (r1, ARM_H0 + 1.0), (HUB_R, ARM_H0 + 1.0), (HUB_R, ARM_H0)]
    S.add("sketch.create", plane="XZ", name=f"{B}_sk_taper")
    S.add("sketch.line", points=[[0, 1.0], [0, -4.0]], construction=True, ids=[f"{B}_taper_axis"])
    S.add("sketch.line", points=[[round(r, 9), round(-z, 9)] for r, z in sec])
    S.add("sketch.finish")
    S.add("solid.revolve", sketch=f"{B}_sk_taper", axis=f"{B}_taper_axis", angle=360, operation="cut", targets=[B],
          name=f"{B}_taper")
    # tips: trim to the tip circle
    S.add("sketch.create", plane="XY", offset=-1.0, name=f"{B}_sk_trim")
    S.add("sketch.circle.center", center=[0, 0], radius=rt)
    S.add("sketch.circle.center", center=[0, 0], radius=rt + 10.0)
    S.add("sketch.finish")
    S.add("solid.extrude", distance=ARM_H0 + 2.0, direction="positive", operation="cut", targets=[B], name=f"{B}_trim")
    # hexagonal bore with its bead: a 7.0 hexagon, narrowed to 6.4 over the bead with 45 degree flanks
    zb0 = Z_BEAD - BEAD_LAND / 2 - BEAD          # 10.25: the bead starts
    zb1 = Z_BEAD + BEAD_LAND / 2 + BEAD          # 11.25: and ends
    small = HEX_AF - 2 * BEAD
    for nm, af, z0, dist, taper in (("bore_low", HEX_AF, T_WEB, zb0 - T_WEB, None),
                                     ("bead_low", HEX_AF, zb0, BEAD, -45),
                                     ("bore_mid", small, T_WEB, Z_HT + 1.0 - T_WEB, None),
                                     ("bead_high", small, zb1 - BEAD, BEAD, 45),
                                     ("bore_high", HEX_AF, zb1, Z_HT + 1.0 - zb1, None)):
        S.add("sketch.create", plane="XY", offset=round(z0, 9), name=f"{B}_sk_{nm}")
        S.add("sketch.line", points=hexagon(af))
        S.add("sketch.finish")
        p = dict(distance=round(dist, 9), direction="positive", operation="cut", targets=[B], name=f"{B}_{nm}")
        if taper:
            p["taper"] = taper
        S.add("solid.extrude", **p)
    # screw hole through the web, countersunk from the floor side: the fallback M3 x 8 into the adapter's insert
    S.add("sketch.create", plane="XY", offset=0.0, name=f"{B}_sk_screw")
    S.add("sketch.point", point=[0, 0])
    S.add("sketch.finish")
    S.add("solid.hole", sketch=f"{B}_sk_screw", diameter=SCREW_D, type="countersink", cs_diameter=CS_D, cs_angle=90,
          depth=T_WEB + 0.5, targets=[B], name=f"{B}_screw_hole")
    if pose == "print":
        S.add("body.print_face", body=B, point=[HUB_R - 0.5, 0.0, 0.0])
    else:
        _move_to_use(S, B, g)
    return S


def brush_expected_volume(tip_d, w=ARM_W):
    import numpy as np
    rt = tip_d / 2
    v = pi * HUB_R ** 2 * ARM_H0
    v += pi * (Z_HT - ARM_H0) / 3 * (HUB_R ** 2 + HUB_R * HUB_R_TOP + HUB_R_TOP ** 2)
    v += pi * (HUB_R_TOP ** 2 - SKIRT_R0 ** 2) * SKIRT_H
    ring = lambda d: hex_area(HEX_AF) - hex_area(HEX_AF - 2 * d)
    t = (np.arange(2000) + 0.5) / 2000 * BEAD
    bead = 2 * ring(t).mean() * BEAD + ring(BEAD) * BEAD_LAND
    v -= hex_area(HEX_AF) * (Z_HT - T_WEB) - bead
    hc = (CS_D - SCREW_D) / 2
    v -= pi * hc / 3 * ((CS_D / 2) ** 2 + CS_D / 2 * SCREW_D / 2 + (SCREW_D / 2) ** 2) + pi * (SCREW_D / 2) ** 2 * (T_WEB - hc)
    # arms: integrate the height over one arm's plan outside the hub rim, in the arm's own (s, t) coordinates
    (px, py), (dx, dy) = arm_axis(0)
    nx, ny = -dy, dx
    ds = 0.004
    s = np.arange(arm_s(HUB_R - 0.5), arm_s(rt + 0.5), ds) + ds / 2
    tt = (np.arange(int(round(w / ds))) + 0.5) * ds - w / 2
    Sg, Tg = np.meshgrid(s, tt)
    R = np.hypot(px + Sg * dx + Tg * nx, py + Sg * dy + Tg * ny)
    m = (R > HUB_R) & (R <= rt)
    v += N_ARMS * (arm_h(R, rt) * m).sum() * ds * ds
    return v


def brush_expected(tip_d, w=ARM_W):
    lo, hi = brush_bbox(tip_d / 2, w)
    return dict(volume=brush_expected_volume(tip_d, w), bbox=(lo + [0.0], hi + [Z_HT + SKIRT_H]))


# ------------------------------------------------------------------ adapter
def adapter_steps(pose="print", g=None):
    B = ADAPTER
    S = Steps()
    zg0 = Z_BEAD - GROOVE_LAND / 2 - GROOVE      # 10.05
    small = HEX_AF - 2 * GROOVE
    first = True
    for nm, af, z0, dist, taper in (("hex_low", HEX_AF, T_WEB, zg0 - T_WEB, None),
                                     ("groove_low", HEX_AF, zg0, GROOVE, -45),
                                     ("groove", small, zg0 + GROOVE, GROOVE_LAND, None),
                                     ("groove_high", small, zg0 + GROOVE + GROOVE_LAND, GROOVE, 45),
                                     ("hex_high", HEX_AF, zg0 + 2 * GROOVE + GROOVE_LAND,
                                      Z_HT - (zg0 + 2 * GROOVE + GROOVE_LAND), None)):
        S.add("sketch.create", plane="XY", offset=round(z0, 9), name=f"{B}_sk_{nm}")
        S.add("sketch.line", points=hexagon(af))
        S.add("sketch.finish")
        p = dict(distance=round(dist, 9), direction="positive", name=f"{B}_{nm}")
        if first:
            p.update(operation="new", body_name=B)
        else:
            p.update(operation="join", targets=[B])
        if taper:
            p["taper"] = taper
        S.add("solid.extrude", **p)
        first = False
    S.add("solid.cylinder", name=f"{B}_neck", operation="join", targets=[B], base=[0, 0, Z_HT], diameter=NECK_D,
          height=Z_AT - Z_HT)
    S.add("solid.chamfer", edges=[[HEX_AF / 2 * cos(radians(30 + 60 * i)), HEX_AF / 2 * sin(radians(30 + 60 * i)), T_WEB]
                                  for i in range(6)], distance=ADAPTER_CH, body=B, tangent_chain=False,
          name=f"{B}_leadin")
    S.add("solid.cylinder", name=f"{B}_insert_hole", operation="cut", targets=[B], base=[0, 0, T_WEB - 0.5],
          diameter=INSERT_D, height=INSERT_DEPTH + 0.5)
    r, f = BORE_D / 2, BORE_FLAT
    h = sqrt(r * r - f * f)
    A, Bp = [-h, f], [h, f]
    S.add("sketch.create", plane="XY", offset=Z_PLUG1, name=f"{B}_sk_bore")
    S.add("sketch.arc.center_point", center=[0, 0], start=A, end=Bp)   # counter-clockwise from A: round the -Y side
    S.add("sketch.line", points=[A, Bp])
    S.add("sketch.finish")
    S.add("solid.extrude", distance=BORE_LEN + 0.5, direction="positive", operation="cut", targets=[B], name=f"{B}_bore")
    if pose == "print":
        # neck end down: the D bore opens at the bed as coupon_bores' bores do, the insert hole opens upward
        S.add("solid.move", bodies=[B], axis=[1, 0, 0], angle=180, origin=[0, 0, 0], translate=[0, 0, Z_AT],
              name=f"{B}_to_bed")
        S.add("body.print_face", body=B, point=[2.5, 0.0, 0.0])
    else:
        _move_to_use(S, B, g)
    return S


def adapter_expected():
    ring = lambda d: hex_area(HEX_AF) - hex_area(HEX_AF - 2 * d)
    n = 2000
    t = [(i + 0.5) / n * GROOVE for i in range(n)]
    groove = 2 * sum(ring(x) for x in t) / n * GROOVE + ring(GROOVE) * GROOVE_LAND
    a0, a1 = hex_area(HEX_AF - 2 * ADAPTER_CH), hex_area(HEX_AF)
    chamfer = a1 * ADAPTER_CH - ADAPTER_CH / 3 * (a0 + a1 + sqrt(a0 * a1))
    v = a1 * (Z_HT - T_WEB) - groove - chamfer + pi * (NECK_D / 2) ** 2 * (Z_AT - Z_HT)
    v -= pi * (INSERT_D / 2) ** 2 * INSERT_DEPTH + d_bore_area() * BORE_LEN
    rc = HEX_AF / sqrt(3)
    return dict(volume=v, bbox=([-rc, -HEX_AF / 2, 0.0], [rc, HEX_AF / 2, Z_AT - T_WEB]))


# ------------------------------------------------------------------ sled
def sled_steps(tip_d, tilt=TILT, tilt_az=TILT_AZ, wall_gap=WALL_GAP, pose="print"):
    g = sled_geom(tip_d, tilt, tilt_az, wall_gap)
    B = sled_name(tip_d, tilt, wall_gap)
    S = Steps()
    X0, X1, ys, yl, yi = g["X0"], g["X1"], g["y_side"], g["y_left"], g["y_int"]
    big = 150.0
    # 1. plate, square to the motor axis, Z_PT - T_PLATE .. Z_PT along it; then cut to its outline (vertical edges)
    S.poly(f"{B}_sk_plate", plane_at(g, Z_PT - T_PLATE), [(-big, -big), (big, -big), (big, big), (-big, big), (-big, -big)])
    S.add("solid.extrude", distance=T_PLATE, direction="positive", operation="new", body_name=B, name=f"{B}_plate")
    for nm, c, L, W in (("cut_front", [X1, -300, -100], 300, 600), ("cut_rear", [X0 - 300, -300, -100], 300, 600),
                        ("cut_right", [-300, ys - 300, -100], 600, 300), ("cut_left", [-300, yl, -100], 600, 300)):
        S.add("solid.box", name=f"{B}_{nm}", operation="cut", targets=[B], corner=c, length=L, width=W, height=300)
    # 2. block round the motor axis, from its underside over the hub up to the plate's top
    S.add("solid.cylinder", name=f"{B}_block", operation="join", targets=[B], base=g["P"]((0, 0, Z_BU)), axis=g["u"],
          radius=BLOCK_R, height=Z_PT - Z_BU)
    # 3. legs: two along the right edge, one at the rear left LEFT_LEG_IN inboard of the intake line; 45 degree
    #    skid ends; they run up past the plate and are cut off at its top
    top = 80.0
    legs = [("leg_fr", g["x_in"], X1, ys), ("leg_rr", X0, -g["x_in"], ys), ("leg_rl", X0, -g["x_in"], g["y_leg_l"])]
    for nm, x0, x1, y0 in legs:
        pts = [(x0 + LEG_CH, 0), (x1 - LEG_CH, 0), (x1, -LEG_CH), (x1, -top), (x0, -top), (x0, -LEG_CH), (x0 + LEG_CH, 0)]
        S.poly(f"{B}_sk_{nm}", "XZ", pts, offset=round(y0, 9))
        S.add("solid.extrude", distance=LEG_W, direction="positive", operation="join", targets=[B], name=f"{B}_{nm}")
    # 4. fence along the right edge, and its two pads that stand WALL_GAP proud of it
    S.add("solid.box", name=f"{B}_fence", operation="join", targets=[B], corner=[X0, ys, FENCE_Z0], length=X1 - X0,
          width=FENCE_T, height=top)
    if wall_gap > 0:
        for i, (b0, b1) in enumerate(g["bumps"]):
            S.add("solid.box", name=f"{B}_pad{i}", operation="join", targets=[B], corner=[b0, ys - wall_gap, FENCE_Z0],
                  length=b1 - b0, width=wall_gap + FENCE_T / 2, height=top)
    # 5. cut everything above the plate's top
    S.poly(f"{B}_sk_top", plane_at(g, Z_PT), [(-big, -big), (big, -big), (big, big), (-big, big), (-big, -big)])
    S.add("solid.extrude", distance=100.0, direction="positive", operation="cut", targets=[B], name=f"{B}_top")
    # 6. gearbox pocket, the ledge's shaft hole, the adapter's hole, the skirt's groove
    hx, hy = POCKET_X / 2, POCKET_Y / 2
    S.poly(f"{B}_sk_pocket", plane_at(g, Z_GF), [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)])
    S.add("solid.extrude", distance=Z_PT - Z_GF + 1.0, direction="positive", operation="cut", targets=[B],
          name=f"{B}_pocket")
    S.add("solid.cylinder", name=f"{B}_ledge_hole", operation="cut", targets=[B], base=g["P"]((0, 0, Z_LEDGE0 - 0.3)),
          axis=g["u"], diameter=LEDGE_HOLE_D, height=THIN + 0.6)
    S.add("solid.cylinder", name=f"{B}_neck_hole", operation="cut", targets=[B], base=g["P"]((0, 0, Z_BU - 1.0)),
          axis=g["u"], radius=NECK_HOLE_R, height=Z_LEDGE0 - (Z_BU - 1.0))
    S.add("sketch.create", plane=plane_at(g, Z_BU - 1.0), name=f"{B}_sk_groove")
    S.add("sketch.circle.center", center=[0, 0], radius=GROOVE_R0)
    S.add("sketch.circle.center", center=[0, 0], radius=GROOVE_R1)
    S.add("sketch.finish")
    S.add("solid.extrude", distance=Z_GROOVE1 - (Z_BU - 1.0), direction="positive", operation="cut", targets=[B],
          name=f"{B}_groove")
    # 7. V notches on the intake line in the front and rear edges, and the string hole
    k = (NOTCH + 1.0) / NOTCH * NOTCH / 2
    for nm, xe, sgn in (("notch_front", X1, 1), ("notch_rear", X0, -1)):
        pts = [(xe - sgn * NOTCH, yi), (xe + sgn * 1.0, yi - k), (xe + sgn * 1.0, yi + k), (xe - sgn * NOTCH, yi)]
        S.poly(f"{B}_sk_{nm}", "XY", pts, offset=-1.0)
        S.add("solid.extrude", distance=120.0, direction="positive", operation="cut", targets=[B], name=f"{B}_{nm}")
    sx, sy = g["string"]
    S.add("solid.cylinder", name=f"{B}_string_hole", operation="cut", targets=[B], base=[sx, sy, -1.0],
          diameter=STRING_D, height=120.0)
    if pose == "print":
        # upside down on the plate's top: undo the tilt about H, turn over about X, plate top to Z = 0
        if tilt:
            S.add("solid.move", bodies=[B], axis=g["axis"], angle=-tilt, origin=g["H"], name=f"{B}_untilt")
        S.add("solid.move", bodies=[B], axis=[1, 0, 0], angle=180, origin=[0, 0, 0], translate=[0, 0, g["z_c"] + Z_PT],
              name=f"{B}_to_bed")
        S.add("body.print_face", body=B, point=[-20.0, -25.0, 0.0])
    return S


def sled_member(g, X, Y, Z):
    """the sled as built, point by point (numpy arrays in the sled frame): an independent model for its volume"""
    import numpy as np
    e1, e2, u, H = g["e1"], g["e2"], g["u"], g["H"]
    dx, dy, dz = X - H[0], Y - H[1], Z - H[2]
    qx = dx * e1[0] + dy * e1[1] + dz * e1[2]
    qy = dx * e2[0] + dy * e2[1] + dz * e2[2]
    qz = dx * u[0] + dy * u[1] + dz * u[2]
    qr = np.hypot(qx, qy)
    X0, X1, ys, yl, yi = g["X0"], g["X1"], g["y_side"], g["y_left"], g["y_int"]
    below_top = qz <= Z_PT
    m = (qz >= Z_PT - T_PLATE) & below_top & (X >= X0) & (X <= X1) & (Y >= ys) & (Y <= yl)
    m |= (qr <= BLOCK_R) & (qz >= Z_BU) & below_top
    for x0, x1, y0 in ((g["x_in"], X1, ys), (X0, -g["x_in"], ys), (X0, -g["x_in"], g["y_leg_l"])):
        inleg = (Y >= y0) & (Y <= y0 + LEG_W) & (X >= x0) & (X <= x1) & (Z >= 0) & below_top
        inleg &= (Z >= LEG_CH - (X - x0)) & (Z >= LEG_CH - (x1 - X))
        m |= inleg
    m |= (X >= X0) & (X <= X1) & (Y >= ys) & (Y <= ys + FENCE_T) & (Z >= FENCE_Z0) & below_top
    if g["wall_gap"] > 0:
        for b0, b1 in g["bumps"]:
            m |= (X >= b0) & (X <= b1) & (Y >= ys - g["wall_gap"]) & (Y <= ys) & (Z >= FENCE_Z0) & below_top
    m &= ~((np.abs(qx) <= POCKET_X / 2) & (np.abs(qy) <= POCKET_Y / 2) & (qz >= Z_GF))
    m &= ~((qr <= LEDGE_HOLE_D / 2) & (qz >= Z_LEDGE0 - 0.3) & (qz <= Z_GF + 0.3))
    m &= ~((qr <= NECK_HOLE_R) & (qz >= Z_BU - 1.0) & (qz <= Z_LEDGE0))
    m &= ~((qr >= GROOVE_R0) & (qr <= GROOVE_R1) & (qz <= Z_GROOVE1))
    for xe, sgn in ((X1, 1), (X0, -1)):
        depth = sgn * (X - (xe - sgn * NOTCH))          # 0 at the apex, NOTCH at the edge
        m &= ~((depth >= 0) & (np.abs(Y - yi) <= depth / 2))
    sx, sy = g["string"]
    m &= ~(np.hypot(X - sx, Y - sy) <= STRING_D / 2)
    return m


def sled_expected(tip_d, tilt=TILT, tilt_az=TILT_AZ, wall_gap=WALL_GAP, step=0.2):
    """volume by sampling sled_member on a grid; bounding box in use from the plate's corners"""
    import numpy as np
    g = sled_geom(tip_d, tilt, tilt_az, wall_gap)
    X0, X1 = g["X0"], g["X1"]
    y0, y1 = g["y_side"] - wall_gap, g["y_left"]
    corners = [(x, y) for x in (X0, X1) for y in (y0, y1)]
    z1 = max(g["z_top"](x, y) for x, y in corners)
    xs = np.arange(X0, X1, step) + step / 2
    ys = np.arange(y0, y1, step) + step / 2
    zs = np.arange(0.0, z1, step) + step / 2
    Xg, Yg = np.meshgrid(xs, ys, indexing="ij")
    n = 0
    for z in zs:
        n += sled_member(g, Xg, Yg, np.full(Xg.shape, z)).sum()
    return dict(volume=n * step ** 3, bbox_use=([X0, y0, 0.0], [X1, y1, z1]), g=g)


# ------------------------------------------------------------------ reference bodies for the clash check (in use)
def refs_steps(g):
    """Ref_SB_Motor (N20 gearbox, can and shaft), Ref_SB_Sweep (the circle the arms sweep), Ref_SB_Wall, Ref_SB_Floor"""
    S = Steps()
    M = "Ref_SB_Motor"
    S.add("solid.box", name="ref_sb_gearbox", operation="new", body_name=M, corner=[-N20_H / 2, -N20_W / 2, Z_GF],
          length=N20_H, width=N20_W, height=N20_GEAR)
    S.add("solid.cylinder", name="ref_sb_can", operation="join", targets=[M], base=[0, 0, Z_GF + N20_GEAR],
          diameter=N20_H, height=N20_LEN - N20_GEAR)
    for nm, y0 in (("ref_sb_can_flat0", N20_W / 2), ("ref_sb_can_flat1", -N20_W / 2 - 5)):
        S.add("solid.box", name=nm, operation="cut", targets=[M], corner=[-10, y0, Z_GF + N20_GEAR + 0.01], length=20,
              width=5, height=N20_LEN)
    S.add("solid.cylinder", name="ref_sb_shaft", operation="join", targets=[M], base=[0, 0, Z_PLUG1], diameter=SHAFT_D,
          height=SHAFT_LEN)
    S.add("solid.box", name="ref_sb_shaft_flat", operation="cut", targets=[M], corner=[-2, SHAFT_FLAT, Z_PLUG1 - 0.1],
          length=4, width=2, height=SHAFT_LEN - 0.2)
    _move_to_use(S, M, g)
    W = "Ref_SB_Sweep"
    rt = g["tip_r"]
    sec = [(0, 0), (rt, 0), (rt, arm_h(rt, rt)), (HUB_R, ARM_H0), (0, ARM_H0), (0, 0)]
    S.add("sketch.create", plane="XZ", name="ref_sb_sk_sweep")
    S.add("sketch.line", points=[[0, 1.0], [0, -4.0]], construction=True, ids=["ref_sb_sweep_axis"])
    S.add("sketch.line", points=[[round(r, 9), round(-z, 9)] for r, z in sec])
    S.add("sketch.finish")
    S.add("solid.revolve", sketch="ref_sb_sk_sweep", axis="ref_sb_sweep_axis", angle=360, operation="new", body_name=W,
          name="ref_sb_sweep")
    _move_to_use(S, W, g)
    S.add("solid.box", name="ref_sb_wall", operation="new", body_name="Ref_SB_Wall",
          corner=[-80, g["y_wall"] - 10, 0], length=160, width=10, height=60)
    S.add("solid.box", name="ref_sb_floor", operation="new", body_name="Ref_SB_Floor",
          corner=[-80, -80, -5], length=160, width=160, height=5)
    return S


def assembly_steps(tip_d, tilt=TILT, tilt_az=TILT_AZ, wall_gap=WALL_GAP, w=ARM_W):
    g = sled_geom(tip_d, tilt, tilt_az, wall_gap)
    S = Steps()
    S += sled_steps(tip_d, tilt, tilt_az, wall_gap, pose="use")
    S += brush_steps(tip_d, w, pose="use", g=g)
    S += adapter_steps(pose="use", g=g)
    S += refs_steps(g)
    return S, g


if __name__ == "__main__":
    for d in TIP_DS:
        e = brush_expected(d)
        print(f"{brush_name(d)}: volume {e['volume']:.1f} mm3, bbox {e['bbox']}, tip {tip_angle(d / 2):.1f} deg behind its root")
    e = brush_expected(TIP_D_WIDE, ARM_W_WIDE)
    print(f"{brush_name(TIP_D_WIDE, ARM_W_WIDE)}: volume {e['volume']:.1f} mm3")
    e = adapter_expected()
    print(f"{ADAPTER}: volume {e['volume']:.1f} mm3, bbox {e['bbox']}")
    for d in TIP_DS:
        g = sled_geom(d)
        print(f"{sled_name(d)}: z_c {g['z_c']:.3f}, preload {g['preload']:.2f}, tips Y {g['y_tips']:.2f}, wall {g['y_wall']:.2f},"
              f" side {g['y_side']:.2f}, intake {g['y_int']:.2f}, X {g['X0']:.2f}..{g['X1']:.2f}, legs from |X| {g['x_in']:.2f}")

import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json

B = "Base"
S = []          # command steps


def step(cmd, **p):
    S.append({"command": cmd, "params": p})


def sketch(name, plane="XY", offset=0.0):
    step("sketch.create", plane=plane, offset=offset, name="base_" + name)
    return "base_" + name


def finish():
    step("sketch.finish")


def path(start, segs):
    """Closed profile from start. segs: ('L', pt), ('A', centre, sweep_deg) or ('AT', centre, end_pt)."""
    cur = start
    for s in segs:
        if s[0] == "L":
            step("sketch.line", points=[list(cur), list(s[1])])
            cur = s[1]
        elif s[0] == "A":
            c, sw = s[1], s[2]
            a = radians(sw)
            dx, dy = cur[0] - c[0], cur[1] - c[1]
            nxt = (c[0] + dx * cos(a) - dy * sin(a), c[1] + dx * sin(a) + dy * cos(a))
            step("sketch.arc.center_point", center=list(c), start=list(cur), sweep=sw)
            cur = nxt
        else:
            c, e = s[1], s[2]
            a0 = degrees(atan2(cur[1] - c[1], cur[0] - c[0]))
            a1 = degrees(atan2(e[1] - c[1], e[0] - c[0]))
            sw = (a1 - a0 + 180) % 360 - 180
            step("sketch.arc.center_point", center=list(c), start=list(cur), sweep=sw)
            cur = e
    assert hypot(cur[0] - start[0], cur[1] - start[1]) < 1e-6, (cur, start)


def rect(x0, x1, y0, y1):
    step("sketch.line", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed=True)


def poly(pts):
    step("sketch.line", points=[list(p) for p in pts], closed=True)


def circle(c, d):
    step("sketch.circle.center", center=list(c), diameter=d)


def extrude(name, dist, op="join", direction="positive"):
    p = dict(distance=dist, operation=op, name="base_" + name, direction=direction)
    if op == "new":
        p["body_name"] = B
    else:
        p["targets"] = [B]
    step("solid.extrude", **p)


def feature(name, plane, z, dist, draw, op="join", direction="positive"):
    sketch(name, plane, z)
    draw()
    finish()
    extrude(name, dist, op, direction)


def ang(r, x):
    return degrees(acos(x / r))


def sector(r0, r1, half):
    P = lambda r, a: pol(r, a)
    path(P(r1, -half), [("A", (0, 0), 2 * half), ("L", P(r0, half)), ("A", (0, 0), -2 * half),
                        ("L", P(r1, -half))])


def wall_on_ray(a_deg, r0, r1, t=THIN):
    """Straight wall of thickness t centred on the radial line at a_deg, from r0 to r1 (origin-based)."""
    u = (cos(radians(a_deg)), sin(radians(a_deg)))
    n = (-u[1], u[0])
    h = t / 2
    P = lambda r, s: (r * u[0] + s * h * n[0], r * u[1] + s * h * n[1])
    poly([P(r0, -1), P(r1, -1), P(r1, 1), P(r0, 1)])


Z0, Z1 = Z_F, Z_DECK
H = Z1 - Z0
ORI = (0, 0)
X_REAR = -(BOX_X + BOX_T)       # -27.2, rear face of the rear wheel-box walls
RF = R_FR_OUT                   # 83.5: the rim that the nose parts are trimmed to
INS = INSERT_D
ZT = Z1 + 1.0                   # cut tops that must clear the wall tops

MARKS = []      # (label, number of steps so far): lets a checker build every prefix of the step list


def mark(label):
    MARKS.append((label, len(S)))
    if os.environ.get("BASE_MEASURE"):
        step("inspect.measure")


def trim_rect(x0, y0, y1, r=RF, name=None):
    """Rectangle from x0 out to the circle of radius r about the origin, Y y0..y1 (y0 < y1)."""
    xa, xb = sqrt(r * r - y0 * y0), sqrt(r * r - y1 * y1)
    path((x0, y0), [("L", (xa, y0)), ("AT", ORI, (xb, y1)), ("L", (x0, y1)), ("L", (x0, y0))])


def hole_up(name, pts, depth=INSERT_DEPTH, z=Z_GND, d=INS):
    feature(name, "XY", z, depth, lambda: [circle(p, d) for p in pts], op="cut")


def hole_down(name, pts, ztop, depth=INSERT_DEPTH, d=INS):
    feature(name, "XY", ztop, depth, lambda: [circle(p, d) for p in pts], op="cut", direction="negative")


def offset_line(pts, t):
    """Offset an open polyline by t to its +X side (mitred); returns the offset points."""
    n = len(pts)
    lines = []
    for i in range(n - 1):
        dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        L = hypot(dx, dy)
        nx, ny = dy / L, -dx / L               # right-hand normal
        if nx < 0 or (abs(nx) < 1e-9 and ny < 0):
            nx, ny = -nx, -ny
        lines.append(((pts[i][0] + t * nx, pts[i][1] + t * ny), (dx, dy)))
    out = [lines[0][0]]
    for i in range(1, n - 1):
        (p, d), (q, e) = lines[i - 1], lines[i]
        det = d[0] * (-e[1]) - d[1] * (-e[0])
        s = ((q[0] - p[0]) * (-e[1]) - (q[1] - p[1]) * (-e[0])) / det
        out.append((p[0] + s * d[0], p[1] + s * d[1]))
    p, d = lines[-1]
    out.append((p[0] + d[0], p[1] + d[1]))
    return out


def steps():
    global S
    S = []
    MARKS.clear()
    yf = chord_y(R_OUT, X_REAR)
    af = degrees(atan2(yf, X_REAR))          # ~111.3 deg

    # 1. floor: one outline: R_OUT for -27.2 <= X <= 27.2, R_FR_OUT ahead of X = 27.2,
    #    plus the corridor strip back to BULK_X0
    a1 = ang(R_OUT, BUMP_ZONE_X)
    aF = ang(RF, BUMP_ZONE_X)
    yo, yF = chord_y(R_OUT, BUMP_ZONE_X), chord_y(RF, BUMP_ZONE_X)
    feature("floor", "XY", Z_GND, Z_F - Z_GND, lambda: path(
        (BULK_X0, -COR_Y1), [("L", (X_REAR, -COR_Y1)), ("L", (X_REAR, -yf)),
                             ("A", ORI, af - a1), ("L", (BUMP_ZONE_X, -yF)),
                             ("A", ORI, 2 * aF), ("L", (BUMP_ZONE_X, yo)),
                             ("A", ORI, af - a1), ("L", (X_REAR, COR_Y1)),
                             ("L", (BULK_X0, COR_Y1)), ("L", (BULK_X0, -COR_Y1))]),
            op="new")
    mark("1a floor")

    def cuts():
        rect(-BOX_X, BOX_X, BR_Y1, R_OUT + 3)                 # wheel slots
        rect(-BOX_X, BOX_X, -R_OUT - 3, -BR_Y1)
    feature("wheelslots", "XY", Z_GND - 0.5, Z_F - Z_GND + 1.0, cuts, op="cut")
    mark("1b wheel slots")
    feature("cuphole", "XY", Z_GND - 0.5, Z_F - Z_GND + 1.0, lambda: circle(CYC_C, 2 * CYC_R), op="cut")
    mark("1c cup hole")

    # 2. corridor walls, bulkhead
    def corr():
        for s in (1, -1):
            a, b = sorted((s * COR_Y0, s * COR_Y1))
            rect(BULK_X0, CH_X0, a, b)
    feature("corridor", "XY", Z0, H, corr)
    mark("2a corridor walls")
    feature("bulkhead", "XY", Z0, H, lambda: rect(BULK_X0, BULK_X1, -COR_Y1, COR_Y1))
    mark("2b bulkhead")

    # 3. wheel-box end walls out to the rim
    def endwalls():
        for sx in (1, -1):
            for sy in (1, -1):
                xa, xb = sorted((sx * BOX_X, sx * (BOX_X + BOX_T)))
                ya, yb_ = chord_y(R_OUT, xa), chord_y(R_OUT, xb)
                path((xa, sy * COR_Y1), [("L", (xb, sy * COR_Y1)), ("L", (xb, sy * yb_)),
                                         ("AT", ORI, (xa, sy * ya)), ("L", (xa, sy * COR_Y1))])
    feature("endwalls", "XY", Z0, H, endwalls)
    mark("3 wheel-box end walls")

    # 4. front plates, U slots, cradles, channels, cap bosses with insert holes
    for s, nm in ((1, "L"), (-1, "R")):
        step("solid.box", operation="join", targets=[B], name="base_plate" + nm,
             center=[0, s * (BR_Y0 + BR_Y1) / 2, (Z0 + BR_Z1) / 2],
             length=2 * BOX_X, width=BR_Y1 - BR_Y0, height=BR_Z1 - Z0)
    mark("4a front plates")
    zt = BR_Z1 + 1.0
    hw = SHAFT_SLOT_W / 2
    for s, nm in ((1, "L"), (-1, "R")):
        off = BR_Y0 - 1.0 if s > 0 else -(BR_Y1 + 1.0)

        def slot():
            path((-hw, -zt), [("L", (-hw, -AXLE_Z)), ("A", (0, -AXLE_Z), -180),
                              ("L", (hw, -zt)), ("L", (-hw, -zt))])
        feature("uslot" + nm, "XZ", off, BR_Y1 - BR_Y0 + 2.0, slot, op="cut")
    mark("4b U slots")
    for s, nm in ((1, "L"), (-1, "R")):
        ya, yb = sorted((s * M_Y0, s * BR_Y0))
        step("solid.box", operation="join", targets=[B], name="base_cradle" + nm,
             corner=[-CRADLE_XO, ya, Z0], length=2 * CRADLE_XO, width=yb - ya, height=CRADLE_Z1 - Z0)
    mark("4c cradle blocks")
    for s, nm in ((1, "L"), (-1, "R")):     # channel: full length of the block, ends at the plate face
        ya, yb = sorted((s * (M_Y0 - 0.5), s * BR_Y0))
        feature("channel" + nm, "XY", CRADLE_Z0, CRADLE_Z1 + 1.0 - CRADLE_Z0,
                lambda: rect(-CRADLE_X, CRADLE_X, ya, yb), op="cut")
    mark("4d cradle channels")
    for s_, nm in ((1, "L"), (-1, "R")):
        ya, yb = sorted((s_ * LUG_Y0, s_ * LUG_Y1))
        feature("lugs" + nm, "XY", CRADLE_Z0, LUG_Z1 - CRADLE_Z0,
                lambda: [rect(sx * LUG_X0 if sx > 0 else -CRADLE_X, CRADLE_X if sx > 0 else -LUG_X0, ya, yb)
                         for sx in (1, -1)])
    mark("4d2 stop lugs")
    for s, nm in ((1, "L"), (-1, "R")):
        ya, yb = sorted((s * CAP_BOSS_Y0, s * CAP_BOSS_Y1))
        feature("capbosses" + nm, "XY", Z0, CRADLE_Z1 - Z0, lambda: [
            rect(sx * CAP_BOSS_X0 if sx > 0 else -CAP_BOSS_X1, sx * CAP_BOSS_X1 if sx > 0 else -CAP_BOSS_X0, ya, yb)
            for sx in (1, -1)])
    mark("4e cap bosses")
    hole_down("capholes", [(sx * CAP_SCREW[0], sy * CAP_SCREW[1]) for sx in (1, -1) for sy in (1, -1)], CRADLE_Z1)
    mark("4f cap insert holes")

    # 5. corner bosses, insert holes, guard holes from below, dowel holes, magnet pockets
    def bosses():
        for sx in (1, -1):
            for sy in (1, -1):
                xa, xb = sorted((sx * BOSS_X0, sx * BOSS_X1))
                ya, yb_ = sorted((sy * BOSS_Y0, sy * BOSS_Y1))
                rect(xa, xb, ya, yb_)
    feature("bosses", "XY", Z0, H, bosses)
    mark("5a corner bosses")
    hole_down("bossholes", [(sx * BOSS[0], sy * BOSS[1]) for sx in (1, -1) for sy in (1, -1)], Z1)
    mark("5b corner insert holes (top)")
    hole_up("guardholes_a", [(BOSS[0], sy * BOSS[1]) for sy in (1, -1)])
    mark("5c guard insert holes (below)")
    off = X_REAR - 0.5
    feature("dowels", "YZ", off, DOWEL_HOLE_DEPTH + 0.5,
            lambda: [circle((s * PIN_Y, PIN_Z), DOWEL_HOLE_D) for s in (1, -1)], op="cut")
    mark("5d dowel holes")
    feature("magnets", "YZ", off, MAG_DEPTH + 0.5,
            lambda: [circle((s * MAG_Y, MAG_Z), MAG_D) for s in (1, -1)], op="cut")
    mark("5e magnet pockets")

    # 6. front wall (X >= 26)
    ao, ai = ang(R_FR_OUT, BOX_X), ang(R_FR_IN, BOX_X)
    feature("frontwall", "XY", Z0, H, lambda: path(
        pol(R_FR_OUT, -ao), [("A", ORI, 2 * ao), ("L", pol(R_FR_IN, ai)), ("A", ORI, -2 * ai),
                             ("L", pol(R_FR_OUT, -ao))]))
    mark("6 front wall")

    # 7. cyclone ring about CYC_C, then the inlet cut (ring material only)
    def ring():
        circle(CYC_C, 2 * CYC_RO)
        circle(CYC_C, 2 * CYC_R)
    feature("ring", "XY", Z0, H, ring)
    mark("7a ring")
    feature("inlet", "XY", CYC_IN_Z0, ZT - CYC_IN_Z0,
            lambda: rect(CYC_C[0], CYC_IN_X1, CYC_IN_Y0, CYC_IN_Y1), op="cut")
    mark("7b ring inlet")

    # 8. inlet duct
    feature("ductouter", "XY", Z0, Z_SEAL1 - Z0, lambda: rect(CYC_C[0], CH_X0, CYC_IN_Y0 - 1.6, CYC_IN_Y0))
    mark("8a duct outer wall")
    feature("ductinner", "XY", Z0, Z_SEAL1 - Z0, lambda: rect(DUCT_IN_X0, CH_X0, CYC_IN_Y1, CYC_IN_Y1 + THIN))
    mark("8b duct inner wall")
    feature("ductfloor", "XY", DUCT_FLOOR_Z0, DUCT_FLOOR_Z1 - DUCT_FLOOR_Z0,
            lambda: rect(CYC_C[0], CH_XR, CYC_IN_Y0, CYC_IN_Y1))
    mark("8c duct floor")
    feature("ductfloortrim", "XY", DUCT_FLOOR_Z0 - 0.2, DUCT_FLOOR_Z1 - DUCT_FLOOR_Z0 + 0.4,
            lambda: circle(CYC_C, 2 * CYC_R), op="cut")
    mark("8d duct floor trim")
    hole_up("ductvent", [VENT], depth=Z_F - Z_GND + 0.4, z=Z_GND - 0.2, d=VENT_D)
    mark("8e vent under the duct floor")

    # 9. roll chamber and collector: one constant section along Y
    co = chamber_outer()
    feature("chshell", "XZ", CH_Y0O, CH_Y1O - CH_Y0O, lambda: poly([(x, -z) for x, z in co]))
    mark("9a chamber shell")
    step("solid.box", operation="join", targets=[B], name="base_chrear",
         corner=[CH_XR, CH_Y0O, Z0], length=THIN, width=COR_Y1 - CH_Y0O, height=Z_SEAL1 - Z0)
    mark("9b rear wall")
    step("solid.box", operation="cut", targets=[B], name="base_chendtrim",
         corner=[CH_XR - 0.1, CH_Y0O - 0.1, Z_SEAL1], length=THIN + 0.2, width=-COR_Y1 - CH_Y0O + 0.1,
         height=ZT - Z_SEAL1)
    mark("9c -Y wheel-box end wall cut down")
    feature("chblock", "XY", Z0, CH_BLOCK_Z1 - Z0, lambda: trim_rect(CH_XR, CH_BLOCK_Y0, CH_Y0O, r=RF, name=None))
    mark("9d end block")
    ci = chamber_inner()
    feature("chair", "XZ", CH_Y0, CH_Y1 - CH_Y0, lambda: poly([(x, -z) for x, z in ci]), op="cut")
    mark("9e air space")
    step("solid.box", operation="cut", targets=[B], name="base_ductopen",
         corner=[CH_XR - 0.5, CYC_IN_Y0, DUCT_FLOOR_Z1], length=2.0, width=CYC_IN_Y1 - CYC_IN_Y0,
         height=53.0 - DUCT_FLOOR_Z1)
    mark("9f duct opening")

    def arch(hwid):
        path((ROLL_X - hwid, -5.0), [("L", (ROLL_X - hwid, -ROLL_Z)), ("A", (ROLL_X, -ROLL_Z), 180),
                                     ("L", (ROLL_X + hwid, -5.0)), ("L", (ROLL_X - hwid, -5.0))])
    feature("shaftslot", "XZ", CH_Y1 - 0.1, CH_Y1O - CH_Y1 + 0.2, lambda: arch(RM_SLOT), op="cut")
    mark("9g shaft slot")
    feature("rodslot", "XZ", ROD_SLOT_Y0 - 0.1, CH_Y0 - ROD_SLOT_Y0 + 0.1, lambda: arch(1.65), op="cut")
    mark("9h rod slot")
    hole_up("guardhole_b", [(33.0, -61.5)])
    mark("9i guard insert hole (below)")

    # 11. debris mouth and raised nose floor
    step("solid.box", operation="cut", targets=[B], name="base_mouth",
         corner=[MOUTH_X0, CH_Y0, 5.0], length=90.0 - MOUTH_X0, width=CH_Y1 - CH_Y0, height=MOUTH_Z1 - 5.0)
    mark("11a mouth cut")
    feature("nosefloor", "XY", MOUTH_Z1, NOSE_Z1 - MOUTH_Z1, lambda: trim_rect(CH_XF, -57.2, 38.2, r=RF))
    mark("11b raised floor")
    feature("mouthsides", "XY", Z_GND, NOSE_Z1 - Z_GND, lambda: (trim_rect(CH_XF, -57.2, -56.0, r=RF),
                                                                trim_rect(CH_XF, 37.0, 38.2, r=RF)))
    mark("11c mouth side walls")
    feature("fins", "XY", Z_GND, MOUTH_Z1 - Z_GND,
            lambda: [trim_rect(MOUTH_X0, y - THIN / 2, y + THIN / 2, r=RF) for y in FIN_Y])
    mark("11d fins")
    step("solid.cylinder", operation="join", targets=[B], name="base_glidepillar",
         base=[GLIDE_F[0], GLIDE_F[1], Z_GND], diameter=GLIDE_PILLAR_D, height=GLIDE_PILLAR_Z1 - Z_GND)
    mark("11e glide pillar")
    hole_up("glidehole", [GLIDE_F], depth=5.5, d=GLIDE_HOLE_D)
    mark("11f glide hole")

    def cliffs():
        for s in (1, -1):
            circle(pol(CLIFF_R, s * CLIFF_A), CLIFF_D)
        circle(CLIFF_C, CLIFF_D)
    feature("cliffs", "XY", MOUTH_Z1 - 0.5, NOSE_Z1 - MOUTH_Z1 + 1.0, cliffs, op="cut")
    mark("11g drop-sensor windows")

    # 12. roll motor pocket
    xa_, xb2 = RM_X0 - THIN, RM_X1 + THIN
    yb_ = RM_Y1 + THIN
    assert hypot(xb2, yb_) <= R_FR_OUT, "motor block corner outside the front wall: trim needed"
    step("solid.box", operation="join", targets=[B], name="base_rmblock",
         corner=[xa_, CH_Y1O, Z0], length=xb2 - xa_, width=yb_ - CH_Y1O, height=RM_Z1 + THIN - Z0)
    mark("12a motor block")
    step("solid.box", operation="cut", targets=[B], name="base_rmpocket",
         corner=[RM_X0, CH_Y1O, 5.0], length=RM_X1 - RM_X0, width=RM_Y1 - CH_Y1O, height=RM_Z1 - 5.0)
    mark("12b motor pocket")
    step("solid.box", operation="cut", targets=[B], name="base_rmnotch",
         corner=[ROLL_X - 3.0, 60.0, 19.0], length=6.0, width=5.0, height=1.5)
    mark("12c wire notch")
    for sd, nm in ((-1, "L"), (1, "R")):
        xw = RM_X0 if sd < 0 else RM_X1          # inner face of the wall
        xo = xw + sd * THIN                      # outer face
        sx0, sx1 = sorted((xw - sd * 0.1, xo + sd * 0.1))
        step("solid.box", operation="cut", targets=[B], name="base_snapslit1" + nm,
             corner=[sx0, SNAP_Y0 - SNAP_SLIT, 5.0], length=sx1 - sx0, width=SNAP_SLIT, height=SNAP_Z1 - 5.0)
        step("solid.box", operation="cut", targets=[B], name="base_snapslit2" + nm,
             corner=[sx0, SNAP_Y1, 5.0], length=sx1 - sx0, width=SNAP_SLIT, height=SNAP_Z1 - 5.0)
        mark("12d slits " + nm)
        rx0, rx1 = sorted((xo, xo + sd * SNAP_SLIT))
        step("solid.box", operation="cut", targets=[B], name="base_snaprelief" + nm,
             corner=[rx0, SNAP_Y0 - SNAP_SLIT, 5.0], length=rx1 - rx0,
             width=SNAP_Y1 + SNAP_SLIT - (SNAP_Y0 - SNAP_SLIT), height=7.7 - 5.0)
        mark("12e relief " + nm)
        bp = snap_barb(sd)
        feature("snapbarb" + nm, "XZ", SNAP_Y0, SNAP_Y1 - SNAP_Y0, lambda: poly([(x, -z) for x, z in bp]))
        mark("12f barb " + nm)

    # 13. guard boss
    step("solid.cylinder", operation="join", targets=[B], name="base_gboss",
         base=[GUARD_BOSS[0], GUARD_BOSS[1], Z0], diameter=INSERT_BOSS_D, height=16.0 - Z0)
    mark("13a guard boss")
    hole_up("guardhole_c", [GUARD_BOSS])
    mark("13b guard boss insert hole")

    # 14. cup magnet bosses
    for s, nm in ((1, "a"), (-1, "b")):
        step("solid.cylinder", operation="join", targets=[B], name="base_cupboss" + nm,
             base=[CYC_C[0], s * CUP_MAG_Y, Z0], diameter=CUP_MAG_BOSS_D, height=CUP_MAG_BOSS_Z1 - Z0)
    mark("14a cup magnet bosses")
    hole_up("cupmagnets", [(CYC_C[0], s * CUP_MAG_Y) for s in (1, -1)], depth=MAG_DEPTH, d=MAG_D)
    mark("14b cup magnet pockets")

    # 15. bumper keyholes through the front wall
    def keyholes():
        for s in (1, -1):
            a, b = sorted((s * BUMP_SLOT_Y0, s * BUMP_SLOT_Y1))
            rect(a, b, BUMP_SLOT_Z0, BUMP_SLOT_Z1)
            a, b = sorted((s * BUMP_SLOT_YW, s * BUMP_SLOT_Y1))
            rect(a, b, BUMP_SLOT_Z1, BUMP_SLOT_Z2)
    feature("keyholes", "YZ", BUMP_SLOT_X0, 76.0 - BUMP_SLOT_X0, keyholes, op="cut")
    mark("15 bumper keyholes")

    # 16. lip notches in the top of the front wall
    def notches():
        for a in BUMP_LIP_A:
            a0, a1_ = arc_span(NOTCH_W, R_FR_IN, a)
            path(pol(81.0, a0), [("L", pol(84.5, a0)), ("A", ORI, a1_ - a0), ("L", pol(81.0, a1_)),
                                 ("A", ORI, a0 - a1_)])
    feature("lipnotches", "XY", NOTCH_Z0, ZT - NOTCH_Z0, notches, op="cut")
    mark("16 lip notches")

    # 17. flange recess
    feature("recess", "XY", RING_Z1, ZT + 1.0 - RING_Z1, lambda: circle(CYC_C, 2 * CYC_RO), op="cut")
    mark("17 flange recess")

    step("body.print_face", body=B, point=[0.0, 60.0, Z_GND])
    return S


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "build", "base.json")
    with open(out, "w") as f:
        json.dump(steps(), f, indent=1)
    print(len(S), "steps ->", out)

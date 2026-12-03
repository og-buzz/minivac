import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
import json
from math import atan, acos

B = "Top"
Z0 = Z_DECK                    # 52 underside of the deck plate
H_UP = Z_FANTOP - Z_INLET      # 19.9 outer wall, bosses
H_S = Z_SEAL2 - Z_INLET        # 19.4 scroll and channel walls
T = THIN
R_END = 0.5 * (R_UP_IN + R_UP)  # channel walls end in the outer wall (on its mid line)
YA0, YA1 = SCROLL_R0 - T, SCROLL_R0   # wall A (tongue side) 34 .. 35.2 (material outside the air)
YB0 = SCROLL_R1                       # wall B air side at the scroll end, 45.2
CA = 1.0 / cos(atan(EXIT_SLOPE))      # vertical offset giving T perpendicular thickness on the slope
PORT_Z0, PORT_Z1 = Z_INLET + 1.0, 72.0
PORT_Y0 = SCROLL_R0 + 0.5
PORT_XI = -60.0                       # inner edge of the port cutter (in the air, clear of the walls)
WIN_Z = 64.0
NOTCH_Z0 = 70.0
NX0 = FAN_C[0] + scroll_r((0.0 - SCROLL_A0) % 360.0) - 1.5      # wire notch spans the scroll wall at 0 deg
NX1 = FAN_C[0] + scroll_out(0.0) + 1.5
PADS = [(sx * BOSS[0], sy * BOSS[1]) for sx in (1, -1) for sy in (1, -1)]


def TRAY_NOTCHES():
    """Six wire notches (6 wide, Z 58..top) in the wall facing the fan, 2 mm in from each end of that wall.
    Returns {name: (x, y, length_x, width_y)} corner boxes covering the wall thickness plus 0.5 each side."""
    out = {}
    (ax0, ax1, ay0, ay1), (bx0, bx1, by0, by1), (cx0, cx1, cy0, cy1) = tray_rects()
    for nm, (x0, x1, y0, y1) in (("A", (ax0, ax1, ay0, ay1)),):
        for k, xs in enumerate((x0 - T + 2.0, x1 + T - 2.0 - 6.0)):
            out[f"A{k}"] = (xs, y0 - T - 0.5, 6.0, T + 1.0)
    for k, xs in enumerate((bx0 - T + 2.0, bx1 + T - 2.0 - 6.0)):
        out[f"B{k}"] = (xs, by1 - 0.5, 6.0, T + 1.0)          # B's fan-facing wall is its +Y wall (by1..by1+T)
    for k, ys in enumerate((cy0 - T + 2.0, cy1 + T - 2.0 - 6.0)):
        out[f"C{k}"] = (cx1 - 0.5, ys, T + 1.0, 6.0)          # C's fan-facing wall is its +X wall
    return out


def end_on_circle(f, r=None):
    """(x, f(x)) with x < -35.5 where the line y = f(x) meets the circle r (default R_END)."""
    r = R_END if r is None else r
    lo, hi = -90.0, -35.5
    for _ in range(80):
        m = 0.5 * (lo + hi)
        if hypot(m, f(m)) > r:
            lo = m
        else:
            hi = m
    return (lo, f(lo))


def yb_air(x):
    return exit_outer_y(x)


def port_pts():
    """Port cutter plan polygon: from the inner wall's air side + 0.5 to the outer wall's air side - 0.5."""
    return [(-90.0, PORT_Y0), (PORT_XI, PORT_Y0), (PORT_XI, yb_air(PORT_XI) - 0.5), (-90.0, yb_air(-90.0) - 0.5)]


def steps():
    S = []

    def add(cmd, **p):
        S.append({"command": cmd, "params": p})

    def sk(name, z=None):
        add("sketch.create", plane="XY", offset=z, name="Top_sk_" + name)

    def cut(name, kind, **p):
        add("solid." + kind, operation="cut", targets=[B], name="Top_" + name, **p)

    # ---- 1 deck plate and what goes through it
    # one outline: disc R_OUT where X <= BUMP_ZONE_X, disc R_UP where X >= BUMP_ZONE_X
    sk("plate", Z0)
    xz = BUMP_ZONE_X
    yo, yu = sqrt(R_OUT ** 2 - xz ** 2), sqrt(R_UP ** 2 - xz ** 2)
    add("sketch.arc.center_point", center=[0, 0], start=[xz, yo], end=[xz, -yo])          # big arc round the back, counter-clockwise
    add("sketch.line", points=[[xz, -yo], [xz, -yu]])
    add("sketch.arc.center_point", center=[0, 0], start=[xz, -yu], end=[xz, yu])          # small arc round the front
    add("sketch.line", points=[[xz, yu], [xz, yo]])
    add("sketch.finish")
    add("solid.extrude", distance=T_DECK, operation="new", body_name=B, name="Top_plate")

    sk("eye", Z0)
    add("sketch.circle.center", center=list(FAN_C), diameter=EYE_D)
    add("sketch.finish")
    add("solid.extrude", distance=T_DECK, operation="cut", targets=[B], name="Top_eye")

    sk("slots", Z0)
    for s in (1, -1):
        a, b = sorted((s * MOTOR_SLOT_Y0, s * MOTOR_SLOT_Y1))
        add("sketch.line", points=[[-MOTOR_SLOT_X, a], [MOTOR_SLOT_X, a], [MOTOR_SLOT_X, b], [-MOTOR_SLOT_X, b]], closed=True)
    add("sketch.finish")
    add("solid.extrude", distance=T_DECK, operation="cut", targets=[B], name="Top_slots")

    sk("wireslots", Z0)
    for s in (1, -1):
        a, b = sorted((s * WIRE_Y0, s * WIRE_Y1))
        add("sketch.line", points=[[WIRE_X0, a], [WIRE_X1, a], [WIRE_X1, b], [WIRE_X0, b]], closed=True)
    add("sketch.finish")
    add("solid.extrude", distance=T_DECK, operation="cut", targets=[B], name="Top_wireslots")

    # screw pads, then countersunk holes from the pad tops through pad and deck
    sk("pads", Z_INLET)
    for p in PADS:
        add("sketch.circle.center", center=list(p), diameter=DECK_PAD_D)
    add("sketch.finish")
    add("solid.extrude", distance=DECK_PAD_T, operation="join", targets=[B], name="Top_pads")
    sk("m3", Z_INLET + DECK_PAD_T)
    for p in PADS:
        add("sketch.point", point=list(p))
    add("sketch.finish")
    add("solid.hole", sketch="Top_sk_m3", diameter=SCREW_D, type="countersink", cs_diameter=CS_D, cs_angle=90,
        depth=T_DECK + DECK_PAD_T, targets=[B], name="Top_m3_holes")

    # ---- 2 outer wall
    sk("wall", Z_INLET)
    add("sketch.circle.center", center=[0, 0], radius=R_UP)
    add("sketch.circle.center", center=[0, 0], radius=R_UP_IN)
    add("sketch.finish")
    add("solid.extrude", distance=H_UP, operation="join", targets=[B], name="Top_outer_wall")

    # ---- 3 scroll wall: closed band between the curve and the curve + 1.2, to Z_SEAL2
    inner, outer = scroll_pts(72, 0.0), scroll_pts(72, T)
    sk("scroll", Z_INLET)
    add("sketch.spline.fit_point", points=[list(p) for p in inner])
    add("sketch.spline.fit_point", points=[list(p) for p in outer])
    add("sketch.line", points=[list(inner[0]), list(outer[0])])
    add("sketch.line", points=[list(inner[-1]), list(outer[-1])])
    add("sketch.finish")
    add("solid.extrude", distance=H_S, operation="join", targets=[B], name="Top_scroll_wall")
    # the first few mm of the band past the tongue (x < FAN_C x) would cross the channel air: trim
    cut("channel_trim", "box", corner=[-70.0, YA1, Z_INLET], length=70.0 + FAN_C[0], width=YB0 - YA1, height=H_S + 1.0)

    # ---- 4 exit channel walls (material outside the air)
    xa0, ya0 = end_on_circle(lambda x: YA0)
    xa1, ya1 = end_on_circle(lambda x: YA1)
    quadA = [(FAN_C[0], YA1), (xa1, ya1), (xa0, ya0), (FAN_C[0], YA0)]
    pa = end_on_circle(yb_air)
    pb = end_on_circle(lambda x: yb_air(x) + CA * T)
    quadB = [(FAN_C[0], YB0), (EXIT_DIV_X, YB0), pa, pb, (EXIT_DIV_X, YB0 + T), (FAN_C[0], YB0 + T)]
    for nm, q in (("A", quadA), ("B", quadB)):
        sk("channel_" + nm, Z_INLET)
        add("sketch.line", points=[list(p) for p in q], closed=True)
        add("sketch.finish")
        add("solid.extrude", distance=H_S, operation="join", targets=[B], name="Top_channel_" + nm)

    # ---- 5 exhaust port through the outer wall, whole channel end
    sk("port", PORT_Z0)
    add("sketch.line", points=[list(p) for p in port_pts()], closed=True)
    add("sketch.finish")
    add("solid.extrude", distance=PORT_Z1 - PORT_Z0, operation="cut", targets=[B], name="Top_port")

    # ---- 6 lid bosses with insert holes from the top
    sk("bosses", Z_INLET)
    for p in lid_bosses():
        add("sketch.circle.center", center=list(p), diameter=LID_BOSS_D)
    add("sketch.finish")
    add("solid.extrude", distance=H_UP, operation="join", targets=[B], name="Top_lid_bosses")
    sk("inserts", Z_FANTOP)
    for p in lid_bosses():
        add("sketch.point", point=list(p))
    add("sketch.finish")
    add("solid.hole", sketch="Top_sk_inserts", diameter=INSERT_D, type="simple", depth=INSERT_DEPTH, targets=[B],
        name="Top_lid_inserts")

    # ---- 7 cell trays: wall THIN round the outside of each inner rectangle, Z Z_INLET..TRAY_Z1
    TRAY_H = TRAY_Z1 - Z_INLET
    for nm, (x0, x1, y0, y1) in zip("ABC", tray_rects()):
        oy1 = y1 + T + (0.6 if nm == "C" else 0.0)    # tray C's +Y end wall runs 0.6 into channel wall A
        sk("tray_" + nm, Z_INLET)
        add("sketch.line", points=[[x0 - T, y0 - T], [x1 + T, y0 - T], [x1 + T, oy1], [x0 - T, oy1]], closed=True)
        add("sketch.line", points=[[x0, y0], [x1, y0], [x1, y1], [x0, y1]], closed=True)
        add("sketch.finish")
        add("solid.extrude", distance=TRAY_H, operation="join", targets=[B], name="Top_tray_" + nm)
    for nm, (cx, cy, w, dd) in TRAY_NOTCHES().items():
        cut("tray_notch_" + nm, "box", corner=[cx, cy, 58.0], length=w, width=dd, height=TRAY_Z1 + 1.0 - 58.0)

    # ---- 8 board bosses with insert holes 5.5 deep
    sk("pcbbosses", Z_INLET)
    for p in PCB_BOSS:
        add("sketch.circle.center", center=list(p), diameter=INSERT_BOSS_D)
    add("sketch.finish")
    add("solid.extrude", distance=PCB_BOSS_Z1 - Z_INLET, operation="join", targets=[B], name="Top_pcb_bosses")
    sk("pcbinserts", PCB_BOSS_Z1)
    for p in PCB_BOSS:
        add("sketch.point", point=list(p))
    add("sketch.finish")
    add("solid.hole", sketch="Top_sk_pcbinserts", diameter=INSERT_D, type="simple", depth=5.5, targets=[B],
        name="Top_pcb_inserts")

    # ---- 9 windows (each limited so that it removes outer-wall material only)
    cut("camera_window", "cylinder", base=[70.0, 0.0, WIN_Z], axis="X", diameter=9.0, height=18.0)
    cut("distance_window", "box", corner=[70.0, -25.0, WIN_Z - 3.0], length=18.0, width=10.0, height=6.0)
    cut("side_window", "box", corner=[-5.0, -88.0, WIN_Z - 3.0], length=10.0, width=10.0, height=6.0)
    u = pol(1.0, JACK_A)
    b = pol(78.0, JACK_A)
    cut("jack_hole", "cylinder", base=[b[0], b[1], 63.0], axis=[u[0], u[1], 0.0], diameter=8.2, height=9.0)

    # ---- 10 wire notch in the top of the scroll wall at 0 deg
    cut("wire_notch", "box", corner=[NX0, -1.5, NOTCH_Z0], length=NX1 - NX0, width=3.0, height=Z_FANTOP + 1.0 - NOTCH_Z0)

    add("body.print_face", body=B, point=[60.0, 0.0, Z0])
    return S


def expected_volume():
    """Independent figure: height field on a grid (walls, bosses, trays, pads) less analytic holes and openings."""
    import numpy as np
    h = 0.1
    G = 88.0
    ax = np.arange(-G, G, h) + h / 2
    X, Y = ax[None, :], ax[:, None]
    R = np.hypot(X, Y)
    Hf = np.zeros(R.shape)                 # height above Z_INLET
    wall = (R >= R_UP_IN) & (R <= R_UP)
    dx, dy = X - FAN_C[0], Y - FAN_C[1]
    rr = np.hypot(dx, dy)
    phi = (np.degrees(np.arctan2(dy, dx)) - SCROLL_A0) % 360.0
    rs = SCROLL_R0 + (SCROLL_R1 - SCROLL_R0) * phi / 360.0
    band = (rr >= rs) & (rr <= rs + T)
    band &= ~((X >= -70) & (X <= FAN_C[0]) & (Y > YA1) & (Y < YB0))
    band &= (R < R_UP_IN)
    chA = (X <= FAN_C[0]) & (R <= R_END) & (Y >= YA0) & (Y <= YA1)
    yair = np.where(X < EXIT_DIV_X, SCROLL_R1 + EXIT_SLOPE * (EXIT_DIV_X - X), SCROLL_R1)
    chB = (X <= FAN_C[0]) & (R <= R_END) & (Y >= yair) & (Y <= yair + np.where(X < EXIT_DIV_X, CA * T, T))
    Hf[band | chA | chB] = H_S
    Hf[wall] = H_UP
    for p in lid_bosses():
        Hf[np.hypot(X - p[0], Y - p[1]) <= LID_BOSS_D / 2] = H_UP
    for p in PCB_BOSS:
        m = np.hypot(X - p[0], Y - p[1]) <= INSERT_BOSS_D / 2
        Hf[m] = np.maximum(Hf[m], PCB_BOSS_Z1 - Z_INLET)
    for nm, (x0, x1, y0, y1) in zip("ABC", tray_rects()):
        e = 0.6 if nm == "C" else 0.0
        m = (X >= x0 - T) & (X <= x1 + T) & (Y >= y0 - T) & (Y <= y1 + T + e) & ~((X > x0) & (X < x1) & (Y > y0) & (Y < y1))
        m &= (R <= R_UP)
        Hf[m] = np.maximum(Hf[m], TRAY_Z1 - Z_INLET)
    for p in PADS:
        m = np.hypot(X - p[0], Y - p[1]) <= DECK_PAD_D / 2
        Hf[m] = np.maximum(Hf[m], DECK_PAD_T)
    v = Hf.sum() * h * h
    # holes in the bosses / pads: inserts
    v -= 8 * pi * (INSERT_D / 2) ** 2 * INSERT_DEPTH + 4 * pi * (INSERT_D / 2) ** 2 * 5.5
    # six tray notches, each 6 wide x 5 (Z 58..63) x T through a straight wall
    v -= 6 * 6.0 * (TRAY_Z1 - 58.0) * T
    # port: wall inside the polygon, Z PORT_Z0..PORT_Z1
    pp = port_pts()
    sl = (pp[3][1] - pp[2][1]) / (pp[3][0] - pp[2][0])
    top = pp[2][1] + sl * (X - pp[2][0])
    portm = wall & (X >= -90) & (X <= PORT_XI) & (Y >= PORT_Y0) & (Y <= top)
    v -= portm.sum() * h * h * (PORT_Z1 - PORT_Z0)

    def opening(pred, z0, z1, dz=0.05):
        tot = 0.0
        for z in np.arange(z0 + dz / 2, z1, dz):
            tot += (wall & pred(X, Y, z)).sum() * h * h * dz
        return tot

    v -= opening(lambda Xs, Ys, z: (Xs >= 70) & (Ys ** 2 + (z - WIN_Z) ** 2 <= 4.5 ** 2), WIN_Z - 4.5, WIN_Z + 4.5)
    v -= opening(lambda Xs, Ys, z: (Xs >= 70) & (Ys >= -25) & (Ys <= -15), WIN_Z - 3, WIN_Z + 3)
    v -= opening(lambda Xs, Ys, z: (Xs >= -5) & (Xs <= 5) & (Ys <= -78), WIN_Z - 3, WIN_Z + 3)
    ux, uy = cos(radians(JACK_A)), sin(radians(JACK_A))
    v -= opening(lambda Xs, Ys, z: (Xs * ux + Ys * uy >= 78) & ((Xs * -uy + Ys * ux) ** 2 + (z - 63.0) ** 2 <= 4.1 ** 2),
                 63 - 4.1, 63 + 4.1)
    # wire notch through the scroll wall only (3 wide, Z 70..Z_SEAL2)
    nm = band & (X >= NX0) & (X <= NX1) & (np.abs(Y) <= 1.5)
    v -= nm.sum() * h * h * (Z_SEAL2 - NOTCH_Z0)

    # plate
    def csink(d0, d1):
        r0, r1 = d0 / 2, d1 / 2
        hh = r1 - r0
        return pi * hh / 3 * (r0 * r0 + r0 * r1 + r1 * r1) - pi * r0 * r0 * hh
    def seg(r, d):          # area of the disc r beyond the chord X = d
        return r * r * acos(d / r) - d * sqrt(r * r - d * d)
    plate = (pi * R_OUT ** 2 - seg(R_OUT, BUMP_ZONE_X) + seg(R_UP, BUMP_ZONE_X) - pi * (EYE_D / 2) ** 2 - 2 * (2 * MOTOR_SLOT_X) * (MOTOR_SLOT_Y1 - MOTOR_SLOT_Y0)
             - 2 * (WIRE_X1 - WIRE_X0) * (WIRE_Y1 - WIRE_Y0))
    v += plate * T_DECK
    v -= 4 * (pi * (SCREW_D / 2) ** 2 * (T_DECK + DECK_PAD_T) + csink(SCREW_D, CS_D))
    return v


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(__file__), "..", "build")
    os.makedirs(d, exist_ok=True)
    json.dump(steps(), open(os.path.join(d, "top.json"), "w"), indent=1)
    print("expected volume", expected_volume())

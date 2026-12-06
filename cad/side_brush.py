#!/usr/bin/env python3
"""Build the side-brush bench pieces and check them: the brush in three tip circles and one with wider arms (TPU),
its adapter (PETG), and a sled for each brush size (PETG). docs/side-brush-test.md says what they are for.

  python3 cad/side_brush.py [--only name[,name]] [--work DIR] [--no-check] [--no-pictures]

Writes prints/fit-tests/<name>.3mf (lying on the bed as it prints), cad/out/side_brush/<name>.step and .png (iso;
also _top and _bottom), an assembly picture and a section through the motor axis per sled
(<sled>_assembly.png, <sled>_section.png), and cad/out/side_brush/readback.txt (what the checks found).
The generators are in cad/coupon_parts/side_brush.py, with the parameters at the top. Needs solidcraft-cli.

Checks after each build: one closed body on Z = 0, bounding box and volume against figures worked out in
side_brush.py without the CAD (the sled's by sampling its features point by point); arm count, arm width and arm
height, the hexagons across flats, the bead, the groove and the D bore read back by classifying points of the built
body; for each sled, the pieces put together where they sit with the motor, the circle the arms sweep, a floor and
a wall, then a clash check and the reach, preload and intake line read back from the bodies; faces that overhang
more than 45 degrees, from the 3MF. A sled with TILT 0 is built and checked too, as a check of the parameter only.
"""
import argparse, json, math, os, sys, tempfile

CAD = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(CAD, "coupon_parts"), CAD]
import side_brush as sb                                                   # noqa: E402  (cad/coupon_parts)
from coupons import cli, run_steps, evaluate, step_surfaces, overhangs, mesh_3mf, classify   # noqa: E402

OUT = os.path.join(CAD, "out", "side_brush")
PRINTS = os.path.join(os.path.dirname(CAD), "prints", "fit-tests")
REPORT = []
SIZES = sb.TIP_DS
BRUSHES = [(d, sb.ARM_W) for d in SIZES] + [(sb.TIP_D_WIDE, sb.ARM_W_WIDE)]
NAMES = [sb.brush_name(d, w) for d, w in BRUSHES] + [sb.ADAPTER] + [sb.sled_name(d) for d in SIZES]
VOL_TOL, BOX_TOL = 0.03, 0.05


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line)
    REPORT.append(line)


def verdict(ok):
    return "ok " if ok else "BAD"


def probes(work, sc, body, items):
    """items: (label, point, expected 'inside' | 'outside')"""
    got = classify(work, sc, body, [list(p) for _, p, _ in items])
    ok = True
    for (label, p, want), gv in zip(items, got):
        ok &= gv == want
        say(f"    {verdict(gv == want)} {label:<52} {tuple(round(v, 2) for v in p)} expected {want}, got {gv}")
    return ok


def runs(work, sc, body, pts):
    """classify points along a line; return the inside stretches as index pairs"""
    c = classify(work, sc, body, pts)
    out, start = [], None
    for i, x in enumerate(c + ["outside"]):
        if x == "inside" and start is None:
            start = i
        elif x != "inside" and start is not None:
            out.append((start, i - 1))
            start = None
    return out, c


def line_width(work, sc, body, centre, direction, half, step, inside=True):
    """length of the stretch through `centre` along `direction` that is inside (or outside) the body"""
    n = int(round(2 * half / step))
    ts = [-half + (i + 0.5) * step for i in range(n)]
    pts = [[centre[j] + t * direction[j] for j in range(3)] for t in ts]
    c = classify(work, sc, body, pts)
    want = "inside" if inside else "outside"
    mid = min(range(n), key=lambda i: abs(ts[i]))
    if c[mid] != want:
        return None, None
    i0 = mid
    while i0 > 0 and c[i0 - 1] == want:
        i0 -= 1
    i1 = mid
    while i1 < n - 1 and c[i1 + 1] == want:
        i1 += 1
    return ts[i0] - step / 2, ts[i1] + step / 2


def pictures(sc, name, views=("iso", "top", "bottom")):
    for v in views:
        suffix = "" if v == "iso" else "_" + v
        cli(["snapshot", sc, "--out", os.path.join(OUT, name + suffix + ".png"), "--view", v, "--width", "1200",
             "--height", "900"])


def build_piece(work, name, steps, no_pictures=False):
    sc = os.path.join(work, name + ".sc")
    if os.path.exists(sc):
        os.remove(sc)
    run_steps(work, name, steps, save=sc, outs=[os.path.join(OUT, name + ".step"), os.path.join(PRINTS, name + ".3mf")])
    if not no_pictures:
        pictures(sc, name)
    return sc


def report_body(work, sc, name, exp):
    d = evaluate(work, sc)
    b = d["bodies"][0]
    lo, hi = b["bbox"]["min"], b["bbox"]["max"]
    v = b["volume_mm3"]
    say(f"  bodies: {d['body_count']}   names: {[x['name'] for x in d['bodies']]}   closed: {b['closed']}   faces: {b['face_types']}")
    say(f"  bounding box: X {lo[0]:.3f}..{hi[0]:.3f}  Y {lo[1]:.3f}..{hi[1]:.3f}  Z {lo[2]:.3f}..{hi[2]:.3f}")
    ok = d["body_count"] == 1 and b["closed"] and abs(lo[2]) < 1e-6 and b["name"] == name
    if "bbox" in exp:
        elo, ehi = exp["bbox"]
        dev = max(max(abs(lo[i] - elo[i]), abs(hi[i] - ehi[i])) for i in range(3))
        say(f"  expected:     X {elo[0]:.3f}..{ehi[0]:.3f}  Y {elo[1]:.3f}..{ehi[1]:.3f}  Z {elo[2]:.3f}..{ehi[2]:.3f}"
            f"   largest difference {dev:.4f} mm  {verdict(dev <= BOX_TOL)}")
        ok &= dev <= BOX_TOL
    rel = v / exp["volume"] - 1
    say(f"  volume: {v:.2f} mm3, worked out {exp['volume']:.2f} mm3 ({rel * 100:+.3f} %)  {verdict(abs(rel) <= VOL_TOL)}")
    ok &= abs(rel) <= VOL_TOL
    if not ok:
        say("  PROBLEM: not one closed body on Z = 0 of the expected size")
    return ok, d


def report_overhangs(name):
    say("  facets facing down steeper than 45 degrees above the bed (3MF):")
    items = overhangs(os.path.join(PRINTS, name + ".3mf"))
    if not items:
        say("    none")
    for z, area, (dx, dy), n in sorted([t for t in items if t[1] >= 0.5], key=lambda t: str(t[0])):
        say(f"    at Z {z}: area {area:.2f} mm2, extent {dx:.2f} x {dy:.2f} mm ({n} facets)")
    small = [t for t in items if t[1] < 0.5]
    if small:
        say(f"    plus {len(small)} patches under 0.5 mm2 each (largest {max(t[1] for t in small):.2f} mm2)")
    zmin = min(p[2] for v, _ in mesh_3mf(os.path.join(PRINTS, name + ".3mf")) for p in v)
    say(f"  lowest vertex in the 3MF: Z {zmin:.4f}")


# ------------------------------------------------------------------ brush
def check_brush(work, sc, name, tip_d, w):
    ok = True
    rt = tip_d / 2
    B = name
    # arm count: points round a circle half way out, just above the bed
    rm = (sb.HUB_R + rt) / 2
    n = 1440
    pts = [[rm * math.cos(2 * math.pi * i / n), rm * math.sin(2 * math.pi * i / n), 0.3] for i in range(n)]
    r_, c = runs(work, sc, B, pts)
    if len(r_) > 1 and c[0] == "inside" and c[-1] == "inside":
        r_ = r_[1:-1] + [(r_[-1][0], r_[0][1] + n)]
    say(f"  arms counted round r {rm:.2f} at Z 0.3: {len(r_)} (design {sb.N_ARMS})  {verdict(len(r_) == sb.N_ARMS)}")
    ok &= len(r_) == sb.N_ARMS
    # arm width square to the arm at mid length, and arm height at the root and the tip, for two arms
    for k in (0, 4):
        (px, py), (dx, dy) = sb.arm_axis(k)
        nx, ny = -dy, dx
        smid = sb.arm_s(rm)
        cm = [px + smid * dx, py + smid * dy, 0.3]
        a, b = line_width(work, sc, B, cm, [nx, ny, 0.0], 1.5, 0.005)
        wid = None if a is None else b - a
        good = wid is not None and abs(wid - w) <= 0.01
        ok &= good
        say(f"  arm {k}: width square to it at r {rm:.2f}: {wid if wid is None else round(wid, 3)} mm (design {w})  {verdict(good)}")
        for r in (sb.HUB_R + 0.5, rt - 0.5):
            s = sb.arm_s(r)
            p = [px + s * dx, py + s * dy, 0.0]
            z0 = 0.6           # below the lowest arm top (1.2), so the line starts inside the arm
            a, b = line_width(work, sc, B, [p[0], p[1], z0], [0, 0, 1], 1.6, 0.005)
            top = None if b is None else z0 + b
            want = sb.arm_h(r, rt)
            good = top is not None and abs(top - want) <= 0.01 and abs(z0 + a) <= 0.01
            ok &= good
            say(f"    height at r {r:.2f}: Z {0 if a is None else z0 + a:.3f}..{top if top is None else round(top, 3)}"
                f" (design 0..{want:.3f})  {verdict(good)}")
    # tip circle: the tips' end faces are on r = tip_r
    cyl, cone, pl = step_surfaces(os.path.join(OUT, name + ".step"))
    tipcyl = [c for c in cyl if abs(c[0] - rt) < 1e-6 and abs(c[1][0]) < 1e-6 and abs(c[1][1]) < 1e-6
              and abs(abs(c[2][2]) - 1) < 1e-9]
    radii = sorted({round(c[0], 3) for c in cyl if c[0] > sb.HUB_R + 0.5})
    good = bool(tipcyl) and radii == [round(rt, 3)]
    say(f"  STEP: the arms' end faces lie on a cylinder of radius {rt} about the axis: {'yes' if tipcyl else 'no'};"
        f" cylinder radii beyond the hub: {radii}  {verdict(good)}")
    ok &= good
    # the hexagonal bore across its three pairs of flats, below the bead and on the bead's land
    for z, af, what in ((5.0, sb.HEX_AF, "bore"), (sb.Z_BEAD, sb.HEX_AF - 2 * sb.BEAD, "bead land"),
                        (sb.Z_HT - 0.3, sb.HEX_AF, "bore above the bead")):
        got = []
        for kk in range(3):
            ang = math.radians(30 + 60 * kk)
            a, b = line_width(work, sc, B, [0, 0, z], [math.cos(ang), math.sin(ang), 0], 4.5, 0.005, inside=False)
            got.append(None if a is None else round(b - a, 3))
        good = all(x is not None and abs(x - af) <= 0.01 for x in got)
        ok &= good
        say(f"  {what} across flats at Z {z:.2f}: {got} (design {af:.2f})  {verdict(good)}")
    items = [
        ("hub rim r 9 at Z 1", (sb.HUB_R - 0.05, 0.3, 1.0), "inside"),
        ("outside the hub rim between two arms", (sb.HUB_R * math.cos(math.radians(20)) + 0.1,
                                                   sb.HUB_R * math.sin(math.radians(20)) + 0.05, 1.0), "outside"),
        ("cone at Z 11.9: r 6.85 inside", (6.85, 0.0, 11.9), "inside"),
        ("skirt: r 6.3, Z 14.9", (6.3, 0.0, 14.9), "inside"),
        ("inside the skirt: r 5.6, Z 13", (5.6, 0.0, 13.0), "outside"),
        ("outside the skirt: r 7.0, Z 13", (7.0, 0.0, 13.0), "outside"),
        ("above the skirt: Z 15.1", (6.3, 0.0, 15.1), "outside"),
        ("web under the bore: r 2.5, Z 1.9", (2.5, 0.0, 1.9), "inside"),
        ("screw clearance hole r 1.65, Z 1.6", (1.65, 0.0, 1.6), "outside"),
        ("countersink: r 2.9 at Z 0.05", (2.9, 0.0, 0.05), "outside"),
        ("countersink: r 1.8 at Z 1.25 is plastic", (1.85, 0.0, 1.25), "inside"),
    ]
    ok &= probes(work, sc, B, items)
    return ok


# ------------------------------------------------------------------ adapter
def check_adapter(work, sc):
    ok = True
    B = sb.ADAPTER
    zp = lambda z: sb.Z_AT - z            # in-use height -> print height (turned over about X: Y changes sign)
    for z, af, what in ((5.0, sb.HEX_AF, "hexagon"), (sb.Z_BEAD, sb.HEX_AF - 2 * sb.GROOVE, "groove land")):
        got = []
        for kk in range(3):     # outermost faces along each flat's normal (the insert hole breaks the line at Z 5)
            ang = math.radians(30 + 60 * kk)
            pts = [[t * math.cos(ang), t * math.sin(ang), zp(z)] for t in [-4.5 + (i + 0.5) * 0.005 for i in range(1800)]]
            r_, _ = runs(work, sc, B, pts)
            got.append(round((r_[-1][1] - r_[0][0] + 1) * 0.005, 3) if r_ else None)
        good = all(x is not None and abs(x - af) <= 0.01 for x in got)
        ok &= good
        say(f"  {what} across flats at Z {z:.2f} (in use): {got} (design {af:.2f})  {verdict(good)}")
    # D bore across (X) and along the flat's normal (Y; the flat is on -Y once the piece is turned over)
    z = 15.0
    a, b = line_width(work, sc, B, [0, 0, zp(z)], [1, 0, 0], 2.5, 0.005, inside=False)
    dia = None if a is None else round(b - a, 3)
    a2, b2 = line_width(work, sc, B, [0, 0, zp(z)], [0, 1, 0], 2.5, 0.005, inside=False)
    good = dia is not None and abs(dia - sb.BORE_D) <= 0.01 and a2 is not None and abs(-a2 - sb.BORE_FLAT) <= 0.01 \
        and abs(b2 - sb.BORE_D / 2) <= 0.01
    ok &= good
    say(f"  D bore at Z {z} (in use): across {dia} (design {sb.BORE_D}); flat {None if a2 is None else round(-a2, 3)} from the"
        f" axis (design {sb.BORE_FLAT}), round side {None if b2 is None else round(b2, 3)} (design {sb.BORE_D / 2})  {verdict(good)}")
    a, b = line_width(work, sc, B, [0, 0, zp(5.0)], [1, 0, 0], 2.6, 0.005, inside=False)
    dia = None if a is None else round(b - a, 3)
    good = dia is not None and abs(dia - sb.INSERT_D) <= 0.01
    ok &= good
    say(f"  insert hole at Z 5 (in use): {dia} across (design {sb.INSERT_D})  {verdict(good)}")
    items = [
        ("insert hole reaches Z 9.9", (0, 0, zp(9.9)), "outside"),
        ("plug at Z 10.1", (0, 0, zp(10.1)), "inside"),
        ("plug at Z 11.4", (0, 0, zp(11.4)), "inside"),
        ("D bore from Z 11.6", (0, 0, zp(11.6)), "outside"),
        ("neck wall r 3.4 at Z 18", (3.4, 0, zp(18.0)), "inside"),
        ("outside the neck r 3.6 at Z 18", (3.6, 0, zp(18.0)), "outside"),
        ("lead-in chamfer: corner at Z 2.1 cut", (4.0, 0, zp(2.1)), "outside"),
        ("corner at Z 3 whole", (4.0, 0, zp(3.0)), "inside"),
    ]
    ok &= probes(work, sc, B, items)
    cyl, cone, pl = step_surfaces(os.path.join(OUT, sb.ADAPTER + ".step"))
    say(f"  STEP cylinder diameters: {sorted({round(2 * c[0], 3) for c in cyl})} (D bore {sb.BORE_D}, insert {sb.INSERT_D},"
        f" neck {sb.NECK_D})")
    return ok


# ------------------------------------------------------------------ assembly on the sled
EXPECTED = {   # pairs that must touch or overlap on the sled, and why; every other overlap is a clash
    frozenset({sb.ADAPTER, "Ref_SB_Motor"}): (12.0, "the shaft in the D bore, a press fit"),
}


def check_assembly(work, tip_d, tilt=sb.TILT, wall_gap=sb.WALL_GAP, w=sb.ARM_W, pictures_too=True):
    steps, g = sb.assembly_steps(tip_d, tilt=tilt, wall_gap=wall_gap, w=w)
    sled = sb.sled_name(tip_d, tilt, wall_gap)
    brush = sb.brush_name(tip_d, w)
    tag = sled + "_asm"
    sc = os.path.join(work, tag + ".sc")
    if os.path.exists(sc):
        os.remove(sc)
    run_steps(work, tag, steps, save=sc)
    d = evaluate(work, sc)
    bodies = {b["name"]: b for b in d["bodies"]}
    ok = True
    say(f"  sled frame: motor axis through (0, 0, {g['z_c']:.3f}), leaning {tilt} deg towards {sb.TILT_AZ} deg")
    # the sled in use against its independent model
    exp = sb.sled_expected(tip_d, tilt, sb.TILT_AZ, wall_gap)
    lo, hi = bodies[sled]["bbox"]["min"], bodies[sled]["bbox"]["max"]
    elo, ehi = exp["bbox_use"]
    dev = max(max(abs(lo[i] - elo[i]), abs(hi[i] - ehi[i])) for i in range(3))
    ok &= dev <= BOX_TOL
    say(f"  sled in use: X {lo[0]:.3f}..{hi[0]:.3f}  Y {lo[1]:.3f}..{hi[1]:.3f}  Z {lo[2]:.3f}..{hi[2]:.3f};"
        f" worked out X {elo[0]:.3f}..{ehi[0]:.3f}  Y {elo[1]:.3f}..{ehi[1]:.3f}  Z {elo[2]:.3f}..{ehi[2]:.3f}"
        f" (largest difference {dev:.4f})  {verdict(dev <= BOX_TOL)}")
    sw = bodies["Ref_SB_Sweep"]["bbox"]
    low = sw["min"][2]
    good = abs(low + g["preload"]) <= 0.01
    ok &= good
    say(f"  preload: the swept circle's lowest point Z {low:.3f} (design -{g['preload']:.2f})  {verdict(good)}")
    reach = g["y_wall"] - sw["min"][1]
    good = sb.REACH - 0.01 <= reach <= sb.REACH + 0.2
    ok &= good
    say(f"  reach: the tips pass the wall line (Y {g['y_wall']:.3f}, where the pads touch) by {reach:.3f} mm"
        f" (design {sb.REACH} at the arms' underside; the top edge of a tilted tip reaches a little further)  {verdict(good)}")
    if wall_gap > 0:
        good = abs(lo[1] - g["y_wall"]) <= 0.001
        ok &= good
        say(f"  pads: the sled's outermost face at Y {lo[1]:.3f} = the wall line; the fence face {wall_gap} inboard at Y"
            f" {g['y_side']:.3f}  {verdict(good)}")
    edge = sw["max"][1]
    good = abs(g["y_int"] - edge - sb.INTAKE_IN) <= 0.01
    ok &= good
    say(f"  intake line: Y {g['y_int']:.3f}, {g['y_int'] - edge:.3f} mm inboard of the swept circle's inner edge"
        f" (Y {edge:.3f}; design {sb.INTAKE_IN})  {verdict(good)}")
    # features of the sled, read back point by point in the motor's frame
    P = g["P"]
    hx, hy = sb.POCKET_X / 2, sb.POCKET_Y / 2
    X0, X1, ys, yi = g["X0"], g["X1"], g["y_side"], g["y_int"]
    zplate = lambda x, y: g["z_top"](x, y) - sb.T_PLATE / 2
    sx, sy = g["string"]
    items = [
        ("pocket: 0.05 inside its 12.2 side", P((hx - 0.05, 0, 25)), "outside"),
        ("pocket wall beyond it", P((hx + 0.05, 0, 25)), "inside"),
        ("pocket: 0.05 inside its 10.3 side", P((0, hy - 0.05, 25)), "outside"),
        ("pocket wall beyond it", P((0, hy + 0.05, 25)), "inside"),
        ("ledge under the gearbox face", P((3.5, 0, sb.Z_GF - 0.05)), "inside"),
        ("ledge's shaft hole, r 2.45", P((2.45, 0, sb.Z_GF - 0.6)), "outside"),
        ("ledge beyond the hole, r 2.55", P((2.55, 0, sb.Z_GF - 0.6)), "inside"),
        ("adapter's hole r 3.95 at Z 18", P((3.95, 0, 18.0)), "outside"),
        ("block wall r 4.05 at Z 18", P((4.05, 0, 18.0)), "inside"),
        ("groove's inner wall r 5.15 at Z 14", P((5.15, 0, 14.0)), "inside"),
        ("groove r 5.25 at Z 14", P((5.25, 0, 14.0)), "outside"),
        ("groove r 7.35 at Z 14", P((7.35, 0, 14.0)), "outside"),
        ("groove's outer wall r 7.45", P((7.45, 0, 14.0)), "inside"),
        ("groove top: Z 15.45", P((6.3, 0, sb.Z_GROOVE1 - 0.05)), "outside"),
        ("above the groove: Z 15.55", P((6.3, 0, sb.Z_GROOVE1 + 0.05)), "inside"),
        ("block underside: Z 12.45", P((8.5, 0, sb.Z_BU - 0.05)), "outside"),
        ("block: Z 12.55", P((8.5, 0, sb.Z_BU + 0.05)), "inside"),
        ("fence face", (0.0, ys + 0.05, 20.0), "inside"),
        ("outside the fence face", (0.0, ys - 0.05, 20.0), "outside"),
        ("fence bottom: Z 6.05", (0.0, ys + 0.8, sb.FENCE_Z0 + 0.05), "inside"),
        ("under the fence: Z 5.95", (0.0, ys + 0.8, sb.FENCE_Z0 - 0.05), "outside"),
        ("front right leg's skid at Z 0.05", (X1 - 7.0, ys + 3.0, 0.05), "inside"),
        ("rear left leg's inner face, LEFT_LEG_IN inboard of the line", (X0 + 7.0, g["y_leg_l"] + 0.05, 5.0), "inside"),
        ("just outboard of it", (X0 + 7.0, g["y_leg_l"] - 0.05, 5.0), "outside"),
        ("nothing on the floor on the intake line at the rear", (X0 + 7.0, yi, 0.5), "outside"),
        ("front notch on the intake line", (X1 - 0.5, yi, zplate(X1 - 0.5, yi)), "outside"),
        ("plate beside the notch", (X1 - 0.5, yi + 2.5, zplate(X1 - 0.5, yi + 2.5)), "inside"),
        ("rear notch on the intake line", (X0 + 0.5, yi, zplate(X0 + 0.5, yi)), "outside"),
        ("string hole", (sx, sy, zplate(sx, sy)), "outside"),
        ("plate beside the string hole", (sx + 2.5, sy, zplate(sx + 2.5, sy)), "inside"),
    ]
    if wall_gap > 0:
        b0, b1 = g["bumps"][0]
        items += [("front pad face, 0.05 inside", ((b0 + b1) / 2, ys - wall_gap + 0.05, 20.0), "inside"),
                  ("beyond the pad", ((b0 + b1) / 2, ys - wall_gap - 0.05, 20.0), "outside")]
    say("  sled features in use (points in the sled frame):")
    ok &= probes(work, sc, sled, items)
    # clash check
    path = os.path.join(work, tag + "_intf.json")
    r = run_steps(work, tag + "_intf", [{"command": "inspect.interference",
                                         "params": {"exclude_pairs": [["Ref_SB_Sweep", brush]]}}], base=sc, results=True)
    r = r[0] if isinstance(r, list) else r
    rows = sorted(((it["a"], it["b"], it.get("volume_mm3", 0.0)) for it in r["interferences"]), key=lambda t: -t[2])
    say(f"  clash check: {len(rows)} overlapping pairs; {r['checked']} bodies checked; unchecked {len(r.get('unchecked', []))}")
    for a, b, v in rows:
        key = frozenset({a, b})
        if key in EXPECTED:
            cap, why = EXPECTED[key]
            good = v <= cap
            note = f"expected: {why}" + ("" if good else f", but over its cap of {cap:g}")
        elif {"Ref_SB_Floor", "Ref_SB_Wall"} & key and ({brush, "Ref_SB_Sweep"} & key):
            good, note = True, "expected: the tips' preload on the floor or their reach past the wall line"
        else:
            good, note = v < 0.01, "touching only" if v < 0.01 else "CLASH"
        ok &= good
        say(f"    {verdict(good)} {a:<26} {b:<26} {v:9.3f} mm3  {note}")
    if pictures_too:
        cli(["snapshot", "--in", sc, "--out", os.path.join(OUT, sled + "_assembly.png"), "--view", "iso", "--width", "1200",
             "--height", "900", "--body", "Ref_SB_Wall:opacity=0.12", "--body", "Ref_SB_Floor:opacity=0.12",
             "--body", "Ref_SB_Sweep:opacity=0.15", "--body", "Ref_SB_Motor:color=#ff1493"])
        nrm = g["axis"]          # the plane through the motor axis and the direction it leans in
        cam = {"target": g["P"]((0, 0, 17.0)), "yaw": math.atan2(nrm[1], nrm[0]) - math.pi, "pitch": 0.0, "distance": 40}
        cli(["snapshot", "--in", sc, "--out", os.path.join(OUT, sled + "_section.png"), "--width", "1000", "--height", "1000",
             "--section", json.dumps({"plane": {"origin": g["H"], "normal": nrm}}),
             "--camera", json.dumps(cam), "--body", "Ref_SB_Wall:opacity=0.1", "--body", "Ref_SB_Floor:opacity=0.15",
             "--body", "Ref_SB_Sweep:opacity=0.1", "--body", "Ref_SB_Motor:color=#ff1493"])
    return ok


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="comma-separated piece names")
    ap.add_argument("--work", help="folder for intermediate files (default: a new temporary one)")
    ap.add_argument("--no-check", action="store_true", help="build only, skip the read-back checks")
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args()
    work = a.work or tempfile.mkdtemp(prefix="side_brush_")
    os.makedirs(work, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PRINTS, exist_ok=True)
    want = [n.strip() for n in a.only.split(",")] if a.only else NAMES
    bad = [n for n in want if n not in NAMES]
    if bad:
        sys.exit("unknown piece(s): " + ", ".join(bad) + "; known: " + ", ".join(NAMES))
    results = {}
    for name in want:
        say(f"\n== {name}")
        try:
            if name == sb.ADAPTER:
                steps, exp, kind = sb.adapter_steps(), sb.adapter_expected(), "adapter"
            elif name.startswith("side_brush_sled_"):
                d = next(x for x in SIZES if sb.sled_name(x) == name)
                e = sb.sled_expected(d)
                steps, exp, kind = sb.sled_steps(d), dict(volume=e["volume"]), "sled"
            else:
                d, w = next((x, y) for x, y in BRUSHES if sb.brush_name(x, y) == name)
                steps, exp, kind = sb.brush_steps(d, w), sb.brush_expected(d, w), "brush"
            sc = build_piece(work, name, steps, a.no_pictures)
            ok, _ = report_body(work, sc, name, exp)
            if kind == "sled":
                say("  (print pose: upside down on the plate's top, which is square to the motor axis; the sizes in"
                    " use are checked on the assembly below)")
            if not a.no_check:
                if kind == "brush":
                    say(f"  tip circle {d:g} mm, arms {w} wide, {sb.ARM_H0}..{sb.ARM_H1} tall, tips "
                        f"{sb.tip_angle(d / 2):.1f} deg behind their roots (sweep {sb.SWEEP} deg at the root)")
                    ok &= check_brush(work, sc, name, d, w)
                elif kind == "adapter":
                    ok &= check_adapter(work, sc)
                else:
                    say("  assembled with its brush, the adapter and an N20 on the sled, in use:")
                    ok &= check_assembly(work, d, pictures_too=not a.no_pictures)
                report_overhangs(name)
            results[name] = "ok" if ok else "CHECK FAILED"
        except Exception as e:     # keep going: one piece failing does not stop the others
            say(f"  FAILED: {type(e).__name__}: {e}")
            results[name] = "FAILED"
    if not a.only and not a.no_check:
        name = sb.sled_name(sb.TIP_D_WIDE, tilt=0.0)
        say(f"\n== {name} (TILT 0: a check of the parameter; not written to prints/)")
        try:
            g = sb.sled_geom(sb.TIP_D_WIDE, tilt=0.0)
            say(f"  with no lean the brush's floor face sits on the floor (z_c {g['z_c']:.2f}): preload {g['preload']:.2f}")
            e = sb.sled_expected(sb.TIP_D_WIDE, tilt=0.0)
            sc = os.path.join(work, name + ".sc")
            run_steps(work, name, sb.sled_steps(sb.TIP_D_WIDE, tilt=0.0), save=sc)
            ok, _ = report_body(work, sc, name, dict(volume=e["volume"]))
            ok &= check_assembly(work, sb.TIP_D_WIDE, tilt=0.0, pictures_too=False)
            results[name] = "ok" if ok else "CHECK FAILED"
        except Exception as e:
            say(f"  FAILED: {type(e).__name__}: {e}")
            results[name] = "FAILED"
    say("\nSummary: " + "; ".join(f"{k}: {v}" for k, v in results.items()))
    if not a.only:
        with open(os.path.join(OUT, "readback.txt"), "w") as f:
            f.write("\n".join(REPORT) + "\n")
    return 0 if all(v == "ok" for v in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

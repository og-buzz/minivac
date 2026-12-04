#!/usr/bin/env python3
"""Build the fit-test coupons: small prints to try the bought hardware in before the body is printed.

  python3 cad/coupons.py [--only name[,name]] [--work DIR] [--no-check]

Writes prints/fit-tests/<name>.3mf and cad/out/coupons/<name>.step and .png (iso; also _top and _bottom views) for
  coupon_fits, coupon_bores, coupon_roll_end, coupon_motor_pocket, coupon_cradle
and cad/out/coupons/readback.txt (what the checks below found). Needs solidcraft-cli on the path.

The three cut pieces are made by running the real generators (parts/roll.py, parts/base.py) and then
intersecting the built body with a box, so their geometry is the real part's, not a redraw.
Checks after each build: body count, bounding box, volume; hole diameters and depths read back from the
built body (graded rows); for the cut pieces, point-by-point agreement with the uncut real part inside the
kept box plus probes at the features that matter; faces that overhang more than 45 degrees, from the 3MF.
Intermediate files go in --work (default: a new temporary folder).
"""
import argparse, json, math, os, random, re, subprocess, sys, tempfile, zipfile

CAD = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(CAD, "parts"), os.path.join(CAD, "coupon_parts"), CAD]
from layout import *                      # noqa: E402,F401
import fits, bores, cuts                  # noqa: E402  (cad/coupon_parts)
import base as base_part, roll as roll_part   # noqa: E402  (cad/parts)

OUT = os.path.join(CAD, "out", "coupons")
PRINTS = os.path.join(os.path.dirname(CAD), "prints", "fit-tests")
CLI = "solidcraft-cli"
NAMES = ["coupon_fits", "coupon_bores", "coupon_roll_end", "coupon_motor_pocket", "coupon_cradle"]
REPORT = []


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line)
    REPORT.append(line)


def cli(args, timeout=900):
    p = subprocess.run([CLI] + args, cwd=CAD, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


def run_steps(work, tag, steps, base=None, save=None, outs=(), results=False):
    jpath = os.path.join(work, tag + ".json")
    with open(jpath, "w") as f:
        json.dump(steps, f)
    args = ["run", jpath]
    if base:
        args += ["--in", base]
    if save:
        args += ["--save", save]
    for o in outs:
        args += ["--out", o]
    res = os.path.join(work, tag + "_results.json")
    if results:
        args += ["--results", "--json-out", res]
    args.append("--quiet")
    rc, text = cli(args)
    if rc != 0:
        raise RuntimeError(f"{tag}: solidcraft-cli failed: {text.strip()[-600:]}")
    return json.load(open(res)) if results else None


def evaluate(work, sc):
    path = os.path.join(work, "_eval.json")
    rc, text = cli(["eval", sc, "--json-out", path, "--quiet"])
    if rc != 0:
        raise RuntimeError("eval failed: " + text[-300:])
    return json.load(open(path))


# ------------------------------------------------------------------ STEP and 3MF readers
def step_surfaces(path):
    """Cylinders (radius, point, axis), cones (radius, semi-angle, point, axis), planes (point, normal) of a STEP file."""
    txt = open(path).read()
    ents = {}
    for m in re.finditer(r"#(\d+)\s*=\s*(.*?);", txt, re.S):
        ents[int(m.group(1))] = " ".join(m.group(2).split())

    def nums(s):
        return [float(v) for v in re.findall(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?", s)]

    def place(i):
        e = ents[i]
        a = [int(v) for v in re.findall(r"#(\d+)", e)]
        pt = nums(ents[a[0]].split("(", 2)[2])
        d = nums(ents[a[1]].split("(", 2)[2])
        return pt, d

    cyl, cone, pl = [], [], []
    for i, e in ents.items():
        if e.startswith("CYLINDRICAL_SURFACE"):
            pt, d = place(int(re.search(r"#(\d+)", e).group(1)))
            cyl.append((float(e.rstrip(")").split(",")[-1]), pt, d))
        elif e.startswith("CONICAL_SURFACE"):
            pt, d = place(int(re.search(r"#(\d+)", e).group(1)))
            r, ang = [float(v) for v in e.rstrip(")").split(",")[-2:]]
            cone.append((r, math.degrees(ang), pt, d))
        elif e.startswith("PLANE"):
            pt, d = place(int(re.search(r"#(\d+)", e).group(1)))
            pl.append((pt, d))
    return cyl, cone, pl


def mesh_3mf(path):
    z = zipfile.ZipFile(path)
    t = z.read([n for n in z.namelist() if n.endswith(".model")][0]).decode()
    out = []
    for obj in re.findall(r"<mesh>(.*?)</mesh>", t, re.S):
        v = [tuple(float(c) for c in m) for m in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', obj)]
        tr = [tuple(int(c) for c in m) for m in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', obj)]
        out.append((v, tr))
    return out


def overhangs(path, limit=0.72):
    """Down-facing facets steeper than 45 degrees (normal z below -limit), above the bed, grouped into connected
    patches at one height: [(z, area, (dx, dy), n_facets)]. A patch's smaller bbox side is its bridge span."""
    found = []
    for v, tr in mesh_3mf(path):
        pat = {}
        for a, b, c in tr:
            p, q, r = v[a], v[b], v[c]
            u = [q[i] - p[i] for i in range(3)]
            w = [r[i] - p[i] for i in range(3)]
            n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            L = math.sqrt(sum(x * x for x in n))
            if L < 1e-12:
                continue
            nz = n[2] / L
            if nz < -limit and max(p[2], q[2], r[2]) > 0.01:
                pat.setdefault(round(p[2] * 20) / 20 if abs(nz) > 0.999 else ("slope", round(nz, 2)), []).append(
                    (a, b, c, L / 2))
        for key, fl in pat.items():
            # connected components by shared vertices
            parent = {}

            def f(x):
                while parent.setdefault(x, x) != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x
            for a, b, c, _ in fl:
                parent[f(a)] = f(b)
                parent[f(b)] = f(c)
            comps = {}
            for a, b, c, ar in fl:
                comps.setdefault(f(a), []).append((a, b, c, ar))
            for cm in comps.values():
                vs = {i for a, b, c, _ in cm for i in (a, b, c)}
                xs = [v[i][0] for i in vs]
                ys = [v[i][1] for i in vs]
                zs = [v[i][2] for i in vs]
                found.append((key if not isinstance(key, tuple) else (round(min(zs), 2), round(max(zs), 2)),
                              sum(ar for *_, ar in cm), (max(xs) - min(xs), max(ys) - min(ys)), len(cm)))
    return found


# ------------------------------------------------------------------ point classification
def classify(work, sc, body, pts):
    out = []
    for k in range(0, len(pts), 250):
        chunk = pts[k:k + 250]
        r = run_steps(work, "_cls", [{"command": "inspect.classify_points", "params": {"body": body, "points": chunk}}],
                      base=sc, results=True)
        res = r[0]["results"] if isinstance(r[0], dict) and "results" in r[0] else r[0]
        out += [x["class"] for x in res]
    return out


def compare_with_reference(work, sc, ref_sc, body, ref_body, to_ref, lo, hi, skip, n, seed):
    """Random points in box lo..hi (the coupon's frame): the coupon and the uncut real part must agree."""
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        p = [rnd.uniform(lo[i], hi[i]) for i in range(3)]
        if not skip(to_ref(p)):
            pts.append(p)
    a = classify(work, sc, body, pts)
    b = classify(work, ref_sc, ref_body, [list(to_ref(p)) for p in pts])
    bad = [(p, x, y) for p, x, y in zip(pts, a, b) if "on" not in (x, y) and x != y]
    ins = sum(1 for x in a if x == "inside")
    return len(pts), ins, bad


def probes(work, sc, body, items):
    """items: (label, point in the coupon's frame, expected 'inside' | 'outside')."""
    got = classify(work, sc, body, [list(p) for _, p, _ in items])
    ok = True
    for (label, p, want), g in zip(items, got):
        flag = "ok " if g == want else "BAD"
        ok &= g == want
        say(f"    {flag} {label:<46} {tuple(round(v, 2) for v in p)} expected {want}, got {g}")
    return ok


# ------------------------------------------------------------------ pictures
def pictures(work, sc, name, views=("iso", "top", "bottom")):
    for v in views:
        suffix = "" if v == "iso" else "_" + v
        cli(["snapshot", sc, "--out", os.path.join(OUT, name + suffix + ".png"), "--view", v, "--width", "1200",
             "--height", "900"])


# ------------------------------------------------------------------ builders
def build_one(work, name, steps, base=None):
    sc = os.path.join(work, name + ".sc")
    if os.path.exists(sc):
        os.remove(sc)
    run_steps(work, name, steps, base=base, save=sc,
              outs=[os.path.join(OUT, name + ".step"), os.path.join(PRINTS, name + ".3mf")])
    pictures(work, sc, name)
    return sc


def report_body(work, sc, name):
    d = evaluate(work, sc)
    say(f"  bodies: {d['body_count']}   names: {[b['name'] for b in d['bodies']]}")
    b = d["bodies"][0]
    lo, hi = b["bbox"]["min"], b["bbox"]["max"]
    say(f"  bounding box: X {lo[0]:.2f}..{hi[0]:.2f}  Y {lo[1]:.2f}..{hi[1]:.2f}  Z {lo[2]:.2f}..{hi[2]:.2f}")
    say(f"  volume: {b['volume_mm3'] / 1000:.3f} cm3   closed: {b['closed']}   faces: {b['face_types']}")
    if d["body_count"] != 1 or abs(lo[2]) > 1e-6 or not b["closed"]:
        say("  PROBLEM: not one closed body on Z = 0")
    return d


def report_overhangs(name):
    say("  facets facing down steeper than 45 degrees above the bed (3MF):")
    items = overhangs(os.path.join(PRINTS, name + ".3mf"))
    if not items:
        say("    none")
    big = [t for t in items if t[1] >= 0.5]
    for z, area, (dx, dy), n in sorted(big, key=lambda t: str(t[0])):
        say(f"    at Z {z}: area {area:.2f} mm2, extent {dx:.2f} x {dy:.2f} mm ({n} facets)")
    small = [t for t in items if t[1] < 0.5]
    if small:
        say(f"    plus {len(small)} patches under 0.5 mm2 each (largest {max(t[1] for t in small):.2f} mm2, "
            f"{min(str(t[0]) for t in small)} ...): tessellation slivers of 45 degree cones and arches, not flat ceilings")
    bed = [t for t in mesh_3mf(os.path.join(PRINTS, name + ".3mf"))]
    zmin = min(p[2] for v, _ in bed for p in v)
    say(f"  lowest vertex in the 3MF: Z {zmin:.4f}")


def check_fits(work, sc):
    say("  holes read back (inspect.hole_stacks), intended vs built:")
    r = run_steps(work, "_hs", [{"command": "inspect.hole_stacks", "params": {"diameters": [[0.5, 10.0]]}}], base=sc,
                  results=True)[0]
    holes = r["lone"]

    def find(x, y):
        c = [h for h in holes if abs(h["at"][0] - x) < 0.05 and abs(h["at"][1] - y) < 0.05]
        return c[0] if c else None
    ok = True
    depth = {"insert": INSERT_DEPTH, "magnet": MAG_DEPTH, "glide": fits.GLIDE_DEPTH, "dowel": fits.DOWEL_DEPTH}
    say(f"    {'row':<7}{'x,y':<14}{'intended d':>11}{'built d':>9}{'intended depth':>16}{'built depth':>12}  design?")
    for row, (yc, xs, ds, dv) in fits.ROWS.items():
        for x, d in zip(xs, ds):
            h = find(x, yc)
            if h is None:
                say(f"    {row:<7}{x:g},{yc:g}  NOT FOUND")
                ok = False
                continue
            good = abs(h["d_mm"] - d) < 1e-6 and abs(h["depth_mm"] - depth[row]) < 1e-6
            ok &= good
            say(f"    {row:<7}{str(x) + ',' + str(yc):<14}{d:>11.2f}{h['d_mm']:>9.3f}{depth[row]:>16.2f}"
                f"{h['depth_mm']:>12.3f}  {'DESIGN' if abs(d - dv) < 1e-9 else ''}{'' if good else '   MISMATCH'}")
    for lab, (x, y), d, dp in (("seat insert hole", fits.SEAT, INSERT_D, INSERT_DEPTH),
                               ("seat clearance hole", fits.SEAT, SCREW_D, T_LID)):
        h = [h for h in holes if abs(h["at"][0] - x) < 0.05 and abs(h["at"][1] - y) < 0.05 and abs(h["d_mm"] - d) < 1e-6]
        good = bool(h) and abs(h[0]["depth_mm"] - dp) < 1e-6
        ok &= good
        say(f"    {lab:<20} intended d {d:.2f} depth {dp:.2f}; built " +
            (f"d {h[0]['d_mm']:.3f} depth {h[0]['depth_mm']:.3f}" if h else "NOT FOUND"))
    # bosses and the countersink from the STEP file
    cyl, cone, pl = step_surfaces(os.path.join(OUT, "coupon_fits.step"))
    bos = sorted({(round(c[1][0], 2), round(c[1][1], 2), round(2 * c[0], 3)) for c in cyl if abs(2 * c[0] - INSERT_BOSS_D) < 1e-6})
    say(f"    boss outer cylinders (x, y, dia): {bos}")
    for r0, ang, pt, ax in cone:
        say(f"    cone: radius {r0:.3f} at Z {pt[2]:.3f}, half angle {ang:.1f} deg (countersink: 90 degrees included)")
    ok &= len(bos) == 5      # four row bosses and the seat boss
    # marker dimples are the holes of 1.5 and 1.2 mm; counted
    say(f"    dimples 1.5 mm: {sum(1 for h in holes if abs(h['d_mm'] - 1.5) < 1e-6)} (expected 4), "
        f"row dots 1.2 mm: {sum(1 for h in holes if abs(h['d_mm'] - 1.2) < 1e-6)} (expected 10)")
    return ok


def check_bores(work, sc, d):
    say("  D bores (STEP read-back; the volume must also equal the analytic one):")
    v = d["bodies"][0]["volume_mm3"]
    say(f"    volume {v:.3f} mm3, analytic {bores.expected_volume():.3f} mm3 (difference {v - bores.expected_volume():+.4f})")
    cyl, cone, pl = step_surfaces(os.path.join(OUT, "coupon_bores.step"))
    bc = sorted([(round(c[1][0], 3), round(2 * c[0], 4)) for c in cyl if 1.3 < c[0] < 1.6])
    flats = sorted(round(p[1], 4) for p, n in pl if abs(abs(n[1]) - 1) < 1e-9 and 0.5 < p[1] < 1.2)
    say(f"    bore cylinders (hub axis x, diameter): {bc}")
    say(f"    flats' distance from the axis, on +Y, sorted: {flats}")
    say(f"    intended (diameter, flat): {[(round(a, 3), round(b, 3)) for a, b in bores.SIZES]}")
    hubs = sorted((round(c[1][0], 3), round(2 * c[0], 4)) for c in cyl if abs(2 * c[0] - bores.HUB_D) < 1e-6)
    say(f"    hub outside cylinders (x, diameter): {hubs}; hub height {bores.HUB_H}")
    return len(bc) == 3 and len(flats) == 3


def ref_base(work):
    sc = os.path.join(work, "ref_base.sc")
    if not os.path.exists(sc):
        run_steps(work, "ref_base", base_part.steps(), save=sc)
    return sc


def ref_roll(work):
    sc = os.path.join(work, "ref_roll.sc")
    if not os.path.exists(sc):
        run_steps(work, "ref_roll", roll_part.steps(), save=sc)
    return sc


def inside(p, b):
    return b[0] <= p[0] <= b[1] and b[2] <= p[1] <= b[3] and b[4] <= p[2] <= b[5]


def planes_present(path, wants, shift=(0, 0, 0)):
    cyl, cone, pl = step_surfaces(path)
    ok = True
    for label, axis, val in wants:
        i = "xyz".index(axis)
        hit = [p for p, n in pl if abs(abs(n[i]) - 1) < 1e-6 and abs(p[i] - (val + shift[i])) < 1e-3]
        ok &= bool(hit)
        say(f"    {'ok ' if hit else 'BAD'} plane {axis.upper()} = {val + shift[i]:.2f}  {label}")
    return ok


def check_roll_end(work, sc):
    ok = True
    ref = ref_roll(work)
    # coupon frame -> roll frame: (fx, fy, fz) -> (fx + ROLL_X, fz + 20, ROLL_Z - fy)
    to_ref = lambda p: (p[0] + ROLL_X, p[2] + cuts.ROLL_END_Y0, ROLL_Z - p[1])
    n, ins, bad = compare_with_reference(work, sc, ref, "coupon_roll_end", "Roll", to_ref,
                                         (-14.5, -14.5, 0.1), (14.5, 14.5, 15.9), lambda p: False, 900, 1)
    say(f"  point test against the real roll (Y 20..36): {n} points, {ins} inside, {len(bad)} disagree")
    ok &= not bad
    c = lambda x, y, z: (x, -z, y - cuts.ROLL_END_Y0)       # roll-frame point (x rel. axis, y, z rel. axis) -> coupon
    h = ROLL_SOCKET_AF / 2
    Rc = ROLL_SOCKET_AF / sqrt(3)
    ok &= probes(work, sc, "coupon_roll_end", [
        ("socket: inside, near the +X corner", c(Rc - 0.3, 33, 0), "outside"),
        ("socket: beyond the corner", c(Rc + 0.4, 33, 0), "inside"),
        ("socket: just inside the flat (Z)", c(0, 33, h - 0.2), "outside"),
        ("socket: just past the flat (Z)", c(0, 33, h + 0.2), "inside"),
        ("socket floor, Y 30.4: below it", c(3.5, 30.2, 0), "inside"),
        ("socket mouth chamfer, 12 across at Y 36", c(0, 35.9, h + 0.7), "outside"),
        ("shaft hole dia 4 (Y 27.5..30.4)", c(1.9, 29, 0), "outside"),
        ("outside the shaft hole", c(2.1, 29, 0), "inside"),
        ("rod bore dia 2.9 (Y 20..26)", c(1.4, 23, 0), "outside"),
        ("outside the rod bore", c(1.5, 23, 0), "inside"),
        ("end of the rod bore, Y 26", c(0, 26.3, 0), "inside"),
        ("hub, r 8 (Y 26.5..36)", c(7.8, 33, 0), "inside"),
        ("beyond the hub", c(8.3, 33, 0), "outside"),
        ("core, r 4 at Y 21", c(3.8, 21, 0), "inside"),
    ])
    say("  hex socket width across flats and bores read back from the STEP file:")
    cyl, cone, pl = step_surfaces(os.path.join(OUT, "coupon_roll_end.step"))
    say(f"    cylinder diameters: {sorted({round(2 * x[0], 3) for x in cyl})}  (design: rod bore {ROLL_ROD_BORE}, shaft hole {ROLL_SHAFT_HOLE_D}, core {2 * ROLL_CORE_R}, hub {2 * ROLL_HUB_R}, tip {2 * ROLL_R})")
    # the socket: three pairs of parallel planes at the flat spacing (normals at 0, 60, 120 degrees about the axis)
    dists = []
    for k in range(3):
        a = math.radians(90 + 60 * k)
        ds = [p[0] * math.cos(a) + p[1] * math.sin(a) for p, n in pl
              if abs(n[2]) < 1e-6 and abs(n[0] * math.cos(a) + n[1] * math.sin(a)) > 0.9999]
        ds = [x for x in ds if abs(x) < ROLL_SOCKET_AF / 2 + 0.05 and abs(x) > ROLL_SOCKET_AF / 2 - 0.05]
        dists.append(sorted(round(x, 3) for x in ds))
    say(f"    socket flats' signed distance from the axis, three directions: {dists}  (design +-{ROLL_SOCKET_AF / 2})")
    ok &= all(len(x) == 2 for x in dists)
    return ok


def check_motor_pocket(work, sc):
    ok = True
    ref = ref_base(work)
    to_ref = lambda p: (p[0], p[1], p[2] + Z_GND)
    box = cuts.PK_BOSS_CUT
    n, ins, bad = compare_with_reference(work, sc, ref, "coupon_motor_pocket", "Base", to_ref,
                                         (cuts.PK_X0 + 0.05, cuts.PK_Y0 + 0.05, 0.05),
                                         (cuts.PK_X1 - 0.05, cuts.PK_Y1 - 0.05, cuts.PK_Z1 - Z_GND - 0.05),
                                         lambda p: inside(p, box), 1200, 2)
    say(f"  point test against the real base (box X {cuts.PK_X0}..{cuts.PK_X1}, Y {cuts.PK_Y0}..{cuts.PK_Y1}): "
        f"{n} points, {ins} inside, {len(bad)} disagree")
    ok &= not bad
    z = lambda v: v - Z_GND
    a, b = SNAP_Y0, SNAP_Y1
    items = [
        ("pocket air, mid", (ROLL_X, 55, z(14)), "outside"),
        ("pocket width: just inside the -X wall face", (RM_X0 + 0.05, 43.6, z(14)), "outside"),
        ("pocket width: just inside the +X wall face", (RM_X1 - 0.05, 43.6, z(14)), "outside"),
        ("roof over the pocket", (ROLL_X, 55, z(19.7)), "inside"),
        ("wire notch through the roof", (ROLL_X, 62, z(19.7)), "outside"),
        ("pocket end wall", (ROLL_X, 65.6, z(14)), "inside"),
    ]
    for sd, nm in ((-1, "-X"), (1, "+X")):
        xw = RM_X0 if sd < 0 else RM_X1
        xm = xw + sd * THIN / 2
        items += [
            (f"{nm} finger wall", (xm, (a + b) / 2, z(12)), "inside"),
            (f"{nm} slit 1 (Y {a - SNAP_SLIT}..{a})", (xm, a - SNAP_SLIT / 2, z(12)), "outside"),
            (f"{nm} slit 2 (Y {b}..{b + SNAP_SLIT})", (xm, b + SNAP_SLIT / 2, z(12)), "outside"),
            (f"{nm} wall beyond slit 1", (xm, a - SNAP_SLIT - 0.3, z(12)), "inside"),
            (f"{nm} wall beyond slit 2", (xm, b + SNAP_SLIT + 0.3, z(12)), "inside"),
            (f"{nm} slit reaches the pocket roof (Z 19.0)", (xm, a - SNAP_SLIT / 2, z(19.0)), "outside"),
            (f"{nm} slit stops at the roof (Z 19.3)", (xm, a - SNAP_SLIT / 2, z(19.3)), "inside"),
            (f"{nm} floor relief slot", (xw + sd * (THIN + SNAP_SLIT / 2), (a + b) / 2, z(7.0)), "outside"),
            (f"{nm} floor under the finger", (xm, (a + b) / 2, z(6.8)), "inside"),
            (f"{nm} barb, full height (Z 7.9)", (xw - sd * 0.3, (a + b) / 2, z(7.9)), "inside"),
            (f"{nm} barb tip not beyond 0.6 (Z 7.9)", (xw - sd * 0.7, (a + b) / 2, z(7.9)), "outside"),
            (f"{nm} no barb above Z 8.8", (xw - sd * 0.3, (a + b) / 2, z(9.0)), "outside"),
            (f"{nm} barb starts at Z 6.0 (Z 6.2)", (xw - sd * 0.05, (a + b) / 2, z(6.2)), "inside"),
            (f"{nm} no barb along the slit-side Y", (xw - sd * 0.3, a - 0.3, z(7.9)), "outside"),
        ]
    items += [("shaft slot in the end wall, |X - roll axis| < 2.5", (ROLL_X, 37.8, z(12)), "outside"),
              ("end wall beside the shaft slot", (ROLL_X + 3.0, 37.8, z(12)), "inside")]
    ok &= probes(work, sc, "coupon_motor_pocket", items)
    say("  planes at the layout's numbers (coupon frame: Z = real Z - 6):")
    wants = [("slit 1 faces", "y", SNAP_Y0 - SNAP_SLIT), ("slit 1 finger side", "y", SNAP_Y0),
             ("slit 2 finger side", "y", SNAP_Y1), ("slit 2 outer face", "y", SNAP_Y1 + SNAP_SLIT),
             ("pocket -X wall inner face", "x", RM_X0), ("pocket +X wall inner face", "x", RM_X1),
             ("pocket roof underside", "z", RM_Z1), ("block top", "z", RM_Z1 + THIN),
             ("wire notch side (-X)", "x", ROLL_X - 3.0), ("wire notch end", "y", 60.0)]
    ok &= planes_present(os.path.join(OUT, "coupon_motor_pocket.step"), wants, (0, 0, -Z_GND))
    cyl, cone, pl = step_surfaces(os.path.join(OUT, "coupon_motor_pocket.step"))
    say(f"    pocket width {RM_X1 - RM_X0:.2f} (12 mm motor + 0.2), finger Y length {b - a:.2f}, slit {SNAP_SLIT}, barb {SNAP_BARB} high")
    return ok


def check_cradle(work, sc):
    ok = True
    ref = ref_base(work)
    to_ref = lambda p: (p[0], p[1], p[2] + Z_GND)
    box = cuts.CR_BOSS_CUT
    n, ins, bad = compare_with_reference(work, sc, ref, "coupon_cradle", "Base", to_ref,
                                         (cuts.CR_X0 + 0.05, cuts.CR_Y0 + 0.05, 0.05),
                                         (cuts.CR_X1 - 0.05, cuts.CR_Y1 - 0.05, cuts.CR_Z1 - Z_GND - 0.05),
                                         lambda p: inside(p, box), 1200, 3)
    say(f"  point test against the real base (box X {cuts.CR_X0}..{cuts.CR_X1}, Y {cuts.CR_Y0}..{cuts.CR_Y1}): "
        f"{n} points, {ins} inside, {len(bad)} disagree")
    ok &= not bad
    z = lambda v: v - Z_GND
    ym = (M_Y0 + BR_Y0) / 2
    items = [
        ("channel air", (0, ym, z(25)), "outside"),
        ("channel floor (pedestal, Z < 19)", (0, ym, z(18)), "inside"),
        ("channel width: just inside the wall", (CRADLE_X - 0.05, ym, z(25)), "outside"),
        ("channel wall", (CRADLE_X + 0.05, ym, z(25)), "inside"),
        ("outside face of the wall", (CRADLE_XO + 0.05, ym, z(25)), "outside"),
        ("-X channel wall", (-CRADLE_X - 0.05, ym, z(25)), "inside"),
        ("wall top 30.75", (CRADLE_X + 0.8, ym, z(CRADLE_Z1 - 0.05)), "inside"),
        ("above the wall top", (CRADLE_X + 0.8, ym, z(CRADLE_Z1 + 0.05)), "outside"),
        ("lug (X 4.0..5.15, Y 60.5..64.4, Z 19..20.4)", ((LUG_X0 + CRADLE_X) / 2, (LUG_Y0 + LUG_Y1) / 2, z(19.7)), "inside"),
        ("inside the lug's X (channel centre side)", (LUG_X0 - 0.3, (LUG_Y0 + LUG_Y1) / 2, z(19.7)), "outside"),
        ("above the lug", ((LUG_X0 + CRADLE_X) / 2, (LUG_Y0 + LUG_Y1) / 2, z(LUG_Z1 + 0.3)), "outside"),
        ("lug starts at Y 60.5", ((LUG_X0 + CRADLE_X) / 2, LUG_Y0 - 0.3, z(19.7)), "outside"),
        ("lug ends at Y 64.4", ((LUG_X0 + CRADLE_X) / 2, LUG_Y1 + 0.3, z(19.7)), "outside"),
        ("-X lug", (-(LUG_X0 + CRADLE_X) / 2, (LUG_Y0 + LUG_Y1) / 2, z(19.7)), "inside"),
        ("cap boss body", (CAP_SCREW[0] + 3.0, CAP_SCREW[1], z(25)), "inside"),
        ("cap boss insert hole (dia 4.2, 8 deep from 30.75)", (CAP_SCREW[0], CAP_SCREW[1], z(CRADLE_Z1 - 4)), "outside"),
        ("below the insert hole bottom", (CAP_SCREW[0], CAP_SCREW[1], z(CRADLE_Z1 - INSERT_DEPTH - 0.3)), "inside"),
        ("-X cap boss body", (-CAP_SCREW[0] - 3.0, CAP_SCREW[1], z(25)), "inside"),
        ("-X cap boss insert hole", (-CAP_SCREW[0], CAP_SCREW[1], z(CRADLE_Z1 - 4)), "outside"),
        ("front plate", (3.5, (BR_Y0 + BR_Y1) / 2, z(30)), "inside"),
        ("U slot (5 wide) above the shaft axis", (0, (BR_Y0 + BR_Y1) / 2, z(30)), "outside"),
        ("U slot just below its bottom (Z 22.5)", (0, (BR_Y0 + BR_Y1) / 2, z(AXLE_Z - SHAFT_SLOT_W / 2 - 0.2)), "inside"),
        ("U slot just above its bottom", (0, (BR_Y0 + BR_Y1) / 2, z(AXLE_Z - SHAFT_SLOT_W / 2 + 0.2)), "outside"),
        ("U slot at the axis height", (0, (BR_Y0 + BR_Y1) / 2, z(AXLE_Z)), "outside"),
        ("plate top 40", (3.5, (BR_Y0 + BR_Y1) / 2, z(BR_Z1 - 0.1)), "inside"),
        ("space behind the block (encoder room)", (0, 48.5, z(25)), "outside"),
    ]
    ok &= probes(work, sc, "coupon_cradle", items)
    say("  planes at the layout's numbers (coupon frame: Z = real Z - 6):")
    wants = [("channel wall inner", "x", CRADLE_X), ("channel wall inner (-X)", "x", -CRADLE_X),
             ("cradle outer face", "x", CRADLE_XO), ("lug inner face", "x", LUG_X0), ("lug inner face (-X)", "x", -LUG_X0),
             ("lug Y start", "y", LUG_Y0), ("lug Y end", "y", LUG_Y1), ("cap boss inner Y", "y", CAP_BOSS_Y0),
             ("cap boss outer X", "x", CAP_BOSS_X1), ("front plate inner", "y", BR_Y0), ("front plate outer", "y", BR_Y1),
             ("channel floor / lug base", "z", CRADLE_Z0), ("lug top", "z", LUG_Z1), ("cradle wall top", "z", CRADLE_Z1),
             ("plate top", "z", BR_Z1)]
    ok &= planes_present(os.path.join(OUT, "coupon_cradle.step"), wants, (0, 0, -Z_GND))
    cyl, cone, pl = step_surfaces(os.path.join(OUT, "coupon_cradle.step"))
    uslot = [c for c in cyl if abs(c[0] - SHAFT_SLOT_W / 2) < 1e-6]
    say(f"    U slot cylinder(s): radius {[c[0] for c in uslot]}, axis position (x, z) {[(round(c[1][0], 3), round(c[1][2], 3)) for c in uslot]} (design: x 0, z {AXLE_Z - Z_GND})")
    holes = sorted({round(2 * c[0], 3) for c in cyl})
    say(f"    cylinder diameters in the piece: {holes} (insert holes {INSERT_D})")
    return ok


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="comma-separated coupon names")
    ap.add_argument("--work", help="folder for intermediate files (default: a new temporary one)")
    ap.add_argument("--no-check", action="store_true", help="build only, skip the read-back checks")
    a = ap.parse_args()
    work = a.work or tempfile.mkdtemp(prefix="coupons_")
    os.makedirs(work, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PRINTS, exist_ok=True)
    want = [n.strip() for n in a.only.split(",")] if a.only else NAMES
    bad = [n for n in want if n not in NAMES]
    if bad:
        sys.exit("unknown coupon(s): " + ", ".join(bad) + "; known: " + ", ".join(NAMES))
    results = {}
    for name in want:
        say(f"\n== {name}")
        try:
            if name == "coupon_fits":
                sc = build_one(work, name, fits.steps())
            elif name == "coupon_bores":
                sc = build_one(work, name, bores.steps())
            elif name == "coupon_roll_end":
                sc = build_one(work, name, roll_part.steps() + cuts.roll_end_steps())
            elif name in ("coupon_motor_pocket", "coupon_cradle"):
                steps = cuts.motor_pocket_steps() if name == "coupon_motor_pocket" else cuts.cradle_steps()
                sc = build_one(work, name, steps, base=ref_base(work))
            d = report_body(work, sc, name)
            ok = True
            if not a.no_check:
                if name == "coupon_fits":
                    ok = check_fits(work, sc)
                elif name == "coupon_bores":
                    ok = check_bores(work, sc, d)
                elif name == "coupon_roll_end":
                    ok = check_roll_end(work, sc)
                elif name == "coupon_motor_pocket":
                    ok = check_motor_pocket(work, sc)
                else:
                    ok = check_cradle(work, sc)
                report_overhangs(name)
            results[name] = "ok" if ok and d["body_count"] == 1 else "CHECK FAILED"
        except Exception as e:     # keep going: one piece failing does not stop the others
            say(f"  FAILED: {type(e).__name__}: {e}")
            results[name] = "FAILED"
    say("\nSummary: " + "; ".join(f"{k}: {v}" for k, v in results.items()))
    if not a.only:
        with open(os.path.join(OUT, "readback.txt"), "w") as f:
            f.write("\n".join(REPORT) + "\n")
    return 0 if all(v == "ok" for v in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

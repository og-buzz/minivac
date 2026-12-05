#!/usr/bin/env python3
"""Pin-escape (fan-out) feasibility trial for three fine-pitch footprints.

Footprints (copied, rotation 0, from the layouts; the layouts are only read):
  U2  BQ25798 VQFN-29, 0.4 mm pitch      pcb/power/layouts/default/default.kicad_pcb
  U12 STM32 LQFP-64, 0.5 mm pitch        pcb/control/layouts/default/default.kicad_pcb
  U10 LGA-14 gyro, 0.5 mm pitch          pcb/control/layouts/default/default.kicad_pcb

Rules under test (a board house's standard 1 oz outer-copper process):
  track >= 0.127, copper clearance >= 0.152, via 0.60 / 0.30 drill (ring 0.15),
  no via on or touching any pad, via >= 0.152 from other-net copper,
  hole-to-hole (edge to edge) >= 0.25.

What it does, per footprint:
  1. Builds a scratch 4-layer 1.6 mm board under pcb/control/build/escape/<name>/
     holding only the footprint copy, with the pad nets created on the new board,
     plus a .kicad_pro and .kicad_dru carrying the rules above.
  2. Gives EVERY pad a 0.127 mm F.Cu escape: straight out from the pad centre,
     perpendicular to its package edge, Ls beyond the pad's outer end; then one
     angled segment (fan); then, for the far row, a straight run to the via.
     Adjacent pads of one net share one via.  Consecutive vias along an edge are
     q apart (alternating near row / far row, so each row has pitch 2q >= 0.8
     and a far-row track passes between two near-row vias).  No via sits under
     the package.  Ls, near-row distance and q are searched (smallest fan-out
     bounding box that passes the geometry check wins).
  3. Checks the geometry in this script (pads as their real polygons from
     pad.GetEffectivePolygon(F.Cu), vias as circles r 0.30): via-to-pad, track-to-
     track (other nets), via-to-track, track-to-pad, via-to-via.
  4. Runs `kicad-cli pcb drc --severity-all --format json` on the scratch board.
  5. Exports F.Cu + F.Fab + Edge.Cuts to SVG and PNG (inkscape).
  6. U2 only: a second board (U2_tongue) where the top edge is replaced by the
     ground-pin guidance: pin 27 gets a 0.2 mm copper tongue straight out between
     pins 26 (CHG_SW2) and 28 (CHG_SW1), 1.2 mm beyond the pad end, ending in a
     bar with two GND vias side by side; SW1/SW2 leave as 0.2 mm tracks.

Run (system python3, KiCad 9 python module, kicad-cli and inkscape on PATH):
    python3 pcb/control/escape_trial.py
Outputs: pcb/power/escape_U2.png, pcb/control/escape_U12.png,
         pcb/control/escape_U10.png, scratch files in pcb/control/build/escape/.

Arithmetic (printed at run time, per edge): pad pitch, pad width, gap between
pads; a 0.127 track fits between two pads only if gap >= 0.152+0.127+0.152 = 0.431;
gap between adjacent parallel escape tracks = pitch - 0.127.
"""
import json
import math
import os
import shutil
import subprocess
import sys

import pcbnew
from pcbnew import FromMM, VECTOR2I

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "build", "escape")

TRK_W = 0.127
CLR = 0.152
VIA_D = 0.60
VIA_R = VIA_D / 2
DRILL = 0.30
H2H = 0.25
EDGE_CLR = 0.2
MARGIN = 1.0
SEARCH_CLR = CLR + 0.001   # search target slightly above the rule (rounding)
CENTER = (100.0, 100.0)    # footprint centre on the scratch board, mm

SRC = {
    "U2": ("pcb/power/layouts/default/default.kicad_pcb", "U2",
           "pcb/power/escape_U2.png"),
    "U12": ("pcb/control/layouts/default/default.kicad_pcb", "U12",
            "pcb/control/escape_U12.png"),
    "U10": ("pcb/control/layouts/default/default.kicad_pcb", "U10",
            "pcb/control/escape_U10.png"),
}

# ---------------------------------------------------------------- geometry


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def pt_seg(p, a, b):
    ab = sub(b, a)
    L2 = dot(ab, ab)
    if L2 == 0:
        return math.dist(p, a)
    t = max(0.0, min(1.0, dot(sub(p, a), ab) / L2))
    return math.dist(p, (a[0] + t * ab[0], a[1] + t * ab[1]))


def _orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def seg_seg(a, b, c, d):
    d1, d2 = _orient(a, b, c), _orient(a, b, d)
    d3, d4 = _orient(c, d, a), _orient(c, d, b)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and d1 * d2 != 0 and d3 * d4 != 0:
        return 0.0
    return min(pt_seg(a, c, d), pt_seg(b, c, d), pt_seg(c, a, b), pt_seg(d, a, b))


def inside(poly, p):
    c = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]):
            x = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x > p[0]:
                c = not c
    return c


def poly_pt(poly, p):
    if inside(poly, p):
        return 0.0
    return min(pt_seg(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def poly_seg(poly, a, b):
    if inside(poly, a) or inside(poly, b):
        return 0.0
    return min(seg_seg(a, b, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


# ---------------------------------------------------------------- footprint

def load_pads(rel, ref):
    """Copy footprint `ref`, rotate to 0 and read pads (never saves the source).
    Returns (footprint copy, pad list in mm relative to the footprint centre)."""
    src = pcbnew.LoadBoard(os.path.join(ROOT, rel))
    fp0 = src.FindFootprintByReference(ref)
    fp = pcbnew.FOOTPRINT(fp0)
    fp.SetOrientationDegrees(0)
    c = fp.GetPosition()
    pads = []
    for p in fp.Pads():
        ps = p.GetEffectivePolygon(pcbnew.F_Cu)
        ol = ps.Outline(0)
        poly = [((ol.CPoint(i).x - c.x) / 1e6, (ol.CPoint(i).y - c.y) / 1e6)
                for i in range(ol.PointCount())]
        q = p.GetPosition()
        pads.append(dict(num=p.GetNumber(), net=p.GetNetname() or ("NC_" + p.GetNumber()),
                         c=((q.x - c.x) / 1e6, (q.y - c.y) / 1e6), poly=poly))
    return fp, pads, src  # src kept alive so the copy stays valid


def edge_of(ref, pad):
    n = int(pad["num"])
    if ref == "U2":
        if n <= 8:
            return (-1, 0)
        if n <= 15:
            return (0, 1)
        if n <= 24:
            return (1, 0)
        return (0, -1)
    x, y = pad["c"]
    if abs(x) > abs(y):
        return (1 if x > 0 else -1, 0)
    return (0, 1 if y > 0 else -1)


def xy(n, tv, nn, tt):
    return (n[0] * nn + tv[0] * tt, n[1] * nn + tv[1] * tt)


# ---------------------------------------------------------------- fan-out

def build_edges(ref, pads):
    """Group pads per edge, sorted along the edge, adjacent same-net pads grouped."""
    edges = {}
    for p in pads:
        n = edge_of(ref, p)
        p["n"] = n
        p["tv"] = (-n[1], n[0])
        p["t"] = dot(p["c"], p["tv"])
        p["o"] = max(dot(q, n) for q in p["poly"])          # outer end along n
        p["cn"] = dot(p["c"], n)
        p["w"] = max(dot(q, p["tv"]) for q in p["poly"]) - min(dot(q, p["tv"]) for q in p["poly"])
        edges.setdefault(n, []).append(p)
    out = {}
    for n, lst in edges.items():
        lst.sort(key=lambda p: p["t"])
        groups = []
        for p in lst:
            if groups and groups[-1][0]["net"] == p["net"] and p["t"] - groups[-1][-1]["t"] < 0.6:
                groups[-1].append(p)
            else:
                groups.append([p])
        out[n] = (lst, groups)
    return out


def fan_edge(n, lst, groups, Ls, dn, q, row_gap=0.6, pass_back=0.55, w=TRK_W):
    """Tracks and vias for one edge. Returns (tracks, vias) or None if invalid."""
    tv = (-n[1], n[0])
    E = max(p["o"] for p in lst)
    pitch = min(b["t"] - a["t"] for a, b in zip(lst, lst[1:])) if len(lst) > 1 else 0.5
    scale = q / pitch
    tc = (lst[0]["t"] + lst[-1]["t"]) / 2
    gc = [sum(p["t"] for p in g) / len(g) - tc for g in groups]
    xs = []
    for i, c in enumerate(gc):
        x = c * scale
        if xs and x < xs[-1] + q:
            x = xs[-1] + q
        xs.append(x)
    shift = sum(gc) / len(gc) - sum(xs) / len(xs)
    xs = [x + shift + tc for x in xs]
    yn = E + dn
    yf = yn + row_gap
    ypass = yn - pass_back
    tracks, vias = [], []
    for gi, g in enumerate(groups):
        far = gi % 2 == 1
        xv = xs[gi]
        yv = yf if far else yn
        for p in g:
            s = p["o"] + Ls
            pts = [xy(n, tv, p["cn"], p["t"]), xy(n, tv, s, p["t"])]
            if far:
                if ypass - s < 0.02:
                    return None
                pts += [xy(n, tv, ypass, xv), xy(n, tv, yv, xv)]
            else:
                if yv - s < 0.02:
                    return None
                pts += [xy(n, tv, yv, xv)]
            for k, (a, b) in enumerate(zip(pts, pts[1:])):
                kind = "straight" if k == 0 else ("diag" if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 0 and
                                                  abs(dot(sub(b, a), tv)) > 1e-9 else "vert")
                tracks.append(dict(a=a, b=b, w=w, net=g[0]["net"], kind=kind, edge=n))
        vias.append(dict(p=xy(n, tv, yv, xv), net=g[0]["net"], edge=n))
    return tracks, vias


def build_all(edges, Ls, dn, q, skip=()):
    tracks, vias = [], []
    for n, (lst, groups) in edges.items():
        if n in skip:
            continue
        r = fan_edge(n, lst, groups, Ls, dn, q)
        if r is None:
            return None
        tracks += r[0]
        vias += r[1]
    return tracks, vias


# ---------------------------------------------------------------- checks

def _bb(pts, r=0.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)


FAR = 1.0   # search pre-filter distance; the final report uses 1e3 (exact minima)


def _far(a, b, lim=None):
    lim = FAR if lim is None else lim
    """True if bounding boxes are more than lim apart (distance not needed)."""
    return (a[0] > b[2] + lim or b[0] > a[2] + lim or a[1] > b[3] + lim or b[1] > a[3] + lim)


def check(pads, tracks, vias):
    m = dict(via_pad=9e9, via_via=9e9, via_trk=9e9, trk_trk=9e9, trk_trk_fan=9e9,
             trk_pad=9e9, max_angle=0.0)
    for p in pads:
        p.setdefault("bb", _bb(p["poly"]))
    for t in tracks:
        t["bb"] = _bb([t["a"], t["b"]])
    for v in vias:
        v["bb"] = _bb([v["p"]])
    for v in vias:
        for p in pads:
            if not _far(v["bb"], p["bb"]):
                m["via_pad"] = min(m["via_pad"], poly_pt(p["poly"], v["p"]) - VIA_R)
    for i, a in enumerate(vias):
        for b in vias[i + 1:]:
            m["via_via"] = min(m["via_via"], math.dist(a["p"], b["p"]) - VIA_D)
    for v in vias:
        for t in tracks:
            if t["net"] != v["net"] and not _far(v["bb"], t["bb"]):
                m["via_trk"] = min(m["via_trk"], pt_seg(v["p"], t["a"], t["b"]) - VIA_R - t["w"] / 2)
    for i, a in enumerate(tracks):
        for b in tracks[i + 1:]:
            if a["net"] == b["net"] or _far(a["bb"], b["bb"]):
                continue
            g = seg_seg(a["a"], a["b"], b["a"], b["b"]) - (a["w"] + b["w"]) / 2
            m["trk_trk"] = min(m["trk_trk"], g)
            if a["kind"] == "diag" and b["kind"] == "diag":
                m["trk_trk_fan"] = min(m["trk_trk_fan"], g)
    for t in tracks:
        for p in pads:
            if p["net"] != t["net"] and not _far(t["bb"], p["bb"]):
                m["trk_pad"] = min(m["trk_pad"], poly_seg(p["poly"], t["a"], t["b"]) - t["w"] / 2)
        if t["kind"] == "diag":
            n = t["edge"]
            d = sub(t["b"], t["a"])
            ang = math.degrees(math.atan2(abs(dot(d, (-n[1], n[0]))), abs(dot(d, n))))
            m["max_angle"] = max(m["max_angle"], ang)
    return m


def passes(m, clr=SEARCH_CLR):
    return (m["via_pad"] >= clr and m["via_via"] >= clr and m["via_trk"] >= clr and
            m["trk_trk"] >= clr and m["trk_pad"] >= clr and m["via_via"] + DRILL >= H2H)


def bbox(tracks, vias):
    xs, ys = [], []
    for t in tracks:
        for p in (t["a"], t["b"]):
            xs.append(p[0]); ys.append(p[1])
    for v in vias:
        xs += [v["p"][0] - VIA_R, v["p"][0] + VIA_R]
        ys += [v["p"][1] - VIA_R, v["p"][1] + VIA_R]
    return min(xs), min(ys), max(xs), max(ys)


def search(pads, edges, skip=()):
    best = None
    for q in (0.6, 0.65, 0.7, 0.8):
        for Ls in (0.15, 0.25, 0.35, 0.5, 0.7):
            for dn in [0.6 + 0.1 * i for i in range(0, 17)]:
                r = build_all(edges, Ls, dn, q, skip)
                if r is None:
                    continue
                m = check(pads, *r)
                if not passes(m):
                    continue
                x0, y0, x1, y1 = bbox(*r)
                area = (x1 - x0) * (y1 - y0)
                if best is None or area < best[0]:
                    best = (area, Ls, dn, q, m)
    return best


# ---------------------------------------------------------------- ground tongue (U2)

def tongue_top(edges, top, T=1.2, bar=0.4, xsw=1.3, x_o=1.7, ns=0.45):
    """Top edge replaced by the pin-27 ground tongue arrangement."""
    lst, _ = edges[top]
    n = top
    tv = (-n[1], n[0])
    byn = {p["num"]: p for p in lst}
    E = max(p["o"] for p in lst)
    t0 = byn["27"]["t"]
    nT = E + T
    tracks, vias = [], []
    gnd = byn["27"]["net"]
    tracks.append(dict(a=xy(n, tv, byn["27"]["cn"], t0), b=xy(n, tv, nT, t0), w=0.2, net=gnd, kind="tongue", edge=n))
    tracks.append(dict(a=xy(n, tv, nT, t0 - bar), b=xy(n, tv, nT, t0 + bar), w=0.2, net=gnd, kind="tongue", edge=n))
    for sgn in (-1, 1):
        vias.append(dict(p=xy(n, tv, nT, t0 + sgn * bar), net=gnd, edge=n))
    for num, sgn, width, xt, ext in (("26", 1, 0.2, xsw, 1.0), ("28", -1, 0.2, xsw, 1.0),
                                    ("25", 1, TRK_W, x_o, 0.4), ("29", -1, TRK_W, x_o, 0.4)):
        p = byn[num]
        net = p["net"]
        xt_ = t0 + sgn * xt
        # straight out (own width), then diagonal to level nT, then straight to the via
        pts = [xy(n, tv, p["cn"], p["t"]), xy(n, tv, E + ns, p["t"]),
               xy(n, tv, nT, xt_), xy(n, tv, nT + ext, xt_)]
        kinds = ["straight", "diag", "vert"]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            tracks.append(dict(a=a, b=b, w=width, net=net, kind=kinds[k], edge=n))
        vias.append(dict(p=pts[-1], net=net, edge=n))
    return tracks, vias


# ---------------------------------------------------------------- scratch board / DRC

def make_pro(path_base, name):
    rules = {
        "min_clearance": CLR, "min_track_width": TRK_W, "min_via_diameter": VIA_D,
        "min_through_hole_diameter": DRILL, "min_via_annular_width": 0.15,
        "min_copper_edge_clearance": EDGE_CLR, "min_hole_to_hole": H2H,
        "min_hole_clearance": CLR, "min_microvia_diameter": 0.2, "min_microvia_drill": 0.1,
        "min_resolved_spokes": 2, "min_silk_clearance": 0.0, "min_text_height": 0.8,
        "min_text_thickness": 0.08, "min_connection_width": 0.0, "min_via_annular_width": 0.15,
    }
    pro = {
        "board": {"design_settings": {
            "rules": rules,
            "defaults": {"board_outline_line_width": 0.05, "copper_line_width": 0.2},
            "rule_severities": {},
        }},
        "meta": {"filename": name + ".kicad_pro", "version": 3},
        "net_settings": {"classes": [{
            "name": "Default", "clearance": CLR, "track_width": TRK_W,
            "via_diameter": VIA_D, "via_drill": DRILL, "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "microvia_diameter": 0.3,
            "microvia_drill": 0.1, "wire_width": 6, "bus_width": 12, "line_style": 0,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
        }], "meta": {"version": 3}, "net_colors": None, "netclass_assignments": None,
            "netclass_patterns": []},
    }
    with open(path_base + ".kicad_pro", "w") as f:
        json.dump(pro, f, indent=2)
    dru = f"""(version 1)
(rule "escape_clearance" (constraint clearance (min {CLR}mm)))
(rule "escape_track" (constraint track_width (min {TRK_W}mm)))
(rule "escape_via" (constraint via_diameter (min {VIA_D}mm)))
(rule "escape_hole" (constraint hole_size (min {DRILL}mm)))
(rule "escape_annular" (constraint annular_width (min 0.15mm)))
(rule "escape_h2h" (constraint hole_to_hole (min {H2H}mm)))
"""
    with open(path_base + ".kicad_dru", "w") as f:
        f.write(dru)


def mm(v):
    return FromMM(v)


def vec(p):
    return VECTOR2I(mm(CENTER[0] + p[0]), mm(CENTER[1] + p[1]))


def make_board(name, fp, pads, tracks, vias):
    d = os.path.join(OUT, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    base = os.path.join(d, name)
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(4)
    bds = b.GetDesignSettings()
    bds.SetBoardThickness(mm(1.6))
    bds.m_TrackMinWidth = mm(TRK_W)
    bds.m_MinClearance = mm(CLR)
    bds.m_ViasMinSize = mm(VIA_D)
    bds.m_MinThroughDrill = mm(DRILL)
    bds.m_ViasMinAnnularWidth = mm(0.15)
    bds.m_CopperEdgeClearance = mm(EDGE_CLR)
    bds.m_HoleToHoleMin = mm(H2H)
    nc = bds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(CLR)); nc.SetTrackWidth(mm(TRK_W))
    nc.SetViaDiameter(mm(VIA_D)); nc.SetViaDrill(mm(DRILL))
    new = pcbnew.FOOTPRINT(fp)
    new.SetOrientationDegrees(0)
    new.SetPosition(VECTOR2I(mm(CENTER[0]), mm(CENTER[1])))
    b.Add(new)
    nets = {}

    def net(nm):
        if nm not in nets:
            ni = pcbnew.NETINFO_ITEM(b, nm)
            b.Add(ni)
            nets[nm] = ni
        return nets[nm]
    for p in new.Pads():
        p.SetNet(net(p.GetNetname() or ("NC_" + p.GetNumber())))
    for t in tracks:
        tr = pcbnew.PCB_TRACK(b)
        tr.SetStart(vec(t["a"])); tr.SetEnd(vec(t["b"]))
        tr.SetWidth(mm(t["w"])); tr.SetLayer(pcbnew.F_Cu); tr.SetNet(net(t["net"]))
        b.Add(tr)
    for v in vias:
        via = pcbnew.PCB_VIA(b)
        via.SetViaType(pcbnew.VIATYPE_THROUGH)
        via.SetPosition(vec(v["p"]))
        via.SetWidth(mm(VIA_D))
        via.SetDrill(mm(DRILL))
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        via.SetNet(net(v["net"]))
        b.Add(via)
    x0, y0, x1, y1 = bbox(tracks, vias)
    for p in pads:
        for q in p["poly"]:
            x0, y0, x1, y1 = min(x0, q[0]), min(y0, q[1]), max(x1, q[0]), max(y1, q[1])
    x0 -= MARGIN; y0 -= MARGIN; x1 += MARGIN; y1 += MARGIN
    sh = pcbnew.PCB_SHAPE(b)
    sh.SetShape(pcbnew.SHAPE_T_RECT)
    sh.SetStart(vec((x0, y0))); sh.SetEnd(vec((x1, y1)))
    sh.SetLayer(pcbnew.Edge_Cuts); sh.SetWidth(mm(0.05))
    b.Add(sh)
    make_pro(base, name)
    b.Save(base + ".kicad_pcb")
    return base, (x1 - x0, y1 - y0)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "Debug" not in l)


def drc(base):
    outj = base + "_drc.json"
    run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "--all-track-errors",
         "-o", outj, base + ".kicad_pcb"])
    with open(outj) as f:
        j = json.load(f)
    counts = {}
    for v in j.get("violations", []):
        counts[v["type"]] = counts.get(v["type"], 0) + 1
    return counts, len(j.get("unconnected_items", [])), j


def picture(base, png):
    svg = base + ".svg"
    run(["kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,F.Fab,Edge.Cuts", "--mode-single",
         "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", svg, base + ".kicad_pcb"])
    run(["inkscape", svg, "-o", png, "-w", "1200", "-b", "white"])


# ---------------------------------------------------------------- reporting

def arithmetic(name, edges, tracks, vias, Ls, dn, q, bb):
    print(f"--- {name}: arithmetic")
    need = CLR + TRK_W + CLR
    for n, (lst, groups) in sorted(edges.items()):
        pitch = min(b["t"] - a["t"] for a, b in zip(lst, lst[1:])) if len(lst) > 1 else float("nan")
        w = sorted(p["w"] for p in lst)[len(lst) // 2]
        gap = pitch - w
        print(f"  edge n={n}: {len(lst)} pads, pitch {pitch:.3f}, pad width {w:.3f} (median), gap {gap:.3f}; "
              f"track between pads (needs {need:.3f}): {'yes' if gap >= need else 'NO'}; "
              f"gap between adjacent parallel 0.127 tracks {pitch - TRK_W:.3f}")
    print(f"  chosen: straight run beyond pad end Ls={Ls}, near via row {dn} beyond pad ends, far row "
          f"{dn + 0.6:.2f} beyond; neighbouring vias {q} apart along the edge "
          f"(row pitch {2 * q:.2f} >= 0.8)")
    print(f"  fan-out bounding box {bb[2]-bb[0]:.2f} x {bb[3]-bb[1]:.2f} mm "
          f"(footprint body span in x/y not subtracted)")


def fmt(m):
    m = {k: (v if v < 1e8 else 1.0) for k, v in m.items()}   # >1.0 mm: not evaluated (pre-filter)
    return ("via-pad %.3f, trk-trk %.3f (fanned diag-diag %.3f), via-trk %.3f, trk-pad %.3f, "
            "via-via copper %.3f (hole-hole %.3f), max fan angle %.1f deg" % (
                m["via_pad"], m["trk_trk"], m["trk_trk_fan"], m["via_trk"], m["trk_pad"],
                m["via_via"], m["via_via"] + DRILL, m["max_angle"]))


def trial(name, key, tongue=False):
    rel, ref, png = SRC[key]
    if tongue:
        png = None
    fp, pads, keep = load_pads(rel, ref)
    edges = build_edges(ref, pads)
    top = (0, -1)
    best = search(pads, edges, skip=(top,) if tongue else ())
    if best is None:
        print(name, "no passing parameter set found")
        return None
    _, Ls, dn, q, m = best
    tracks, vias = build_all(edges, Ls, dn, q, skip=(top,) if tongue else ())
    if tongue:
        sel = None
        for xsw in [1.0 + 0.05 * i for i in range(0, 25)]:
            for xo in [xsw + 0.3 + 0.05 * i for i in range(0, 12)]:
                tt, vv = tongue_top(edges, top, xsw=xsw, x_o=xo)
                mm_ = check(pads, tracks + tt, vias + vv)
                if passes(mm_):
                    x0, y0, x1, y1 = bbox(tracks + tt, vias + vv)
                    ar = (x1 - x0) * (y1 - y0)
                    if sel is None or ar < sel[0]:
                        sel = (ar, tt, vv, mm_, xsw, xo)
        if sel is None:
            print(name, "no tongue parameters pass")
            return None
        _, tt, vv, m, xsw, xo = sel
        tracks, vias = tracks + tt, vias + vv
        print(f"  tongue: SW tracks diagonal to {xsw:.2f} from pin 27 axis, pins 25/29 to {xo:.2f}")
    global FAR
    FAR = 1e3
    m = check(pads, tracks, vias)       # exact minima for the report
    FAR = 1.0
    base, size = make_board(name, fp, pads, tracks, vias)
    counts, unconn, j = drc(base)
    bb = bbox(tracks, vias)
    print(f"=== {name}: {len(pads)} pads, {len(vias)} vias, {len(tracks)} track segments")
    print("  geometry minima (mm, copper to copper): " + fmt(m))
    print(f"  DRC violations by type: {counts if counts else 'none'}; unconnected items: {unconn}")
    arithmetic(name, edges, tracks, vias, Ls, dn, q, bb)
    if png:
        picture(base, os.path.join(ROOT, png))
    else:
        picture(base, base + ".png")
    if tongue:
        byn = {p["num"]: p for p in pads}
        tr = {k: [t for t in tracks if t["net"] == byn[k]["net"] and t["edge"] == top] for k in ("25", "26", "27", "28", "29")}
        pg = abs(byn["27"]["t"] - byn["26"]["t"]) - 0.2
        print(f"  pin 27 tongue: pad pitch 0.45, pad gap {pg:.3f}; tongue 0.2 wide to {1.2} mm beyond pad end; "
              f"SW tracks 0.2 wide straight 0.45 then diagonal away; GND vias 0.8 apart (copper gap {0.8-VIA_D:.2f})")
        gt = min(seg_seg(a["a"], a["b"], b["a"], b["b"]) - (a["w"] + b["w"]) / 2
                 for a in tr["27"] for b in tr["26"] + tr["28"])
        gv = min(pt_seg(v["p"], t["a"], t["b"]) - VIA_R - t["w"] / 2
                 for v in vias if v["net"] == byn["27"]["net"] and v["edge"] == top
                 for t in tr["26"] + tr["28"])
        print(f"  tongue-to-SW-track min copper gap {gt:.3f}; GND via-to-SW-track min copper gap {gv:.3f}")
    return m, counts


def main():
    os.makedirs(OUT, exist_ok=True)
    trial("U2", "U2")
    trial("U2_tongue", "U2", tongue=True)
    trial("U12", "U12")
    trial("U10", "U10")


if __name__ == "__main__":
    main()

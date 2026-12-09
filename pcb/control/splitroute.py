"""Routing engine of the split boards (pcb/SPLIT.md): the copper of POWER, DRIVES and CONTROL, drawn by script so that a board can
be rebuilt from its files without an autorouter. Imported by splitlib.run_board when a board table has a "route" entry.

The board scripts own every track, via and zone. The copper of a board comes from three sources, drawn in this order by `build`:
  1. its tables (the board table's "route" entry): pours (zones), tracks and vias drawn by script, LOCKED. Points may be pads
     (`P(address, pad, dx, dy)`), so the copper follows a part that the placement moves a little;
  2. the stored routes, `layout_routed.json` next to the board script: the autorouter's tracks and vias and anything routed by hand
     in KiCad and taken in by `adopt`; drawn UNLOCKED;
  3. from the result: a ground pour on the outer layers named in the table and ground stitching vias on a grid wherever one fits
     inside the ground copper of both outer layers, LOCKED. Then every zone is filled.
Every coordinate here is board-local, as in splitlib: x from the left end, y from the FRONT edge, millimetres.

Commands (through the board script, see splitlib.run_board):
    python3 layout_<board>.py                  place, route (tables + stored routes), checks, DRC, pictures
    python3 layout_<board>.py autoroute DIR    Freerouting on a copy in DIR (outside the repository) -> layout_routed.json
    python3 layout_<board>.py autoroute DIR --reuse    read DIR's session file again (after a change to the import)
    python3 layout_<board>.py adopt            take the copper of the board file (hand routing in KiCad) into layout_routed.json

Freerouting (only through the offline wrapper `freerouting-offline`, no network) gets a copy of the board with the table copper
and what it does not know of the board's rules:
  - a pour as LOCKED TRACKS that cover its filled copper (strokes), not as a zone: with `plane_as_obstacle=false` (needed so that
    signals may cross under the bottom ground plane) the router lets other nets run through any zone. The bottom ground plane
    stays a plane, and the router takes ground pads to it by vias;
  - keep-outs: no via within 0.152 mm of any pad (PCBWay's rule, splitlib), no copper inside a fiducial's clearance, no via
    hole nearer than the hole-to-hole rule to a table via; every class clearance widened by ROUTER_CLEARANCE_MARGIN;
  - layer and via costs in the design file's `autoroute_settings` (the command line of 2.6.0 has no option for them): a high
    cost on the ground-plane layer keeps the signals on the top and lets them pass under other copper in short jumps only;
    class_layers can hold a class to some layers (use_layer);
  - optional, from the router table: keepaway ({net: clearance}, a class of its own), apart ([(nets, nets, clearance)], a
    class_class rule between two groups) and join_at ([(address, pad, address, pad)]: the first pad and the table copper from it
    to the second pad on a net of their own, cut back from the second pad, so that the router joins the net there only);
  - optional, reroute ([net, ...]) and reroute_in ([(x0, y0, x1, y1), ...]): a local re-route. Only these nets are routed again;
    the stored routes of every other net go into the copy as LOCKED copper (fixed for the router, like the table copper) and
    are written back unchanged with the new routes. With reroute_in, a listed net keeps (fixed) its copper that lies wholly
    outside the boxes, and the router only joins its pieces again; afterwards copper of the listed nets that leads nowhere is
    pruned (_prune). An entry may be (net, [boxes]) to give that net boxes of its own. join_at and leg entries of nets not in
    the list are left out (their copper is fixed anyway);
  - optional, leg ([(address, pad, address, pad)]): the router draws the line from the first pad (a connector pin) to the
    second (its clamp) as a net of its own (JOIN_<net>, both pads on it), and the rest of the net from the table copper that
    leaves the second pad (a short stub, cut back from the pad in the copy), so the clamp comes first on the line; on import
    the JOIN_ copper goes back on its net;
  - class_layers {"*": [...]} holds every class of the design file to those layers.
On import the vias keep the router's diameter with the drill cut to PCBWay's 0.15 mm ring (nets in class_via_nets take their
class's via), vias of one net too close for the hole-to-hole rule are made one, and a via a little too near another hole is
moved by up to SPREAD_MAX.
"""
import collections
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time

import pcbnew

import splitlib as S

FR_CMD = os.path.expanduser("~/.local/bin/freerouting-offline")
ROUTER_CLEARANCE_MARGIN = 0.03    # added to every class clearance in the router's copy (its clearance model is not KiCad's)
OWN = "route:"                    # name prefix of the zones this module draws (the hole keep-outs and planes of splitlib stay)
LAYER = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu, "In1.Cu": pcbnew.In1_Cu, "In2.Cu": pcbnew.In2_Cu}
LAYER_NAME = {v: k for k, v in LAYER.items()}


def nm(v):
    return pcbnew.FromMM(v)


def mm(v):
    return pcbnew.ToMM(v)


class P:
    """A pad centre (atopile address, pad number) plus an offset in mm (board-local)."""

    def __init__(self, addr, pad, dx=0.0, dy=0.0):
        self.addr, self.pad, self.dx, self.dy = addr, str(pad), dx, dy

    def __repr__(self):
        return f"P({self.addr!r}, {self.pad!r}, {self.dx}, {self.dy})"


class Ctx:
    """The loaded board with its footprints by atopile address and its nets by name."""

    def __init__(self, board):
        self.b = board
        self.fp = {S.addr_of(f): f for f in board.GetFootprints()}
        self.nets = board.GetNetsByName()

    def net(self, name):
        n = self.b.FindNet(name)
        if n is None:
            sys.exit(f"route tables: net {name} is not on the board")
        return n

    def pad(self, addr, num):
        if addr not in self.fp:
            sys.exit(f"route tables: no footprint with the address {addr}")
        pads = [p for p in self.fp[addr].Pads() if p.GetNumber() == str(num)]
        if not pads:
            sys.exit(f"route tables: {addr} has no pad {num}")
        return pads[0]

    def xy(self, pt):
        if isinstance(pt, P):
            x, y = S.rel(self.pad(pt.addr, pt.pad).GetPosition())
            return (round(x + pt.dx, 4), round(y + pt.dy, 4))
        return (float(pt[0]), float(pt[1]))

    def v(self, pt):
        x, y = self.xy(pt)
        return S.pt(x, y)


# ------------------------------------------------------------------------------------------------ drawing
def clear_copper(board):
    """Every track and via, and every zone this module drew (OWN prefix). The hole keep-outs and planes of splitlib.apply stay."""
    for t in list(board.GetTracks()):
        board.RemoveNative(t)
    for z in list(board.Zones()):
        if z.GetZoneName().startswith(OWN):
            board.RemoveNative(z)


def add_track(ctx, net, layer, width, a, b, locked=True):
    t = pcbnew.PCB_TRACK(ctx.b)
    t.SetStart(ctx.v(a))
    t.SetEnd(ctx.v(b))
    t.SetWidth(nm(width))
    t.SetLayer(LAYER[layer])
    t.SetNet(ctx.net(net))
    t.SetLocked(locked)
    ctx.b.Add(t)
    return t


def add_via(ctx, net, pt, dia, drill, locked=True):
    v = pcbnew.PCB_VIA(ctx.b)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetPosition(ctx.v(pt))
    v.SetDrill(nm(drill))
    v.SetWidth(nm(dia))
    v.SetNet(ctx.net(net))
    v.SetLocked(locked)
    ctx.b.Add(v)
    return v


RELIEF_GAP = 0.3                  # thermal relief of a pour: gap round the pad (above the 0.25 mm pour clearance) ...
RELIEF_SPOKE = 0.5                # ... and the width of each of its four spokes (35 um copper)
CONNECT = {"solid": pcbnew.ZONE_CONNECTION_FULL, "thermal": pcbnew.ZONE_CONNECTION_THERMAL,
           "tht_thermal": pcbnew.ZONE_CONNECTION_THT_THERMAL}


def add_pour(ctx, spec, prio):
    """spec: name, net, layer, outline (list of points) or rect (x0, y0, x1, y1), connect (solid | thermal | tht_thermal),
    clearance (mm), min_width (mm)."""
    z = pcbnew.ZONE(ctx.b)
    z.SetLayer(LAYER[spec["layer"]])
    z.SetNet(ctx.net(spec["net"]))
    z.SetZoneName(OWN + spec["name"])
    pts = spec.get("outline")
    if pts is None:
        x0, y0, x1, y1 = spec["rect"]
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ol = z.Outline()             # points copied in (a SHAPE_POLY_SET built in Python and handed over crashes the filler later)
    ol.NewOutline()
    for p in pts:
        q = ctx.v(p)
        ol.Append(q.x, q.y)
    z.SetLocalClearance(nm(spec.get("clearance", 0.25)))
    z.SetMinThickness(nm(spec.get("min_width", 0.25)))
    z.SetPadConnection(CONNECT[spec.get("connect", "solid")])
    z.SetThermalReliefGap(nm(RELIEF_GAP))
    z.SetThermalReliefSpokeWidth(nm(spec.get("spoke", RELIEF_SPOKE)))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetAssignedPriority(prio)
    ctx.b.Add(z)
    return z


def draw_tables(ctx, rc):
    """The table copper, locked. Pours get distinct priorities in table order (later = higher), so fills do not depend on the
    zones' random identifiers (pcb/board/NOTES.md, stage 6, "The fills of adjoining pours")."""
    for i, spec in enumerate(rc.get("pours", [])):
        add_pour(ctx, spec, 10 + i)
    n_t = 0
    for net, layer, width, pts in rc.get("tracks", []):
        for a, b in zip(pts, pts[1:]):
            add_track(ctx, net, layer, width, a, b)
            n_t += 1
    for net, pt, dia, drill in rc.get("vias", []):
        add_via(ctx, net, pt, dia, drill)
    return n_t, len(rc.get("vias", []))


def save_routed(path, source, tracks, vias):
    """layout_routed.json: {"source": text, "tracks": [[net, layer, width, x0, y0, x1, y1]], "vias": [[net, x, y, dia, drill]]},
    board-local mm, one record per line (readable diffs)."""
    with open(path, "w") as f:
        f.write("{\n" + f'"source": {json.dumps(source)},\n"tracks": [\n')
        f.write(",\n".join(json.dumps(t) for t in tracks))
        f.write('\n],\n"vias": [\n')
        f.write(",\n".join(json.dumps(v) for v in vias))
        f.write("\n]\n}\n")


def load_routed(path):
    if not os.path.exists(path):
        return {"tracks": [], "vias": []}
    with open(path) as f:
        return json.load(f)


def draw_routed(ctx, path):
    d = load_routed(path)
    for net, layer, w, x0, y0, x1, y1 in d["tracks"]:
        add_track(ctx, net, layer, w, (x0, y0), (x1, y1), locked=False)
    for net, x, y, dia, drill in d["vias"]:
        add_via(ctx, net, (x, y), dia, drill, locked=False)
    return len(d["tracks"]), len(d["vias"])


def fill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def gnd_pours(ctx, cfg, rc):
    """Ground pours over the whole board on the layers named in rc["gnd_pour_layers"] (lowest priority), 0.5 mm inside the
    outline like the planes. Surface-mount pads and vias join them solid; through-hole pads by thermal reliefs (RELIEF_GAP,
    four RELIEF_SPOKE spokes), so that a ground pin's barrel fills when it is soldered from below, as on In1."""
    W, H = cfg["size"]
    m = 0.5
    for layer in rc.get("gnd_pour_layers", []):
        add_pour(ctx, {"name": f"GND pour {layer}", "net": rc.get("gnd", "GND"), "layer": layer,
                       "rect": (m, m, W - m, H - m), "connect": "tht_thermal",
                       "clearance": rc.get("gnd_pour_clearance", 0.25), "min_width": 0.25}, 1)


def _starved_reliefs(board, cfg):
    """KiCad's own verdict (its DRC run on the board in memory, report in the board's build folder): the through-hole pads whose
    thermal relief reaches a pour by fewer spokes than the board's min_resolved_spokes (2), spokes onto a scrap of pour that
    hangs on that pin alone not counted. [(reference, pad number, layer name)]"""
    rpt = os.path.join(cfg["here"], "build", "relief_drc.rpt")
    os.makedirs(os.path.dirname(rpt), exist_ok=True)
    pcbnew.WriteDRCReport(board, rpt, pcbnew.EDA_UNITS_MM, False)
    with open(rpt) as f:
        text = f.read()
    out = []
    for block in text.split("\n[")[1:]:
        if block.startswith("starved_thermal]"):
            lay = re.search(r"\(layer ([^;]+);", block)
            pad = re.search(r"PTH pad (\S+) \[[^]]*\] of (\S+)", block)
            if not (lay and pad):
                sys.exit("relief: could not read the DRC report " + rpt)
            out.append((pad.group(2), pad.group(1), lay.group(1)))
    return out


def _pour_keepout(ctx, pad, lname, gap):
    """A rule area on one layer that keeps the pours off a pad and its relief gap (tracks, vias and pads allowed)."""
    shape = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(shape, LAYER[lname], nm(gap), nm(0.005), pcbnew.ERROR_OUTSIDE)
    shape.Simplify()
    z = pcbnew.ZONE(ctx.b)
    z.SetIsRuleArea(True)
    z.SetLayer(LAYER[lname])
    z.SetDoNotAllowCopperPour(True)
    z.SetDoNotAllowTracks(False)
    z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(f"{OWN}no pour at {pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}")
    o = shape.Outline(0)
    ol = z.Outline()
    ol.NewOutline()
    for k in range(o.PointCount()):
        ol.Append(o.CPoint(k).x, o.CPoint(k).y)
    ctx.b.Add(z)


def relieve(ctx, cfg):
    """After the fill: a through-hole pin whose relief is starved on a pour (above; a pin among other nets' pins and tracks, which
    can put one spoke only into the pour, or onto a scrap of it) is not joined to that pour at all: a keep-out round the pin and
    its gap on that layer, then the fill again (the scrap that hung on the pin goes with it). Such a pin stays joined through its
    other layers: the In1 plane's spokes, the other outer pour where that has its spokes, its tracks. Returns ["J26.1 B.Cu", ...]."""
    done = []
    for _ in range(3):
        starved = _starved_reliefs(ctx.b, cfg)
        if not starved:
            break
        for ref, num, lname in starved:
            fp = ctx.b.FindFootprintByReference(ref)
            pad = next(p for p in fp.Pads() if p.GetNumber() == num)
            _pour_keepout(ctx, pad, lname, RELIEF_GAP)
            done.append(f"{ref}.{num} {lname}")
        fill(ctx.b)
    return done


def _filled(board, net, layer):
    """The filled copper of a net's zones on a layer (one SHAPE_POLY_SET)."""
    out = pcbnew.SHAPE_POLY_SET()
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != net or not z.IsOnLayer(layer) or not z.HasFilledPolysForLayer(layer):
            continue
        out.BooleanAdd(z.GetFilledPolysList(layer))
    return out


def _covered(poly, x, y, r):
    """True if the disc of radius r round board-local (x, y) lies inside poly (checked at the centre and 12 points of the rim)."""
    for k in range(13):
        if k == 0:
            px, py = x, y
        else:
            a = 2 * math.pi * k / 12
            px, py = x + r * math.cos(a), y + r * math.sin(a)
        if not poly.Contains(S.pt(px, py)):
            return False
    return True


def stitch(ctx, cfg, rc):
    """Ground stitching vias on a grid (rc["stitch"]: pitch, via size) where the via lies inside the ground copper of both outer
    layers with a margin, is clear of every pad (0.2 mm), every hole (0.5 mm hole to hole) and every other via. Locked."""
    st = rc.get("stitch")
    if not st:
        return 0
    pitch, dia, drill = st["pitch"], st["dia"], st["drill"]
    gnd = rc.get("gnd", "GND")
    b = ctx.b
    polys = [_filled(b, gnd, L) for L in (pcbnew.F_Cu, pcbnew.B_Cu)]
    pads = []
    holes = []
    for f in b.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            pads.append((mm(bb.GetLeft()) - S.X0, mm(bb.GetTop()) - S.Y0, mm(bb.GetRight()) - S.X0, mm(bb.GetBottom()) - S.Y0))
            if p.HasHole():
                x, y = S.rel(p.GetPosition())
                holes.append((x, y, mm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2))
    vias = []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            x, y = S.rel(t.GetPosition())
            vias.append((x, y, mm(t.GetWidth(pcbnew.F_Cu)) / 2, mm(t.GetDrillValue()) / 2))
    W, H = cfg["size"]
    n = 0
    r = dia / 2
    margin = st.get("margin", 0.1)
    y = pitch / 2
    while y < H:
        x = pitch / 2
        while x < W:
            ok = all(_covered(pp, x, y, r + margin) for pp in polys)
            if ok:
                for x0, y0, x1, y1 in pads:
                    if S.box_circle_dist((x0, y0, x1, y1), x, y) < r + 0.2:
                        ok = False
                        break
            if ok:
                for hx, hy, hr in holes:
                    if math.hypot(x - hx, y - hy) < hr + drill / 2 + 0.5:
                        ok = False
                        break
            if ok:
                for vx, vy, vr, vd in vias:
                    if math.hypot(x - vx, y - vy) < max(vr + r + 0.2, vd + drill / 2 + 0.5):
                        ok = False
                        break
            if ok:
                add_via(ctx, gnd, (x, y), dia, drill, locked=True)
                vias.append((x, y, r, drill / 2))
                n += 1
            x += pitch
        y += pitch
    return n


def build(board, cfg, routed=True, finish=True, routed_file=None):
    """All copper of the board: tables, stored routes (if routed), ground pours and stitching (if finish), fill. Returns counts."""
    rc = cfg["route"]
    clear_copper(board)
    ctx = Ctx(board)
    nt, nv = draw_tables(ctx, rc)
    rt = rv = 0
    if routed:
        rt, rv = draw_routed(ctx, routed_file or rc["routed_file"])
    ns = 0
    if finish:
        gnd_pours(ctx, cfg, rc)
        fill(board)
        ns = stitch(ctx, cfg, rc)
    fill(board)
    kept_off = relieve(ctx, cfg) if finish else []
    return {"table_tracks": nt, "table_vias": nv, "routed_tracks": rt, "routed_vias": rv, "stitch_vias": ns, "kept_off": kept_off}


# ------------------------------------------------------------------------------------------------ autorouter
def _strokes(poly, width=0.3, step=0.2):
    """Horizontal track segments (board-local) of the given width that lie inside poly and together cover it (scanlines `step`
    apart, each clipped to the polygon shrunk by half the width). The router's view of a pour: fixed copper of its net."""
    shrunk = pcbnew.SHAPE_POLY_SET(poly)
    shrunk.Deflate(nm(width / 2 - 0.001), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, nm(0.005))
    segs = []
    if shrunk.OutlineCount() == 0:
        return segs
    bb = shrunk.BBox()
    y0, y1 = mm(bb.GetTop()) - S.Y0, mm(bb.GetBottom()) - S.Y0
    x0, x1 = mm(bb.GetLeft()) - S.X0, mm(bb.GetRight()) - S.X0
    y = y0
    while y <= y1 + 1e-9:
        # sample the scanline at 0.02 mm and keep the runs inside the shrunk polygon
        run = None
        x = x0
        while x <= x1 + 0.02:
            inside = x <= x1 and shrunk.Contains(S.pt(x, y))
            if inside and run is None:
                run = x
            if not inside and run is not None:
                segs.append((run, y, x - 0.02, y))
                run = None
            x += 0.02
        y += step
    return segs


def _router_copy(cfg, out):
    """A copy of the board in `out` with the table copper only (no stored routes, no ground pours or stitching), each pour
    replaced by locked strokes of its filled copper, the class clearances widened by ROUTER_CLEARANCE_MARGIN (and the router
    table's "keepaway" nets given their own clearance, its "apart" groups classes of their own, its "join_at" copper on nets
    of its own, its "keepouts" as rule areas). Returns the path."""
    rc = cfg["route"]
    here = cfg["here"]
    src = os.path.join(here, "layouts", "default")
    os.makedirs(out, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copy(os.path.join(src, "default" + ext), os.path.join(out, "ar" + ext))
    shutil.copy(os.path.join(src, "fp-lib-table"), os.path.join(out, "fp-lib-table"))
    pro = os.path.join(out, "ar.kicad_pro")
    with open(pro) as f:
        d = json.load(f)
    for c in d["net_settings"]["classes"]:
        c["clearance"] = round(c["clearance"] + ROUTER_CLEARANCE_MARGIN, 3)
    # router "keepaway": {net: clearance}: in the router's copy only, the net gets a class of its own with this clearance, so
    # that other nets are kept that far from it (the board's own classes and DRC rules are not changed)
    for net, cl in rc["router"].get("keepaway", {}).items():
        c = dict(next(c for c in d["net_settings"]["classes"] if c["name"] == "Default"))
        c.update({"name": "KA_" + re.sub(r"\W", "_", net), "clearance": cl, "priority": 0})
        d["net_settings"]["classes"].append(c)
        d["net_settings"]["netclass_patterns"].insert(0, {"netclass": c["name"], "pattern": net})
    # router "apart": [(nets, nets, clearance)]: the two groups of nets kept that far from each other (and only from each
    # other); a net without a keepaway class goes into a class of its group (Default's clearance), and _inject_settings
    # writes the clearance between the classes as a class_class rule
    made = set()
    for i, (ga, gb, _cl) in enumerate(rc["router"].get("apart", [])):
        for side, group in (("A", ga), ("B", gb)):
            own = [n for n in group if n not in rc["router"].get("keepaway", {})]
            name = _apart_class(rc["router"], i, side)
            if own and name not in made:          # a group that repeats an earlier one shares its class
                made.add(name)
                c = dict(next(c for c in d["net_settings"]["classes"] if c["name"] == "Default"))
                c.update({"name": name, "priority": 0})
                d["net_settings"]["classes"].append(c)
                for n in own:
                    d["net_settings"]["netclass_patterns"].insert(0, {"netclass": c["name"], "pattern": n})
    with open(pro, "w") as f:
        json.dump(d, f, indent=2)
    pcb = os.path.join(out, "ar.kicad_pcb")
    b = pcbnew.LoadBoard(pcb)
    build(b, cfg, routed=False, finish=False)
    ctx = Ctx(b)
    reroute = reroute_nets(rc["router"])
    if reroute:
        for n in reroute:
            ctx.net(n)                      # exits if a listed net is not on the board
        kept = kept_routes(rc)
        for net, layer, w, x0, y0, x1, y1 in kept["tracks"]:
            add_track(ctx, net, layer, w, (x0, y0), (x1, y1), locked=True)
        for net, x, y, dia, drill in kept["vias"]:
            add_via(ctx, net, (x, y), dia, drill, locked=True)
    for ea, ep, aa, ap in rc["router"].get("join_at", []):
        if reroute and ctx.pad(ea, ep).GetNetname() not in reroute:
            continue
        _join_at(ctx, P(ea, ep), P(aa, ap), rc["router"].get("keepaway", {}))
    for ea, ep, aa, ap in rc["router"].get("leg", []):
        if reroute and ctx.pad(ea, ep).GetNetname() not in reroute:
            continue
        _leg(ctx, P(ea, ep), P(aa, ap), rc["router"].get("keepaway", {}))
    _pad_keepouts(b)
    # router "keepouts": [(x0, y0, x1, y1)]: board-local rectangles that no new track or via may enter (in the router's copy
    # only; copper already there, kept or table, stays), e.g. a connector's pin field whose anti-pads open the plane below
    for x0, y0, x1, y1 in rc["router"].get("keepouts", []):
        ps = pcbnew.SHAPE_POLY_SET()
        ps.NewOutline()
        for pt in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            q = S.pt(*pt)
            ps.Append(q.x, q.y)
        _rule_area(b, ps, vias_only=False, name="router keep-out (table)")
    n = 0
    for z in list(b.Zones()):
        if not z.GetZoneName().startswith(OWN):
            continue
        lay = z.GetLayer()
        net = z.GetNetname()
        if z.HasFilledPolysForLayer(lay):
            for x0, y0, x1, y1 in _strokes(z.GetFilledPolysList(lay)):
                add_track(ctx, net, LAYER_NAME[lay], 0.3, (x0, y0), (x1, y1), locked=True)
                n += 1
        b.RemoveNative(z)
    b.Save(pcb)
    return pcb, n


def _inside(boxes, x, y):
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in boxes)


def reroute_nets(ar):
    """{net: boxes} of the router table's "reroute" list: a plain name takes "reroute_in" (or [] = all of its copper), a
    (net, boxes) entry its own boxes."""
    out = {}
    for e in ar.get("reroute") or ():
        if isinstance(e, str):
            out[e] = ar.get("reroute_in") or []
        else:
            out[e[0]] = list(e[1])
    return out


def kept_routes(rc):
    """A local re-route (router "reroute"): the stored routes that stay. Every net not in the list keeps all of its copper; a
    listed net keeps the copper that lies wholly outside its boxes (if it has any; else none of it), so that the router only
    joins the pieces again inside the boxes."""
    d = load_routed(rc["routed_file"])
    rr = reroute_nets(rc["router"])

    def keep_t(t):
        return t[0] not in rr or (rr[t[0]] and not _inside(rr[t[0]], t[3], t[4]) and not _inside(rr[t[0]], t[5], t[6]))

    def keep_v(v):
        return v[0] not in rr or (rr[v[0]] and not _inside(rr[v[0]], v[1], v[2]))
    return {"tracks": [t for t in d["tracks"] if keep_t(t)], "vias": [v for v in d["vias"] if keep_v(v)],
            "source": d.get("source", "")}


def _prune(b, tracks, vias, nets):
    """After a local re-route: stored copper of the re-routed nets that leads nowhere (a track end on no pad, via or other
    track of its net; a via with track ends on fewer than two layers and no pad; a track shorter than PRUNE_MIN; a track
    lying wholly on another of its net and layer) is removed,
    again and again until none is left; a track that other copper meets between its ends is cut back to the last such point
    instead. A track end that only overlaps a track of its own net (it lies along it, or that track also takes the other end
    of the short bit: where kept and new copper meet, not a junction) counts as leading nowhere unless it is that track's end.
    The table copper on the board counts as copper to end on but is never removed. Returns the number of items removed or
    cut."""
    def seg_d(p, a, c):
        dx, dy = c[0] - a[0], c[1] - a[1]
        l2 = dx * dx + dy * dy
        u = 0.0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
        return math.hypot(a[0] + u * dx - p[0], a[1] + u * dy - p[1])
    nets = set(nets) - {z.GetNetname() for z in b.Zones() if z.GetLayer() in (pcbnew.In1_Cu, pcbnew.In2_Cu)}   # planes

    def joins(p, o, t, q0, q1, w):
        """Does the end p of track t (other end o) join the track q0-q1 of width w? Not if it only overlaps it: p lies along
        it running the same way, or the track also takes t's other end (a short bit lying across one track, or across the
        joint of two, with nothing else at p), unless p is the track's own end."""
        if seg_d(p, q0, q1) > w / 2 + 1e-4:
            return False
        if min(math.hypot(p[0] - q0[0], p[1] - q0[1]), math.hypot(p[0] - q1[0], p[1] - q1[1])) <= PRUNE_MIN:
            return True
        d1, d2 = (t[5] - t[3], t[6] - t[4]), (q1[0] - q0[0], q1[1] - q0[1])
        n1, n2 = math.hypot(*d1), math.hypot(*d2)
        if n1 > 0 and n2 > 0 and abs(d1[0] * d2[1] - d1[1] * d2[0]) <= 1e-3 * n1 * n2:
            return False
        return seg_d(o, q0, q1) > w / 2 + 1e-4

    def real(n):
        return n[5:] if n.startswith("JOIN_") else n
    rec_t = collections.Counter((t[0], t[1], round(t[2], 4)) + tuple(sorted(((round(t[3], 4), round(t[4], 4)),
                                                                            (round(t[5], 4), round(t[6], 4))))) for t in tracks)
    rec_v = collections.Counter((v[0], round(v[1], 4), round(v[2], 4)) for v in vias)
    fixed_t, fixed_v = collections.defaultdict(list), collections.defaultdict(list)     # table copper on the board
    for t in b.GetTracks():
        n = real(t.GetNetname())
        if n not in nets:
            continue
        if t.GetClass() == "PCB_VIA":
            k = (n,) + _key_via(t)[1:]
            if rec_v[k]:
                rec_v[k] -= 1
            else:
                fixed_v[n].append((k[1], k[2], mm(t.GetWidth(pcbnew.F_Cu)) / 2))
        else:
            k = (n,) + _key_track(t)[1:]
            if rec_t[k]:
                rec_t[k] -= 1
            else:
                fixed_t[n].append((LAYER_NAME.get(t.GetLayer()), k[3], k[4], k[2]))
    pads = collections.defaultdict(list)
    for f in b.GetFootprints():
        for p in f.Pads():
            pads[real(p.GetNetname())].append(p)
    removed = 0
    while True:
        gone, cut = set(), 0
        for i, t in enumerate(tracks):
            n = t[0]
            if n not in nets:
                continue
            a, c = (t[3], t[4]), (t[5], t[6])
            if math.hypot(c[0] - a[0], c[1] - a[1]) < PRUNE_MIN:
                gone.add(("t", i))
                continue
            # a track lying wholly on another of its net and layer, as wide or wider (kept and new copper drawn twice)
            if any(j != i and ("t", j) not in gone and u[0] == n and u[1] == t[1] and u[2] >= t[2] - 1e-6 and
                   seg_d(a, (u[3], u[4]), (u[5], u[6])) <= 1e-3 and seg_d(c, (u[3], u[4]), (u[5], u[6])) <= 1e-3
                   for j, u in enumerate(tracks)):
                gone.add(("t", i))
                continue
            for p in (a, c):
                if any(math.hypot(p[0] - v[1], p[1] - v[2]) <= v[3] / 2 + 1e-4 for v in vias if v[0] == n) or \
                        any(math.hypot(p[0] - x, p[1] - y) <= r + 1e-4 for x, y, r in fixed_v[n]):
                    continue
                if any(q.IsOnLayer(LAYER[t[1]]) and q.HitTest(S.pt(*p)) for q in pads[n]):
                    continue
                o = c if p == a else a
                if any(j != i and u[0] == n and u[1] == t[1] and joins(p, o, t, (u[3], u[4]), (u[5], u[6]), u[2])
                       for j, u in enumerate(tracks)) or \
                        any(lay == t[1] and joins(p, o, t, q0, q1, w) for lay, q0, q1, w in fixed_t[n]):
                    continue
                # a dangling end: the track is cut back to the last point where other copper of its net meets it (a tail
                # beyond a junction), or removed if nothing meets it between its ends
                dx, dy = p[0] - o[0], p[1] - o[1]
                l2 = dx * dx + dy * dy
                us = [((q[0] - o[0]) * dx + (q[1] - o[1]) * dy) / l2 for q in
                      [(u[3], u[4]) for j, u in enumerate(tracks) if j != i and u[0] == n and u[1] == t[1]] +
                      [(u[5], u[6]) for j, u in enumerate(tracks) if j != i and u[0] == n and u[1] == t[1]] +
                      [(v[1], v[2]) for v in vias if v[0] == n] + [(x, y) for x, y, r in fixed_v[n]]
                      if seg_d(q, o, p) <= t[2] / 2 + 1e-4]
                us = [u for u in us if 1e-3 < u < 1 - 1e-3]
                if us:
                    q = (round(o[0] + max(us) * dx, 4), round(o[1] + max(us) * dy, 4))
                    if p == a:
                        t[3], t[4] = q
                    else:
                        t[5], t[6] = q
                    cut += 1
                else:
                    gone.add(("t", i))
                break
        for i, v in enumerate(vias):
            n = v[0]
            if n not in nets:
                continue
            lays = {t[1] for t in tracks if t[0] == n and any(math.hypot(p[0] - v[1], p[1] - v[2]) <= v[3] / 2 + 1e-4
                                                              for p in ((t[3], t[4]), (t[5], t[6])))}
            lays |= {lay for lay, q0, q1, w in fixed_t[n] if any(math.hypot(p[0] - v[1], p[1] - v[2]) <= v[3] / 2 + 1e-4
                                                                 for p in (q0, q1))}
            on_pad = any(q.HitTest(S.pt(v[1], v[2])) for q in pads[n])
            if len(lays) + (1 if on_pad else 0) < 2:
                gone.add(("v", i))
        removed += cut
        if not gone and not cut:
            return removed
        removed += len(gone)
        tracks[:] = [t for i, t in enumerate(tracks) if ("t", i) not in gone]
        vias[:] = [v for i, v in enumerate(vias) if ("v", i) not in gone]


JOIN_EPS = 0.01       # mm: two table copper ends this close are joined (join_at); also added to its cut-back gap
PRUNE_MIN = 0.005     # mm: after a local re-route, a stored track shorter than this is removed (the router leaves such bits
                      # where new copper meets kept copper; the copper on either side overlaps, so nothing is cut off)


def _join_at(ctx, entry, at, keepaway):
    """Router copy only (router "join_at": [(address, pad, address, pad)]): the pad `entry` and the table copper that leaves it,
    up to the pad `at`, go on a net of their own, so that the router joins the rest of the net at `at` and never onto that
    copper; e.g. a connector pin whose line must meet its ESD clamp before anything else. The table copper is followed by its
    ends (a track end or a via on the pad, ends that meet on one layer, a via at a track end), not through `at`. Near `at` that
    copper is cut back, so that it keeps the router's clearance from the pad: the router does not start from a pad that
    other-net copper overlaps, and the gap is too narrow for another net's track."""
    b = ctx.b
    p0, p1 = ctx.pad(entry.addr, entry.pad), ctx.pad(at.addr, at.pad)
    net = p0.GetNetname()
    if p1.GetNetname() != net:
        sys.exit(f"router join_at: {entry} and {at} are not on one net")
    eps = nm(JOIN_EPS)

    def ends(t):
        if t.GetClass() == "PCB_VIA":
            return [(t.GetPosition(), None)]
        return [(t.GetStart(), t.GetLayer()), (t.GetEnd(), t.GetLayer())]

    def on(p, e):
        pos, lay = e
        return (lay is None or p.IsOnLayer(lay)) and p.HitTest(pos)

    def meet(e, f):
        return abs(e[0].x - f[0].x) <= eps and abs(e[0].y - f[0].y) <= eps and (e[1] is None or f[1] is None or e[1] == f[1])

    items = [t for t in b.GetTracks() if t.GetNetname() == net]
    group = [t for t in items if any(on(p0, e) for e in ends(t))]
    rest = [t for t in items if not any(t is g for g in group)]
    i = 0
    while i < len(group):
        mine = [e for e in ends(group[i]) if not on(p1, e)]
        for u in list(rest):
            if any(meet(e, f) for e in mine for f in ends(u) if not on(p1, f)):
                group.append(u)
                rest = [r for r in rest if r is not u]
        i += 1
    if not any(on(p1, e) for t in group for e in ends(t)):
        sys.exit(f"router join_at: no table copper leads from {entry} to {at}")
    ni = pcbnew.NETINFO_ITEM(b, "JOIN_" + net)
    b.Add(ni)
    p0.SetNet(ni)
    for t in group:
        t.SetNet(ni)
    _cut_back(b, group, p1, max(S.RULES["min_clearance"] + ROUTER_CLEARANCE_MARGIN, keepaway.get(net, 0.0)) + JOIN_EPS, at)


def _leg(ctx, entry, at, keepaway):
    """Router copy only (router "leg": [(address, pad, address, pad)]): both pads go on a net of their own (JOIN_<net>), so the
    router draws the line from `entry` (a connector pin) to `at` (its clamp) by itself; the rest of the net is joined to the
    table copper that leaves `at` (a stub), cut back here so that it keeps the router's clearance from the pad."""
    b = ctx.b
    p0, p1 = ctx.pad(entry.addr, entry.pad), ctx.pad(at.addr, at.pad)
    net = p0.GetNetname()
    if p1.GetNetname() != net:
        sys.exit(f"router leg: {entry} and {at} are not on one net")
    stub = [t for t in b.GetTracks() if t.GetNetname() == net and t.GetClass() != "PCB_VIA"
            and any(p1.IsOnLayer(t.GetLayer()) and p1.HitTest(e) for e in (t.GetStart(), t.GetEnd()))]
    if not stub:
        sys.exit(f"router leg: no table copper (a stub) leaves {at}")
    ni = b.FindNet("JOIN_" + net)
    if ni is None:
        ni = pcbnew.NETINFO_ITEM(b, "JOIN_" + net)
        b.Add(ni)
    p0.SetNet(ni)
    p1.SetNet(ni)
    group = [t for t in b.GetTracks() if t.GetNetname() == net]
    _cut_back(b, group, p1, max(S.RULES["min_clearance"] + ROUTER_CLEARANCE_MARGIN, keepaway.get(net, 0.0)) + JOIN_EPS, at)


def _cut_back(b, group, p1, gap, at):
    """The copper of `group` that ends on the pad p1 cut back (and removed where all of it is too near) to `gap` from it."""
    eps = nm(JOIN_EPS)

    def ends(t):
        if t.GetClass() == "PCB_VIA":
            return [(t.GetPosition(), None)]
        return [(t.GetStart(), t.GetLayer()), (t.GetEnd(), t.GetLayer())]

    def on(p, e):
        pos, lay = e
        return (lay is None or p.IsOnLayer(lay)) and p.HitTest(pos)

    def meet(e, f):
        return abs(e[0].x - f[0].x) <= eps and abs(e[0].y - f[0].y) <= eps and (e[1] is None or f[1] is None or e[1] == f[1])

    def dist(lay, pos):     # mm from the pad's copper on that layer
        return mm(int(math.sqrt(p1.GetEffectivePolygon(lay, pcbnew.ERROR_INSIDE).SquaredDistance(pos))))

    todo = [(t, k) for t in group if t.GetClass() != "PCB_VIA" for k, e in enumerate(ends(t)) if on(p1, e)]
    gone = []
    while todo:
        t, k = todo.pop()
        if any(t is g for g in gone):
            continue
        lay, need = t.GetLayer(), gap + mm(t.GetWidth()) / 2
        near, far = (t.GetStart(), t.GetEnd()) if k == 0 else (t.GetEnd(), t.GetStart())
        if dist(lay, far) < need:           # all of it too near: removed, and the copper met at its far end is cut next
            gone.append(t)
            for u in group:
                if any(u is g for g in gone):
                    continue
                if u.GetClass() == "PCB_VIA":
                    if meet((u.GetPosition(), None), (far, lay)):
                        sys.exit(f"router join_at: a table via too near {at}")
                    continue
                todo += [(u, k2) for k2, e in enumerate(ends(u)) if meet(e, (far, lay))]
            continue
        lo, hi = 0.0, 1.0                   # fraction of the way from far to near: dist >= need at lo, < need at hi
        for _ in range(30):
            m = (lo + hi) / 2
            q = pcbnew.VECTOR2I(int(far.x + m * (near.x - far.x)), int(far.y + m * (near.y - far.y)))
            lo, hi = (m, hi) if dist(lay, q) >= need else (lo, m)
        q = pcbnew.VECTOR2I(int(far.x + lo * (near.x - far.x)), int(far.y + lo * (near.y - far.y)))
        if k == 0:
            t.SetStart(q)
        else:
            t.SetEnd(q)
    for t in gone:
        b.RemoveNative(t)


def _rule_area(board, poly, vias_only, name):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowTracks(not vias_only)
    z.SetDoNotAllowCopperPour(False)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(name)
    ol = z.Outline()
    o = poly.Outline(0)
    ol.NewOutline()
    for k in range(o.PointCount()):
        ol.Append(o.CPoint(k).x, o.CPoint(k).y)
    board.Add(z)


def _pad_keepouts(board):
    """What the router does not know of the board's rules, as keep-outs in its copy: no via within 0.152 mm of any pad, of
    any net (splitlib's rule "no via on a pad"), and no copper at all inside the clearance of a pad without a net (the
    fiducials' 0.6 mm, which keeps their mask openings clear). Each keep-out is the pad grown by that distance and
    ROUTER_CLEARANCE_MARGIN."""
    n = 0
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            lay = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            no_net = p.GetNetname() == ""
            cl = S.RULES["min_clearance"]
            if no_net:
                cl = max(cl, mm(p.GetOwnClearance(lay)))
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, lay, nm(cl + ROUTER_CLEARANCE_MARGIN), nm(0.005), pcbnew.ERROR_OUTSIDE)
            ps.Simplify()
            for i in range(ps.OutlineCount()):
                one = pcbnew.SHAPE_POLY_SET()
                one.AddOutline(ps.Outline(i))
                _rule_area(board, one, vias_only=not no_net, name=f"router keep-out {f.GetReference()}.{p.GetNumber()}")
                n += 1
    # the hole-to-hole rule round the vias already there (the table's): a new via's copper (0.3 mm radius at the smallest) is kept
    # out of a circle that leaves PCBWay's hole-to-hole distance between the two drills (the smallest drill, 0.3 mm, assumed)
    for t in list(board.GetTracks()):
        if t.GetClass() != "PCB_VIA":
            continue
        r = mm(t.GetDrillValue()) / 2 + S.RULES["min_hole_to_hole"] + S.RULES["min_through_hole_diameter"] / 2 \
            - S.RULES["min_via_diameter"] / 2 + ROUTER_CLEARANCE_MARGIN
        ps = pcbnew.SHAPE_POLY_SET()
        ps.NewOutline()
        cx, cy = t.GetPosition().x, t.GetPosition().y
        for k in range(24):
            a = 2 * math.pi * k / 24
            ps.Append(int(cx + nm(r) * math.cos(a)), int(cy + nm(r) * math.sin(a)))
        _rule_area(board, ps, vias_only=True, name="router keep-out via")
        n += 1
    return n


def _apart_class(ar, i, side):
    """The router class of group `side` ("A" or "B") of the router's apart entry i: AP<i><side>, or the class of the first
    earlier group with the same nets (a net can be in one class only, so two entries that share a group share its class)."""
    ka = ar.get("keepaway", {})
    groups = [(j, s, frozenset(n for n in g if n not in ka)) for j, (ga, gb, _c) in enumerate(ar.get("apart", []))
              for s, g in (("A", ga), ("B", gb))]
    mine = next(g for j, s, g in groups if (j, s) == (i, side))
    j, s, _g = next(t for t in groups if t[2] == mine)
    return f"AP{j}{s}"


def _inject_settings(dsn, cfg, rc):
    """Write Freerouting's autoroute_settings into the structure scope of the design file: trace costs per layer, via costs."""
    ar = rc["router"]
    layers = ["F.Cu"] + [f"In{i}.Cu" for i in range(1, cfg["layers"] - 1)] + ["B.Cu"]
    rules = ""
    for i, L in enumerate(layers):
        c = ar.get("layer_cost", {}).get(L, 1.0)
        rules += (f"      (layer_rule {L}\n        (active on)\n        (preferred_direction {'horizontal' if i % 2 == 0 else 'vertical'})\n"
                  f"        (preferred_direction_trace_costs {c})\n        (against_preferred_direction_trace_costs {round(c * 1.2, 3)})\n      )\n")
    block = (f"    (autoroute_settings\n      (fanout off)\n      (autoroute on)\n      (postroute on)\n      (vias on)\n"
             f"      (via_costs {int(ar.get('via_cost', 50))})\n      (plane_via_costs {int(ar.get('plane_via_cost', 5))})\n"
             f"      (start_ripup_costs {int(ar.get('ripup_cost', 100))})\n      (start_pass_no 1)\n{rules}    )\n")
    with open(dsn) as f:
        s = f.read()
    # layers a class may use (router "class_layers": {class: [layer, ...]}): a use_layer line in the class's circuit
    for cls, lays in ar.get("class_layers", {}).items():
        names = re.findall(r"\(class (\S+) ", s) if cls == "*" else [cls]
        for c in names:
            m = re.search(r"\(class " + re.escape(c) + r" [^()]*\(circuit\n", s)      # the net list may run over several lines
            if not m:
                sys.exit(f"autoroute: class {c} not in the design file")
            s = s[:m.end()] + "".join(f"        (use_layer {L})\n" for L in lays) + s[m.end():]
    i = s.index("  (placement")
    j = s.rindex("  )\n", 0, i)          # the end of the structure scope
    s = s[:j] + block + s[j:]
    # router "apart" (see _router_copy): class_class rules at the end of the network scope
    rules = ""
    for i, (ga, gb, cl) in enumerate(ar.get("apart", [])):
        def classes(group, side):
            out = ["KA_" + re.sub(r"\W", "_", n) for n in group if n in ar.get("keepaway", {})]
            return out + ([_apart_class(ar, i, side)] if any(n not in ar.get("keepaway", {}) for n in group) else [])
        for ca in classes(ga, "A"):
            for cb in classes(gb, "B"):
                if not re.search(r"\(class " + re.escape(ca) + r" ", s) or not re.search(r"\(class " + re.escape(cb) + r" ", s):
                    sys.exit(f"autoroute: class {ca} or {cb} not in the design file")
                rules += f"    (class_class (classes {ca} {cb})\n      (rule (clearance {int(round(cl * 1000))}))\n    )\n"
    if rules:
        if "(unit um)" not in s:
            sys.exit("autoroute: the design file is not in um")
        k = s.rindex("  )\n", 0, s.index("  (wiring"))     # the end of the network scope
        s = s[:k] + rules + s[k:]
    with open(dsn, "w") as f:
        f.write(s)


MERGE_GAP = 0.2       # copper gap up to which two vias of one net are joined
MERGE_WIDTH = 0.2     # width of the joining segment


def _merge_vias(tracks, vias):
    """Two vias of one net with less than the hole-to-hole rule between their holes: the second is dropped and every track that
    ended on it gets a segment, on its layer, from the dropped via's centre to the kept one, MERGE_WIDTH wide. With 0.6 mm vias
    at most MERGE_GAP apart, copper that kept the router's clearance (class + ROUTER_CLEARANCE_MARGIN) from both vias stays at
    least 0.169 mm from that segment (worst case at its middle), above PCBWay's 0.152 mm."""
    gap = S.RULES["min_hole_to_hole"]
    merged = 0
    changed = True
    while changed:
        changed = False
        for i in range(len(vias)):
            for j in range(i + 1, len(vias)):
                a, c = vias[i], vias[j]
                if a[0] != c[0] or math.hypot(a[1] - c[1], a[2] - c[2]) >= (a[4] + c[4]) / 2 + gap - 1e-3:
                    continue
                if math.hypot(a[1] - c[1], a[2] - c[2]) > (a[3] + c[3]) / 2 + MERGE_GAP:
                    continue          # too far apart for a safe joining segment: left for the DRC
                ends = {}
                for t in tracks:
                    if t[0] != c[0]:
                        continue
                    for x, y in ((t[3], t[4]), (t[5], t[6])):
                        if abs(x - c[1]) < 1e-4 and abs(y - c[2]) < 1e-4:
                            ends[t[1]] = min(ends.get(t[1], 9), t[2])
                for layer, w in ends.items():
                    tracks.append([c[0], layer, min(w, MERGE_WIDTH), c[1], c[2], a[1], a[2]])
                del vias[j]
                merged += 1
                changed = True
                break
            if changed:
                break
    return tracks, vias, merged


SPREAD_MAX = 0.025     # below ROUTER_CLEARANCE_MARGIN: a via moved this far keeps KiCad's clearances


def _spread_vias(tracks, vias, holes):
    """A via whose hole lies a little too near another hole (the router keeps copper apart, not holes) is moved straight away
    from it by the shortfall (at most SPREAD_MAX), with the ends of its tracks. Returns the number moved."""
    gap = S.RULES["min_hole_to_hole"]
    n = 0
    for v in vias:
        others = [((x, y), r) for (x, y), r in holes] + [((w[1], w[2]), w[4] / 2) for w in vias if w is not v]
        for (x, y), r in others:
            d = math.hypot(v[1] - x, v[2] - y)
            short = r + v[4] / 2 + gap - d
            if short <= 0 or d < 1e-6:
                continue
            if short > SPREAD_MAX:
                break                 # left for the DRC
            step = short + 0.003
            nx, ny = round(v[1] + (v[1] - x) / d * step, 4), round(v[2] + (v[2] - y) / d * step, 4)
            for t in tracks:
                if t[0] != v[0]:
                    continue
                for k in (3, 5):
                    if abs(t[k] - v[1]) < 1e-4 and abs(t[k + 1] - v[2]) < 1e-4:
                        t[k], t[k + 1] = nx, ny
            v[1], v[2] = nx, ny
            n += 1
            break
    return n


def _key_track(t):
    a, b = S.rel(t.GetStart()), S.rel(t.GetEnd())
    a, b = (round(a[0], 4), round(a[1], 4)), (round(b[0], 4), round(b[1], 4))
    return (t.GetNetname(), LAYER_NAME[t.GetLayer()], round(mm(t.GetWidth()), 4)) + tuple(sorted((a, b)))


def _key_via(t):
    x, y = S.rel(t.GetPosition())
    return (t.GetNetname(), round(x, 4), round(y, 4))


def autoroute(cfg, out, passes=None, reuse=False):
    """Freerouting on a copy in `out` (a scratch folder outside the repository); the tracks and vias it adds are written to the
    board's layout_routed.json (board-local mm). The board file itself is not touched (run the board script afterwards)."""
    rc = cfg["route"]
    ar = rc["router"]
    out = os.path.abspath(out)
    if os.path.commonpath([out, os.path.abspath(cfg["here"])]) == os.path.abspath(cfg["here"]):
        sys.exit("autoroute: the scratch folder must lie outside the board's folder")
    pcb, n_strokes = _router_copy(cfg, out)
    b = pcbnew.LoadBoard(pcb)
    before_t = collections.Counter(_key_track(t) for t in b.GetTracks() if t.GetClass() != "PCB_VIA")
    before_v = collections.Counter(_key_via(t) for t in b.GetTracks() if t.GetClass() == "PCB_VIA")
    dsn = os.path.join(out, "ar.dsn")
    ses = os.path.join(out, "ar.ses")
    if reuse and os.path.exists(ses):
        print("autoroute: the session file in", out, "is read again (no router run)")
        return _import(cfg, b, ses, before_t, before_v, open(os.path.join(out, "command.txt")).read())
    if os.path.exists(ses):
        os.remove(ses)
    pcbnew.ExportSpecctraDSN(b, dsn)
    _inject_settings(dsn, cfg, rc)
    n_layers = cfg["layers"]
    cmd = [FR_CMD, "-de", dsn, "-do", ses,
           f"--router.autorouter.max_passes={passes or ar.get('passes', 40)}", "--router.max_threads=3",
           f"--router.optimizer.enabled={'true' if ar.get('optimizer') else 'false'}", "--router.plane_as_obstacle=false",
           "--router.layers.routable=" + ",".join(["true"] * n_layers),
           f"--router.copper_to_edge_clearance_um={int(round(1000 * (S.RULES['min_copper_edge_clearance'] + 0.05)))}",
           "--router.autorouter.via_in_pad=false", "--router.autorouter.via_touching_pad=false",
           "--router.automatic_neckdown=false"]
    if ar.get("optimizer_passes"):          # a local re-route: the optimizer goes over the whole board, about 4 minutes a pass
        cmd.append(f"--router.optimizer.max_passes={int(ar['optimizer_passes'])}")
    if ar.get("ignore_classes"):
        cmd.append("--router.autorouter.ignore_net_classes=" + ",".join(ar["ignore_classes"]))
    t0 = time.time()
    with open(os.path.join(out, "freerouting.out"), "w") as log:
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
    with open(os.path.join(out, "freerouting.out")) as f:
        log = f.read()
    tail = re.findall(r"final score: [0-9.]+ \(\d+ unrouted and \d+ violations\)", log)
    bad = sorted(set(re.findall(r"WARN +(DsnFile.*|.*[Uu]nknown.*)", log)))
    if bad:
        sys.exit("freerouting did not read its input as meant: " + "; ".join(bad))
    print(f"freerouting: exit {r.returncode}, {time.time() - t0:.0f} s, {tail[-1] if tail else 'no final score'} "
          f"({n_strokes} pour strokes as fixed copper)")
    if not os.path.exists(ses):
        sys.exit("no session file written; log: " + os.path.join(out, "freerouting.out"))
    src = (f"Freerouting 2.6.0 (offline wrapper) on {datetime.date.today().isoformat()}, "
           f"{' '.join(c for c in cmd[5:] if c.startswith('--router'))}; costs {json.dumps(ar)}")
    with open(os.path.join(out, "command.txt"), "w") as f:
        f.write(src)
    return _import(cfg, b, ses, before_t, before_v, src)


def _import(cfg, b, ses, before_t, before_v, src):
    """The session's tracks and vias that are not table copper, into layout_routed.json. Vias keep the router's diameter, with
    the drill made small enough for PCBWay's 0.15 mm ring; two vias of one net whose holes come closer than the hole-to-hole
    rule are made one (the tracks of the dropped via extended to the kept one, inside the two vias' copper)."""
    rc = cfg["route"]
    pcbnew.ImportSpecctraSES(b, ses)
    tracks, vias = [], []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            k = _key_via(t)
            if before_v[k]:
                before_v[k] -= 1
                continue
            d = round(mm(t.GetWidth(pcbnew.F_Cu)), 4)
            dr = min(round(mm(t.GetDrillValue()), 4), round(d - 2 * S.RULES["min_via_annular_width"], 4))
            name = re.sub(r"^JOIN_", "", t.GetNetname())          # router "leg": its copper back on its net
            if name in rc.get("class_via_nets", ()):
                d, dr = next((vd, vdr) for _n, _c, _w, vd, vdr, nets in cfg["netclasses"] if name in nets)
            vias.append([name, k[1], k[2], d, dr])
        else:
            k = _key_track(t)
            if before_t[k]:
                before_t[k] -= 1
                continue
            if t.GetLength() == 0:
                continue
            a, c = S.rel(t.GetStart()), S.rel(t.GetEnd())
            tracks.append([re.sub(r"^JOIN_", "", t.GetNetname()), LAYER_NAME[t.GetLayer()], round(mm(t.GetWidth()), 4),
                           round(a[0], 4), round(a[1], 4), round(c[0], 4), round(c[1], 4)])
    tracks, vias, merged = _merge_vias(tracks, vias)
    holes = [(S.rel(t.GetPosition()), mm(t.GetDrillValue()) / 2) for t in b.GetTracks()
             if t.GetClass() == "PCB_VIA" and t.IsLocked()]
    holes += [(S.rel(p.GetPosition()), mm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2)
              for f in b.GetFootprints() for p in f.Pads() if p.HasHole()]
    moved = _spread_vias(tracks, vias, holes)
    if moved:
        print(f"moved {moved} vias by less than {SPREAD_MAX} mm to keep {S.RULES['min_hole_to_hole']} mm between holes")
    if rc["router"].get("reroute"):                # a local re-route: the kept stored routes of the other nets go back in
        kept = kept_routes(rc)
        stray = collections.Counter(r[0] for r in tracks + vias if r[0] not in reroute_nets(rc["router"]))
        if stray:                                  # the router's links where it does not see that kept copper meets (a joint
            # that is not end to end): a second path of a net that is whole on the board, so it is left out (the DRC finds
            # any connection that is really open)
            print("local re-route: new copper of nets not in the list left out (they are whole on the board): "
                  + ", ".join(f"{n} {k}" for n, k in sorted(stray.items())))
            tracks = [r for r in tracks if r[0] in reroute_nets(rc["router"])]
            vias = [r for r in vias if r[0] in reroute_nets(rc["router"])]
        print(f"local re-route of {len(rc['router']['reroute'])} nets: {len(tracks)} new track segments and {len(vias)} new "
              f"vias; {len(kept['tracks'])} track segments and {len(kept['vias'])} vias of the other nets kept")
        tracks, vias = kept["tracks"] + tracks, kept["vias"] + vias
        # every net, not only the re-routed ones: the router's links on other nets (above) and the bits left where new copper
        # met kept copper in earlier runs are cleaned up too
        pruned = _prune(b, tracks, vias, {r[0] for r in tracks + vias})
        if pruned:
            print(f"local re-route: {pruned} stored track segments and vias that led nowhere removed or cut back")
        src = f"{src}; re-routed only the nets in 'reroute', the other stored routes kept; before: {kept['source'].split('; before: ')[0]}"
    tracks.sort()
    vias.sort()
    if merged:
        print(f"merged {merged} pairs of vias of one net (holes closer than {S.RULES['min_hole_to_hole']} mm)")
    save_routed(rc["routed_file"], src, tracks, vias)
    print(f"stored {len(tracks)} track segments and {len(vias)} vias in {os.path.relpath(rc['routed_file'], cfg['here'])}")


# ------------------------------------------------------------------------------------------------ hand routing
def _copper(board):
    """Tracks and vias of a board: Counter of keys, and the records by key with their lock flags."""
    keys = collections.Counter()
    recs = collections.defaultdict(list)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            k = ("V",) + _key_via(t) + (round(mm(t.GetWidth(pcbnew.F_Cu)), 4), round(mm(t.GetDrillValue()), 4))
        else:
            if t.GetLength() == 0:
                continue
            k = ("T",) + _key_track(t)
        keys[k] += 1
        recs[k].append(t.IsLocked())
    return keys, recs


def adopt(cfg, make_cfg_layout):
    """Read the copper of the board file as it stands (after hand routing in KiCad) into layout_routed.json, so that the board
    script draws it again. Refused, nothing changed, when a footprint is not where the placement puts it. Table copper (rebuilt
    on a scratch copy without stored routes) and the locked stitching vias are left out; every other track and via is stored."""
    rc = cfg["route"]
    board = pcbnew.LoadBoard(os.path.join(cfg["here"], "layouts", "default", "default.kicad_pcb"))
    lay = make_cfg_layout()             # the placement the script makes, in memory
    moved = []
    by_addr = {S.addr_of(g): g for g in board.GetFootprints()}
    for p in lay.placed:
        ref = by_addr.get(p.addr)
        if ref is None:
            moved.append(p.ref)
            continue
        rx, ry = S.rel(ref.GetPosition())
        if abs(rx - p.x) > 0.001 or abs(ry - p.y) > 0.001 or abs(((ref.GetOrientationDegrees() - p.rot) + 180) % 360 - 180) > 0.01:
            moved.append(p.ref)
    if moved:
        sys.exit(f"adopt refused, nothing changed: footprints not where the placement puts them: {', '.join(sorted(moved))}")
    real, recs = _copper(board)
    b0 = pcbnew.LoadBoard(os.path.join(cfg["here"], "layouts", "default", "default.kicad_pcb"))   # in memory only
    build(b0, cfg, routed=False, finish=False)
    table, _ = _copper(b0)
    rest = real - table
    tracks, vias = [], []
    skipped = 0
    for k, n in sorted(rest.items()):
        locked = recs[k][:n]
        for lk in locked:
            if k[0] == "V" and lk and k[1] == rc.get("gnd", "GND") and rc.get("stitch") and \
                    abs(k[4] - rc["stitch"]["dia"]) < 1e-3 and abs(k[5] - rc["stitch"]["drill"]) < 1e-3:
                skipped += 1        # a stitching via: drawn again by the script
                continue
            if k[0] == "V":
                vias.append([k[1], k[2], k[3], k[4], k[5]])
            else:
                (x0, y0), (x1, y1) = k[4], k[5]
                tracks.append([k[1], k[2], k[3], x0, y0, x1, y1])
    old = load_routed(rc["routed_file"])
    prev = old.get("source", "")
    src = f"adopted from the board file on {datetime.date.today().isoformat()}; before: {prev.split('; before: ')[0]}"
    save_routed(rc["routed_file"], src, tracks, vias)
    print(f"adopt: stored {len(tracks)} track segments and {len(vias)} vias (before {len(old['tracks'])} and {len(old['vias'])}); "
          f"{skipped} stitching vias left to the script")


# ------------------------------------------------------------------------------------------------ copper checks
def ipc2221_rise(current, width_mm, oz=1.0, outer=True):
    """Temperature rise (C) of a track by IPC-2221: I = k * dT^0.44 * A^0.725, A in mil2, k = 0.048 outer, 0.024 inner."""
    k = 0.048 if outer else 0.024
    area = width_mm / 0.0254 * 1.378 * oz
    return (current / (k * area ** 0.725)) ** (1 / 0.44)


def _segments_by_net(board):
    out = collections.defaultdict(list)
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            out[t.GetNetname()].append(t)
    return out


def copper_report(board, cfg):
    """Track widths against the classes and the design currents, the jumps on the ground-plane layer, the ground plane's pieces,
    vias by kind. Returns (lines, stats)."""
    rc = cfg["route"]
    lines = []
    stats = {}
    by_net = _segments_by_net(board)
    tracks = [t for t in board.GetTracks() if t.GetClass() != "PCB_VIA"]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    per_layer = collections.Counter(LAYER_NAME[t.GetLayer()] for t in tracks)
    lines.append(f"copper: {len(tracks)} track segments ({', '.join(f'{k} {v}' for k, v in sorted(per_layer.items()))}), "
                 f"{len(vias)} vias ({sum(1 for v in vias if v.GetNetname() == rc.get('gnd', 'GND'))} ground), "
                 f"{sum(1 for z in board.Zones() if not z.GetIsRuleArea())} zones")
    # widths per class
    classes = {c[0]: c for c in cfg.get("netclasses", [])}
    pattern_class = {}
    for c in cfg.get("netclasses", []):
        for pat in c[5]:
            pattern_class[pat] = c[0]
    narrow = []
    for net, segs in sorted(by_net.items()):
        cl = pattern_class.get(net)
        if not cl:
            continue
        w = classes[cl][2]
        thin = [t for t in segs if mm(t.GetWidth()) < w - 1e-4 and t.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)]
        if thin:
            narrow.append(f"{net} {min(mm(t.GetWidth()) for t in thin):.2f} mm in {len(thin)} segments")
    lines.append("tracks narrower than their class: " + ("; ".join(narrow) if narrow else "none"))
    stats["narrow"] = narrow
    # design currents: the narrowest track of each listed net and its IPC-2221 rise
    for net, amps, why in rc.get("currents", []):
        segs = [t for t in by_net.get(net, []) if t.GetLength() > 0]
        if not segs:
            lines.append(f"current {net} {amps} A ({why}): no track (pours only)")
            continue
        w = min(mm(t.GetWidth()) for t in segs)
        lines.append(f"current {net} {amps} A ({why}): narrowest track {w:.2f} mm, IPC-2221 rise {ipc2221_rise(amps, w):.1f} C "
                     f"(1 oz outer)")
    # jumps on the plane layer: connected groups of non-ground tracks on the bottom
    gnd = rc.get("gnd", "GND")
    plane_layer = LAYER[rc.get("plane_layer", "B.Cu")]
    bot = [t for t in tracks if t.GetLayer() == plane_layer and t.GetNetname() != gnd]
    groups = []
    seen = set()
    ends = collections.defaultdict(list)
    for i, t in enumerate(bot):
        for p in (t.GetStart(), t.GetEnd()):
            ends[(t.GetNetname(), p.x, p.y)].append(i)
    for i in range(len(bot)):
        if i in seen:
            continue
        stack, grp = [i], []
        seen.add(i)
        while stack:
            j = stack.pop()
            grp.append(j)
            t = bot[j]
            for p in (t.GetStart(), t.GetEnd()):
                for k in ends[(t.GetNetname(), p.x, p.y)]:
                    if k not in seen:
                        seen.add(k)
                        stack.append(k)
        length = sum(mm(bot[j].GetLength()) for j in grp)
        pts = [S.rel(p) for j in grp for p in (bot[j].GetStart(), bot[j].GetEnd())]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        groups.append((length, bot[grp[0]].GetNetname(), cx, cy, max(mm(bot[j].GetWidth()) for j in grp)))
    groups.sort(reverse=True)
    total = sum(g[0] for g in groups)
    lines.append(f"jumps on {LAYER_NAME[plane_layer]} (the ground plane): {len(groups)} runs of other nets, {total:.0f} mm in all, "
                 f"longest " + ", ".join(f"{n} {l:.1f} mm at ({x:.1f}, {y:.1f})" for l, n, x, y, w in groups[:6]))
    stats["jumps"] = len(groups)
    stats["jump_mm"] = total
    stats["jump_list"] = groups
    # ground plane pieces
    fills = _filled(board, gnd, plane_layer)
    fills.Simplify()
    areas = sorted(((abs(fills.Outline(i).Area()) - sum(abs(fills.Hole(i, h).Area()) for h in range(fills.HoleCount(i)))) / 1e12
                    for i in range(fills.OutlineCount())), reverse=True)
    W, H = cfg["size"]
    lines.append(f"ground plane on {LAYER_NAME[plane_layer]}: {len(areas)} pieces, {sum(areas):.0f} mm2 "
                 f"({100 * sum(areas) / (W * H):.0f} % of the board), largest {areas[0] if areas else 0:.0f} mm2")
    stats["plane_pieces"] = len(areas)
    stats["plane_mm2"] = sum(areas)
    vk = collections.Counter((v.GetNetname() == gnd, round(mm(v.GetWidth(pcbnew.F_Cu)), 2), round(mm(v.GetDrillValue()), 2))
                             for v in vias)
    lines.append("vias: " + ", ".join(f"{n} {'ground' if g else 'other'} {d}/{dr}" for (g, d, dr), n in sorted(vk.items())))
    return lines, stats


def run(lay, cfg):
    """Called by splitlib.run_board after the placement was written: draw all copper into the board file and report."""
    b = lay.board
    counts = build(b, cfg)
    b.Save(lay.board_file)
    S.write_stackup(lay.board_file)
    lines, stats = copper_report(b, cfg)
    print(f"route: {counts['table_tracks']} table track segments and {counts['table_vias']} table vias, "
          f"{counts['routed_tracks']} stored track segments and {counts['routed_vias']} stored vias, "
          f"{counts['stitch_vias']} stitching vias")
    print(f"ground pours: through-hole pads by thermal reliefs ({RELIEF_GAP} mm gap, {RELIEF_SPOKE} mm spokes); kept off a pour "
          f"where the relief was starved: " + (", ".join(counts["kept_off"]) or "none"))
    print("\n".join(lines))
    return stats

#!/usr/bin/env python3
"""Finish the connections the autorouter left open: a small grid router (A* on a 0.05 mm grid over F.Cu, In2.Cu, In3.Cu and B.Cu; In1
and In4 are the ground planes and carry no track; stage 4: six layers), used by `layout_main.py finish`. Each open connection of KiCad's DRC report is routed between
its two items with the net's class width (signals 0.2 mm) and 0.45/0.2 mm vias, clear of all copper of other nets by the clearance
plus a margin. The result is appended to the stored routing (layout_routed.json) as tracks and vias like the autorouter's own.
"""
import heapq
import json
import math
import os
import re
import subprocess

import numpy as np
import pcbnew

RES = 0.05
CL = 0.2            # clearance to copper of a power-class net (layout_main.py NETCLASSES); 0.15 to the rest
CL_SIG = 0.15
POWER = set()       # names of the power-class nets, filled by finish()
LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.B_Cu]     # (stage 4) the four signal layers of the six
LNAME = {pcbnew.F_Cu: "F.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.In3_Cu: "In3.Cu", pcbnew.B_Cu: "B.Cu"}
PLANE_LAYERS = [pcbnew.In1_Cu, pcbnew.In4_Cu]
LCOST = [1.0, 1.1, 1.1, 1.0]      # per layer, signals: inner layers a little dearer than the outer ones (A* step cost)
VIA_D, VIA_DRILL = 0.45, 0.2
VIA_COST = 14.0
NODE_LIMIT = 1500000
MARGIN = 6.0        # mm round the two ends of a connection: the area searched
PEN, PEN_VIA = 15.0, 120.0      # rip-up: cost of a cell (a via) taken by other nets' routed copper
PEN_HIST = 10.0     # rip-up: extra cost per earlier rip-up through the cell (negotiated congestion, kept across passes)
R_LOCAL = 2.5       # mm: routed copper may be ripped up only this close to the two ends of the connection (their escape)
RIP_NETS = 1        # a rip-up may take out the routed copper of at most this many other nets (else the connection stays open)
HIST = {}           # layer -> array over the board on the RES grid: how often a rip-up path went through the cell
HIST_ORIGIN = [None]


def _hist(board, l):
    if l not in HIST:
        bb = board.GetBoardEdgesBoundingBox()
        HIST_ORIGIN[0] = (mm(bb.GetLeft()), mm(bb.GetTop()))
        nx, ny = int(mm(bb.GetWidth()) / RES) + 2, int(mm(bb.GetHeight()) / RES) + 2
        HIST[l] = np.zeros((ny, nx), np.float32)
    return HIST[l]


def hist_local(board, grid, l):
    """The history of the cells of `grid` on layer l (cells outside the board: 0)."""
    h = _hist(board, l)
    gx0, gy0 = HIST_ORIGIN[0]
    i0, j0 = int(round((grid.x0 - gx0) / RES)), int(round((grid.y0 - gy0) / RES))
    out = np.zeros((grid.ny, grid.nx), np.float32)
    a0, b0 = max(0, -i0), max(0, -j0)
    a1, b1 = min(grid.nx, h.shape[1] - i0), min(grid.ny, h.shape[0] - j0)
    if a0 < a1 and b0 < b1:
        out[b0:b1, a0:a1] = h[j0 + b0:j0 + b1, i0 + a0:i0 + a1]
    return out


def hist_add(board, grid, cells):
    gx0, gy0 = HIST_ORIGIN[0]
    for i, j, li in cells:
        h = _hist(board, LAYERS[li])
        gi, gj = int(round((grid.X[i] - gx0) / RES)), int(round((grid.Y[j] - gy0) / RES))
        if 0 <= gi < h.shape[1] and 0 <= gj < h.shape[0]:
            h[max(0, gj - 2):gj + 3, max(0, gi - 2):gi + 3] += 1.0


def mm(v):
    return pcbnew.ToMM(v)


class Grid:
    def __init__(self, board, x0, y0, x1, y1):
        self.b = board
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int((x1 - x0) / RES) + 1, int((y1 - y0) / RES) + 1
        self.X = x0 + np.arange(self.nx) * RES
        self.Y = y0 + np.arange(self.ny) * RES

    def idx(self, x, y):
        return int(round((x - self.x0) / RES)), int(round((y - self.y0) / RES))

    def mark_rect(self, g, x0, y0, x1, y1, grow):
        i0, j0 = max(0, int(math.floor((x0 - grow - self.x0) / RES))), max(0, int(math.floor((y0 - grow - self.y0) / RES)))
        i1, j1 = min(self.nx, int(math.ceil((x1 + grow - self.x0) / RES)) + 1), min(self.ny, int(math.ceil((y1 + grow - self.y0) / RES)) + 1)
        if i0 < i1 and j0 < j1:
            # rounded corners: distance to the rectangle
            xs = self.X[i0:i1][None, :]
            ys = self.Y[j0:j1][:, None]
            dx = np.maximum(np.maximum(x0 - xs, 0), xs - x1)
            dy = np.maximum(np.maximum(y0 - ys, 0), ys - y1)
            g[j0:j1, i0:i1] |= (dx * dx + dy * dy) <= grow * grow + 1e-9

    def mark_seg(self, g, ax, ay, bx, by, r):
        x0, x1 = min(ax, bx) - r, max(ax, bx) + r
        y0, y1 = min(ay, by) - r, max(ay, by) + r
        i0, j0 = max(0, int(math.floor((x0 - self.x0) / RES))), max(0, int(math.floor((y0 - self.y0) / RES)))
        i1, j1 = min(self.nx, int(math.ceil((x1 - self.x0) / RES)) + 1), min(self.ny, int(math.ceil((y1 - self.y0) / RES)) + 1)
        if i0 >= i1 or j0 >= j1:
            return
        xs = self.X[i0:i1][None, :]
        ys = self.Y[j0:j1][:, None]
        vx, vy = bx - ax, by - ay
        ln2 = vx * vx + vy * vy
        t = np.clip(((xs - ax) * vx + (ys - ay) * vy) / ln2, 0, 1) if ln2 > 0 else 0.0
        d2 = (xs - ax - t * vx) ** 2 + (ys - ay - t * vy) ** 2
        g[j0:j1, i0:i1] |= d2 <= r * r + 1e-9

    def mark_poly(self, g, ps, grow):
        """Polygons (SHAPE_POLY_SET, fills) grown by `grow`."""
        q = pcbnew.SHAPE_POLY_SET(ps)
        if grow > 0:
            q.Inflate(pcbnew.FromMM(grow), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.02))
        q.Fracture()
        for k in range(q.OutlineCount()):
            o = q.Outline(k)
            pts = [(mm(o.CPoint(m).x), mm(o.CPoint(m).y)) for m in range(o.PointCount())]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            if max(xs) < self.x0 or min(xs) > self.x0 + self.nx * RES or max(ys) < self.y0 or min(ys) > self.y0 + self.ny * RES:
                continue
            j0 = max(0, int((min(ys) - self.y0) / RES))
            j1 = min(self.ny, int((max(ys) - self.y0) / RES) + 2)
            edges = list(zip(pts, pts[1:] + pts[:1]))
            for j in range(j0, j1):
                y = self.Y[j]
                xi = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in edges if (y0 <= y < y1) or (y1 <= y < y0))
                for a, b in zip(xi[0::2], xi[1::2]):
                    g[j] |= (self.X >= a) & (self.X <= b)


def obstacles(board, grid, netcode, w, own_power=False, via_d=VIA_D, fixed_only=False):
    """Blocked cells per layer for a track of width w (centre line), and for a via centre, against copper of other nets
    (clearance: the larger of the two nets' class clearances, plus 0.01 mm). fixed_only: leave out the routed (unlocked) tracks
    and vias, so that only pads, pours and the script's locked copper block."""
    def cl(item_net):
        return (CL if (own_power or item_net in POWER) else CL_SIG) + 0.01
    rt0, rv0 = w / 2, via_d / 2
    trk = {l: np.zeros((grid.ny, grid.nx), bool) for l in LAYERS}
    via = np.zeros((grid.ny, grid.nx), bool)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == netcode and p.GetNetCode() > 0:
                continue
            rt, rv = rt0 + cl(p.GetNetname()), rv0 + cl(p.GetNetname())
            bb = p.GetBoundingBox()
            x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
            if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                for l in LAYERS:
                    grid.mark_rect(trk[l], x0, y0, x1, y1, rt + (0.1 if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else 0))
                grid.mark_rect(via, x0, y0, x1, y1, rv + 0.1)
            else:
                lay = pcbnew.B_Cu if p.IsOnLayer(pcbnew.B_Cu) else pcbnew.F_Cu
                grid.mark_rect(trk[lay], x0, y0, x1, y1, rt)
                grid.mark_rect(via, x0, y0, x1, y1, rv)
    for t in board.GetTracks():
        same = t.GetNetCode() == netcode
        if fixed_only and not t.IsLocked():
            continue
        rt, rv = rt0 + cl(t.GetNetname()), rv0 + cl(t.GetNetname())
        if t.GetClass() == "PCB_VIA":
            x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
            d = mm(t.GetWidth(pcbnew.F_Cu))
            if same:      # no new via of the net beside it (hole to hole 0.25 mm); its own spot stays free (cleared below)
                grid.mark_seg(via, x, y, x, y, mm(t.GetDrillValue()) / 2 + VIA_DRILL / 2 + 0.25 + 0.05)
                i, j = grid.idx(x, y)
                if 0 <= i < grid.nx and 0 <= j < grid.ny:
                    via[j, i] = False
                continue
            for l in LAYERS:
                grid.mark_seg(trk[l], x, y, x, y, rt + d / 2)
            grid.mark_seg(via, x, y, x, y, rv + d / 2 + 0.05)
        else:
            if same or t.GetLayer() not in LAYERS:
                continue
            a, b = t.GetStart(), t.GetEnd()
            ww = mm(t.GetWidth())
            grid.mark_seg(trk[t.GetLayer()], mm(a.x), mm(a.y), mm(b.x), mm(b.y), rt + ww / 2)
            grid.mark_seg(via, mm(a.x), mm(a.y), mm(b.x), mm(b.y), rv + ww / 2)
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetCode() == netcode or z.GetZoneName() in ("GND pour top", "GND pour bottom"):
            continue          # (the outer ground pours fill whatever is free; they flow round the new copper when refilled)
        rt, rv = rt0 + cl(z.GetNetname()), rv0 + cl(z.GetNetname())
        for l in LAYERS:
            if z.IsOnLayer(l) and z.HasFilledPolysForLayer(l):
                f = z.GetFilledPolysList(l)
                g = np.zeros_like(via)
                grid.mark_poly(g, f, max(rt, rv))
                trk[l] |= g
                via |= g
        # (stage 4) a through via also passes the plane layers: no new via through another net's power strip on In1 or In4 (the
        # strips keep their width); the ground planes themselves make room round a via (antipad) and are left out
        if z.GetZoneName() not in ("GND plane In1", "GND plane In4"):
            for l in PLANE_LAYERS:
                if z.IsOnLayer(l) and z.HasFilledPolysForLayer(l):
                    g = np.zeros_like(via)
                    grid.mark_poly(g, z.GetFilledPolysList(l), rv)
                    via |= g
    # board edge (copper keeps 0.3 mm)
    edge = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge)
    inside = np.zeros_like(via)
    shr = pcbnew.SHAPE_POLY_SET(edge)
    shr.Deflate(pcbnew.FromMM(0.3 + max(w / 2, via_d / 2)), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.02))
    grid.mark_poly(inside, shr, 0)
    for l in LAYERS:
        trk[l] |= ~inside
    via |= ~inside
    for l in LAYERS:
        via |= trk[l] & False
    return trk, via


def astar(grid, trk, via, starts, goals, soft=None, soft_via=None, pen=None, pen_via=None, extra=None):
    """starts/goals: sets of (i, j, li). Returns the path as a list of (i, j, li) or None. soft/soft_via: cells taken by routed
    copper that may be ripped up; passing them costs `pen` per cell (`pen_via` for a via). extra: per-layer cost arrays added to
    every step (the rip-up history)."""
    pen = PEN if pen is None else pen
    pen_via = PEN_VIA if pen_via is None else pen_via
    nl = len(LAYERS)
    goal = set(goals)
    gi = np.array([g[0] for g in goals])
    gj = np.array([g[1] for g in goals])

    def h(i, j):
        return float(np.min(np.hypot(gi - i, gj - j)))
    openh = []
    best = {}
    prev = {}
    for s in starts:
        best[s] = 0.0
        heapq.heappush(openh, (h(s[0], s[1]), 0.0, s))
    steps = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    lcost = LCOST
    n = 0
    while openh:
        f, g, s = heapq.heappop(openh)
        if g > best.get(s, 1e18) + 1e-9:
            continue
        if s in goal:
            path = [s]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1]
        n += 1
        if n > NODE_LIMIT:
            return None
        i, j, li = s
        for di, dj, c in steps:
            ii, jj = i + di, j + dj
            if 0 <= ii < grid.nx and 0 <= jj < grid.ny and not trk[LAYERS[li]][jj, ii]:
                ns = (ii, jj, li)
                ng = g + c * lcost[li]
                if soft is not None and soft[LAYERS[li]][jj, ii]:
                    ng += pen
                if extra is not None:
                    ng += extra[li][jj, ii]
                if ng < best.get(ns, 1e18) - 1e-9:
                    best[ns] = ng
                    prev[ns] = s
                    heapq.heappush(openh, (ng + h(ii, jj), ng, ns))
        if not via[j, i]:
            for lj in range(nl):
                if lj != li and not trk[LAYERS[lj]][j, i]:
                    ns = (i, j, lj)
                    ng = g + VIA_COST
                    if soft_via is not None and soft_via[j, i]:
                        ng += pen_via
                    if ng < best.get(ns, 1e18) - 1e-9:
                        best[ns] = ng
                        prev[ns] = s
                        heapq.heappush(openh, (ng + h(i, j), ng, ns))
    return None


def item_cells(board, grid, desc, pos, netcode, trk):
    """Start/goal cells of one DRC item: pads by their copper on their layers, tracks and vias by their position."""
    x, y = pos
    cells = set()
    m = re.match(r"(?:PTH )?[Pp]ad (\S+) \[[^\]]*\] of (\S+)", desc)
    if m:
        num, ref = m.group(1), m.group(2)
        for fp in board.GetFootprints():
            if fp.GetReference() != ref:
                continue
            for p in fp.Pads():
                if p.GetNumber() != num or p.GetNetCode() != netcode:
                    continue
                bb = p.GetBoundingBox()
                lays = [li for li, l in enumerate(LAYERS) if p.IsOnLayer(l)]
                i0, j0 = grid.idx(mm(bb.GetLeft()), mm(bb.GetTop()))
                i1, j1 = grid.idx(mm(bb.GetRight()), mm(bb.GetBottom()))
                for i in range(max(0, i0), min(grid.nx, i1 + 1)):
                    for j in range(max(0, j0), min(grid.ny, j1 + 1)):
                        for li in lays:
                            if p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(float(grid.X[i])), pcbnew.FromMM(float(grid.Y[j])))):
                                cells.add((i, j, li))
    if not cells:
        i, j = grid.idx(x, y)
        lays = range(len(LAYERS))
        if "on F.Cu" in desc and "B.Cu" not in desc:
            lays = [0]
        elif "on B.Cu" in desc and "F.Cu" not in desc:
            lays = [3]
        elif "on In2.Cu" in desc:
            lays = [1]
        elif "on In3.Cu" in desc:
            lays = [2]
        for li in lays:
            cells.add((i, j, li))
    return cells


def pull(path, trk):
    """String pulling: on each run of one layer, replace the grid path by the fewest straight segments whose centre line crosses
    no blocked cell (the grid is already grown by half the width plus the clearance)."""
    def clear(a, b, l):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 1
        for k in range(n + 1):
            i = int(round(a[0] + (b[0] - a[0]) * k / n))
            j = int(round(a[1] + (b[1] - a[1]) * k / n))
            if trk[LAYERS[l]][j, i]:
                return False
        return True
    out = [path[0]]
    k = 0
    while k < len(path) - 1:
        if path[k + 1][2] != path[k][2]:          # via: keep both cells
            out.append(path[k + 1])
            k += 1
            continue
        best = k + 1
        m = k + 1
        while m < len(path) and path[m][2] == path[k][2]:
            if clear(path[k], path[m], path[k][2]):
                best = m
            m += 1
        out.append(path[best])
        k = best
    return out


def simplify(path):
    out = [path[0]]
    for k in range(1, len(path) - 1):
        a, b, c = out[-1], path[k], path[k + 1]
        if a[2] == b[2] == c[2] and (b[0] - a[0]) * (c[1] - b[1]) == (b[1] - a[1]) * (c[0] - b[0]):
            continue
        out.append(b)
    out.append(path[-1])
    return out


def _seg_dist(ax, ay, bx, by, px, py):
    """Distance from points (arrays px, py) to the segment a-b."""
    vx, vy = bx - ax, by - ay
    ln2 = vx * vx + vy * vy
    tt = np.clip(((px - ax) * vx + (py - ay) * vy) / ln2, 0, 1) if ln2 > 0 else np.zeros(np.shape(px))
    return np.hypot(px - ax - tt * vx, py - ay - tt * vy)


def conflicts(board, netcode, segs, vias, w, vd, own_power):
    """Routed (unlocked) tracks and vias of other nets too close to the new copper: segs [(layer, x0, y0, x1, y1)], vias [(x, y)]."""
    pts = {}
    for l, x0, y0, x1, y1 in segs:
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.02) + 1)
        ts = np.linspace(0, 1, n)
        px, py = x0 + (x1 - x0) * ts, y0 + (y1 - y0) * ts
        a, b = pts.get(l, (np.zeros(0), np.zeros(0)))
        pts[l] = (np.concatenate([a, px]), np.concatenate([b, py]))
    vx = np.array([v[0] for v in vias]) if vias else np.zeros(0)
    vy = np.array([v[1] for v in vias]) if vias else np.zeros(0)
    out = []
    for t in board.GetTracks():
        if t.IsLocked() or t.GetNetCode() == netcode:
            continue
        c = (CL if (own_power or t.GetNetname() in POWER) else CL_SIG) + 0.03
        if t.GetClass() == "PCB_VIA":
            x, y, d = mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu))
            hit = any(len(px) and (np.hypot(px - x, py - y) < d / 2 + w / 2 + c).any() for px, py in pts.values())
            hit = hit or (len(vx) and (np.hypot(vx - x, vy - y) < d / 2 + vd / 2 + c).any())
        else:
            a, b = t.GetStart(), t.GetEnd()
            ax, ay, bx, by, ww = mm(a.x), mm(a.y), mm(b.x), mm(b.y), mm(t.GetWidth())
            hit = False
            if t.GetLayer() in pts:
                px, py = pts[t.GetLayer()]
                hit = (_seg_dist(ax, ay, bx, by, px, py) < ww / 2 + w / 2 + c).any()
            hit = hit or (len(vx) and (_seg_dist(ax, ay, bx, by, vx, vy) < ww / 2 + vd / 2 + c).any())
        if hit:
            out.append(t)
    return out


def finish(board_file, drc_json, width_of, routed_file, only_nets=None, log=print, power=(), via_of=lambda net: (VIA_D, VIA_DRILL),
           ripup=False):
    """Route each open connection of drc_json on board_file; append to routed_file. Returns (routed, failed). ripup: a connection
    that finds no free way is routed through the routed copper of other nets where it must (as little as it can), and those tracks
    and vias are taken out (their connections open again, for the next pass)."""
    POWER.update(power)
    board = pcbnew.LoadBoard(board_file)
    d = json.load(open(drc_json))
    data = json.load(open(routed_file))
    ok, bad = 0, []
    for u in d["unconnected_items"]:
        it = u["items"]
        if len(it) != 2:
            continue
        net = re.findall(r"\[([^\]]+)\]", it[0]["description"])
        if not net:
            continue
        net = net[0]
        if only_nets is not None and net not in only_nets:
            continue
        nc = board.FindNet(net).GetNetCode()
        w = width_of(net)
        (ax, ay), (bx, by) = [(i["pos"]["x"], i["pos"]["y"]) for i in it]
        m = MARGIN
        grid = Grid(board, min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m)
        vd, vdr = via_of(net)
        trk, via = obstacles(board, grid, nc, w, net in POWER, vd)
        s = item_cells(board, grid, it[0]["description"], (ax, ay), nc, trk)
        g = item_cells(board, grid, it[1]["description"], (bx, by), nc, trk)
        for c in s | g:       # the end cells themselves are free (inside own copper)
            trk[LAYERS[c[2]]][c[1], c[0]] = False
        gnd_fanout = net == "GND"
        if gnd_fanout:        # ground: any spot for a via joins the In1 plane; go to the nearest such spot from the first item
            ci, cj = grid.idx(ax, ay)
            g = set()
            for j in range(max(0, cj - 40), min(grid.ny, cj + 41)):
                for i in range(max(0, ci - 40), min(grid.nx, ci + 41)):
                    if not via[j, i]:
                        for li in range(len(LAYERS)):
                            if not trk[LAYERS[li]][j, i]:
                                g.add((i, j, li))
            if not g:
                bad.append((net, (ax, ay), (bx, by)))
                continue
        path = astar(grid, trk, via, s, g)
        ripped = []
        if not path and ripup and not gnd_fanout:
            trk_h, via_h = obstacles(board, grid, nc, w, net in POWER, vd, fixed_only=True)
            for c in s | g:
                trk_h[LAYERS[c[2]]][c[1], c[0]] = False
            near = np.zeros_like(via)
            k = int(R_LOCAL / RES)
            for cells in (s, g):
                ii = [c[0] for c in cells]
                jj = [c[1] for c in cells]
                near[max(0, min(jj) - k):max(jj) + k + 1, max(0, min(ii) - k):max(ii) + k + 1] = True
            soft = {l: trk[l] & ~trk_h[l] & near for l in LAYERS}
            trk_r = {l: trk_h[l] | (trk[l] & ~near) for l in LAYERS}
            via_r = via_h | (via & ~near)
            extra = [PEN_HIST * hist_local(board, grid, l) for l in LAYERS]
            path = astar(grid, trk_r, via_r, s, g, soft, via & ~via_h & near, extra=extra)
            if path:
                hist_add(board, grid, [c for c in path if soft[LAYERS[c[2]]][c[1], c[0]]])
            if path:
                pts = simplify(pull(path, trk))      # (straight lines only through free cells: no more ripped than the path needs)
                segs = [(LAYERS[p0[2]], grid.X[p0[0]], grid.Y[p0[1]], grid.X[p1[0]], grid.Y[p1[1]])
                        for p0, p1 in zip(pts, pts[1:]) if p0[2] == p1[2]]
                vias_new = [(grid.X[p0[0]], grid.Y[p0[1]]) for p0, p1 in zip(pts, pts[1:]) if p0[2] != p1[2]]
                ripped = conflicts(board, nc, segs, vias_new, w, vd, net in POWER)
                if len({t.GetNetname() for t in ripped}) > RIP_NETS:
                    path, ripped = None, []      # would open more than it closes
        if path and gnd_fanout:
            path = path + [(path[-1][0], path[-1][1], (path[-1][2] + 1) % len(LAYERS))]    # ends in a via
        if not path:
            bad.append((net, (ax, ay), (bx, by)))
            log(f"   open: {net} between ({ax:.2f},{ay:.2f}) and ({bx:.2f},{by:.2f})")
            continue
        if ripped:
            gone_t, gone_v = set(), set()
            for t in ripped:
                if t.GetClass() == "PCB_VIA":
                    gone_v.add((t.GetNetname(), round(mm(t.GetPosition().x), 3), round(mm(t.GetPosition().y), 3)))
                else:
                    gone_t.add((t.GetNetname(), LNAME.get(t.GetLayer()), round(mm(t.GetStart().x), 3), round(mm(t.GetStart().y), 3),
                                round(mm(t.GetEnd().x), 3), round(mm(t.GetEnd().y), 3)))
                board.RemoveNative(t)
            data["tracks"] = [tr for tr in data["tracks"]
                              if (tr[0], tr[1], round(tr[3], 3), round(tr[4], 3), round(tr[5], 3), round(tr[6], 3)) not in gone_t]
            data["vias"] = [v for v in data["vias"] if (v[0], round(v[1], 3), round(v[2], 3)) not in gone_v]
            data["ripped_up"] = data.get("ripped_up", 0) + len(ripped)
            log(f"   {net}: routed through {len(ripped)} routed items of other nets, taken out")
        else:
            pts = simplify(pull(path, trk))
        placed_here = set()
        for p0, p1 in zip(pts, pts[1:]):
            x0, y0, x1, y1 = grid.X[p0[0]], grid.Y[p0[1]], grid.X[p1[0]], grid.Y[p1[1]]
            if p0[2] != p1[2]:
                here = (round(float(x0), 3), round(float(y0), 3))
                if here in placed_here or any(v.GetClass() == "PCB_VIA" and v.GetNetCode() == nc and
                                              abs(mm(v.GetPosition().x) - here[0]) < 0.06 and abs(mm(v.GetPosition().y) - here[1]) < 0.06
                                              for v in board.GetTracks()):
                    continue          # one via per spot (a path may change layer twice in one cell)
                placed_here.add(here)
                data["vias"].append([net, round(float(x0), 4), round(float(y0), 4), vd, vdr])
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(float(x0)), pcbnew.FromMM(float(y0))))
                v.SetWidth(pcbnew.FromMM(vd))
                v.SetDrill(pcbnew.FromMM(vdr))
                v.SetNet(board.FindNet(net))
                board.Add(v)
            else:
                lay = LAYERS[p0[2]]
                data["tracks"].append([net, LNAME[lay], w, round(float(x0), 4), round(float(y0), 4), round(float(x1), 4), round(float(y1), 4)])
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(float(x0)), pcbnew.FromMM(float(y0))))
                t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(float(x1)), pcbnew.FromMM(float(y1))))
                t.SetWidth(pcbnew.FromMM(w))
                t.SetLayer(lay)
                t.SetNet(board.FindNet(net))
                board.Add(t)
        ok += 1
    data["finished_by_script"] = data.get("finished_by_script", 0) + ok
    with open(routed_file, "w") as f:
        json.dump(data, f, indent=0)
    return ok, bad


# ------------------------------------------------------------------------------------------------ rails (stage 3)
NECK_R = 1.0        # mm round each end of a rail connection where the track may neck down to NECK_W (an IC pin, an escape via)
NECK_W = 0.2
RAIL_LCOST = [1.0, 1.3, 1.3, 1.0]   # (stage 4) the rails prefer the outer (1 oz) layers: the inner ones are 0.5 oz and kept for signals


def _astar2(grid, trk, via, trk_n, via_n, neck, starts, goals):
    """A* where a cell is passable at full width (trk/via free) or, inside the neck mask, at the neck width (trk_n/via_n free)."""
    nl = len(LAYERS)
    goal = set(goals)
    gi = np.array([g[0] for g in goals])
    gj = np.array([g[1] for g in goals])

    def h(i, j):
        return float(np.min(np.hypot(gi - i, gj - j)))
    openh, best, prev = [], {}, {}
    for s in starts:
        best[s] = 0.0
        heapq.heappush(openh, (h(s[0], s[1]), 0.0, s))
    steps = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    lcost = RAIL_LCOST
    n = 0
    while openh:
        f, g, s = heapq.heappop(openh)
        if g > best.get(s, 1e18) + 1e-9:
            continue
        if s in goal:
            path = [s]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1]
        n += 1
        if n > NODE_LIMIT:
            return None
        i, j, li = s
        L = LAYERS[li]
        for di, dj, c in steps:
            ii, jj = i + di, j + dj
            if 0 <= ii < grid.nx and 0 <= jj < grid.ny:
                full = not trk[L][jj, ii]
                if not full and not (neck[jj, ii] and not trk_n[L][jj, ii]):
                    continue
                ns = (ii, jj, li)
                ng = g + c * lcost[li] + (0.0 if full else 0.5)
                if ng < best.get(ns, 1e18) - 1e-9:
                    best[ns] = ng
                    prev[ns] = s
                    heapq.heappush(openh, (ng + h(ii, jj), ng, ns))
        vfull = not via[j, i]
        if vfull or (neck[j, i] and not via_n[j, i]):
            for lj in range(nl):
                if lj == li:
                    continue
                L2 = LAYERS[lj]
                if trk[L2][j, i] and not (neck[j, i] and not trk_n[L2][j, i]):
                    continue
                ns = (i, j, lj)
                ng = g + VIA_COST + (0.0 if vfull else 5.0)
                if ng < best.get(ns, 1e18) - 1e-9:
                    best[ns] = ng
                    prev[ns] = s
                    heapq.heappush(openh, (ng + h(i, j), ng, ns))
    return None


def finish_rails(board_file, drc_json, rails, width_of, routed_file, power=(), log=print, via_full=(0.6, 0.3), via_neck=(0.45, 0.2)):
    """Route the open connections of the rail nets at their class width; within NECK_R of either end the track may neck down to
    NECK_W (and use a 0.45/0.2 via) where the full width does not fit. Appends to routed_file. Returns (routed, failed, necks), necks
    being [(net, layer, length mm)] of every narrow run drawn."""
    POWER.update(power)
    board = pcbnew.LoadBoard(board_file)
    d = json.load(open(drc_json))
    data = json.load(open(routed_file))
    ok, bad, necks = 0, [], []
    for u in d["unconnected_items"]:
        it = u["items"]
        if len(it) != 2:
            continue
        net = re.findall(r"\[([^\]]+)\]", it[0]["description"])
        if not net or net[0] not in rails:
            continue
        net = net[0]
        nc = board.FindNet(net).GetNetCode()
        w = width_of(net)
        (ax, ay), (bx, by) = [(i["pos"]["x"], i["pos"]["y"]) for i in it]
        m = MARGIN
        grid = Grid(board, min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m)
        global CL, CL_SIG
        saved = (CL, CL_SIG)
        CL, CL_SIG = CL + 0.03, CL_SIG + 0.03       # margin for the grid's rounding and the string pulling
        trk, via = obstacles(board, grid, nc, w, True, via_full[0])
        trk_n, via_n = obstacles(board, grid, nc, NECK_W, True, via_neck[0])
        CL, CL_SIG = saved
        # no via on (or touching) an SMD pad of its own net: a via in a pad needs plugging (an extra-cost option)
        for fp in board.GetFootprints():
            for p in fp.Pads():
                if p.GetNetCode() == nc and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                    bb = p.GetBoundingBox()
                    box = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
                    grid.mark_rect(via, *box, via_full[0] / 2 + 0.05)
                    grid.mark_rect(via_n, *box, via_neck[0] / 2 + 0.05)
        trk0 = {l: trk[l].copy() for l in LAYERS}       # before the end cells are freed: decides the width drawn there
        s = item_cells(board, grid, it[0]["description"], (ax, ay), nc, trk)
        g = item_cells(board, grid, it[1]["description"], (bx, by), nc, trk)
        # end cells: only those where a neck-width track is legal (inside a pad, away from its neighbours), else the middle cell
        def legal(cells):
            ok_ = {c for c in cells if not trk_n[LAYERS[c[2]]][c[1], c[0]]}
            if ok_:
                return ok_
            ci = sorted(cells)[len(cells) // 2]
            return {ci}
        s, g = legal(s), legal(g)
        for c in s | g:
            trk[LAYERS[c[2]]][c[1], c[0]] = False
            trk_n[LAYERS[c[2]]][c[1], c[0]] = False
        neck = np.zeros_like(via)
        k = int(NECK_R / RES)
        for cells in (s, g):
            ii = [c[0] for c in cells]
            jj = [c[1] for c in cells]
            ci, cj = (min(ii) + max(ii)) // 2, (min(jj) + max(jj)) // 2
            ext = max(max(ii) - min(ii), max(jj) - min(jj)) // 2
            yy, xx = np.ogrid[:grid.ny, :grid.nx]
            neck |= (xx - ci) ** 2 + (yy - cj) ** 2 <= (k + ext) ** 2
        path = _astar2(grid, trk, via, trk_n, via_n, neck, s, g)
        if not path:
            bad.append((net, (ax, ay), (bx, by)))
            log(f"   open: {net} between ({ax:.2f},{ay:.2f}) and ({bx:.2f},{by:.2f})")
            continue
        # split the path into runs of one layer and one width (full where the full width fits, else the neck width)
        def thin(c):
            return bool(trk0[LAYERS[c[2]]][c[1], c[0]])
        runs, cur = [], [path[0]]
        for c in path[1:]:
            p0 = cur[-1]
            if c[2] != p0[2]:
                runs.append(cur)
                runs.append([p0, c])          # a via
                cur = [c]
            elif thin(p0) and not thin(c):    # neck ends: the narrow run reaches the first cell where the full width is legal
                cur.append(c)
                runs.append(cur)
                cur = [c]
            elif thin(c) and not thin(p0):    # neck starts at the last cell where the full width is legal
                runs.append(cur)
                cur = [p0, c]
            else:
                cur.append(c)
        runs.append(cur)
        placed_here = set()
        for r in runs:
            if len(r) == 2 and r[0][2] != r[1][2]:
                x0, y0 = float(grid.X[r[0][0]]), float(grid.Y[r[0][1]])
                here = (round(x0, 3), round(y0, 3))
                if here in placed_here or any(v.GetClass() == "PCB_VIA" and v.GetNetCode() == nc and
                                              math.hypot(mm(v.GetPosition().x) - x0, mm(v.GetPosition().y) - y0) < 0.2
                                              for v in board.GetTracks()):
                    continue          # one via per spot
                placed_here.add(here)
                vd, vdr = via_full if not via[r[0][1], r[0][0]] else via_neck
                data["vias"].append([net, round(x0, 4), round(y0, 4), vd, vdr])
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
                v.SetWidth(pcbnew.FromMM(vd))
                v.SetDrill(pcbnew.FromMM(vdr))
                v.SetNet(board.FindNet(net))
                board.Add(v)
                continue
            if len(r) < 2:
                continue
            narrow = any(thin(c) for c in r)
            ww = NECK_W if narrow else w
            pts = simplify(pull(r, trk_n if narrow else trk0))
            ln = 0.0
            for p0, p1 in zip(pts, pts[1:]):
                x0, y0, x1, y1 = (float(grid.X[p0[0]]), float(grid.Y[p0[1]]), float(grid.X[p1[0]]), float(grid.Y[p1[1]]))
                if (x0, y0) == (x1, y1):
                    continue
                lay = LAYERS[p0[2]]
                data["tracks"].append([net, LNAME[lay], ww, round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)])
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
                t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
                t.SetWidth(pcbnew.FromMM(ww))
                t.SetLayer(lay)
                t.SetNet(board.FindNet(net))
                board.Add(t)
                ln += math.hypot(x1 - x0, y1 - y0)
            if narrow:
                necks.append((net, LNAME[LAYERS[r[0][2]]], round(ln, 2)))
        ok += 1
    with open(routed_file, "w") as f:
        json.dump(data, f, indent=0)
    return ok, bad, necks

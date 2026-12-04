#!/usr/bin/env python3
"""Finish the connections the autorouter left open: a small grid router (A* on a 0.1 mm grid over F.Cu, In2.Cu and B.Cu; In1 is the
ground plane and carries no track), used by `layout_main.py finish`. Each open connection of KiCad's DRC report is routed between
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
LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
LNAME = {pcbnew.F_Cu: "F.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
VIA_D, VIA_DRILL = 0.45, 0.2
VIA_COST = 14.0
NODE_LIMIT = 1500000
MARGIN = 6.0        # mm round the two ends of a connection: the area searched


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


def obstacles(board, grid, netcode, w, own_power=False, via_d=VIA_D):
    """Blocked cells per layer for a track of width w (centre line), and for a via centre, against copper of other nets
    (clearance: the larger of the two nets' class clearances, plus 0.01 mm)."""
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
        rt, rv = rt0 + cl(t.GetNetname()), rv0 + cl(t.GetNetname())
        if t.GetClass() == "PCB_VIA":
            x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
            d = mm(t.GetWidth(pcbnew.F_Cu))
            if same:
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


def astar(grid, trk, via, starts, goals):
    """starts/goals: sets of (i, j, li). Returns the path as a list of (i, j, li) or None."""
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
    lcost = [1.0, 1.15, 1.0]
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
                if ng < best.get(ns, 1e18) - 1e-9:
                    best[ns] = ng
                    prev[ns] = s
                    heapq.heappush(openh, (ng + h(ii, jj), ng, ns))
        if not via[j, i]:
            for lj in range(nl):
                if lj != li and not trk[LAYERS[lj]][j, i]:
                    ns = (i, j, lj)
                    ng = g + VIA_COST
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
            lays = [2]
        elif "on In2.Cu" in desc:
            lays = [1]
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


def finish(board_file, drc_json, width_of, routed_file, only_nets=None, log=print, power=(), via_of=lambda net: (VIA_D, VIA_DRILL)):
    """Route each open connection of drc_json on board_file; append to routed_file. Returns (routed, failed)."""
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
        if path and gnd_fanout:
            path = path + [(path[-1][0], path[-1][1], (path[-1][2] + 1) % len(LAYERS))]    # ends in a via
        if not path:
            bad.append((net, (ax, ay), (bx, by)))
            log(f"   open: {net} between ({ax:.2f},{ay:.2f}) and ({bx:.2f},{by:.2f})")
            continue
        pts = simplify(pull(path, trk))
        for p0, p1 in zip(pts, pts[1:]):
            x0, y0, x1, y1 = grid.X[p0[0]], grid.Y[p0[1]], grid.X[p1[0]], grid.Y[p1[1]]
            if p0[2] != p1[2]:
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

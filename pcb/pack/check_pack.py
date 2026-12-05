#!/usr/bin/env python3
"""Checks of the pack board that KiCad's DRC does not make: the narrowest copper section of each power net with
an IPC-2221 temperature-rise estimate, and the silkscreen findings sorted by cause.

Reads layouts/default/default.kicad_pcb (after layout_pack.py has filled the zones).

Narrowest section (the main figure, run for every power net): the copper of the net on both layers (zone fills,
tracks, pads; the layers joined by the vias' barrels and by plated pads) is rasterised at 0.1 mm and Laplace's
equation is solved for the potential between the two terminal pad sets (conjugate gradient, numpy only). The
equipotential lines are cuts across the current's way whatever its direction, diagonal or curved; the length of
the shortest one, both layers together, is the narrowest section (co-area formula: length of a level set =
integral of |grad V| over the cells in a thin potential band). The first and last 10 % of the voltage drop are not
counted: they lie inside the terminal pads and their thermal spokes. This replaces the earlier vertical cuts, which
missed a diagonal neck between two pads (2.36 mm where the cuts said 5.30 mm). The check FAILS (exit status 1) if a net
is narrower than its limit in LIMIT_MM. Accuracy: the raster step is 0.1 mm, so a figure is good to about 0.1 to 0.2 mm. PACK+ must reach 5.0 mm at 2 oz
(10.0 mm in 1 oz terms; 5.02 mm measured on 2026-12-05, so the margin is the raster's 0.1 mm); the other limits are set a little below what the board has, so that a later change cannot narrow them unnoticed.
The old vertical cuts (PATHS) are still printed for comparison.

The vertical cuts: for each power net the copper is cut with straight lines across the current's way, every 0.05 mm
along the stretch given in PATHS, and the cut with the least copper (width per layer) is reported with the
temperature rise that IPC-2221 gives for that width at 5 A continuous and at 20 A.

IPC-2221 (external layers):  I = 0.048 * dT^0.44 * A^0.725,  I in A, dT in degrees C, A = cross-section in mil^2.
So dT = (I / (0.048 * A^0.725))^(1 / 0.44). Copper 1 oz = 35 um = 1.378 mil thick. Where the neck has copper on
both layers, the current is split in proportion to the widths and the warmer layer is reported. The formula is
for long conductors in still air; the necks here are a few mm long between wide copper, which spreads the heat,
so the real rise is lower. A rough estimate, not a measurement.

Silkscreen: KiCad's DRC report names the wrong footprint for many silk findings on this board, because
atopile gives the graphics and fields of every copy of a footprint the same UUIDs (see NOTES.md). This script
measures the silk itself: silk against silk of another footprint, silk within 0.15 mm of a pad's solder-mask
opening (JLCPCB's pad-to-silkscreen figure), silk within 0.3 mm of the board edge, and says for each finding
whether it lies within one footprint (drawn so by the footprint) or between two (caused by the placement).

    python3 check_pack.py
"""
import os
import sys

import numpy as np
import pcbnew
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")
X0, Y0 = 100.0, 100.0
COPPER_OZ = 2.0               # the board is ordered in 2 oz outer copper (README)
COPPER_MIL = 1.378 * COPPER_OZ
CURRENTS = (5.0, 20.0)
RHO, T_CU = 1.72e-8, 35e-6 * COPPER_OZ
RS = RHO / T_CU               # sheet resistance of one layer, ohm per square
VIA_WALL, BOARD_T = 20e-6, 1.6e-3
GRID = 0.1                    # mm
END_SKIP = 0.10               # fraction of the voltage drop ignored at each end (inside the terminals)
# net -> (terminal pads A, terminal pads B), as (reference, pad number or None for all pads of that reference)
TERMINALS = {
    "PACK+": ([("W2", None)], [("F1", "1")]),
    "OUT+": ([("F1", "2")], [("W6", None)]),
    "OUT-": ([("Q1", "1")], [("W5", None)]),
    "PACK-": ([("R14", "1")], [("W1", None)]),
}
# The two bridges between parts' own terminals (R14 to Q2, Q2 to Q1; 0.6 to 1.4 mm long, as wide as the terminals) have no
# neck for the field method to find (its figure there is set by the terminals' edges), so they keep the straight cuts.
# Smallest allowed narrowest section, mm, both layers together, 2 oz copper (= twice that in 1 oz copper). PACK+ is the
# long one-neck path; the others are short bridges between parts' own terminals, so their limit is lower.
LIMIT_MM = {"PACK+": 5.0, "OUT+": 7.0, "OUT-": 3.0, "PACK-": 2.0}
LIMIT_CUT_MM = {"PROT_SNS_OUT": 3.0, "PROT_FET_MID": 5.0}   # straight-cut limits of the bridges

# net -> (direction of the cuts, from, to, cross range); "x": vertical cut lines at x = from..to, spanning y in
# the cross range; "y": horizontal cut lines. Coordinates in mm from the outline's corner. Each range runs
# between the pads at the two ends of the stretch, so the pads themselves are not counted as a neck.
PATHS = {
    "PACK+": ("x", 3.75, 33.4, (0.0, 22.3)),          # B+ pad -> fuse pad 1 (F1)
    "OUT+": ("x", 40.6, 52.75, (0.0, 22.3)),          # fuse pad 2 (F1) -> OUT+ pad
    "OUT-": ("x", 27.6, 52.75, (12.0, 22.3)),         # Q1 sources -> OUT- pad
    "PACK-": ("x", 3.75, 5.45, (17.6, 22.3)),         # B- pad -> sense resistor pad 1 (power ground only)
    "PROT_SNS_OUT": ("x", 12.95, 14.3, (16.0, 21.6)),  # sense resistor pad 2 -> Q2 sources
    "PROT_FET_MID": ("x", 20.7, 21.2, (16.0, 22.3)),  # Q2 drain -> Q1 drain
}


def net_copper(board, netname, layer):
    s = pcbnew.SHAPE_POLY_SET()
    err = pcbnew.FromMM(0.005)
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetname() != netname or not z.IsOnLayer(layer):
            continue
        s.Append(z.GetFilledPolysList(layer))
    for t in board.GetTracks():
        if t.GetNetname() == netname and t.IsOnLayer(layer):
            t.TransformShapeToPolygon(s, layer, 0, err, pcbnew.ERROR_INSIDE)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == netname and p.IsOnLayer(layer):
                p.TransformShapeToPolygon(s, layer, 0, err, pcbnew.ERROR_INSIDE)
    s.Simplify()
    return s


def cut_width(copper, d, at, lo, hi):
    """Total length of copper crossed by the line d = at between lo and hi (mm)."""
    t = 0.002
    r = pcbnew.SHAPE_POLY_SET()
    r.NewOutline()
    if d == "x":
        pts = ((at - t / 2, lo), (at + t / 2, lo), (at + t / 2, hi), (at - t / 2, hi))
    else:
        pts = ((lo, at - t / 2), (hi, at - t / 2), (hi, at + t / 2), (lo, at + t / 2))
    for x, y in pts:
        r.Append(pcbnew.FromMM(X0 + x), pcbnew.FromMM(Y0 + y))
    r.BooleanIntersection(copper)
    return r.Area() / 1e12 / t



def _mask(polys, x0, y0, nx, ny):
    mask = np.zeros((ny, nx), bool)
    for i in range(polys.OutlineCount()):
        img = Image.new("1", (nx, ny), 0)
        d = ImageDraw.Draw(img)

        def pts(chain):
            return [((pcbnew.ToMM(chain.CPoint(k).x) - x0) / GRID - 0.5, (pcbnew.ToMM(chain.CPoint(k).y) - y0) / GRID - 0.5)
                    for k in range(chain.PointCount())]
        d.polygon(pts(polys.Outline(i)), fill=1)
        for j in range(polys.HoleCount(i)):
            d.polygon(pts(polys.Hole(i, j)), fill=0)
        mask |= np.array(img, bool)
    return mask


def _pads(board, refpads, layer):
    s = pcbnew.SHAPE_POLY_SET()
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    for ref, num in refpads:
        for p in fps[ref].Pads():
            if (num is None or p.GetNumber() == num) and p.IsOnLayer(layer) and p.GetNetname():
                p.TransformShapeToPolygon(s, layer, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
    s.Simplify()
    return s


def narrowest_section(board, netname):
    """Potential solution between the net's terminals; returns (resistance in mohm, narrowest section: (top mm,
    bottom mm), its place (x, y in mm from the outline's corner), its place along the voltage drop 0..1)."""
    ta, tb = TERMINALS[netname]
    layers = [pcbnew.F_Cu, pcbnew.B_Cu]
    shapes = [net_copper(board, netname, l) for l in layers]
    L, T, R_, B_ = 1e9, 1e9, -1e9, -1e9
    for s in shapes:
        if s.OutlineCount():
            b = s.BBox()
            L, T = min(L, pcbnew.ToMM(b.GetLeft())), min(T, pcbnew.ToMM(b.GetTop()))
            R_, B_ = max(R_, pcbnew.ToMM(b.GetRight())), max(B_, pcbnew.ToMM(b.GetBottom()))
    x0, y0 = L - 0.2, T - 0.2
    nx, ny = int((R_ + 0.2 - x0) / GRID) + 1, int((B_ + 0.2 - y0) / GRID) + 1
    cu = np.stack([_mask(s, x0, y0, nx, ny) for s in shapes])
    term_a = np.stack([_mask(_pads(board, ta, l), x0, y0, nx, ny) for l in layers]) & cu
    term_b = np.stack([_mask(_pads(board, tb, l), x0, y0, nx, ny) for l in layers]) & cu
    links = []                   # (iy, ix, conductance) between the layers: via barrels (20 um wall) and plated pads
    term_refs = {r for r, _ in ta + tb}
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA" and t.GetNetname() == netname:
            cx, cy = pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y)
            r = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2
            g = np.pi * pcbnew.ToMM(t.GetDrill()) * 1e-3 * VIA_WALL / (RHO * BOARD_T)
            cells = _disc(cu, cx, cy, r, x0, y0)
            for c in cells:
                links.append((c[0], c[1], g / max(len(cells), 1)))
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == netname and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and fp.GetReference() not in term_refs:
                cx, cy = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
                cells = _disc(cu, cx, cy, pcbnew.ToMM(p.GetSize(pcbnew.F_Cu).x) / 2, x0, y0)
                for c in cells:
                    links.append((c[0], c[1], 1e4 / max(len(cells), 1)))      # solder-filled barrel: a short
    ly = np.array([l[0] for l in links], int)
    lx = np.array([l[1] for l in links], int)
    lg = np.array([l[2] for l in links])
    g = 1.0 / RS
    fixed = term_a | term_b
    free = cu & ~fixed

    def apply(v):
        out = np.zeros_like(v)
        for ax in (1, 2):
            a, vv, o = np.swapaxes(cu, ax, 2), np.swapaxes(v, ax, 2), np.swapaxes(out, ax, 2)
            both = a[..., 1:] & a[..., :-1]
            diff = (vv[..., 1:] - vv[..., :-1]) * both * g
            o[..., 1:] += diff
            o[..., :-1] -= diff
        if len(lg):
            d = (v[0, ly, lx] - v[1, ly, lx]) * lg
            np.add.at(out[0], (ly, lx), d)
            np.add.at(out[1], (ly, lx), -d)
        return out

    deg = np.zeros(cu.shape)
    for ax in (1, 2):
        a, dd = np.swapaxes(cu, ax, 2), np.swapaxes(deg, ax, 2)
        both = a[..., 1:] & a[..., :-1]
        dd[..., 1:] += both * g
        dd[..., :-1] += both * g
    if len(lg):
        np.add.at(deg[0], (ly, lx), lg)
        np.add.at(deg[1], (ly, lx), lg)
    deg[deg == 0] = 1.0
    V = np.zeros(cu.shape)
    V[term_a] = 1.0
    rhs = -apply(V) * free
    x = np.zeros(cu.shape)
    r = rhs - apply(x) * free
    z = r / deg * free
    p = z.copy()
    rz = (r * z).sum()
    nb = np.sqrt((rhs * rhs).sum())
    for _ in range(60000):
        Ap = apply(p) * free
        alpha = rz / (p * Ap).sum()
        x += alpha * p
        r -= alpha * Ap
        if np.sqrt((r * r).sum()) < 1e-9 * nb:
            break
        z = r / deg * free
        rz2 = (r * z).sum()
        p = z + (rz2 / rz) * p
        rz = rz2
    V = V + x
    I1 = apply(V)[term_a].sum()        # amps for 1 volt
    nbin = 200
    Ls = np.zeros((2, nbin))
    cxs, cys, cnt = np.zeros(nbin), np.zeros(nbin), np.zeros(nbin)
    for k in range(2):
        v, c = V[k], cu[k] & ~fixed[k]
        gx, gy = np.zeros_like(v), np.zeros_like(v)
        m = cu[k][:, 1:] & cu[k][:, :-1]
        dx = np.where(m, v[:, 1:] - v[:, :-1], 0) / GRID
        gx[:, 1:] += dx / 2
        gx[:, :-1] += dx / 2
        m = cu[k][1:, :] & cu[k][:-1, :]
        dy = np.where(m, v[1:, :] - v[:-1, :], 0) / GRID
        gy[1:, :] += dy / 2
        gy[:-1, :] += dy / 2
        idx = np.clip((v * nbin).astype(int), 0, nbin - 1)
        np.add.at(Ls[k], idx[c], np.hypot(gx, gy)[c] * GRID * GRID * nbin)   # length of the level set in the bin, mm
        yy, xx = np.nonzero(c)
        np.add.at(cxs, idx[c], (xx + 0.5) * GRID + x0 - X0)
        np.add.at(cys, idx[c], (yy + 0.5) * GRID + y0 - Y0)
        np.add.at(cnt, idx[c], 1)
    tot = Ls.sum(0)
    # a level set is measured over a band of 3 bins (the cells of one bin alone are too few near the terminals)
    k3 = np.ones(3)
    Ls3 = np.stack([np.convolve(Ls[k], k3, mode="same") / 3 for k in range(2)])
    tot3 = Ls3.sum(0)
    sel = np.arange(int(END_SKIP * nbin), int((1 - END_SKIP) * nbin))
    sel = sel[tot[sel] > 0]
    j = sel[np.argmin(tot3[sel])]
    return (1e3 / I1, (Ls3[0, j], Ls3[1, j]), (cxs[j] / max(cnt[j], 1), cys[j] / max(cnt[j], 1)), (j + 0.5) / nbin)


def _disc(cu, cx, cy, r, x0, y0):
    iy0, ix0 = int((cy - y0) / GRID), int((cx - x0) / GRID)
    n = int(r / GRID) + 1
    return [(iy, ix) for iy in range(iy0 - n, iy0 + n + 1) for ix in range(ix0 - n, ix0 + n + 1)
            if 0 <= iy < cu.shape[1] and 0 <= ix < cu.shape[2]
            and ((ix + 0.5) * GRID + x0 - cx) ** 2 + ((iy + 0.5) * GRID + y0 - cy) ** 2 <= r * r and cu[0, iy, ix] and cu[1, iy, ix]]


def dtemp(current, width_mm):
    a = width_mm / 0.0254 * COPPER_MIL
    return (current / (0.048 * a ** 0.725)) ** (1 / 0.44)


def silk_report(board):
    clr, edge_clr = pcbnew.FromMM(0.15), pcbnew.FromMM(0.3)
    silk, pads = [], []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS:
                silk.append((ref, f"{ref} drawing", g.GetEffectiveShape(pcbnew.F_SilkS)))
        for f in fp.GetFields():
            if f.IsVisible() and f.GetLayer() == pcbnew.F_SilkS:
                silk.append((ref, f"{ref} text {f.GetText()!r}", f.GetEffectiveShape(pcbnew.F_SilkS)))
        for p in fp.Pads():
            if p.IsOnLayer(pcbnew.F_Mask):
                pads.append((ref, p.GetEffectiveShape(pcbnew.F_Mask)))
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            silk.append(("board", "board drawing", d.GetEffectiveShape(pcbnew.F_SilkS)))
    inner = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(inner)
    inner.Deflate(edge_clr, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.01))
    own, cross = {}, []
    for i, (oa, da, sa) in enumerate(silk):
        for ob, db, sb in silk[i + 1:]:
            if oa != ob and sa.Collide(sb, 0):
                cross.append(f"silk on silk: {da} / {db}")
        for ob, sb in pads:
            if sa.Collide(sb, clr):
                if oa == ob:
                    own[oa] = own.get(oa, 0) + 1
                else:
                    cross.append(f"silk near a pad: {da} / pad of {ob}")
        bb = sa.BBox()
        corners = [(bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetLeft(), bb.GetBottom()),
                   (bb.GetRight(), bb.GetBottom())]
        if not all(inner.Contains(pcbnew.VECTOR2I(int(x), int(y))) for x, y in corners):
            cross.append(f"silk within 0.3 mm of the edge (or off the board): {da}")
    print(f"silkscreen: {sum(own.values())} places where a footprint's own silk is within 0.15 mm of its own pads "
          f"(drawn so in the footprint): " + ", ".join(f"{k} {v}" for k, v in sorted(own.items())))
    print(f"silkscreen: {len(cross)} other findings" + (":" if cross else ""))
    for c in cross:
        print("  " + c)


def main():
    board = pcbnew.LoadBoard(BOARD_FILE)
    failed = []
    print(f"narrowest section of each power net, {COPPER_OZ:g} oz copper, found from the potential field (equipotential "
          f"lines, both layers); IPC-2221 external layers:")
    for netname in TERMINALS:
        res, (wf, wb), (px, py), at = narrowest_section(board, netname)
        w = wf + wb
        rises = []
        for i in CURRENTS:
            parts = [(ww, i * ww / w) for ww in (wf, wb) if ww > 0.05]
            rises.append(max(dtemp(ii, ww) for ww, ii in parts) if parts else float("nan"))
        ok = w >= LIMIT_MM[netname]
        if not ok:
            failed.append(netname)
        print(f"  {netname:13s} narrowest {w:5.2f} mm (top {wf:4.2f} + bottom {wb:4.2f}) near ({px:4.1f}, {py:4.1f}) "
              f"at {at:.2f} of the drop; limit {LIMIT_MM[netname]:g} mm: {'ok' if ok else 'TOO NARROW'};"
              f" copper resistance {res:.2f} mohm; rise {rises[0]:5.1f} C at {CURRENTS[0]:g} A, {rises[1]:6.1f} C at {CURRENTS[1]:g} A")
    print("vertical cuts (old figure, straight lines only; misses diagonal necks):")
    for netname, (d, a, b, (lo, hi)) in PATHS.items():
        cu = {lay: net_copper(board, netname, lay) for lay in (pcbnew.F_Cu, pcbnew.B_Cu)}
        best = None
        n = int(round((b - a) / 0.05))
        for i in range(n + 1):
            at = a + (b - a) * i / n
            wf = cut_width(cu[pcbnew.F_Cu], d, at, lo, hi)
            wb = cut_width(cu[pcbnew.B_Cu], d, at, lo, hi)
            if best is None or wf + wb < best[1] + best[2]:
                best = (at, wf, wb)
        at, wf, wb = best
        lim = LIMIT_CUT_MM.get(netname)
        ok = lim is None or wf + wb >= lim
        if not ok:
            failed.append(netname)
        print(f"  {netname:13s} at {d} = {at:5.2f} mm: top {wf:5.2f} + bottom {wb:5.2f} = {wf + wb:5.2f} mm"
              + ("" if lim is None else f"; limit {lim:g} mm: {'ok' if ok else 'TOO NARROW'}"))
    via_report(board)
    silk_report(board)
    if failed:
        print("FAIL: narrower than the limit: " + ", ".join(failed))
        sys.exit(1)


def via_report(board):
    """Every via against PCBWay's figures: hole at least 0.20 mm (0.30 preferred), annular ring at least 0.25 mm (this board's 2 oz rule;
    PCBWay's own ring figure is 0.15 mm). Prints the sizes in use and the ones below; exits 1 if any is below."""
    low, sizes = [], {}
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            dia, drill = pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)), pcbnew.ToMM(t.GetDrill())
            ring = (dia - drill) / 2
            sizes[(round(dia, 2), round(drill, 2))] = sizes.get((round(dia, 2), round(drill, 2)), 0) + 1
            if ring < 0.25 - 1e-6 or drill < 0.2 - 1e-6:
                low.append(f"({pcbnew.ToMM(t.GetPosition().x) - X0:.2f}, {pcbnew.ToMM(t.GetPosition().y) - Y0:.2f}) {dia:.2f}/{drill:.2f} ring {ring:.3f}")
    print("via sizes (pad / hole): " + ", ".join(f"{d:.2f}/{h:.2f} x {n}" for (d, h), n in sorted(sizes.items())))
    print(f"vias below PCBWay's drill 0.20 mm or this board's ring 0.25 mm: {len(low)}" + (": " + "; ".join(low) if low else ""))
    if low:
        sys.exit(1)


if __name__ == "__main__":
    main()

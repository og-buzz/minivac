#!/usr/bin/env python3
"""Checks of the pack board that KiCad's DRC does not make: the narrowest copper section of each power net with
an IPC-2221 temperature-rise estimate, and the silkscreen findings sorted by cause.

Reads layouts/default/default.kicad_pcb (after layout_pack.py has filled the zones). For each power net it cuts
the copper (zone fills, tracks, pads of that net) with straight lines across the current's way, every 0.05 mm
along the stretch given in PATHS, and reports the cut with the least copper (width per layer) and the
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

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")
X0, Y0 = 100.0, 100.0
COPPER_MIL = 1.378            # 1 oz
CURRENTS = (5.0, 20.0)

# net -> (direction of the cuts, from, to, cross range); "x": vertical cut lines at x = from..to, spanning y in
# the cross range; "y": horizontal cut lines. Coordinates in mm from the outline's corner. Each range runs
# between the pads at the two ends of the stretch, so the pads themselves are not counted as a neck.
PATHS = {
    "PACK+": ("x", 3.75, 35.35, (0.0, 22.3)),         # B+ pad -> holder clip A (XF1 pads 1 and 4)
    "OUT+": ("x", 45.65, 52.75, (0.0, 22.3)),         # holder clip B (XF1 pads 2 and 3) -> OUT+ pad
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
    print("narrowest section of each power net (1 oz copper; IPC-2221 external layers):")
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
        rises = []
        for i in CURRENTS:
            parts = [(w, i * w / (wf + wb)) for w in (wf, wb) if w > 0]
            rises.append(max(dtemp(ii, w) for w, ii in parts))
        where = f"{d} = {at:.2f} mm"
        print(f"  {netname:13s} at {where:13s}: top {wf:5.2f} mm + bottom {wb:5.2f} mm = {wf + wb:5.2f} mm;"
              f"  rise {rises[0]:5.1f} C at {CURRENTS[0]:g} A, {rises[1]:6.1f} C at {CURRENTS[1]:g} A")
    silk_report(board)


if __name__ == "__main__":
    main()

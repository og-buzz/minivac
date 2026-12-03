#!/usr/bin/env python3
"""Draw plan views of both levels from layout.py: out/plan.svg. X forward is to the right, Y left is up."""
import os
from math import cos, sin, radians, sqrt, acos, degrees
from layout import *

S = 3.0          # px per mm
W = 2 * (R_OUT + 14)
def P(x, y, ox): return (ox + (x + R_OUT + 14) * S, (R_OUT + 22 - y) * S)
out = []
def circle(cx, cy, r, ox, **k): x, y = P(cx, cy, ox); out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*S:.1f}" {attrs(k)}/>')
def rect(x0, x1, y0, y1, ox, **k):
    a = P(x0, y1, ox); out.append(f'<rect x="{a[0]:.1f}" y="{a[1]:.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}" {attrs(k)}/>')
def poly(pts, ox, **k): out.append('<polyline points="' + " ".join("%.1f,%.1f" % P(x, y, ox) for x, y in pts) + f'" {attrs(k)}/>')
def text(x, y, s, ox, size=11, anchor="middle", **k):
    a = P(x, y, ox); out.append(f'<text x="{a[0]:.1f}" y="{a[1]:.1f}" font-size="{size}" text-anchor="{anchor}" font-family="sans-serif" {attrs(k)}>{s}</text>')
def attrs(k):
    d = dict(fill="none", stroke="#222", **{"stroke-width": "1.2"}); d.update({a.replace("_", "-"): v for a, v in k.items()})
    return " ".join(f'{a}="{v}"' for a, v in d.items())
def arc(r, a0, a1, c=(0, 0), n=60): return [pol(r, a0 + (a1 - a0) * i / n, c) for i in range(n + 1)]
def clipped(x0, x1, y0, y1, rmax, n=24):
    """Outline of the box x0..x1, y0..y1 with its +X edge trimmed to the circle of radius rmax."""
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    xf = lambda y: min(x1, sqrt(rmax ** 2 - y * y))
    return [(x0, y0)] + [(xf(y), y) for y in ys] + [(x0, y1), (x0, y0)]

def stepped(r_big, r_small, n=90):
    """Closed outline: radius r_big where X <= BUMP_ZONE_X, r_small where X >= BUMP_ZONE_X, joined by a short step."""
    ab, asm = degrees(acos(BUMP_ZONE_X / r_big)), degrees(acos(BUMP_ZONE_X / r_small))
    return arc(r_big, ab, 360 - ab, n=n) + arc(r_small, -asm, asm, n=40) + [pol(r_big, ab)]

OX2 = W * S
# ---------------- level 1
o = 0
text(0, R_OUT + 12, "Level 1 (wheels, brush roll, cyclone, tank): cut at axle height", o, 13, fill="#222", stroke="none")
poly(stepped(R_OUT, R_FR_OUT), o, stroke="#888")      # floor rim: R_OUT behind X 27.2, R_FR_OUT (recessed) ahead of it
# tank
tk = [(TANK_X1, chord_y(R_OUT, TANK_X1))] + arc(R_OUT, 180 - 71.6, 180 + 71.6)[1:-1] + [(TANK_X1, -chord_y(R_OUT, TANK_X1)),
      (TANK_X1, -TANK_NOTCH_Y), (TANK_NOTCH_X, -TANK_NOTCH_Y), (TANK_NOTCH_X, TANK_NOTCH_Y), (TANK_X1, TANK_NOTCH_Y), (TANK_X1, chord_y(R_OUT, TANK_X1))]
poly(tk, o, fill="#cfe8f7", stroke="#3b82b0")
text(-62, 0, "water", o, fill="#1f5f8a", stroke="none"); text(-62, -11, "tank", o, fill="#1f5f8a", stroke="none")
circle(GLIDE_R[0], GLIDE_R[1], GLIDE_D / 2, o, fill="#fff", stroke="#555")
text(GLIDE_R[0], 8, "rear glide", o, 8, fill="#555", stroke="none", anchor="middle")
# front wall and bumper, with the bumper's two hooks (neck through the wall, hook behind it)
a_fr = degrees(acos(BOX_X / R_FR_OUT)); a_bp = degrees(acos(BUMP_X0 / R_OUT))   # front wall kept at X >= 26, band at X >= BUMP_X0
poly(arc(R_FR_OUT, -a_fr, a_fr), o, stroke="#555"); poly(arc(R_OUT, -a_bp, a_bp), o, stroke="#b45309", stroke_width="2.5")
poly(arc(R_IN, -a_bp, a_bp), o, stroke="#b45309", stroke_width="1")
for ang in BUMP_LIP_A:     # three lips on the band's top edge (tinted), and their notches in the front wall (dashed)
    l0, l1 = arc_span(BUMP_LIP_W, R_IN, ang); n0, n1 = arc_span(NOTCH_W, R_FR_IN, ang)
    poly(arc(R_IN, l0, l1, n=8) + arc(BUMP_LIP_R0, l1, l0, n=8) + [pol(R_IN, l0)], o, fill="#e0a050", stroke="#b45309")
    poly(arc(R_FR_OUT, n0, n1, n=8) + arc(R_FR_IN, n1, n0, n=8) + [pol(R_FR_OUT, n0)], o, stroke="#555", stroke_dasharray="2,1.5", stroke_width="1")
text(pol(R_OUT, 48)[0] + 3, pol(R_OUT, 48)[1] + 3, "lips + notches (3)", o, 7, anchor="start", fill="#b45309", stroke="none")
for s in (1, -1):
    poly(bumper_leg(s) + [bumper_leg(s)[0]], o, fill="#e0a050", stroke="#b45309")     # print-only leg under the neck
text(BUMP_LEG[0][0] - 2, BUMP_LEG[0][1] - 1, "leg", o, 7, anchor="end", fill="#b45309", stroke="none")
for s in (1, -1):
    ny = s * BUMP_TAB_Y
    rect(BUMP_HEAD_X0, BUMP_NECK_X1, ny - BUMP_NECK_W / 2, ny + BUMP_NECK_W / 2, o, fill="#f3d9b8", stroke="#b45309")
    ys = [BUMP_HEAD_Y0 + i * (BUMP_TAB_Y - BUMP_NECK_W / 2 - BUMP_HEAD_Y0) / 6 for i in range(7)]
    outer = [(sqrt(BUMP_HOOK_R1 ** 2 - y * y), s * y) for y in ys]
    inner = [(sqrt(BUMP_HOOK_R0 ** 2 - y * y), s * y) for y in reversed(ys)]
    poly(outer + inner + [outer[0]], o, fill="#f3d9b8", stroke="#b45309")
text(80, 58, "bumper hooks", o, 8, anchor="start", fill="#b45309", stroke="none")
text(79, -50, "bumper", o, 10, anchor="start", fill="#b45309", stroke="none")
# corridor walls, bulkhead
for s in (1, -1):
    rect(BULK_X0, CH_X0, min(s * COR_Y0, s * COR_Y1), max(s * COR_Y0, s * COR_Y1), o, fill="#bbb", stroke="none")
    rect(-BOX_X - BOX_T, BOX_X + BOX_T, min(s * COR_Y1, s * 86), max(s * COR_Y1, s * 86), o, stroke="#999", stroke_dasharray="3,2")
    # wheel, motor, encoder allowance
    rect(-25, 25, min(s * WHEEL_Y0, s * WHEEL_Y1), max(s * WHEEL_Y0, s * WHEEL_Y1), o, fill="#444", stroke="none")
    rect(-5, 5, min(s * M_Y0, s * M_Y1), max(s * M_Y0, s * M_Y1), o, fill="#e9a23b", stroke="#8a5a00")
    rect(-N20_TAIL_X, N20_TAIL_X, min(s * M_YT, s * M_Y0), max(s * M_YT, s * M_Y0), o, stroke="#8a5a00", stroke_dasharray="2,2")
    for sx in (1, -1):
        rect(min(sx * BOSS_X0, sx * BOSS_X1), max(sx * BOSS_X0, sx * BOSS_X1), min(s * BOSS_Y0, s * BOSS_Y1), max(s * BOSS_Y0, s * BOSS_Y1), o, fill="#ccc", stroke="#777")
text(0, 62, "N20", o, 9, fill="#5a3a00", stroke="none"); text(0, 88.5, "wheel", o, 9, fill="#222", stroke="none")
text(0, 43, "encoder", o, 8, fill="#8a5a00", stroke="none")
rect(BULK_X0, BULK_X1, -COR_Y1, COR_Y1, o, fill="#bbb", stroke="none")
# cyclone, and the dust cup below it: flange (flat on +X) and the two ears with their magnet pockets
cx = CYC_C[0]
fl = [pol(CUP_FLANGE_R, a, CYC_C) for a in [i * 360 / 120 for i in range(121)]]
fl = [(min(x, CUP_FLANGE_X1), y) for x, y in fl]
poly(fl, o, stroke="#555", stroke_dasharray="4,2")
for s in (1, -1):
    rect(cx - CUP_EAR_X, cx + CUP_EAR_X, min(s * 38.5, s * CUP_EAR_Y), max(s * 38.5, s * CUP_EAR_Y), o, fill="#f3ead7", stroke="#555", stroke_dasharray="4,2")
    circle(cx, s * CUP_MAG_Y, MAG_D / 2, o, stroke="#555")
circle(cx, 0, CYC_RO, o, fill="#f3ead7", stroke="#555", stroke_width="2")
circle(cx, 0, VT_RO, o, stroke="#555")
text(cx, 28, "cyclone", o, fill="#222", stroke="none"); text(cx, -3, "dust cup", o, 10, fill="#555", stroke="none"); text(cx, -13, "below, ears + magnets", o, 8, fill="#555", stroke="none")
# roll chamber block, collector (tapering outline over the roll chamber), roll, roll motor
# nose: raised floor, side walls (under the band), then the chamber block with its end block, out to R_OUT / R_FR_OUT
poly(clipped(CH_XF, R_FR_OUT, CH_Y0 - THIN, CH_Y1 + THIN, R_FR_OUT), o, fill="#f1e6c8", stroke="#a15c00")
poly(clipped(CH_XR, CH_XF, CH_BLOCK_Y0, CH_Y1O, R_FR_OUT), o, fill="#e3f1e0", stroke="#3f7a36")
poly([(CH_XR, CH_Y0O), (CH_XF, CH_Y0O)], o, stroke="#3f7a36", stroke_dasharray="2,2")
text(CH_XR + 1.5, CH_BLOCK_Y0 + 4.2, "end block", o, 6, anchor="start", fill="#3f7a36", stroke="none")
# collector: a strip of constant width, X CH_X0..COL_X1, along the whole chamber, Y CH_Y0..CH_Y1
rect(ROLL_X - ROLL_R, ROLL_X + ROLL_R, ROLL_Y0, ROLL_Y1, o, fill="#7fbf74", stroke="#2d5e27", fill_opacity="0.75")
rect(CH_X0, COL_X1, CH_Y0, CH_Y1, o, fill="#f6c9c9", stroke="#a33", fill_opacity="0.4", stroke_width="1.8")
rect(RM_X0, RM_X1, CH_Y1O, RM_Y1, o, fill="#e9a23b", stroke="#8a5a00")
text(ROLL_X + 4, 8, f"brush roll {ROLL_Y1 - ROLL_Y0:.0f} mm", o, 10, fill="#173d12", stroke="none", transform=f"rotate(-90 {P(ROLL_X + 4, 8, o)[0]:.1f} {P(ROLL_X + 4, 8, o)[1]:.1f})")
text(ROLL_X, 52, "N20", o, 9, fill="#5a3a00", stroke="none")
text(CH_X0 + 4, -32, "collector", o, 8, fill="#7a1f1f", stroke="none", transform=f"rotate(-90 {P(CH_X0 + 4, -32, o)[0]:.1f} {P(CH_X0 + 4, -32, o)[1]:.1f})")
# inlet duct from the collector's end into the ring, flow towards -X
rect(cx, CH_XR, CYC_IN_Y0, CYC_IN_Y1, o, fill="#f6c9c9", stroke="#a33", fill_opacity="0.6")
text((cx + CH_XR) / 2 + 6, -30.3, "duct", o, 8, fill="#7a1f1f", stroke="none")
# debris mouth ahead of the roll: opening between the side walls, with its fins, then the front glide
poly(clipped(MOUTH_X0, R_FR_OUT, CH_Y0, CH_Y1, R_FR_OUT), o, stroke="#a15c00", stroke_dasharray="3,2")
for fy in FIN_Y:
    rect(MOUTH_X0, sqrt(R_FR_OUT ** 2 - fy * fy), fy - THIN / 2, fy + THIN / 2, o, fill="#777", stroke="none")
circle(GLIDE_F[0], GLIDE_F[1], GLIDE_PILLAR_D / 2, o, fill="#ddd", stroke="#555")
circle(GLIDE_F[0], GLIDE_F[1], GLIDE_D / 2, o, stroke="#555", stroke_dasharray="2,2")
text(72, 24, "debris mouth", o, 9, fill="#a15c00", stroke="none"); text(60, -10, "fins", o, 8, fill="#555", stroke="none")
text(GLIDE_F[0] - 1, -10, "front glide", o, 7, fill="#555", stroke="none")
# drop-sensor windows
for p in (pol(CLIFF_R, CLIFF_A), pol(CLIFF_R, -CLIFF_A), CLIFF_C): circle(p[0], p[1], CLIFF_D / 2, o, stroke="#06c")
text(70, -28, "drop sensors", o, 7, fill="#06c", stroke="none")
# ---------------- level 2
o = OX2
text(0, R_OUT + 12, "Level 2 (fan, battery, electronics): cut above the deck", o, 13, fill="#222", stroke="none")
poly(stepped(R_OUT, R_UP, 120), o, stroke="#555", stroke_width="2")      # deck / Top outline: R_OUT behind X 27.2, R_UP ahead
poly(scroll_pts(120), o, stroke="#a33", stroke_width="2")
circle(FAN_C[0], 0, IMP_R, o, fill="#f6c9c9", stroke="#a33"); circle(FAN_C[0], 0, 14, o, fill="#e9a23b", stroke="#8a5a00")
text(FAN_C[0], -22, "fan", o, fill="#7a1f1f", stroke="none")
# exit channel: inner wall straight at Y = SCROLL_R0, outer wall straight then widening (diffuser) out to the wall
xe = -chord_y(R_UP_IN, 40)
xs = [FAN_C[0] + (xe - FAN_C[0]) * i / 20 for i in range(21)]
ch = [(x, exit_outer_y(x)) for x in xs] + [(xe, SCROLL_R0), (FAN_C[0], SCROLL_R0)]
poly(ch + [ch[0]], o, fill="#f6c9c9", stroke="#a33", fill_opacity="0.6")
text(-50, 39, "exhaust (widens)", o, 8, fill="#7a1f1f", stroke="none")
for (x0, x1, y0, y1), nm in zip(tray_rects(), "ABC"):
    rect(x0, x1, y0, y1, o, fill="#d9d2f0", stroke="#5b4a9e")
    if nm == "C":
        text((x0 + x1) / 2, (y0 + y1) / 2 - 3, "18650 C", o, 9, fill="#2f2466", stroke="none", transform=f"rotate(-90 {P((x0 + x1) / 2, (y0 + y1) / 2 - 3, o)[0]:.1f} {P((x0 + x1) / 2, (y0 + y1) / 2 - 3, o)[1]:.1f})")
    else:
        text((x0 + x1) / 2, (y0 + y1) / 2 - 3, "18650 " + nm, o, 9, fill="#2f2466", stroke="none")
for p in lid_bosses(): circle(p[0], p[1], LID_BOSS_D / 2, o, fill="#ccc", stroke="#777")
for p in PCB_BOSS: circle(p[0], p[1], INSERT_BOSS_D / 2, o, fill="#e8f0d8", stroke="#6a7a3a")
text(58, 4, "electronics", o, fill="#222", stroke="none"); text(58, -8, "bay", o, fill="#222", stroke="none")
text(56, 40.5, "board bosses", o, 7, fill="#4a5a20", stroke="none")
text(0, 51.5, "lid bosses (8)", o, 7, fill="#555", stroke="none")
rect(76.5, 83, -4, 4, o, fill="#9ad", stroke="#246"); text(80, -9, "camera", o, 9, fill="#246", stroke="none")
h = (2 * R_OUT + 44) * S
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*W*S:.0f}" height="{h:.0f}" viewBox="0 0 {2*W*S:.0f} {h:.0f}">'
       f'<rect width="100%" height="100%" fill="#fff"/>' + "".join(out) +
       f'<text x="{W*S:.0f}" y="{h-10:.0f}" font-size="12" text-anchor="middle" font-family="sans-serif" fill="#444">'
       f'minivac v{VERSION} layout, dia {2*R_OUT:.0f} x {Z_TOP:.0f} mm. Front is to the right. Drawn from cad/layout.py.</text></svg>')
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "plan.svg"), "w").write(svg)
print("wrote out/plan.svg")
import shutil, subprocess
if shutil.which("inkscape"):
    d = os.path.dirname(os.path.abspath(__file__))
    subprocess.run(["inkscape", os.path.join(d, "out", "plan.svg"), "--export-type=png", "--export-filename=" + os.path.join(d, "out", "plan.png")],
                   check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("wrote out/plan.png")
else:
    print("inkscape not installed: out/plan.png not made")

#!/usr/bin/env python3
"""Writes parts/Seeed_XIAO_ESP32S3_Sense/XIAO-ESP32-S3-Sense-SMD.kicad_mod.
Pad geometry copied from Seeed's official footprint XIAO-ESP32-S3-SMD (New_XIAO_Series_Footprints.zip,
datasheet section 7.4, Table 7-4); courtyard, silk, fab and keep-out drawing are drawn here."""
import sys, uuid
out = sys.argv[1]   # usage: python3 gen_xiao_fp.py parts/XIAO-ESP32-S3-Sense-SMD.kicad_mod
U = lambda: str(uuid.uuid4())
L = []
def a(s): L.append(s)

# ---- pads (x, y in mm, footprint origin = Seeed's, +y downwards, USB edge at y = -21.037) ----
pads = []
ys = [-18.12 + 2.54 * i for i in range(7)]          # pads 1..7 and 14..8: pitch 2.54 (Table 7-3)
for i, y in enumerate(ys):
    pads.append((str(1 + i), 'roundrect', 0.835, round(y, 3), 2.75, 2.0))            # left column, D0..D6
    pads.append((str(14 - i), 'roundrect', 17.0, round(y, 3), 2.75, 2.0))            # right column, VBUS(14) at top .. D7(8) at bottom
tp = {15: (7.62, -19.132), 16: (10.16, -19.132), 17: (7.62, -16.592), 18: (10.16, -16.592),
      19: (7.62, -14.052), 20: (10.16, -14.052), 21: (7.62, -11.512), 22: (10.16, -11.512)}
for n, (x, y) in tp.items():
    pads.append((str(n), 'circle', x, y, 1.7, 1.7))                                   # bottom test pads, D 1.70 (Table 7-4)
pads.append(('23', 'roundrect', 4.445, -10.882, 2.5, 1.1))                            # BAT+ (Table 7-4: 2.50 x 1.10; position Table 7-9)
pads.append(('24', 'roundrect', 4.445, -12.787, 2.5, 1.1))                            # BAT-
pads.append(('25', 'roundrect', 10.01, -8.5, 2.75, 2.5))                              # thermal pad (Table 7-4: 2.75 x 2.50)
pads.sort(key=lambda p: int(p[0]))

TOP, BOT, LEFT, RIGHT = -21.037, -0.082, 0.0, 17.78                                 # module outline (Seeed silk / fab lines)
UFL = (4.039, TOP + 19.406)                                                          # U.FL origin, Table 7-7

a('(footprint "XIAO-ESP32-S3-Sense-SMD"')
a('\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "9.0")\n\t(layer "F.Cu")')
a('\t(descr "Seeed Studio XIAO ESP32S3 Sense, castellated edge pads soldered flat. Pads and bottom lands from Seeed XIAO-ESP32-S3-SMD (datasheet 7.4); USB-C end at the top (y = -21.04), U.FL antenna connector at the bottom end.")')
a('\t(tags "XIAO ESP32S3 Seeed castellated module")')
def prop(name, text, at, layer, hide=False, size=1.0):
    h = '\n\t\t(hide yes)' if hide else ''
    a(f'\t(property "{name}" "{text}"\n\t\t(at {at[0]} {at[1]} 0)\n\t\t(layer "{layer}"){h}\n\t\t(uuid "{U()}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {size} {size})\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)')
prop("Reference", "REF**", (8.89, -23.6), "F.SilkS")
prop("Value", "XIAO-ESP32-S3-Sense-SMD", (8.89, 1.5), "F.Fab")
prop("Datasheet", "", (0, 0), "F.Fab", hide=True, size=1.27)
prop("Description", "", (0, 0), "F.Fab", hide=True, size=1.27)
a('\t(attr smd)')

def line(x1, y1, x2, y2, layer, w):
    a(f'\t(fp_line\n\t\t(start {x1} {y1})\n\t\t(end {x2} {y2})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t\t(uuid "{U()}")\n\t)')
def rect(x1, y1, x2, y2, layer, w, fill='no'):
    a(f'\t(fp_rect\n\t\t(start {x1} {y1})\n\t\t(end {x2} {y2})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill {fill})\n\t\t(layer "{layer}")\n\t\t(uuid "{U()}")\n\t)')
def circle(cx, cy, r, layer, w, fill='no'):
    a(f'\t(fp_circle\n\t\t(center {cx} {cy})\n\t\t(end {cx + r} {cy})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill {fill})\n\t\t(layer "{layer}")\n\t\t(uuid "{U()}")\n\t)')
def text(t, x, y, layer, size=1.0, rot=0):
    a(f'\t(fp_text user "{t}"\n\t\t(at {x} {y} {rot})\n\t\t(layer "{layer}")\n\t\t(uuid "{U()}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {size} {size})\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)')

# silk: outline only where no pad copper lies (pad columns end at x = 2.21 and 15.625), pin 1 mark, USB end
line(2.6, TOP, 15.2, TOP, "F.SilkS", 0.12)
line(2.6, BOT, 15.2, BOT, "F.SilkS", 0.12)
line(-1.0, -19.9, -1.0, -20.9, "F.SilkS", 0.12)          # pin 1 marker (bar left of pad 1)
text("USB", 8.89, -22.2, "F.SilkS", 0.8)
text("ANT", 8.89, 1.0, "F.SilkS", 0.8)
# fab: module outline
rect(LEFT, TOP, RIGHT, BOT, "F.Fab", 0.1)
circle(UFL[0], UFL[1], 0.9, "F.Fab", 0.1)                # U.FL connector position (Table 7-7: X 4.039, Y 19.406 from the outline's top-left)
text("U.FL", UFL[0] + 3.2, UFL[1], "F.Fab", 0.6)
# courtyard: pad extents (-0.54 .. 18.375) + 0.25, USB-C shell protrudes 1.80 above the edge (Table 7-5)
rect(-0.79, TOP - 1.80 - 0.25, 18.63, BOT + 0.25, "F.CrtYd", 0.05)
# keep-out notes on the user drawing layer
circle(UFL[0], UFL[1], 5.0, "Dwgs.User", 0.1)             # cable bending clearance R_CABLE = 5.0 mm (Table 7-7)
text("ANTENNA END: keep U.FL + 5 mm cable bend clear;", 8.89, 3.2, "Dwgs.User", 0.7)
text("FPC antenna 37.4 x 17.5 mm off-board, away from metal", 8.89, 4.4, "Dwgs.User", 0.7)
text("BOTTOM LANDS 15-25: BAT+/BAT-, test, thermal pad", 8.89, -24.9, "Dwgs.User", 0.7)

for n, shape, x, y, w, h in pads:
    if shape == 'circle':
        a(f'\t(pad "{n}" smd circle\n\t\t(at {x} {y})\n\t\t(size {w} {h})\n\t\t(layers "F.Cu" "F.Mask" "F.Paste")\n\t\t(uuid "{U()}")\n\t)')
    else:
        extra = '\n\t\t(solder_mask_margin 0.0508)' if int(n) <= 14 else ''
        a(f'\t(pad "{n}" smd roundrect\n\t\t(at {x} {y})\n\t\t(size {w} {h})\n\t\t(layers "F.Cu" "F.Mask" "F.Paste")\n\t\t(roundrect_rratio 0.25){extra}\n\t\t(uuid "{U()}")\n\t)')
a('\t(embedded_fonts no)\n)')
open(out, 'w').write('\n'.join(L) + '\n')
print("wrote", out, len(pads), "pads")

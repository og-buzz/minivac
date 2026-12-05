# pcb/pack: the pack board

One of three boards of the robot vacuum (see `../board/SPEC.md`, "Three boards"). It sits at the three 18650 cells round the fan and holds the
battery protector, so the pack is protected by itself, lead included. It is written in atopile 0.15.9 and built into KiCad 9.
48 footprints, 29 nets: the protector block (`protector.ato`, TI BQ7791501, two CSD17581Q5A, 4 mohm sense resistor, cell filters, balancing),
a holder (XF1) for a 15 A mini blade fuse in the positive output, eight solder pads and six test pads, and two M3 holes. No microcontroller, no thermistor connector:
the protector's own NTC thermistor (R16, 0603) is on the board next to the MOSFET Q2 (see "Thermistor and temperature cut-off"). The main board's separate charger thermistor on the middle cell is not on this board.
The board is laid out and routed (2026-12-03; review fixes and 2 oz copper 2026-12-05): every part placed, all copper drawn by `layout_pack.py`, DRC clean, manufacturing files in `fab/`.

Pictures: `layout_top.png` (top copper, top silkscreen, outline), `layout_bottom.png` (bottom copper, seen from the top, not mirrored),
`layout_3d.png` (KiCad's 3D view of the bare board: the part models are not in the repository). The grey lines in the two flat pictures
(layer User.Drawings, not made) are the fuse holder's real body and the space the fuse needs in front of it (see "The fuse holder on the board").

## The board

- **Size:** 56.5 x 22.3 mm, 1 mm corner radius (1259 mm2), a plain rectangle. The robot's body has no place for it yet; the size is what the parts and the
  copper need, long and narrow to sit between the cells. Numbers in `outline_rect.py` (`W`, `H`, `HOLES`); `layout_pack.py` checks them.
  The 46 x 24 mm rectangle before was too small once the fuse holder came in.
- **Stack:** 2 layers, FR-4 1.6 mm, **2 oz outer copper (70 um)** on both sides; see "Current". All surface-mount parts on the top side.
  Through-hole: the eight wire pads and the fuse holder.
- **Holes:** h1 and h2, M3 (3.2 mm, not plated), at 4.2 / 11.0 mm and 52.95 / 11.0 mm from the top-left corner, between the two power wires of each end.
  No copper within 3.2 mm of a hole centre (rule areas), so a screw head up to 6.4 mm does not touch copper.
- **Where things are** (left to right; "top edge" is the edge with the sense pads):
  left end: `B+` (top corner) and `B-` (bottom corner), test pads `P+` and `P-`, hole h1 between them;
  along the top edge, left part: `S-`, `C1`, `C2`, `S+` in that order from the left (pads 1.35 mm from the edge), each with its 100 ohm input resistor right below it;
  middle: the cell-input capacitors, U1 (BQ7791501), its supply and configuration parts; below them the current path
  sense resistor R14, MOSFET Q2 (DSG), MOSFET Q1 (CHG) along the bottom edge, gate parts between U1 and the MOSFETs, gate test pads `GD` (left) and `GC` (right);
  right part: the fuse holder XF1 against the top edge, the fuse's space in front of it down to the bottom edge;
  right end: `OUT+` (top corner) and `OUT-` (bottom corner), test pads `O+` and `O-`, hole h2 between them.
- **Test pads** (1.5 mm square, top side, labelled): `P+` = `PACK+`, `P-` = `PACK-`, `O+` = `OUT+`, `O-` = `OUT-`, `GD` = `PROT_DSG_G` (Q2 gate),
  `GC` = `PROT_CHG_G` (Q1 gate). None is under the holder or the fuse; all can be reached with a probe.
- **Copper:** power by zones on both layers (see "Current"); signals 0.25 mm, supply, gate and sense lines 0.3 mm; vias 0.6 / 0.3 mm, stitching vias 0.8 / 0.4 mm,
  all tented (2 oz: signal vias 0.75 / 0.2 mm, power vias 0.85 / 0.3 mm, see "Design rules"). Through-hole power pads connect to the zones by thermal spokes (1.2 mm wide, 1.6 mm on the `PACK+` zones, 0.5 mm gap) because they are soldered by hand.
- **Labels on the silkscreen:** the eight wire-pad names, the six test-pad names, U1 and XF1. The other references are hidden (no room); the placement table
  in `layout_pack.py` and `netlist.md` give every part's place and nets.

## The fuse holder on the board

**Which side the fuse enters (settled from Keystone's drawing and photo, catalog M65 page 42, Cat. No. 3549-2; not yet seen on a real holder):** the fuse does NOT
slide in from an end of the 17.8 mm long body. It enters through one of the two LONG faces, the one above the wide legs (pads 1 and 2), along the clips,
at right angles to the body's long side; its blades go into the two clips and its plastic body stays outside that face. Read from the drawing:
- the view that shows the two clips 7.5 mm apart is a long (17.8 mm) face: it is drawn as wide as the 17.8 mm view, and much wider than the 10.0 mm view;
- in that view the clips' curled mouths are drawn as visible and the legs are the wide ones (1.8 mm, 2 places); the opposite long face (the view
  dimensioned 17.8 mm) shows the narrow legs (1.0 mm, 2 places) and no mouths;
- the 10.0 mm view (the end) shows one leg at each face, 10.3 mm apart: each clip runs across the 10.0 mm depth, with a leg at each long face;
- the photo shows the clip mouths in openings on the long face, the wide legs straight below them and the narrow legs behind.
So: 17.8 mm along the line of the two clips, 10.0 mm along each clip. The clip-to-leg pairing the netlist uses is the same either way (pads 1 and 4 one clip,
pads 2 and 3 the other), and the hole pattern of the footprint is right.

**The footprint's outline (corrected on 2026-12-03):** the silk, fabrication and courtyard outline of
`parts/Keystone_3549_2/Keystone_3549-2_Mini_Blade_Horizontal_THM.kicad_mod` was turned 90 degrees against the real body; it is now 17.8 mm along the clips (x) by 10.0 mm
across them (y), centred on the origin (the centring is UNVERIFIED), the silk 0.15 mm wide and broken round the four pads, the courtyard 0.25 mm outside the body in y and 0.05 mm in x
(0.25 mm would touch the courtyard of hole H2). The outline coincides with the rectangle drawn on User.Drawings.

**Placement:** the holder lies along the board with its wide-leg face toward the bottom edge. Clip A (pads 1 and 4, `PACK+`) is on the left, toward B+;
clip B (pads 2 and 3, `OUT+`) on the right, toward OUT+. Both legs of each clip are joined by copper on both layers, as the netlist has it.
In front of the wide-leg face the board is kept free of parts for 12.9 mm across (the 10.9 mm fuse plus 1 mm each side) and 10.7 mm deep to the bottom edge;
only copper (the `OUT-` zone) and solder mask are under the fuse. A mini fuse is 16.3 mm long with 7.5 mm blades, so about 8.8 mm of its body stays outside
the holder (UNVERIFIED: how far the blades go in, and whether the fuse body clears the board surface; it lies flat a little above the board). The fuse is pushed
in over the bottom edge and pulled out the same way; nothing else is in its way.

## How it joins the cells and the main board

| Pad (silk) | Net | Wire | Goes to |
|---|---|---|---|
| `B+` | `PACK+` | 18 AWG | top of the cell stack (the + tab of the top cell) |
| `B-` | `PACK-` | 18 AWG | bottom of the cell stack (the - tab of the bottom cell) |
| `S+` | `PACK+_SNS` | thin | its own wire from the + tab of the top cell (no load current) |
| `C2` | `CELL2` | thin | junction of the top and middle cells |
| `C1` | `CELL1` | thin | junction of the middle and bottom cells |
| `S-` | `PACK-_SNS` | thin | its own wire from the - tab of the bottom cell (no load current) |
| `OUT+` | `OUT+` (`PACK+` after the fuse) | 18 AWG | lead to the main board, ends in an XT30 (the XT30 is on the lead) |
| `OUT-` | `OUT-` (the protector's switched negative = the main board's `GND`) | 18 AWG | same lead |

Sense order is that of a three-cell balance lead, lowest first: `S-`, `C1`, `C2`, `S+`. Check the polarity of the lead's XT30 with a meter before plugging in.

**Order of connecting the cell leads: `S-`, `B-`, `C1`, `C2`, `S+`, then `B+` last.** `S+` goes on no later than `B+`. Why: the protector IC takes its supply from `PACK+` (through R17, which `B+` feeds)
and enters its customer test mode, with shortened fault delays, if its supply rises more than 8.5 V above the top sense input (`VC5`, fed by `S+`; datasheet 8.5, `VCTM`, and 9.4.1.6); a late `S+` would let that happen.
Take the leads off in the reverse order.

**Fitting:** put an insulating barrier (polyimide film or fish paper) between the board and the cells: the underside of the board has copper under solder mask only, and the cells' cases and tabs are live.
Trim the fuse holder's legs flush with the underside of the board after soldering, so that they stand clear of the barrier and the cells.
Test pads: `PACK+`, `PACK-`, `OUT+`, `OUT-`, and the two MOSFET gates (`PROT_DSG_G`, `PROT_CHG_G`).

Current path. Positive line: `B+` pad, `PACK+`, holder XF1 with the blade fuse (F1 in the text below), `OUT+` pad (nothing else). Negative line: `OUT-` pad, CHG MOSFET Q1, DSG MOSFET Q2,
4 mohm sense resistor R14, `PACK-`, `B-` pad. The protector's own supply (RVDD, RHIB) hangs on `PACK+` before the fuse.

## The pack fuse: a mini blade fuse in a Keystone 3549-2 holder (changed 2026-12-03)

Until 2026-12-03 this was a soldered Littelfuse 0451015.MRL (NANO2 451 series, 15 A, very fast acting, 65 V, LCSC C44480). It is now a holder that a person can
pull the fuse out of and push a new one into without a soldering iron.

**What to buy as the replacement fuse: a 15 A "mini" (ATM / MINI / APM) automotive blade fuse, 32 V, blue, 10.9 x 3.8 mm body, 16.3 mm over the blades**
(the standard size sold in every car-parts shop; Littelfuse MINI 0297015.WXNV, LCSC C151095, is the one the figures below are from; Bussmann ATM-15 is the same size and rating).
Not the "low-profile mini" (APS) and not the "standard" (ATO/ATC) size: the holder takes only the mini blade.

**Holder:** Keystone Electronics 3549-2 (LCSC C3206081), a through-hole holder for one mini blade fuse with HORIZONTAL entry (the fuse lies flat, parallel to the board, and enters through a long face):
body 17.8 x 10.0 mm, **5.8 mm high** (so the board plus fuse stand about 5.8 mm tall; UNVERIFIED that the 3.8 mm thick fuse stays below the body's top edge), UL current rating
20 A at 500 V AC, contacts brass with tin plate, insulator nylon 6/6, -50 to +145 C. Source: Keystone Electronics catalog M65, page 42, "Mini automotive fuse clips and holders",
Cat. No. 3549-2 (the page the LCSC datasheet link serves). It is the lowest holder found (the vertical-entry mini holders, Keystone 3568 and 3588, put the 16.3 mm fuse
upright: about 7.4 mm of holder plus the fuse's body, over 16 mm in all). Keystone's drawing gives the holder rating, the outline and the mounting detail, no contact resistance (UNVERIFIED how much the two contacts add;
a few milliohm would be 15 to 30 mV at 5 A). Stock at LCSC on 2026-12-03: 12 (the part service listed it as 0): a thin supply; alternatives are in `NOTES.md`.
Pin to net: the two contacts are clips, each one stamping with two legs: clip A = pins 1 and 4 (x = -3.75 mm) = `PACK+` (before the fuse), clip B = pins 2 and 3 (x = +3.75 mm) = `OUT+`.
Polarity does not matter. Designator `XF1` (bare holder). Both clips are bare metal: the clip on the cell side is live at pack voltage (up to 12.6 V) whenever the pack is connected, so take the fuse out only with
the cells disconnected or very carefully, with insulated tweezers, never bridging the clips.

**Footprint:** drawn from Keystone's mounting detail, not the supplier's: clips 7.5 mm apart, the two legs of each clip 10.2 mm apart,
holes 1.93 mm (wide leg, pads 1 and 2, pad 2.7 mm) and 1.17 mm (narrow leg, pads 3 and 4, pad 2.0 mm). The body is taken as centred on the legs (UNVERIFIED: the drawing does not
dimension the offset; it looks symmetric). The supplier's 3D model was dropped (orientation unchecked).
Its outline was turned 90 degrees against the real body until 2026-12-03, and the fuse enters through a long face, not an end: see "The fuse holder on the board"
(2026-12-03, from the drawing and photo). The mini blade fuse's 10.9 mm width lies along the holder's 17.8 mm side; 1 mm is kept clear on each side of the fuse.

**Fuse: Littelfuse MINI 297 series, 0297015.WXNV** (15 A, blue, 32 VDC). Figures from the one-page Littelfuse datasheet "MINI Blade Fuses Rated 32V" (the copy hosted by LCSC; it carries no revision date; its dimension drawing
gives 10.9 mm wide, 3.8 mm thick, 8.8 + 7.5 = 16.3 mm high, blades 2.8 mm wide):
interrupting rating 1000 A at 32 VDC; opening time (min / max) at 110 % of rating 360000 s / -, at 135 % 0.75 s / 60 s, at 200 % 0.15 s / 5 s, at 350 % 0.08 s / 0.5 s, at 600 % 0.03 s / 0.1 s;
15 A part: cold resistance 4.58 mohm, typical voltage drop 98 mV (UNVERIFIED at what current: presumably the rating), I2t 270 A2s (at what time is not stated);
temperature rerating curve falling from about 110 % at -40 C to about 80 % at +125 C (read off the graph, approximate).
- **5 A continuous with margin:** 33 % of 15 A; the fuse does not open below 110 % (16.5 A, at least 100 h). Cold drop 5 A x 4.58 mohm = 23 mV, 0.11 W; if the 98 mV is the drop at 15 A (6.5 mohm warm),
  about 33 mV and 0.16 W at 5 A. Even at the rerated 80 % of 15 A (12 A at 125 C) 5 A is far under.
- **Must not open in the protector's trips:** 18 A is 120 % of the rating, between the 110 % row (100 h) and the 135 % row (0.75 s minimum), so the opening time at 18 A is more than 0.75 s; the trip lasts 0.2 s.
  The energy, 18 A squared x 0.2 s = 65 A2s, is 24 % of 270 A2s. The 30 A / 1 ms trip is 0.9 A2s, 0.3 % of 270 A2s. Repeated trips in a row heat the fuse and are not analysed.
- **Opens on a hard short if the MOSFETs fail:** opening time at 18 A: not below 0.75 s (more than that, as above; no maximum is given between 110 % and 135 %, the 135 % row ends at 60 s);
  at 30 A (200 %) 0.15 s to 5 s (about 1 s typical from the curve, UNVERIFIED); at 50 A (333 %, between the 200 % and 350 % rows) about 0.1 s to 0.5 s (the 15 A curve read at 50 A: about 0.2 s, approximate);
  at 100 A (667 %, assumed cell short) 0.03 s to 0.1 s. Interrupting rating 1000 A at 32 VDC against a pack of at most 12.6 V (3 cells, a few ten A to some hundred A): enough.
- **Not as fast as the 0451015.MRL it replaces** (that one opened in about 0.1 s at 50 A by its graph): a hard short now lasts up to 0.5 s at 50 A instead of 0.1 s; the cells and the lead take that (the protector clears a
  true short in about 1 ms before the fuse matters).
- The fuse's 32 V rating is above the 12.6 V of the pack; the old 65 V is not needed.

## Current

Current path. Positive line: `B+` pad, `PACK+` (the bottom-layer zone from the left end to the holder; top-layer zones at the left end, along the top edge from the `S+` pad to the holder, and at the holder), holder XF1 with the
fuse, `OUT+` (zones on both layers), `OUT+` pad. Negative line: `OUT-` pad, `OUT-` (zones on both layers under the fuse, joined by 27 vias),
Q1 (CHG), `PROT_FET_MID` (the two drain pads and a top zone between them), Q2 (DSG), `PROT_SNS_OUT` (a top-layer bridge), sense resistor R14, `PACK-` (top
zone with a bottom-layer mirror, 4 vias), `B-` pad. The protector's supply (R17, R5) hangs on `PACK+` before the fuse.

**Currents.** Design point 5 A. The protector does not trip below its first overcurrent threshold: OCD1 is 35 mV across the 4 mohm sense resistor, which `protector.ato` (near line 141) gives as
"OCD1 35 mV / 4 mohm = 8.75 A (7.0 .. 10.5 A with +-20 %; 6.9 .. 10.6 A with the 1 % resistor)", with a 180 ms delay. So a load of about 7 A, and up to 10.5 A depending on the part, can run
indefinitely: 5 A is not the worst continuous case, and the copper below is judged at 10.5 A as well. Fault case 20 A for up to 60 s (the fuse's 135 % row; the protector trips at 18 A after 0.2 s, so 20 A for long means the MOSFETs have failed).

**Narrowest section of each power net**, 2 oz copper, from `python3 check_pack.py`. It solves the potential in the net's copper (both layers, vias, plated pads) and takes the shortest equipotential line, which cuts the current's way
whatever its direction (the earlier check cut only vertically and missed a diagonal neck between the `S+` pad and a notch, 2.36 mm against the 5.30 mm this README claimed; measured the same way on the board as it was, the neck is 1.31 mm).
The first and last 10 % of the voltage drop (inside the terminal pads and their spokes) are not counted. Temperature rise by IPC-2221, in degrees C above ambient, steady state:

| Net | Where | Narrowest, top + bottom | Rise at 5 A | 10.5 A | 20 A |
|---|---|---|---|---|---|
| `PACK+` | between the `S+` pad and the supply line's via, near (18, 4.4), bottom layer | 0 + 4.23 = 4.23 mm | 1.6 | 8.6 | 37 |
| `OUT+` | spokes of the `OUT+` pad, near (54, 4) | 1.23 + 1.23 = 2.46 mm | 3.9 | 21 | 90 |
| `OUT-` | right of Q1, under the CHG gate parts, near (29, 20) | 3.21 + 0 = 3.21 mm | 2.5 | 13.5 | 58 |
| `PACK-` | at the `B-` pad, near (4, 18) | 2.54 + 0 = 2.54 mm | 3.7 | 19.8 | 86 |
| `PROT_SNS_OUT` | the bridge from R14 pad 2 to the Q2 source pins, 1.4 mm long (straight cut) | 3.35 + 0 mm | 2.3 | 12.6 | 54 |
| `PROT_FET_MID` | between the two drain pad rows, 0.6 mm long (straight cut) | 5.40 + 0 mm | 1.1 | 5.7 | 25 |

The same widths in 1 oz copper would give 5.0, 26.8 and 116 C for `PACK+` at 5, 10.5 and 20 A; the 2 oz board runs cooler by a factor of three. `check_pack.py` fails (exit status 1) if `PACK+` is narrower than 4.0 mm
(8 mm in 1 oz terms; the earlier target was 5 mm for 1 oz copper), `OUT+` 2.0, `OUT-` 3.0, `PACK-` 2.0 mm, or a bridge's straight cut is under its limit (3.0 and 5.0 mm).
The `PACK+` copper resistance from the `B+` pad to the holder clip, by the same potential solution (0.05 mm grid): 2.57 mohm at 1 oz before the fixes, 2.80 mohm at 1 oz after, so 1.40 mohm at 2 oz now. It rose by 9 %: the strip
had to keep clear of the pads and the `PACK-` copper, and the path is a little longer.

Where the narrow places are, and why they stay as they are: `PACK+` must pass between the `S+` pad (top edge) and the supply line of U1; the filter capacitor C2/C5's ground via at (9.35, 8.975) sits 5.1 mm
below the sense pads' keep-out. The OUT+, OUT- and PACK- figures are set by the thermal spokes at the hand-soldered pads and by the part terminals; the spokes are 0.5 mm long, so the formula (for long conductors) overstates them.

**PACK+ route (changed 2026-12-05 after a layout review).** `PACK+` carries the whole load current between `B+` and the fuse holder. It crosses the cell-input filter on the bottom layer, in a strip 4.4 to 5.6 mm wide
below the sense pads: top edge of the strip 1.0 mm from the `S-`, `C1`, `C2` pads' copper (0.35 mm from `S+`, same voltage), bottom edge 0.5 mm from the one `PACK-` via of the filter (9.35, 8.975) and further from everything else.
The `PACK-` notch that used to cut into the strip at x 18.6 to 20.3, to reach the ground pad of C1 (the AVDD capacitor), is gone: C1 now sits at (24.9, 4.2) beside the quiet ground zone, and the AVDD line crosses under the
VDD tracks (R17, C9) on the bottom layer, a 0.3 mm track at y 7.1 between the `PACK+` strip (above) and the quiet ground zone (below). The `S-`, `C1`, `C2` and `S+` pads moved up to 1.35 mm from the edge, and `B+` by 0.1 mm, for the same reason.
The fuse holder moved 0.5 mm down so that its pads stand 1.0 mm from the top edge.

**Spacing of `PACK+` copper, measured on both layers** (zones, tracks, vias and pads; `check_pack.py` does not measure it, the numbers are from the review's clearance script): board edge 1.00 mm; `S-`, `C1`, `C2` copper (pads and tracks) 1.00 mm;
`OUT+` 1.00 mm; `OUT-` 1.05 mm; `PACK-` 1.00 mm on the bottom layer except 0.51 mm to the C2/C5 ground via (9.35, 8.975) (re-measured 2026-12-05 after the via change below), and 0.77 mm on the top layer between R17's `PACK+` pad and the quiet-ground zone next to C9's pad (two parts 0.8 mm apart);
the `S+` pad and sense track (same voltage) 0.32 to 0.35 mm.

Thermal spokes at the hand-soldered pads (0.5 mm long): `B+` 2 top + 2 bottom spokes of 1.6 mm (the edge keep-out leaves room for two), `B-` 3 top + a 2.0 mm bottom track, `OUT+` and `OUT-` 3 + 3 of 1.2 mm,
each holder leg 4 + 4 (two legs per clip; 1.6 mm on the `PACK+` clip).

Formula: IPC-2221, external layers, I = 0.048 x dT^0.44 x A^0.725 (I in A, dT in C, A cross-section in mil2), so dT = (I / (0.048 x A^0.725))^(1/0.44);
2 oz = 2.756 mil thick; where a neck has copper on both layers the current is split by width and the warmer layer is given.
The formula is for long conductors at steady state. The `PROT_SNS_OUT` and `PROT_FET_MID` sections are bridges 0.6 to 1.4 mm long between the
part's own terminals (R14's terminals are 3.18 mm wide, each MOSFET has three 0.7 mm source pins), so the parts, not the copper, limit them, and the
figure overstates the rise. The `PACK+` section is the one long neck.

**Copper weight: 2 oz** (decided 2026-12-05; the board is ordered in 2 oz outer copper). At 5 A no neck rises more than about 4 C; at 10.5 A (just under the protector's first threshold, continuous) 21 C at the worst
(the `OUT+` pad spokes; the figure is pessimistic, see above); in the 20 A fault the longest neck (`PACK+`) reaches about 37 C above ambient at steady state, far below the glass temperature of FR-4 (130 to 140 C).
2 oz needs the larger track, space and annular-ring figures in "Design rules".

## Protector layout (TI BQ77915 data sheet SLUSCU0L, section 12)

Rules quoted from 12.1 "Layout Guidelines" and how they are met:
- "1. Match SRN and SRP traces." The two sense lines leave R14 from the inner edges of its pads, into the 1.27 mm gap between them, and run up side by side
  (0.8 mm apart, 4.4 and 4.7 mm long) to the 100 ohm resistors R13 (SRP) and R12 (SRN), placed right above R14; from there SRP and SRN run side by side,
  0.65 mm apart, to pins 10 and 11, with C7 across them at the pins (Figure 10-8 filter). Total lengths 17.6 mm (SRP) and 15.6 mm (SRN).
- "2. RIN filters, VDD, AVDD filters, and the CVDD capacitor should be placed close to the device pins." C9 (VDD) is within 2 mm of pin 1; C1 (AVDD) is 4.7 mm from pin 2 since 2026-12-05 (it had to leave the `PACK+` strip; its supply line is a 0.3 mm track, 5.6 mm long, mostly on the bottom layer; the capacitor is not at the pin, the AVDD pin carries no current but the capacitor's charging).
  The cell-input filters: each 100 ohm resistor sits under its wire pad, its capacitors 3 to 9 mm from the pins, with the four filtered lines nested into
  pins 5 to 8 without crossing (VC5 and VC4 tied to VC3 at the pins). Not as close as the supply capacitors: the sense pads along the edge set the distance.
- "3. Separate the device ground plane (low current ground) from the high current path. Filter capacitors should reference to the low current ground path or device Vss."
  U1's ground pins and all its capacitors and resistors to `PACK-` sit on a quiet ground: a top-layer zone under U1 and a bottom-layer zone under the
  filters and U1, joined to the power `PACK-` at one point, the `B-` pad, by one 0.5 mm track, as Figure 12-1 says: "Connect the bottom device ground at BAT-.
  Use BAT- as the mutual point to connect high and low current path." (The netlist has one `PACK-` net; the split is in the copper.)
- "5. RGS should be placed near the FETs." R4 (DSG gate to source) sits about 1.5 mm from Q2's source pins; R3 and the zener D2 (CHG gate to source) next to Q1's gate.
- Items 4 and 6 are for stacked devices; not used here.
Also asked for: the sense wiring runs above the current path and crosses no power copper; the Kelvin lines sit in the gap between R14's pads, where no
current flows. Gate lines: CHG pin to Q1's gate about 6 mm (R1 with D1 in parallel, then the gate bus that also carries D2, R3 and `GC`);
DSG pin to Q2's gate about 15 mm through R2 and the bottom layer, because Q2's gate pin is in the corner boxed in by R14 and the power copper; `GD`
hangs on a 6.5 mm bottom-layer branch. The DSG gate is driven through 4.7 kohm, so the length adds no ringing worth naming.

## Design rules

Source: JLCPCB "PCB Capabilities" page (jlcpcb.com/capabilities/pcb-capabilities), read 2026-12-03 for 1 oz and again 2026-12-05 for the 2 oz rows, and the help article "JLCPCB Copper Weight".
For 2 oz outer copper on 2 layers: minimum track width and spacing 0.16 / 0.16 mm (6.5 mil) on the capabilities page, 8 mil (0.2032 mm) in the help article (the two disagree; the larger is used);
annular ring of plated holes and vias "2 oz: 0.254 mm or above" (1 oz: 0.20 mm); via hole 0.15 mm and via diameter 0.25 mm minimum; plated-hole ring otherwise 0.20 mm (0.25 recommended);
via hole to via hole 0.2 mm, pad hole to pad hole 0.45 mm; copper to a routed edge 0.2 mm; non-plated hole 0.50 mm minimum; silkscreen line 0.15 mm,
text height 1.0 mm, pad to silkscreen 0.15 mm; solder mask bridge 0.10 mm (green); SMD pad to pad 0.15 mm.

What was below the 2 oz limits and was changed (2026-12-05): track width and clearance 0.20 mm (limit 0.2032) now 0.21 mm; vias of 0.6 / 0.3 mm (ring 0.15 mm) and the power vias of 0.8 / 0.4 mm (ring 0.20 mm), limit 0.254 mm:
signal vias are now 0.75 / 0.2 mm (ring 0.275), power vias 0.85 / 0.3 mm (0.275), one tight via (DSG gate, 18.3 / 16.3) 0.66 / 0.15 mm (0.255). The ground via of C2 and C5 was the last one below (0.6 / 0.3 mm, ring 0.15 mm,
squeezed between the two capacitors' pads with 0.2 mm to each); it is cured (2026-12-05): C2 moved 0.05 mm up (y 8.0 to 7.95 in the table) and C5 0.25 mm down (9.75 to 10.0), which opened the diagonal between C2's `PROT_VC1` pad and C5's `PROT_VC0` pad, and the via is now
0.75 / 0.2 mm (ring 0.275) at (9.35, 8.975), 0.27 mm of clearance to each pad; the notch of the bottom `PACK+` zone above it was deepened by 0.1 mm (to y 8.1) so that the zone keeps its 0.3 mm from the via (0.51 mm measured). `PACK+`'s narrowest section is unchanged (4.23 mm, now found at x 18.6).
Every other
figure (track 0.25 mm and wider, copper to edge 0.3 mm, pad holes, solder mask) was already inside the 2 oz limits. Thermal spokes of 1.2 mm and the 0.3 mm zone clearance are above the limits too.

Set on this board, with margin (`layout_pack.py` writes them every run): in `layouts/default/default.kicad_pro` clearance 0.21 mm, track 0.21 mm,
via 0.6 mm / hole 0.3 mm (smallest used), via annular ring 0.15 mm (smallest used), copper to edge 0.3 mm, hole to copper 0.25 mm, hole to hole 0.5 mm, text 1.0 mm high and 0.15 mm thick,
mask web 0.1 mm; net classes Default (0.21 / 0.25 mm, via 0.75 / 0.2) and Power (the six power nets; 0.21 / 0.5 mm, via 0.85 / 0.3; the clearance stays 0.21 mm because
`PACK-` reaches U1 pins that are 0.25 mm from their neighbours). In `layouts/default/default.kicad_dru`: plated-hole annular ring 0.2 mm, via annular ring 0.15 mm,
non-plated holes 0.5 mm or more, silkscreen 0.15 mm from pads. Power zones keep 0.3 mm from other copper. `kicad-cli pcb drc` reads both files.

DRC (`kicad-cli pcb drc --severity-all layouts/default/default.kicad_pcb`, 2026-12-05): 0 errors, 0 unconnected items, 108 warnings, all `silk_overlap`:
- 106 of them: a footprint's own silk lies closer than 0.15 mm to its own pads (C0603 outlines of C1 to C9, the test pads' squares,
  the two diodes). The footprints are drawn so; JLCPCB clips silk from pads. Left. (KiCad's report names the wrong footprint for many of
  these, see NOTES.md; `python3 check_pack.py` sorts them by footprint.)
- 2 more: the label `OUT+` of pad W6 touches the holder's right silk edge (the label is a layout item; not moved; `check_pack.py` lists it twice as silk on silk).
- Not flagged by KiCad, found by `check_pack.py`: Q1's pin-1 mark is 0.26 mm from the bottom edge (inside the board). Left.
Fixed during the layout: labels over neighbouring outlines, U1's pin-1 mark over C1, the R14 reference over its pads (hidden), a test-pad label over C8, the `GC` label under the holder's new place.
Part outlines (courtyard where the footprint has one, its outline box otherwise, plus the holder's real body and the fuse's space): no overlaps
(`layout_pack.py` prints the check); KiCad's own courtyard check: none.


## Thermistor and temperature cut-off

- **Part:** R16, KUU KNTC0603/10KJ3380 (LCSC C22389963, JLCPCB extended part, 3,520 in stock on 2026-12-05): NTC chip thermistor, 10 kohm +-5 % at 25 C, B25/50 3380 K (+-1 %), 0603, -40 to +150 C, 100 mW (maker's datasheet Rev. 2.0). It replaces the fixed 10 kohm resistor that stood in for a thermistor.
  It is a hand-made part in `parts/KUU_KNTC0603_10KJ3380/` (the part service did not find the number): the footprint is the 10 kohm resistor's pads with a courtyard and no silkscreen, the symbol a plain resistor. The reference stays R16 (a rebuild keeps references).
  No basic (no-fee) 10 kohm NTC with B between 3380 and 3435 K was found in the JLCPCB database; the other 10 kohm 0603 NTCs found there are B 3950 (C2892547, 97,200 in stock), which would shift every trip point by several degrees, so they were not used.
- **Circuit:** TS to R16 to `PACK-` (the IC's VSS), 10 kohm pull-up R15 from VTB to TS: TI's own arrangement for a 103AT (BQ77915 datasheet SLUSCU0L, section 10.1.1.5 and Figure 9-11; the thermistor is "103AT, 10 kohm +-3 %" in the datasheet's component table). The IC compares TS with fractions of VTB.
- **What it does, this variant (BQ7791501, datasheet Table 6-2 row BQ7791501, printed page 3: OTD 70, OTC 50, UTD -20, UTC 0 C; Table 9-1, page 13: each trip after 4.5 s, 10 C hysteresis; the effects are those of sections 9.3.2.11 to 9.3.2.14):**

  | Fault | Trips at | Recovers at | Effect | Datasheet figure (section 8.5, page 8, % of VTB, typ.) | Divider with R16 from the maker's R-T table |
  |---|---|---|---|---|---|
  | OTC, over-temperature in charge | above 50 C | 40 C | charge FET off (switched back on if discharge current flows) | VOTC 29.38 %, VOTC_REC 36.82 % | 4.160 kohm at 50 C: 29.38 %; 5.824 kohm at 40 C: 36.80 % |
  | OTD, over-temperature in discharge | above 70 C | 60 C | charge and discharge off | VOTD 18.22 %, VOTD_REC 23.2 % | 2.233 kohm at 70 C: 18.25 %; 3.024 kohm at 60 C: 23.22 % |
  | UTC, under-temperature in charge | below 0 C | 10 C | charge FET off, charge refused (same discharge rule) | VUTC 73.18 %, VUTC_REC 65.52 % | 27.445 kohm at 0 C: 73.29 % |
  | UTD, under-temperature in discharge | below -20 C | -10 C | charge and discharge off | VUTD 87.14 %, VUTD_REC 80.94 % | 68.915 kohm at -20 C: 87.33 % |

  The maker's 4.160 kohm at 50 C is the figure the datasheet itself gives for a 103AT at 50 C (section 10.1.1.5), and the other points agree within 0.2 % of VTB (about 0.3 C), so the trip points are the datasheet's to well inside the part's tolerance. Checked by arithmetic from the two datasheets; not measured on a board.
- **What it senses:** the board next to the MOSFETs, not the cells. R16 sits on the top side 1.2 mm from the corner of Q2's body (1.05 mm above its top edge, 0.65 mm to the side) and 7.6 mm from Q1's; it reads the copper and air round the DSG FET, with the cells' temperature only through the leads and a mostly cool board. It is a protection of the board's own parts, not a cell-temperature protection.
  The robot therefore will **refuse to charge below 0 C and will switch the pack off below -20 C** (board temperature, in a cold room or a cold-soaked robot), and will stop charging above 50 C and switch off above 70 C at the MOSFETs. The main board has its own charger thermistor on the middle cell, which is a different sensor.
- **Where it sits and why there:** the MOSFET pair has no free place at its drain strip (0.6 mm between the bodies, and the strip carries the load), and R16 does not touch the drain copper (`PROT_FET_MID`). It stands in the one free pocket near them, above the left end of Q2 (between the sense-resistor bridge `PROT_SNS_OUT` below it and the sense tracks above),
  at (13.8, 15.55), pads TS (right) and `PACK-` (left). Between its pads and Q2's body lie the board's top surface and Q2's pin-1 mark, then the source copper of Q2 (`PROT_SNS_OUT`: its pin-1 pad and the track to it, nearest copper of another net 0.5 mm from the TS pad). The one other place near both FETs (the strip above the gap between them, 1.4 mm from both bodies) was worked out on paper, not built:
  it fits only with R2 moved 0.45 mm and then needs a via inside a pad for the second terminal (no room beside it), so it was not used.
- **Routing:** the `PACK-` pad goes up to a via into the bottom quiet-ground zone (the IC's VSS reference). The TS pad goes up to a via and along the bottom layer (0.25 mm track at y 15.3, then up x 28.5) to a via at (28.5, 10.5) on the old R16 place, joining the top TS track to U1 pin 18 and R15; a top-layer track had to cross U1's CHG and DSG tracks. The bottom quiet zone gives way to the track.
  The old `PACK-` track between R16's former pad and R11's pad was shortened.

## Rebuild

    export PATH="$HOME/.local/bin:$PATH"
    ato build                    # offline works: HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build
    python3 outline_rect.py      # outline, holes h1 h2 placed and locked, pad labels, aux origin
    python3 layout_pack.py       # rules, placement, tracks, vias, zones, fill (removes and redraws all copper)
    python3 readback.py          # netlist.md from the board
    python3 check_pack.py        # narrowest copper per power net with IPC-2221 figures; silkscreen findings by cause
    python3 fab_pack.py          # fab/: Gerbers, drill, zip, BOM and CPL for JLCPCB
    kicad-cli pcb drc --severity-all layouts/default/default.kicad_pcb

What `ato build` does to the laid-out board (tested twice, see NOTES.md): it keeps every track, via and zone with its fill, and every footprint's place;
it resets the pad labels, the holes' locks and the auxiliary origin, and does not refill zones. `outline_rect.py` and `layout_pack.py` after it give back
the same board (compared item by item). `place_new.py` is not needed for this board any more: if the netlist gains a footprint, `layout_pack.py`
stops and names it; give it a place in `PLACE` (and routes) there.

Pictures: `kicad-cli pcb export svg --layers Edge.Cuts,F.Cu,F.Silkscreen,User.Drawings --mode-single --page-size-mode 2 --exclude-drawing-sheet -o top.svg layouts/default/default.kicad_pcb`,
then `inkscape top.svg -o layout_top.png -w 1600 -b white` (bottom: `Edge.Cuts,B.Cu,B.Silkscreen,User.Drawings`);
3D: `kicad-cli pcb render --side top --rotate "-35,0,20" --perspective --quality high --background opaque -w 1600 -h 900 -o layout_3d.png layouts/default/default.kicad_pcb`.

## How to order (JLCPCB)

- Board: upload `fab/pack-gerber.zip`. 2 layers, FR-4, 1.6 mm, **2 oz outer copper**, any surface finish (HASL lead-free is enough), green mask, white silk.
  The board has no reserved place for JLCPCB's order number: take their removal option or let them place it.
- Assembly (top side): `fab/pack-bom.csv` and `fab/pack-cpl.csv` (31 parts, 16 part numbers). The CPL carries KiCad's rotations unchanged (written 0 to 360);
  JLCPCB's convention differs for some packages. **Check the rotation in JLCPCB's preview** for the polarised parts: U1 (BQ7791501PWR, TSSOP-24, pin 1),
  Q1 and Q2 (CSD17581Q5A, SON 5 x 6: the source pins and gate must land on the pads with the narrow pins, the drain tab on the big pad), D1 (1N4148WS, cathode)
  and D2 (MMSZ5246B, cathode). The resistors and capacitors have no polarity.
- **Not in the assembly files, solder by hand:** the fuse holder XF1 (Keystone 3549-2, LCSC C3206081, through hole; order it with the parts or apart).
  Also by hand: the eight wires (18 AWG for B+, B-, OUT+, OUT-; thin wire for S-, C1, C2, S+) and the fuse, pushed in (15 A mini blade, see above).
- `fab/gerber/` holds the same files as the zip, for review. The Gerber files carry KiCad's date, so each `fab_pack.py` run changes them a little.

## Before ordering

1. **Order with 2 oz outer copper** (the copper figures above and the rules in "Design rules" are for 2 oz; at 1 oz the narrow places run about three times hotter; the track and space figures and the vias were under JLCPCB's 2 oz limits before 2026-12-05).
2. Order the fuse holder (Keystone 3549-2) and the 15 A mini blade fuse separately: they are not in the assembly files.

## Before first use

1. **With the fuse out, measure `B+` to `OUT+` (or the `P+` and `O+` test pads) with a meter: it must read open.** If it reads closed, the holder's clips are
   paired the other way than the footprint assumes (pins 1 and 4 one clip, 2 and 3 the other), the fuse is bypassed, and the board must not be used.
2. With the fuse in, `B+` to `OUT+` reads a few milliohm.
3. The checks in `../board/SPEC.md` "Leads between the boards and to the pack" (XT30 polarity on the lead, the holder's legs in the footprint, the fuse's height).

## Status

Done and checked here: placement and routing by script, DRC (0 errors, 0 unconnected), netlist unchanged (`netlist.md` equal to `main`'s), the script
reproduces the board, fab files written, pictures looked at.

Changed in `parts/` (allowed for this one part): R14's footprint, `parts/YAGEO_PA2512FKF7W0R004E/RES-SMD_L6.4-W3.2-A.kicad_mod`, pads moved to Yageo's
recommended land pattern for 1 to 4 mohm in size 2512 (PA series data sheet, Fig. 9 and Table 6, as read by the footprint audit; not re-read here):
two pads 3.05 x 3.68 mm on centres +-2.16 mm (1.27 mm gap, 7.37 mm overall), from 3.0 x 3.4 mm on +-2.55 mm. Pad names and layers unchanged; its silk (two 0.15 mm lines, 0.185 mm clear of the pads) and courtyard (0.25 mm outside pads) were redrawn round the new pads on 2026-12-03.

Unverified:
- Everything in `protector.ato`'s comments marked UNVERIFIED is still so. The protector's circuit is unchanged from the main board's, except that its two connectors became pads (nets identical).
- The blade fuse's voltage drop when warm, the curve readings (30 A and 50 A) above, the holder's contact resistance and the 3D fit of the fuse in it, and heating from repeated trips.
- The holder, on a real part: the legs fit the footprint; which legs belong to each clip (the "Before first use" test); that the fuse enters through the
  wide-leg face as read from the drawing; how far it goes in and that its body clears the board; that the pushed-in fuse stays within the 5.8 mm height;
  that the body is centred on the legs (the drawing does not dimension it).
- The parts other than the IC and the MOSFETs were not checked against manufacturer datasheets (value, tolerance and rating are the supplier's description line), except R14's land pattern above.
- Wire pad footprints are stock KiCad (`SolderWire-1sqmm` for 18 AWG, hole 1.75 mm; `SolderWire-0.15sqmm` for the sense wires, hole 0.7 mm), not checked against the real wire.
- The temperature figures are IPC-2221 estimates, not measurements. Nothing has been built.
- The thermistor R16 (see "Thermistor and temperature cut-off"): the trip temperatures are the datasheet's for a 103AT with a 10 kohm pull-up, checked against the maker's R-T table by arithmetic only; the real trip points were not measured, the part's B value and 5 % tolerance move them by a degree or two (the maker gives 1.4 to 2.3 C of temperature tolerance over the range used), and the temperature seen is the board's next to Q2, not the cells'.
- JLCPCB's rotations for U1, Q1, Q2, D1, D2 (see "How to order").

# pcb/pack: the pack board

One of three boards of the robot vacuum (see `../board/SPEC.md`, "Three boards"). It sits at the three 18650 cells round the fan and holds the
battery protector, so the pack is protected by itself, lead included. It is written in atopile 0.15.9 and built into KiCad 9.
48 footprints, 29 nets: the protector block (`protector.ato`, TI BQ7791501, two CSD17581Q5A, 4 mohm sense resistor, cell filters, balancing),
a holder (XF1) for a 15 A mini blade fuse in the positive output, eight solder pads and six test pads, and two M3 holes. No microcontroller, no thermistor connector
(the thermistor goes straight to the main board).
The board is laid out and routed (2026-12-03): every part placed, all copper drawn by `layout_pack.py`, DRC clean, manufacturing files in `fab/`.

Pictures: `layout_top.png` (top copper, top silkscreen, outline), `layout_bottom.png` (bottom copper, seen from the top, not mirrored),
`layout_3d.png` (KiCad's 3D view of the bare board: the part models are not in the repository). The grey lines in the two flat pictures
(layer User.Drawings, not made) are the fuse holder's real body and the space the fuse needs in front of it (see "The fuse holder on the board").

## The board

- **Size:** 56.5 x 22.3 mm, 1 mm corner radius (1259 mm2), a plain rectangle. The robot's body has no place for it yet; the size is what the parts and the
  copper need, long and narrow to sit between the cells. Numbers in `outline_rect.py` (`W`, `H`, `HOLES`); `layout_pack.py` checks them.
  The 46 x 24 mm rectangle before was too small once the fuse holder came in.
- **Stack:** 2 layers, FR-4 1.6 mm, 1 oz copper (35 um) on both sides; see "Current" for why 1 oz. All surface-mount parts on the top side.
  Through-hole: the eight wire pads and the fuse holder.
- **Holes:** h1 and h2, M3 (3.2 mm, not plated), at 4.2 / 11.0 mm and 52.95 / 11.0 mm from the top-left corner, between the two power wires of each end.
  No copper within 3.2 mm of a hole centre (rule areas), so a screw head up to 6.4 mm does not touch copper.
- **Where things are** (left to right; "top edge" is the edge with the sense pads):
  left end: `B+` (top corner) and `B-` (bottom corner), test pads `P+` and `P-`, hole h1 between them;
  along the top edge, left part: `S-`, `C1`, `C2`, `S+` in that order from the left, each with its 100 ohm input resistor right below it;
  middle: the cell-input capacitors, U1 (BQ7791501), its supply and configuration parts; below them the current path
  sense resistor R14, MOSFET Q2 (DSG), MOSFET Q1 (CHG) along the bottom edge, gate parts between U1 and the MOSFETs, gate test pads `GD` (left) and `GC` (right);
  right part: the fuse holder XF1 against the top edge, the fuse's space in front of it down to the bottom edge;
  right end: `OUT+` (top corner) and `OUT-` (bottom corner), test pads `O+` and `O-`, hole h2 between them.
- **Test pads** (1.5 mm square, top side, labelled): `P+` = `PACK+`, `P-` = `PACK-`, `O+` = `OUT+`, `O-` = `OUT-`, `GD` = `PROT_DSG_G` (Q2 gate),
  `GC` = `PROT_CHG_G` (Q1 gate). None is under the holder or the fuse; all can be reached with a probe.
- **Copper:** power by zones on both layers (see "Current"); signals 0.25 mm, supply, gate and sense lines 0.3 mm; vias 0.6 / 0.3 mm, stitching vias 0.8 / 0.4 mm,
  all tented. Through-hole power pads connect to the zones by thermal spokes (1.2 mm wide, 0.5 mm gap) because they are soldered by hand.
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

**What is wrong in the footprint (reported, not changed: `parts/` is not to be edited):** the silk and courtyard outline of
`parts/Keystone_3549_2/Keystone_3549-2_Mini_Blade_Horizontal_THM.kicad_mod` is 10.0 mm across the clips and 17.8 mm along them, turned 90 degrees against the real
body. The supplier's original outline (10 mm along the leg pairs) was the right way round. On this board the footprint's outline therefore runs 2.3 mm off the top
edge (DRC warnings, silk clipped) and 3.9 mm into the fuse's space. The layout ignores that outline and keeps clear of the real body instead
(17.8 x 10.0 mm, the legs at the two long faces; drawn on User.Drawings).

**Placement:** the holder lies along the board with its wide-leg face toward the bottom edge. Clip A (pads 1 and 4, `PACK+`) is on the left, toward B+;
clip B (pads 2 and 3, `OUT+`) on the right, toward OUT+. Both legs of each clip are joined by copper on both layers, as the netlist has it.
In front of the wide-leg face the board is kept free of parts for 12.9 mm across (the 10.9 mm fuse plus 1 mm each side) and 10.7 mm deep to the bottom edge;
only copper (the `OUT-` zone) and solder mask are under the fuse. A mini fuse is 16.3 mm long with 7.5 mm blades, so about 8.8 mm of its body stays outside
the holder (UNVERIFIED: how far the blades go in, and whether the fuse body clears the board surface; it lies flat a little above the board). The fuse is pushed
in over the bottom edge and pulled out the same way; nothing else is in its way.

## How it joins the cells and the main board

| Pad (silk) | Net | Wire | Goes to |
|---|---|---|---|
| `B+` | `PACK+` | 18 AWG, 5 A | top of the cell stack (the + tab of the top cell) |
| `B-` | `PACK-` | 18 AWG, 5 A | bottom of the cell stack (the - tab of the bottom cell) |
| `S+` | `PACK+_SNS` | thin | its own wire from the + tab of the top cell (no load current) |
| `C2` | `CELL2` | thin | junction of the top and middle cells |
| `C1` | `CELL1` | thin | junction of the middle and bottom cells |
| `S-` | `PACK-_SNS` | thin | its own wire from the - tab of the bottom cell (no load current) |
| `OUT+` | `OUT+` (`PACK+` after the fuse) | 18 AWG, 5 A | lead to the main board, ends in an XT30 (the XT30 is on the lead) |
| `OUT-` | `OUT-` (the protector's switched negative = the main board's `GND`) | 18 AWG, 5 A | same lead |

Sense order is that of a three-cell balance lead, lowest first: `S-`, `C1`, `C2`, `S+`. Check the polarity of the lead's XT30 with a meter before plugging in.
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
Its silk and courtyard outline is turned 90 degrees against the real body, and the fuse enters through a long face, not an end: see "The fuse holder on the board"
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

Current path. Positive line: `B+` pad, `PACK+` (bottom-layer zone along the top of the board, top-layer zones at both ends of it), holder XF1 with the
fuse, `OUT+` (zones on both layers), `OUT+` pad. Negative line: `OUT-` pad, `OUT-` (zones on both layers under the fuse, joined by 27 vias),
Q1 (CHG), `PROT_FET_MID` (the two drain pads and a top zone between them), Q2 (DSG), `PROT_SNS_OUT` (a top-layer bridge), sense resistor R14, `PACK-` (top
zone with a bottom-layer mirror, 4 vias), `B-` pad. The protector's supply (R17, R5) hangs on `PACK+` before the fuse.

Design point 5 A continuous. Fault case 20 A for up to 60 s (the fuse's 135 % row; the protector trips at 18 A after 0.2 s, so 20 A for long means
the MOSFETs have failed). Narrowest copper section of each power net, from `python3 check_pack.py` (it cuts the net's copper every 0.05 mm along the
path between the end pads and keeps the smallest total):

| Net | Where | Width top + bottom | Rise at 5 A | Rise at 20 A |
|---|---|---|---|---|
| `PACK+` | under the sense wire pads (bottom layer only; the top there carries the cell filters) | 0 + 5.30 = 5.30 mm | 3.4 C | 80 C |
| `OUT+` | at the OUT+ pad | 4.79 + 4.79 = 9.58 mm | 0.8 C | 20 C |
| `OUT-` | right of Q1, under the CHG gate parts | 3.44 + 5.10 = 8.54 mm | 1.1 C | 26 C |
| `PACK-` | at the B- pad (one thermal spoke and the bottom-layer track cut) | 1.99 + 2.00 = 3.99 mm | 3.6 C | 83 C |
| `PROT_SNS_OUT` | the bridge from R14 pad 2 to the Q2 source pins, 1.4 mm long | 3.35 + 0 mm | 7.3 C | 170 C |
| `PROT_FET_MID` | between the two drain pad rows, 0.6 mm long | 5.40 + 0 mm | 3.3 C | 78 C |

Thermal spokes at the hand-soldered pads (1.2 mm wide, 0.5 mm long): `B+` 3 top + 3 bottom, `B-` 3 top + a 2.0 mm bottom track, `OUT+` and `OUT-` 3 + 3,
each holder leg 4 + 4 (two legs per clip).

Formula: IPC-2221, external layers, I = 0.048 x dT^0.44 x A^0.725 (I in A, dT in C, A cross-section in mil2), so dT = (I / (0.048 x A^0.725))^(1/0.44);
1 oz = 1.378 mil thick; where a neck has copper on both layers the current is split by width and the warmer layer is given.
The formula is for long conductors at steady state. The `PROT_SNS_OUT` and `PROT_FET_MID` sections are bridges 0.6 to 1.4 mm long between the
part's own terminals (R14's terminals are 3.18 mm wide, each MOSFET has three 0.7 mm source pins), so the parts, not the copper, limit them, and the
figure overstates the rise. The `PACK+` section is the one long neck (about 5 mm long under the sense pads).

**Copper weight: 1 oz.** At the 5 A design point no neck rises more than about 7 C. In the 20 A fault the longest neck (`PACK+`) reaches about 80 C above
ambient at steady state (105 to 125 C at 25 to 45 C ambient), below the glass temperature of standard FR-4 (about 130 to 140 C) for a one-minute fault; the short bridges' figures are pessimistic, as above. 2 oz copper would cut
the 20 A figures to about a third (`PACK+` about 26 C), at extra cost; it would also need vias with 0.25 mm annular ring (JLCPCB's figure for 2 oz), so
0.8 / 0.3 mm instead of 0.6 / 0.3 mm. Not chosen.

## Protector layout (TI BQ77915 data sheet SLUSCU0L, section 12)

Rules quoted from 12.1 "Layout Guidelines" and how they are met:
- "1. Match SRN and SRP traces." The two sense lines leave R14 from the inner edges of its pads, into the 1.27 mm gap between them, and run up side by side
  (0.8 mm apart, 4.4 and 4.7 mm long) to the 100 ohm resistors R13 (SRP) and R12 (SRN), placed right above R14; from there SRP and SRN run side by side,
  0.65 mm apart, to pins 10 and 11, with C7 across them at the pins (Figure 10-8 filter). Total lengths 17.6 mm (SRP) and 15.6 mm (SRN).
- "2. RIN filters, VDD, AVDD filters, and the CVDD capacitor should be placed close to the device pins." C9 (VDD) and C1 (AVDD) are within 2 mm of pins 1 and 2.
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

Source: JLCPCB "PCB Capabilities" page (jlcpcb.com/capabilities/pcb-capabilities), read 2026-12-03, 2-layer, 1 oz:
trace width / spacing 0.10 / 0.10 mm; via hole / diameter 0.15 / 0.25 mm; plated-hole annular ring 0.20 mm (0.25 mm recommended, 0.18 mm absolute);
via hole to via hole 0.2 mm, pad hole to pad hole 0.45 mm; copper to a routed edge 0.2 mm; non-plated hole 0.50 mm minimum; silkscreen line 0.15 mm,
text height 1.0 mm, pad to silkscreen 0.15 mm; solder mask bridge 0.10 mm (green); SMD pad to pad 0.15 mm.

Set on this board, with margin (`layout_pack.py` writes them every run): in `layouts/default/default.kicad_pro` clearance 0.2 mm, track 0.2 mm,
via 0.6 mm / hole 0.3 mm, via annular ring 0.15 mm, copper to edge 0.3 mm, hole to copper 0.25 mm, hole to hole 0.5 mm, text 1.0 mm high and 0.15 mm thick,
mask web 0.1 mm; net classes Default (0.2 / 0.25 mm, via 0.6 / 0.3) and Power (the six power nets; 0.2 / 0.5 mm, via 0.8 / 0.4; the clearance stays 0.2 mm because
`PACK-` reaches U1 pins that are 0.25 mm from their neighbours). In `layouts/default/default.kicad_dru`: plated-hole annular ring 0.2 mm, via annular ring 0.15 mm,
non-plated holes 0.5 mm or more, silkscreen 0.15 mm from pads. Power zones keep 0.3 mm from other copper. `kicad-cli pcb drc` reads both files.

DRC (`kicad-cli pcb drc --severity-all layouts/default/default.kicad_pcb`, 2026-12-03): 0 errors, 0 unconnected items, 116 warnings, all silkscreen:
- 112 `silk_overlap`: in every case a footprint's own silk lies closer than 0.15 mm to its own pads (C0603 outlines of C1 to C9, the test pads' squares,
  the two diodes, R14, the holder). The footprints are drawn so; JLCPCB clips silk from pads. Left. (KiCad's report names the wrong footprint for many of
  these, see NOTES.md; `python3 check_pack.py` sorts them by footprint.)
- 2 `silk_over_copper` and 2 `silk_edge_clearance`: the holder footprint's outline (turned 90 degrees, see above) crosses its own pads and runs off the top edge. Left: it is the footprint.
- Not flagged by KiCad, found by `check_pack.py`: Q1's pin-1 mark is 0.26 mm from the bottom edge (inside the board). Left.
Fixed during the layout: labels over neighbouring outlines, U1's pin-1 mark over C1, the R14 reference over its pads (hidden), a test-pad label over C8.
Part outlines (courtyard where the footprint has one, its outline box otherwise, plus the holder's real body and the fuse's space): no overlaps
(`layout_pack.py` prints the check); KiCad's own courtyard check: none.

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

- Board: upload `fab/pack-gerber.zip`. 2 layers, FR-4, 1.6 mm, 1 oz outer copper, any surface finish (HASL lead-free is enough), green mask, white silk.
  The board has no reserved place for JLCPCB's order number: take their removal option or let them place it.
- Assembly (top side): `fab/pack-bom.csv` and `fab/pack-cpl.csv` (31 parts, 15 part numbers). The CPL carries KiCad's rotations unchanged (written 0 to 360);
  JLCPCB's convention differs for some packages. **Check the rotation in JLCPCB's preview** for the polarised parts: U1 (BQ7791501PWR, TSSOP-24, pin 1),
  Q1 and Q2 (CSD17581Q5A, SON 5 x 6: the source pins and gate must land on the pads with the narrow pins, the drain tab on the big pad), D1 (1N4148WS, cathode)
  and D2 (MMSZ5246B, cathode). The resistors and capacitors have no polarity.
- **Not in the assembly files, solder by hand:** the fuse holder XF1 (Keystone 3549-2, LCSC C3206081, through hole; order it with the parts or apart).
  Also by hand: the eight wires (18 AWG for B+, B-, OUT+, OUT-; thin wire for S-, C1, C2, S+) and the fuse, pushed in (15 A mini blade, see above).
- `fab/gerber/` holds the same files as the zip, for review. The Gerber files carry KiCad's date, so each `fab_pack.py` run changes them a little.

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
two pads 3.05 x 3.68 mm on centres +-2.16 mm (1.27 mm gap, 7.37 mm overall), from 3.0 x 3.4 mm on +-2.55 mm. Pad names and layers unchanged; the silk outline
of the file was left as it was, so it now sits close to the new pads.

Unverified:
- Everything in `protector.ato`'s comments marked UNVERIFIED is still so. The protector's circuit is unchanged from the main board's, except that its two connectors became pads (nets identical).
- The blade fuse's voltage drop when warm, the curve readings (30 A and 50 A) above, the holder's contact resistance and the 3D fit of the fuse in it, and heating from repeated trips.
- The holder, on a real part: the legs fit the footprint; which legs belong to each clip (the "Before first use" test); that the fuse enters through the
  wide-leg face as read from the drawing; how far it goes in and that its body clears the board; that the pushed-in fuse stays within the 5.8 mm height;
  that the body is centred on the legs (the drawing does not dimension it).
- The parts other than the IC and the MOSFETs were not checked against manufacturer datasheets (value, tolerance and rating are the supplier's description line), except R14's land pattern above.
- Wire pad footprints are stock KiCad (`SolderWire-1sqmm` for 18 AWG, hole 1.75 mm; `SolderWire-0.15sqmm` for the sense wires, hole 0.7 mm), not checked against the real wire.
- The temperature figures are IPC-2221 estimates, not measurements. Nothing has been built.
- JLCPCB's rotations for U1, Q1, Q2, D1, D2 (see "How to order").

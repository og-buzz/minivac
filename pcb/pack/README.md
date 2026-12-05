# pcb/pack: the pack board

One of three boards of the robot vacuum (see `../board/SPEC.md`, "Three boards"). It sits at the three 18650 cells round the fan and holds the
battery protector, so the pack is protected by itself, lead included. It is written in atopile 0.15.9 and built into KiCad 9.
48 footprints, 29 nets: the protector block (`protector.ato`, TI BQ7791501, two CSD17581Q5A, 4 mohm sense resistor, cell filters, balancing),
a soldered 15 A fuse (F1, Littelfuse 0451015.MRL) in the positive output, eight solder pads and six test pads, and two M3 holes. No microcontroller, no thermistor connector:
the protector's own NTC thermistor (R16, 0603) is on the board above the gap between the MOSFETs Q2 and Q1 (see "Thermistor and temperature cut-off"). The main board's separate charger thermistor on the middle cell is not on this board.
The board is laid out and routed (2026-12-03; review fixes, 2 oz copper, the soldered fuse, PCBWay's via and fiducial rules 2026-12-05): every part placed, all copper drawn by `layout_pack.py`, DRC 0 errors, manufacturing files in `fab/`.

Pictures: `layout_top.png` (top copper, top silkscreen, outline), `layout_bottom.png` (bottom copper, seen from the top, not mirrored),
`layout_3d.png` (KiCad's 3D view of the bare board: the part models are not in the repository).

## The board

- **Size:** 56.5 x 22.3 mm, 1 mm corner radius (1259 mm2), a plain rectangle. The robot's body has no place for it yet; the size is what the parts and the
  copper need, long and narrow to sit between the cells. Numbers in `outline_rect.py` (`W`, `H`, `HOLES`); `layout_pack.py` checks them.
  The 46 x 24 mm rectangle before was too small once the fuse holder came in; the holder is gone (2026-12-05) and the outline is unchanged: the room it freed went to the `PACK+` strip, the thermistor and the gate parts.
- **Stack:** 2 layers, FR-4 1.6 mm, **2 oz outer copper (70 um)** on both sides; see "Current". All surface-mount parts on the top side.
  Through-hole: the eight wire pads.
- **Holes:** h1 and h2, M3 (3.2 mm, not plated), at 4.2 / 11.0 mm and 52.95 / 11.0 mm from the top-left corner, between the two power wires of each end.
  No copper within 3.2 mm of a hole centre (rule areas), so a screw head up to 6.4 mm does not touch copper.
- **Where things are** (left to right; "top edge" is the edge with the sense pads):
  left end: `B+` (top corner) and `B-` (bottom corner), test pads `P+` and `P-`, hole h1 between them;
  along the top edge, left part: `S-`, `C1`, `C2`, `S+` in that order from the left (pads 1.2 mm from the edge), each with its 100 ohm input resistor right below it;
  middle: the cell-input capacitors, U1 (BQ7791501), its supply and configuration parts; below them the current path
  sense resistor R14, MOSFET Q2 (DSG), MOSFET Q1 (CHG) along the bottom edge, gate parts between U1 and the MOSFETs, gate test pads `GD` (left) and `GC` (right);
  right part: the fuse F1 (surface mount, 6.1 mm long) at the top, in the positive line, with copper round it and nothing else; below it the `OUT-` copper;
  right end: `OUT+` (top corner) and `OUT-` (bottom corner), test pads `O+` and `O-`, hole h2 between them.
- **Test pads** (1.5 mm square, top side, labelled): `P+` = `PACK+`, `P-` = `PACK-`, `O+` = `OUT+`, `O-` = `OUT-`, `GD` = `PROT_DSG_G` (Q2 gate),
  `GC` = `PROT_CHG_G` (Q1 gate). None is under another part; all can be reached with a probe.
- **Copper:** power by zones on both layers (see "Current"); signals 0.25 mm, supply, gate and sense lines 0.3 mm; vias 0.85 / 0.3 mm (pad / hole), 69 of them,
  and 0.7 / 0.2 mm in the five places where 0.85 does not fit; all tented (see "Design rules"). Through-hole power pads connect to the zones by thermal spokes (1.2 mm wide, 1.6 mm on the `PACK+` zones, 0.5 mm gap) because they are soldered by hand.
- **Fiducials** (since 2026-12-05; PCBWay's assembly machines read them): three 1.0 mm copper dots with a 2.0 mm solder-mask opening on the top side, `FID1` (36.0, 10.5), `FID2` (41.5, 13.5), `FID3` (48.0, 13.5) mm from the outline's top-left corner, in the free channel between the `OUT+` and `OUT-` copper. They are footprints without a net, excluded from the BOM and the placement files, and `layout_pack.py` draws them (table `FIDUCIALS`) with a rule area that keeps the pour 1.05 mm from each centre. Measured by the same script on the finished board: copper 1.38 mm or more from every centre (pads, tracks, vias), pour 1.10 mm or more, part outlines and silkscreen 2.10 mm or more, the edge 8.5 mm or more, the nearest screw-head circle (3.2 mm radius) 1.35 mm clear of the opening. The channel is only 2.5 mm high, so the three stand in a flat triangle (12.0 mm long, 3.0 mm high) rather than a tall L. The bottom side carries no parts and no fiducials.
- **Labels on the silkscreen:** the eight wire-pad names, the six test-pad names, U1 and F1. The other references are hidden (no room); the placement table
  in `layout_pack.py` and `netlist.md` give every part's place and nets.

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
The fuse F1 is a surface-mount part and stands 2.7 mm over the board; the wire pads' legs are trimmed flush with the underside after soldering so that they stand clear of the barrier and the cells.
Test pads: `PACK+`, `PACK-`, `OUT+`, `OUT-`, and the two MOSFET gates (`PROT_DSG_G`, `PROT_CHG_G`).

Current path. Positive line: `B+` pad, `PACK+`, the soldered fuse F1, `OUT+` pad (nothing else). Negative line: `OUT-` pad, CHG MOSFET Q1, DSG MOSFET Q2,
4 mohm sense resistor R14, `PACK-`, `B-` pad. The protector's own supply (RVDD, RHIB) hangs on `PACK+` before the fuse.

## The pack fuse: Littelfuse 0451015.MRL, soldered (since 2026-12-05)

The fuse was this part until 2026-12-03, then a blade fuse in a Keystone 3549-2 holder; on 2026-12-05 the holder was dropped (too big and too hard to buy) and the soldered fuse is back. The earlier choice was re-checked against the maker's datasheet
and kept: Littelfuse 0451015.MRL (NANO2 451 series, very fast acting, 15 A, 65 V, LCSC C44480), 6.10 x 2.69 x 2.69 mm ("2410"). It sits in the positive line where the holder was, F1 at (37.0, 6.0): pad 1 on `PACK+` (the protector's supply is taken before it, as before), pad 2 on `OUT+`.
Datasheet: Littelfuse, "NANO2 > Very Fast-Acting Fuse > 451/453 Series", revised 09/10/15, 4 pages (the copy linked from the JLCPCB record of C44480, read on 2026-12-05). Page numbers below are that file's.

| Requirement | The part | Datasheet |
|---|---|---|
| Surface mount, soldered | wire-in-air square surface-mount fuse, reflow soldered (260 C peak profile), moisture level 1 | pages 1, 3, 4 |
| DC voltage at least 16 V (pack 12.6 V full) | 65 V maximum voltage rating for 12, 15 and 20 A; the pack is 5 times under it | page 2, "Max Voltage Rating" |
| Interrupting at least 150 A at the pack voltage (short-circuit estimate 65 to 140 A) | 150 A at 65 VDC and 400 A at 32 VDC (the table's cell is shared by the 12, 15 and 20 A rows); both exceed 140 A, so the pack's 12.6 V does too | page 2, "Interrupting Rating" |
| Does not open on the protector's own short-circuit trip (about 14.5 A2s let through, from the review) | nominal melting I2t 97.82 A2s (at 8 ms): 6.7 times the let-through | page 2 |
| Carries what the protector passes indefinitely, up to about 10.5 A | 15 A less the maker's standard 25 % for continuous operation = 11.25 A at 25 C; the re-rating curve is a further factor, read off the graph: about 0.965 at 70 C (where the protector switches off), 0.945 at 85 C, 0.915 at 120 C; so 10.9 A at 70 C, 10.6 A at 85 C, 10.3 A at 120 C; 10.5 A is held to about 100 C ambient | page 3 (curve and its note), page 1 (opening time at 100 %: 4 hours minimum) |
| In stock at JLCPCB, machine-fitted | LCSC C44480, extended part; 22,160 in stock on 2026-12-05 (looked up with the JLCPCB parts server that day); $0.2484 each at 5 and up, $0.1874 at 50 and up | JLCPCB record |
| Footprint from the maker's land pattern | 6.86 mm over the pads, 2.95 mm between them, 3.15 mm across: pads 1.96 x 3.15 mm at +-2.455 mm | page 4, "Recommended pad layout" |

Why 15 A: it is the value chosen before and it fits the protector: the protector's second overcurrent threshold is 15 A nominal (12 to 18 A, 180 ms delay), and 18 A for 0.2 s must not open the fuse. The 8 ms I2t figure does not apply to a 0.2 s pulse
(18 A squared x 0.2 s = 65 A2s); for pulses that long the datasheet's time-current curve applies, and its opening-time table gives 4 hours minimum at 100 % and 20 s maximum at 200 % (12 to 20 A parts; page 1). The earlier note read the 15 A curve on page 3 at 18 A (120 %) as not opened
within the 100 s the plot covers; that reading was not repeated on 2026-12-05. A 12 A fuse would have 9 A continuous after the 25 % derating, below the 10.5 A the protector can pass, and the 20 A part (I2t 154 A2s, page 2) would sit above the protector's 18 A maximum trip and protect little.
Not slow: the part is very fast acting and no slow 15 A surface-mount fuse was found that does better. Repeated trips in a row heat the fuse and are not covered.

Dissipation, from the cold resistance of 3.7 mohm (measured at 10 % of rated current, 25 C; page 2): 18.5 mV and 0.09 W at 5 A; 39 mV and 0.41 W at 10.5 A (it rises as the fuse warms: UNVERIFIED how much). The datasheet's temperature curve is for the ambient: the fuse's own heating and the board's are not in it,
so the margin at 10.5 A (3 to 8 % at 70 to 85 C) is thin on paper; the fuse is at 70 % of its rating there, far from opening. The fuse's pads are 10.9 mm from Q1's body and 14.7 mm from R16's centre.
If the MOSFETs fail shorted the fuse is the only protection: the earlier note read about 0.1 s at 50 A off the graph (not repeated), and the interrupting rating covers the pack's short-circuit current.

**The footprint** (`parts/Littelfuse_0451015_MRL/Littelfuse_NANO2_451_2410.kicad_mod`) is redrawn by hand from the maker's pad layout; the supplier's footprint (2.91 mm square pads at +-2.33 mm) is not the maker's and is not used. The symbol is the supplier's, from the earlier commit; there is no 3D model.
The part is not made with `ato create part` (no network is used here); see NOTES.md.

**What stays live.** The fuse opens only the positive line between `B+` and `OUT+`. Everything on the cell side of it stays at the cells' voltage (up to 12.6 V) whenever the cells are connected, whether the fuse is whole or blown:
the `B+` pad, the `PACK+` copper, the `P+` test pad, the fuse's pad 1, the supply of U1 (R17, R5) and the `S+` sense line. When the fuse opens, the `OUT+` pad and the lead lose the cells; `OUT-` is the protector's switched negative and follows the protector, not the fuse.

**Replacing a blown fuse now means soldering.** There is no holder. Take the leads off in the reverse of the connecting order (`B+` first, see above) so that the `PACK+` side is dead, melt off the old fuse (both pads sit in large 2 oz copper areas: use hot air or a hot iron on each pad in turn and pre-heat the board),
and solder a new 0451015.MRL on the same pads. Find out why the fuse opened before fitting another (a failed MOSFET is the likely reason).


## Current

Current path. Positive line: `B+` pad, `PACK+` (the bottom-layer zone from the left end to the fuse; top-layer zones at the left end, along the top edge from the `S+` pad to the fuse, and at the fuse), the fuse F1 (pad 1 to pad 2),
`OUT+` (zones on both layers), `OUT+` pad. Negative line: `OUT-` pad, `OUT-` (zones on both layers, joined by 27 vias),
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
| `PACK+` | the notch round the C2/C5 ground via, bottom layer, near (8.7, 5.7) | 0 + 5.03 = 5.03 mm | 1.2 | 6.4 | 28 |
| `OUT+` | spokes of the `OUT+` pad, near (54.8, 4.8) | 3.08 + 4.65 = 7.73 mm | 0.4 | 2.3 | 10 |
| `OUT-` | right of Q1, under the CHG gate parts, near (29, 20) | 3.21 + 0 = 3.21 mm | 2.5 | 13.5 | 58 |
| `PACK-` | at the `B-` pad, near (4, 18) | 2.54 + 0 = 2.54 mm | 3.7 | 19.8 | 86 |
| `PROT_SNS_OUT` | the bridge from R14 pad 2 to the Q2 source pins, 1.4 mm long (straight cut) | 3.35 + 0 mm | 2.3 | 12.6 | 54 |
| `PROT_FET_MID` | between the two drain pad rows, 0.6 mm long (straight cut) | 5.40 + 0 mm | 1.1 | 5.7 | 25 |

The same widths in 1 oz copper would give 3.7, 20.1 and 87 C for `PACK+` at 5, 10.5 and 20 A (IPC-2221, recomputed on 2026-12-05); the 2 oz board runs cooler by a factor of three. `check_pack.py` fails (exit status 1) if `PACK+` is narrower than 5.0 mm
(10 mm in 1 oz terms; it was 4.0 mm until 2026-12-05, when the layout reached 5.03 mm), `OUT+` 7.0, `OUT-` 3.0, `PACK-` 2.0 mm, or a bridge's straight cut is under its limit (3.0 and 5.0 mm).
The `PACK+` copper resistance from the `B+` pad to the fuse's pad 1, by the same potential solution (0.1 mm grid, 2 oz): 1.36 mohm now (1.41 mohm to the holder clip before the fuse change).

Where the narrow places are, and why they stay as they are: `PACK+` must pass between the `S+`, `C2`, `C1`, `S-` pads (top edge) and the filter capacitor C2/C5's ground via at (9.35, 9.03), which sits 5.1 mm
below the sense pads' keep-out. The OUT+, OUT- and PACK- figures are set by the thermal spokes at the hand-soldered pads and by the part terminals; the spokes are 0.5 mm long, so the formula (for long conductors) overstates them.

**PACK+ route (changed 2026-12-05 after a layout review, and again the same day for the soldered fuse).** `PACK+` carries the whole load current between `B+` and the fuse. It crosses the cell-input filter on the bottom layer, in a strip below the sense pads
(5.15 mm or more by straight cuts): top edge of the strip 1.0 mm from the `S-`, `C1`, `C2` pads' copper (0.35 mm from `S+`, same voltage), bottom edge 0.50 mm from the one `PACK-` via of the filter (9.35, 9.03) and 1.0 mm from everything else.
The sense pads moved up to 1.2 mm from the edge (they were 1.35), which raised the strip's top edge by 0.15 mm. The narrow place of 4.23 mm at x 18.6 (the strip's lower edge stepped up from y 8.9 to 6.6 there, round the AVDD via and its bottom track, while the top edge stepped down at the `S+` pad) is gone:
the AVDD via on the left of U1's pins (19.3, 7.6) moved to the right of pin 2's pad (22.1, 7.08, under the IC body), so the step in the strip's lower edge is at x 21.4, 3.1 mm to the right of the notch corner at the `S+` pad; the bottom AVDD track runs 2.3 mm from that via under the VDD track to a second via at (24.4, 7.08), and a top track climbs to C1. The bump of the strip's lower edge at C1's old via (x 24.1 to 25.7, 4.3 mm wide) is gone too.
The narrowest section is now the notch round the C2/C5 ground via (x 8.4 to 10.3): 5.03 mm by the field method, 5.15 mm by a straight cut.
The fuse is now a surface-mount part at (37.0, 6.0) and the strip ends in its pad 1; the holder's big copper area, its vias and the `OUT-` clearance round it are gone (OUT+ copper now starts 1.0 mm to the right of the `PACK+` copper).

**Spacing of `PACK+` copper, measured on both layers** (zones, tracks, vias and pads; `check_pack.py` does not measure it; measured on 2026-12-05 after the fuse change by inflating the `PACK+` copper until it met the other copper, 0.01 mm steps): board edge 1.00 mm; `S-`, `C1`, `C2` copper (pads and tracks) 1.00 mm;
`OUT+` 1.00 mm; `OUT-` at least 3.0 mm (the fuse's place is gone; it was 1.05 mm); `PACK-` 1.00 mm on the top layer (0.77 mm before: R17's `PACK+` pad against the quiet-ground zone at C9's pad; cured by moving C9 0.25 mm down, the zone's top edge 0.25 mm down, and the `PACK+` via at (27.0, 4.2) 0.6 mm to the right)
and 1.00 mm on the bottom layer except 0.50 mm to the C2/C5 ground via (9.35, 9.03) (0.51 mm before; not cured: the strip there is 5.03 mm wide only because the notch is that shallow, and a 1.0 mm clearance would take the strip to 4.6 mm);
the `S+` pad and sense track (same voltage) 0.32 to 0.35 mm.

Thermal spokes at the hand-soldered pads (0.5 mm long): `B+` 2 top + 2 bottom spokes of 1.6 mm (the edge keep-out leaves room for two), `B-` 3 top + a 2.0 mm bottom track, `OUT+` and `OUT-` 3 + 3 of 1.2 mm.
The fuse's two pads are surface-mount and join the zones solidly (no spokes: it is machine-soldered).

Formula: IPC-2221, external layers, I = 0.048 x dT^0.44 x A^0.725 (I in A, dT in C, A cross-section in mil2), so dT = (I / (0.048 x A^0.725))^(1/0.44);
2 oz = 2.756 mil thick; where a neck has copper on both layers the current is split by width and the warmer layer is given.
The formula is for long conductors at steady state. The `PROT_SNS_OUT` and `PROT_FET_MID` sections are bridges 0.6 to 1.4 mm long between the
part's own terminals (R14's terminals are 3.18 mm wide, each MOSFET has three 0.7 mm source pins), so the parts, not the copper, limit them, and the
figure overstates the rise. The `PACK+` section is the one long neck.

**Copper weight: 2 oz** (decided 2026-12-05; the board is ordered in 2 oz outer copper). At 5 A no neck rises more than about 4 C; at 10.5 A (just under the protector's first threshold, continuous) 20 C at the worst
(`PACK-` at the `B-` pad's spokes; the figure is pessimistic, see above); in the 20 A fault the longest neck (`PACK+`) reaches about 28 C above ambient at steady state, far below the glass temperature of FR-4 (130 to 140 C).
2 oz needs the larger track, space and annular-ring figures in "Design rules".

## Protector layout (TI BQ77915 data sheet SLUSCU0L, section 12)

Rules quoted from 12.1 "Layout Guidelines" and how they are met:
- "1. Match SRN and SRP traces." The two sense lines leave R14 from the inner edges of its pads, into the 1.27 mm gap between them, and run up side by side
  (0.8 mm apart, 4.4 and 4.7 mm long) to the 100 ohm resistors R13 (SRP) and R12 (SRN), placed right above R14; from there SRP and SRN run side by side,
  0.65 mm apart, to pins 10 and 11, with C7 across them at the pins (Figure 10-8 filter). Total lengths 17.6 mm (SRP) and 15.6 mm (SRN).
- "2. RIN filters, VDD, AVDD filters, and the CVDD capacitor should be placed close to the device pins." C9 (VDD) is within 2 mm of pin 1; C1 (AVDD) is 4.7 mm from pin 2 since 2026-12-05 (it had to leave the `PACK+` strip; its supply line is a 0.3 mm track, 5.3 mm long from the pin's pad, 2.3 mm of it on the bottom layer, under the VDD track, between two vias at (22.1, 7.08) and (24.4, 7.08); the capacitor is not at the pin, the AVDD pin carries no current but the capacitor's charging).
  The cell-input filters: each 100 ohm resistor sits under its wire pad, its capacitors 3 to 9 mm from the pins, with the four filtered lines nested into
  pins 5 to 8 without crossing (VC5 and VC4 tied to VC3 at the pins). Not as close as the supply capacitors: the sense pads along the edge set the distance.
- "3. Separate the device ground plane (low current ground) from the high current path. Filter capacitors should reference to the low current ground path or device Vss."
  U1's ground pins and all its capacitors and resistors to `PACK-` sit on a quiet ground: a top-layer zone under U1 and a bottom-layer zone under the
  filters and U1, joined to the power `PACK-` at one point, the `B-` pad, by one 0.5 mm track, as Figure 12-1 says: "Connect the bottom device ground at BAT-.
  Use BAT- as the mutual point to connect high and low current path." (The netlist has one `PACK-` net; the split is in the copper.)
- "5. RGS should be placed near the FETs." R4 (DSG gate to source) sits about 2 mm from Q2's source pins; R3 and the zener D2 (CHG gate to source) next to Q1's gate.
- Items 4 and 6 are for stacked devices; not used here.
Also asked for: the sense wiring runs above the current path and crosses no power copper; the Kelvin lines sit in the gap between R14's pads, where no
current flows. Gate lines: CHG pin to Q1's gate about 6 mm (R1 with D1 in parallel, then the gate bus that also carries D2, R3 and `GC`);
DSG pin to Q2's gate about 15 mm through R2 and the bottom layer, because Q2's gate pin is in the corner boxed in by R14 and the power copper; `GD`
hangs on a 6.5 mm bottom-layer branch. The DSG gate is driven through 4.7 kohm, so the length adds no ringing worth naming.

## Design rules

Source (since 2026-12-05): PCBWay's capabilities page (https://www.pcbway.com/capabilities.html, read 2026-12-05; their figures and the sources are in `../PCBWAY.md`). For 2 oz outer copper on 2 layers: track and space at least 7 / 8 mil (0.178 / 0.203 mm), drill at least 0.20 mm (0.30 mm preferred; extra charge below 0.30 mm on the tolerances page and below 0.20 mm on the capabilities page), annular ring at least 0.15 mm (no 2 oz figure given).
The board's own rules are stricter than those: track and clearance 0.21 mm, via drill at least 0.20 mm, via annular ring at least 0.25 mm (the 2 oz figure of the JLCPCB help page that the first layout used).

Changed on 2026-12-05 for PCBWay: three vias had a 0.15 mm hole (PROT_DSG_G at 16.6 / 16.28, PROT_TS at 21.7 / 16.25, PACK- at 9.35 / 9.03). Every via is now 0.3 mm hole with a 0.85 mm pad (ring 0.275 mm) where DRC allows it (clearance 0.21 mm to the neighbouring copper), else 0.2 mm hole with a 0.7 mm pad (ring 0.25 mm).
Tried first: all 74 vias at 0.85 / 0.3; five failed DRC (clearance 0.14 to 0.206 mm against 0.21), so those five are 0.7 / 0.2: PACK- (9.35, 9.03), PACK- (18.0, 14.3), PROT_TS (21.7, 16.25), PROT_DSG_G (16.6, 16.28), PROT_DSG_G (7.3, 16.75). The other 69 are 0.85 / 0.3. Nothing else was moved: no part, no track, no zone outline; `check_pack.py` still passes (`PACK+` narrowest section 5.05 mm, was 5.03 mm; `OUT-` 3.28 mm; `PACK-` 3.08 mm), and R16 stays 1.46 mm (centre) and 1.00 mm (body) from the MOSFET bodies, measured again.
Earlier history: the first layout used JLCPCB's page (read 2026-12-03, 2 oz rows 2026-12-05): track and space 0.16 / 0.16 mm on the capabilities page and 8 mil (0.2032 mm) in the help article "JLCPCB Copper Weight" (the larger was used), annular ring "2 oz: 0.254 mm or above", via hole 0.15 mm minimum, copper to a routed edge 0.2 mm, non-plated hole 0.50 mm minimum, silkscreen line 0.15 mm, text height 1.0 mm, pad to silkscreen 0.15 mm, solder mask bridge 0.10 mm.
Edge, hole-to-hole, text and mask rules below keep those JLCPCB figures (PCBWay's were not read, `../PCBWAY.md`). Thermal spokes of 1.2 mm and the 0.3 mm zone clearance are above all the limits.

Set on this board (`layout_pack.py` writes them every run): in `layouts/default/default.kicad_pro` clearance 0.21 mm, track 0.21 mm,
via 0.7 mm / hole 0.2 mm (smallest used), via annular ring 0.25 mm, copper to edge 0.3 mm, hole to copper 0.25 mm, hole to hole 0.5 mm, text 1.0 mm high and 0.15 mm thick,
mask web 0.1 mm; net classes Default (0.21 / 0.25 mm, via 0.85 / 0.3) and Power (the six power nets; 0.21 / 0.5 mm, via 0.85 / 0.3; the clearance stays 0.21 mm because
`PACK-` reaches U1 pins that are 0.25 mm from their neighbours). In `layouts/default/default.kicad_dru`: plated-hole annular ring 0.2 mm, via annular ring 0.25 mm,
non-plated holes 0.5 mm or more, silkscreen 0.15 mm from pads. Power zones keep 0.3 mm from other copper. `kicad-cli pcb drc` reads both files. `check_pack.py` also lists the via sizes in use and exits 1 if a via is below a 0.20 mm hole or a 0.25 mm ring.

DRC (`kicad-cli pcb drc --severity-all layouts/default/default.kicad_pcb`, 2026-12-05, after the via and fiducial change): 0 errors, 0 unconnected items, 106 warnings, all `silk_overlap`:
- all 106: a footprint's own silk lies closer than 0.15 mm to its own pads (C0603 outlines of C1 to C9, the test pads' squares,
  the two diodes). The footprints are drawn so; JLCPCB clips silk from pads. Left. (KiCad's report names the wrong footprint for many of
  these, see NOTES.md; `python3 check_pack.py` sorts them by footprint.)
- Not flagged by KiCad, found by `check_pack.py`: Q1's pin-1 mark is 0.26 mm from the bottom edge (inside the board). Left.
- Not flagged by anything but `layout_pack.py`'s report: the courtyards of the four sense pads (S-, C1, C2, S+) reach 0.14 mm past the board edge since they moved 0.15 mm up (the pad copper is 0.35 mm from the edge). Left.
Fixed during the layout: labels over neighbouring outlines, U1's pin-1 mark over C1, the R14 reference over its pads (hidden), a test-pad label over C8.
Part outlines (courtyard where the footprint has one, its outline box otherwise): no overlaps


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
- **What it senses:** the board next to the MOSFETs, not the cells. R16 sits on the top side above the gap between the two MOSFET bodies (since 2026-12-05): its centre is 1.46 mm from Q2's body and 1.46 mm from Q1's, its body 1.00 mm from each (before: 1.05 mm from Q2's body and 7.6 mm from Q1's, centre to body); it reads the copper and air round both FETs, with the cells' temperature only through the leads and a mostly cool board. It is a protection of the board's own parts, not a cell-temperature protection.
  The robot therefore will **refuse to charge below 0 C and will switch the pack off below -20 C** (board temperature, in a cold room or a cold-soaked robot), and will stop charging above 50 C and switch off above 70 C at the MOSFETs. The main board has its own charger thermistor on the middle cell, which is a different sensor.
- **Where it sits and why there:** Q1 is the MOSFET that heats in the worse fault, so the thermistor must feel both FETs, not one. The two bodies are 0.8 mm apart (Q2 x 14.45 to 20.55, Q1 x 21.35 to 27.45, y 16.6 to 21.6) and the strip between them carries the load (`PROT_FET_MID`), so R16 stands above the gap, on the top side, at (20.95, 15.2), horizontal, pads TS (right, x 21.7) and `PACK-` (left, x 20.2). Measured by script on the finished board: centre to the nearest point of Q2's body (its F.Fab box) 1.46 mm, to Q1's 1.46 mm; R16's body (1.6 x 0.8 mm) to each 1.00 mm; its pads 0.97 mm. It does not touch the drain copper.
  To make room the gate resistors moved: R4 (15.0, 15.33) and R2 (18.15, 15.33) sit left of it, C6 0.115 mm up, and the DSG gate's via moved to (16.6, 16.28) (now 0.7 / 0.2 mm); R2 used to stand at the place R16 has now.
- **Routing:** no via is in a pad. The `PACK-` pad goes up and right by a 0.25 mm top track (2.6 mm) into the corner of the top quiet-ground zone at (21.75, 14.0). The TS pad has a 0.25 mm top track down to a small via (0.7 / 0.2 mm) at (21.7, 16.25), 0.245 mm from the MOSFET pads (the via is tented), and the bottom track (y 15.3, then up x 28.5) goes on to the via at (28.5, 10.5) that joins the top TS track to U1 pin 18 and R15 (the bottom track is 12.1 mm long, it was 19.4 mm to the old place). The bottom quiet zone gives way to the track.

## Rebuild

    export PATH="$HOME/.local/bin:$PATH"
    ato build                    # offline works: HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build
    python3 outline_rect.py      # outline, holes h1 h2 placed and locked, pad labels, aux origin
    python3 layout_pack.py       # rules, placement, tracks, vias, fiducials, zones, fill (removes and redraws all copper); prints the fiducial measurements
    python3 readback.py          # netlist.md from the board
    python3 check_pack.py        # narrowest copper per power net with IPC-2221 figures; silkscreen findings by cause
    python3 fab_pack.py          # fab/: Gerbers, drill, zip, BOM and CPL for JLCPCB; fab/pcbway/: zip, BOM and centroid for PCBWay
    kicad-cli pcb drc --severity-all layouts/default/default.kicad_pcb

What `ato build` does to the laid-out board (tested twice, see NOTES.md): it keeps every track, via and zone with its fill, and every footprint's place;
it resets the pad labels, the holes' locks and the auxiliary origin, and does not refill zones. `outline_rect.py` and `layout_pack.py` after it give back
the same board (compared item by item). `place_new.py` is not needed for this board any more: if the netlist gains a footprint, `layout_pack.py`
stops and names it; give it a place in `PLACE` (and routes) there.

Pictures: `kicad-cli pcb export svg --layers Edge.Cuts,F.Cu,F.Silkscreen --mode-single --page-size-mode 2 --exclude-drawing-sheet -o top.svg layouts/default/default.kicad_pcb`,
then `inkscape top.svg -o layout_top.png -w 1600 -b white` (bottom: `Edge.Cuts,B.Cu,B.Silkscreen`);
3D: `kicad-cli pcb render --side top --rotate "-35,0,20" --perspective --quality high --background opaque -w 1600 -h 900 -o layout_3d.png layouts/default/default.kicad_pcb`.

## How to order (PCBWay)

The board house is PCBWay. `fab/pcbway/` is written by `fab_pack.py` (through `../pcbway_fab.py`): `pack-gerber.zip` (the same files as `fab/pack-gerber.zip`), `pack-bom.csv` (32 parts on 17 lines: maker, maker part number, description, package, type, LCSC number for reference, "PCBWay to fit") and `pack-centroid.csv` (32 rows, all on the top side). PCBWay's figures and the places where this board falls short are in `../PCBWAY.md`.

- Board: upload `fab/pcbway/pack-gerber.zip`. 2 layers, FR-4, 1.6 mm, **outer copper 2 oz (70 um) on both sides** (choose it on the form; at 1 oz the narrow places run about three times hotter), any surface finish (lead-free HASL is enough), green mask, white silk. Size 56.5 x 22.3 mm. The board has no reserved place for an order number: take their removal option or let them place it.
- Assembly: top side only. Upload `fab/pcbway/pack-bom.csv` and `fab/pcbway/pack-centroid.csv` (KiCad's rotations unchanged, written 0 to 360, origin at the outline's top-left corner like the Gerbers). PCBWay's pages give no origin or rotation convention: **confirm the rotations in PCBWay's own placement review**, above all the polarised parts: U1 (BQ7791501PWR, TSSOP-24, pin 1), Q1 and Q2 (CSD17581Q5A, SON 5 x 6: the source pins and gate must land on the pads with the narrow pins, the drain tab on the big pad), D1 (1N4148WS, cathode) and D2 (MMSZ5246B, cathode). The resistors and capacitors have no polarity.
- All 32 parts are fitted by PCBWay, the fuse F1 (a surface-mount part) included. Nothing in the BOM was hand-fitted under JLCPCB. **Not in the files, solder by hand:** the eight wires (18 AWG for B+, B-, OUT+, OUT-; thin wire for S-, C1, C2, S+).
- **Size and panel: PCBWay makes the panel from the single-board files; nothing more is uploaded.** 56.5 x 22.3 mm is under PCBWay's 50 x 100 mm minimum for machine assembly, and PCBWay's pages say they panelise a single board for free (sources and what could not be confirmed: `../PCBWAY.md`, "Panels"). Steps on the order form:
  1. Upload `fab/pcbway/pack-gerber.zip` (the single board, not a panel) and enter 56.5 x 22.3 mm.
  2. Board type: choose "Panel by PCBWay" (the form also offers "Single pieces" and "Panel by Customer"; the assembly line needs a panel, so not "Single pieces"). Leave the break-away rails on: for assembly orders PCBWay adds two.
  3. In the remarks write: "Assembly panel by PCBWay from the single board (under 50 x 100 mm). Please separate with tab routing and stamp holes, tab gap 2 mm (not under 1.6 mm), not V-cut (the board has 1 mm corner radii). Put the tabs on the left and right (short) edges at mid height, 8 to 14 mm from the top edge, clear of the wire pads (the long edges carry the sense wire pads 0.35 mm from the edge and the MOSFETs 0.7 mm). Rails with three fiducials (1.0 mm, 2.0 mm mask opening) and 2 mm tooling holes. The board has its own three fiducials on the top side. Send the panel drawing for approval before production."
  4. Approve PCBWay's panel drawing: rail width (5 mm is their stated minimum for the edge), tab places, rotation of the boards in the panel (the placement file is for the single board; PCBWay applies the panel offsets).
  Parts near the edge, against PCBWay's figures (component body to edge at least 0.5 mm, to a V-cut 0.5 to 1.0 mm, pad to a V-cut 0.3 mm; hole to V-cut edge 1.0 mm): no surface-mount part is under 0.5 mm; the MOSFETs Q1 and Q2 are 0.70 mm from the bottom edge (pads 0.94 mm); the hand-soldered wire pads W3, W4, W7, W8 (C1, C2, S-, S+) are 0.40 mm (fab box) and 0.35 mm (copper) from the top edge; B-, OUT- and OUT+ (short edges, near the corners) are 0.9 mm. This is why the remark asks for tab routing, with the tabs at mid height on the short edges.
- `fab/gerber/` holds the same files as the zip, for review. The Gerber files carry KiCad's date, so each `fab_pack.py` run changes them a little.
- The JLCPCB set (`fab/pack-gerber.zip`, `fab/pack-bom.csv`, `fab/pack-cpl.csv`) is still written and works as before (2 layers, 2 oz, top-side assembly, check the rotations in JLCPCB's preview; F1, C44480, is an extended part there).

## Before ordering

1. **Order with 2 oz outer copper** (the copper figures above and the rules in "Design rules" are for 2 oz). PCBWay's 70 um row asks 7 / 8 mil (0.178 / 0.203 mm) for track and space: the board's tracks are at least 0.25 mm and its spacing at least 0.225 mm, so it meets it.
2. **Vias:** none is below PCBWay's 0.20 mm drill any more. 69 vias have a 0.3 mm hole (the preferred size); five have a 0.2 mm hole (at PCBWay's limit; the tolerances page lists an extra charge below 0.3 mm, the capabilities page below 0.2 mm: read the quote). The 2 oz plating on a 1.6 mm board makes 0.2 mm the hole to ask about, aspect ratio 8:1.
3. **Panel and fiducials:** the board is under PCBWay's assembly size minimum, so the order uses "Panel by PCBWay" (see "How to order"); that route and PCBWay's rails, fiducials and tooling holes were read on PCBWay's pages, not tried on the order form. The board's own three top-side fiducials are in the Gerbers; whether PCBWay wants them at 1.7 mm mask opening (their assembly page) or 2.0 mm (their design page: no copper or silk in the clear zone) is not settled, the board has 2.0 mm.
   Tab routing and stamp holes break into the board edge, where the copper comes to 0.3 mm (the rule used): ask PCBWay to show the tab places before production.
4. Rotations in PCBWay's review (above), and that F1 sits on its two pads.
5. Stock and price at PCBWay's quote; maker names come from the part files (as LCSC shows them). The thermistor's maker name (KUU, R16) is the one in LCSC's picture file names, unverified.

## Before first use

1. After assembly, with the cells and the lead disconnected, measure `B+` to `OUT+` (or the `P+` and `O+` test pads): a closed circuit of a few milliohm (the fuse's 3.7 mohm plus about 1.4 mohm of copper; an ordinary meter shows a short). Open means the fuse is missing, not soldered or blown.
2. Read the marking on the fuse body ("15" and the maker's mark) before it is soldered, if it is fitted by hand.
3. The checks in `../board/SPEC.md` "Leads between the boards and to the pack" (XT30 polarity on the lead).

## Status

Done and checked here: placement and routing by script, DRC (0 errors, 0 unconnected), netlist unchanged (`netlist.md` equal to `main`'s), the script
reproduces the board, fab files written, pictures looked at.

Changed in `parts/` (allowed for this one part): R14's footprint, `parts/YAGEO_PA2512FKF7W0R004E/RES-SMD_L6.4-W3.2-A.kicad_mod`, pads moved to Yageo's
recommended land pattern for 1 to 4 mohm in size 2512 (PA series data sheet, Fig. 9 and Table 6, as read by the footprint audit; not re-read here):
two pads 3.05 x 3.68 mm on centres +-2.16 mm (1.27 mm gap, 7.37 mm overall), from 3.0 x 3.4 mm on +-2.55 mm. Pad names and layers unchanged; its silk (two 0.15 mm lines, 0.185 mm clear of the pads) and courtyard (0.25 mm outside pads) were redrawn round the new pads on 2026-12-03.

Unverified:
- Everything in `protector.ato`'s comments marked UNVERIFIED is still so. The protector's circuit is unchanged from the main board's, except that its two connectors became pads (nets identical).
- The fuse's warm voltage drop and self-heating at 10.5 A (the datasheet gives the cold resistance only, and its temperature curve is for the ambient, not for the fuse's own rise), the time-current readings (not repeated in the 2026-12-05 change), and heating from repeated trips.
- The fuse's footprint is drawn from the maker's pad layout (datasheet page 4) and has no 3D model; the solder joints have not been seen on a real board. The datasheet's interrupting-rating cell is shared by the 12, 15 and 20 A rows (read as applying to 15 A); JLCPCB's record gives 50 A, which is the maker's 125 V figure for other ratings.
- The parts other than the IC and the MOSFETs were not checked against manufacturer datasheets (value, tolerance and rating are the supplier's description line), except R14's land pattern above.
- Wire pad footprints are stock KiCad (`SolderWire-1sqmm` for 18 AWG, hole 1.75 mm; `SolderWire-0.15sqmm` for the sense wires, hole 0.7 mm), not checked against the real wire.
- The temperature figures are IPC-2221 estimates, not measurements. Nothing has been built.
- The thermistor R16 (see "Thermistor and temperature cut-off"): the trip temperatures are the datasheet's for a 103AT with a 10 kohm pull-up, checked against the maker's R-T table by arithmetic only; the real trip points were not measured, the part's B value and 5 % tolerance move them by a degree or two (the maker gives 1.4 to 2.3 C of temperature tolerance over the range used), and the temperature seen is the board's next to Q2, not the cells'.
- The rotations of U1, Q1, Q2, D1, D2 in PCBWay's placement review (see "How to order").

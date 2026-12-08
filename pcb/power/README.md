# POWER board (cable version)

Trial split of the main board: see `../SPLIT.md` (partition, cable joins, feasibility). Placed and routed on 4 layers; not
ordered.

- `main.ato` (module `App`): the pack input, pack monitor, charger and power path, USB-C input, the 3.3 V and 5 V regulators,
  the motor fuse, the fan fuse and power connector, the top of the VSYS divider, the power test pads, the cable connectors J20
  (seam A, power cable to DRIVES) and J21 (seam C, flat cable to CONTROL), holes and fiducials. Instance names as in
  `../board/main.ato`, so every part keeps its address and designator.
- `regulator_3v3.ato`, `regulator_5v.ato`, `pack_input.ato`, `monitor.ato`, `charge_input.ato`, `charger.ato`: copies of the
  modules in `../board/`, unchanged. `power_feeds.ato`: the motor fuse (from `motor_drive.ato`) and the fan fuse, fan power
  connector and its 10 uF (from `fan_io.ato`), moved with their comments.
- `parts/`: copies of the part folders of `../board/parts/` that these modules use (sources and licences in
  `../board/parts/README.md`), `parts.ato` (hole, test pad, XT30, fiducial), `cable_parts.ato` (Micro-Fit and box headers; the
  2.00 mm header of seam C has a footprint drawn from the maker's drawing, `XDJN200-2-10-W_2x10_P2.00mm_Horizontal.kicad_mod`).
- `layout_power.py`: places every part (engine `../control/splitlib.py`), outline, holes, fiducials, the inner planes (In1
  ground, In2 VSYS), PCBWay rules and net classes, then draws all copper (engine `../control/splitroute.py`), checks, DRC,
  pictures. Holds the charger layout rules C1..C5.
- `layout_routed.json`: the stored routing (the autorouter's tracks and vias, board-local mm, one record per line); the script
  draws it again on every run, so no autorouter is needed to rebuild the board.
- `layout_power.png` (top: tracks, vias, pads; the pours are left out of the picture) and `layout_power_bottom.png` (bottom,
  seen from the top).
- `escape_U2.png`: worst-case fan-out of the charger's 0.4 mm QFN at the PCBWay rules (`../control/escape_trial.py`).

## Running

Build offline as in `../board/NOTES.md` (`HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build`, twice after
a netlist change), then:

    python3 layout_power.py                    # place, draw the copper, checks, DRC, pictures; exit 1 on a DRC error or
                                               # an unconnected item (--no-pictures skips the pictures)
    python3 layout_power.py autoroute DIR      # Freerouting (offline wrapper only) on a copy in DIR, outside the repository,
                                               # -> layout_routed.json; then run the line above
    python3 layout_power.py autoroute DIR --reuse   # read DIR's session file again, no router run
    python3 layout_power.py adopt              # after routing by hand in KiCad: store the board file's copper in
                                               # layout_routed.json (refused if a part is not where the script puts it)

`python3 layout_power.py --trial --size 80x48` still tries another outline (placement only) and leaves the board file alone.
Outline 76 x 46 mm, to be ordered "Panel by PCBWay" (`../SPLIT.md`, section 4).

## Copper (state of 2026-12-08)

Four layers. F.Cu carries the parts, the power copper and most of the routing; In1 is solid ground and In2 the VSYS plane,
neither crossed by any track; B.Cu carries the rest of the routing and a ground pour. Copper 1 oz outside (PCBWay plates
18 um base copper to 35 um), 1 oz inside (the least PCBWay lists for 4 to 10 layers, `../PCBWAY.md`). Drawn in this order:

1. by script (`charger_copper()` and `feeds_copper()` in `layout_power.py`), locked: the charger's power stage and the fan-out
   of its left-side pins (C1..C5 in the script), the pack path (XT30, shunt, Q1), USB-C to its fuse, the motor and fan feeds,
   each regulator's input loop and switch node, the SYS island at pin 25 with C24 and C19, C20's VSYS pour with two vias, a
   ground via beside every ground pad that the routing would leave without one (`GND_VIAS`), ground blocks on B.Cu under the
   charger's switch nodes and inductor and under both regulator inductors, and a ground block on top round the charger
   inductor L2;
2. the stored routes: Freerouting 2.6.0, 12 passes, optimizer off, layer costs F.Cu 1, B.Cu 2, inner layers 100, via 30 (the
   line `source` in `layout_routed.json` has the whole command). Two hand edits after the run: a 0.01 mm long VMOT stub
   removed and three ground links widened from 0.2 to 0.3 mm (the ground class). On 2026-12-08, after L2, C19, C24, C85, TP1
   and TP24 moved, the stored copper round them was edited by hand and stored with `adopt`: the router's short stubs inside
   the old charger pours and the links of the moved parts removed (92 segments, 5 vias), TP1's, TP24's and C85's links drawn
   again (12 segments, 1 via);
3. ground pours on both outer layers, solid on pads, and ground stitching vias on a 2.5 mm grid wherever a via fits inside
   the ground copper of both layers.

Net classes (what the router may use; the power currents run in the drawn copper of the next table):

| Class | Nets | Track | Via | Clearance |
|---|---|---|---|---|
| Switch | CHG_SW1, CHG_SW2, AON_SW, V5_SW | 0.25 mm | 0.6 / 0.3 | 0.2 mm |
| Power | VSYS, VBUS, VBUS_RAW, PACK+, BAT, CHG_BAT_IC, CHG_PMID, VMOT, VFAN, +3V3_AON, +5V_VIS, CHG_VBUS_SNUB | 0.3 mm | 0.6 / 0.3 | 0.152 mm; 0.2 mm round every drawn pour |
| Ground | GND | 0.3 mm | 0.6 / 0.3 | 0.152 mm |
| Default | the rest (signals, settings, readings) | 0.2 mm | 0.6 / 0.3 | 0.152 mm |

The power paths, each at its narrowest copper. Temperature rise by IPC-2221, outer layer, 1 oz, for a track of that width; the
figure is for a long track and overstates the short necks between wide copper (marked "neck"); nothing was measured. (U):
current unverified, from the design notes.

| Path | Copper | Current | Rise |
|---|---|---|---|
| Pack: XT30 J3 to the shunt (PACK+) | top pour 3.7 mm | 6 A system load (U); 7 A the pack protector's first trip (OCD1); 15 A the pack fuse | 9 C; 13 C; 75 C at 15 A (a fault, until the protector or the fuse opens) |
| Shunt to Q1 (BAT) | top pour 3.4 mm | as above | 11 C; 15 C at 7 A; 34 C at 10 A |
| Q1 to U2's BAT pins (CHG_BAT_IC) | top pour 1.9 mm, 3 mm long (neck) | 6 A, the charger's power-path rating (on battery the system runs through it) | 28 C (0.8 mohm, 29 mW) |
| U2's SYS pin 25 to the In2 plane (VSYS) | 1.4 mm for 1.1 mm (neck), then a pour with 9 vias | 6 A (U) | 46 C for a long 1.4 mm track; 0.67 A per via |
| In2 to the motor fuse F2 and the fan fuse F3 (VSYS) | 4 vias at each fuse | 2.3 A; 3 A (5 A fuses) | 0.58 A, 0.75 A per via; 1.25 A per via at 5 A |
| Motor feed: F2 to J20 (VMOT) | 3 vias, B.Cu 2.0 mm | 2.3 A; 5 A (fuse, fault only) | 2.9 C, 0.77 A per via; 17 C, 1.7 A per via |
| Fan feed: F3 to J18 (VFAN) | top pour 3.2 mm | 3 A; 5 A for 1 s at start (U) | 2.5 C; 7.9 C |
| Charger switch nodes CHG_SW1, CHG_SW2 to L2 | top pours 1.3 mm for 6.0 mm (SW2 6.5 mm); at the pin 0.55 mm for 1.25 mm (neck; the pin itself is 0.2 mm) | 3.3 A (U); 5 A the charger's switch limit (5.1 A rms worst buck) | 13.5 C; 35 C at 5 A |
| CHG_PMID (input side of the charger) | top pour 1.7 mm; at pin 29 0.25 mm for 0.45 mm (the pin's width) | 3.3 A, the input limit | 8.7 C |
| VBUS: fuse F1 to U2 | top pour, 1.35 mm at its narrowest | 3.3 A | 12.7 C |
| VBUS_RAW: USB-C J1 to F1 | front pins: top pour 3.6 mm; rear pins: 0.5 mm on top (1 mm long), 1.0 mm on B.Cu, two vias at each end | 3.3 A; half of it by the rear pins (U) | 2.5 C; 13.5 C (neck) and 4.3 C, 0.83 A per via |
| +3V3_AON, +5V_VIS | class 0.3 mm | 0.5 A, 0.4 A (regulator design points) | 2.1 C, 1.2 C |
| AON_SW, V5_SW | 0.3 mm at the pin, 0.5 mm to the inductor | 0.6 A peak (U) | 3.1 C, 1.4 C |

Vias: 0.6 / 0.3 mm everywhere (PCBWay's smallest standard; no via in or touching a pad). With 20 um plating (assumed, inside PCBWay's
stated 18 to 25 um; 18 um gives 1.5 A and 0.74 A, 25 um 1.9 A and 0.95 A) IPC-2221 gives about 1.6 A per via for 10 C with its outer-layer constant and 0.8 A
with the inner one; the drawn copper keeps 1 A per via or less at the design currents. The exceptions are faults and pulses:
the motor feed at 5 A (until F2 opens) and the fan's 5 A start pulse.

### Charger (BQ25798, U2)

- Switch nodes: CHG_SW1 (pin 28) and CHG_SW2 (pin 26) go straight back to L2 on the top layer, 0.2 mm apart behind ground pin
  27, with the SYS copper left of them and the PMID copper right; no part in that corridor. Round L2's body on top a ground
  block keeps every other track away; under them, on B.Cu, a ground block (x 29.6 to 38.4, y 19.9 to 35.6) that the router
  treats as copper; In1 solid ground, In2 the VSYS plane. Checked on the built board: the only other copper in the bottom
  block is the two bootstrap return links (nets CHG_SW1 and CHG_SW2 themselves, from C11 and C12) and the nine VSYS vias of
  the SYS copper at its left edge; inside L2's outline only CHG_SW1 and CHG_SW2; no track on In1 or In2. The 3.3 V and 5 V
  regulators' inductors L1 and L3 have the same bottom ground block, with nothing in it; on top only their own switch node
  and output run inside their outlines. L2 stands 3.2 mm further back since 2026-12-08 (room for C19 at pin 25, below), so
  the switch-node pours are longer: 15.6 and 14.9 mm2 of fill for SW1 and SW2 (11.5 and 11.4 before).
- Ground: U2 has no exposed pad; its ground pins 10, 11 and 27 are joined on the top layer under the body and go to In1 by
  five vias there (no via on any pad: PCBWay's rule keeps via copper 0.152 mm from every pad; five is all that fit beside
  the pads, the SW2 bootstrap link and the STAT line on B.Cu). A review's estimate of 0.75 A rms per via with the three vias
  of before (2.25 A in all; not measured) becomes 0.45 A per via, against about 0.8 A for 10 C (the inner-layer figure in
  "Vias" above). That island cannot reach the PMID and SYS capacitors on top: signal pins close it on three sides and SW1
  and SW2 run 0.2 mm apart round pin 27, so the capacitors' grounds meet it through In1. The PMID and SYS 0.1 uF (C16, C24)
  have two ground vias each, the SYS 10 uF C19 three (its ground pad joined on top to C9's). Every ground pad of the
  board's surface-mount parts (62) has a ground via within 1.9 mm of its centre (38 within 1.2 mm), except USB-C J1's four
  ground pins (3.0 mm), whose shell pins, through-hole, are in the planes beside them.
- SYS (pin 25, DS 8.4.1 rule 1): from the pin the VSYS copper (1.4 mm at its neck) opens into an island left of SW2. On it,
  first the 0.1 uF C24 (turned across the island, VSYS pad toward the pin, 2.7 mm from it, pad centre to pin centre), then
  the 10 uF C19 behind it (VSYS pad 4.1 mm from the pin), its ground pad toward L2. Of the nine vias to the In2 plane,
  eight sit in two columns left of C19 and one between C24 and C19; none between the pin and C24. C19's ground goes to In1
  through three vias and from there to U2's five ground vias, 8.5 to 10.4 mm away; no top-layer path is possible (SW2 lies
  between). Until 2026-12-08 C24 sat 1.9 mm from the pin and the nearest 10 uF (C19, right of
  L2) 10.4 mm.
- Setting pins (C5): Q1's gate pad leaves 2.7 mm beside U2's left pins. NTC, ILIM and BATP go down to B.Cu at once (three
  vias in front of the pins) and run left under the setting parts; BTST2 goes to C12 just in front, whose CHG_SW2 end goes
  back under U2 to the SW2 copper on B.Cu; PROG and INT run straight forward to R12 and R10. None of these runs under the
  switch nodes or L2. BTST2 swings with SW2, and TI's rule 7 keeps BATP and TS away from the switch nodes: BATP (pin 18) and
  PROG (pin 20) sit either side of BTST2 (pin 19) at 0.4 mm pitch, so they run 0.2 mm from it along the pads. Measured on the
  F.Cu tracks (from the pin centres), length at a gap under 0.25 mm to BTST2 or SW2 copper: BATP 0.95 mm (1.20 before
  2026-12-08; it now turns away 0.55 mm beyond the pad end), PROG 3.6 mm (5.4: BTST2's line forward moved 0.2 mm away, now
  0.4 mm from PROG's, the rest is along the pads and beside C12, 0.23 mm). Three times the gap is not reachable without
  moving C12 nearer the ILIM via. PROG sets the power-up defaults (`charger.ato`); that it is read only before the converter
  starts was not checked in the DS.

### Results of `python3 layout_power.py`

- 123 pad-to-pad connections in 59 nets (ground and VSYS, the planes, left out), all routed: DRC 0 unconnected items,
  0 errors, 7 warnings, all from the footprints' silkscreen and library: `silk_overlap` 2 (J21's and R15's silkscreen),
  `silk_over_copper` 2 (J2's silkscreen over copper; the board house clips silkscreen off pads), `silk_edge_clearance` 2
  (J1's silkscreen past the right edge: the USB-C receptacle overhangs the edge by design), `lib_footprint_mismatch` 1 (J1's
  footprint differs from the library copy);
- copper: 824 track segments (F.Cu 664, B.Cu 160, none on In1 or In2), 336 vias (260 ground, of them 183 stitching; 76 of
  other nets), 24 zones; of these the stored routes are 708 segments and 69 vias;
- the ground plane In1 is one piece of 2961 mm2 (85 % of the board) plus seven pieces of about 1 mm2 between J21's pin rows,
  each on a ground pin of J21;
- tracks narrower than their class: none; placement checks: 0 problems; `../control/split_equiv.py`: RESULT: equal (the
  netlist is unchanged).

Parts moved since the placement stage (88 of 105; the placement stage let the search place most small parts, now the script
fixes them where the copper meets them): the charger's setting parts in two rows left in front of U2, its BTST2 capacitor at
the left-side pins, Q1 turned 180 degrees beside U2's BAT pins with the BAT capacitors behind it, the pack monitor U3 with
its filter behind the shunt, both regulators to the rear edge (3.3 V left, 5 V right) with their small parts round them, the
USB-C fuse F1, clamp and CC resistors, the charger LED and its resistor, and the test pads. Connectors, holes, fiducials and
the outline did not move.

## Open

- The currents marked (U), above all the system load (6 A) and the charge current: at 5 A of switch current the switch-node
  copper gives 35 C by IPC-2221 and the BAT_IC neck 28 C at 6 A; both are short necks between wide copper and the figures
  overstate them, but nothing was measured. A charge current of 3 A or less keeps the switch nodes near 13 C.
- Via plating thickness: 20 um assumed, PCBWay states a range of 18 to 25 um. The 4-layer stackup is in the board file (`../PCBWAY.md`, "Stackup written into the three split boards"); which build PCBWay makes is unconfirmed.
- The silkscreen warnings (J21 and R15, J2) are left; J1's ground pins rely on its shell pins for the way to the planes.
- SYS capacitors at pin 25 (2026-12-08): what it cost. L2 had to go 3.2 mm back, not 1.5: with C24 kept at the pin, the
  part boxes (C9, Q1 and U2 round the island; C24 0402 1.65 x 2.39 mm, C19 1206 2.83 x 5.77 mm) only fit one behind the
  other. C24 moved 0.8 mm further from the pin. The switch-node copper grew by a third (22.8 to 30.5 mm2). C85 (5 V output
  22 uF) went 1 mm right and 0.7 mm forward, and TP1 and TP24 1.4 mm back, to make room behind L2. Beside C24's ground pad
  the SYS copper is 1.8 mm wide (2.5 mm before); its narrowest point is still the 1.4 mm neck at the pin. Putting C24 beside
  C19 instead needs C8 and C9 0.85 mm further left, which narrows the BAT pour from 3.4 to 2.6 mm; not done. Not measured:
  the SYS ripple in boost mode.
- C10, the 47 nF at BATP that `charger.ato` puts at the pin, stays 11 mm away beside R6 (2026-12-08, tried). The one free
  place for its box (2.39 x 1.64 mm) within 3 mm of pin 18, at (30.0, 17.9), lies on the BATP, BTST2, PROG and INT lines
  leaving pins 18 to 21 at 0.4 mm pitch; it needs that fan-out redrawn. The next free place, on the BATP line 4.1 mm from
  the pin at (28.1, 16.65), builds clean, but its ground pad gets no via nearer than 4.0 mm: the bottom layer there carries
  NTC, ILIM and BATP (y 15.25, 15.85, 16.75) and the top INT, ILIM and SDRV with their vias, so the ground return is a
  narrow strip of top pour. Beside R6 it has its own ground via 0.8 mm from the pad; left there.
- Regulator inputs: since 2026-12-08 each regulator's first 10 uF sits on its VIN copper, C2 5.4 mm from U1's VIN pin 3
  and C81 4.8 mm from U15's (the designators swapped with the SYS capacitors C22 and C23, whose places these were; no copper
  changed; before, C2 was 29.0 mm and C81 13.2 mm away). The second ones are still far: C3 31.5 mm, C82 14.3 mm.

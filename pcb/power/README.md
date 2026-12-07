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

## Copper (state of 2026-12-06)

Four layers. F.Cu carries the parts, the power copper and most of the routing; In1 is solid ground and In2 the VSYS plane,
neither crossed by any track; B.Cu carries the rest of the routing and a ground pour. Copper 1 oz outside (PCBWay plates
18 um base copper to 35 um), 1 oz inside (the least PCBWay lists for 4 to 10 layers, `../PCBWAY.md`). Drawn in this order:

1. by script (`charger_copper()` and `feeds_copper()` in `layout_power.py`), locked: the charger's power stage and the fan-out
   of its left-side pins (C1..C5 in the script), the pack path (XT30, shunt, Q1), USB-C to its fuse, the motor and fan feeds,
   each regulator's input loop and switch node, a ground via beside every ground pad that the routing would leave without one
   (`GND_VIAS`), ground blocks on B.Cu under the charger's switch nodes and inductor and under both regulator inductors, and a
   ground block on top round the charger inductor L2;
2. the stored routes: Freerouting 2.6.0, 12 passes, optimizer off, layer costs F.Cu 1, B.Cu 2, inner layers 100, via 30 (the
   line `source` in `layout_routed.json` has the whole command). Two hand edits after the run: a 0.01 mm long VMOT stub
   removed and three ground links widened from 0.2 to 0.3 mm (the ground class);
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
| Charger switch nodes CHG_SW1, CHG_SW2 to L2 | top pours 1.3 mm for 2.8 mm; at the pin 0.55 mm for 1.25 mm (neck; the pin itself is 0.2 mm) | 3.3 A (U); 5 A the charger's switch limit (5.1 A rms worst buck) | 13.5 C; 35 C at 5 A |
| CHG_PMID (input side of the charger) | top pour 1.7 mm; at pin 29 0.25 mm for 0.45 mm (the pin's width) | 3.3 A, the input limit | 8.7 C |
| VBUS: fuse F1 to U2 | top pour, 1.35 mm at its narrowest | 3.3 A | 12.7 C |
| VBUS_RAW: USB-C J1 to F1 | front pins: top pour 3.6 mm; rear pins: 0.5 mm on top (1 mm long), 1.0 mm on B.Cu, two vias at each end | 3.3 A; half of it by the rear pins (U) | 2.5 C; 13.5 C (neck) and 4.3 C, 0.83 A per via |
| +3V3_AON, +5V_VIS | class 0.3 mm | 0.5 A, 0.4 A (regulator design points) | 2.1 C, 1.2 C |
| AON_SW, V5_SW | 0.3 mm at the pin, 0.5 mm to the inductor | 0.6 A peak (U) | 3.1 C, 1.4 C |

Vias: 0.6 / 0.3 mm everywhere (PCBWay's smallest standard; no via in or touching a pad). With 20 um plating (assumed;
PCBWay's plating thickness was not read) IPC-2221 gives about 1.6 A per via for 10 C with its outer-layer constant and 0.8 A
with the inner one; the drawn copper keeps 1 A per via or less at the design currents. The exceptions are faults and pulses:
the motor feed at 5 A (until F2 opens) and the fan's 5 A start pulse.

### Charger (BQ25798, U2)

- Switch nodes: CHG_SW1 (pin 28) and CHG_SW2 (pin 26) go straight back to L2 on the top layer, 0.2 mm apart behind ground pin
  27, with the SYS copper left of them and the PMID copper right; no part in that corridor. Round L2's body on top a ground
  block keeps every other track away; under them, on B.Cu, a ground block (x 29.6 to 38.4, y 19.9 to 32.4) that the router
  treats as copper; In1 solid ground, In2 the VSYS plane. Checked on the built board: the only other copper in the bottom
  block is the two bootstrap return links (nets CHG_SW1 and CHG_SW2 themselves, from C11 and C12) and the nine VSYS vias of
  the SYS copper at its left edge; inside L2's outline only CHG_SW1 and CHG_SW2; no track on In1 or In2. The 3.3 V and 5 V
  regulators' inductors L1 and L3 have the same bottom ground block, with nothing in it; on top only their own switch node
  and output run inside their outlines.
- Ground: U2 has no exposed pad; its ground pins 10, 11 and 27 are joined on the top layer under the body and go to In1 by
  three vias there (no via on any pad: PCBWay's rule keeps via copper 0.152 mm from every pad). Every ground pad of the
  board's surface-mount parts (62) has a ground via within 1.9 mm of its centre (35 within 1.2 mm), except USB-C J1's four
  ground pins (3.0 mm), whose shell pins, through-hole, are in the planes beside them.
- Setting pins (C5): Q1's gate pad leaves 2.7 mm beside U2's left pins. NTC, ILIM and BATP go down to B.Cu at once (three
  vias in front of the pins) and run left under the setting parts; BTST2 goes to C12 just in front, whose CHG_SW2 end goes
  back under U2 to the SW2 copper on B.Cu; PROG and INT run straight forward to R12 and R10. None of these runs under the
  switch nodes or L2.

### Results of `python3 layout_power.py`

- 123 pad-to-pad connections in 59 nets (ground and VSYS, the planes, left out), all routed: DRC 0 unconnected items,
  0 errors, 7 warnings, all from the footprints' silkscreen and library: `silk_overlap` 2 (J21's and R15's silkscreen),
  `silk_over_copper` 2 (J2's silkscreen over copper; the board house clips silkscreen off pads), `silk_edge_clearance` 2
  (J1's silkscreen past the right edge: the USB-C receptacle overhangs the edge by design), `lib_footprint_mismatch` 1 (J1's
  footprint differs from the library copy);
- copper: 902 track segments (F.Cu 744, B.Cu 158, none on In1 or In2), 339 vias (264 ground, of them 192 stitching; 75 of
  other nets), 22 zones; of these the stored routes are 788 segments and 73 vias;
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
- Via plating thickness (20 um assumed) and PCBWay's default 4-layer stackup were not read.
- The silkscreen warnings (J21 and R15, J2) are left; J1's ground pins rely on its shell pins for the way to the planes.
- `../SPLIT.md` still describes POWER at the placement stage (section 5) and the earlier charger plan in section 8 (C2: a
  ground tongue between SW1 and SW2 to two vias; C5); the script's C1..C5 are what is built.

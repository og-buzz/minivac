# DRIVES board (the board over the drive motors; cable version)

Trial split of the main board: see `../SPLIT.md` (partition, cable joins, feasibility). Placed and routed on 2 layers; not
ordered.

- `main.ato` (module `App`): the motor drive block (instance `mot`) and the cable connectors J22 (seam A, power cable from
  POWER: VMOT, GND) and J23 (seam B, flat cable to CONTROL), holes and fiducials.
- `motor_drive.ato`: the module of `../board/motor_drive.ato` without the motor fuse (now on POWER) and without the encoder
  lines' series resistors and clamps (now on CONTROL, `../control/encoder_clamps.ato`), and with a fourth channel for a side
  brush (`SideBrushChannel`, `ch_s`, `j_side`; may be left unfitted); everything else unchanged.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `cable_parts.ato`
  (Micro-Fit and IDC box headers, hand-made), `UNI_ROYAL_0603WAF2941T5E/` (hand-made, the side brush's 2.94 kohm).
- `layout_drives.py`: places every part (engine `../control/splitlib.py`), outline, holes, fiducials, the bottom ground plane,
  PCBWay rules and the net classes, then draws all copper (engine `../control/splitroute.py`), checks, DRC, pictures.
- `layout_routed.json`: the stored routing (the autorouter's tracks and vias, board-local mm, one record per line); the script
  draws it again on every run, so no autorouter is needed to rebuild the board.
- `layout_drives.png` (top: tracks, vias, pads; the pours are left out of the picture) and `layout_drives_bottom.png` (bottom,
  seen from the top: the jumps under the ground plane and the vias).

## Running

Build offline as in `../board/NOTES.md`, then:

    python3 layout_drives.py                    # place, draw the copper, checks, DRC, pictures; exit 1 on a DRC error or
                                                # an unconnected item
    python3 layout_drives.py autoroute DIR      # Freerouting (offline wrapper only) on a copy in DIR, outside the repository,
                                                # -> layout_routed.json; then run the line above
    python3 layout_drives.py autoroute DIR --reuse   # read DIR's session file again, no router run
    python3 layout_drives.py adopt              # after routing by hand in KiCad: store the board file's copper in
                                                # layout_routed.json (refused if a part is not where the script puts it)

`python3 layout_drives.py --trial --size 75x46` still tries another outline (placement only) and leaves the board file alone.
Outline 71 x 44 mm, to be ordered "Panel by PCBWay" (`../SPLIT.md`, section 4).

## Copper (state of 2026-12-06)

Two layers, 1 oz: F.Cu carries the parts and the routing; B.Cu is a ground plane crossed only by jumps. Drawn in this order:

1. by script (`route_table()` in `layout_drives.py`), locked: each DRV8231A's ground: pin 7 joined to the thermal pad, a 1.0 mm
   neck from the pad out through both package ends (between the pin rows) to two 0.6 / 0.3 mm vias at each end. PCBWay's
   rule keeps via copper 0.152 mm from every pad, so there is no via in the thermal pad;
2. the stored routes (Freerouting 2.6.0: B.Cu costs 20 times the top per mm, via cost 40, optimizer on; the line `source` in
   `layout_routed.json` has the whole command);
3. a ground pour over the top's free room, solid on pads, and ground stitching vias on a 2.5 mm grid wherever a via fits
   inside the ground copper of both layers.

Net classes (clearance 0.2 mm on the power classes, PCBWay's 0.152 mm elsewhere); temperature rise by IPC-2221, outer layer,
1 oz, for the narrowest track:

| Class | Nets | Track | Via | Current | Rise |
|---|---|---|---|---|---|
| VMOT | VMOT | 1.0 mm | 1.0 / 0.5 | 2.3 A worst (three bridges at 0.65 A, side brush 0.33 A); 5 A fuse on POWER | 9 C; 53 C at 5 A (a failed driver, until the fuse opens) |
| Motor | MOT_L/B/S/R_A/B | 0.6 mm | 0.8 / 0.4 (one 0.6 / 0.3) | 0.65 A, each bridge's current limit (0.33 A side brush) | 1.2 C |
| Ground | GND | 0.4 mm | 0.6 / 0.3 | the router's ties from ground pads to the plane | - |
| Rail | +3V3_AON, +3V3_ENC_L/R, ENC_L_SW, ENC_R_SW | 0.3 mm | 0.6 / 0.3 | 0.2 A, both encoder switches at their 100 mA limit (22 mA in use) | 0.3 C |
| Default | the rest (signals, readings) | 0.2 mm | 0.6 / 0.3 | milliamps | - |

Results of `python3 layout_drives.py`:

- 158 pad-to-pad connections in 40 nets, all routed: DRC 0 unconnected items, 0 errors, 8 warnings, all from the placement
  and there before any copper was drawn: `silk_overlap` 4 (C41's and J23's silkscreen) and `silk_over_copper` 4 (J5's
  silkscreen under its pads' mask openings; the board house clips it);
- 851 track segments (F.Cu 773, B.Cu 78), 173 vias: 102 ground (16 at the drivers, 55 stitching, 31 the router's ties),
  71 others;
- jumps under the ground plane: 35 runs of other nets, 152 mm in all; the longest +3V3_SNS 11.7 mm, SW_FAULT 10.6 mm,
  MOT_VREF 10.5 mm, VMOT 8.9 mm, ENC_R_A_CN 8.4 mm. The nets that cross the whole board (+3V3_SNS, +3V3_AON, MOT_VREF,
  MOT_VREF_EN) and the encoder lines at the two ends take most of them. VMOT crosses under other lines three times (1.0 mm
  track, a 1.0 / 0.5 mm via at each end);
- the ground plane stays one piece, 2507 mm2 (80 % of the board).

Ground and the motor return: one solid plane, not split. Each driver's ground goes down at the driver (four vias), the bulk
capacitors' through their own ties, and J22's ground pins are through-hole pins in the plane, so the motor current returns to
J22 through the plane, left and in front of the drivers; J23's five ground pins (the logic return to CONTROL) are in the same
plane further right. Several jumps lie between the drivers and J22 and make that return path longer; how much of the motor
return then takes cable B instead was not computed (`../SPLIT.md` estimates 5.4 mV of offset between the boards with the
plane intact).

Checked by the script on every run: placement checks (outline, holes, overlaps, edge, as before), every track at least its
class's width, the IPC-2221 rise of each design current, the jumps (count, length, the longest), the plane's pieces and
area, the vias by size, KiCad's DRC with PCBWay's rules (`layouts/default/default.kicad_dru`). `../control/split_equiv.py`
still prints RESULT: equal (the netlist is unchanged).

## Open

- The jumps: 35, against the 15 to 20 that `../SPLIT.md` gave as the point where DRIVES should go to 4 layers or grow
  2 mm. Not changed here (the layer count and the outline are decisions for the owner). Placement moves that would remove
  some: the VREF divider (R62, R63) nearer J23 pin 11, R59 (now at the front right corner) beside J7, the VREF capacitors on
  the drivers' input sides. Freerouting gives other results with other costs (tried: 32 jumps but 353 mm of them; 43; 45).
- The VMOT vias: the first VMOT jump (right of U6) feeds U5, U18 and U7 (read from the picture), 1.6 A worst through one
  0.5 mm via at each end: 1.3 A for 10 C by IPC-2221's inner-layer constant, 2.6 A by the outer one; the plating thickness
  (about 25 um assumed) was not read from PCBWay's specification. A second via at each end, by hand and `adopt`, would settle it.
- Unverified as before: the DRV8231A's overcurrent trip, the side-brush motor's stall current (motor not chosen), the PH
  connectors' contact rating, the current mirror's error at 0.3 A.
- Hand-soldering: the top ground pour is solid on J22's and J23's ground pins (spokes there ended on small islands that KiCad
  calls starved); their bottom-plane connection keeps four spokes.

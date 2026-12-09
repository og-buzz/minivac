# CONTROL board (cable version), and the split's shared scripts

Trial split of the main board: see `../SPLIT.md` (partition, cable joins, feasibility). Placed and routed on 4 layers; not
ordered.

- `main.ato` (module `App`): supervisor (`sup`), sensing (`sns`), fan signal, second button and camera lead (`vf`), the encoder
  lines' series resistors and clamps (`mot`, `encoder_clamps.ato`), the I2C pull-ups, the bottom of the VSYS divider, the SDA
  and SCL test pads, the cable connectors J25 (seam B, flat cable to DRIVES' J23) and J26 (seam C, flat cable to POWER's J21),
  the three +3V3_AON-GND return-current capacitors C97, C98, C99 (`c_ret1..3`, 2026-12-09), holes and fiducials.
- `supervisor.ato`: the copy of `../board/` with the side-brush lines on former spare pins PB13, PB15, PA2. `sensing.ato`: unchanged. `fan_io.ato`: the copy without the fan fuse, fan power
  connector and its 10 uF (on POWER). `encoder_clamps.ato`: the eight parts taken from `../board/motor_drive.ato`, same
  addresses and comments.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `supervisor_parts.ato`,
  `cable_parts.ato` (the 2.00 mm header of seam C has a footprint drawn from the maker's drawing).
- `layout_control.py`: places every part, outline, holes, fiducials, plane outlines, PCBWay rules and the net classes, then
  draws all copper (engine `splitroute.py`), checks, DRC, a report on the planes and the decoupling, pictures. Outline
  87 x 50 mm, to be ordered "Panel by PCBWay" (`../SPLIT.md`, section 4); `--trial --size WxH` tries another outline
  (placement only) and leaves the board file alone.
- `layout_routed.json`: the stored routing (the autorouter's tracks and vias, board-local mm, one record per line); the script
  draws it again on every run, so no autorouter is needed to rebuild the board.
- Pictures (tracks, vias and pads; the outer pours left out): `layout_control.png` (top), `layout_control_bottom.png` (bottom,
  seen from the top); the inner layers as filled: `layout_control_in1.png` (ground), `layout_control_in2.png` (+3V3_AON).

Shared by the three boards:

- `splitlib.py`: the placement engine and the checks (per-board outline, holes, fiducials, edge connectors, greedy placement
  on a 0.05 mm occupancy grid, a board's `moves` after it, ratsnest, crossings, RUDY routing demand, fan-out room, part
  heights, DRC, pictures).
- `splitroute.py`: the copper engine (tables drawn by script, stored routes, ground pours with thermal reliefs on
  through-hole pins and stitching, Freerouting through the offline wrapper with the router table's options, `adopt`, the
  copper report).
- `split_equiv.py`: proves that the three netlists joined through the cable pinouts equal the old board's netlist,
  apart from the listed additions (cable connectors, side brush, CONTROL's three return-current capacitors).
- `escape_trial.py`: worst-case pin escape of U2 (0.4 mm QFN), U12 (LQFP-64) and U10 (LGA-14) at the PCBWay rules, on scratch
  boards under `build/escape/`; pictures `escape_U12.png`, `escape_U10.png`, `../power/escape_U2.png`.

Order: `ato build` in each board folder (offline), `python3 layout_control.py`, then the DRIVES and POWER layouts, then
`python3 split_equiv.py`.

## Running

Build offline as in `../board/NOTES.md`, then:

    python3 layout_control.py                   # place, draw the copper, checks, DRC, plane and decoupling report,
                                                # pictures; exit 1 on a DRC error or an unconnected item
    python3 layout_control.py autoroute DIR     # Freerouting (offline wrapper only) on a copy in DIR, outside the repository,
                                                # -> layout_routed.json; then run the line above. With the router table's
                                                # "reroute" list, only those nets are routed again (inside their boxes)
    python3 layout_control.py autoroute DIR --reuse   # read DIR's session file again, no router run
    python3 layout_control.py adopt             # after routing by hand in KiCad: store the board file's copper in
                                                # layout_routed.json (refused if a part is not where the script puts it)
    python3 layout_control.py planes            # only the plane and decoupling report of the board file as it stands

## Copper (state of 2026-12-09)

Four layers, 1.6 mm, 35 um (1 oz) copper on every layer. The stackup is the one `splitlib.py` writes into the board file
(`STACKUP_4L`, from one of PCBWay's published 4-layer builds; `../SPLIT.md` section 5, `../PCBWAY.md`), top to bottom:

| Layer | What it carries | Dielectric under it |
|---|---|---|
| F.Cu | the parts and signals (2129 mm of track), a ground pour over its free room | 0.11 mm prepreg (Er 4.29) |
| In1.Cu | solid ground plane, no track at all | 1.13 mm core (Er 3.96) |
| In2.Cu | the +3V3_AON plane; its only track is the +3V3_AON tie at J26 (below), no signal | 0.11 mm prepreg (Er 4.29) |
| B.Cu | signals (1848 mm of track), a ground pour over its free room | - |

So the board is two tight pairs, far apart: F.Cu signals have the In1 ground 0.11 mm under them; B.Cu signals have the In2
+3V3_AON plane 0.11 mm over them, and that supply plane, not ground, is their reference. Ground is 1.24 mm from B.Cu, on
the far side of the core. The return current of a B.Cu signal runs in In2 and passes to ground through the decoupling
capacitors (where the signal changes layer, through the nearest +3V3_AON capacitor). Drawn in this order:

1. by script (`supply_tables()` in `layout_control.py`), locked:
   - U12 (STM32G0B1, LQFP-64): VBAT, VREF+ and VDD (pins 6, 7, 8) joined just outside the pad ends, straight on to the
     100 nF C72; a +3V3_AON via between C72 and C74 (VREF+) and a ground via beside their ground pads; VSS (pin 9) to a
     ground via under the package;
   - U10 (LSM6DSV gyro, LGA-14): ground pins 2 and 3, 6 and 7, each pair to one ground via just outside the pads;
   - J26 pins 6 and 7 (+3V3_AON in from POWER) joined on In2 and tied forward into the plane: J26's 2.00 mm pin field has
     anti-pads that meet, so the plane between its pins is cut into islands, and the tie reaches the whole plane;
   - `DECAP_VIAS`: 22 vias (13 ground, 9 +3V3_AON) with a short track, beside the decoupling pads and IC ground pins whose
     nearest via of their plane net was 2 mm or more away after routing; spots found clear of the routed copper (the ground
     vias of C62, C63, C56 and C75 after the re-route of 2026-12-08, which had left them 1.9 to 4.1 mm from a via), and one
     to each plane at the pads of the return-current capacitors C97, C98, C99 (2026-12-09);
   - `clamp_tables()` (review fixes of 2026-12-08, below): the track from each protected connector pin to its ESD clamp
     (J11 and J12 to D17, J12's SDA on B.Cu across J12's SCL; J19 to D9; J17 to D10), each clamp's ground pin to a via of
     its own beside it, D17's supply pin to D16's and to their 100 nF C88 and C89, a via under D17 for J11's SCL to go on
     from its clamp pin (the other lines wall that pin in), and U12 pin 12 to C71 (with C71's ground via); since the review
     of 2026-12-09 (below) also the clamp stubs and ground vias of D5, D16, D18 and D19, the supply pins of D17, D18 and D19
     straight to their 100 nF, J9's bumper lead to D5, J14's INT line to D19, J4's RX line to D2, and the reset line from
     J16's pin 3 to C71;
2. the stored routes (Freerouting 2.6.0 through the offline wrapper, `autoroute`; routed again in full on 2026-12-08 after
   the review moves, below: the inner layers cost 1000 times the outer ones per mm, so it kept off them; via cost 40,
   optimizer on, 40 passes). Three options of the router table act on the router's copy only: `keepaway` (NRST and FAN_THR
   0.25 mm from every other net), `apart` (NRST 0.5 mm from the PWM lines: the eight motor-driver inputs and BUZZ) and
   `join_at` (each protected connector line, and NRST, on a net of its own up to its clamp or C71, cut back from that pad,
   so that the router joins the rest of the net at that pad and never onto the table copper before it). It routed
   everything at pass 25; the optimizer then ran 1 pass; 7 minutes in all. For the review of 2026-12-09 only the changed
   nets were routed again, each inside its boxes, with every other stored route locked (the router table's `reroute`; the
   runs are listed as `REROUTE_*` in `layout_control.py`). The `source` line of `layout_routed.json` has the command of the
   last two runs;
3. ground pours on F.Cu and B.Cu, and ground stitching vias on a 2.5 mm grid wherever a via fits inside the ground copper of
   both outer layers. Surface-mount pads and vias join the pours solid. Through-hole ground pins join them by thermal
   reliefs (`splitroute.py`, since 2026-12-08; before, solid): 0.3 mm gap, four 0.5 mm spokes, so that the barrel can be
   soldered from one side, as on the In1 plane. A 0.5 mm spoke of 35 um copper carries about 1.4 A at 10 C rise (IPC-2221,
   outer); the most a ground pin here carries is 0.25 A (J26, `../SPLIT.md` seam C; J25's 0.11 A), so no pin needs solid
   copper. Where KiCad finds a relief starved (fewer than two spokes reach the pour), the engine keeps that pour off the pad
   (a rule area round it) rather than leave a thin island: J26 pins 14 and 18 on F.Cu and pin 3 on B.Cu (J26's 2.00 mm
   pin field, where the neighbouring anti-pads leave no room for spokes); those pins keep their reliefs on the other outer
   layer and on In1.

Net classes, with the temperature rise by IPC-2221 (outer layer, 1 oz) for the narrowest track:

| Class | Nets | Track | Clearance | Via | Current | Rise |
|---|---|---|---|---|---|---|
| Vis5 | +5V_VIS | 0.5 mm | 0.2 mm | 0.6 / 0.3 | 0.4 A peak, the camera module (`../SPLIT.md`) | 0.5 C |
| Rail | +3V3_AON, +3V3_SNS | 0.3 mm | 0.152 mm | 0.6 / 0.3 | +3V3_AON 0.43 A for the whole rail, but it enters through J26's through-hole pins straight into the In2 plane, so a track carries one part's share: at most U17's input, 0.245 A; +3V3_SNS 0.245 A | 0.4 C at 0.245 A (1.5 C if one track carried all 0.43 A) |
| Ground | GND | 0.3 mm | 0.152 mm | 0.6 / 0.3 | ties from ground pads to vias; not wider, so that a tie can leave a 0.5 mm pitch pin | - |
| Default | the rest (signals, readings) | 0.15 mm | 0.152 mm | 0.6 / 0.3 | milliamps | - |

The currents are `../SPLIT.md`'s (seam C): the 0.43 A is the sensor rail at its 245 mA budget, the two encoder supplies at their
75 mA typical limit and the supervisor and the rest taken as 30 mA. These are assumptions, not measurements. 0.2 mm signals were
tried first. Freerouting closed them only in its fallback strategy, with longer routes, and its optimizer gave no result in
26 minutes, so 0.15 mm (above PCBWay's 0.127 mm) was kept.

Results of `python3 layout_control.py`:

- 218 connections, all routed: DRC 0 unconnected items, 0 errors, 5 warnings. All five come from the placement and were
  there before any copper: `silk_over_copper` 4 (J17's and J25's silkscreen over their own pads' mask openings; the board
  house clips it) and `lib_footprint_mismatch` 1 (J16, the Tag-Connect footprint differs from its copy in `parts/`);
- 2160 track segments (F.Cu 1446, B.Cu 712, In2 2), 484 vias, all 0.6 / 0.3: 218 ground (143 stitching, the rest by
  script and the router's), 266 others;
- In1 ground: no track; one piece of 3547 mm2 (82 % of the board) and seven islands of about 1 mm2 between J26's pins (each
  held by a J26 ground pin's spokes; KiCad removes the others). In2 +3V3_AON: one piece of 3318 mm2 and three such islands
  at J26;
- placement checks 0 problems; `python3 split_equiv.py` prints RESULT: equal (the netlist is unchanged).

U12's escape: its 64 pins are 0.5 mm pitch, too fine for a track between two pads. Each pin leaves straight out of its pad,
on F.Cu. 12 pins go on F.Cu to a nearby part (pins 6, 7 and 8 together to C72), 19 drop through a via inside the pin ring
(under the package), 29 through a via outside it, and 4 are unused. The 2.2 mm clear ring that the placement kept around the pad ends (`escape_trial.py`)
holds the outer vias.

Under the parts that matter (pad area + 0.5 mm, or the courtyard):

- U12: the In1 ground is one piece, 78 % copper (86 % before the re-route of 2026-12-08; 78.4 % before and after the
  review of 2026-12-09). 34 via holes are in it (22 before 2026-12-08), and where vias stand close their anti-pads merge
  into openings, the largest within a 3.7 x 6.5 mm box (3.9 x 1.9 mm before). No F.Cu track runs 1 mm or more over an
  opening;
- U10 (gyro): one piece, 91 % copper, no opening inside; two vias at its edge;
- there is no crystal on this board.

Tracks that cross a gap in the plane beside them (a run of 1 mm or more with no plane copper; the anti-pad of the track's
own pin or via does not count). There are 9 (15 before the re-route). Eight leave or pass a connector pin and cross the
merged anti-pads of the neighbouring pins:

- 5 in J26's pin field (2.00 mm pitch, the anti-pads meet): SDA, SCL and FAN_TLM_BUF on F.Cu, CHG_QON and VIS_EN on B.Cu;
- 3 in J25's: ENC_L_A_CN, MOT_S_ISNS and CHG_QON on F.Cu;
- 1 between vias: SDA on F.Cu at (46.7, 37.9), below U12 (outside the package).

I2C: 442 mm of the I2C nets run on F.Cu over the In1 ground (0.11 mm below). 515 mm run on B.Cu, whose nearest plane is In2
+3V3_AON (0.11 mm above); the ground is 1.24 mm away, beyond the core. Apart from the crossings listed above, both planes
are unbroken under them.

Decoupling: the report (`planes`) gives, for each capacitor pad, the track length to its IC's pin and to the nearest via:

- the via is 0.9 to 1.6 mm from the pad on every plane-net pad (GND, +3V3_AON). The capacitors' ground pads also sit in
  the outer ground pour;
- the track to the IC's pin is 2.4 to 6.1 mm for most capacitors: U12's C72 4.1 mm and C74 6.1 mm (C73 reaches its pin
  through the plane); the gyro's C61 3.4 mm and C62 2.7 mm;
- the exception is the barometer U11's C57: 11.9 mm on +3V3_SNS, which has no plane.

Checked by the script on every run:

- the placement checks (as before);
- every track at least its class's width;
- the IPC-2221 rise of each design current;
- no other net on the In1 ground;
- the pieces of both planes and the signal tracks on the inner layers;
- the gap crossings and the decoupling report above;
- KiCad's DRC with PCBWay's rules (`layouts/default/default.kicad_dru`).

## Review fixes (2026-12-08)

A review of the routed board raised the points below. Each was first measured on the board file. The parts were moved by
the `moves` table of `layout_control.py`, applied after the greedy placement so that every other part keeps its place; the
connector-to-clamp copper is drawn by `clamp_tables()`. A re-route of only the changed nets, with the other stored routes
locked, left 10 to 20 nets open (the moved parts and their copper sat in U12's escape room), so the whole board was routed
again (step 2 above). Lengths are along the copper.

- Thermal reliefs (`splitroute.py`, all three boards): step 3 above. POWER and DRIVES were run again with it: 0 unconnected
  items and 0 errors each.
- ESD clamps first. Before, J11's and J12's I2C lines reached the I2C switch U9 and the pull-ups before their clamp D17 (33.9
  to 47.1 mm from the connector pin to the clamp), the fan lines reached R106 and R108 before D9 (19.6 and 27.1 mm), and
  the button lead ran 36.2 mm to D10. Now D17 stands beside J11 and below J12, D9 beside J19 and D10 beside J17;
  from each connector pin the first pad on the copper is the clamp's: J11 to D17 10.6 mm (SDA) and 7.9 mm (SCL), J12 to D17
  14.2 and 13.3 mm, J19 to D9 3.7 mm each, J17 to D10 3.4 mm. D17 serves both connectors, so it stands between them, nearer
  J11; J12's two lines are the longer ones (J12 is about 8 mm further along the left edge). Each clamp's ground pin has its own via,
  1.25 mm (D17) and 1.05 mm (D9, D10) from the pin. D16 moved 0.1 mm to make room.
- C71 at the reset pin. Before, C71 was 22.9 mm of track from U12 pin 12, with J16's NRST pin on the way, and NRST ran within
  0.5 mm of MOT_B_IN1 for 1.8 mm (0.237 mm gap) and of MOT_L_IN2 for 1.8 mm (0.411 mm), and of SW_FAULT for 1.2 mm
  (0.222 mm). Now C71 stands in line with pin 12 just beyond its pad end, 1.9 mm of track, its ground via 0.83 mm beyond it;
  J16 and TP23 join at C71 (`join_at`). NRST (37.2 mm, 6 vias) has no PWM line within 0.6 mm; the nearest other nets are
  SNS_EN (F.Cu, 4.3 mm within 0.5 mm, 0.40 mm gap) and DBG_TX (B.Cu, 3.1 mm, 0.28 mm).
- FAN_THR and SDA. Before, FAN_THR ran from the 1 k R106 (lower left) to U12 pin 62 and on to its
  clamp D20 on the far side of U12, with a stub to the pull-down R105: 122.5 mm from R106 to pin 62 by way of D20, and
  within 0.5 mm of SDA for 17.5 mm (0.184 mm gap). Now D20 stands beside R106's MCU-side pad (1.9 mm of track), FAN_THR
  is one 64.5 mm run from R106 to pin 62 (76.1 mm with the stubs to D20 and R105), and it keeps 0.25 mm from other nets:
  it is beside SDA only where pins 61 and 62 leave U12 side by side (0.4 mm, 0.35 mm gap). Its longest neighbour is now
  FLOW_CS on B.Cu, 22.4 mm within 0.5 mm at 0.25 mm; both are slow lines (the thermostat input and a chip select).
  R106 was not moved to the MCU end: placed at pin 62 (with R105 beside it), it and its copper sat in the strip below U12
  where pins 58 to 64 escape, and the partial re-route then left 19 nets open. Where it is, a surge that gets past D9 at
  the connector meets the 1 k and D20 before the long run, so the run to the MCU carries no more than D20's clamp voltage.
- To keep the routes of the moved parts clear, R72 (a DROP_C_SCL pull-up) moved out of their way, the 100 nF C88 and C89
  moved with D16 and D17, and C62 (the gyro's) moved 2 mm and turned to make room for D10.

## Review fixes (2026-12-09)

A second review raised the points below. Each was measured on the board file first; the numbers are before -> after, lengths
along the copper. The copper was changed locally: `clamp_tables()` and `DECAP_VIAS` draw the new fixed copper, and the
router routed again only the nets of each run (`REROUTE_*` in `layout_control.py`), the rest locked.

- ESD clamp first. From each of these connector pins the first pad on the copper is now its clamp's, and nothing branches
  off before it: J8 pin 3 (BARO_D_SDA, branched at the pin before) and pin 4 (BARO_D_SCL, reached U9 first) to D5, 9.0 and
  9.7 mm; J13 pins 3 and 4 (R77 and R76 were first) to D18, 10.2 and 8.9 mm; J14 pins 3 and 4 (D18 hung on a 20.3 and
  15.8 mm branch) to D18, 14.8 and 18.6 mm; J15 pins 4 and 5 (branched at the pin) to D16, 5.4 and 9.9 mm; J4 pin 3
  (branched at the pin) to D2, 6.2 mm; J10 pin 3 (branched 5.0 mm out) to D5, 13.8 mm. Also J9 pin 3, J14 pins 5 and 6
  and J15 pins 3 and 6. J11, J12 (D17), J19 (D9) and J17 (D10) stay clamp first. D18 serves J13 and J14 and stands by J13, so
  J14's two lines to it are the long ones; D5 serves J8, J9 and J10 and stands by J8 and J9, so J10's line is. The router
  draws most connector-to-clamp lines itself (`leg`, below); J9's, J14 pin 7's and J4's are drawn by script.
- Clamp ground vias, nearest ground via from the pin: D16 4.24 -> 1.22 mm, D19 3.57 -> 1.15, D5 3.27 -> 1.15, D18 2.17 ->
  1.15, J15 pin 2 4.85 -> 1.28 (a via of its own).
- Clamp supply pin to its 100 nF: D17 to C89 9.0 -> 2.0 mm, D18 to C90 5.5 -> 1.9 mm, each capacitor with its ground via
  0.95 mm from its pad; D19 to C91 2.25 mm as before (C91's ground via 2.9 -> 1.3 mm). Not met: D16 to C88 4.7 mm (C88 is
  3.7 mm away in a straight line) and D5 to C60 13.5 -> 13.7 mm (C60 is 6.4 mm away, across D5's other pins); see Open.
- Return-current capacitors (`main.ato`, `c_ret1..3`): three 100 nF from +3V3_AON to GND (YAGEO CC0603KRX7R9BB104, LCSC
  C14663), each with a via to each plane at its pads: C97 at (39.25, 16.85) behind J25's right end, C98 at (69.2, 34.2) in
  the right half between R68, R69 and TP11, C99 at (8.9, 41.7) at the clamps of the lower left corner. Signal vias of the
  fast or sensitive nets (I2C, SPI, reset, SWD, the encoder, motor, sense, fan and sensor-lead lines) more than 10 mm from a
  +3V3_AON-GND capacitor: 87 of 190 -> 61 of 203. The worst stays 31.3 mm (DROP_L_SCL at (7.4, 10.0)): the upper left
  corner, between J12, J25 and the clamp lines, has no place for a 0603 with its two vias. C98 stood first left of U12
  (10 such vias covered, 9 where it is now), on the reset line's way from J16 to U12 (below).
- Sense lines and PWM lines (to U12's ADC and from its timers). The router keeps MOT_L_ISNS, MOT_R_ISNS, MOT_B_ISNS,
  MOT_S_ISNS, VSYS_SNS and CC1_SNS 0.45 mm (three track widths) from the eight motor-driver inputs and BUZZ (`apart`), and
  MOT_L_ISNS and MOT_B_IN1 were routed again: MOT_L_ISNS ran 22.7 mm beside MOT_B_IN1 at 0.18 mm, now nowhere nearer than
  0.58 mm; MOT_B_ISNS came within 0.19 mm of MOT_B_IN1, now 0.48 mm at the nearest. Left as they were: MOT_R_ISNS 1.15 mm
  at 0.22 mm beside MOT_R_IN2 and CC2_SNS 1.8 mm at 0.19 mm beside it, both where they leave U12's top pins 24 to 29 (0.5
  mm pitch); a re-route of MOT_R_ISNS under the rule found no way, and CC2_SNS is outside the rule. There is no filter
  capacitor on the sense lines at the CONTROL end, and none was added.
- NRST: re-routed with C98 in its first place, the router (NRST 0.25 mm from every net, 0.5 mm from the PWM lines) found
  only a way round the board's front edge, about 100 mm. C98 was moved, and NRST's line of before the review (J16 pin 3
  under U12 to C71) is drawn by script: NRST is 37.2 mm with 6 vias, as before, and keeps 0.512 mm from MOT_B_IN1.
- Smaller items: the acute FLOW_INT wedge at (37.14, 33.93) and the zero-length SNS_EN bits at (26.21, 34.56) are gone
  (junctions under 90 degrees off pads and vias, 12 -> 7, none under 45 degrees). C39 (100 nF of the VSYS divider) is still
  43.7 mm of track from U12 pin 23: moving it to the pin means a place in U12's escape room.
- Not changed by the fixes (measured after): SDA 108.7 mm, SCL 98.6 mm; NRST 0.512 mm from the nearest PWM copper; FAN_THR
  beside SDA 0.42 mm at 0.35 mm; C71 1.93 mm from U12 pin 12; In1 under U12 (pad area + 0.5 mm) 78.4 % copper, largest
  opening 3.74 x 6.50 mm; 9 tracks over a gap of 1 mm or more (one run had put DROP_L_SDA along J25's lower pin row; it was
  routed again with that row kept out). Connectors, holes and the outline did not move.
- Engine (`splitroute.py`, all three boards; POWER and DRIVES run again, 0 unconnected items and 0 errors each, their
  files unchanged but for order): router `leg` (the router draws a connector pin to its clamp pin as a net of its own, the
  rest of the net joins a stub from the clamp), `keepouts` (rectangles no new copper may enter), `class_layers` "*" (every
  signal on F.Cu and B.Cu only), `optimizer_passes`; after a local re-route the stored copper of every net that leads
  nowhere is removed (dangling ends, bits under 0.005 mm, tails beyond a junction, copper lying on other copper of its net),
  and the router's links on nets outside the list are left out (those nets are whole on the board).

## Open

- Stackup: the layout script writes a 4-layer table (0.11 / 1.13 / 0.11 mm, 35 um copper) into the board file, from one of
  PCBWay's two published 1.6 mm 4-layer builds; which build PCBWay makes is unconfirmed (`../PCBWAY.md`, "Stackup written
  into the three split boards"). Nothing here depends on impedance. The inner copper weight (1 oz) changes nothing here
  (the planes only).
- I2C over +3V3_AON: 54 % of the I2C length is on B.Cu (60 % before the re-route of 2026-12-08, 52 % before the review
  of 2026-12-09), so its nearest plane is In2
  (+3V3_AON), not ground. At 100 to 400 kHz with these lengths this was judged harmless (the return passes to ground through
  the decoupling capacitors). Keeping the I2C on F.Cu would need a routing run with the I2C nets held to F.Cu (the router
  table's `class_layers`); it was not tried.
- Decoupling placement: C56 and C57 (barometer U11) and C65 and C66 (U17's output) were placed 2.4 to 6.5 mm from their
  pins by the placement, and C57's track is 11.9 mm. Moving them nearer means rerouting that corner (no plane net, so the
  added vias did not help there).
- The openings under U12 (merged via anti-pads): the re-route of 2026-12-08 put 34 vias under it (22 before), and the In1
  copper there fell from 86 % to 79 %. No F.Cu track crosses an opening, but fewer vias under the package would need
  another routing run with a higher via cost there.
- The 1 k R106 stays at the connector end of the FAN_THR line (review fixes above).
- From the review of 2026-12-09 (above): D5's supply pin is 13.7 mm of copper from its 100 nF C60 and D16's 4.7 mm from
  C88 (both need the capacitor moved); MOT_R_ISNS and CC2_SNS run 1.15 and 1.8 mm beside MOT_R_IN2 at U12's top pins; 61
  signal vias are more than 10 mm from a +3V3_AON-GND capacitor, the worst 31.3 mm in the upper left corner; C39 is 43.7
  mm from U12 pin 23; C97 stands inside U12's fan-out ring (the placement report lists it). Three clamp stubs drawn by
  script end 0.4 to 0.75 mm past the point where the router joined them (BUMP_R_LEAD and BARO_D_SDA at D5, FLOW_CS_L at
  D19); KiCad's DRC reports no dangling track.
- Unverified as before: the currents above (`../SPLIT.md`'s budget figures).

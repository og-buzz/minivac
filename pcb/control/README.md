# CONTROL board (cable version), and the split's shared scripts

Trial split of the main board: see `../SPLIT.md` (partition, cable joins, feasibility). Placed and routed on 4 layers; not
ordered.

- `main.ato` (module `App`): supervisor (`sup`), sensing (`sns`), fan signal, second button and camera lead (`vf`), the encoder
  lines' series resistors and clamps (`mot`, `encoder_clamps.ato`), the I2C pull-ups, the bottom of the VSYS divider, the SDA
  and SCL test pads, the cable connectors J25 (seam B, flat cable to DRIVES' J23) and J26 (seam C, flat cable to POWER's J21),
  holes and fiducials.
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
  on a 0.05 mm occupancy grid, ratsnest, crossings, RUDY routing demand, fan-out room, part heights, DRC, pictures).
- `splitroute.py`: the copper engine (tables drawn by script, stored routes, ground pours and stitching, Freerouting through
  the offline wrapper, `adopt`, the copper report).
- `split_equiv.py`: proves that the three netlists joined through the cable pinouts equal the old board's netlist,
  apart from the listed additions (cable connectors, side brush).
- `escape_trial.py`: worst-case pin escape of U2 (0.4 mm QFN), U12 (LQFP-64) and U10 (LGA-14) at the PCBWay rules, on scratch
  boards under `build/escape/`; pictures `escape_U12.png`, `escape_U10.png`, `../power/escape_U2.png`.

Order: `ato build` in each board folder (offline), `python3 layout_control.py`, then the DRIVES and POWER layouts, then
`python3 split_equiv.py`.

## Running

Build offline as in `../board/NOTES.md`, then:

    python3 layout_control.py                   # place, draw the copper, checks, DRC, plane and decoupling report,
                                                # pictures; exit 1 on a DRC error or an unconnected item
    python3 layout_control.py autoroute DIR     # Freerouting (offline wrapper only) on a copy in DIR, outside the repository,
                                                # -> layout_routed.json; then run the line above
    python3 layout_control.py autoroute DIR --reuse   # read DIR's session file again, no router run
    python3 layout_control.py adopt             # after routing by hand in KiCad: store the board file's copper in
                                                # layout_routed.json (refused if a part is not where the script puts it)
    python3 layout_control.py planes            # only the plane and decoupling report of the board file as it stands

## Copper (state of 2026-12-06)

Four layers, 1 oz outer copper:

- F.Cu: the parts and signals (1964 mm of track), a ground pour over its free room;
- In1.Cu: solid ground plane, no track at all;
- In2.Cu: the +3V3_AON plane; its only track is the +3V3_AON tie at J26 (below), no signal;
- B.Cu: signals (1933 mm of track), a ground pour over its free room.

F.Cu signals have the In1 ground next to them, B.Cu signals the In2 +3V3_AON plane. Drawn in this order:

1. by script (`supply_tables()` in `layout_control.py`), locked:
   - U12 (STM32G0B1, LQFP-64): VBAT, VREF+ and VDD (pins 6, 7, 8) joined just outside the pad ends, straight on to the
     100 nF C72; a +3V3_AON via between C72 and C74 (VREF+) and a ground via beside their ground pads; VSS (pin 9) to a
     ground via under the package;
   - U10 (LSM6DSV gyro, LGA-14): ground pins 2 and 3, 6 and 7, each pair to one ground via just outside the pads;
   - J26 pins 6 and 7 (+3V3_AON in from POWER) joined on In2 and tied forward into the plane: J26's 2.00 mm pin field has
     anti-pads that meet, so the plane between its pins is cut into islands, and the tie reaches the whole plane;
   - `DECAP_VIAS`: 12 vias (6 ground, 6 +3V3_AON) with a short track, beside the decoupling pads and IC ground pins whose
     nearest via of their plane net was 2 mm or more away after routing; spots found clear of the routed copper;
2. the stored routes (Freerouting 2.6.0 through the offline wrapper: the inner layers cost 1000 times the outer ones per mm, so
   it kept off them; via cost 40, optimizer on, 40 passes). It routed everything at pass 21; the optimizer then ran 6 passes;
   45 minutes in all. One MOT_B_IN2 via under U12 was then moved 0.02 mm by hand (hole to hole 0.486 -> 0.506 mm). The `source`
   line of `layout_routed.json` has the whole command and the move;
3. ground pours on F.Cu and B.Cu, and ground stitching vias on a 2.5 mm grid wherever a via fits inside the ground copper of
   both outer layers.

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
- 1997 track segments (F.Cu 1367, B.Cu 628, In2 2), 472 vias, all 0.6 / 0.3: 251 ground (181 stitching, 10 by script,
  60 the router's), 221 others;
- In1 ground: no track; one piece of 3599 mm2 (83 % of the board) and seven islands of about 1 mm2 between J26's pins (each
  held by a J26 ground pin's spokes; KiCad removes the others). In2 +3V3_AON: one piece of 3335 mm2 and three such islands
  at J26;
- placement checks 0 problems; `python3 split_equiv.py` prints RESULT: equal (the netlist is unchanged).

U12's escape: its 64 pins are 0.5 mm pitch, too fine for a track between two pads. Each pin leaves straight out of its pad,
on F.Cu. 11 pins go on F.Cu to a nearby part, 17 drop through a via inside the pin ring (under the package), 32 through
a via outside it, and 4 are unused. The 2.2 mm clear ring that the placement kept around the pad ends (`escape_trial.py`)
holds the outer vias.

Under the parts that matter (pad area + 0.5 mm, or the courtyard):

- U12: the In1 ground is one piece, 85 % copper. 21 via holes are in it, and where vias stand close their anti-pads merge
  into openings up to 3.9 x 1.9 mm. No F.Cu track runs 1 mm or more over an opening;
- U10 (gyro): one piece, 83 % copper, no opening inside; two vias at its edge;
- there is no crystal on this board.

Tracks that cross a gap in the plane beside them (a run of 1 mm or more with no plane copper; the anti-pad of the track's
own pin or via does not count). There are 15, all next to through-hole pins. Each one leaves or passes a connector pin and
crosses the merged anti-pads of the neighbouring pins:

- 8 in J26's pin field (2.00 mm pitch, the anti-pads meet): SDA and SCL on F.Cu, and MON_ALERT, CHG_INT, VSYS_SNS (2),
  CC2_SNS, VIS_EN on B.Cu;
- 3 in J25's: QON_LEAD, MOT_R_ISNS, CHG_QON on F.Cu;
- 2 at J17 (button lead) pin 1: DROP_R_SDA (F.Cu) and TOF_SDA (B.Cu) graze the corner of its square anti-pad;
- 1 at J19 (fan signal): FAN_THR_OUT;
- 1 between vias: MOT_R_IN2 on F.Cu, above U12 (outside the package).

I2C: 362 mm of the I2C nets run on F.Cu over the In1 ground. 553 mm run on B.Cu, over the In2 +3V3_AON plane, with the ground
one layer further in. Apart from the crossings listed above, both planes are unbroken under them.

Decoupling: the report (`planes`) gives, for each capacitor pad, the track length to its IC's pin and to the nearest via:

- the via is 0.9 to 1.6 mm from the pad on every plane-net pad (GND, +3V3_AON). The capacitors' ground pads also sit in
  the outer ground pour;
- the track to the IC's pin is 2.4 to 6.1 mm for most capacitors: U12's C72 4.1 mm, C74 6.1 mm, C73 5.9 mm; the gyro's C61
  3.2 mm and C62 3.5 mm;
- the exception is the barometer U11's C57: 11.2 mm on +3V3_SNS, which has no plane.

Checked by the script on every run:

- the placement checks (as before);
- every track at least its class's width;
- the IPC-2221 rise of each design current;
- no other net on the In1 ground;
- the pieces of both planes and the signal tracks on the inner layers;
- the gap crossings and the decoupling report above;
- KiCad's DRC with PCBWay's rules (`layouts/default/default.kicad_dru`).

## Open

- Stackup: the board file's stackup table is still the 6-layer JLCPCB one from the atopile build (In1 to In4, 0.0994 / 0.55 /
  0.1164 / 0.55 / 0.0994 mm). The board uses 4 copper layers, and PCBWay's default 4-layer stackup was not read. Nothing here
  depends on impedance, but the table should be set to PCBWay's 4-layer build before ordering. The inner copper weight
  (PCBWay lists 1 oz) changes nothing here (the planes only).
- I2C over +3V3_AON: 60 % of the I2C length is on B.Cu, so its nearest plane is In2 (+3V3_AON), not ground. At 100 to 400 kHz
  with these lengths this was judged harmless (the return passes to ground through the decoupling capacitors). Keeping the
  I2C on F.Cu would need a new routing run with the I2C nets held to F.Cu; it was not tried.
- Decoupling placement: C56 and C57 (barometer U11) and C65 and C66 (U17's output) were placed 2.4 to 6.5 mm from their
  pins by the placement, and C57's track is 11.2 mm. Moving them nearer means rerouting that corner (no plane net, so the
  added vias did not help there).
- The openings under U12 (merged via anti-pads, up to 3.9 mm). Fewer vias under the package would need another routing run
  with a higher via cost there.
- Unverified as before: the currents above (`../SPLIT.md`'s budget figures).

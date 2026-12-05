# Three-board split of the main board: POWER, DRIVES, CONTROL (placement stage)

The crowded 6-layer main board (`board/`, 145.3 x 49.3 mm, parts on both sides) is replaced, as a trial, by three simpler boards
stacked on one another: `power/`, `drives/`, `control/`. The aim is manufacturability at PCBWay with its standard rules
(`PCBWAY.md`). This stage ends before routing: the boards have their parts, nets, outlines, holes, fiducials and every part
placed by script; there is no copper yet. `board/`, `pack/` and `camera/` are unchanged. Nothing was ordered or uploaded.

| Board | Size (mm) | Copper layers | Parts on | Footprints (from the old board + added) | Fill of the top side |
|---|---|---|---|---|---|
| POWER (bottom) | 100 x 50 | 4 (In1 GND, In2 VSYS) | top only | 96 + 9 = 105 | 38 % of the board, 47 % of the usable area |
| DRIVES (middle) | 100 x 50 | 2 (B.Cu GND) | top only | 49 + 10 = 59 | 25 % / 31 % |
| CONTROL (top) | 100 x 50 | 4 (In1 GND, In2 +3V3_AON) | top only | 123 + 9 = 132 | 44 % / 54 % |

"Usable area": inside the 3 mm edge margin, clear of the four holes (4086 mm2). The added footprints are the seam
connectors, three fiducials and four mounting holes per board. 96 + 49 + 123 = 268 = every footprint of the old board
apart from its four mounting holes.

## 1. Partition

By atopile instance (the instance names of `board/main.ato` are kept, so every part keeps its address and its designator):

| Board | Instances and parts |
|---|---|
| POWER | `pk` (XT30 pack input), `mon` (INA228 pack monitor and shunt), `chg_in` (USB-C input, fuse, TVS, CC parts), `chg` (BQ25798, BATFET, inductor, capacitors, NTC network, LED, QON button SW1), `aon` (always-on 3.3 V regulator), `vis5` (switched 5 V regulator), `mot.f1` (motor fuse F2), `vf.f1`, `vf.j_fanpwr`, `vf.cvf` (fan fuse F3, fan power connector J18, its 10 uF C79), `r_vs_t` (R115, top of the VSYS divider), the power test pads TP1, TP3..TP8, TP10, TP13, TP14, TP24 |
| DRIVES | `mot` without the fuse and without the encoder resistors and clamps: three DRV8231A with their IPROPI resistors, 10 k / 10 nF filters, input pull-downs, VM and bulk capacitors; J5, J6, J7; both encoder-supply switches with their diodes, 1 uF and pull-ups; the motor reference divider R62, R63 |
| CONTROL | `sup` (STM32G0B1, decoupling, Tag-Connect J16, sounder, LED, charger wake parts), `sns` (sensor-rail switch, I2C switch, gyro, barometer, sensor connectors, ESD arrays, pull-ups), `vf` without the fan fuse and power connector (fan signal J19 with throttle and telemetry parts, second-button lead J17, camera lead J4 with its series resistors and ESD array), the encoder series resistors and clamps (R56, R57, R60, R61, D6, D12, D13, D15), the I2C pull-ups R38, R39, the bottom of the VSYS divider R114 with C39, test pads TP11, TP12 |

The modules were copied, not changed: `power/` holds copies of `regulator_3v3.ato`, `regulator_5v.ato`, `pack_input.ato`,
`monitor.ato`, `charge_input.ato`, `charger.ato` and a new `power_feeds.ato` (the motor fuse and the fan power parts, moved
with their comments); `drives/motor_drive.ato` is the old module without the fuse and the encoder resistors and clamps;
`control/` holds copies of `supervisor.ato`, `sensing.ato`, `fan_io.ato` (without the fan fuse and power connector) and a new
`encoder_clamps.ato` (the eight parts taken out of `motor_drive.ato`, same addresses `mot.port_x.rs_a` ...).

Choices made where the partition was open:

1. **Encoder 1 k series resistors and BAT54S clamps on CONTROL.** `board/motor_drive.ato` ("CLAMPS") puts the clamp on the
   supervisor side of the 1 k because the STM32's FT pins have no diode to VDD; they protect the supervisor's pins, so they sit
   at those pins. They also take a fault that comes in through the seam. The 10 k pull-ups and the encoder supply stay on
   DRIVES at the motor connectors; the seam carries `ENC_x_y_CN` (the connector-side nets).
2. **VSYS divider split across the seam.** R115 (1.0 M from VSYS) on POWER, R114 (270 k) and C39 (100 nF) on CONTROL at the
   ADC pin. VSYS never reaches the seam; the seam carries `VSYS_SNS`, a node behind 1 M with 100 nF at the far end, so a
   short on the seam line draws 13 uA.
3. **Charger wake circuit and the second button on CONTROL.** Q5, D7, R93, R94 (supervisor's QON drive and read-back) and
   J17, R96, D10 (second button) all act on `CHG_QON`; on CONTROL only that one slow line crosses (on POWER the wake circuit
   would have needed `SUP_QON_PULL` and `SUP_QON_RD` across instead). SW1 (QON button) and the charger LED stay with the
   charger on POWER; SW1 is covered by DRIVES in the stack, so it is for bench use, and J17 is the button in use.
4. **Fan.** The power side (F3, J18, C79) is on POWER next to VSYS; the signal side (J19 with its throttle and telemetry
   parts) stays on CONTROL, placed straight above J18 (J18 at x 28.5..37.4, J19 at x 27.0..38.0, both at the rear edge), so
   the two fan leads arrive together. Keeping J19 on POWER would have cost two seam lines (`FAN_THR`, `FAN_TLM`) and put a
   9.8 mm tall vertical XH under DRIVES; on CONTROL it costs none.
5. **Motor fuse F2 on POWER**, so the seam carries fused VMOT, as the fan feed is fused at its source.
6. **Current-sense filters (10 k / 10 nF) on DRIVES.** The 10 k keeps the seam line off the IPROPI regulation node, and the
   10 nF makes the seam line low impedance at the drivers' end.
7. **One pair of I2C pull-ups**, on CONTROL (where three of the five bus devices are); SDA and SCL test pads with them.

## 2. Seams

**Connector family:** Samtec ESQ elevated socket strips, 2.54 mm pitch, two rows, through hole, gold contacts (-G). The board
below carries a socket; the board above carries the "stackthrough" style (-14) whose 12.19 mm tails go through it and plug
into the socket below; the -12 style (2.29 mm tails) is a plain socket. Samtec lists the -14 for PC/104 stacks.
Figures from Samtec's ESW/ESQ catalogue page (F-226, rev 16JUN26, read 2026-12-05): 5.7 A per pin (ESQ/TSW, 2 pins
powered); insulator 11.05 mm above the board for -12 and -14; operating -55 to +125 C with gold; contact resistance 10 mohm max (distributor listing). Why: common 2.54 mm parts made by the million for
PC/104, a stack is self-aligning, the tails are soldered like any through-hole part (wave, selective or by hand), and pins
are rated far above the currents here.

Three columns along the FRONT edge, the same place on every board that carries them (pin 1 is the square pad; odd pins in
the front row, even pins 2.54 mm behind). Footprints: stock KiCad `PinSocket_2xNN_P2.54mm_Vertical`.

| Column | Boards | Parts | Pin 1 at (x, y) | Extent along x |
|---|---|---|---|---|
| A | POWER - DRIVES | J20 ESQ-103-12-G-D (POWER), J22 ESQ-103-14-G-D (DRIVES; its top socket stays empty) | (10.00, 5.00) | 8.2 .. 16.9 |
| B | DRIVES - CONTROL | J23 ESQ-112-12-G-D (DRIVES), J25 ESQ-112-14-G-D (CONTROL) | (22.00, 5.00) | 20.2 .. 51.8 |
| C | POWER - CONTROL through DRIVES | J21 ESQ-110-12-G-D (POWER), J24 ESQ-110-14-G-D (DRIVES, pass-through), J26 ESQ-110-14-G-D (CONTROL) | (59.84, 5.00) | 58.0 .. 84.5 |

Pin k of one board's connector is pin k of the other's (J20.k = J22.k, J23.k = J25.k, J21.k = J24.k = J26.k). The sockets of
J25 and J26 on top of CONTROL stay empty and give a probe point for every net of columns B and C; J22's top socket (column A)
is under CONTROL.

**Not reversible, not offset:** three columns of different lengths at fixed places, and the mounting holes are not a
rectangle (holes at (4, 4), (96, 4), (4, 46) and (90, 46): the rear-right one 6 mm further in from the right edge); a board turned or shifted by a pin
does not meet its columns and holes. Samtec's "-XX" polarised option (a blanked position) can be added later.

Column A (2 x 3), VMOT:

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | GND | 2 | VMOT |
| 3 | GND | 4 | VMOT |
| 5 | GND | 6 | VMOT |

VMOT faces the board's middle (rear row). Current: worst case in use 1.95 A (three motors in current regulation at 0.65 A,
`board/motor_drive.ato`) = 0.65 A per pin; at the 5 A fuse rating 1.67 A per pin; rating 5.7 A per pin. Its return has the
three GND pins here plus the six of column C (J24's grounds join DRIVES' ground).

Column B (2 x 12), DRIVES - CONTROL; ordered by where each line goes on the 2-layer DRIVES board (left motor port, left
driver, brush driver, right driver, right motor port), the three current readings in the rear row each with a ground pin across
or beside it; 7 grounds for 17 signals:

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | ENC_L_A_CN | 2 | ENC_L_B_CN |
| 3 | SW_FAULT | 4 | +3V3_SNS |
| 5 | MOT_L_IN1 | 6 | MOT_L_IN2 |
| 7 | GND | 8 | MOT_L_ISNS |
| 9 | GND | 10 | GND |
| 11 | MOT_B_IN1 | 12 | MOT_B_IN2 |
| 13 | MOT_VREF_EN | 14 | MOT_B_ISNS |
| 15 | GND | 16 | GND |
| 17 | MOT_R_IN1 | 18 | MOT_R_IN2 |
| 19 | GND | 20 | MOT_R_ISNS |
| 21 | GND | 22 | ENC_R_FAULT |
| 23 | ENC_R_A_CN | 24 | ENC_R_B_CN |

All lines are logic or analog at milliamps; `+3V3_SNS` here only drives the two encoder switches' enable pins.

Column C (2 x 10), POWER - CONTROL, passing through DRIVES (DRIVES takes +3V3_AON and GND from it):

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | +3V3_AON | 2 | +3V3_AON |
| 3 | GND | 4 | GND |
| 5 | +5V_VIS | 6 | GND |
| 7 | VSYS_SNS | 8 | GND |
| 9 | CC1_SNS | 10 | GND |
| 11 | CC2_SNS | 12 | GND |
| 13 | SDA | 14 | SCL |
| 15 | CHG_INT | 16 | CHG_STAT |
| 17 | MON_ALERT | 18 | CHG_CE |
| 19 | CHG_QON | 20 | VIS_EN |

Each analog reading (VSYS_SNS, CC1_SNS, CC2_SNS) has a ground pin across from it. Currents: +3V3_AON about 0.43 A peak in all
by this estimate (sensor rail at its 245 mA budget, two encoder supplies at their 75 mA typical limit, the supervisor and the
rest taken as 30 mA; DRIVES' share 0.15 A) = 0.21 A per pin; +5V_VIS 0.4 A peak (camera board's module, `camera/layout_camera.py`) on one pin.
Ground pins across the three columns: A 3, B 7, C 6.

**I2C across the seams:** the bus runs J21 - J24 - J26. Straight-line lengths from the placement: SDA 63 mm on POWER and 68 mm
on CONTROL (131 mm), SCL 62 + 44 mm. With 1.3 times that routed (170 mm) at the 2 pF/cm of `board/main.ato`, 34 pF of track,
and an assumed 2 pF per mated contact (not in the catalogue), the bus sum of `board/main.ato` becomes 10 + 4 + 28 + 5 + 1 + 34
+ 6 = 88 pF: rise time 0.8473 x 3.3 k x 88 pF = 246 ns, under the 300 ns of fast mode, under the 107 pF the 3.3 k pull-ups
allow. Less margin than on the single board (68 pF); check at the routing stage.

**When a board is unplugged** (bench work), every line that commands something has its pull-down on the board that obeys it, as
on the single board: motor inputs (R48 etc., DRIVES), VREF divider to ground through R62 (ITRIP 0 with MOT_VREF_EN open),
VIS_EN (100 k in the 5 V regulator, POWER), CHG_CE (POWER), SNS_EN (CONTROL); QON has the charger's internal pull-up. The
encoder switches' EN pins (`+3V3_SNS`) float on a DRIVES board without CONTROL; harmless (75 mA limited 3.3 V supplies).

## 3. Stack and what it asks of the body

Stack, bottom to top: POWER, DRIVES, CONTROL, all three 100 x 50 mm, the same outline and holes, parts on the top side of
each. Board pitch 15.24 mm (top of one board to the top of the next: the PC/104 spacing), so 13.64 mm between a board's top
and the underside of the board above. Four M3 standoffs (13.64 mm between boards, a length to be bought or cut) through the
four holes.

Heights inside the stack (`check` in each layout script): the tallest part under DRIVES is J18 (fan power, VH side entry,
11.0 mm mated) with 2.6 mm to spare; under CONTROL the bulk capacitors C44, C49, C67 (7.7 mm) with 5.9 mm to spare; the seam
sockets (11.05 mm) mate. On top of CONTROL: the empty sockets of J25, J26 (11.05 mm), J19 with its plug (9.8 mm), the SH
connectors with plugs (about 6 mm).

Height of the stack from the deck: about 3 mm for the solder-side tails under POWER (assumed), 1.6 + 2 x 15.24 to the top of
CONTROL, 11.05 mm of sockets on CONTROL: **about 46 mm**, against the present bay's 19.9 mm (deck Z 53.6 to the lid's underside
Z 73.5 in `cad/layout.py`, 12.3 mm above the present board).

Footprint: the boards 100 x 50 mm; a pocket of about 104 x 54 mm round them, plus room for the plugs and their wires: about
12 mm beyond the left end (XT30 plug and the pack lead; J6 motor plug on DRIVES), about 10 mm beyond the right end (J7 motor
plug on DRIVES), about 12 mm behind the rear edge (fan power VH plug on POWER, brush PH plug on DRIVES, button PH plug on
CONTROL). These plug allowances are estimates.

Assumed place: the long side across the robot (board x = robot -Y; x 0 at Y +50, x 100 at Y -50), the front edge (y = 0)
toward the bumper, the stack centred on Y = 0 in front of the fan. With the board corners 2 mm inside the shell's inner
radius (83.4 mm) the front edge can be at X 64.2 at most, which puts the rear edge at X 14.2: **16.6 mm into the fan scroll**,
whose front is at X 30.8. The present board's bosses (40, +-32), (72, +-22) and the lid bosses (50, +-50) do not fit the new
outline either. So the body revision has to give, in one of these ways:

1. move the fan and cyclone back by about 17 mm (or shorten the scroll there), and raise the lid over the stack by about 26 mm
   (46 mm stack in the 19.9 mm bay), or
2. lower the deck under the stack so that the 46 mm fit under a raised lid, with the same 17 mm in front of the scroll.

Ways to lower the stack, not taken here: male pin headers (Samtec TSW, plastic under the board) instead of CONTROL's
stackthrough sockets save about 9 mm but put a through-hole body on CONTROL's underside; low-profile socket and header pairs
(for example Samtec SSW sockets with TSW headers) give a board pitch near 12.7 mm, which needs the J18 fan header and the bulk
capacitors moved where nothing is above them. Smaller boards that fit the present plan (about 96 x 34 mm ahead of the scroll)
would need a panel (under 50 x 100 mm) and fill above 55 to 70 % of a single side: not taken.

## 4. Layers and sides

- POWER: 4 layers, 1.6 mm (PCBWay's default 4-layer stackup was not read; `PCBWAY.md` has only their 6-layer table), In1 solid
  GND, In2 VSYS plane (the zones are drawn; not filled).
  All parts on top. J1 (USB-C) has its front face on the right edge (body 0.05 mm inside the outline, courtyard 0.5 mm past
  it, shell pads 1.9 mm from the edge): the only part inside the 3 mm margin, so that a USB plug can reach it. PCBWay's layout
  guide asks 0.5 mm from a part's body to the edge (`PCBWAY.md` on main): J1 is under it, on a short edge, not a conveyor edge.
- DRIVES: 2 layers, B.Cu a ground plane, all parts on top. Credible on the numbers below; the open point is how many short
  jumps under the ground plane the routing needs.
- CONTROL: 4 layers, In1 GND, In2 +3V3_AON plane, all parts on top.
- Every board: four M3 holes with a copper keep-out of 3.5 mm radius (rule areas on every copper layer) and no part within 4.0 mm
  of a hole centre (the holes are unplated: no copper); three fiducials (1 mm copper, 2 mm mask opening) on the top side near
  three corners, the dot's edge 5.0 mm or more from every board edge; parts at least 3 mm from the edges (J1 aside).
  Outer-layer copper within 3.5 mm of an edge (PCBWay's assembly FAQ asks for rails when copper is closer than that): none on
  the two long edges of any board; on the short edges only J1's shell (1.9 mm, POWER) and J6, J7's mounting tabs (3.31 mm,
  DRIVES). The inner planes are drawn 0.5 mm from the edges; the routing stage keeps outer copper 3.5 mm from the long edges,
  or the planes too if PCBWay counts inner copper. PCBWay rules written into each board's `.kicad_pro` and `.kicad_dru` by the layout scripts:
  track 0.127 mm, clearance 0.152 mm, via 0.60 / 0.30 mm with 0.15 mm ring, via copper 0.152 mm from every pad (no via on a
  pad), 1 oz.
- All three boards single-sided for assembly (no part on the bottom of any board): SMD reflow on top, the through-hole parts
  (POWER: J1's shell pins, J2, J3, J18, J20, J21; DRIVES: J5, J22, J23, J24; CONTROL: J17, J19, J25, J26) wave, selective or
  hand soldered from underneath.

## 5. Leads

Every lead now arrives at a different level of the stack; the connectors are the same parts.

| Lead | Was | Now |
|---|---|---|
| Pack (XT30, J3) and pack thermistor (PH, J2) | main board, plug lying on the board | POWER, left end, both mating toward -x, the bottom level of the stack |
| USB-C (J1) | front edge 2.6 mm inside the shell | POWER, right end, front face on the board edge; in the assumed place J1's face is about 21 mm from the shell's inner wall, so either a USB-C panel-mount extension from the shell to J1 or a different stack place (open question) |
| Fan power (VH side entry, J18) | main board rear edge | POWER, rear edge, x 28.5..37.4 |
| Fan signal (XH vertical, J19) | main board | CONTROL, straight above J18; the two fan leads go up the back of the stack together |
| Drive motors (SH side entry, J6, J7) | main board | DRIVES, left and right ends, the middle level |
| Brush motor (PH side entry, J5) | main board | DRIVES, rear edge, middle |
| Sensors (SH top entry, J8..J15) | grouped at the deck slots | CONTROL, top of the stack: drop sensors left end (J12, J11, J13), time-of-flight front left (J15; its lead must stay under 8 cm, `docs/ROADMAP.md`), flow sensor rear left (J14), barometer and bump switches rear right (J8, J9, J10); grouped by the ESD array they share; the places are assumptions for the body revision |
| Camera (SH 5-pin, J4) | main board | CONTROL, right end |
| Second button (PH, J17) | main board rear edge | CONTROL, rear edge |
| Debug (Tag-Connect J16, serial pads) | main board | CONTROL, on top of the stack: reachable through a hole in the lid |

## 6. Circuit additions

Only the seam connectors: J20, J21 (POWER), J22, J23, J24 (DRIVES), J25, J26 (CONTROL), hand-made components in each board's
`parts/seam_parts.ato` with stock KiCad footprints. Mechanical additions: three fiducials and four mounting holes on each board.
No series resistor and no capacitor was added: every rail already has its capacitors where it enters a block (the drivers'
bulk and VM capacitors, the regulators' inputs, the sensor switch), the logic lines are slow (I2C at 400 kHz, enables, faults)
or are PWM inputs driven by the supervisor over a few centimetres; the analog lines have their 10 nF or 100 nF at one end.
For the PWM lines (`MOT_x_INy`), the firmware should set the supervisor's GPIO output speed to its lowest setting (slower
edges, less coupling into the neighbouring pins); the motor PWM does not need fast edges.

## 7. Charger placement constraints (POWER)

Written as rules in `power/layout_power.py` (C1..C5) and kept by its tables; from TI's layout guidance as summarised in
`board/charger.ato` ("Layout rules from the DS").

- C1: U2 turned 180 degrees: its power pins (VSYS 25, SW2 26, GND 27, SW1 28, PMID 29) face the rear; L2 sits behind it, SW1
  and SW2 run straight back to L2 on the top layer. The PMID capacitors sit at pin 29's side, the SYS capacitors at pin 25's.
  TI's rule 2 (SW1, SW2 to the inductor through vias under the IC to an inner layer) is not followed: a via between or on
  0.4 mm pads is not possible under the PCBWay rules; the top-layer path is about 9 mm.
- C2: GND is pin 27 only (no exposed pad). It is fed by a 0.2 mm copper tongue straight out between SW1 and SW2 to two ground
  vias beyond the pad end; no via on any pad. The capacitors' ground pads return to the same top-layer ground and through their
  own vias to In1. (`control/escape_trial.py` drew this: tongue 0.25 mm from the SW tracks, the vias 0.166 mm from them.)
- C3: nothing in the corridor between U2's rear pins and L2 (keep-out box in the script); no signal under SW1/SW2 on In2 or
  the bottom; In1 under them solid ground.
- C4: VBUS capacitors and the snubber at the VBUS pins (right side, toward the USB-C input); BAT capacitors at pins 22/23 (left
  side, toward the BATFET Q1 and the shunt); REGN and BTST capacitors at their pins.
- C5: the front side of U2 (QON, CE, SCL, SDA) kept free of parts for the lines to J21; BATP and the NTC on the sides, away
  from the switch nodes.

## 8. Feasibility, per board, with numbers

From the layout scripts' checks (run them to reproduce) and `control/escape_trial.py`:

| | POWER | DRIVES | CONTROL |
|---|---|---|---|
| Parts placed, overlaps | 98 + holes, fiducials; 0 | 52; 0 | 125; 0 |
| Fill of the top side (courtyards) | 1908 mm2: 38 % of the board, 47 % of the usable area | 1274 mm2: 25 % / 31 % | 2203 mm2: 44 % / 54 % |
| Ratsnest (planes left out) | GND, VSYS out: 123 connections, 1099 mm | GND out: 83 connections, 986 mm | GND, +3V3_AON out: 214 connections, 2787 mm |
| Straight-line crossings (different nets) | 171 (146 pairs of nets) | 94; 83 without the VMOT pour (69 pairs of nets) | 906 (771 pairs of nets) |
| Routing demand (RUDY) against the signal layers | peak 0.33, 95th percentile 0.16 (2 layers) | peak 0.51, 95th percentile 0.24 (1 layer) | peak 0.54 at the supervisor's front edge, 95th percentile 0.31 (2 layers) |
| DRC, all but unconnected items | 5: silk of J1 at the edge (2), silk of J2 over its own pads (2), J1's footprint differs from its library copy (1) | 2: silk of J5 over its own pads | 3: silk of J17 over its pads (2), J16's library copy (1) |

For scale, the same measure on the routed single board (`board/`) gives a peak of 0.52 against two layers, 0.26 against the
four signal layers it was routed on: CONTROL is as dense as the single board's densest spot but has half the signal layers,
POWER is lighter, DRIVES on one signal layer is at the single board's two-layer level. The crossing counts are of straight
ratsnest lines and overstate what routing meets; they serve to compare placements.

**Pin escape under the PCBWay rules** (track 0.127, clearance 0.152, via 0.60 / 0.30, no via on a pad):

- A track between two pads needs 0.152 + 0.127 + 0.152 = 0.431 mm. U2 (BQ25798, 0.4 mm pitch, pads 0.2 wide): gap 0.2 mm (0.25 on
  the power row at 0.45 mm pitch): no. U12 (LQFP-64, 0.5 mm, pads 0.3): gap 0.2: no. U10 (gyro LGA-14, 0.5 mm, pads 0.28): 0.22:
  no. Every pin leaves straight out.
- Parallel 0.127 mm escapes leave 0.273 mm (U2), 0.373 mm (U12, U10) between them: above 0.152.
- Vias must be 0.752 mm apart centre to centre at least; one via per pad straight out does not fit at 0.4 or 0.5 mm. The trial
  puts the vias in two staggered rows, consecutive vias 0.6 mm apart along the edge (1.2 mm within a row), a far-row track passing
  between two near-row vias with 0.236 mm clearance, the fan angled out (worst gap between angled tracks 0.155 mm on U2, 0.153 mm
  on U12, 0.366 mm on U10).
- Worst case tried: EVERY pad to its own via (shared where adjacent pads are one net). DRC clean for clearance, width, via size,
  ring, hole spacing and shorts on all three; vias at least 1.10 (U2), 1.30 (U12), 0.50 mm (U10) from any pad. Room taken: via
  rows 1.4 and 2.0 mm beyond U2's pad ends (fan-out box 9.0 x 9.0 mm), 1.6 and 2.2 mm for U12 (17.9 x 17.9 mm), 0.8 and 1.4 mm
  for U10 (6.6 x 6.1 mm). Pictures: `power/escape_U2.png`, `control/escape_U12.png`, `control/escape_U10.png`.
- In the placements: no part within 2.2 mm of U12's pad ends nor 1.4 mm of U10's. Within 2.3 mm of U2's pad ends sit only U2's own
  capacitors (C11, C12 BTST; C13 PMID 10 uF; C16 PMID 0.1 uF; C19, C20, C23 SYS 10 uF; C24 SYS 0.1 uF), whose pins join on the
  top layer without vias, as TI asks; U2's signal pins on the front, left and right keep their room.

**Verdict:**

- POWER: holds on 4 layers, one side. Room is ample (47 % of the usable area), demand low (0.33 peak). The tight points are the
  charger's power stage (C1..C5) and the single ground pin; both are placement-compatible.
- DRIVES: 2 layers and one side are credible: 31 % fill, the drivers' power paths are short and on top, VMOT a top pour. What
  remains open is the number of short jumps under the ground plane; 69 pairs of nets cross on straight lines, many of which
  routing avoids by going round. If more than about 15 to 20 jumps (each a slot in the ground plane) are needed, DRIVES goes to
  4 layers, at PCBWay's 4-layer price.
- CONTROL: 4 layers and one side hold for placement (54 % of the usable area, no overlap, the supervisor's full fan-out room
  kept). Routing is the tightest of the three: twice the single board's demand per signal layer at the supervisor's front edge.
  If it does not route, In2 (+3V3_AON) becomes a third signal layer with 3.3 V as a pour there; a 6-layer board is not needed
  for that.
- Assembly: all three single-sided, 100 x 50 mm (no panel), fiducials on the part side; the smallest passives are 0402 as on
  the single board; the 0.4 mm QFN (U2) is the finest pitch (whether PCBWay assembles 0.4 mm QFN is an open question in `PCBWAY.md`).
- Mechanically the split asks a lot of the body (section 3): a 46 mm stack and 17 mm of the fan scroll.

## 9. Netlist equivalence

`control/split_equiv.py` reads the four board files (`board/` and the three new ones, written by `ato build`), joins the three
new netlists through the seam pinouts (union of nets pin k to pin k in each column) and compares with the old board: parts by
designator (address, maker part number, LCSC number, footprint and pad numbers equal), nets by name and by the set of
designator.pad they join. Result (2026-12-05):

    old board: 268 footprints (holes aside), 174 nets
    parts: 268 of 268 old footprints found once each
    joined nets: 174, of them on two boards: 18, on three: 14
    connections: 174 of 174 old nets equal (same name, same designator.pad set) after joining
    RESULT: equal ... the only additions are the seam connectors, fiducials and mounting holes listed in ADDITIONS.

The script was also run on a copy with two seam pins swapped (J23 pins 9 and 10): it reported the difference and exited 1.

## 10. How to rebuild

In each of `power/`, `drives/`, `control/` (offline, as in `board/NOTES.md`; twice after a netlist change, the first with
`--no-keep-net-names`):

    HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build
    python3 layout_control.py      # in control/ first: the boards below check their heights against the board above
    python3 layout_drives.py       # in drives/
    python3 layout_power.py        # in power/
    python3 control/split_equiv.py
    python3 control/escape_trial.py   # about 10 minutes

The board files were seeded from the old board (its footprints of each block, so the designators carry over); the seam
connectors were renamed J20..J26 once by hand in the board files, which atopile keeps.

## 11. Open questions

1. The body: which of the two ways in section 3 (move the fan back about 17 mm, lower the deck or raise the lid by about
   26 mm), or a lower-profile joining with its costs.
2. USB-C: a panel-mount extension from the shell to J1, or a stack place with J1 at the shell.
3. Samtec ESQ: whether PCBWay sources these for turnkey assembly; the catalogue's processing line was read as "Lead-Free
   Solderable: No, Lead Wave only" from the PDF's text, which needs checking on the current product page before ordering
   (the parts are wave or hand soldered in any case); the -14 tail enters the socket below by about 8 mm at 15.24 mm pitch by
   this file's arithmetic (tail 12.19 mm taken from the board's top face: 10.59 mm below a 1.6 mm board, tip 3.05 mm above the
   board below, socket 11.05 mm tall), more than the catalogue's 3.68..6.35 mm insertion depth for TSW posts: confirm on the -14 drawing.
4. Standoffs: 13.64 mm between boards is not a stock length; a pitch of 15.6 mm on 14 mm spacers is the alternative.
5. Sensor, camera and button connector places (section 5) are assumptions for the body revision.
6. SW1 (charger QON button) is covered in the stack; keep it for bench use or drop it in favour of J17.
7. The I2C bus has less rise-time margin (section 2); 2.2 k pull-ups would restore it if the routed bus measures high.
8. PCBWay points still open in `PCBWAY.md`: whether a 0.4 mm QFN is in their assembly range, whether inner-layer copper counts
   in the 3.5 mm edge rule, the fiducial mask opening (1.7 mm on their assembly page, 2.0 mm used here as on the other boards),
   and their default 4-layer stackup.

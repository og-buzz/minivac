# Three-board split of the main board: POWER, DRIVES, CONTROL, joined by cables (placed and routed)

The crowded 6-layer main board (`board/`, 145.3 x 49.3 mm, parts on both sides) is replaced, as a trial, by three simpler
boards: `power/`, `drives/`, `control/`. The aim is manufacturability at PCBWay with its standard rules (`PCBWAY.md`): anyone
can order the boards assembled without special requests, and anyone can buy or crimp the cables. The objectives are
reliability and battery life.

The first version stacked the boards on Samtec ESQ stacking sockets; the stack was 46 mm tall and did not fit the body. This
version does not stack them. POWER and CONTROL lie flat side by side on the upper level; DRIVES sits on its own over the drive
motors. The boards are joined by three cables (section 2). The places of the boards in the body are not fixed yet.

The placement stage (parts, nets, outlines, holes, fiducials, every part placed by script) was followed on 2026-12-06 by routing:
all three boards are routed on 4 layers, and the three layout scripts report 0 unconnected items and 0 DRC errors (section 9).
`board/`, `pack/` and `camera/` are unchanged (not re-checked here). Nothing was ordered or uploaded.

| Board | Size (mm) | Copper layers | Parts on | Footprints (from the old board + added) | Fill of the top side |
|---|---|---|---|---|---|
| POWER | 76 x 46 (was 100 x 50) | 4 (In1 GND, In2 VSYS) | top only | 96 + 9 = 105 | 62 % of the board, 70 % of the usable area |
| DRIVES | 71 x 44 (was 100 x 50) | 4 (In1 GND, In2 VMOT; 2 until 2026-12-06) | top only | 49 + 20 = 69 | 60 % / 69 % |
| CONTROL | 87 x 50 (was 100 x 50) | 4 (In1 GND, In2 +3V3_AON) | top only | 123 + 12 = 135 | 65 % / 72 % |

The outlines were 100 x 50 mm only because that is PCBWay's smallest board for assembly without a panel; since 2026-12-06 the
boards are to be ordered "Panel by PCBWay" and each has the smallest outline that keeps every part, the holes and room to route
(section 4). "Usable area": inside the 1.0 mm edge margin, clear of the four holes. Added on every board: its cable connectors,
three fiducials, four mounting holes; on DRIVES also the side-brush channel (section 3, 11 parts). 96 + 49 + 123 = 268 = every
footprint of the old board apart from its four mounting holes.

## 1. Partition

By atopile instance (the instance names of `board/main.ato` are kept, so every part keeps its address and its designator):

| Board | Instances and parts |
|---|---|
| POWER | `pk` (XT30 pack input), `mon` (INA228 pack monitor and shunt), `chg_in` (USB-C input, fuse, TVS, CC parts), `chg` (BQ25798, BATFET, inductor, capacitors, NTC network, LED, QON button SW1), `aon` (always-on 3.3 V regulator), `vis5` (switched 5 V regulator), `mot.f1` (motor fuse F2), `vf.f1`, `vf.j_fanpwr`, `vf.cvf` (fan fuse F3, fan power connector J18, its 10 uF C79), `r_vs_t` (R115, top of the VSYS divider), the power test pads TP1, TP3..TP8, TP10, TP13, TP14, TP24 |
| DRIVES | `mot` without the fuse and without the encoder resistors and clamps: three DRV8231A with their IPROPI resistors, 10 k / 10 nF filters, input pull-downs, VM and bulk capacitors; J5, J6, J7; both encoder-supply switches with their diodes, 1 uF and pull-ups; the motor reference divider R62, R63; new: the side-brush channel `mot.ch_s` (U18, C92..C96, R120..R123) and its lead J27 |
| CONTROL | `sup` (STM32G0B1, decoupling, Tag-Connect J16, sounder, LED, charger wake parts), `sns` (sensor-rail switch, I2C switch, gyro, barometer, sensor connectors, ESD arrays, pull-ups), `vf` without the fan fuse and power connector (fan signal J19 with throttle and telemetry parts, second-button lead J17, camera lead J4 with its series resistors and ESD array), the encoder series resistors and clamps (R56, R57, R60, R61, D6, D12, D13, D15), the I2C pull-ups R38, R39, the bottom of the VSYS divider R114 with C39, test pads TP11, TP12 |

The modules were copied, not changed, apart from the side brush: `power/` holds copies of `regulator_3v3.ato`,
`regulator_5v.ato`, `pack_input.ato`, `monitor.ato`, `charge_input.ato`, `charger.ato` and a new `power_feeds.ato` (the motor
fuse and the fan power parts, moved with their comments); `drives/motor_drive.ato` is the old module without the fuse and the
encoder resistors and clamps, with the side-brush channel added; `control/` holds copies of `supervisor.ato` (three spare pins
now carry the side brush), `sensing.ato`, `fan_io.ato` (without the fan fuse and power connector) and a new
`encoder_clamps.ato` (the eight parts taken out of `motor_drive.ato`, same addresses `mot.port_x.rs_a` ...).

Choices made where the partition was open:

1. **Encoder 1 k series resistors and BAT54S clamps on CONTROL.** `board/motor_drive.ato` ("CLAMPS") puts the clamp on the
   supervisor side of the 1 k because the STM32's FT pins have no diode to VDD; they protect the supervisor's pins, so they sit
   at those pins. They also take a fault that comes in through the cable. The 10 k pull-ups and the encoder supply stay on
   DRIVES at the motor connectors; cable B carries `ENC_x_y_CN` (the connector-side nets).
2. **VSYS divider split across a cable.** R115 (1.0 M from VSYS) on POWER, R114 (270 k) and C39 (100 nF) on CONTROL at the
   ADC pin. VSYS never reaches a cable; cable C carries `VSYS_SNS`, a node behind 1 M with 100 nF at the far end, so a short
   in the cable draws 13 uA.
3. **Charger wake circuit and the second button on CONTROL.** Q5, D7, R93, R94 (supervisor's QON drive and read-back) and
   J17, R96, D10 (second button) all act on `CHG_QON`; on CONTROL only that one slow line crosses. SW1 (QON button) and the
   charger LED stay with the charger on POWER; J17 is the button in use, SW1 is for bench use.
4. **Fan.** The power side (F3, J18, C79) is on POWER next to VSYS; the signal side (J19 with its throttle and telemetry
   parts) stays on CONTROL (keeping J19 on POWER would have cost two cable lines, `FAN_THR`, `FAN_TLM`).
5. **Motor fuse F2 on POWER**, so the power cable carries fused VMOT, as the fan feed is fused at its source.
6. **Current-sense filters (10 k / 10 nF) on DRIVES.** The 10 k keeps the cable wire off the IPROPI regulation node, and the
   10 nF makes the wire low impedance at the drivers' end.
7. **One pair of I2C pull-ups**, on CONTROL (where three of the five bus devices are); SDA and SCL test pads with them.

## 2. Cable joins

Three cables, one per pair of boards, each a straight cable (wire k on pin k at both ends). The board-side connectors are
right-angle through-hole headers on the FRONT edge (y = 0) of each board, their mating face 1.0 mm inside the edge (section 5), so
that the plug and the cable lie beyond the edge and add no height over the board.

| Seam | Boards | Board connectors | Family, why | Pins | Cable |
|---|---|---|---|---|---|
| A | POWER - DRIVES | J20 (POWER), J22 (DRIVES): Molex 43045-0400, LCSC C122413 | Micro-Fit 3.0, 3.0 mm, locking wire-to-board power connector: motor current, latch, polarised housing; 8.5 A per contact as listed (LCSC) against 1.15 A | 2 x 2 | 4 x 20 AWG (two VMOT, two GND: every cavity wired), 60 to 150 mm |
| B | DRIVES - CONTROL | J23 (DRIVES), J25 (CONTROL): Ckmtw B-3000R26P-0110, LCSC C146626 | Shrouded IDC box header, 2.54 mm, centre key: logic and readings at milliamps, one flat cable for 26 lines, sockets pressed in a vice | 2 x 13 | 26-way 1.27 mm flat cable, 28 AWG, 60 to 150 mm |
| C | POWER - CONTROL | J21 (POWER), J26 (CONTROL): Xunda XDJN200-2-10-W-5.7-G0, LCSC C22371480 | Box header like B's, but 2.00 mm pitch: a cable C socket cannot mate with B's 2.54 mm headers, nor B's with C's (below) | 2 x 10 | 20-way 1.0 mm flat cable, 30 AWG (assumed), 60 to 150 mm |

Current per pin decided the family: only seam A carries motor current; the largest current on a flat-cable pin is 0.25 A
(a ground pin of C, below), against 1 A per contact of the IDC sockets (LCSC listings, both pitches) and 3 A (B) and 2 A (C) of
the headers.

The pin counts: B needs 21 lines that are not ground (18 signals and three static lines) and C 15. Of the larger sizes, Ckmtw's
right-angle 2.54 mm header and its socket are both in the parts database for 2 x 10, 12, 13, 17, 20; 2 x 15 has a header but no
socket. Both headers sit side by side on CONTROL's front edge, between the front holes' keep-outs, and so set that board's width:
J25 (2 x 13, 2.54 mm) takes 41.7 mm and J26 (2 x 10, 2.00 mm) 28.4 mm of courtyard. Hence 2 x 13 for B with 5 grounds; the
static lines (`+3V3_SNS`, `MOT_VREF_EN`, `+3V3_AON`, low impedance at the CONTROL end) serve as further returns between groups.

**Not reversible, not swappable:** the Micro-Fit housing is polarised and latches; the box headers' shrouds take the IDC
socket's key one way only. The power cable cannot meet a box header. Cables B and C have different pitches (until 2026-12-06
both were 2.54 mm, and a 2 x 10 socket could be pushed into the 2 x 13 header). Now: B's socket (2.54 mm, 2 x 13, about
38 x 6 mm) is longer and wider than C's whole 2.00 mm header body (27.3 x 5.7 mm outside, maker's drawing), so it cannot enter
that shroud. C's socket (2.00 mm, 2 x 10, 21.1 x 4.2 mm) is small enough to enter B's 2.54 mm shroud, but its contact holes
stand on a 2.00 x 2.00 mm grid and the header's pins on 2.54 x 2.54 mm: along a row the offset grows by 0.54 mm a pin, so only
one or two neighbouring columns can line up at a time and the other pins stand on the socket's face; it cannot be pushed on far
enough for a contact to touch a pin. This is reasoned from the two makers' drawings; it was not tried with parts (open
question 4). Silkscreen labels at the routing stage: "A PWR", "B DRV-CTL", "C PWR-CTL".

**Fast edges and their returns:** every pair of fast lines lies beside a ground wire in the flat cable: the bridge inputs
(PWM, 25 kHz, firmware sets the slowest GPIO speed), the encoder channels, and on C the I2C lines, each of which has a ground
wire on both sides. The current readings and the other analogue lines sit between a ground wire and a static line, never
beside a bridge input or an I2C line. No SPI line crosses a cable (the gyro and the flow sensor are on CONTROL).

### Seam A, power cable (J20 on POWER, J22 on DRIVES)

| Pin | Net | Current |
|---|---|---|
| 1, 2 (row nearer the edge) | VMOT | 2.3 A worst in all (wheel, brush-roll bridges in current regulation at 0.65 A each, side brush at 0.33 A) = 1.15 A per pin; at the 5 A fuse rating 2.5 A per pin |
| 3, 4 | GND | 1.8 A worst (the rest of the motor return goes through cables B and C, below) = 0.9 A per pin |

Wire: 20 AWG (the terminal takes 20 to 24 AWG). 2.3 A in 2 x 150 mm of 20 AWG (33 mohm/m) loses 0.02 V; the contacts
(10 mohm each, assumed) a little more.

### Seam B, flat cable DRIVES - CONTROL (J23 on DRIVES, J25 on CONTROL)

Pin k is wire k; odd pins in the header row nearer the board's middle, even pins 2.54 mm nearer the edge.

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | ENC_L_A_CN | 2 | ENC_L_B_CN |
| 3 | GND | 4 | SW_FAULT |
| 5 | +3V3_SNS | 6 | MOT_L_IN1 |
| 7 | MOT_L_IN2 | 8 | GND |
| 9 | MOT_L_ISNS | 10 | MOT_B_ISNS |
| 11 | MOT_VREF_EN | 12 | MOT_B_IN1 |
| 13 | MOT_B_IN2 | 14 | GND |
| 15 | MOT_S_IN1 | 16 | MOT_S_IN2 |
| 17 | +3V3_AON | 18 | MOT_S_ISNS |
| 19 | MOT_R_ISNS | 20 | GND |
| 21 | MOT_R_IN1 | 22 | MOT_R_IN2 |
| 23 | GND | 24 | ENC_R_A_CN |
| 25 | ENC_R_B_CN | 26 | ENC_R_FAULT |

Currents: signals and readings at milliamps; `+3V3_SNS` only drives the two encoder switches' enable pins; `+3V3_AON` (pin 17)
feeds the two encoder-supply switches: 22 mA in use (two encoders at about 11 mA), 0.2 A if both switches sit at their
100 mA limit; ground pins 0.11 A each worst (the motor-return share, below). Lines compared with the stacked version: 3 new
(`MOT_S_IN1`, `MOT_S_IN2`, `MOT_S_ISNS`, the side brush) and `+3V3_AON`, which DRIVES took from the pass-through of seam C
before; 21 lines that are not ground (17 before) and 5 grounds (7 before).

### Seam C, flat cable POWER - CONTROL (J21 on POWER, J26 on CONTROL)

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | GND | 2 | SCL |
| 3 | GND | 4 | SDA |
| 5 | GND | 6 | +3V3_AON |
| 7 | +3V3_AON | 8 | CHG_INT |
| 9 | CHG_STAT | 10 | MON_ALERT |
| 11 | CHG_CE | 12 | VIS_EN |
| 13 | CHG_QON | 14 | GND |
| 15 | VSYS_SNS | 16 | CC1_SNS |
| 17 | CC2_SNS | 18 | GND |
| 19 | +5V_VIS | 20 | +5V_VIS |

Currents: `+3V3_AON` about 0.43 A peak in all (sensor rail at its 245 mA budget, two encoder supplies at their 75 mA typical
limit, the supervisor and the rest taken as 30 mA; it now feeds DRIVES through CONTROL) = 0.21 A per pin; `+5V_VIS` 0.4 A
peak (camera board's module, `camera/layout_camera.py`) = 0.2 A per pin; ground pins 0.25 A each worst.

### Ground loop

The three cables close a ground loop (POWER - DRIVES - CONTROL - POWER), so part of the motor return runs through the flat
cables. Estimate, with assumed resistances (20 AWG 33 mohm/m; flat-cable wire 0.22 ohm/m for B's 28 AWG and 0.34 ohm/m for C's
30 AWG; 10 mohm per Micro-Fit contact and 20 mohm per IDC contact, not taken from the makers' sheets), at the worst motor
current (2.3 A, every bridge at its limit) with CONTROL's own loads (0.68 A); recalculated on 2026-12-06 for cable C's 1.0 mm
flat cable:

| | 60 mm cables | 100 mm | 150 mm |
|---|---|---|---|
| Ground path resistance A / B / C (mohm) | 11.0 / 10.6 / 12.1 | 11.7 / 12.4 / 14.8 | 12.5 / 14.6 / 18.2 |
| Ground current A / B / C (A) | 1.79 / 0.51 / 1.19 | 1.87 / 0.43 / 1.11 | 1.94 / 0.36 / 1.04 |
| DRIVES above POWER / CONTROL above POWER / DRIVES above CONTROL (mV) | 20 / 14 / 5.4 | 22 / 16 / 5.3 | 24 / 19 / 5.3 |

Effects: the current readings (made at DRIVES, converted at CONTROL) read 5.4 mV high at most: 2.4 mA on a wheel or the brush
roll (2.25 V/A), 1.2 mA on the side brush (4.41 V/A); `VSYS_SNS` reads 19 mV low at most (0.16 % of 12 V); the CC readings
and the logic levels move by under 20 mV. None matters. In normal running (wheels well under their limit) the figures are a
fraction of these. The flat-cable ground contacts carry 0.24 A at most against 1 A. Not done: a single ground path (one board
as the only link), because then every logic line between the other two would have its return through a third board.

### I2C across cable C

The bus runs from POWER (charger, monitor) through J21, cable C and J26 to CONTROL. Straight-line lengths from the placement
(minimum spanning tree over each net's pads, compact outlines, 2026-12-06): SCL 27 mm on POWER and 73 mm on CONTROL (100 mm,
the longer line), SDA 26 + 64 mm. With 1.3 times that routed at the 2 pF/cm of `board/main.ato` (26 pF), 2 pF per mated contact
(assumed, 4 pF) and 9 pF for 150 mm of flat cable (60 pF/m between two ground wires, assumed, not from a maker's sheet; the
1.0 mm cable of C has about the same ratio of pitch to wire diameter as a 1.27 mm 28 AWG cable, about 3.3, so about the same
capacitance per metre), the bus sum of `board/main.ato` becomes 10 + 4 + 28 + 5 + 1 + 26 + 4 + 9 = 87 pF: rise time
0.8473 x 3.3 k x 87 pF = 243 ns, under the 300 ns of fast mode and under the 107 pF the 3.3 k pull-ups allow. Less margin than
on the single board (68 pF), more than on the 100 x 50 mm boards (97 pF); measure at bring-up; 2.2 k pull-ups restore it.

**When a cable is unplugged** (bench work), every line that commands something has its pull-down on the board that obeys it,
as on the single board: motor inputs (R48 etc., DRIVES), VREF divider to ground through R62 (ITRIP 0 with MOT_VREF_EN open),
VIS_EN (100 k in the 5 V regulator, POWER), CHG_CE (POWER), SNS_EN (CONTROL); QON has the charger's internal pull-up. Without
cable B the encoder switches get no `+3V3_AON` and are off.

## 3. Side-brush channel (DRIVES)

A fourth DRV8231A for a 12 V N20 side-brush gearmotor (0.08 A running, 0.75 A stall; motor not chosen yet), made exactly as
the other three (`drives/motor_drive.ato`: the channel module was split into `MotorChannelBase` and two variants so that this
one has its own IPROPI resistor; the old channels keep every address):

- U18 DRV8231ADDAR with C94 (100 nF), C95 (10 uF), C92 (100 uF hybrid polymer) at VM, C96 (100 nF) at VREF, R122, R123 (100 k
  input pull-downs), R120 / C93 (10 k / 10 nF reading filter), and its 2-pin lead J27 (JST S2B-PH-K-S, as the brush roll's J5).
- R121 = RIPROPI. For 0.30 A with the shared VREF of 1.318 V: 1.318 / (0.30 x 1500 uA/A) = 2.93 kohm, which is not a standard
  value (E96: 2.87, 2.94, 3.01 k), so **2.94 kohm** (UNI-ROYAL 0603WAF2941T5E, LCSC C22909, 1 %): ITRIP = 0.299 A nominal,
  about 0.27 to 0.33 A with the mirror error of +/-6 % (given by TI at 1 A only; at 0.3 A unverified). Reading 4.41 V per
  ampere: 0.35 V at the running current, 1.32 V at the limit, full scale 0.75 A. The part was not stored locally and was made
  by hand (`drives/parts/UNI_ROYAL_0603WAF2941T5E/`, footprint and symbol copied from the 1.5 kohm part).
- Supervisor pins (former spares; pin data from the pin table of `board/REVIEW-control.md`): PA2 (pin 19, ADC_IN2) reads
  `MOT_S_ISNS`; PB13 (pin 33) and PB15 (pin 35) drive `MOT_S_IN1`, `MOT_S_IN2` as GPIO outputs. The ROM bootloader puts only a
  pull-down on PB13 and PB15 (SPI2 inputs), which holds the bridge off like its own pull-downs; it drives PA2 high (USART2_TX)
  into the reading filter, 0.26 mA, harmless with the bridge off.
- **Timer:** no free timer channel reaches any spare pin: TIM3 (wheels), TIM15 (brush roll), TIM1, TIM2 (encoders), TIM16
  (fan), TIM17 (fan telemetry), TIM14 (sounder) are taken; TIM4 and the LPTIMs have no spare pin. Firmware options: (a) on and
  off, with the bridge's 0.30 A limit (the motor runs at its own speed); (b) software PWM from a basic timer (TIM6 or TIM7) by
  DMA to the port's set/reset register, at a lower PWM frequency; (c) PB15 as TIM15_CH2 (AF5 in ST's port B alternate-function
  table, read for this change; re-check before use), which repeats the brush roll's IN2 waveform, so the side brush runs at the
  brush roll's duty. Open question 5.
- Seam B lines added: 3 (`MOT_S_IN1`, `MOT_S_IN2`, `MOT_S_ISNS`).
- **Left unfitted:** leave U18, C92..C96, R120..R123 and J27 off (mark them "do not fit" in the BOM). Nothing else uses them:
  VMOT, GND and VREF lose a load only; `MOT_VREF` then has three 100 nF (settling about 9 ms instead of 12 ms); the three
  wires of cable B end open at DRIVES; firmware keeps PB13, PB15 low and does not read PA2.

## 4. Placement and what it asks of the body

**Outlines (2026-12-06).** The boards are ordered "Panel by PCBWay" (`PCBWAY.md` on main, "Panels": PCBWay panelises the
single-board files and adds break-away rails), so each outline is now the smallest rectangle that holds every part at the
placement rules with room to route. Each layout script takes a trial outline (`--trial --size WxH`, board file untouched); the
sizes tried, with the placement checks' verdict and the fill of the usable area:

| Board | Tried | Chosen | Why this size |
|---|---|---|---|
| POWER | 72 x 45 (an earlier table): 8 test pads find no room; 74 x 46: places, 72 %; 76 x 44: 2 test pads no room, J2 in a hole's keep-out; 80 x 46: 66 % | 76 x 46, 70 %, 3496 mm2 (70 % of the old area) | The front edge holds J20 and J21 side by side, the left end the XT30 and the thermistor lead, the right end USB-C; 74 x 46 places too, but the charger's power stage and the motor, fan and pack paths want copper area on the top layer that the routing-demand figure does not count |
| DRIVES | 70 x 40 to 70 x 44 (an earlier table, bulk capacitors beside the drivers): one or two bulk capacitors find no room; 71 x 42: places, 73 %, routing demand 95th percentile 0.37; 71 x 46: 66 % | 71 x 44, 69 %, 3124 mm2 (62 %) | Width: J22 and J23 side by side between the front holes' keep-outs (8.1 .. 61.6 mm) and the drive-motor leads at the ends; one signal layer at the time (2 layers until 2026-12-06), so the routing demand decided the height |
| CONTROL | 87 x 47: 13 parts no room; 87 x 48: the two I2C test pads no room | 87 x 50, 71 %, 4350 mm2 (87 %) | Width: J25 (41.7 mm of courtyard) and J26 (28.4 mm) side by side between the front holes' keep-outs need 86.5 mm; the height is what the 125 parts then need |

A rectangle suits all three: every board has cable headers along its front edge and leads at the ends and the rear, and the
parts fill the corners up to the hole keep-outs; no other shape was found clearly better. Holes: four M3 per board, three 4 mm
in from two edges, the fourth moved so that a board turned by 180 degrees does not fit its bosses: POWER (4, 4), (72, 4),
(4, 42), (66, 42); CONTROL (4, 4), (83, 4), (4, 46), (77, 46); DRIVES (4, 4), (67, 10), (4, 40), (67, 40) (its front-right
hole 10 mm back from the front edge instead of 10 mm in from the right edge, so that the rear row keeps its width for the four
bulk capacitors). The holes moved with the outlines; the body's bosses are not drawn yet (open question 1).

Connectors on the outlines (board-local mm, x from the left end, y from the front edge; courtyard extents; mating faces 1.0 mm
inside the edge for the cable headers):

| Board | Front edge (y = 0) | Left end (x = 0) | Right end | Rear edge |
|---|---|---|---|---|
| POWER 76 x 46 | J20 seam A x 8.1 .. 19.3; J21 seam C x 19.8 .. 48.2, centred in front of the charger U2 (its I2C, QON and CE pins face it) | J3 XT30 y 14.8 .. 29.2; J2 pack thermistor y 29.9 .. 36.1 | J1 USB-C y 14.7 .. 25.3 (front face on the edge, courtyard 0.5 mm past it); J18 fan power y 28.1 .. 37.1 (mating face toward +x) | none (no plug leaves the rear edge) |
| DRIVES 71 x 44 | J22 seam A x 8.1 .. 19.3; J23 seam B x 19.9 .. 61.6, the lines ordered left to right as the drivers sit | J6 left drive motor y 17.2 .. 26.8; J5 brush roll y 28.2 .. 35.0 (behind J6, mating face toward -x) | J7 right drive motor y 17.2 .. 26.8; J27 side brush y 28.2 .. 35.0 (behind J7, mating face toward +x) | none (no plug leaves the rear edge); the four bulk capacitors in a row along it |
| CONTROL 87 x 50 | J25 seam B x 8.1 .. 49.8; J26 seam C x 50.1 .. 78.5; the supervisor behind them | J12, J11, J13 drop sensors y 8.0 .. 32.5 | buzzer y 12.3 .. 24.7; J4 camera y 25.6 .. 34.5 | J14 flow x 9.6 .. 19.4; J19 fan signal x 21.0 .. 32.0; J17 button x 32.8 .. 39.0 (the one plug left on a rear edge; the packaging study allows it to stay); J8, J9, J10 barometer and bumps x 50.5 .. 71.7 |

The headers' courtyards reach 15.7 mm (2.54 mm headers) and 11.2 mm (2.00 mm header) back from the front edge. Moves
the compact outlines caused: on DRIVES the four 100 uF bulk capacitors from beside their drivers to a row along the rear edge, all lying flat
(x 8.0 .. 17.3, 17.9 .. 27.2, 43.9 .. 53.2, 53.6 .. 62.9, so the brush and side-brush plugs at the ends clear them; the 0.1 and 10 uF stay at the pin); on CONTROL the sounder from the rear
right to the right end in front of the camera lead; FID positions on all three (each kept 5 mm in from the edges and 4 mm from
the holes). Rear edge clear of plugs (2026-12-06, body packaging study): POWER's fan power J18 moved from the rear edge to the right end behind USB-C, DRIVES' J5 and J27 to the left and right ends behind J6 and J7, without a change of outline; POWER's regulator inductor L3 moved 4.4 mm left to make room for J18, and the bench button SW1 (QON) moved from the right end to the front-centre of the board (it is bench use only; at the routing stage 88 of POWER's 105 parts were placed again, `power/README.md`, but connectors, holes, fiducials and the outline did not move), DRIVES' fiducial FID2 from (65.5, 30.5) to (65.5, 15.0). The time-of-flight lead J15 stays behind J25 (top entry), the gyro U10 left of the supervisor.

Heights (tallest parts, mated): POWER J18 11.0 mm (fan power, VH), J20 10.0 mm (Micro-Fit, assumed, Molex drawing not read);
DRIVES J22 10.0, J23 8.8, the bulk capacitors 7.7; CONTROL J19 9.8 (fan signal, XH vertical), J25 8.8 (LCSC listing), J26 and
POWER's J21 5.7 (the 2.00 mm header, maker's drawing), the SH leads about 6. So each board needs about 11 mm above its top face plus 1.6 mm board and whatever its standoffs take,
against the present bay's 19.9 mm (deck Z 53.6 to the lid's underside Z 73.5 in `cad/layout.py`).

Room beyond the edges for plugs and cables (estimates): about 20 mm in front of each front edge (IDC socket or Micro-Fit
housing, then the bend of the flat cable or wires); about 12 mm beyond POWER's left end (XT30, pack thermistor) and right end (fan power J18, behind USB-C), DRIVES' ends
(drive-motor plugs J6, J7 and, behind them, brush J5 and side brush J27) and CONTROL's rear edge (button J17).
Assumed arrangement for the cable lengths: POWER and CONTROL long edge to long edge (about 87 x 96 mm with a gap), DRIVES below
them over the motors, 60 to 150 mm of cable between any two front edges. If POWER sits behind CONTROL, cable C runs from POWER's
front edge round CONTROL's end to its front edge; moving J26 to CONTROL's rear edge would shorten it, but that edge holds the
sensor leads (open question 1).

## 5. Layers and sides

- Stackup, all three boards: 4 copper layers, 35 um copper everywhere, dielectrics 0.11 / 1.13 / 0.11 mm (Er 4.29 / 3.96),
  written into each board file by `control/splitlib.py` (`STACKUP_4L`) from PCBWay's 1.6 mm 4-layer table (read 2026-12-08).
  PCBWay's pages give more than one 4-layer build and the build it makes for an order is unconfirmed; details and sources in
  `PCBWAY.md`, "Stackup written into the three split boards". Hole-wall copper: PCBWay states 18 to 25 um.
- POWER: 4 layers, 1.6 mm, routed (2026-12-06, 12 passes of Freerouting plus script-drawn power copper, `power/README.md`): In1
  solid GND (one piece of 2961 mm2, 85 % of the board, plus seven small pieces of about 1 mm2 at J21), In2 VSYS plane, no track
  on either; 824 track segments (F.Cu 664, B.Cu 160) and 336 vias (after the review fixes of 2026-12-08). All parts on top. J1 (USB-C) has its front face on the right
  edge (courtyard 0.5 mm past it, shell pads 1.9 mm from the edge), so that a USB plug can reach it.
- DRIVES: 4 layers since 2026-12-06, In1 solid GND with no track, In2 VMOT plane, all parts on top. Routed on 2026-12-06
  (`drives/README.md`): every connection, no DRC error, In1 one piece over 84 % of the board, In2 one piece over 81 %. The
  2-layer version before it (B.Cu a ground plane) routed with 35 jumps under the plane (152 mm in all).
- CONTROL: 4 layers, In1 GND (8 pieces, the largest 3547 mm2, 82 % of the board), In2 +3V3_AON plane (its only track is the
  +3V3_AON tie at J26, 2 segments), all parts on top; routed (again in full on 2026-12-08, then locally for the review fixes
  of 2026-12-09, `control/README.md`), 2160 track segments (F.Cu 1446, B.Cu 712) and 484 vias.
- Every board: four M3 holes with a copper keep-out of 3.5 mm radius (rule areas on every copper layer) and no part within
  4.0 mm of a hole centre (the holes are unplated); three fiducials (1 mm copper, 2 mm mask opening) on the top side, the dot's
  edge 5.0 mm or more from every board edge, no part within 2 mm of a fiducial centre and no fiducial within 4.0 mm of a hole
  centre (checked by the layout scripts).
- Edges (since 2026-12-06, when the boards became "Panel by PCBWay"): every courtyard at least 1.0 mm inside the outline, except
  J1 and the cable headers, whose mating faces (the body) are 1.0 mm inside the front edge (courtyard 0.45 mm). From PCBWay's
  layout guide (`PCBWAY.md` on main, "Panels"): a part body at least 0.5 mm from a board edge and 0.5 to 1.0 mm from a V-cut, a
  pad 0.3 mm from a V-cut, a track 0.5 mm from the edge; 1.0 mm keeps the boards fit for either V-cut or tab routing. The
  headers were 0.5 mm inside the edge before, at the limit for an edge and inside the V-cut range only at its low end. Copper
  to edge: 0.5 mm (`min_copper_edge_clearance` in each `.kicad_dru`; the inner planes are drawn 0.5 mm in). The 3.5 mm rule of
  PCBWay's assembly FAQ (rails when copper comes within 3.5 mm of an edge) is met by the break-away rails PCBWay adds to the
  panel; the boards no longer keep a 3 mm part margin of their own. J1 (USB-C) is the exception: its courtyard reaches 0.5 mm
  past the right edge of POWER, so that edge must be tab-routed, not V-cut, with the panel gap clear of it (open question 2).
- PCBWay rules written into each board's `.kicad_pro` and `.kicad_dru` by the layout scripts: track 0.127 mm, clearance
  0.152 mm, via 0.60 / 0.30 mm with 0.15 mm ring, via copper 0.152 mm from every pad, copper 0.5 mm from the edge, 1 oz
  (the boards are laid out with 1 oz inner copper too, as in the stackup above).
- All three boards single-sided for assembly (no part on the bottom): SMD reflow on top, the through-hole parts (POWER: J1's
  shell pins, J2, J3, J18, J20, J21; DRIVES: J5, J22, J23, J27; CONTROL: J17, J19, J25, J26) wave, selective or hand soldered
  from underneath.

## 6. Leads

| Lead | Was (single board) | Now |
|---|---|---|
| Pack (XT30, J3) and pack thermistor (PH, J2) | main board | POWER, left end, both mating toward -x |
| USB-C (J1) | front edge, 2.6 mm inside the shell | POWER, right end, front face on the board edge; reaching the shell needs either a board place at the shell or a USB-C panel-mount extension (open question 2) |
| Fan power (VH side entry, J18) | main board rear edge | POWER, right end behind USB-C, mating face toward +x |
| Fan signal (XH vertical, J19) | main board | CONTROL, rear left |
| Drive motors (SH side entry, J6, J7) | main board | DRIVES, left and right ends |
| Brush roll (PH side entry, J5) | main board | DRIVES, left end behind J6, mating face toward -x |
| Side brush (PH side entry, J27) | none | DRIVES, right end behind J7, mating face toward +x |
| Sensors (SH top entry, J8..J15) | grouped at the deck slots | CONTROL: drop sensors left end (J12, J11, J13), time-of-flight behind J25 at the left (J15; its lead must stay under 8 cm, `docs/ROADMAP.md`), flow sensor rear left (J14), barometer and bump switches rear right (J8, J9, J10); the places are assumptions for the body revision |
| Camera (SH 5-pin, J4) | main board | CONTROL, right end |
| Second button (PH, J17) | main board rear edge | CONTROL, rear edge |
| Debug (Tag-Connect J16, serial pads) | main board | CONTROL, top side |

## 7. Cable parts a builder needs

One robot needs one of each cable. Every part below is a stock part; the LCSC numbers were checked in the JLCPCB/LCSC parts
database on 2026-12-05 (part number, pin count, rating as listed there). The flat cable is not in that database.

| Cable | Part | Maker, part number | LCSC | Quantity |
|---|---|---|---|---|
| A | Receptacle housing, Micro-Fit 3.0, 2 x 2, with latch | Molex 43025-0400 | C122417 | 2 |
| A | Crimp terminal, female, tin, 20..24 AWG | Molex 43030-0001 | C259786 | 8 (plus spares) |
| A | Stranded wire, 20 AWG, red and black | any | | 4 x 60..150 mm (2 red, 2 black); all four cavities are wired, so that one failed crimp does not leave the motor return to cables B and C |
| B | IDC socket, 2 x 13, 2.54 mm, with strain relief | Ckmtw I-1010326P-B000 | C146595 | 2 |
| B | Flat cable, 26-way, 1.27 mm pitch, 28 AWG | for example 3M 3365/26 (UNVERIFIED: not in a parts source available here) | | 60..150 mm |
| C | IDC socket, 2 x 10, 2.00 mm | Ckmtw I-1012220P-B000 | C146591 | 2 |
| C | Flat cable, 20-way, 1.0 mm pitch (for 2.00 mm IDC), 30 AWG assumed | UNVERIFIED: no 1.0 mm flat cable found in a parts source available here; the socket's maker names none | | 60..150 mm |

Making them: cable A is crimped with a Micro-Fit hand crimp tool and the terminals pushed into the housings (pin k to pin k:
a straight cable; the housings' latches on the same side). Cables B and C: the sockets are pressed onto the flat cable in a
vice or an IDC press, both sockets on the same face of the cable with their keys the same way and the cable's marked wire on
pin 1 at both ends (wire k on pin k). Ready-made 2 x 13 flat cables with 2.54 mm IDC sockets at both ends, and 2 x 10 with
2.00 mm sockets, are sold in standard lengths and are the same thing; a 2 x 10 cable with 2.54 mm sockets does not fit cable C.

On the boards (in each board's BOM): Molex 43045-0400 (C122413) on POWER and DRIVES; Ckmtw B-3000R26P-0110 (C146626) on
DRIVES and CONTROL; Xunda XDJN200-2-10-W-5.7-G0 (C22371480) on POWER and CONTROL. Stock in the database: on 2026-12-05
34 626 Micro-Fit headers, 95 of the 2 x 13 header and 834 of its socket; on 2026-12-06 (re-read) 635 of the 2.00 mm 2 x 10
header and 870 of its socket, 834 of the 2 x 13 socket. B-3000R26P-0110 is the thin one.

## 8. Charger placement constraints (POWER)

Written as rules in `power/layout_power.py` (C1..C5) and kept by its tables; from TI's layout guidance as summarised in
`board/charger.ato` ("Layout rules from the DS").

- C1: U2 turned 180 degrees: its power pins (VSYS 25, SW2 26, GND 27, SW1 28, PMID 29) face the rear; L2 sits behind it,
  SW1 and SW2 run straight back to L2's pads on the top layer. The PMID capacitors sit at pin 29's side, the SYS capacitors at
  pin 25's. TI's rule 2 (SW1, SW2 to the inductor through vias under the IC to an inner layer) is not followed: a via between
  or on 0.4 mm pads is not possible under the PCBWay rules. The script puts L2's pads' front ends 9.8 mm behind U2's rear pin
  ends (6.6 mm until 2026-12-08, when L2 went 3.2 mm back to make room for a SYS 10 uF, C19, at pin 25 behind the 0.1 uF
  C24; `power/README.md`); the earlier figure "top-layer path about 9 mm" was not re-measured (unverified).
- C2: GND pins 10, 11 and 27 (U2 has no exposed pad) are joined on the top layer under U2's body and go to In1 through five
  vias under the body (three until 2026-12-08), none on a pad; pin 27 has no tongue between SW1 and SW2. Each PMID, SYS, BAT, VBUS and REGN capacitor
  has its own ground via at its ground pad, not under the switch nodes. (The earlier plan, a 0.2 mm tongue between SW1 and SW2
  to two vias beyond the pad end, is what `control/escape_trial.py` drew; whether that script was changed to match was not
  checked.)
- C3: nothing in the corridor between U2's rear pins and L2 (keep-out box in the script). Under SW1, SW2 and L2 the bottom
  layer is a ground block (x 29.6 to 38.4, y 19.9 to 35.6) in which only the two bootstrap return links (nets CHG_SW1 and
  CHG_SW2 themselves) and the nine VSYS vias of the SYS copper at its left edge run (`power/README.md`); on top a ground block
  round L2's body keeps the routing away; In1 under them is solid ground, In2 the VSYS plane, no track on either. The
  regulators' inductors L1 and L3 have the same bottom ground block.
- C4: VBUS capacitors and the snubber at the VBUS pins (right side, toward the USB-C input); BAT capacitors at pins 22/23 (left
  side, toward the BATFET Q1 and the pack input); REGN and BTST capacitors at their pins.
- C5: the setting pins leave on the left side, in the 2.7 mm between U2 and Q1's gate pad: NTC, ILIM and BATP drop to the
  bottom layer at once (three vias in front of the pins) and run left under their parts; BTST2 goes to C12 in front of the gap;
  PROG and INT go straight forward to R12 and R10. The I2C, QON and CE lines leave on the front side toward J21 (a keep-out
  box between U2 and J21 holds them).

## 9. Feasibility, per board, with numbers

From the layout scripts' checks (run them to reproduce) and `control/escape_trial.py`:

| | POWER | DRIVES | CONTROL |
|---|---|---|---|
| Parts placed, overlaps | 98 + holes, fiducials; 0 | 62; 0 | 128; 0 (125 before the three return-current capacitors of 2026-12-09) |
| Outline | 76 x 46 mm | 71 x 44 mm | 87 x 50 mm |
| Fill of the top side (courtyards) | 2150 mm2: 62 % of the board, 70 % of the usable area | 1889 mm2: 60 % / 69 % | 2808 mm2: 65 % / 72 % |
| Ratsnest (planes left out; POWER re-placed at the routing stage, the others as placed) | GND, VSYS out: 123 connections, 782 mm | GND, VMOT out: 80 connections, 808 mm (2 layers, GND out: 97, 853 mm) | GND, +3V3_AON out: 218 connections, 2600 mm |
| Straight-line crossings (different nets) | 130 (110 pairs of nets) | 131 (104 pairs of nets); 2 layers: 120 without the VMOT pour (101) | 774 (685 pairs of nets) |
| Routing demand (RUDY) against the signal layers | peak 0.48, 95th percentile 0.16 (2 layers) | peak 0.22, 95th percentile 0.17 (2 layers; 1 layer before 2026-12-06: 0.54 / 0.35) | peak 0.49 at the supervisor's front left corner, 95th percentile 0.32 (2 layers) |
| DRC (all three: 0 unconnected items, 0 errors) | 7 warnings: silk_overlap 2 (J21, R15), silk_over_copper 2 (J2), silk_edge_clearance 2 (J1), lib_footprint_mismatch 1 (J1) | 8 warnings: silk_over_copper 4, silk_overlap 4 (causes as at the placement stage: silk of J5 clipped by solder mask, silk of C41 over J23's silk; not re-checked) | 5 warnings: silk_over_copper 4, lib_footprint_mismatch 1 (causes as at the placement stage: silk of J17 and J25, J16's library copy; not re-checked) |

All DRC items left are silkscreen warnings and library-copy notes; the silk was not tidied at the routing stage (`power/README.md` leaves it). Each
script, run twice in a row, gives the same place for every footprint (checked on 2026-12-06 with a dump of all positions; the
cause of POWER's earlier alternation between two results is in `control/splitlib.py`'s docstring: float noise in footprint
offsets read back from the board file, now rounded).

The compact outlines (section 4) raised the fill to about 70 % of the usable area on all three boards, from 58 / 46 / 73 % on
100 x 50 mm (POWER / DRIVES / CONTROL). The routing demand stayed close to the 100 x 50 mm figures: POWER peak 0.39 and 95th
percentile 0.19 at the placement stage (was 0.44 / 0.14; 0.48 / 0.16 after its parts were placed again for routing), DRIVES 0.54 / 0.35 on its one signal layer (0.55 / 0.28; 0.22 / 0.17 on two), CONTROL 0.49 / 0.32 (0.46 / 0.31); the 2.00 mm header made
seam C's courtyard 290 mm2 smaller on POWER and CONTROL. Every part found a place with its clearances and the fan-out rings of
U12 and U10 are clear. DRIVES' one signal layer was then the tightest by the 95th percentile (0.35; 0.17 on its two signal layers since 2026-12-06); CONTROL remains the board with
the most connections. For comparison: the stacked version gave POWER 0.33 / 0.16, DRIVES 0.51 / 0.24, CONTROL 0.54 / 0.31
(peak / 95th percentile); the routed single board gives a peak of 0.52 against two layers.

**Pin escape under the PCBWay rules** (track 0.127, clearance 0.152, via 0.60 / 0.30, no via on a pad), unchanged from the
stacked version:

- A track between two pads needs 0.152 + 0.127 + 0.152 = 0.431 mm. U2 (BQ25798, 0.4 mm pitch, pads 0.2 wide): gap 0.2 mm (0.25 on
  the power row at 0.45 mm pitch): no. U12 (LQFP-64, 0.5 mm, pads 0.3): gap 0.2: no. U10 (gyro LGA-14, 0.5 mm, pads 0.28): 0.22:
  no. Every pin leaves straight out.
- Worst case tried: EVERY pad to its own via (shared where adjacent pads are one net). DRC clean for clearance, width, via size,
  ring, hole spacing and shorts on all three; room taken: via rows 1.4 and 2.0 mm beyond U2's pad ends, 1.6 and 2.2 mm for U12,
  0.8 and 1.4 mm for U10. Pictures: `power/escape_U2.png`, `control/escape_U12.png`, `control/escape_U10.png`.
- In the placements: no part within 2.2 mm of U12's pad ends nor 1.4 mm of U10's. Within 2.3 mm of U2's pad ends sit only U2's
  own capacitors (C11, C12 BTST; C13 PMID 10 uF; C16 PMID 0.1 uF; C19, C20, C22 SYS 10 uF; C24 SYS 0.1 uF), whose pins join on
  the top layer without vias, as TI asks.

**Verdict:**

- POWER: holds on 76 x 46 mm, 4 layers, one side; routed with every connection, DRC 0 unconnected and 0 errors; routing demand
  low. The 4 layers are for the solid ground under the charger's switch nodes (C3) and the VSYS plane, not for routing room
  (no track on In1 or In2). The tight points were the charger's power stage (C1..C5) and its single ground pin.
- DRIVES: 71 x 44 mm, 4 layers and one side: 69 % fill with the side brush, no fine-pitch part (no fan-out vias). On 2 layers
  (the bottom a whole ground plane, one signal layer at a routing demand of 0.54 peak and 0.35 at the 95th percentile) it routed
  on 2026-12-06 with 35 jumps under the plane, 152 mm in all, above the guide of 15 to 20; so it went to 4 layers the same day,
  on the same placement: In1 solid ground with no track, In2 the VMOT plane, signals on F.Cu and B.Cu (routing demand 0.22 /
  0.17), the motor outputs all on top. Routed with Freerouting: every connection, no DRC error, In1 one piece over 84 % of the
  board (`drives/README.md`).
- CONTROL: 87 x 50 mm, 4 layers and one side hold for placement (71 % of the usable area, no overlap, the supervisor's and
  gyro's fan-out rooms kept) and routed (every connection, DRC 0 unconnected and 0 errors). 4 layers because the LQFP-64 and
  the gyro escape to vias on every pin in the worst case, the 218 connections need two signal layers (peak 0.49 against two),
  and the bus and sensor lines want a solid ground under them. It routed without a third signal layer: In2 (+3V3_AON) carries
  only a 2-segment tie at J26 (`control/README.md`).
- Assembly: all three single-sided, ordered "Panel by PCBWay" (rails and panel by PCBWay; the smallest board they panelise is
  not stated, open question 9), fiducials on each board's part side, every part with an LCSC number except
  holes, fiducials, test pads and the Tag-Connect pads J16; the 0.4 mm QFN (U2) is the finest pitch (open point in `PCBWAY.md`).
- Mechanically: no stack; each board about 11 mm tall above its face; the body has to find two places (POWER and CONTROL side
  by side, DRIVES over the motors) and room in front of the three front edges for the plugs.

## 10. Netlist equivalence

`control/split_equiv.py` reads the four board files (`board/` and the three new ones, written by `ato build`), joins the three
new netlists through the cable pinouts (union of nets pin k to pin k at the two ends of each cable) and compares with the old
board: parts by designator (address, maker part number, LCSC number, footprint and pad numbers equal), nets by name and by the
set of designator.pad they join. Known changes are checked, not skipped: the three spare supervisor nets that now carry the side
brush must hold the same pad under the new name, and the three nets between added parts only must touch nothing else. It also
measures each seam connector's pin pitch on the boards and fails if two seams share a pitch (so that no cable's socket fits
another seam's header). CONTROL's three return-current capacitors C97, C98, C99 (2026-12-09) are declared additions, and
the check requires each to have pad 1 on +3V3_AON, pad 2 on GND and the 100 nF part (CC0603KRX7R9BB104, C14663). Result
(2026-12-09; the parts, seams and nets as on 2026-12-06):

    old board: 268 footprints (holes aside), 174 nets
    parts: 268 of 268 old footprints found once each
    joined nets: 177, of them on two boards: 33, on three: 2
    connections: 171 of 174 old nets equal (same name, same designator.pad set) after joining
    known changes: 3 old spare-pin nets renamed, same pads: SUP_NC_PA2 -> MOT_S_ISNS (U12.19); SUP_NC_PB13 -> MOT_S_IN1 (U12.33); SUP_NC_PB15 -> MOT_S_IN2 (U12.35)
    added nets (only between added parts): MOT_S_A, MOT_S_B, MOT_S_IPROPI
    seam connectors (pitch measured on the boards, all different): A Molex_Micro-Fit_3.0_43045-0400_2x02_P3.00mm_Horizontal 3.0 mm; B IDC-Header_2x13_P2.54mm_Horizontal 2.54 mm; C XDJN200-2-10-W_2x10_P2.00mm_Horizontal 2.0 mm
    RESULT: equal. The union of the three netlists, joined through the cable pinouts, is the old board's netlist: 171 old nets unchanged, 3 spare-pin nets renamed to the side-brush lines (same pads); the only additions are the cable connectors, fiducials, mounting holes, the side-brush channel and CONTROL's three +3V3_AON-GND return-current capacitors listed in ADDITIONS, with the nets in ADDED_NETS.

The script was also run on a copy of the DRIVES board with two pins of J23 swapped (15 and 16): it reported 8 differences and
exited 1. Run on the boards as they were before the seam C change (both flat-cable seams at 2.54 mm), it reports "seams B and C
have the same pin pitch 2.54 mm" and exits 1.

## 11. How to rebuild

In each of `power/`, `drives/`, `control/` (offline, as in `board/NOTES.md`; twice after a netlist change, the first with
`--no-keep-net-names`):

    HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build
    python3 layout_control.py      # in control/ (the three layout scripts are independent now)
    python3 layout_drives.py       # in drives/
    python3 layout_power.py        # in power/
    python3 control/split_equiv.py
    # a layout script with --trial --size WxH tries another outline; it writes build/trial.kicad_pcb and leaves the board alone
    python3 control/escape_trial.py   # about 10 minutes

The board files were seeded from the old board (its footprints of each block, so the designators carry over). The cable
connectors and the side-brush parts were given their designators once in the board files (J20..J23, J25..J27; U18, C92..C96,
R120..R123: numbers the old board does not use), which atopile keeps. When a connector's part changes at an existing address,
remove that footprint from the board file first (pcbnew `RemoveNative`) or the build stops in "Loading PCB" (`board/NOTES.md`).

## 12. Open questions

1. The body: places of the two upper boards and of DRIVES, and so the cable lengths (60 to 150 mm assumed); whether cable C
   should leave CONTROL at its rear edge instead.
2. USB-C: a board place with J1 at the shell, or a panel-mount extension. While J1 overhangs POWER's right edge by 0.5 mm,
   that edge of the panel must be tab-routed with the gap clear of J1, not V-cut (section 5); a remark to PCBWay with the order.
3. Box headers and Micro-Fit: the 2 x 13 and Micro-Fit footprints are KiCad's generic ones, not compared with the makers'
   drawings (Ckmtw's and Molex's sheets were not read); the Micro-Fit height (10 mm) is assumed. The 2.00 mm 2 x 10 footprint
   (seam C) was drawn from Xunda's drawing and not compared with a part in hand. Check all three before ordering.
4. Mis-mating: settled on 2026-12-06 by moving seam C to a 2.00 mm box header (section 2). That a 2.00 mm socket cannot be
   pushed onto the 2.54 mm pins far enough to make contact is reasoned from the drawings; try it with the parts before ordering.
   The 20-way 1.0 mm flat cable for it was not found in a parts source available here (section 7).
5. Side brush: on/off with the 0.30 A limit, software PWM, or the brush roll's PWM on PB15 (section 3). And the motor itself.
6. Seam B has 5 grounds for 21 other lines (the stack had 7 for 17). Measure the readings with the motors running at bring-up;
   a 2 x 17 header (13 grounds) needs J26 off CONTROL's front edge.
7. The I2C bus has less rise-time margin (section 2); 2.2 k pull-ups if the measured rise time is long.
8. B-3000R26P-0110 stock was 95 on 2026-12-05; a builder may need another maker's 2 x 13 right-angle box header of the same
   footprint.
9. PCBWay points still open in `PCBWAY.md`: whether a 0.4 mm QFN is in their assembly range, the fiducial mask opening (1.7 mm
   on their assembly page, 2.0 mm used here), their default 4-layer stackup (read 2026-12-08: two pages, two different 1.6 mm builds, none named as the order default; `PCBWAY.md`). Panels: PCBWay's pages give a 50 x 50 mm minimum
   assembly panel and "no size requirement" for tab-route or stamp-hole panels, but no minimum size for one board inside a
   panel: the smallest board they will panelise for assembly is unverified (the three outlines, 71 to 87 mm by 44 to 50 mm, are
   well over any figure seen). Also not stated: the rail width and the panel they would choose, whether they add rail fiducials
   and tooling holes. The earlier questions on the 3.5 mm edge rule and on through-hole bodies near a conveyor edge fall away
   with the rails of the panel.

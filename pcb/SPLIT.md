# Three-board split of the main board: POWER, DRIVES, CONTROL, joined by cables (placement stage)

The crowded 6-layer main board (`board/`, 145.3 x 49.3 mm, parts on both sides) is replaced, as a trial, by three simpler
boards: `power/`, `drives/`, `control/`. The aim is manufacturability at PCBWay with its standard rules (`PCBWAY.md`): anyone
can order the boards assembled without special requests, and anyone can buy or crimp the cables. The objectives are
reliability and battery life.

The first version stacked the boards on Samtec ESQ stacking sockets; the stack was 46 mm tall and did not fit the body. This
version does not stack them. POWER and CONTROL lie flat side by side on the upper level; DRIVES sits on its own over the drive
motors. The boards are joined by three cables (section 2). The places of the boards in the body are not fixed yet.

This stage ends before routing: the boards have their parts, nets, outlines, holes, fiducials and every part placed by script;
there is no copper yet. `board/`, `pack/` and `camera/` are unchanged. Nothing was ordered or uploaded.

| Board | Size (mm) | Copper layers | Parts on | Footprints (from the old board + added) | Fill of the top side |
|---|---|---|---|---|---|
| POWER | 100 x 50 | 4 (In1 GND, In2 VSYS) | top only | 96 + 9 = 105 | 47 % of the board, 58 % of the usable area |
| DRIVES | 100 x 50 | 2 (B.Cu GND) | top only | 49 + 20 = 69 | 38 % / 46 % |
| CONTROL | 100 x 50 | 4 (In1 GND, In2 +3V3_AON) | top only | 123 + 9 = 132 | 60 % / 73 % |

"Usable area": inside the 3 mm edge margin, clear of the four holes (4086 mm2). Added on every board: its cable connectors,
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
right-angle through-hole headers on the FRONT edge (y = 0) of each board, their mating face 0.5 mm inside the edge, so that the
plug and the cable lie beyond the edge and add no height over the board.

| Seam | Boards | Board connectors | Family, why | Pins | Cable |
|---|---|---|---|---|---|
| A | POWER - DRIVES | J20 (POWER), J22 (DRIVES): Molex 43045-0400, LCSC C122413 | Micro-Fit 3.0, 3.0 mm, locking wire-to-board power connector: motor current, latch, polarised housing; 8.5 A per contact as listed (LCSC) against 1.15 A | 2 x 2 | 2 x 20 AWG, 60 to 150 mm |
| B | DRIVES - CONTROL | J23 (DRIVES), J25 (CONTROL): Ckmtw B-3000R26P-0110, LCSC C146626 | Shrouded IDC box header, 2.54 mm, centre key: logic and readings at milliamps, one flat cable for 26 lines, sockets pressed in a vice | 2 x 13 | 26-way 1.27 mm flat cable, 28 AWG, 60 to 150 mm |
| C | POWER - CONTROL | J21 (POWER), J26 (CONTROL): Ckmtw B-3000R20P-0110, LCSC C132444 | The same family as B, 20 pins (a different count from B) | 2 x 10 | 20-way 1.27 mm flat cable, 28 AWG, 60 to 150 mm |

Current per pin decided the family: only seam A carries motor current; the largest current on a flat-cable pin is 0.25 A
(a ground pin of C, below), against 1 A per contact of the IDC sockets (LCSC listing) and 3 A of the headers.

The pin counts: B needs 21 lines that are not ground (18 signals and three static lines) and C 15. Of the larger sizes, Ckmtw's
right-angle header and its socket are both in the parts database for 2 x 10, 12, 13, 17, 20; 2 x 15 has a header but no socket. Both
headers must fit the 84 mm of CONTROL's front edge between the hole keep-outs: 2 x 13 + 2 x 10 take 77.6 mm, 2 x 17 + 2 x 10
would take 86 mm. Hence 2 x 13 for B with 5 grounds; the static lines (`+3V3_SNS`, `MOT_VREF_EN`, `+3V3_AON`, low impedance
at the CONTROL end) serve as further returns between groups.

**Not reversible, not swappable:** the Micro-Fit housing is polarised and latches; the box headers' shrouds take the IDC
socket's key one way only. The power cable cannot meet a box header. Cables B and C use the same family with different pin
counts; a 2 x 13 socket does not enter a 2 x 10 header, but a 2 x 10 socket can be pushed into the 2 x 13 header of J25 or
J23 (open question 4). Silkscreen labels at the routing stage: "A PWR", "B DRV-CTL", "C PWR-CTL".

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
cables. Estimate, with assumed resistances (20 AWG 33 mohm/m; 28 AWG flat-cable wire 0.22 ohm/m; 10 mohm per Micro-Fit
contact and 20 mohm per IDC contact, not taken from the makers' sheets) and 100 mm cables, at the worst motor current
(2.3 A, every bridge at its limit) with CONTROL's own loads (0.68 A):

| | 60 mm cables | 100 mm | 150 mm |
|---|---|---|---|
| Ground path resistance A / B / C (mohm) | 11.0 / 10.6 / 10.6 | 11.7 / 12.4 / 12.4 | 12.5 / 14.6 / 14.6 |
| Ground current A / B / C (A) | 1.74 / 0.56 / 1.24 | 1.80 / 0.50 / 1.18 | 1.85 / 0.45 / 1.13 |
| DRIVES above POWER / CONTROL above POWER / DRIVES above CONTROL (mV) | 19 / 13 / 6.0 | 21 / 15 / 6.3 | 23 / 17 / 6.6 |

Effects: the current readings (made at DRIVES, converted at CONTROL) read 6.6 mV high at most: 2.9 mA on a wheel or the brush
roll (2.25 V/A), 1.5 mA on the side brush (4.41 V/A); `VSYS_SNS` reads 17 mV low at most (0.14 % of 12 V); the CC readings
and the logic levels move by under 20 mV. None matters. In normal running (wheels well under their limit) the figures are a
fraction of these. The flat-cable ground contacts carry 0.25 A at most against 1 A. Not done: a single ground path (one board
as the only link), because then every logic line between the other two would have its return through a third board.

### I2C across cable C

The bus runs from POWER (charger, monitor) through J21, cable C and J26 to CONTROL. Straight-line lengths from the placement:
SCL 44 mm on POWER and 95 mm on CONTROL (139 mm, the longer line), SDA 42 + 70 mm. With 1.3 times that routed at the 2 pF/cm
of `board/main.ato` (36 pF), 2 pF per mated contact (assumed, 4 pF) and 9 pF for 150 mm of flat cable (60 pF/m between two
ground wires, assumed, not from a maker's sheet), the bus sum of `board/main.ato` becomes 10 + 4 + 28 + 5 + 1 + 36 + 4 + 9 =
97 pF: rise time 0.8473 x 3.3 k x 97 pF = 271 ns, under the 300 ns of fast mode and under the 107 pF the 3.3 k pull-ups allow.
Less margin than on the single board (68 pF) and than the stack (88 pF); measure at bring-up; 2.2 k pull-ups restore it.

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

Each board is 100 x 50 mm with the same four M3 holes, (4, 4), (96, 4), (4, 46), (90, 46) (not a rectangle, so a board turned
by 180 degrees does not fit its bosses). Cable headers, all at the front edge, mating face 0.5 mm inside it:

| Board | Front edge, left to right (x, mm) |
|---|---|
| POWER | J20 power cable 8.1 .. 19.3; FID1 at 24.8; J21 cable C 30.0 .. 64.1, in front of the charger U2 (its I2C, QON and CE pins face it) |
| DRIVES | J22 power cable 8.1 .. 19.3; FID1 at 24.2; J23 cable B 29.0 .. 70.7, the lines ordered left to right as the drivers sit |
| CONTROL | J25 cable B 8.4 .. 50.1; J26 cable C 51.9 .. 86.0; the supervisor behind them |

The header bodies take a strip 15.2 mm deep along each front edge. Moves this caused: on CONTROL the time-of-flight lead J15
(top entry) to behind J25, the gyro U10 to the left of the supervisor (its old place in front of it is under the headers), the
left drop-sensor lead J12 by 1.1 mm, the camera lead J4 by 0.2 mm (FID2 clearance), FID1 to the rear left; on POWER the motor
fuse F2 behind J20 (placed by the search now) and FID1; on DRIVES FID1. Side brush on DRIVES: U18 right of the brush-roll
driver, J27 at the rear edge beside J5.

Heights (tallest parts, mated): POWER J18 11.0 mm (fan power, VH), J20 10.0 mm (Micro-Fit, assumed, Molex drawing not read);
DRIVES J22 10.0, J23 8.8, the bulk capacitors 7.7; CONTROL J19 9.8 (fan signal, XH vertical), J25, J26 8.8 (LCSC listing),
the SH leads about 6. So each board needs about 11 mm above its top face plus 1.6 mm board and whatever its standoffs take,
against the present bay's 19.9 mm (deck Z 53.6 to the lid's underside Z 73.5 in `cad/layout.py`).

Room beyond the edges for plugs and cables (estimates): about 20 mm in front of each front edge (IDC socket or Micro-Fit
housing, then the bend of the flat cable or wires); about 12 mm beyond POWER's left end (XT30, pack thermistor), DRIVES' ends
(drive-motor plugs J6, J7) and the rear edges (fan power on POWER, brush and side-brush plugs on DRIVES, button on CONTROL).
Assumed arrangement for the cable lengths: POWER and CONTROL long edge to long edge (100 x 100 mm with a gap), DRIVES below them
over the motors, 60 to 150 mm of cable between any two front edges. If POWER sits behind CONTROL, cable C runs from POWER's
front edge round CONTROL's end to its front edge; moving J26 to CONTROL's rear edge would shorten it, but that edge holds the
sensor leads (open question 1).

## 5. Layers and sides

- POWER: 4 layers, 1.6 mm (PCBWay's default 4-layer stackup was not read; `PCBWAY.md` has only their 6-layer table), In1
  solid GND, In2 VSYS plane (the zones are drawn; not filled). All parts on top. J1 (USB-C) has its front face on the right
  edge (courtyard 0.5 mm past it, shell pads 1.9 mm from the edge), so that a USB plug can reach it.
- DRIVES: 2 layers, B.Cu a ground plane, all parts on top. The open point is how many short jumps under the ground plane
  the routing needs.
- CONTROL: 4 layers, In1 GND, In2 +3V3_AON plane, all parts on top.
- Every board: four M3 holes with a copper keep-out of 3.5 mm radius (rule areas on every copper layer) and no part within
  4.0 mm of a hole centre (the holes are unplated); three fiducials (1 mm copper, 2 mm mask opening) on the top side, the dot's
  edge 5.0 mm or more from every board edge and no part within 2 mm of a fiducial centre (checked by the layout scripts); parts
  at least 3 mm from the edges except J1 and the cable headers, whose bodies end 0.5 mm inside the edge (PCBWay's 0.5 mm from
  a part body to the edge, `PCBWAY.md` on main).
- Outer-layer copper within 3.5 mm of an edge (PCBWay's assembly FAQ asks for rails when copper is closer than that): none on
  the long edges: the cable headers' pads are 8.8 mm (Micro-Fit) and 10.4 mm (box headers) from the front edge, the Micro-Fit
  peg hole is unplated; on the short edges only J1's shell (1.9 mm, POWER) and J6, J7's mounting tabs (3.31 mm, DRIVES). The
  inner planes are drawn 0.5 mm from the edges; the routing stage keeps outer copper 3.5 mm from the long edges, or the planes
  too if PCBWay counts inner copper. PCBWay rules written into each board's `.kicad_pro` and `.kicad_dru` by the layout scripts:
  track 0.127 mm, clearance 0.152 mm, via 0.60 / 0.30 mm with 0.15 mm ring, via copper 0.152 mm from every pad, 1 oz.
- All three boards single-sided for assembly (no part on the bottom): SMD reflow on top, the through-hole parts (POWER: J1's
  shell pins, J2, J3, J18, J20, J21; DRIVES: J5, J22, J23, J27; CONTROL: J17, J19, J25, J26) wave, selective or hand soldered
  from underneath.

## 6. Leads

| Lead | Was (single board) | Now |
|---|---|---|
| Pack (XT30, J3) and pack thermistor (PH, J2) | main board | POWER, left end, both mating toward -x |
| USB-C (J1) | front edge, 2.6 mm inside the shell | POWER, right end, front face on the board edge; reaching the shell needs either a board place at the shell or a USB-C panel-mount extension (open question 2) |
| Fan power (VH side entry, J18) | main board rear edge | POWER, rear edge |
| Fan signal (XH vertical, J19) | main board | CONTROL, rear left |
| Drive motors (SH side entry, J6, J7) | main board | DRIVES, left and right ends |
| Brush roll (PH side entry, J5) | main board | DRIVES, rear edge, middle |
| Side brush (PH side entry, J27) | none | DRIVES, rear edge, right of J5 |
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
| A | Crimp terminal, female, tin, 20..24 AWG | Molex 43030-0001 | C259786 | 4 (plus spares) |
| A | Stranded wire, 20 AWG, red and black | any | | 2 x 60..150 mm |
| B | IDC socket, 2 x 13, 2.54 mm, with strain relief | Ckmtw I-1010326P-B000 | C146595 | 2 |
| B | Flat cable, 26-way, 1.27 mm pitch, 28 AWG | for example 3M 3365/26 (UNVERIFIED: not in a parts source available here) | | 60..150 mm |
| C | IDC socket, 2 x 10, 2.54 mm | Ckmtw I-1010320P-B000 | C132443 | 2 |
| C | Flat cable, 20-way, 1.27 mm pitch, 28 AWG | for example 3M 3365/20 (UNVERIFIED, as above) | | 60..150 mm |

Making them: cable A is crimped with a Micro-Fit hand crimp tool and the terminals pushed into the housings (pin k to pin k:
a straight cable; the housings' latches on the same side). Cables B and C: the sockets are pressed onto the flat cable in a
vice or an IDC press, both sockets on the same face of the cable with their keys the same way and the cable's marked wire on
pin 1 at both ends (wire k on pin k). Ready-made 2 x 13 and 2 x 10 flat cables with 2.54 mm IDC sockets at both ends are sold
in standard lengths and are the same thing.

On the boards (in each board's BOM): Molex 43045-0400 (C122413) on POWER and DRIVES; Ckmtw B-3000R26P-0110 (C146626) on
DRIVES and CONTROL; Ckmtw B-3000R20P-0110 (C132444) on POWER and CONTROL. Stock in the database on 2026-12-05: 34 626, 95 and
425 headers, 834 and 860 sockets: B-3000R26P-0110 is the thin one.

## 8. Charger placement constraints (POWER)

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
- C5: the front side of U2 (QON, CE, SCL, SDA) kept free of parts between U2 and J21 (keep-out box from J21's rear to U2's
  fan-out); BATP and the NTC on the sides, away from the switch nodes.

## 9. Feasibility, per board, with numbers

From the layout scripts' checks (run them to reproduce) and `control/escape_trial.py`:

| | POWER | DRIVES | CONTROL |
|---|---|---|---|
| Parts placed, overlaps | 98 + holes, fiducials; 0 | 62; 0 | 125; 0 |
| Fill of the top side (courtyards) | 2364 mm2: 47 % of the board, 58 % of the usable area | 1889 mm2: 38 % / 46 % | 2998 mm2: 60 % / 73 % |
| Ratsnest (planes left out) | GND, VSYS out: 123 connections, 1027 mm | GND out: 97 connections, 978 mm | GND, +3V3_AON out: 218 connections, 2867 mm |
| Straight-line crossings (different nets) | 154 (127 pairs of nets) | 122; 108 without the VMOT pour (88 pairs of nets) | 817 (702 pairs of nets) |
| Routing demand (RUDY) against the signal layers | peak 0.44, 95th percentile 0.14 (2 layers) | peak 0.55, 95th percentile 0.28 (1 layer) | peak 0.46 at the supervisor, 95th percentile 0.31 (2 layers) |
| DRC, all but unconnected items | 5: silk of J1 at the edge (2), silk of J2 over its own pads (2), J1's footprint differs from its library copy (1) | 4: silk of J5 and J27 over their own pads | 3: silk of J17 over its pads (2), J16's library copy (1) |

POWER's script gives one of two nearly equal results on successive runs (the other: 1025 mm, 173 crossings, RUDY peak 0.42);
the cause was not traced; the committed board is the one in the table. The large cable headers raised the fill: CONTROL from
54 to 73 % of the usable area (the two headers take 1150 mm2 against 356 for the stacking sockets), DRIVES from 31 to 46 %,
POWER from 47 to 58 %. Every part still found a place with its clearances and CONTROL's fan-out rings are clear, but CONTROL
is now the board to watch at routing; its routing demand did not rise (the headers' pins sit at the edge, away from the
supervisor's fan-out): peak 0.46 against 0.54 in the stack. The stacked version's figures for comparison: POWER
0.33 / 0.16, DRIVES 0.51 / 0.24, CONTROL 0.54 / 0.31 (peak / 95th percentile); for scale, the routed single board gives a peak
of 0.52 against two layers.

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

- POWER: holds on 4 layers, one side; room is ample, demand low. The tight points are the charger's power stage (C1..C5) and
  its single ground pin; both are placement-compatible.
- DRIVES: 2 layers and one side are credible: 46 % fill with the side brush, the drivers' power paths short and on top, VMOT a
  top pour. Open: the number of short jumps under the ground plane; above about 15 to 20, DRIVES goes to 4 layers.
- CONTROL: 4 layers and one side hold for placement (73 % of the usable area, no overlap, the supervisor's and gyro's fan-out
  rooms kept). Routing is the tightest of the three; if it does not route, In2 (+3V3_AON) becomes a third signal layer.
- Assembly: all three single-sided, 100 x 50 mm (no panel), fiducials on the part side, every part with an LCSC number except
  holes, fiducials, test pads and the Tag-Connect pads J16; the 0.4 mm QFN (U2) is the finest pitch (open point in `PCBWAY.md`).
- Mechanically: no stack; each board about 11 mm tall above its face; the body has to find two places (POWER and CONTROL side
  by side, DRIVES over the motors) and room in front of the three front edges for the plugs.

## 10. Netlist equivalence

`control/split_equiv.py` reads the four board files (`board/` and the three new ones, written by `ato build`), joins the three
new netlists through the cable pinouts (union of nets pin k to pin k at the two ends of each cable) and compares with the old
board: parts by designator (address, maker part number, LCSC number, footprint and pad numbers equal), nets by name and by the
set of designator.pad they join. Known changes are checked, not skipped: the three spare supervisor nets that now carry the side
brush must hold the same pad under the new name, and the three nets between added parts only must touch nothing else. Result
(2026-12-05):

    old board: 268 footprints (holes aside), 174 nets
    parts: 268 of 268 old footprints found once each
    joined nets: 177, of them on two boards: 33, on three: 2
    connections: 171 of 174 old nets equal (same name, same designator.pad set) after joining
    known changes: 3 old spare-pin nets renamed, same pads: SUP_NC_PA2 -> MOT_S_ISNS (U12.19); SUP_NC_PB13 -> MOT_S_IN1 (U12.33); SUP_NC_PB15 -> MOT_S_IN2 (U12.35)
    added nets (only between added parts): MOT_S_A, MOT_S_B, MOT_S_IPROPI
    RESULT: equal. The union of the three netlists, joined through the cable pinouts, is the old board's netlist: 171 old nets unchanged, 3 spare-pin nets renamed to the side-brush lines (same pads); the only additions are the cable connectors, fiducials, mounting holes and the side-brush channel listed in ADDITIONS, with the nets in ADDED_NETS.

The script was also run on a copy of the DRIVES board with two pins of J23 swapped (15 and 16): it reported 8 differences and
exited 1.

## 11. How to rebuild

In each of `power/`, `drives/`, `control/` (offline, as in `board/NOTES.md`; twice after a netlist change, the first with
`--no-keep-net-names`):

    HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build
    python3 layout_control.py      # in control/ (the three layout scripts are independent now)
    python3 layout_drives.py       # in drives/
    python3 layout_power.py        # in power/
    python3 control/split_equiv.py
    python3 control/escape_trial.py   # about 10 minutes

The board files were seeded from the old board (its footprints of each block, so the designators carry over). The cable
connectors and the side-brush parts were given their designators once in the board files (J20..J23, J25..J27; U18, C92..C96,
R120..R123: numbers the old board does not use), which atopile keeps. When a connector's part changes at an existing address,
remove that footprint from the board file first (pcbnew `RemoveNative`) or the build stops in "Loading PCB" (`board/NOTES.md`).

## 12. Open questions

1. The body: places of the two upper boards and of DRIVES, and so the cable lengths (60 to 150 mm assumed); whether cable C
   should leave CONTROL at its rear edge instead.
2. USB-C: a board place with J1 at the shell, or a panel-mount extension.
3. Box headers and Micro-Fit: footprints are KiCad's generic ones, not compared with the makers' drawings (Ckmtw's and Molex's
   sheets were not read); the Micro-Fit height (10 mm) is assumed. Check before ordering.
4. Mis-mating: a 2 x 10 socket can be pushed into a 2 x 13 header. Kept: the two flat cables come from different boards and
   are labelled. Alternative: a different family for C (for example a 2.0 mm box header or a locking JST-type connector).
5. Side brush: on/off with the 0.30 A limit, software PWM, or the brush roll's PWM on PB15 (section 3). And the motor itself.
6. Seam B has 5 grounds for 21 other lines (the stack had 7 for 17). Measure the readings with the motors running at bring-up;
   a 2 x 17 header (13 grounds) needs J26 off CONTROL's front edge.
7. The I2C bus has less rise-time margin (section 2); 2.2 k pull-ups if the measured rise time is long.
8. B-3000R26P-0110 stock was 95 on 2026-12-05; a builder may need another maker's 2 x 13 right-angle box header of the same
   footprint.
9. PCBWay points still open in `PCBWAY.md`: whether a 0.4 mm QFN is in their assembly range, whether inner-layer copper counts
   in the 3.5 mm edge rule, the fiducial mask opening (1.7 mm on their assembly page, 2.0 mm used here), their default 4-layer
   stackup; and whether through-hole bodies 0.5 mm from a long (conveyor) edge need anything for their through-hole process.

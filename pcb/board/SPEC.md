# Main board: build spec

This is what each block of the power side has to do and how the blocks join. The
architecture and the reasons behind the part choices are in `docs/ELECTRONICS.md`. How
atopile behaves in this project is in `NOTES.md`; read it before writing a module.

The two objectives are maximum reliability and maximum battery life. Where a datasheet
offers a choice, take the one that fails safe and draws less when idle, and say which
choice you took.

## Three boards (decided 2026-12-03)

With everything on one board the parts covered 66 % of both sides before routing, so two
functions leave it, and the main board grows.

| Board | Folder | Holds | Joined to the main board by |
|---|---|---|---|
| Main board | `pcb/board/` | pack monitor, charger, USB-C input, 3.3 V and 5 V regulators, supervisor, motor drivers, sensing, fan connection | |
| Pack board | `pcb/pack/` | the protector block (BQ77915, its two MOSFETs, sense resistor, balancing), pads for the cell tabs and taps, and the 15 A pack fuse | a 2-wire power lead ending in an XT30 (`PACK+` after the fuse, and the protector's switched negative, which is the main board's `GND`) |
| Camera board | `pcb/camera/` | the Seeed XIAO ESP32S3 Sense, its supply diode and decoupling, and the camera-light switch | a 5-wire lead: `+5V_VIS`, `GND`, the two serial lines, `CAM_LED` |

The pack is then protected by itself, lead included, and the camera board's 15 mm height
no longer has to fit above the main board. The thermistor still goes from the middle cell
straight to the main board (it belongs to the charger). The main board's outline extends
past the two lid bosses to the shell on both sides (about 49 cm², holes round the bosses),
which also brings the USB-C receptacle to the wall.

On the main board, `PACK+` now means the fused, protected positive arriving at the XT30;
the nets `PACK-`, `CELL1`, `CELL2`, `PACK+_SNS` and `PACK-_SNS` exist only on the pack
board. Where this section and the older text below differ, this section is right.

## The pack and the loads

- Battery: three 18650 lithium-ion cells in series, 3.0…3.5 Ah. 9.0 V empty, 11.1 V
  nominal, 12.6 V full. Design every block for 8…14 V at its battery-side terminals.
- Load on the system rail: 3 A continuous, 5 A for a second (fan start, a stalled motor).
- Charging: up to 1.5 A into the pack. The only charge input is a USB Type-C receptacle
  wired as a plain sink. The hardware limits the input current to about 0.35 A (0.22…0.50 A over tolerances), which any
  USB source can give; the firmware reads what the source advertises on the CC pins and
  raises the limit to 1.5 A or 3 A. So with the supervisor dead the robot still charges,
  slowly (a day or so for an empty pack).
- Charge voltage: 12.30 V (4.10 V per cell) is the working setting, written by firmware.
  The hardware default (what the charger does if firmware never talks to it) must be the
  standard 12.6 V for three cells, never more.
- Charging is allowed only between 0 and 45 °C at the pack, enforced by the charger from a
  10 kΩ NTC thermistor on the middle cell, without firmware.

## Nets (name them exactly so, with `override_net_name` on a fresh `Electrical`)

| Net | What |
|---|---|
| `GND` | system ground (the protector switches the pack's negative end, so `PACK-` is not `GND`) |
| `PACK+` | top of the cell stack, at the pack's power connector |
| `PACK-` | bottom of the cell stack, at the pack's power connector |
| `PACK+_SNS`, `PACK-_SNS` | the same two points brought in on the thin sense leads; they feed the protector's top and bottom cell inputs only and carry no load current |
| `CELL1`, `CELL2` | the two taps between cells (`CELL1` is the lower) |
| `BAT` | battery node the charger sees, after the pack monitor's shunt |
| `VSYS` | system rail out of the charger's power path: 9…12.6 V on battery, feeds every load |
| `VBUS_RAW`, `VBUS` | charge input at the receptacle, and after the fuse (the surge clamp is on `VBUS`) |
| `CC1`, `CC2` | the receptacle's configuration pins, each with its 5.1 kΩ to `GND` |
| `CC1_SNS`, `CC2_SNS` | the same through 100 kΩ, for the supervisor's analogue inputs |
| `+3V3_AON` | always-on 3.3 V (supervisor, I2C pull-ups, charger and monitor logic) |
| `+5V_VIS` | switched 5 V for the vision processor and the camera light (the camera board may only be supplied at its 5 V pad) |
| `SDA`, `SCL` | I2C bus, pulled up to `+3V3_AON` once, in `main.ato` |
| `CHG_INT`, `CHG_STAT`, `CHG_CE`, `CHG_QON` | charger: interrupt out, status out, charge enable in, button / ship-mode wake |
| `MON_ALERT` | pack monitor alert out |
| `VIS_EN` | enable of the switched 5 V rail; the rail must be OFF when this net floats |
| `NTC` | thermistor node at the charger |

## Blocks

Each block is one `.ato` file with one module, used from `main.ato`.

| Block | File, module | Part | Interfaces |
|---|---|---|---|
| Pack connector and protector | `protector.ato`, `Protector` | TI BQ77915 (pick the ordering variant from the datasheet's table: over-voltage 4.25 V or the nearest below, under-voltage 2.8 V or the nearest; say which) with two N-channel MOSFETs and its sense resistor | pack side: `PACK+`, `CELL2`, `CELL1`, `PACK-`; system side: `ElectricPower` (hv = `PACK+`, lv = `GND`) |
| Pack monitor | `monitor.ato`, `PackMonitor` | TI INA228, shunt 5 mΩ 1 % in the positive line | `power_pack` in, `power_bat` out (`BAT`), `I2C`, alert, supplied from `+3V3_AON` |
| Charger and power path | `charger.ato`, `Charger` | TI BQ25798, configured for three cells, single input | `power_in` (`VBUS`), `power_bat` (`BAT`), `power_sys` (`VSYS`), `I2C`, `CHG_INT`, `CHG_STAT`, `CHG_CE`, `CHG_QON`, `NTC` |
| Charge input | `charge_input.ato`, `ChargeInput` | USB-C receptacle (power only, 5.1 kΩ on each CC pin), fuse, surge clamp, reverse-polarity protection | `power_out` (`VBUS`) |
| Always-on 3.3 V | `regulator_3v3.ato`, `Regulator3V3` (exists) | TI TPS62933 | `power_in` from `VSYS`, `power_out` `+3V3_AON` |
| Switched 5 V | `regulator_5v.ato`, `Regulator5VSwitched`, with a pull-down on its enable | TI TPS62933 | `power_in` from `VSYS`, `power_out` `+5V_VIS`, `enable` = `VIS_EN` |

Connectors that belong to these blocks: the pack (two power pins rated 5 A or more each
for `PACK+` and `PACK-`, and separate small pins for the four sense lines `PACK+`, `CELL2`,
`CELL1`, `PACK-`), the thermistor (2 pins), a push button on `CHG_QON`.

## What each block must settle from its datasheet

Protector: cell-count configuration for three cells; filter parts on every cell input;
balancing current and its resistors; the sense resistor for an over-current trip of about
8 A and a short-circuit trip well above it; the MOSFETs (30 V, on-resistance low enough
that both together drop under 50 mV at 5 A); what the part does when a cell tap is open;
its supply current in each state.

Monitor: address pins (say the address); input filter if the datasheet asks for one;
which of its two input ranges fits 5 mΩ and ±5 A, and the resolution that gives; supply
decoupling. The shunt must be a four-terminal connection in the netlist as far as atopile
allows (sense lines taken from the shunt's own pads).

Charger: the resistor that sets three cells and the switching frequency at power-up;
inductor (value, saturation current); every capacitor the datasheet shows, with voltage
ratings for a 24 V input; bootstrap capacitors; the single-input connection of the
input-select pins; the thermistor network for a 0…45 °C window with a 10 kΩ NTC (state
the NTC's B value you assumed); input current limit pin; whether an external ship-mode
MOSFET is needed for the lowest off current and, if so, include it; which pins are
open-drain and need pull-ups, and to which rail; what the charger does with no firmware
(default charge voltage, current, safety timers, watchdog) and whether that is safe for
this pack.

Charge input: fuse rating; the clamp's stand-off and clamping voltage against the
charger's absolute maximum; how reverse polarity is blocked and what it costs in voltage
drop at 3 A.

Switched 5 V: the pull-down on enable that holds the regulator off against its internal
pull-up, with the arithmetic; the feedback divider and inductor for 5 V.

## Decisions taken (2026-12-03)

These were put to the owner after the datasheet review (`REVIEW-power.md`) and are settled.

- **After an over-current or short-circuit trip the robot stays off until it is plugged in.**
  The protector restarts only when it sees its load removed, and this board's loads are
  always connected; plugging in the charger restarts it. The protector is kept. The
  firmware sheds motor load at 5 A or below (lowered from "about 6 A" on 2026-12-05: all
  of the battery's discharge current flows through the charger's battery switch, which is
  rated 6 A continuous and 10 A for up to 1 s, SLUSDV2 section 6.3), below the protector's
  lowest trip (7 A), so a trip should mean a real fault.
- **Hardware input-current limit about 0.35 A, never above 0.5 A; the firmware raises it.**
- **USB-C is the only charge input.** In a vehicle, a 12 V USB-C adapter does the
  conversion. There are no dock contacts and no raw 12 V input.
- **A fuse at the pack, about 15 A, slow.** See "The pack's harness".
- **The main board's fuses are soldered; the pack fuse sits in a holder.** The three 5 A
  fuses on the main board (Littelfuse 0451005.MRL, F1 to F3) are soldered and placed by the
  assembler: from 2026-12-03 they sat in Littelfuse OMNI-BLOK holders, and since 2026-12-05
  they are soldered again, so a blown one is changed with a soldering iron or hot air. The
  pack fuse is a 15 A mini automotive blade fuse in a holder (decided 2026-12-03), changed
  by hand.
- **No second thermistor.** The protector's temperature input keeps its fixed resistors,
  so the protector does no thermal cut-off; the charger stops charging outside 0…45 °C
  from the one thermistor.

Taken on the reviewer's advice without asking: the surge clamp is a flat-clamp part
(TVS2200), the data pins of the receptacle are not connected, reverse connection of the
pack is left to keyed connectors and the pack fuse, the protector's gate resistors keep
TI's values, and the always-on regulator has no under-voltage divider.

## Leads between the boards and to the pack

| Lead | Ends | What |
|---|---|---|
| Cell tabs to the pack board | eight labelled solder pads on the pack board | `B+` and `B-`: 18 AWG from the top and bottom of the stack. `S+`, `C2`, `C1`, `S-`: thin sense wires, each starting at its own cell tab, not at a power wire |
| Pack board to main board, 2 wires, 18 AWG | solder pads `OUT+`, `OUT-` on the pack board; AMASS XT30 at the main board | `OUT+` is the stack's positive after the 15 A pack fuse; `OUT-` is the protector's switched negative and becomes the main board's `GND`. The fan's power connector on the main board is a different type (JST VH) on purpose |
| Thermistor, 2 wires | JST PH 2-pin on the main board | 10 kΩ NTC (Vishay NTCLE100E3103JB0, B 3977 K: the charger's resistor network is worked out for this part), taped to the middle cell |
| Main board to camera board, 5 wires | JST SH 5-pin at both ends, wired pin 1 to pin 1 | 1 `+5V_VIS`, 2 `GND`, 3 serial into the camera module, 4 serial out of it, 5 camera light. Check the cable is a straight one: ready-made SH cables come both straight and reversed |

Before the pack is first plugged in, check the polarity at the XT30 with a meter, on the
lead and on the board: the connector maker's drawing carries no plus and minus marks, and
the board's wiring follows KiCad's footprint markings only. Nothing on the main board
blocks a reversed pack; the fuse is what limits the damage.

The pack fuse is a 15 A mini automotive blade fuse (Littelfuse MINI 297 series; any 15 A
mini blade fuse fits) in a board-mount holder, Keystone 3549-2, where it lies flat. By the
fuse's datasheet it does not open at the protector's highest trip: 18 A is 120 % of its
rating, where it holds for at least 0.75 s against a trip of 0.2 s, and the trip carries
65 A²s against the fuse's 270 A²s. If the protector's MOSFETs fail shorted, it opens in
0.15 to 5 s at 30 A and within about 0.5 s at 50 A. That is slower than the surface-mount
fuse it replaces, which opened in about 0.1 s at 50 A.

To check on a real holder before the pack board is ordered:

- that its four legs fit the footprint, which was drawn from the maker's drawing because
  the supplier's footprint was wrong;
- with a meter, which legs belong to each clip. The board takes pins 1 and 4 as one clip
  and pins 2 and 3 as the other. If the clips are really paired the other way, the board
  joins the two sides and the fuse is bypassed;
- that the fuse, pushed home, stays within the holder's 5.8 mm height.

Both clips are bare metal, and the one on the cell side is live whenever the cells are
connected: change the fuse with the pack unplugged from the robot and with insulated
pliers.

## What the firmware must do

The hardware is safe with no firmware (it charges to 12.6 V at 1 A within 0…45 °C at
about 0.35 A of input current, and protects the pack). These are what the supervisor adds;
each comes from a datasheet figure cited in the block's file or in `REVIEW-power.md`.

Charger (BQ25798, address 0x6B):
- Set the charge voltage to 12.30 V and the charge current to at most 1.5 A.
- On plug-in, read `CC1_SNS` and `CC2_SNS` (about 0.4 V, 0.9 V or 1.7 V on the active one
  for a source offering default current, 1.5 A or 3 A; these levels are worked from
  remembered figures of the USB Type-C specification and must be checked against it
  before the firmware relies on them), clear EN_EXTILIM and set the
  input-current limit to what the source offers; set EN_EXTILIM again when the input goes
  away. Lower the limit when the input is above about 12 V, so the converter's switch
  current stays under 5 A.
- Turn automatic D+/D− detection off (the pins are not connected).
- Never change the switching-frequency setting: the inductor is sized for 750 kHz.
- Set SFET_PRESENT before using ship mode or shutdown; without it the "off" modes do not
  disconnect the battery.
- If the charger's own battery over-current protection is used (EN_BATOC, REG14 bit 0,
  with SFET_PRESENT): that bit is cleared by the charger's watchdog expiry and by a
  register reset (SLUSDV2 Table 7-30, "Reset by: WATCHDOG, REG_RST"), so write it again
  after either, or turn the charger's watchdog off. (Added 2026-12-05.)
- Decide whether charging should stop when the supervisor stops talking (STOP_WD_CHG).
  By default it continues with the hardware defaults.
- If the supervisor is ever wired to `CHG_QON`, drive it open-drain or through a diode: a
  pin that clamps it low when unpowered ends ship mode after 1 s and resets the system
  power after 10 s.

Pack monitor (INA228, address 0x40):
- Select the ±40.96 mV range (ADCRANGE = 1); with the 5 mΩ shunt that is ±8.19 A.
- Use it in triggered or shutdown mode when idle: running continuously it is the largest
  drain after the supervisor itself.
- Set its alert at 5 A or below and shed motor load on it (the charger's battery switch is
  rated 6 A continuous, 10 A for 1 s: see the decision above; changed 2026-12-05 from
  about 6 A).

Regulators: the vision rail is off until `VIS_EN` is driven high; drive it push-pull to
3.3 V.

Supervisor (STM32G0B1), at manufacture and at start-up:
- Program the option bytes before anything else: brown-out reset on at its highest level,
  and the independent watchdog in hardware mode. Both are off in a factory-fresh part.
  Read the option bytes back with the programmer first to confirm their factory values.
- Enable the switchable protection diode on the two CC sense pins.

Sensor rail and buses:
- To switch the sensor rail off: deselect every channel of the I2C switch (or hold
  `MUX_RST` low), drive `SPI_SCK`, `SPI_MOSI`, `FLOW_CS` and `TOF_LPN` low or release
  them, then drive `SNS_EN` low. Keep it off for at least 50 ms when power-cycling.
- While the sensor rail is off, `SPI_SCK` and `SPI_MOSI` stay low (or released): do not use
  the gyro then, or switch the rail on first. The gyro shares the bus with the flow
  sensor, whose lead lines are clamped to `+3V3_SNS` by the ESD arrays D18 and D19, so
  every high line feeds the dead rail through its 2.0 k series resistor (about 1.35 mA
  each). (Added 2026-12-05.)
- To switch it on: drive `SNS_EN` high, wait at least 10 ms, then release `MUX_RST`.
- Ignore `BUMP_L` and `BUMP_R` while the rail is off (they read "pressed"). With the rail
  on, a broken bumper lead also reads "pressed". A hit can be reported up to 75 ms late.
- The two barometers differ by up to 0.5 hPa: zero them against each other with the fan
  stopped.
- Read the drop sensors in turn, not all at once (22 mA each while ranging).

Vision processor:
- Keep the serial receiver off, and `VIS_TX` high-impedance, while `VIS_EN` is low.

Motors:
- Drive each bridge in slow decay (one input held high, the other carrying the inverted
  PWM) at about 25 kHz; the current reading is then valid at any time.
- The hardware current limit (about 1 A) is above the motors' stall current: detect a
  stall from the current reading.
- The drivers' current reference is powered from the supervisor (since 2026-12-05): drive
  `MOT_VREF_EN` (PA8) high before driving any motor and wait about 10 ms for the reference
  to settle; drive it low when all three motors are off (the divider then draws nothing).
  With the pin low or floating the drivers deliver no current. Strobe UCPD1_STROBE first
  (PA8 may carry the dead-battery pull-down after reset).
- `SW_FAULT` (PC15, use the internal pull-up): low while the sensor-rail switch or the left
  encoder-supply switch is in current limit, too hot or reverse-biased; `ENC_R_FAULT` (PD6,
  internal pull-up) does the same for the right encoder-supply switch. The over-current
  report is delayed about 7.5 ms by the switches.
- A coast longer than about 1 ms puts a driver to sleep; allow 250 µs for it to wake.

## The control side

The power side above is designed and reviewed. This section is the rest of the board: the
supervisor, the motor drivers, the sensors and the vision processor. The reasons for the
sensor choices are in `docs/research-sensing-robots.md` and `docs/research-sensing-parts.md`.

### What it has to do

- **Supervisor**: one microcontroller on `+3V3_AON`, on whenever the robot is on. It owns
  the motors, the fan's throttle, every sensor, the battery signals and the power switches.
  Independent hardware watchdog, brown-out reset. With the supervisor in reset or
  unprogrammed, every motor is off, the fan's throttle line is low, and the vision and
  sensor rails are off: each of those must be true by resistors, not by firmware.
- **Motors**: two drive motors and the brush roll, N20 gearmotors with 12 V windings
  (stall about 0.75 A each), one TI DRV8231A H-bridge each, with the current limited in
  hardware to about 1 A and a current reading to the supervisor. The drive motors carry
  two-channel magnetic encoders.
- **Fan**: an external hobby brushless speed controller, on a connector: battery power
  through its own fuse, a throttle signal out and a telemetry or speed signal in. The
  controller itself is not on this board (which one is still an open decision).
- **Sensors**, all read by the supervisor only:

| Job | Part | Where it sits | Link |
|---|---|---|---|
| Obstacles ahead | ST VL53L8CX, 8 × 8 zones, on a carrier board | upright behind the front wall | connector: I2C, interrupt, low-power pin |
| Drop edges, three | ST VL53L4CD on carrier boards | over the three floor windows at the nose | one connector each: I2C |
| Distance really travelled | PixArt PAA5100JE optical-flow sensor on a carrier board | looking at the floor through a window in the base | connector: SPI, chip select, motion interrupt |
| Heading | ST LSM6DSV gyro and accelerometer | on this board | SPI |
| Suction | two barometric pressure sensors of one type: one on this board (bay pressure), one on a lead in the duct before the fan | board and connector | I2C |
| Bumper, left and right | TI DRV5032 hall switches on leads, magnets on the bumper | by the bumper band, lower level | one 3-pin connector each |
| Wheel turns | the motors' encoders | in the motors | in the motor connectors |

- **Sensor supply**: the off-board sensors and the barometers run from `+3V3_SNS`, a rail
  the supervisor switches (so a hung sensor can be power-cycled and nothing draws when the
  robot is idle). It is off when its enable floats.
- **Sensor buses**: the four time-of-flight sensors all have the same fixed I2C address, and
  so do the two barometers. They sit behind an I2C switch (multiplexer) powered from
  `+3V3_AON`, one channel each, each channel pulled up to `+3V3_SNS`. No sensor is ever
  re-addressed, so a sensor that resets by itself cannot collide with another. The
  charger (0x6B) and pack monitor (0x40) stay on the main bus.
- **Vision processor**: a Seeed XIAO ESP32S3 Sense soldered flat on the board (castellated
  edge pads), supplied at its 5 V pad from `+5V_VIS` through a diode (its maker forbids
  feeding its 3.3 V pad), its camera on a ribbon to the front window. Open: the maker
  gives 15.0 mm for the board with its camera expansion fitted, and the bay has 12.3 mm
  above this board; see the mechanical notes in `docs/ROADMAP.md`. Two
  serial lines to the supervisor. Because the supervisor is powered when the vision
  processor is not, every line between them has a series resistor that limits the current
  into the unpowered part, and the supervisor's side defaults to high impedance.
- **People**: the existing button on `CHG_QON` is also the supervisor's button (read it
  without ever loading the line: see the firmware notes); a connector for a second button
  on the shell in parallel with it; one status light; one sounder.
- **Camera light**: a connector for a white LED beside the camera, switched by the
  supervisor.
- **Debug**: a programming connector (SWD and reset) and a serial port on pads.

### Nets of the control side

| Net | What |
|---|---|
| `+3V3_SNS` | switched sensor rail |
| `SNS_EN` | its enable; off when floating |
| `VMOT` | `VSYS` after the motor fuse, with the bulk capacitance |
| `VFAN` | `VSYS` after the fan fuse, at the fan connector |
| `MOT_L_IN1`, `MOT_L_IN2`, `MOT_R_IN1`, `MOT_R_IN2`, `MOT_B_IN1`, `MOT_B_IN2` | H-bridge inputs for the left wheel, right wheel and brush roll; each pulled down |
| `MOT_L_ISNS`, `MOT_R_ISNS`, `MOT_B_ISNS` | motor current readings, analogue |
| `MOT_L_A`, `MOT_L_B`, `MOT_R_A`, `MOT_R_B`, `MOT_B_A`, `MOT_B_B` | H-bridge outputs at the motor connectors |
| `ENC_L_A`, `ENC_L_B`, `ENC_R_A`, `ENC_R_B` | encoder channels |
| `FAN_THR`, `FAN_TLM` | fan throttle out (pulled down) and telemetry in |
| `MOT_VREF_EN` | supply of the motor drivers' current-reference divider, from a supervisor pin (added 2026-12-05) |
| `SW_FAULT` | open-drain fault outputs of the sensor-rail switch and the left encoder-supply switch, wired together (added 2026-12-05) |
| `ENC_R_FAULT` | open-drain fault output of the right encoder-supply switch (added 2026-12-05) |
| `SDA`, `SCL` | main I2C bus (exists) |
| `MUX_RST` | reset of the I2C switch |
| `TOF_SDA`, `TOF_SCL`, `TOF_INT`, `TOF_LPN` | forward sensor's channel and its two extra pins |
| `DROP_L_SDA`, `DROP_L_SCL`, `DROP_C_SDA`, `DROP_C_SCL`, `DROP_R_SDA`, `DROP_R_SCL` | drop sensors' channels |
| `BARO_B_SDA`, `BARO_B_SCL`, `BARO_D_SDA`, `BARO_D_SCL` | barometers' channels: on the board, and in the duct |
| `SPI_SCK`, `SPI_MOSI`, `SPI_MISO`, `IMU_CS`, `IMU_INT`, `FLOW_CS`, `FLOW_INT` | SPI bus shared by the gyro and the flow sensor |
| `BUMP_L`, `BUMP_R` | bumper switches, active low |
| `VIS_TX`, `VIS_RX` | serial to and from the vision processor, named from the supervisor's side |
| `CAM_LED` | camera light, on when high, off when floating |
| `LED_STAT`, `BUZZ` | status light and sounder |
| `SWDIO`, `SWCLK`, `NRST`, `DBG_TX`, `DBG_RX` | debug |

Already there from the power side and to be wired to the supervisor: `VIS_EN`, `CHG_INT`,
`CHG_STAT`, `CHG_CE`, `CHG_QON`, `MON_ALERT`, `CC1_SNS`, `CC2_SNS`.

### Blocks of the control side

| Block | File, module | Holds |
|---|---|---|
| Motor drive | `motor_drive.ato`, `MotorDrive` | motor fuse, bulk capacitance on `VMOT`, three DRV8231A with their current-limit and sense parts, the two 6-pin drive-motor connectors (motor, encoder supply from `+3V3_SNS`, two encoder channels) and the 2-pin brush-motor connector |
| Sensing | `sensing.ato`, `Sensing` | the `+3V3_SNS` switch, the I2C switch with its channel pull-ups, the gyro, the on-board barometer, and the connectors for the forward sensor, three drop sensors, the duct barometer, the flow sensor and the two bumper switches |
| Vision and fan | `vision_fan.ato`, `VisionFan` | the XIAO's pads with its supply decoupling and series resistors, the camera-light switch and connector, the fan fuse and the fan connector(s), the second-button connector |
| Supervisor | `supervisor.ato`, `Supervisor` | the microcontroller with its decoupling, reset and boot parts, the debug connector, the status light and the sounder, and every signal net above |

### What each control block must settle from its datasheets

Motor drive: how the DRV8231A is put to sleep and what its inputs need so that both
outputs are off with the supervisor in reset; the current-limit arithmetic for about 1 A
(reference voltage, sense resistor, the scaling of the current reading into a 3.3 V
analogue input, with a filter); decoupling; whether its current regulation suits a motor
that stalls at 0.75 A at 12 V (and what happens at 12.6 V with a cold winding); the fuse;
how much bulk capacitance, of what type, given that the pack protector trips on a charge
current of 4 to 6 A for 10 ms (a motor braking into the rail) and on 30 A for 1 ms
(inrush into the capacitors when the protector switches on); connector parts rated for
the stall current; protection of the encoder inputs.

Sensing: the load switch (rise time and inrush into the sensors' capacitors, off-state
leakage, what its enable needs to be off by default); the I2C switch (address, reset pin,
channel pull-up values for the bus speed and the lead lengths, behaviour when the sensor
rail is off while the main bus is on); the gyro's supply, decoupling and SPI mode pins;
the barometer part (choose one with a datasheet you have read; state its address and
accuracy over the 0 to 3 kPa of suction we need to resolve); each connector's pinout
matched to the carrier boards named (find each carrier's pin order from its maker's page
and say so); what each sensor draws.

Vision and fan: the XIAO's pad pattern and which pads carry supply, ground, the serial
port and boot/enable (from Seeed's documentation); whether it may be supplied at its
3.3 V pad with nothing on its 5 V pad (settled: it may not, so it is fed at its 5 V pad); its peak current against the vision regulator
and the decoupling it needs; series resistor values and the arithmetic for current into
an unpowered part; the camera-light switch (LED current, default off); the fan fuse and
connector for 3 A continuous and 5 A for a second; what a typical hobby speed controller
expects on its signal and telemetry lines (voltage levels), stated as an assumption to
check against the controller finally chosen.

Supervisor: the exact microcontroller (it must be one the part service has), with its
supply and decoupling scheme, reset circuit, boot-pin handling, and a pin table that
gives every net above a pin whose functions fit: hardware quadrature decoding for both
encoders, six PWM outputs for the motors at 20 kHz or more, a timer output for the fan
throttle that can produce both servo-style pulses and a digital throttle protocol, an
input capture or serial input for fan telemetry, five analogue inputs, two serial ports,
SPI, I2C, and interrupts. Check each assignment against the datasheet's alternate-function
table, and say what each pin does during reset. `CHG_QON` needs a pin that neither
clamps nor loads the line when the supervisor is unpowered.

## Rules for every module

1. Every value and every pin connection comes from the manufacturer's datasheet. Cite the
   section, figure, table or equation number in a comment next to it, and put the
   datasheet's document number and URL at the top of the file. If you could not find
   something in the datasheet, write `UNVERIFIED:` and what you assumed; do not present an
   assumption as fact.
2. Account for every pin of every IC: connected, or deliberately left open or tied off,
   with the datasheet's instruction for unused pins cited.
3. Every part is a ready-made component in `parts/`, made once with
   `ato --non-interactive create part -s "<manufacturer>:<exact part number>" -a` (or
   `-s C12345` for a supplier number) and kept in the repository. Do not leave generic
   `Resistor`, `Capacitor` or `Inductor` parts, or `lcsc_id` pins, in a module: with those
   every build needs the network and the atopile sign-in, and a pinned part is not even
   checked against its value. To find a part number you may use the picker in a scratch
   copy of the project (generic part with constraints, build, read the pick), then create
   the component by its number. Put each part's value, tolerance, rating and package in a
   comment on its line. Prefer parts that are already in `parts/`. The build must succeed
   with the network blocked (`NOTES.md` says how that was tested). In your report list
   every part: manufacturer, part number, supplier number, package, value and rating, so
   that someone else can check each against its datasheet.
4. `ato build` must succeed with your module instantiated in `main.ato`. Then read the
   board back with `pcbnew` and report, for each IC, a table of pin number, pin name and
   net, so the connections can be checked against the datasheet by someone else.
5. Do not place or route. Do not edit other modules, `outline.py` or `NOTES.md` (add what
   you learned to your report instead).
6. Nothing in any file may name a person, an e-mail address or an absolute home-directory
   path.

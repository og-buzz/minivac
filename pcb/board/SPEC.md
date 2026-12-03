# Main board: build spec for the power side

This is what each block of the power side has to do and how the blocks join. The
architecture and the reasons behind the part choices are in `docs/ELECTRONICS.md`. How
atopile behaves in this project is in `NOTES.md`; read it before writing a module.

The two objectives are maximum reliability and maximum battery life. Where a datasheet
offers a choice, take the one that fails safe and draws less when idle, and say which
choice you took.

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
| `+3V3_VIS` | switched 3.3 V for the vision processor |
| `SDA`, `SCL` | I2C bus, pulled up to `+3V3_AON` once, in `main.ato` |
| `CHG_INT`, `CHG_STAT`, `CHG_CE`, `CHG_QON` | charger: interrupt out, status out, charge enable in, button / ship-mode wake |
| `MON_ALERT` | pack monitor alert out |
| `VIS_EN` | enable of the switched 3.3 V rail; the rail must be OFF when this net floats |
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
| Switched 3.3 V | the same module, second instance, with a pull-down on its enable | TI TPS62933 | `power_in` from `VSYS`, `power_out` `+3V3_VIS`, `enable` = `VIS_EN` |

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

Switched 3.3 V: the pull-down on enable that holds the regulator off against its internal
pull-up, with the arithmetic.

## Decisions taken (2026-12-03)

These were put to the owner after the datasheet review (`REVIEW-power.md`) and are settled.

- **After an over-current or short-circuit trip the robot stays off until it is plugged in.**
  The protector restarts only when it sees its load removed, and this board's loads are
  always connected; plugging in the charger restarts it. The protector is kept. The
  firmware sheds motor load at about 6 A, below the protector's lowest trip (7 A), so a
  trip should mean a real fault.
- **Hardware input-current limit about 0.35 A, never above 0.5 A; the firmware raises it.**
- **USB-C is the only charge input.** In a vehicle, a 12 V USB-C adapter does the
  conversion. There are no dock contacts and no raw 12 V input.
- **A fuse at the pack, about 15 A, slow.** See "The pack's harness".
- **No second thermistor.** The protector's temperature input keeps its fixed resistors,
  so the protector does no thermal cut-off; the charger stops charging outside 0…45 °C
  from the one thermistor.

Taken on the reviewer's advice without asking: the surge clamp is a flat-clamp part
(TVS2200), the data pins of the receptacle are not connected, reverse connection of the
pack is left to keyed connectors and the pack fuse, the protector's gate resistors keep
TI's values, and the always-on regulator has no under-voltage divider.

## The pack's harness (not on this board)

| Lead | Connector on the board | What |
|---|---|---|
| Power, 2 wires, 18 AWG or heavier | J3, JST VH 2-pin | `PACK+` and `PACK-`. A 15 A slow-acting fuse in the `PACK+` wire, at the pack. It has to ride through the protector's own trips (18 A for 0.2 s), so that the protector acts first and the fuse only if the protector fails |
| Sense, 4 wires, thin | J4, JST XH 4-pin | pin 1 `PACK-_SNS`, 2 `CELL1`, 3 `CELL2`, 4 `PACK+_SNS`: the usual order of a three-cell balance lead. Each wire starts at the cell tab, not at the power wire |
| Thermistor, 2 wires | J2, JST PH 2-pin | 10 kΩ NTC (Vishay NTCLE100E3103JB0, B 3977 K: the charger's resistor network is worked out for this part), taped to the middle cell |

Before the pack is first plugged in, check its polarity at the plug with a meter. Nothing
on the board blocks a reversed pack; the fuse is what limits the damage.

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
- Decide whether charging should stop when the supervisor stops talking (STOP_WD_CHG).
  By default it continues with the hardware defaults.
- If the supervisor is ever wired to `CHG_QON`, drive it open-drain or through a diode: a
  pin that clamps it low when unpowered ends ship mode after 1 s and resets the system
  power after 10 s.

Pack monitor (INA228, address 0x40):
- Select the ±40.96 mV range (ADCRANGE = 1); with the 5 mΩ shunt that is ±8.19 A.
- Use it in triggered or shutdown mode when idle: running continuously it is the largest
  drain after the supervisor itself.
- Set its alert at about 6 A and shed motor load on it.

Regulators: the vision rail is off until `VIS_EN` is driven high; drive it push-pull to
3.3 V.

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

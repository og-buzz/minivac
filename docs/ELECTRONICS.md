# Minivac electronics: proposed architecture

Status: a proposal, 2026-12-02. Nothing here is built or bench-tested. The power side has
since been designed in `pcb/board/` and checked against the parts' datasheets
(`pcb/board/REVIEW-power.md`); where that work changed something, `pcb/board/SPEC.md` is
the current word. The changes so far: the protector sits on the main board, not on a board
at the pack; the only charge input is USB-C (in a vehicle, through a 12 V USB-C adapter);
the hardware limits the input current to about 0.35 A until the firmware raises it; and
"off" uses one extra MOSFET at the charger. On 2026-12-03 the design was split into three
boards: the main board, a pack board at the cells with the protector and the pack fuse,
and a camera board at the front window. Part figures come
from datasheets and product pages collected in `research-power.md` and
`research-controller.md` unless a line says otherwise. Lines marked *estimate* are worked
from those figures; lines marked *not verified* are from general knowledge and still need
a datasheet check.

The two objectives are **maximum reliability** and **maximum battery life**.

## What decides battery life

| Load while cleaning | Power | Share |
|---|---|---|
| Suction fan (brushless drone motor) | 13…20 W | about 80 % |
| Brush roll motor | 1…3 W | about 10 % |
| Two drive motors | about 1 W | about 6 % |
| Supervisor, sensors, regulators | about 0.2 W | about 1 % |
| Camera processor and wifi, when on | about 0.5 W | about 3 % |

All *estimates*. The fan figure follows the air-path review (`review-airpath.md`): about
13 W of air power is needed for 5 L/s once the exhaust is opened up, so more than that at
the battery. Three things follow:

1. **Run time is decided by the fan.** Fan power rises with the cube of its speed, so at
   80 % speed it draws about half. The biggest saving available to the electronics is
   closed-loop suction: measure the suction, run the fan only as hard as the floor needs,
   and boost on carpet (seen as a rise in brush-roll motor current).
2. **The electronics' own draw matters when the robot is not cleaning.** Everything that
   is not needed must be truly off, and "off" must draw microamps so a robot left in a
   cupboard for a month still has a healthy pack.
3. **Cell life is a charging matter.** Charging to 4.10 V per cell in place of 4.20 V,
   never charging below 0 °C or above 45 °C (a parked motorhome reaches both), and
   stopping discharge at about 3.3 V per cell under load do more for the pack's life than
   any part choice.

## Architecture

Two processors with separate jobs and separate supplies.

- **Supervisor**: a small microcontroller that is on whenever the robot is on. It owns the
  motors, the drop sensors, the bumper, the battery and the power switches. It has a
  hardware watchdog and its outputs default to "motors off". It can run a simple
  bump-and-turn cleaning pattern entirely by itself.
- **Vision processor**: an ESP32-S3 camera board. It owns wifi, MQTT, updates, the camera
  and route planning. The supervisor switches its supply and can power-cycle it. If it
  hangs or browns out during a wifi burst, the robot keeps its reflexes and does not drive
  off a step.

```mermaid
flowchart LR
  subgraph Pack["Battery pack"]
    CELLS["3 x 18650 in series<br/>9.0 to 12.6 V"]
    PROT["Protector and balancer<br/>BQ77915"]
    CELLS --- PROT
  end
  IN["USB-C or 12 V input<br/>dock contacts"] --> CHG["Buck-boost charger<br/>with power path<br/>BQ25798"]
  PROT <--> CHG
  CHG --> VSYS(["VSYS 9 to 12.6 V"])
  VSYS --> MON["Pack monitor<br/>INA228"]
  VSYS --> F1["Fuse"] --> ESC["Fan speed controller"] --> FAN(("Fan motor"))
  VSYS --> F2["Fuse"] --> DRV["3 x H-bridge<br/>DRV8231A"]
  DRV --> ML(("Left wheel"))
  DRV --> MR(("Right wheel"))
  DRV --> MB(("Brush roll"))
  VSYS --> B1["3.3 V always-on buck<br/>TPS62933"] --> SUP["Supervisor MCU<br/>hardware watchdog"]
  VSYS --> B2["3.3 V switched buck<br/>TPS62933"] --> VIS["Vision processor<br/>ESP32-S3 + camera"]
  SUP -- "enable" --> B2
  SUP -- "PWM, sleep, current sense" --> DRV
  SUP -- "throttle, rpm" --> ESC
  SUP <-- "UART, heartbeat" --> VIS
  SUP <-- "I2C" --> SENS["Drop sensors x3, forward<br/>distance, gyro, suction,<br/>pack monitor, charger"]
  ENC["Wheel encoders x2"] --> SUP
  BMP["Bumper, hall x2"] --> SUP
  VIS -. "wifi, MQTT" .-> NET(("Network"))
```

## Power side

| Function | Part | Why | Key figures |
|---|---|---|---|
| Cells | 3 × 18650, 3.0…3.5 Ah, welded tabs, wired in series | Welded joints do not go intermittent the way spring holders do | Peak load about 3 A, so high-capacity cells suit better than high-drain ones (*estimate*) |
| Protection and balancing | TI BQ77915 on a small board at the pack | Works with no firmware and no settings: over- and under-voltage, over-current, short circuit, balancing | 8 µA normal, 2 µA hibernate; balances up to 50 mA |
| Charging and power path | TI BQ25798 | Buck-boost, so it charges from 5 V USB-C, a USB-C PD supply or the coach's 12 V; switches are built in; the robot runs from the input while charging; charge voltage is set over I2C, so 4.10 V per cell is a setting | 3.6…24 V input, 1 to 4 cells, up to 5 A. Its sleep and ship-mode currents are *not verified* |
| Pack monitor | TI INA228 between pack and loads | Charge counting for state of charge, and a fast view of total current for fault detection | 20-bit, ±0.05 % gain error, 640 µA running, 5 µA shut down |
| Always-on 3.3 V | TI TPS62933 | Low idle current and good efficiency at the supervisor's small load | 12 µA idle; about 89 % at 10 mA and 91 % at 100 mA from 12 V (read from its graph) |
| Switched 3.3 V for the vision processor | a second TPS62933, enabled by the supervisor | Its own regulator, so wifi current bursts cannot disturb the supervisor, and its enable pin is the power switch | Rated 3 A; the camera board peaks at 366 mA |
| Off switch | the charger's battery switch (ship mode), woken by the button or by plugging in | "Off" then draws only the protector and the charger's ship-mode current | *not verified* |
| Input protection | fuse, reverse-polarity and surge protection on the charge input | A 12 V vehicle supply is electrically rough | Part not chosen |

Pack temperature is read by a thermistor taped to the middle cell, wired to the charger so
that charging stops outside 0…45 °C without relying on firmware.

An integrated alternative for protection, balancing and state of charge is the ADI
MAX17320 (2 to 4 cells, protector, balancing switches and fuel gauge in one, 38 µA). It
replaces the BQ77915 and INA228 but has to be configured before use.

## Motor drive

| Motor | Driver | Notes |
|---|---|---|
| Two wheels, one brush roll: N20 gearmotors with **12 V windings** | TI DRV8231A, one per motor | 4.5…33 V, 3.7 A peak, 1 µA asleep. Current limit set by a reference voltage and a resistor, so a stalled or jammed motor is limited in hardware; a current-sense output goes to the supervisor. The sleep pins are pulled low, so all three are off while the supervisor is in reset |
| Fan: 22xx-size brushless outrunner | see below | |

Use 12 V N20 motors, not 6 V ones. A 12 V N20 stalls at about 0.75 A; a 6 V high-power one
stalls at 1.6 A at its rated voltage and near 3 A on this pack. The supervisor scales the
PWM against the measured pack voltage so wheel speed does not sag as the pack empties.

**Fan drive: open decision.** Two routes:

- **TI MCF8316A**, an integrated sensorless driver: 8 A peak, 3 µA asleep, stall detection
  and a speed output, all specified in a datasheet. Its recommended range stops at
  1,500 Hz electrical, which is 12,860 rpm for a 14-pole motor. It is the more predictable
  part, but only if the fan's working speed stays under that.
- **A hobby drone speed controller** (AM32 or Bluejay firmware) rated 20 A or more, so it
  runs at under a tenth of its rating. These are made for exactly this motor and have no
  speed ceiling that matters here, and can report rpm back on the signal wire. Their idle
  current, their behaviour at low continuous load and their rpm reporting are *not
  verified*: no controller model was checked against a datasheet.

The air-path review puts the fan's working speed at about 15,000 rpm for 5 L/s, which is
1,750 Hz electrical on a 14-pole motor and outside the MCF8316A's recommended range. Unless
the bench test shows the fan can do its job below about 12,500 rpm, the drone speed
controller is the route, and it then has to be characterised on the bench because its
figures are not published.

A motor wound for about 1,700…1,900 rpm per volt would reach the fan's working speed near
full duty on this pack, where a speed controller is most efficient (*estimate*).

## Controller and sensors

Revised 2026-12-03 after looking at what current robot vacuums use
(`research-sensing-robots.md`) and which parts suit a robot this small
(`research-sensing-parts.md`). The short version of that research: the robots that avoid
obstacles best pair a camera with an active depth sensor and a light, and a camera alone
does worst; the low ones have dropped the laser turret, which would not fit here anyway
(the smallest scanner modules are 33 mm tall and the upper level is about 20 mm inside).
So depth comes first here and the camera is a helper.

| Function | Part | Why | Current |
|---|---|---|---|
| Supervisor | a 64-pin microcontroller, chosen in `pcb/board/` | Independent hardware watchdog, timers that count the two encoders in hardware, enough pins | a few mA running |
| Obstacles ahead | ST VL53L8CX, 8 × 8 zones over 45° × 45°, on a carrier board behind the front wall, tilted down a little | No moving parts; ST's better part in sunlight, which matters in a vehicle. Tilted down it should also see the floor ending ahead; that use is untested | about 100 mA while ranging (carrier figure) |
| Drop edges, 3 | ST VL53L4CD time-of-flight | Plain infrared reflective sensors read dark carpet as a drop. Replaces the VL6180X, whose carrier board is being discontinued. Untested on black carpet | 22 mA each while ranging, so they are read in turn |
| Distance really travelled | PixArt PAA5100JE optical-flow sensor looking at the floor, with the wheel encoders | Catches wheel slip on rugs. Straight lanes are what make one charge enough for the floor | 6 mA |
| Heading | ST LSM6DSV gyro and accelerometer | Lowest gyro noise of those compared | 0.65 mA |
| Wheel position | magnetic encoders on the N20 motors | thousands of counts per wheel turn at about 150:1 | supply current not published |
| Bumper, left and right | TI DRV5032 hall switch, magnet on the bumper band | No contacts to fill with dust | about 1…5 µA |
| Suction | two barometric pressure sensors, one in the duct before the fan and one in the bay | Gives the suction for closed-loop fan control and shows a full cup or blocked filter | under 1 mA |
| Wifi, remote view, later recognition | Seeed XIAO ESP32S3 Sense (ESP32-S3, OV2640 camera) with a small light | Streaming and a small classifier. Espressif's figures: about 8 frames a second with its small purpose-built detector, seconds per frame with a standard one. Never used for safety or position | about 155 mA average streaming, 366 mA peak; its supply is switched off when not needed |
| Fan speed | from the fan's speed controller | Stall and blockage detection | none |
| People | one button, one status light, one sounder | Start, stop, fault codes | negligible |

What this set does not give: a real map (the robot drives lanes by dead reckoning and
re-aligns on walls, which suits 10 to 15 m² and would not suit a house); recognition of
cables or pet waste (later, through the camera, perhaps on a stronger processor); and
cover for the front corners at close range (one 45° sensor at the nose does not span the
robot's width until about 21 cm ahead; the bumper covers the gap).

One to watch: ST's VL53L9CX (54 × 42 zones) is the kind of depth sensor the best robots'
systems resemble. On 2026-12-03 it was sold only as evaluation boards.

The four time-of-flight sensors share one I2C address, and so do the two barometers. They
sit behind an I2C switch, one channel each, on a sensor supply rail the supervisor can
switch off. No sensor is ever re-addressed.

## Reliability measures

- Supervisor hardware watchdog on its own clock; brown-out reset enabled.
- Every power output defaults to off: driver sleep pins pulled low, fan signal low,
  vision supply disabled, until the supervisor has started and checked itself.
- Current limits in hardware on all three brushed motors; separate fuses for the fan
  branch and the motor branch; the pack protector acts with no firmware at all.
- The supervisor times out the vision processor's heartbeat and power-cycles it.
- Drop sensors and bumper are read by the supervisor only, never through the vision
  processor.
- Locking connectors, strain relief on every lead, and a conformal coating: this board
  lives in a vacuum cleaner.
- Fault codes are kept in the supervisor and reported over MQTT when the vision processor
  is up.

## Supervisor pin budget

| Use | Pins |
|---|---|
| 3 H-bridges: two PWM inputs, sleep, fault, current sense each | 15 (3 of them analogue) |
| 2 encoders, two channels each | 4 |
| Fan: throttle out, speed in | 2 |
| I2C bus | 2 |
| I2C switch reset, forward sensor interrupt and low-power pin, sensor rail enable | 4 |
| SPI for the gyro and the flow sensor, two chip selects, two interrupts | 7 |
| Bumper, left and right | 2 |
| UART to the vision processor, plus its supply enable | 3 |
| Button, status light (3), sounder | 5 |
| Pack thermistor, charger interrupt, monitor alert | 3 |
| Debug: SWD and a UART | 4 |
| **Total** | **51** |

## How to get there

1. **Bench, from ready-made boards**: a Nucleo-64 development board as the supervisor,
   three motor-driver carriers of the same DRV887x/DRV823x family, an INA228 breakout,
   sensor breakouts, a XIAO ESP32S3 Sense, a drone speed controller, and a bench supply in
   place of the pack. Purpose: prove the fan, measure every current, and settle the fan
   driver.
2. **One board for the front bay**: about 110 × 50 mm, crescent-shaped, with the charger,
   regulators, drivers and supervisor on it and the camera board plugged in.

## Board design tools

The board will be drawn in KiCad (open source; plain-text files, a command-line tool for
rule checks and fabrication outputs, and STEP export so the board can be fit-checked in the
robot's CAD). The circuit is to be written as code with atopile, which generates and
updates the KiCad board file. Neither is set up yet. The board's outline and its four
mounting holes come from `cad/layout.py` (`PCB_BOSS`).

## Open decisions

- Fan driver: MCF8316A or a drone speed controller (after the fan bench test).
- BQ77915 with INA228, or the single MAX17320.
- Supervisor part number, and whether the second processor should instead be another
  ESP32-S3 so both run the same toolchain.
- Whether the forward sensor's 95 mA is acceptable, or a 16 mA single-zone VL53L1X with
  the camera doing the rest.

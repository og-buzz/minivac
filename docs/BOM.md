# Minivac 0.1 bill of materials

Status: 2026-12-02. The printed parts and hardware match the CAD in `cad/`. Nothing has
been built yet, so quantities for wire, foam and mesh are estimates. The electronics list
follows the proposal in `ELECTRONICS.md` and is not final.

## Printed parts

| Part | File in `cad/out/` | Qty | Material | Volume each, cm³ | Mass each if solid, g | Prints on |
|---|---|---|---|---|---|---|
| Base | `base.3mf` | 1 | PETG | 113.2 | 142 | underside |
| Top | `top.3mf` | 1 | PLA or PETG | 74.1 | 93 | underside |
| Lid | `lid.3mf` | 1 | PLA or PETG | 45.0 | 56 | flat |
| Tank | `tank.3mf` | 1 | PETG | 64.7 | 81 | underside |
| Bumper | `bumper.3mf` | 1 | PLA or PETG | 13.4 | 17 | bottom edge, with a brim |
| Guard | `guard.3mf` | 1 | PETG | 9.5 | 12 | underside |
| Cup | `cup.3mf` | 1 | PLA or PETG | 13.5 | 17 | underside |
| VortexTube | `vortextube.3mf` | 1 | PLA or PETG | 10.2 | 13 | flange down |
| FilterCandle | `filtercandle.3mf` | 1 | PLA or PETG | 4.6 | 6 | top ring down |
| Baffle | `baffle.3mf` | 1 | PLA or PETG | 3.2 | 4 | disc down |
| Impeller | `impeller.3mf` | 1 | PETG | 9.5 | 12 | back plate down; support inside the centre cup |
| Wheel | `wheel.3mf` | 2 | PLA or PETG | 13.8 | 17 | side face |
| Tyre | `wheel.3mf` | 2 | TPU | 2.2 | 3 | side face |
| MotorCap | `motorcap.3mf` | 2 | PETG | 0.71 | 0.9 | underside |
| Roll | `roll.3mf` | 1 | TPU | 9.1 | 11 | standing on its plain end, with a brim |
| RollHub | `rollhub.3mf` | 1 | PETG | 0.50 | 0.6 | collar down |
| Glide_F | `glide.3mf` | 1 | PLA or PETG | 0.53 | 0.7 | underside |
| Glide_R | `glide.3mf` | 1 | PLA or PETG | 0.38 | 0.5 | underside |
| **Total** | | | | **405** | **506** | |

`wheel.3mf` holds the wheel and its tyre as two bodies, and `glide.3mf` holds both glides: split them in the slicer.
Masses assume solid plastic at 1.25 g/cm³ (1.21 for TPU); most walls are thin enough that the parts print close to solid.

Print everything with a 0.4 mm nozzle, no supports, except the impeller, whose centre cup
needs support inside it. `Top` (175 mm) and `Lid` (170 mm) fit a 180 × 180 mm bed with
2.5 mm to spare, so no brim. Give the `Roll` and the `Bumper` a brim: both stand tall on a
small footprint. The `Roll`'s fins are 1.0 mm thick: thinner fins press on the floor more
softly, thicker ones harder (`ROLL_FIN_T` in `cad/layout.py`). Print the `Base` in PETG:
the two snap fingers that hold the brush roll's motor bend across the layers.

## Fasteners and hardware

One screw does every printed joint: M3 × 8 countersunk into an M3 heat-set insert.

| Item | Qty | Where it goes |
|---|---|---|
| M3 × 8 countersunk socket screw (ISO 10642) | 20 | deck to base 4, lid 8, drive-motor caps 4, guard 4 |
| M3 heat-set insert, 4 mm long, 4.6…5.0 mm outside diameter | 24 | one per screw above, plus 4 in the board bosses |
| M3 × 8 button-head screw | 4 | circuit board to its bosses |
| M3 × 5 countersunk screw | 4 | fan motor to lid. Check the motor's thread depth: a longer screw reaches the windings |
| Steel rod, 3 mm, cut to 87 mm (86…88 will do) | 1 | through the brush roll; its end is the roll's free-end journal. Deburr the ends |
| Steel dowel pin 4 × 12 mm | 2 | tank to base (glue them into the tank) |
| Disc magnet 6 × 2 mm | 8 | tank to base 4, dust cup to base 4 |
| Closed-cell foam strip, self-adhesive, 1 mm thick, about 4 mm wide | about 1.2 m | air seals: tops of the collector, duct and scroll walls, round the vortex tube's flange |
| Coarse filter mesh or thin foam, about 110 × 22 mm | 1 | wraps the filter frame |
| Silicone sealant | a dab | the fan wire notch |

The insert holes are 4.2 mm, a middle value for common M3 inserts. Print one boss as a
test before committing; the diameter is one number, `INSERT_D`, in `cad/layout.py`.

## Motors

| Item | Qty | Notes |
|---|---|---|
| N20 gearmotor, 12 V winding, about 100 rpm, with magnetic encoder | 2 | drive wheels. Encoder no more than 9 mm long behind the motor, with soldered leads or a top-entry connector (there is no room for a rear plug) |
| N20 gearmotor, 12 V winding, 300…500 rpm, no encoder | 1 | brush roll |
| EMAX ECO II 2207 1900 KV brushless outrunner: 27.5 mm can, 16 x 16 mm M3 mounting pattern, M5 threaded shaft | 1 | suction fan, the motor for the first build. Whether 1,900 KV or about 2,300 to 2,400 KV is right is settled by the suction rig. Trim the threaded shaft to 8 mm. Its nut clamps the impeller |

## Battery

| Item | Qty | Notes |
|---|---|---|
| 18650 lithium-ion cell, 3.0…3.5 Ah, with welded tabs | 3 | in series |
| Nickel strip or 18 AWG silicone wire | as needed | cell links and leads |
| 10 kΩ NTC thermistor (Vishay NTCLE100E3103JB0) | 1 | taped to the middle cell of the series string, on a 2-wire lead to the main board |

## Electronics (proposal, not final)

The boards themselves now have a parts list with supplier numbers, stock and prices in
`pcb/BOM.md`; where it and the table below differ, `pcb/BOM.md` is the newer.

| Function | Part | Qty | Price seen |
|---|---|---|---|
| Pack protection and balancing | TI BQ77915 | 1 | not checked |
| Charger with power path | TI BQ25798 | 1 | not checked |
| Pack monitor | TI INA228 | 1 | $14.95 as an Adafruit breakout |
| 3.3 V regulators | TI TPS62933 | 2 | not checked |
| Brushed motor drivers | TI DRV8231A | 3 | not checked |
| Fan drive | drone speed controller, 20 A or more (or TI MCF8316A if the fan runs slow enough) | 1 | not checked |
| Supervisor | STM32G0-class microcontroller, 64 pins | 1 | not checked |
| Vision and wifi | Seeed XIAO ESP32S3 Sense | 1 | $18.90 |
| Drop sensors | ST VL53L4CD on carrier boards | 3 | not checked |
| Forward distance sensor | ST VL53L8CX on a carrier board | 1 | US$24.95 (Pololu, 2026-12-03) |
| Floor optical-flow sensor | PixArt PAA5100JE on a carrier board | 1 | not found |
| Gyro and accelerometer | ST LSM6DSV | 1 | not checked |
| Bumper sensors | TI DRV5032 hall switch, each with a small magnet on the bumper | 2 | not checked |
| Suction sensors | barometric pressure sensor | 2 | not chosen |
| Input | USB-C receptacle, fuse, surge and reverse-polarity protection | 1 set | not chosen |
| People | push button, status light, sounder | 1 each | not chosen |

## Not yet in the design

- Bumper return springs or foam pads, and the magnets for its two hall sensors.
- A cap for the tank's fill port and a mount for the mop pad.
- A fine (pleated) exhaust filter.
- A flexible sealing strip behind the brush roll.

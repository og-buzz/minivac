# Minivac 🧹

**A little robot vacuum you print and build yourself.**

<p align="center">
  <img src="docs/img/hero.png" alt="Minivac 0.1 seen from the front left: a round two-level body with a wheel at the side and the bumper band round the front" width="640">
</p>

Minivac is a small, open robot vacuum: 175 mm across and 75.5 mm tall, with a 3D-printed
body built round cheap N20 gearmotors, a drone motor for suction and three 18650 cells.
Its reference job is the floor of a motorhome. It is for people who like to print, solder
and tinker, and who would rather understand their robot than buy one.

Everything is here to read and change: the CAD as Python, the files to print, the circuit
boards as code, the parts lists and the reviews.

> [!IMPORTANT]
> **Status: 0.1, a design on paper.** Nothing has been printed, built or tested yet, and
> every performance figure in this repository is an estimate.
>
> **What exists today:** the CAD (complete enough to print, it assembles without clashes
> and has been through a design review), the print files, three routed circuit boards with
> their order files, and a prototype plan.
>
> **What does not:** a printed part, a built board, and any firmware.
>
> **Being reworked (December 2026):** the main board described below is being replaced by
> three smaller 4-layer boards joined by cables (POWER, DRIVES and CONTROL, in
> [`pcb/SPLIT.md`](pcb/SPLIT.md)). They are routed and pass the rule check, with open items
> listed there and no order files yet. The body is to grow to 203 mm with a filter bin in
> place of the cyclone and one side brush; that body is not drawn, so the pictures, the
> 175 mm figures and the 180 × 180 mm bed below describe the earlier design.

<p align="center">
  <img src="docs/img/xray.png" alt="The same view with the shells see-through: the three cells round the fan, the fan motor in the middle, the brush roll at the front" width="560">
</p>
<p align="center"><em>Shells see-through. Pink: the bought parts (cells, motors, camera).</em></p>

## At a glance

Figures from the design documents. None is measured.

| | |
|---|---|
| Size | 175 mm across, 75.5 mm tall |
| Body | 21 printed pieces, about 405 cm³ of plastic |
| Printer | a 180 × 180 mm bed and a 0.4 mm nozzle; no supports, except inside the fan's centre cup |
| Plastics | PETG, PLA or PETG, and TPU for the brush roll and the tyres |
| Joints | one screw throughout: M3 × 8 countersunk into an M3 heat-set insert |
| Battery | three 18650 cells in series, 3.0…3.5 Ah: 9.0 V empty, 12.6 V full |
| Charging | USB-C |
| Drive | two N20 gearmotors with encoders, 50 mm wheels |
| Brush roll | 91 mm long, four soft fins on a slim core, its own N20 motor in line |
| Suction | a 64 mm printed centrifugal fan on a brushless drone motor |
| Dust cup | 84 ml, pulls out downwards; perhaps half of it usable |
| Water tank | 179 ml, round the rear |
| Brains | a supervisor microcontroller for motors, sensors and battery; a small camera board for vision and wifi |
| Circuit boards | three: main (six copper layers, 145.3 × 49.3 mm), pack (two layers, 56.5 × 22.3 mm), camera (two layers, 30 × 26 mm, outline provisional) |
| Run time | about 75 minutes at full power, about 30 m² per charge: estimates from the CAD |

## How it works 🌀

| Level | Contents |
|---|---|
| Lower (6…52 mm) | A 12 mm high mouth under the nose leading to a 91 mm brush roll (four soft fins on a slim core) with its own motor in line; a collector over the roll feeding a 76 mm cyclone chamber with an 84 ml dust cup that pulls out downwards; two drive motors with 50 mm wheels; a 179 ml water tank round the rear; a bumper band round the front |
| Upper (52…75.5 mm) | A 64 mm centrifugal fan directly above the cyclone; three 18650 cells in trays round the fan; an electronics bay at the front with a camera window straight ahead |

<p align="center">
  <img src="cad/out/plan.png" alt="Plan of both levels: wheels, brush roll, cyclone and tank below; fan, cells and electronics bay above" width="820">
</p>

How the air and dirt move: debris passes under the nose to the brush roll, which carries it
under itself and up its rear side into a collector running the length of the roll. Air
carries it through a short duct into the cyclone, where it spins out into the cup. The air
leaves up the centre tube, past a coarse filter, into the fan and out at the rear left.

<p align="center">
  <img src="docs/img/section.png" alt="Cut along the centre line, front on the right: brush roll, cyclone with the dust cup under it, fan above, tank at the rear" width="640">
</p>
<p align="center"><em>Cut along the centre line, front on the right.</em></p>

## Print it 🖨️

The files to print are in [`prints/`](prints/), one 3MF per part. Volumes and masses are in
[`docs/BOM.md`](docs/BOM.md), bed faces and notes in [`prints/README.md`](prints/README.md).

### First, the fit-test pieces

Five small pieces to print before the body. Each one holds a real bought part, or a real
printed part, against the numbers in `cad/layout.py`, so that a wrong fit number is found
on a few grams of plastic and not on 400 cm³ of body. They are in
[`prints/fit-tests/`](prints/fit-tests/) and already lie on the bed as they print.
[`docs/prototype-fit-tests.md`](docs/prototype-fit-tests.md) says what to try in each.

<table>
  <tr>
    <td align="center" width="20%"><img src="docs/img/fit-tests/coupon_fits.png" alt="Fit-test piece with graded holes and bosses" width="150"><br><b>coupon_fits</b><br>PETG<br><sub>graded holes for inserts, magnets, glides and dowel pins</sub></td>
    <td align="center" width="20%"><img src="docs/img/fit-tests/coupon_bores.png" alt="Fit-test piece with three small hubs" width="150"><br><b>coupon_bores</b><br>PLA or PETG<br><sub>graded shaft bores</sub></td>
    <td align="center" width="20%"><img src="docs/img/fit-tests/coupon_roll_end.png" alt="Fit-test piece: a short cut of the brush roll's driven end" width="150"><br><b>coupon_roll_end</b><br>TPU<br><sub>the roll's driven end</sub></td>
    <td align="center" width="20%"><img src="docs/img/fit-tests/coupon_motor_pocket.png" alt="Fit-test piece: the roll motor's pocket" width="150"><br><b>coupon_motor_pocket</b><br>PETG<br><sub>the roll motor's pocket with its snap fingers</sub></td>
    <td align="center" width="20%"><img src="docs/img/fit-tests/coupon_cradle.png" alt="Fit-test piece: one drive motor's cradle" width="150"><br><b>coupon_cradle</b><br>PETG<br><sub>one drive motor's cradle</sub></td>
  </tr>
</table>

### Then, the parts

Sixteen files make the 21 pieces. Quantities and plastics are from `docs/BOM.md`.

<table>
  <tr>
    <td align="center" width="25%"><img src="docs/img/parts/base.png" alt="Base" width="190"><br><b>Base</b><br>1 × PETG<br><sub><code>base.3mf</code></sub></td>
    <td align="center" width="25%"><img src="docs/img/parts/top.png" alt="Top" width="190"><br><b>Top</b><br>1 × PLA or PETG<br><sub><code>top.3mf</code></sub></td>
    <td align="center" width="25%"><img src="docs/img/parts/lid.png" alt="Lid" width="190"><br><b>Lid</b><br>1 × PLA or PETG<br><sub><code>lid.3mf</code></sub></td>
    <td align="center" width="25%"><img src="docs/img/parts/tank.png" alt="Tank" width="190"><br><b>Tank</b><br>1 × PETG<br><sub><code>tank.3mf</code></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/img/parts/bumper.png" alt="Bumper" width="190"><br><b>Bumper</b><br>1 × PLA or PETG<br><sub><code>bumper.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/guard.png" alt="Guard" width="190"><br><b>Guard</b><br>1 × PETG<br><sub><code>guard.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/cup.png" alt="Dust cup" width="190"><br><b>Cup</b><br>1 × PLA or PETG<br><sub><code>cup.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/vortextube.png" alt="Vortex tube, the cyclone's centre tube" width="190"><br><b>VortexTube</b><br>1 × PLA or PETG<br><sub><code>vortextube.3mf</code>, the centre tube</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/img/parts/filtercandle.png" alt="Filter candle, the filter frame" width="190"><br><b>FilterCandle</b><br>1 × PLA or PETG<br><sub><code>filtercandle.3mf</code>, the filter frame</sub></td>
    <td align="center"><img src="docs/img/parts/baffle.png" alt="Baffle" width="190"><br><b>Baffle</b><br>1 × PLA or PETG<br><sub><code>baffle.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/impeller.png" alt="Impeller, the fan wheel, seen from below so the blades show" width="190"><br><b>Impeller</b><br>1 × PETG<br><sub><code>impeller.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/wheel.png" alt="Wheel with its tyre" width="190"><br><b>Wheel and Tyre</b><br>2 × PLA or PETG, 2 × TPU<br><sub><code>wheel.3mf</code>, two bodies</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/img/parts/motorcap.png" alt="Motor cap" width="190"><br><b>MotorCap</b><br>2 × PETG<br><sub><code>motorcap.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/roll.png" alt="Brush roll with four fins" width="190"><br><b>Roll</b><br>1 × TPU<br><sub><code>roll.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/rollhub.png" alt="Roll hub" width="190"><br><b>RollHub</b><br>1 × PETG<br><sub><code>rollhub.3mf</code></sub></td>
    <td align="center"><img src="docs/img/parts/glide.png" alt="The front and rear glides" width="190"><br><b>Glide_F and Glide_R</b><br>1 + 1 × PLA or PETG<br><sub><code>glide.3mf</code>, two bodies</sub></td>
  </tr>
</table>

Good to know before slicing:

- **The part files hold each part where it sits in the robot, not lying on the bed.**
  `prints/README.md` names the face that goes on the bed and says which parts need turning.
  That table has not been tried in a slicer.
- **The Lid and the Impeller wait for the fan motor.** The lid's motor mount and the
  impeller's hub are redrawn for the fan motor actually bought before they are printed.
- `wheel.3mf` holds the wheel and its tyre, and `glide.3mf` holds both glides: split them
  in the slicer.
- No supports, except inside the impeller's centre cup. Give the Roll and the Bumper a
  brim: both stand tall on a small footprint.
- Print the Base in PETG: the two snap fingers that hold the brush roll's motor bend across
  the layers.
- The Top (175 mm) and the Lid (170 mm) fit a 180 × 180 mm bed with 2.5 mm to spare.
- The documents give no layer height, wall count or infill yet.

## The electronics ⚡

Three boards: a **main board** in the front bay, a small **pack board** at the cells, and a
**camera board** at the front window. There is no drawn schematic: the circuit is written
as code (atopile) in [`pcb/board/*.ato`](pcb/board/), and
[`pcb/board/netlist.md`](pcb/board/netlist.md) lists every part, pad and connection as read
back from the board. Here is the shape of it:

```mermaid
flowchart LR
  subgraph PACKB["Pack board"]
    CELLS["Three 18650 cells in series"]
    PROT["Pack protector and balancer"]
    FUSE["15 A blade fuse"]
    CELLS --- PROT
    PROT --- FUSE
  end

  subgraph MAINB["Main board"]
    USB["USB-C charge input"]
    MON["Pack monitor"]
    CHG["Charger and power path"]
    R3V3["3.3 V regulator, always on"]
    R5V["5 V regulator, switched"]
    MCU["Supervisor microcontroller"]
    DRV["Three motor drivers"]
    FANC["Fan connector with its own fuse"]
    MUX["I2C switch"]
    IMU["Gyro and accelerometer"]
    USB --> CHG
    MON --- CHG
    CHG -->|"system rail"| R3V3
    CHG --> R5V
    CHG -->|"motor fuse"| DRV
    CHG --> FANC
    R3V3 --> MCU
    MCU -->|"enable"| R5V
    MCU --> DRV
    MCU -->|"throttle"| FANC
    MCU --- MUX
    MCU --- IMU
  end

  FUSE -->|"two-wire lead"| MON
  DRV --> MOTORS["Two wheel motors and the brush roll motor"]
  MOTORS -->|"wheel encoders"| MCU
  FANC --> ESC["Fan speed controller and fan motor"]
  MUX --- TOF["Forward distance sensor and three drop sensors"]
  MUX --- BARO["Two pressure sensors for suction"]
  MCU --- FLOW["Floor flow sensor"]
  BUMP["Two bumper switches"] --> MCU
  R5V --> CAM["Camera board"]
  MCU ---|"serial"| CAM
```

The pack looks after itself: its protector (a TI BQ77915) and fuse sit at the cells, so the
lead to the main board is protected too. On the main board a TI BQ25798 charges from USB-C
and feeds the system rail, a TI INA228 measures the pack, and two TI TPS62933 regulators
make the always-on 3.3 V and the switched 5 V. The supervisor is an STM32G0B1. It owns the
motors (one TI DRV8231A each), the fan's throttle, every sensor and the power switches. The
board is designed so that with the supervisor in reset every motor is off. The fan runs from a bought hobby speed
controller on a connector; which one is still open. The camera board carries a Seeed XIAO
ESP32S3 Sense for vision and wifi, and the supervisor switches its supply.

### Main board

<table>
  <tr>
    <td align="center" width="50%"><img src="pcb/board/render_top.png" alt="Main board, top side, 3D view: connectors, the supervisor in the middle, two inductors" width="420"><br><sub>Top: connectors, the supervisor, the regulators</sub></td>
    <td align="center" width="50%"><img src="pcb/board/render_bottom.png" alt="Main board, underside, 3D view: the charger, the motor drivers and most of the small parts" width="420"><br><sub>Underside: most of the small parts</sub></td>
  </tr>
</table>

A half-moon of 145.3 × 49.3 mm that fills the front bay, with a notch for the camera. It
holds 272 footprints, 82 on top and 186 underneath, on six copper layers. The pictures are
KiCad's 3D view; only the parts whose models are in the repository show.

<table>
  <tr>
    <td align="center" width="50%"><img src="pcb/board/copper_1_top.png" alt="Main board, top copper layer" width="420"><br><sub>Copper layer 1, the top</sub></td>
    <td align="center" width="50%"><img src="pcb/board/copper_3_in2.png" alt="Main board, inner copper layer 3 with signal tracks and the charger's switch-node pours" width="420"><br><sub>Copper layer 3, signals inside the board</sub></td>
  </tr>
</table>

**Status: routed, never built.** KiCad's design-rule check shows 0 unconnected items and
0 errors, and the order files are in `pcb/board/fab/` (a set for PCBWay, the board house, in `pcb/board/fab/pcbway/`). It has not been ordered. This is a
first prototype spin, and several things in it rest on estimates. The list
["Before ordering"](pcb/board/README.md#before-ordering-what-is-still-to-check) in
`pcb/board/README.md` says what a person must still check: filled and capped vias, the
stackup on the order form, part rotations and more.

### Pack board

<p align="center">
  <img src="pcb/pack/layout_3d.png" alt="Pack board, 3D view of the bare board with its pads labelled" width="520">
</p>

A plain rectangle of 56.5 × 22.3 mm on two layers, long and narrow to sit between the
cells. It holds the protector, its two MOSFETs, a thermistor and a soldered 15 A fuse; the
cells and the lead are soldered to pads. The picture shows the bare board, because the part
models are not in the repository. **Status:** laid out and routed, rule check clean
(0 errors, 0 unconnected), order files in `pcb/pack/fab/` (PCBWay set in `pcb/pack/fab/pcbway/`). Not ordered, not built. The
robot's body has no place for it yet.

### Camera board

A small carrier for the vision processor and the camera light: a rectangle of 30 × 26 mm on
two layers, the module, the two connectors and four test pads on top, ten small parts
underneath. **Status:** laid out and routed, rule check clean (0 errors, 0 unconnected),
order files in `pcb/camera/fab/` (PCBWay set in `pcb/camera/fab/pcbway/`). Not ordered, not built: its outline and mounting holes are
provisional until the robot's front is settled (`pcb/camera/README.md`, "Before ordering").

More in [`pcb/README.md`](pcb/README.md), with the parts, stock and prices in
[`pcb/BOM.md`](pcb/BOM.md) and what PCBWay, the board house, requires in [`pcb/PCBWAY.md`](pcb/PCBWAY.md). The thinking behind the architecture is in
[`docs/ELECTRONICS.md`](docs/ELECTRONICS.md). No firmware exists.

## Build it in steps 🔧

The design will change a lot once parts are in hand. So the plan,
[`docs/PROTOTYPE.md`](docs/PROTOTYPE.md), builds real parts in the order that settles the
biggest unknowns first. Each step ends with a test that decides whether to go on or go back.

0. **Fits.** Print the five fit-test pieces, plus one glide, the roll hub and a motor cap.
   Try the real inserts, magnets, pins, rod and one motor in them.
1. **Suction rig.** Print the air path and run the fan from a hobby speed controller and a
   servo tester. No electronics, no firmware. Measure suction, airflow, current and noise.
   If it misses the Must figures (0.6 kPa, 8 CFM), the fan and air path change before
   anything else is built.
2. **Rolling chassis.** Add wheels, motors, roll, bumper and tank. Drive it from a Nucleo
   board and ready-made driver boards. This is where the firmware starts. Try the roll on
   rice, oats, cereal and hair.
3. **Sensing.** Fit the sensors on their carrier boards, taped or bracketed in place, and
   find out where each one has to sit.
4. **Power.** Build the pack with its protector and fuse. The pack board is the first
   custom board: small, cheap, and the one that matters for safety.
5. **Body revision.** Redraw the body round what steps 1 to 4 showed.
6. **Custom boards.** Lay out the main and camera boards from the bench build's final wiring.

What to buy for each step, with sources and the prices seen, is in the shopping list:
[`docs/prototype-shopping.md`](docs/prototype-shopping.md). It also says where real
products differ from what the design assumed.

## Design points

- **One screw.** Every printed joint is an M3 × 8 countersunk screw into an M3 heat-set
  insert. The fan motor's four M3 × 5 screws are the only exception.
- **No screws where a clamp will do.** The cyclone's centre tube is clamped between base and
  deck; the dust cup and the tank hold on with magnets; the bumper hooks into keyholes;
  the brush roll's motor snaps into its pocket.
- **Room for real debris.** There is 10 mm of free height under the roll's core, and a
  pocket between two of its fins carries a 10 mm ball.
- **Prints on a 180 mm bed**, without supports except inside the fan's centre cup: about
  405 cm³ of plastic in 21 pieces.
- **The brush roll comes out** after four screws: its free end swings down and it pulls off
  a hexagonal hub. There is no belt or gear to refit.
- **A bumper that can be pressed.** Its face stands 4 mm proud of the base and 2.5 mm proud
  of the top, more than its 2.4 mm of travel.
- **Dimensions live in one file.** Every part is generated from `cad/layout.py`, which
  checks its own clearances.

## What is not done

This is an early release. Known gaps:

- Nothing is printed. Press fits (wheels, roll hub, pins, inserts) and the 0.5 mm foam
  seals are untested.
- The suction fan is unproven: see "Fan against air path" in `docs/ROADMAP.md`.
- Four rounds of design review found and fixed several blockers; `docs/REVIEW.md` lists what
  is still open.
- The brush roll is TPU fins on a steel rod, with no bristles, and there is no flexible
  seal behind it yet. How hard the fins should press on the floor is a matter for trials.
- The cyclone is squat for its diameter, so perhaps half of the cup's 84 ml is usable.
- The filter is a coarse mesh that protects the fan. There is no fine filter.
- It cannot climb: the glides sit 0.3 mm off the floor.
- The bumper has no return springs or sensors yet, and it covers the front only: it does
  not sense a hit from the side, or anything lower than 14 mm or above 50 mm. The tank has
  no fill cap, drip control or mop pad mount.
- Electronics: the main board (charger, pack monitor, regulators, supervisor, motor drivers,
  sensing) is designed, checked against the parts' datasheets, placed and routed on six copper
  layers; KiCad's check shows no open connection and no error, and its order files are in
  `pcb/board/fab/`. It has not been ordered: `pcb/board/README.md` lists what must be checked
  first (filled and capped vias, the stackup on the order form, part rotations). The pack board
  is laid out and routed, with its order files in `pcb/pack/fab/`. The camera board is laid out
  and routed too (`pcb/camera/fab/`), on a provisional outline. Nothing is built or tested. The rest is a proposal (`docs/ELECTRONICS.md`). No firmware exists.

The roadmap and the performance targets, measured the way Vacuum Wars tests robot vacuums,
are in [`docs/ROADMAP.md`](docs/ROADMAP.md).

## Repository layout

| Path | What |
|---|---|
| `cad/layout.py` | Every shared dimension, with self-checks: `python3 cad/layout.py` |
| `cad/SPEC.md` | What each part is, feature by feature, and the rules the generators follow |
| `cad/parts/` | One Python generator per printed part; `refs.py` holds stand-ins for bought parts |
| `cad/build.py` | Builds every part, assembles them, checks for clashes, writes pictures |
| `cad/plan.py` | Draws both levels from above out of `layout.py` |
| `cad/out/` | Built files: a STEP per part, the assembly as STEP, pictures and sections |
| `prints/` | The 3MF files to print, one per part, with `prints/README.md` (parts, quantities, materials, orientation); the fit-test pieces are in `prints/fit-tests/` |
| `pcb/` | The three circuit boards (main, pack, camera): atopile source, the KiCad boards, the datasheet reviews, and `pcb/BOM.md` with stock and prices. See `pcb/README.md` |
| `docs/PROTOTYPE.md` | The prototype plan: what to build in which order, and the test that ends each step |
| `docs/prototype-fit-tests.md`, `cad/coupons.py`, `prints/fit-tests/` | Five small pieces to print first, to try the real inserts, magnets, motors and rod in |
| `docs/prototype-shopping.md` | What to buy for each step, with sources and the prices seen, and where real products differ from what the design assumed |
| `docs/BOM.md` | Bill of materials: printed parts, hardware, motors, battery, electronics |
| `docs/ROADMAP.md` | Performance criteria and roadmap |
| `docs/ELECTRONICS.md` | Proposed electronics: power, motor drive, controller, sensors |
| `docs/REVIEW.md` | Design review summary: what was found and what was done about it |
| `docs/review-*.md` | The reviewers' full reports, in the order they were written: three reviews of an earlier iteration, a re-check, and a final check of this release |
| `docs/research-*.md`, `docs/vacuumwars-scoring.md` | Research notes with their sources |
| `docs/img/` | Pictures made for this page: one per printed part in `docs/img/parts/`, one per fit-test piece in `docs/img/fit-tests/`, and trimmed copies of pictures from `cad/out/`. They are not rewritten by the build |

## Using the CAD

To print, take the 3MF files from `prints/` (STEP files are in `cad/out/`); `prints/README.md` and `docs/BOM.md` list materials and
print orientation.

To change the design, edit `cad/layout.py`, check it with `python3 cad/layout.py`, and
rebuild with `python3 cad/build.py`. The generators emit command scripts for SolidCraft's
command-line tool, `solidcraft-cli`, which must be on the path. Python 3 is the only other
requirement.

Coordinates: X forward, Y left, Z up, floor at Z = 0, millimetres.

## How this was made

The design, the review and the documents were produced with an AI assistant (Claude)
working to the author's requirements. The design reviews in `docs/` are desk reviews:
AI reviewers measuring the CAD model, not people handling parts. Treat every number as
unverified until a printed robot has been tested.

## Licence

[PolyForm Noncommercial License 1.0.0](LICENSE.md). In short: free to use, change and share
for any noncommercial purpose. Read the licence for the exact terms.

Required Notice: Copyright 2026 og-buzz (https://github.com/og-buzz/minivac)

Product names mentioned here (Vacuum Wars, Fleetwood Bounder and the part makers' names)
belong to their owners and are used only for reference.

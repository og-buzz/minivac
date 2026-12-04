# Minivac

A small robot vacuum with a 3D-printed body: 175 mm across and 75.5 mm tall, built round
cheap N20 gearmotors, a drone motor for suction and three 18650 cells. Its reference job is
the floor of a motorhome.

**Status: 0.1, a design on paper.** The CAD is complete enough to print, it assembles
without clashes, and it has been through a design review. Nothing has been printed, fitted
or tested yet, and every performance figure in this repository is an estimate.

**Next: a prototype, built in steps.** `docs/PROTOTYPE.md` gives the order: small fit-test
prints first, then a suction rig, a rolling chassis on ready-made boards, sensing and
power, and only then a revised body and the custom circuit boards.

![Minivac 0.1](cad/out/assembly_iso.png)

## What is in it

| Level | Contents |
|---|---|
| Lower (6…52 mm) | A 12 mm high mouth under the nose leading to a 91 mm brush roll (four soft fins on a slim core) with its own motor in line; a collector over the roll feeding a 76 mm cyclone chamber with an 84 ml dust cup that pulls out downwards; two drive motors with 50 mm wheels; a 179 ml water tank round the rear; a bumper band round the front |
| Upper (52…75.5 mm) | A 64 mm centrifugal fan directly above the cyclone; three 18650 cells in trays round the fan; an electronics bay at the front with a camera window straight ahead |

![Plan of both levels](cad/out/plan.png)

How the air and dirt move: debris passes under the nose to the brush roll, which carries it
under itself and up its rear side into a collector running the length of the roll. Air
carries it through a short duct into the cyclone, where it spins out into the cup. The air
leaves up the centre tube, past a coarse filter, into the fan and out at the rear left.

![Cut along the centre line, front on the right](cad/out/section_y0.png)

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
  is laid out and routed, with its order files in `pcb/pack/fab/`. The camera board is not laid
  out. Nothing is built or tested. The rest is a proposal (`docs/ELECTRONICS.md`). No firmware exists.

The roadmap and the performance targets, measured the way Vacuum Wars tests robot vacuums,
are in `docs/ROADMAP.md`.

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

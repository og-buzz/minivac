# Minivac: performance criteria and roadmap

The yardstick is the set of robot vacuum tests published by Vacuum Wars, with targets set
for a 175 mm robot whose reference job is the floor of a 36 ft Class A motorhome (a
Fleetwood Bounder 35K: an estimated 10…15 m² of open floor with the slides out).

Source notes are in `vacuumwars-scoring.md`. The test procedures were read twice and the
two reads agree; the averages and per-robot numbers were read once, through a tool that
summarises pages. Vacuum Wars does not publish its category weights, most of its
quantities (grams of sand, run times) or a noise test.

## How the targets are set

- Tests and units follow Vacuum Wars, so a home result can be put beside their numbers.
- **Must** is what makes the robot useful in the reference motorhome. **Aim** is the Vacuum
  Wars average where a robot this size can reach it, and a scaled figure where it cannot
  (bin, area per charge).
- Every figure in the "Minivac 0.1" column is an estimate from the CAD. Nothing has been
  built or measured.

## Criteria

| # | Test, as Vacuum Wars runs it | Vacuum Wars average (best seen) | Minivac 0.1 (estimate) | Must | Aim | Depends on |
|---|---|---|---|---|---|---|
| 1 | Suction at the nozzle, manometer, max power | 0.99 kPa (1.23; 0.41 on a top-20 robot) | not known. See "Fan against air path" below | ≥ 0.6 kPa | ≥ 1.0 kPa | fan bench test |
| 2 | Airflow at the nozzle, anemometer, max power | 17 CFM = 8 L/s (21 CFM) | design point 10.6 CFM = 5 L/s, at about 15,000 rpm | ≥ 8 CFM | ≥ 10.6 CFM | fan bench test |
| 3 | Carpet deep clean: sand worked into medium-pile carpet, 3 runs, bin weighed | 78 % (94 %; lowest seen 61 %) | no figure until tested: a 91 mm roll with four flexible fins and no bristles | ≥ 50 % | ≥ 78 % | carpet test; bristle strips if fins alone fall short |
| 4 | Pet hair: 2.5 in hair pressed into carpet, 2 runs | 82 % (100 %) | no figure until tested | ≥ 60 % | ≥ 82 % | carpet test |
| 5 | Hair tangle: 7 in hair on hard floor, 2 runs, share left wrapped on the brushes | 26 % (0 %) | unknown; the roll comes out after four screws | ≤ 26 % | ≤ 10 %, roll comes out without tools | test; a tool-free guard latch |
| 6 | Crevices: coffee grounds in 1/8 in and 1/4 in deep hard-floor grooves | score about 2 (1.0…2.5; scale not published) | expected weak: under 5 m/s at the mouth and no flexible seal behind the roll; the slot under the guard behind the roll is where the air moves fastest along the floor | ≥ 80 % by weight out of the 1/8 in groove in one pass | the same out of the 1/4 in groove | a sealing strip behind the roll; fan bench test |
| 7 | Surface debris, hard floor and carpet (not scored, used to find deal-breakers) | every ranked robot passes | the mouth under the nose is 12 mm high with lanes 17.6 mm wide between its fins; there is 10 mm under the roll's core and a pocket between two fins carries a 10 mm ball; untested | ≥ 95 % by weight of debris up to 10 mm on hard floor in one pass | the same on low-pile carpet | roll test with real debris |
| 8 | Navigation efficiency on a fixed floor plan | 0.7 m²/min (0.91) | 0.4 m²/min at 150 mm/s with the 91 mm roll | ≥ 0.3 m²/min: the reference floor in under 50 min | ≥ 0.5 m²/min | odometry, lane driving |
| 9 | Area covered per charge | 109 m² = 1,170 sq ft | about 30 m² | ≥ 20 m²: the reference floor with margin | ≥ 30 m² at max power | power budget, battery |
| 10 | Run time at max power (Vacuum Wars reports minutes per 1 % of battery, average 1.56) | about 156 min | about 75 min | ≥ 45 min | ≥ 90 min | fan power measured |
| 11 | Obstacle avoidance: cords, shoes, fabric, toys, simulated pet waste, plus a mixed course; out of 24 | 16 (24). By sensor: single-line laser 3.6, structured light 7.1, plus one camera 18.5 | sensors proposed, none fitted: an 8 × 8 zone distance sensor and a camera, three drop sensors, two bumper sensors | stops for anything 30 mm tall or more; never drives off a step | ≥ 12 of 24 on a home copy of the course | electronics and software |
| 12 | Threshold climbing: starts at 19 mm, adds 6 mm strips | about 20 mm traditional limit (57 mm with lifting wheels) | under 1 mm: fixed wheels, glides 0.3 mm and guard 1.2 mm off the floor | ≥ 10 mm | ≥ 19 mm: Vacuum Wars' first step | sprung wheels, sloped nose, casters in place of glides |
| 13 | Mopping: dried coffee and grape-juice stains; water left on a 4 × 4 ft area, by towel weight | about 1 g left (0…3 g) | gravity drip onto a dragged pad from a 179 ml tank; no valve, so it drips when parked | ≤ 3 g left, and no drip when parked | ≤ 1 g, and dried coffee gone in 4 passes | drip valve or wick, pad mount |
| 14 | Dust bin | 377 ml (under 300 ml is "small") | 84 ml gross; perhaps half of that usable, because the cyclone is squat | one full clean of the reference floor without emptying | 150 ml | measured dust load; layout |
| 15 | Height | 97 mm (79.5 mm shortest) | 75.5 mm | ≤ 80 mm | ≤ 76 mm | keep |
| 16 | Diameter (not a Vacuum Wars figure) | not published | 175 mm | ≤ 180 mm: still prints on a 180 mm bed | 175 mm | climbing layout |
| 17 | Noise at 1 m, max power (not tested by Vacuum Wars) | not published | unknown; a drone motor and a printed fan will not be quiet | measure it | ≤ 65 dBA | fan bench test |
| 18 | Strip left uncleaned along a wall (no numeric Vacuum Wars test) | not published | 33.5 mm on the right, 51.5 mm on the left (the roll is off-centre to make room for its motor) | ≤ 35 mm on the right | ≤ 10 mm | side brush; wall-following on the right |

Not targets: Vacuum Wars' averages for bin size and area per charge. A 175 mm robot with
three 18650 cells cannot reach them and the reference motorhome does not need them.

## Fan against air path

Every figure here is an estimate from the model, by the method of the design reviews
(`REVIEW.md`); the reviewer puts the flow at ±30 %.

| | Iteration before 0.1 | Minivac 0.1 |
|---|---|---|
| Loss of the whole path at 5 L/s | 1.6…2.6 kPa | 0.9…1.7 kPa, central 1.27 |
| Fan speed for 5 L/s | about 19,600 rpm | about 15,200 rpm (12,000…19,400) |
| Power into the air at 5 L/s | about 21 W | about 12.8 W (7.7…21.4) |
| Flow at 15,000 rpm | about 3.8 L/s | 3.9…6.3 L/s, central 4.9 |

Most of the gain came from two places: the exhaust port (144 mm² to 278 mm²) and the roll,
which used to fill its chamber. At 0.1 the cyclone is the largest single loss (about
520 Pa), and the loss at the roll is the least certain term. None of this is measured: the
fan bench is the first thing to build.

## Roadmap

| Stage | What | Criteria it serves | State |
|---|---|---|---|
| 1 | First prints and fit: base, roll, guard, cup and one wheel against real motors, inserts and cells | all | not started |
| 2 | Suction bench rig: fan, cyclone, cup and collector; measure suction, airflow, power and noise | 1, 2, 6, 10, 17 | not started. If it misses the Must figures, the fan changes before anything else |
| 3 | Brush roll trials: rice, oats, cereal, kibble, hair, a carpet tile; fin thickness and how hard the fins press | 3, 4, 5, 7 | roll, guard and mouth are drawn; untested |
| 4 | Electronics: bench build from ready-made boards, then one board for the front bay | 8…11 | architecture proposed in `ELECTRONICS.md` |
| 5 | Sensing and safety: bumper springs and hall sensors, drop sensors, distance sensor, camera, gyro | 8, 11 | openings and board bosses exist; no parts mounted |
| 6 | Navigation software: lanes, map, obstacle classes | 8, 11 | not started |
| 7 | Climbing: sprung wheel arms, sloped nose, casters | 12 | not started; will cost height or diameter |
| 8 | Fine filtration: a pleated exhaust filter | (air quality) | not started. The filter frame in 0.1 carries only a coarse mesh that protects the fan |
| 9 | Crevices and edges: a flexible strip behind the roll, a side brush | 6, 18 | not started |
| 10 | Mop: drip valve or wick, pad mount, fill cap | 13 | tank shell only |
| 11 | A bigger or better-shielded bin, if the trials show 84 ml is too small | 14 | a baffle disc is in 0.1; untested |

## What the electronics need from the body

The main board's design (`pcb/board/SPEC.md`) has run ahead of the body in these places.
They are the work list for the next mechanical revision, which will get its own review.

| Need | Today | To do |
|---|---|---|
| Forward distance sensor: a carrier board upright behind the front wall, on the centre line, tilted down a little | a 10 × 6 mm window 20 mm right of centre, no mount | move and size the window for a 45° field tilted down; a mount for the carrier; keep the camera beside it |
| Floor optical-flow sensor: 15…35 mm above the floor, looking straight down, away from the brush's debris | nothing | a window in the base and a mount; find a place that stays clean |
| Three drop sensors on carrier boards | three 5 mm windows in the raised nose floor, inside the debris mouth, no mounts | mounts; decide whether the windows can stay where dust is thrown, or move |
| Bumper hall switches and magnets, and springs to return the bumper | nothing | pockets for two switches by the band, two magnets on the band, return springs |
| Camera board: its own small board at the front window, about 30 × 26 mm and 15 mm tall with the camera fitted, on a 5-wire lead; its USB socket should stay reachable for programming | a 9 mm window, no mount | a place and mount for it behind the window, and a place for the light |
| Pack board: its own small board at the cells, about 46 × 24 mm, with the pack fuse; wires from each cell tab to it, and an XT30 lead to the main board | cell trays with wire notches | a place and mount for it, routes for the tab wires and the lead |
| Main board widened past the two lid bosses to the shell (about 49 cm²) | four bosses under the centre section | check nothing on the deck stands in the wings; add a boss under each wing; the board has holes round the two lid bosses |
| USB-C receptacle on the board's edge | the charge-jack hole is at 35° right of straight ahead, 8.2 mm across; as the board is laid out the receptacle's face is 2.6 mm inside the shell's outer surface | open the hole to a slot that takes a USB-C plug's overmould (measure the cable to be used), and either thin the wall there or accept the recess if the plug still seats |
| Pack lead to the XT30 on the main board | the two rear board bosses stand where the connector would meet the rear edge, so it sits 12 mm inboard and the lead leaves over the rear edge, about 5 mm from the fan scroll | move or drop a boss so the connector can reach the edge, or give the lead a channel past the scroll |
| Fan power lead from the side-entry header on the board's rear edge | the fan scroll is 2.2 mm behind that edge, so the plug points along the edge and its lead crosses two other connectors | a route and a clip for the lead; decide it together with the speed controller's place |
| Leads up through the deck to the board | the two deck wire slots lie under the board, which now has a cut-out over each (6.6 × 14.6 mm) | check the slots and cut-outs line up on the printed parts; move the slots clear of the board if the cut-outs cost too much board area |
| Height for the board's parts | 12.3 mm of room above the board, 6.0 mm below (the layout allows 11.8 mm and 3.5 mm) | keep these when the deck or top changes; check the connectors on the rear edge do not stand past it into the scroll |
| Supervisor programming once the board is in the robot | nothing | an access hole over the debug pads, or reach to the two serial pads |
| Forward sensor's lead under 8 cm (its carrier maker's limit) | not considered | keep the main board's connector close to it |
| Duct barometer on a lead | nothing | a port into the duct before the fan and a mount |
| Fan speed controller, off the main board | nothing | a place for it near the fan, with its lead to the board |
| Thermistor on the middle cell, on a 2-wire lead to the main board | nothing | a route for the lead |
| A button on the shell, in parallel with the board's | nothing | a button and its lead |

## Serviceability as it stands

Looked at on 2026-12-03, from the design, not from a built robot. It has not had a review
of its own.

| Job | How you get there | State |
|---|---|---|
| Empty the dust cup, clean the filter | the cup pulls down off two magnets; the filter frame comes out with it | no tools |
| Fill or remove the tank | two magnets and two dowels | no tools; no fill cap yet |
| Clear hair from the brush roll | four screws underneath, then the roll tilts out | needs a screwdriver for the most frequent job; a tool-free latch is wanted |
| Change the roll's motor | after the guard, it unsnaps from its pocket | fine |
| Change a wheel or tyre | pull it off its shaft | fine |
| Change a drive motor | lid (8 screws), top (4), motor cap (2) | 14 screws deep, with the cells, fan and board on the parts lifted off |
| Change the bumper | only with the top off (12 screws) | deep |
| Reach the cells or the boards | lid (8 screws); every lead is on a connector, the pack on a plug | the lid carries the fan motor: whether its wires can be unplugged is not settled |
| Replace a fuse | under the lid. The three 5 A fuses on the main board are small surface-mount fuses soldered to the board (since 2026-12-05; they sat in holders before); the pack fuse is a 15 A mini automotive blade fuse in a holder | a main-board fuse is changed with a soldering iron or hot air; the pack fuse needs no tools beyond insulated pliers and is one any car parts shop sells |
| Update the supervisor | needs an access hole over the programming pads | not in the body yet |
| Seals | foam strips on surfaces that part whenever the top or lid comes off | life over repeated openings not assessed |

## Home test kit

Kitchen scale reading 0.01 g; play sand; a medium-pile carpet tile; ground coffee; a board
with 1/8 in and 1/4 in deep grooves; hair cut to 2.5 in and 7 in; a U-tube water manometer
(1 kPa is 102 mm of water); a vane anemometer; 6 mm plywood strips and a 19 mm board; paper
towels; a 4 × 4 ft square marked with tape; a phone sound meter; rice, oats, cat litter,
cereal and kibble.

## Open questions

- Which floors does the vehicle have: carpet anywhere, or vinyl throughout?
- How high are the steps the robot must cross (slide-out floor lips, door sills, rugs)?
- Pets on board? That decides how much weight criteria 4 and 5 carry.

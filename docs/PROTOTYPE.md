# Minivac: prototype plan

The design is on paper and will change a lot once parts are in hand. This plan gets real
parts built in the order that settles the biggest unknowns first, and holds the custom
circuit boards back until a bench build has fixed their pinouts and the sensors' places.

Each step has a test that decides whether to go on or go back.

| Step | Build | Buy for it | Test | Go on when |
|---|---|---|---|---|
| 0. Fits | The five fit-test pieces of `prototype-fit-tests.md` (graded holes for inserts, magnets, glides and dowel pins; graded shaft bores; the roll's driven end; the roll motor's pocket with its snap fingers; one drive motor's cradle), plus one glide, the roll hub and a motor cap as drawn | inserts, screws, magnets, dowel pins, the steel rod, one N20 motor | does each fit hold, without splitting the print | every fit is right, or its one number in `cad/layout.py` is corrected |
| 1. Suction rig | Base, top, lid, impeller, cup, centre tube, filter frame, baffle, guard. The lid's motor mount and the impeller's hub are redrawn for the fan motor actually bought before they are printed. No electronics: the fan runs from a hobby speed controller and a servo tester | fan motor, speed controller, servo tester. Owned, not bought: bench supply, oscilloscope for the speed, anemometer; a U-tube of hose and water reads the suction | suction at the mouth, airflow at the exhaust, current, speed, noise, at several speeds | it reaches the Must figures of `ROADMAP.md` (0.6 kPa, 8 CFM) at a power that still gives 45 minutes. If not, the fan and air path change before anything else is built |
| 2. Rolling chassis | Wheels, motors, roll, bumper, tank added. Supervisor on a Nucleo board with the same microcontroller as the main board, three motor-driver carriers, a pack monitor breakout | the three motors with encoders, the Nucleo, driver carriers, monitor breakout | drives straight lanes on the gyro and encoders; roll trials with rice, oats, cereal, hair | it covers a marked floor in lanes and picks up the test debris |
| 3. Sensing | Forward sensor, three drop sensors, floor flow sensor, bumper switches, all on their carrier boards, taped or bracketed in place | the sensor carriers, hall switches, magnets | drop sensors on dark carpet and shiny floor; forward sensor in sunlight and against chair legs; flow sensor against wheel slip on a rug | each sensor does its job from a place the body can give it. Those places then go into the body |
| 4. Power | The pack with its protector and fuse. No small board carries the charger chip, so the first charges are done from a bench supply set to 12.6 V and 1 A; the charger is first tried on the main board | cells, the pack board (the first custom board: small, cheap, and the one that matters for safety), a 15 A mini blade fuse | charge and discharge; trip the protector on purpose and see it restart on the charger; pack temperature | the pack behaves as `pcb/board/SPEC.md` says |
| 5. Body revision | The body redrawn round what steps 1 to 4 showed: sensor mounts and windows, board places, a tool-free roll latch | | fit check with the real boards | |
| 6. Custom boards | Main and camera boards laid out from the bench build's final wiring | boards and their parts | bring-up on the bench, then in the robot | |

Notes:

- Step 1 needs no firmware and no custom electronics, and it tests the least certain
  number in the whole design (the fan is about 80 % of the power).
- The Nucleo board carries the same microcontroller as the main board, wired as near as
  it allows to the pin table in `pcb/board/supervisor.ato`, so the firmware written for
  the bench carries over.
- Firmware does not exist yet. Step 2 is where it starts: motor drive, encoders, gyro,
  the fan's throttle.
- The reviews' lists of things to check on real parts (`REVIEW.md`, `REVIEW-power.md`,
  `REVIEW-control.md`) are the test lists for steps 0, 3 and 4.
- What to buy, with part numbers, sources and prices seen, is in `prototype-shopping.md`.
  It also lists where real products differ from what the design assumed. The ones that
  change a drawing or a board:
  - no fan motor on sale has the mounting pattern the lid was drawn with, so the lid has
    been redrawn for the 16 x 16 mm pattern of the motor chosen for the first test (EMAX
    ECO II 2207 1900 KV, in stock in the USA). The speed constant wanted may be nearer
    2,300 rpm/V than 1,800 if the fan is to hold its speed on a nearly empty pack; the
    bench supply, run from 12.6 V down to 9 V, shows which;
  - the inserts found want a 4.0 mm hole, where the design has 4.2 mm;
  - the drive motors with encoders carry a plug at the back, and their lead matches the
    main board's connector except that the two encoder channels are swapped (firmware);
  - cells of 3.0 Ah or more are not sold with tabs welded on. The builder has a spot
    welder, so bare 3.5 Ah cells are welded with pure nickel strip.
- Prices seen on 2026-12-03 come to about $620 for all five steps without TI's charger
  evaluation module ($820 with it). Prices that could not be read are not in that figure.
  The owned instruments are not in it: bench supplies, oscilloscopes, anemometer, spot
  welder, hot-air station, crimp tools and connectors.

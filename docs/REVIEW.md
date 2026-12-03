# Minivac 0.1: design review summary

Minivac 0.1 is a design on paper. Before release it went through four rounds of desk
review, each followed by a revision. Every review was done by an AI reviewer measuring the
CAD model with scripts; nobody has printed or handled a part. This page says what the
reviews found, what was done about each finding, and what is still open.

## The rounds

| Round | Report | What it looked at | What it found |
|---|---|---|---|
| 1 | `review-printability.md`, `review-assembly.md`, `review-airpath.md` | the iteration before 0.1, through three lenses | no third support under the robot, a filter frame that nothing held, a bumper with 0.4 mm of travel, a brush roll that could not be taken out, an air path needing about 2 kPa |
| 2 | `review-recheck.md` | the first revision | 8 of 29 findings fixed, 17 partly; two new blockers: the roll's blades reached below the floor and lifted the drive wheels, and nothing over 4 mm could pass the roll |
| 3 | `review-final.md` | the second revision | the round 2 findings fixed; one new blocker that every earlier round had missed: nothing could press the bumper, because the rims above and below it stood at the same radius as its face. Also a roll whose driven end was not centred |
| 4 | `review-final-addendum.md` | the third revision, which is the release | those fixed; no blocker; two limits left, listed under "Open" below |

The reports are kept as written. Each describes the model as it stood when it was
measured, so numbers in the earlier ones no longer match the release.

Two lessons from the rounds, for anyone reviewing a design this way:

- A clean clash table proved little. The bumper that could not be pressed and the roll end
  that was not centred both passed it. They were found by moving parts and by bringing a
  wall up to the robot.
- Each revision brought new faults of its own (a cut that opened the roll chamber, a ramp
  built with a step), so each one needed its own check.

## Fixed in the CAD, and measured as fixed

| Finding | What was done | Measured at release |
|---|---|---|
| Nothing could press the bumper | Ahead of the wheel boxes the base ends 4 mm inside the bumper's face and the top 2.5 mm inside it | A flat wall from any direction up to 60° off straight ahead touches only the bumper and carries it through its whole 2.4 mm stroke |
| Bumper could be pulled off; then sagged 3.5 mm | Hooks through keyholes; the band rests on the flat undersides of its two necks; three lips under the deck stop it lifting | Forward 0.3 mm, back 2.4, sideways 0.4, up 2.0, down 0.2 |
| No third support; a full tank dragged on the floor | A glide under the nose and one under the tank | Stands on its wheels and the rear glide at 0.2° nose-up with any amount of water |
| Roll's blade tips below the floor lifted the drive wheels | Tips exactly at floor level; glides 0.3 mm off the floor | No resting pose lifts the wheels, even with rigid fins |
| Nothing over 4 mm could pass the roll | Slim core on a steel rod, axis 3 mm higher, four fins | 10.0 mm ball passes under the core in a pocket between two fins. No margin beyond that |
| Roll filled its chamber, with the outlet at one end | Chamber open upward into a collector along the whole roll; 2.5 mm past the fin tips at the front and roof | 83 % of the air enters by the mouth (62 % before); loss at the roll about 160 Pa (430 before) |
| Exhaust port of 144 mm² cost half the fan's pressure | A widening exit channel and a larger port | 278 mm² |
| Fan blades met the air at 35…45° | Blades redrawn | 4…15° over 10,000…20,000 rpm |
| Roll could not be taken out | Guard off (four screws), swing the free end down, pull the roll off a hexagonal hub | A rigid roll binds 0.5 mm in its socket on the way out; the roll is TPU. It cannot leave the hub while the guard is on |
| Roll's driven end was not centred | Hexagonal hub in a closed hexagonal socket | 0.2 mm of play |
| Roll motor fell out when the guard came off | Two snap fingers in its pocket catch the gearbox | Held on both barbs with the guard off; finger strain about 0.8 % |
| Drive motors could slide inward onto their encoders | Two lugs in each cradle behind the gearbox | Stops after 0.1 mm |
| Filter frame not held, open at the bottom | Stands on the cup floor, stopped by tabs in the centre tube, closed by a cone and post | 0.5 mm of play; no path round it but a 13 mm² gap at its top ring |
| Baffle could slide down its post | A sleeve under it stands on the cup floor | Drops 0.3 mm |
| Thin plastic round the inserts (0.5…1.0 mm) | Larger bosses | At least 1.95 mm everywhere |
| Dust cup held by a printed snap bead | A flat flange and two magnets | Seat 1.7 mm wide, 0.9 at its narrowest |
| Bridges nothing supported: the ring over the cyclone inlet, the roll chamber's roof, the filter frame's base, the tank roof | Ring cut away over the inlet; 45° roof; hollow cone; ribs in the tank | No unsupported span over 20 mm; the tank roof spans 12.8 mm |
| A sealed void under the duct floor | A 6 mm vent through the base floor | The base is one shell |
| Wheels, roll hub and glides drawn as loose fits | Press fits | 0.05 mm on the radius |
| A keyhole cut that opened the roll chamber; a guard ramp built with a step | Rebuilt | No opening; ramp 1.38 mm from the fin tips along its whole length |

## Open: needs a test, or belongs to a later stage

| Limit | Why it is open | Where it is planned |
|---|---|---|
| The bumper senses only what stands between 14 and 50 mm off the floor, within 60° of straight ahead. A door sill, rug edge or cable meets the nose 4 mm behind the band; the robot cannot climb more than about 1 mm, so it stops with no bump signal. An overhang above 50 mm meets the top | A lower bumper would close the debris mouth | Wheel-stall detection from the encoders and gyro (roadmap 5, 6); climbing (roadmap 7) |
| Suction is an estimate: 5 L/s needs about 15,200 rpm and 12.8 W into the air; at 15,000 rpm the flow is 3.9…6.3 L/s. The reviewer puts the flow at ±30 % | No fan has been built | Fan bench (roadmap 2) |
| The cyclone is squat and its inlet jet passes 0.6 mm from the centre tube; how well it separates is unknown | Needs dust | Bench and floor trials (roadmap 2, 3, 11) |
| Seals are 1 mm foam strips on 1.2 mm walls, and one foam ring is all that stands between the dirty duct and the fan's eye. The cup seals on bare plastic | Needs parts | First prints (roadmap 1) |
| The filter is a coarse mesh that protects the fan; its frame is too small for fine media | Not designed | Fine filter (roadmap 8) |
| How hard the fins press on the floor. Estimated stiffness 8 N/mm each, so with the tank off a fin carries about 75 g before the front glide touches | Depends on the TPU and the print | Roll trials (roadmap 3); fin thickness is one number |
| No flexible strip behind the roll; no guards against hair at the roll's ends | Not designed | Roadmap 9 |
| Bumper has no return springs or switches, and debris can lodge in the 2.4 mm gap behind the band | Not designed | Roadmap 5 |
| Camera, distance sensors and drop sensors have windows but no mounts | Parts not chosen | Roadmap 4, 5 |
| The fan's blades run 1.0 mm above the deck, a figure set by an assumed motor height | Needs the motor in hand | Fan bench (roadmap 2) |
| Dry, the centre of mass is 1.5 mm behind the axle, so the robot rocks onto its nose when braking harder than 0.35 m/s² | Follows from the layout | Software speed ramps; casters (roadmap 7) |
| Every press fit, insert, magnet and snap is untested | Nothing is printed | First prints (roadmap 1) |

## Accepted as they are

- Four slivers 0.9 mm thick and about 7 mm long, where the recess for the centre tube's
  flange notches a wall.
- The lid's countersinks leave 0.7 mm of plastic under the screw heads. The fan motor
  takes M3 × 5 screws, not the M3 × 8 used everywhere else.
- The passage into the centre tube past the filter frame's cone is 478 mm² (10.5 m/s at
  5 L/s).
- The roll and the bumper stand tall on a small footprint and need a brim. The bumper's
  necks bridge 3…8 mm, the filter frame's cone rim bridges ten 9 mm gaps, and the nose
  floor bridges bays up to 19.6 mm wide.
- Several clearances are tenths of a millimetre: the top's deck edge is 0.1 mm beyond the
  end of the bumper's stroke, and the guard boss is 1.0 mm from a snap finger that bends
  0.6 mm.
- The cyclone and the fan turn in opposite senses.

## Numbers at release

| | |
|---|---|
| Printed plastic | 405 cm³ in 21 pieces |
| Mass, estimated | 765 g dry, 944 g with a full tank (179 ml measured in the model) |
| Centre of mass from the axle | 1.5 mm behind dry, 12.4 mm behind full, 4.7 mm ahead with the tank off |
| Air path loss at 5 L/s, estimated | 0.9…1.7 kPa, central 1.27 kPa |
| Fan speed and air power for 5 L/s, estimated | 15,200 rpm (12,000…19,400), 12.8 W (7.7…21.4) |
| Deliberate overlaps in the assembly | 8, all press or stretch fits; no other contact |

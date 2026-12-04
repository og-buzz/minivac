"""Minivac 0.1 layout: every dimension the printed parts share.

Millimetres, degrees. Frame (assembly = world): X forward, Y left, Z up, floor at Z = 0,
origin on the robot's centre line. Angles are measured about Z from +X towards +Y.

Level 1 (Z 6..52): a debris mouth under the nose leads to the brush roll, which lies
across the front with its motor in line at the +Y end; the roll's chamber is open upwards
into a collector that feeds the cyclone chamber behind it, whose dust cup pulls out
downwards; wheels and N20 gearmotors at the sides; horseshoe water tank at the rear.
Level 2 (Z 52..75.5): suction fan directly above the cyclone; three 18650 cells in trays
round the fan (left, right, rear); electronics bay in front of the fan.

Every part generator in cad/parts/ imports this module and builds its body where it sits
in the robot. Run `python3 cad/layout.py` to print the derived numbers and run the checks.
"""
from math import acos, asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

VERSION = "0.1"

# ---------------------------------------------------------------- envelope
R_OUT = 87.5            # outer radius at the drive deck: D = 175
WALL = 1.6              # outer walls
THIN = 1.2              # inner walls and ribs
R_IN = R_OUT - WALL     # 85.9
R_UP = 85.0             # outer radius of the Top and Lid (bumper stands 2.5 proud)
R_UP_IN = R_UP - WALL   # 83.4

Z_GND = 6.0             # underside of base floor = ground clearance
Z_F = 7.6               # top of base floor
Z_DECK = 52.0           # top of base walls = underside of the Top's deck plate
T_DECK = 1.6
Z_INLET = Z_DECK + T_DECK   # 53.6 top of deck plate = floor of the fan scroll
Z_FANTOP = 73.5         # top of the Top's walls = underside of lid = fan motor base face
T_LID = 2.0
Z_TOP = Z_FANTOP + T_LID    # 75.5 overall height
SEAL = 0.5              # air-path walls stop this far short of the part above them;
Z_SEAL1 = Z_DECK - SEAL     # 51.5   a 1 mm foam strip on the wall top fills the gap
Z_SEAL2 = Z_FANTOP - SEAL   # 73.0

# ---------------------------------------------------------------- fasteners
# Every printed joint: M3 x 8 countersunk screw (ISO 10642) into an M3 heat-set insert.
SCREW_D = 3.4           # clearance hole
CS_D = 6.0              # countersink diameter, 90 degrees
INSERT_D = 4.2          # hole for a heat-set insert of 4.6..5.0 outside diameter, 4 long
INSERT_DEPTH = 8.0      # the insert sits in the top 4; the rest clears the screw tip
INSERT_BOSS_D = 8.4     # smallest boss round an insert

# ---------------------------------------------------------------- drive
# N20 micro metal gearmotor: 10 x 12 section, 24 long (9 gearbox + 15 motor), 3 mm D shaft
# 9..10 long. Axis along Y through (0, ., AXLE_Z), shaft pointing outward, the 12 mm
# dimension vertical. It lies in a printed cradle and a printed cap clamps it.
# Behind the motor there is room for an encoder up to 9 long.
WHEEL_D = 50.0
WHEEL_CORE_D = 47.0     # printed rim
TYRE_ID = 46.4          # TPU tyre, stretched on: 0.3 radial grip
WHEEL_W = 8.0
WHEEL_HUB_R, WHEEL_HUB_T = 4.0, 0.2    # small boss on the inner face: 0.3 off the front plate
AXLE_Z = WHEEL_D / 2    # 25
N20_W = 10.0            # across the flats
N20_H = 12.0
N20_GEAR = 9.0          # gearbox length
N20_LEN = 24.0          # gearbox + motor can
N20_TAIL = 9.0          # encoder board and magnet behind the can (allowance)
N20_TAIL_X = 7.0        # half width of that allowance
N20_TAIL_Z = 8.0        # half height of that allowance
SHAFT_D = 3.0
SHAFT_FLAT = 1.0        # the flat is this far from the shaft axis (2.5 across)
SHAFT_LEN = 10.0        # longest common shaft; some are 9
BORE_D, BORE_FLAT = 2.9, 0.95   # D bore for that shaft in a printed wheel or hub: a press fit
COR_Y0 = 39.1           # inner face of the corridor walls (corridor is 78.2 wide)
COR_Y1 = COR_Y0 + THIN  # 40.3
WHEEL_Y1 = 83.2
WHEEL_Y0 = WHEEL_Y1 - WHEEL_W   # 75.2
BR_Y1 = WHEEL_Y0 - 0.5  # 74.7 front plate, outer (wheel side) face
BR_Y0 = BR_Y1 - THIN    # 73.5 front plate, inner face = gearbox face
BR_Z1 = 40.0            # front plate top
M_Y1 = BR_Y0            # 73.5 gearbox face
M_YG = M_Y1 - N20_GEAR  # 64.5 back of the gearbox
M_Y0 = M_Y1 - N20_LEN   # 49.5 back of the motor can
M_YT = M_Y0 - N20_TAIL  # 40.5 end of the encoder allowance
SHAFT_Y1 = M_Y1 + SHAFT_LEN   # 83.5 shaft tip
SHAFT_SLOT_W = 5.0      # U slot in the front plate for the shaft
CRADLE_X = N20_W / 2 + 0.15   # 5.15 inner faces of the cradle walls
CRADLE_XO = CRADLE_X + WALL   # 6.75 outer faces
CRADLE_Z0 = AXLE_Z - N20_H / 2          # 19 pedestal top = underside of the motor
CAP_Z0 = AXLE_Z + N20_H / 2             # 31 top of the motor = underside of the cap
CRADLE_Z1 = CAP_Z0 - 0.25               # 30.75 wall and boss tops: the cap bends 0.25 to clamp
CAP_BOSS_X0, CAP_BOSS_X1 = CRADLE_XO, CRADLE_XO + 8.0     # 6.75 .. 14.75, mirrored in X
CAP_BOSS_Y0, CAP_BOSS_Y1 = BR_Y0 - 8.0, BR_Y0             # 65.5 .. 73.5 (runs into the front plate)
CAP_SCREW = ((CAP_BOSS_X0 + CAP_BOSS_X1) / 2, (CAP_BOSS_Y0 + CAP_BOSS_Y1) / 2)   # (10.75, 69.5)
CAP_X = 15.0            # cap half length
CAP_Y0, CAP_Y1 = M_YG, BR_Y0 - 0.2      # 64.5 .. 73.3
CAP_T = 3.0
LUG_X0 = 4.0            # two stop lugs in the bottom corners of the cradle channel, behind the
LUG_Z1 = CRADLE_Z0 + 1.4    # 20.4  gearbox: |X| 4.0..5.15, Z 19..20.4. The round motor can
LUG_Y0, LUG_Y1 = M_YG - 4.0, M_YG - 0.1    # 60.5 .. 64.4  clears them; the gearbox's square
                        # corners cannot pass, so the motor cannot slide inward
BOX_X = 26.0            # wheel/motor box: inner faces of its end walls at x = +-26
BOX_T = THIN            # end walls 26.0 .. 27.2
BOSS_X0, BOSS_X1 = 18.5, 26.0     # insert bosses in the four wheel-box corners
BOSS_Y0, BOSS_Y1 = 46.6, 55.4     # mirrored in X and Y
BOSS = (22.5, 51.0)               # insert centre

# ---------------------------------------------------------------- brush roll
# The roll lies along Y across the front, just ahead of the wheel boxes, and turns so that
# its underside moves rearward (the same sense as the wheels when driving forward): seen
# from its -Y end looking along +Y, with X to the right and Z up, it turns clockwise.
# It is a slim TPU core on a steel rod with thin flat fins. Each fin leaves the core at a
# tangent and trails the rotation, so the floor's push on its tip bends it instead of
# loading it end-on like a column.
# An N20 gearmotor in line with it at the +Y end drives it through a hexagonal hub in a
# hexagonal socket in the roll's end, which also centres that end; the rod's -Y end runs in
# a slot that is open downwards. With the guard off, the roll's -Y end swings down (about
# 14 degrees) and the roll pulls off the hub, at any angle of the roll.
ROLL_R = 14.0           # fin tip radius
ROLL_Z = 14.0           # axis height = tip radius: the tips just reach the floor line
ROLL_CORE_R = 4.0       # slim core: 10 mm of free height under it
ROLL_HUB_R = 8.0        # the +Y end is thicker, to take the drive socket
ROLL_Y0, ROLL_Y1 = -55.0, 36.0    # 91 long
ROLL_HUB_Y0 = 26.5      # hub end Y 26.5..36; a 45 degree flare joins it to the core (Y 22.5..26.5)
ROLL_FINS = 4           # four: a pocket between two fins carries a 10 mm sphere under the core
ROLL_FIN_T = 1.0        # the tuning knob for how hard the fins press: thinner is softer
ROLL_FIN_RB = 3.2       # a fin's centre line is tangent to this circle (inside the core)
ROLL_FIN_A0 = -17.8     # angle of fin 0's tangent point, from +X towards +Z, as modelled
ROLL_FIN_Y0, ROLL_FIN_Y1 = -55.0, 36.0    # the whole length: the roll prints standing on its -Y end
ROLL_SOCKET_AF = 10.0   # hexagonal socket in the +Y end, across flats (corners on +-X as modelled),
ROLL_SOCKET_Y0 = 30.4   # 5.6 deep, with a 1 mm lead-in chamfer at its mouth
ROLL_SHAFT_HOLE_D = 4.0     # beyond the socket, a hole for the motor shaft's tip,
ROLL_SHAFT_HOLE_Y0 = 27.5   # down to here
ROLL_ROD_D = 3.0        # steel rod through the core, 87 long: 81 in the roll, 6 showing
ROLL_ROD_Y0, ROLL_ROD_Y1 = -61.0, 26.0
ROLL_ROD_BORE = 2.9     # the TPU grips the rod
CH_R = 15.5             # clearance radius about the roll axis at the rear wall (1.5 to the tips)
CH_RF = 16.5            # and at the front wall and the roof (2.5 to the tips)
CH_XR = BOX_X           # 26.0 chamber rear outer face (in line with the wheel-box front walls)
CH_X0 = CH_XR + THIN    # 27.2 chamber inner rear face
ROLL_X = CH_X0 + CH_R   # 42.7 roll axis
CH_X1 = ROLL_X + CH_RF  # 59.2 chamber inner front face
CH_XF = CH_X1 + THIN    # 60.4 chamber front outer face
CH_Y1 = ROLL_Y1 + 1.0   # 37.0 inner face of the +Y end wall
CH_Y1O = CH_Y1 + WALL   # 38.6 its outer face = gearbox face of the roll motor
CH_Y0 = ROLL_Y0 - 1.0   # -56.0 inner face of the -Y end wall
CH_Y0O = CH_Y0 - WALL   # -57.6 its outer face
CH_BLOCK_Y0 = -66.0     # a solid block carries on from the -Y end wall to here (trimmed by the
CH_BLOCK_Z1 = ROLL_Z + 8.0   # 22.0  front wall), up to this height: it holds the rod's slot
# The chamber and the collector over it are one constant section along Y (chamber_inner()):
# vertical front wall, then a roof rising rearward at 45 degrees, tangent to the CH_RF
# circle, to a vertical wall above the roll axis. Nothing in it needs a bridge.
CH_ZA = ROLL_Z + CH_RF * (sqrt(2) - 1)   # 20.83 top of the vertical front wall (inner)
CH_ZB = ROLL_Z + CH_RF * sqrt(2)         # 37.33 the roof meets the collector's front wall here (inner)
COL_X1 = ROLL_X                          # 42.7 inner face of the collector's front wall
ROD_SLOT_Y0 = -61.5     # rod slot in the -Y end block: |X - ROLL_X| <= 1.65, Y -61.5..-56
RM_X0, RM_X1 = ROLL_X - 6.1, ROLL_X + 6.1    # 36.6 .. 48.8 roll motor pocket (12 mm side across)
RM_Y1 = 65.0            # end of the pocket
RM_Z0 = ROLL_Z - 5.0    # 9.0 underside of the roll motor (10 mm side vertical: Z 9..19)
RM_Z1 = ROLL_Z + 5.1    # 19.1 pocket roof
RM_SLOT = 2.5           # half width of the shaft slot in the +Y end wall
# Two snap fingers, one in each side wall of the pocket, hold the roll motor up by the
# square corners of its gearbox when the guard is off. Each is a strip of the wall freed
# by a slit at each end and a relief slot through the floor outside it.
SNAP_Y0, SNAP_Y1 = CH_Y1O + 2.0, CH_Y1O + 8.0    # 40.6 .. 46.6 finger
SNAP_SLIT = 0.8         # slit width; slits Y 39.8..40.6 and 46.6..47.4, and the floor relief
SNAP_Z1 = RM_Z1         # 19.1 the slits end at the pocket roof: the finger hangs from it
SNAP_BARB = 0.6         # barb height on the finger's inner face
SNAP_BARB_Z = (Z_GND, 7.6, 8.2, 8.8)   # barb profile: 0 at Z 6, full at 7.6..8.2, 0 again at 8.8
HUB_AF = 9.6            # hub: a hexagon 9.6 across flats (corners on +-X as modelled),
HUB_Y0, HUB_Y1 = 30.6, 36.1
HUB_COLLAR_D = 14.0
HUB_COLLAR_Y1 = 36.8    # collar Y 36.1..36.8, the roll's thrust face

# Debris mouth: the floor ahead of the roll is raised so that debris up to about 10 mm
# passes under the nose to the roll. Thin fins hold the raised floor up and guide debris.
MOUTH_Z1 = 12.0         # underside of the raised nose floor, and top of the opening in
NOSE_Z1 = MOUTH_Z1 + WALL   # 13.6     the chamber's front wall
FIN_Y = (-37.8, -18.9, -0.1, 18.8)     # four fins between the side walls at Y -56 and 37
MOUTH_X0 = CH_X1        # 59.2 fins and the opening start here

# Guard: a C-shaped plate under the floor (rear rail and two end pads; nothing ahead of
# the roll). It carries the rod's end and backs up the roll motor.
GUARD_Z0, GUARD_Z1 = 1.2, 6.0
GUARD_X0 = 25.9
# Rear rail section in (X, Z): a ramp behind the roll, 1.4 clear of the fin tips.
GUARD_RAIL = [(GUARD_X0, GUARD_Z0), (33.0, GUARD_Z0), (33.0, 2.0), (30.9, 4.0), (29.4, GUARD_Z1),
              (GUARD_X0, GUARD_Z1)]
GUARD_PAD_X1_N = 50.0   # the -Y pad reaches to here,
GUARD_PAD_X1_P = 59.7   # the +Y pad to here
GUARD_Y0, GUARD_Y1 = -65.5, 67.5
GUARD_R = 82.5          # the guard is trimmed to this radius
GUARD_SCREWS = [(22.5, 51.0), (22.5, -51.0), (33.0, -61.5), (55.2, 46.5)]
GUARD_BOSS = (55.2, 46.5)   # the one guard screw that needs its own boss on the floor
GUARD_CRADLE_X = 5.0    # pad under the roll motor: |X - ROLL_X| <= 5,
GUARD_CRADLE_Y0, GUARD_CRADLE_Y1 = 39.0, 62.0
GUARD_CRADLE_Z1 = RM_Z0 - 0.1   # 8.9
GUARD_STOP_Y0, GUARD_STOP_Y1 = 62.8, 64.8   # stop wall behind the roll motor
GUARD_STOP_Z1 = ROLL_Z + 2.0    # 16.0
GUARD_POST_Z1 = ROLL_Z - ROLL_ROD_D / 2 - 0.3   # 12.2 top of the post under the rod's end

# Glides: the robot stands on its two wheels and rocks onto a front or a rear glide.
GLIDE_D = 10.0
GLIDE_STEM_D, GLIDE_HOLE_D = 5.1, 5.0   # a press fit
GLIDE_STEM = 5.0        # stem length; holes are 5.5 deep
GLIDE_Z0 = 0.3          # underside of both glides: the fin tips then stay within 0.2 of the floor
GLIDE_F = (72.0, FIN_Y[2])   # front glide, on the centre fin, in a pillar dia 9
GLIDE_R = (-79.0, 0.0)       # rear glide, under the tank
GLIDE_PILLAR_D = 9.0
GLIDE_PILLAR_Z1 = 19.6

# ---------------------------------------------------------------- cyclone (axis = fan axis)
CYC_R = 37.8            # chamber radius (inner face of the fixed ring)
CYC_RO = 39.4           # ring outer radius (runs 0.3 into the walls it touches)
CYC_C = (CH_XR + 0.3 - CYC_RO, 0.0)    # (-13.1, 0)
RING_Z1 = 50.0          # ring top = seat of the vortex tube's flange
CYC_IN_Y0, CYC_IN_Y1 = -37.8, -22.8   # tangential inlet, 15 wide, flow towards -X
CYC_IN_Z0, CYC_IN_Z1 = 26.0, RING_Z1  # inlet height 24, open to the flange above
CYC_IN_X1 = CYC_C[0] + 33.0     # the inlet cut through the ring spans X axis .. here
DUCT_IN_X0 = CYC_C[0] + sqrt(CYC_RO ** 2 - CYC_IN_Y1 ** 2) - 0.3   # inner duct wall starts in the ring
DUCT_FLOOR_Z0, DUCT_FLOOR_Z1 = 24.7, 25.9      # floor of the duct between ring and chamber
VENT, VENT_D = (19.0, -30.0), 6.0   # hole through the base floor into the space under the duct
                                    # floor, so that space is not a sealed void
CUP_RO, CUP_RI = 37.6, 36.4
CUP_Z0, CUP_Z1 = 2.8, 26.0
CUP_FLOOR = 1.2
CUP_FLANGE_R = 39.5     # sealing flange under the floor, Z 2.8..6,
CUP_FLANGE_X1 = 25.6    # cut flat here to clear the guard
CUP_EAR_X = 6.0         # two ears, within this of the axis in X,
CUP_EAR_Y = 49.0        # out to |Y| = 49: finger grips and magnet seats
CUP_MAG_Y = 44.5        # magnets at (axis X, +-44.5)
MAG_D, MAG_DEPTH = 6.2, 2.2     # pocket for a 6 x 2 disc magnet
CUP_MAG_BOSS_D, CUP_MAG_BOSS_Z1 = 10.0, 10.8
VT_RI, VT_RO = 21.0, 22.2       # vortex tube (centre outlet)
VT_Z0 = 20.0                    # it reaches 6 below the inlet
VT_FLANGE_R = 39.2              # the flange drops into a recess of radius CYC_RO and is clamped by the deck
VT_FLANGE_Z0, VT_FLANGE_Z1 = RING_Z1, Z_SEAL1   # 50.0 .. 51.5 (foam ring on top)
VT_RIB_R0, VT_RIB_R1 = 36.4, 37.6       # three locating ribs under the flange, inside the ring
VT_RIB_Z0 = RING_Z1 - 1.2
VT_RIB_A, VT_RIB_SPAN = (0.0, 120.0, 200.0), 20.0
VT_TAB_R0, VT_TAB_W = 19.4, 8.0         # three stop tabs for the filter frame at the tube's top
VT_TAB_A = (60.0, 180.0, 300.0)
FC_R_IN, FC_R_RIB, FC_R_TOP = 14.0, 17.0, 20.9      # filter frame
FC_TOP_Z0, FC_TOP_Z1 = 48.6, 49.8
FC_RIBS, FC_RIB_W = 10, 1.6
FC_BASE_Z1 = 27.2                       # the ribs stand on the rim of a hollow 45 degree cone
FC_CONE_R1, FC_CONE_Z1 = 4.5, 14.7      # that closes the frame's bottom: outside r 17 at Z 27.2
FC_CONE_T = 3.0                         # down to r 4.5 at Z 14.7; inside 3.0 smaller in radius
FC_POST_R = 4.0
FC_POST_Z0 = CUP_Z0 + CUP_FLOOR + 0.3   # 4.3: the post stands on the cup floor
BAFFLE_R, BAFFLE_HOLE_R = 24.0, 4.1
BAFFLE_Z0, BAFFLE_Z1 = FC_CONE_Z1 - 1.6, FC_CONE_Z1    # 13.1 .. 14.7
BAFFLE_SLEEVE_R = 5.6   # a sleeve under the disc, round the post, stands on the cup floor and holds the disc up

# ---------------------------------------------------------------- front
# The bumper's face (R_OUT) has to stand proud of everything rigid by more than its stroke,
# or a wall touches the body at the same time and the bumper never moves. So ahead of
# BUMP_ZONE_X the Base ends at R_FR_OUT (4 inside the face) and the Top's deck plate at
# R_UP (2.5 inside). The band cannot rest on a rim then: it rests on the flat undersides of
# its two necks, on the bottoms of the keyholes they pass through.
R_FR_OUT = R_OUT - 4.0  # 83.5 recessed front wall behind the bumper (outer)
R_FR_IN = R_FR_OUT - WALL   # 81.9
BUMP_ZONE_X = BOX_X + BOX_T     # 27.2 the front faces of the wheel boxes
BUMP_X0 = 30.4          # bumper band covers x >= this (3.2 of travel before the wheel boxes)
BUMP_STROKE = R_IN - R_FR_OUT   # 2.4: the band's inside face meets the front wall
BUMP_Z0, BUMP_Z1 = NOSE_Z1 + 0.2, 50.0      # 13.8 .. 50
BUMP_TAB_Y = 49.3       # two hooked tabs, at Y = +-49.3, pointing along -X
BUMP_NECK_W = 6.0       # neck |Y| 46.3..52.3
BUMP_NECK_Z0, BUMP_NECK_Z1 = 23.0, 31.0
BUMP_HOOK = 8.0         # the hook reaches this far from the neck towards the centre line
BUMP_HOOK_DROP = 2.0    # its sloped underside starts this far below the neck, so the tip is 2 thick
BUMP_HEAD_T = 2.4
BUMP_HEAD_X1 = sqrt(R_FR_IN ** 2 - BUMP_TAB_Y ** 2) - 0.3   # 65.1: 0.3 inside the front wall
BUMP_HEAD_X0 = BUMP_HEAD_X1 - BUMP_HEAD_T                   # 62.7
BUMP_HEAD_Y0 = BUMP_TAB_Y - BUMP_NECK_W / 2 - BUMP_HOOK     # 38.3 tip of the hook
BUMP_HEAD_Y1 = BUMP_TAB_Y + BUMP_NECK_W / 2                 # 52.3
BUMP_SLOT_Y0 = BUMP_TAB_Y - BUMP_NECK_W / 2 - 0.4           # 45.9 keyhole slot, narrow part: |Y| 45.9..52.7
BUMP_SLOT_Y1 = BUMP_HEAD_Y1 + 0.4                           # 52.7
BUMP_SLOT_YW = BUMP_HEAD_Y0 - 0.4                           # 37.9 wide part: |Y| 37.9..52.7
BUMP_SLOT_Z0 = BUMP_NECK_Z0 - 0.2    # 22.8 keyhole bottoms: the necks rest here
BUMP_SLOT_Z1, BUMP_SLOT_Z2 = 32.2, 44.0     # narrow part up to Z1, wide part Z1..Z2
BUMP_SLOT_X0 = 61.5     # the keyhole cuts start here: behind the front wall, ahead of the chamber
BUMP_HOOK_R1 = R_FR_IN - 0.3     # 81.6 the hook follows the inside of the front wall,
BUMP_HOOK_R0 = BUMP_HOOK_R1 - BUMP_HEAD_T   # 79.2  0.3 off it
BUMP_NECK_X1 = 73.0              # the neck runs into the band (trimmed at R_OUT)
# A leg under each neck's inner end, behind the front wall, Z BUMP_Z0..BUMP_NECK_Z0: it is
# there for printing (the neck bridges from the band to it). Plan outline as (X, |Y|).
BUMP_LEG = [(63.2, 46.3), (64.8, 46.3), (64.8, 49.3), (63.2, 51.3)]
# Three lips on the inside of the band's top edge reach in under the deck plate, through
# notches in the top of the front wall: they stop the bumper being lifted off.
BUMP_LIP_A = (0.0, 48.0, -48.0)     # at these angles about the origin
BUMP_LIP_R0 = R_IN - 2.0            # 83.9 inner radius
BUMP_LIP_W = 8.0                    # width along the arc
BUMP_LIP_Z0, BUMP_LIP_Z1 = 46.0, 48.0    # 45 degree underside Z0..Z1, then flat to BUMP_Z1
NOTCH_W = 14.0                      # notches in the front wall, width along the arc,
NOTCH_Z0 = 45.0                     # from here to the wall's top
CLIFF_R, CLIFF_A, CLIFF_D = 72.0, 27.0, 5.0    # drop-sensor windows at +-CLIFF_A, plus one at
CLIFF_C = (76.0, 9.0)
WIRE_X0, WIRE_X1 = 55.0, 61.0           # wire slots through the deck, mirrored in Y:
WIRE_Y0, WIRE_Y1 = 22.0, 36.0           # X 55..61, |Y| 22..36

# ---------------------------------------------------------------- tank / mop module (horseshoe)
BULK_X1 = CYC_C[0] - CYC_RO + 0.3   # -52.2 bulkhead behind the cyclone (the ring runs 0.3 into it)
BULK_X0 = BULK_X1 - THIN        # -53.4
TANK_X1 = -(BOX_X + BOX_T) - 0.4   # -27.6 front faces of its two horns
TANK_NOTCH_X = BULK_X0 - 0.4       # -53.8 the corridor block it wraps round ends here
TANK_NOTCH_Y = COR_Y1 + 0.4        # 40.7
TANK_Z0, TANK_Z1 = 4.0, 51.5
PIN_Y, PIN_Z = BOSS[1], 30.0   # dowel dia 4 holes in the wheel-box rear walls, mirrored in Y
DOWEL_HOLE_D, DOWEL_HOLE_DEPTH = 4.2, 6.0   # hole for a 4 x 12 dowel pin, the same in the Base and the Tank
MAG_Y, MAG_Z = BOSS[1], 20.0   # magnet pockets, mirrored in Y
TANK_OUTLET = (-78.0, 7.0)     # two outlet holes dia 1.5, mirrored in Y

# ---------------------------------------------------------------- fan (level 2)
FAN_C = CYC_C
EYE_D = 42.0
IMP_R = 32.0
IMP_BLADE_R0 = 17.0
IMP_CUP_R0, IMP_CUP_R1 = 14.5, 15.7
IMP_Z_END0, IMP_Z_END1 = 51.0, 54.0    # cup end plate (clamped on the M5 stub)
IMP_Z_BL0, IMP_Z_BL1 = 54.6, 62.4      # blades: 1.0 above the deck
IMP_Z_BP0, IMP_Z_BP1 = 62.4, 63.9      # back plate
N_BLADES = 9
IMP_BLADE_T = 1.2
IMP_BETA1, IMP_BETA2 = 22.0, 42.0      # blade angle from the tangent, at the inner and outer radius
SCROLL_R0, SCROLL_R1 = 35.2, 45.2      # inner (air) face radius grows over 360 deg, CCW;
                                       # the 1.2 wall inside the tongue then clears the rotor by 2.0
SCROLL_A0 = 90.0                       # tongue angle about FAN_C; the exit runs towards -X
EXIT_DIV_X = -35.5                     # behind cell A's tray the exit channel's outer wall
EXIT_SLOPE = 0.145                     # swings outward at this slope, as a diffuser
# Motor for the first build: EMAX ECO II 2207. Sellers state: 27.5 mm diameter, 33.2 mm or 32.6 mm
# long including the shaft, M5 propeller shaft, 12N14P, about 31 to 33.5 g. Still assumptions, to be
# measured on the real motor before the lid and impeller are printed: the bell diameter, the distance
# from the mounting face to the propeller seat (the design allows 19.5 mm), the length of the M5 stub
# (the design uses 8 mm) and the depth of the M3 threads in the base (an M3 x 5 screw through the
# 2 mm lid enters 3 mm; a screw that goes deeper can reach the windings).
FANMOTOR_BELL_R = 13.95
FANMOTOR_BELL_Z0, FANMOTOR_BELL_Z1 = 54.0, 69.5
FANMOTOR_STUB_Z0 = 46.0                # M5 stub trimmed to 8 mm
FANMOTOR_M3_X, FANMOTOR_M3_Y = 16.0, 16.0   # opposite M3 holes apart on X and Y (EMAX ECO II 2207, from sellers' text: check with calipers)
LID_BOSS_D = INSERT_BOSS_D
LID_BOSS_EDGE = [(50.0, 50.0), (50.0, -50.0), (-50.0, 55.0), (-50.0, -55.0)]
LID_BOSS_A = (45.0, 140.0, 225.0, 315.0)   # four more against the scroll wall, to stiffen the
                                           # lid that carries the fan motor
PCB_BOSS = [(40.0, 32.0), (40.0, -32.0), (72.0, 22.0), (72.0, -22.0)]
PCB_BOSS_Z1 = Z_INLET + 6.0            # 59.6
DECK_PAD_D, DECK_PAD_T = 9.6, 1.0      # pads on the deck under the four base screws
MOTOR_SLOT_X = 7.0                     # deck slots for the drive motor wires: |X| <= 7,
MOTOR_SLOT_Y0, MOTOR_SLOT_Y1 = 48.3, 53.7   # |Y| 48.3..53.7
JACK_A = 325.0

# ---------------------------------------------------------------- battery (3 x 18650 on the deck, round the fan)
CELL_D = 18.5
CELL_L = 68.0           # with welded tabs
CELL_Z = Z_INLET + 0.3 + CELL_D / 2     # 63.15 axis height of all three
CELL_A_Y = 65.25        # cell A: axis along X at Y = +65.25, X -34..34; cell B is its mirror
CELL_AB_X = CELL_L / 2  # 34
CELL_C_X = -63.75       # cell C: axis along Y at X = -63.75,
CELL_C_Y0, CELL_C_Y1 = -35.5, 32.5      # from Y -35.5 to 32.5 (clear of the exit channel)
TRAY_GAP = 0.3          # tray inner faces stand this far off the cell ends, 0.1 off its sides
TRAY_Z1 = 63.0          # tray walls reach half way up the cell


def pol(r, a_deg, c=(0.0, 0.0)):
    """Point at radius r, angle a_deg about centre c."""
    a = radians(a_deg)
    return (c[0] + r * cos(a), c[1] + r * sin(a))


def chord_y(r, x):
    """Half chord of a circle of radius r at offset x."""
    return sqrt(r * r - x * x)


def scroll_r(phi_deg):
    """Scroll inner-face radius, phi measured CCW from the tongue (0..360)."""
    return SCROLL_R0 + (SCROLL_R1 - SCROLL_R0) * phi_deg / 360.0


def scroll_pts(n=72, offset=0.0):
    """Points of the scroll (inner face + offset) from the tongue, CCW, n+1 points."""
    return [pol(scroll_r(360.0 * i / n) + offset, SCROLL_A0 + 360.0 * i / n, FAN_C)
            for i in range(n + 1)]


def scroll_out(a_deg):
    """Outer radius of the scroll wall in direction a_deg about FAN_C."""
    return scroll_r((a_deg - SCROLL_A0) % 360.0) + THIN


def exit_outer_y(x):
    """Air-side Y of the exit channel's outer wall at X (the inner wall's air side is SCROLL_R0)."""
    return SCROLL_R1 + (EXIT_SLOPE * (EXIT_DIV_X - x) if x < EXIT_DIV_X else 0.0)


def lid_bosses():
    """All eight lid boss centres: four near the edge, four against the scroll wall."""
    return LID_BOSS_EDGE + [pol(scroll_out(a) + 3.8, a, FAN_C) for a in LID_BOSS_A]


def impeller_blade(n=24):
    """Blade centre line as (r, angle_deg) pairs from IMP_BLADE_R0 to IMP_R. The angle
    falls as r grows (the rotor turns counter-clockwise seen from above, so tips trail).
    The blade angle from the tangent rises linearly with r from IMP_BETA1 to IMP_BETA2."""
    pts, th, dr = [(IMP_BLADE_R0, 0.0)], 0.0, (IMP_R - IMP_BLADE_R0) / n
    for i in range(1, n + 1):
        rm = IMP_BLADE_R0 + (i - 0.5) * dr
        beta = radians(IMP_BETA1 + (IMP_BETA2 - IMP_BETA1) * (rm - IMP_BLADE_R0) / (IMP_R - IMP_BLADE_R0))
        th -= degrees(dr / (rm * tan(beta)))
        pts.append((IMP_BLADE_R0 + i * dr, th))
    return pts


def seg_area(r, d):
    """Area of the circular segment beyond a chord at distance d from the centre."""
    return r * r * acos(d / r) - d * sqrt(r * r - d * d)


def chamber_inner(z0=Z_GND - 1.0):
    """Air space of the roll chamber and collector, section in (X, Z); constant along Y from
    CH_Y0 to CH_Y1. z0 is its bottom edge: below the floor, so the cut opens the floor."""
    return [(CH_X0, z0), (CH_X1, z0), (CH_X1, CH_ZA), (COL_X1, CH_ZB), (COL_X1, Z_SEAL1 + 1.0),
            (CH_X0, Z_SEAL1 + 1.0)]


def chamber_outer():
    """Outside of the chamber and collector walls, section in (X, Z): chamber_inner() grown by
    THIN, standing on the floor and ending at Z_SEAL1."""
    k = THIN * (sqrt(2) - 1)
    return [(CH_XR, Z_F), (CH_XF, Z_F), (CH_XF, CH_ZA + k), (COL_X1 + THIN, CH_ZB + k),
            (COL_X1 + THIN, Z_SEAL1), (CH_XR, Z_SEAL1)]


def roll_fin(k, r1=None):
    """Centre line of fin k in (X, Z): from its tangent point on the ROLL_FIN_RB circle out
    to radius r1 (default: 0.6 past the tip circle, to be trimmed at ROLL_R). The fin runs
    from the tangent point towards increasing angle, so its tip trails the rotation.
    Returns ((x0, z0), (x1, z1))."""
    r1 = ROLL_R + 0.6 if r1 is None else r1
    b = radians(ROLL_FIN_A0 + 360.0 * k / ROLL_FINS)
    t = sqrt(r1 ** 2 - ROLL_FIN_RB ** 2)
    x0, z0 = ROLL_X + ROLL_FIN_RB * cos(b), ROLL_Z + ROLL_FIN_RB * sin(b)
    return (x0, z0), (x0 - t * sin(b), z0 + t * cos(b))


def roll_fin_poly(k):
    """Section of fin k in (X, Z): its centre line given ROLL_FIN_T of thickness (4 corners)."""
    (x0, z0), (x1, z1) = roll_fin(k)
    d = hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / d * ROLL_FIN_T / 2, (x1 - x0) / d * ROLL_FIN_T / 2
    return [(x0 + nx, z0 + nz), (x1 + nx, z1 + nz), (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)]


def snap_barb(side):
    """Barb on a snap finger's inner face, section in (X, Z). side -1: the wall at RM_X0;
    +1: the wall at RM_X1."""
    x = RM_X0 if side < 0 else RM_X1
    z = SNAP_BARB_Z
    return [(x, z[0]), (x - side * SNAP_BARB, z[1]), (x - side * SNAP_BARB, z[2]), (x, z[3])]


def bumper_leg(side):
    """Plan outline (X, Y) of the leg under the neck on side +1 (+Y) or -1 (-Y)."""
    return [(x, side * y) for x, y in BUMP_LEG]


def arc_span(width, r, a_deg):
    """(angle0, angle1) in degrees of an arc `width` long at radius r, centred on a_deg."""
    h = degrees(width / 2 / r)
    return a_deg - h, a_deg + h


def tray_rects():
    """Inner rectangles (x0, x1, y0, y1) of the three cell trays: A, B, C."""
    s = CELL_D / 2 + 0.1
    a = (-CELL_AB_X - TRAY_GAP, CELL_AB_X + TRAY_GAP, CELL_A_Y - s, CELL_A_Y + s)
    b = (a[0], a[1], -a[3], -a[2])
    c = (CELL_C_X - s, CELL_C_X + s, CELL_C_Y0 - TRAY_GAP, CELL_C_Y1 + TRAY_GAP)
    return [a, b, c]


def tank_ribs():
    """Full-height ribs in the tank, as (y, x_front, x_rear) for y >= 0; each one with
    y > 0 is mirrored. 1.2 thick, centred on y. They keep the roof's spans under 13 mm
    and stop 4 short of the rear wall so water passes round them."""
    rear = lambda y: -(chord_y(R_IN, y) - 4.0)
    return [(0.0, -60.0, rear(0.0)), (14.0, -60.0, rear(14.0)), (28.0, -60.0, rear(28.0)),
            (40.0, -60.0, rear(40.0)), (51.0, -35.2, rear(51.0)), (61.0, -33.0, rear(61.0)),
            (71.0, -33.0, rear(71.0))]


if __name__ == "__main__":
    ok = True

    def check(name, cond, detail=""):
        global ok
        ok = ok and cond
        print(("ok   " if cond else "FAIL ") + name + ("  " + detail if detail else ""))

    print(f"Minivac {VERSION}: D = {2*R_OUT:.0f} mm, H = {Z_TOP:.1f} mm, cyclone axis at X = {CYC_C[0]:.1f},"
          f" roll axis at X = {ROLL_X:.1f}")
    # drive
    corner = hypot(WHEEL_Y1, WHEEL_D / 2)
    check("wheel corner inside envelope", corner < R_OUT - 0.5, f"{corner:.2f} < {R_OUT}")
    check("wheel top under deck", WHEEL_D < Z_DECK - 1.5)
    check("ring meets corridor walls", COR_Y0 < CYC_RO < COR_Y1)
    check("cup passes between corridor walls", CUP_RO < COR_Y0)
    check("encoder allowance clear of the corridor wall", M_YT > COR_Y1, f"{M_YT - COR_Y1:.2f}")
    check("encoder allowance clear of corner bosses", N20_TAIL_X < BOSS_X0 - 2.0)
    check("cap clear of corner bosses", CAP_X < BOSS_X0 - 2.0)
    check("cap under the front plate top", CAP_Z0 + CAP_T + 3.0 < BR_Z1)
    check("insert walls in cap bosses", (CAP_BOSS_X1 - CAP_BOSS_X0 - INSERT_D) / 2 >= 1.8)
    check("insert walls in corner bosses", BOSS[0] - INSERT_D / 2 - BOSS_X0 >= 1.8
          and (BOSS_Y1 - BOSS_Y0 - INSERT_D) / 2 >= 1.8)
    check("wheel grips at least 6.5 of a 9 mm shaft", M_Y1 + 9.0 - WHEEL_Y0 >= 6.5,
          f"{M_Y1 + 9.0 - WHEEL_Y0:.1f}")
    check("shaft tip inside envelope", SHAFT_Y1 < R_OUT - 2.0)
    can = AXLE_Z - sqrt((N20_H / 2) ** 2 - LUG_X0 ** 2)     # underside of the round can at the lug's edge
    check("stop lugs clear of the motor can", can - LUG_Z1 >= 0.1, f"{can - LUG_Z1:.2f}")
    check("stop lugs catch the gearbox corners", N20_W / 2 - LUG_X0 >= 1.0 and M_YG - LUG_Y1 <= 0.15)
    check("wheel hub boss off the front plate", 0.25 <= WHEEL_Y0 - WHEEL_HUB_T - BR_Y1 <= 0.35)
    # brush roll
    for nm, pts in (("front wall", [(CH_X1, ROLL_Z)]), ("roof", [(CH_X1, CH_ZA), (COL_X1, CH_ZB)])):
        if len(pts) == 1:
            d = pts[0][0] - ROLL_X
        else:
            (xa, za), (xb, zb) = pts
            d = abs((xb - xa) * (za - ROLL_Z) - (xa - ROLL_X) * (zb - za)) / hypot(xb - xa, zb - za)
        check(f"chamber {nm} clears the fin tips by 2.5", d - ROLL_R >= 2.5 - 1e-9, f"{d - ROLL_R:.2f}")
    check("rear wall clears the fin tips by 1.5", ROLL_X - CH_X0 - ROLL_R >= 1.5 - 1e-9)
    check("roof is at 45 degrees", abs((CH_ZB - CH_ZA) - (CH_X1 - COL_X1)) < 1e-9)
    c1 = hypot(CH_X1, CH_Y0)
    check("chamber -Y front corner inside the front wall", c1 < R_FR_IN - 0.3, f"{c1:.2f} < {R_FR_IN}")
    c2 = hypot(COL_X1 + THIN, CH_Y0O)
    check("collector -Y corner inside the front wall", c2 < R_FR_IN - 2.0, f"{c2:.2f}")
    c3 = hypot(RM_X1, RM_Y1)
    check("roll motor pocket inside the front wall", c3 < R_FR_IN, f"{c3:.2f} < {R_FR_IN}")
    check("roll motor and tail fit the pocket", CH_Y1O + N20_LEN + 2.0 <= RM_Y1, f"{CH_Y1O + N20_LEN + 2.0}")
    check("roll motor pocket ahead of the wheel box", RM_X0 - THIN > BOX_X + BOX_T)
    check("roll motor clears the floor's underside", RM_Z0 > Z_GND + 2.0)
    check("snap fingers lie on the gearbox", SNAP_Y1 <= CH_Y1O + N20_GEAR - 0.5 and SNAP_Y0 - SNAP_SLIT > CH_Y1O)
    check("snap barbs sit under the gearbox", 0.1 <= RM_Z0 - SNAP_BARB_Z[3] <= 0.3)
    check("room for a snap finger to spring out", RM_X0 - THIN - SNAP_SLIT > BOX_X + BOX_T + 2.0
          and GUARD_BOSS[0] - INSERT_BOSS_D / 2 - (RM_X1 + THIN) >= SNAP_SLIT + 0.2 - 1e-9)
    strain = 1.5 * THIN * (SNAP_BARB - 0.1) / (SNAP_Z1 - SNAP_BARB_Z[2]) ** 2
    check("snap finger strain under 1 %", strain < 0.010, f"{strain * 100:.2f} %")
    check("guard cradle passes between the barbs", GUARD_CRADLE_X + 0.4 <= N20_H / 2 + 0.1 - SNAP_BARB)
    check("shaft hole clears the shaft tip", ROLL_SHAFT_HOLE_Y0 < CH_Y1O - SHAFT_LEN - 0.5)
    check("rod ends short of the shaft hole", ROLL_ROD_Y1 <= ROLL_SHAFT_HOLE_Y0 - 1.5 and ROLL_ROD_Y1 < ROLL_HUB_Y0)
    check("socket wall at least 2.0 at the corners", ROLL_HUB_R - ROLL_SOCKET_AF / sqrt(3) >= 2.0 - 1e-9,
          f"{ROLL_HUB_R - ROLL_SOCKET_AF / sqrt(3):.2f}")
    check("hub 0.2 loose in the socket", abs(ROLL_SOCKET_AF - HUB_AF - 0.4) < 1e-9 and HUB_Y0 - ROLL_SOCKET_Y0 >= 0.2)
    check("hub sits wholly on a 9 mm shaft", HUB_Y0 >= CH_Y1O - 9.0)
    check("collar is the roll's thrust face", 0.05 <= HUB_Y1 - ROLL_Y1 <= 0.15 and 0.1 <= CH_Y1 - HUB_COLLAR_Y1 <= 0.3)
    check("collar covers the shaft slot and stays inside the hub end", RM_SLOT < HUB_COLLAR_D / 2 <= ROLL_HUB_R)
    # Removal, as measured on the model (docs/review-final-addendum.md): guard off, push the roll
    # 0.6 towards its free end, swing that end down about 14 degrees (about 22 mm), pull it off the
    # hexagon. A rigid roll would bind 0.5 mm in the socket on the way; the TPU gives.
    print(f"     hub engagement {HUB_Y1 - ROLL_SOCKET_Y0:.1f} mm; the roll comes out by swinging its free end"
          f" down about 14 degrees and pulling it off the hexagon")
    check("rod slot ends inside the end block", ROD_SLOT_Y0 > CH_BLOCK_Y0 + 2.0 and ROLL_ROD_Y0 > ROD_SLOT_Y0)
    check("fin tips at the floor line, not below it", abs(ROLL_Z - ROLL_R) < 1e-9)
    # the lowest point the tips can reach, against the planes the robot can rest on
    for nm, g in (("rear", GLIDE_R), ("front", GLIDE_F)):
        plane = GLIDE_Z0 * ROLL_X / g[0]        # floor height at the roll, in the robot's frame
        check(f"fin tips within 0.2 of the floor when resting on the {nm} glide", abs(plane) <= 0.2,
              f"tips {-plane:+.2f} mm from the floor")
    check("free height under the core at least 10", ROLL_Z - ROLL_CORE_R >= 10.0)
    check("fins fuse into the core", ROLL_FIN_RB + ROLL_FIN_T / 2 <= ROLL_CORE_R - 0.2)
    # largest circle between two fins (lines x = RB + T/2 and z = -(RB - T/2), four fins) and the floor
    lo, hi = 0.0, ROLL_R
    for _ in range(60):
        rho = (lo + hi) / 2
        fits = hypot(ROLL_FIN_RB + ROLL_FIN_T / 2 + rho, rho - ROLL_FIN_RB + ROLL_FIN_T / 2) + rho <= ROLL_Z
        lo, hi = (rho, hi) if fits else (lo, rho)
    rho = min(lo, (ROLL_Z - ROLL_CORE_R) / 2)
    check("four fins (the pocket estimate assumes it)", ROLL_FINS == 4)
    print(f"     largest rigid sphere a pocket between two fins carries under the core: {2 * rho:.1f} mm")
    lean = degrees(asin(ROLL_FIN_RB / ROLL_R))
    free = sqrt(ROLL_R ** 2 - ROLL_FIN_RB ** 2) - sqrt(ROLL_CORE_R ** 2 - ROLL_FIN_RB ** 2)
    print(f"     fins lean {lean:.0f} degrees back at the tip, {free:.1f} free length")
    check("mouth lies below the roll axis", MOUTH_Z1 <= ROLL_Z)
    check("fins clear of the roll", MOUTH_X0 - (ROLL_X + ROLL_R) >= 1.0)
    lanes = sorted([CH_Y0] + list(FIN_Y) + [CH_Y1])
    widths = [b - a - THIN for a, b in zip(lanes, lanes[1:])]
    widths[0] += THIN / 2
    widths[-1] += THIN / 2
    check("debris lanes at least 14 wide, roof bridges under 19", 14.0 <= min(widths) and max(widths) <= 19.0,
          f"{min(widths):.1f} .. {max(widths):.1f}")
    check("glide pillar leaves 12 in the lanes beside it", min(widths) - (GLIDE_D / 2 - THIN / 2) >= 12.0,
          f"{min(widths) - (GLIDE_D / 2 - THIN / 2):.1f}")
    rail = GUARD_RAIL
    pts = rail + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(rail, rail[1:])]
    rail_gap = min(hypot(ROLL_X - x, ROLL_Z - z) for x, z in pts) - ROLL_R
    check("guard rail clear of the fin tips", rail_gap >= 1.2, f"{rail_gap:.2f}")
    check("guard rail closes the floor behind the roll", rail[4][0] > CH_X0 + 1.0)
    check("guard pads inside the trim radius", hypot(GUARD_PAD_X1_N, GUARD_Y0) < GUARD_R)
    check("post under the rod", 0.2 <= ROLL_Z - ROLL_ROD_D / 2 - GUARD_POST_Z1 <= 0.4)
    for p in GUARD_SCREWS:
        check(f"guard screw {p} inside the guard", hypot(*p) + 4.0 < GUARD_R)
    gb = GUARD_BOSS
    check("guard boss inside front wall", hypot(*gb) + INSERT_BOSS_D / 2 < R_FR_IN)
    check("guard boss outside the mouth", gb[1] - INSERT_BOSS_D / 2 > CH_Y1 + THIN)
    check("guard boss clear of the roll motor pocket", gb[0] - INSERT_BOSS_D / 2 > RM_X1 + THIN)
    check("guard screw in the end block clear of the rod slot and the chamber",
          33.0 + INSERT_D / 2 + 2.0 < ROLL_X - 1.65 and -61.5 + INSERT_D / 2 + 2.0 < CH_Y0)
    cl = pol(CLIFF_R, CLIFF_A)
    for nm, p in (("left", cl), ("right", (cl[0], -cl[1])), ("centre", CLIFF_C)):
        check(f"drop window {nm} inside front wall", hypot(*p) + CLIFF_D / 2 < R_FR_IN)
        check(f"drop window {nm} ahead of the chamber", p[0] - CLIFF_D / 2 > CH_XF + 1.0)
        check(f"drop window {nm} clear of fins", all(abs(p[1] - f) > CLIFF_D / 2 + THIN / 2 + 1.0 for f in FIN_Y))
        check(f"drop window {nm} clear of the glide pillar",
              hypot(p[0] - GLIDE_F[0], p[1] - GLIDE_F[1]) > CLIFF_D / 2 + GLIDE_PILLAR_D / 2 + 1.0)
    check("front glide inside front wall", hypot(*GLIDE_F) + GLIDE_PILLAR_D / 2 < R_FR_IN)
    win = (MOUTH_Z1 - 0.0) * (CH_Y1 - CH_Y0 - len(FIN_Y) * THIN)
    print(f"roll: {ROLL_Y1 - ROLL_Y0:.0f} mm long, mouth {win:.0f} mm2 -> {5000/win:.1f} m/s at 5 L/s;"
          f" gaps past the fin tips {(CH_RF - ROLL_R) * (ROLL_FIN_Y1 - ROLL_FIN_Y0):.0f} mm2 (front, roof),"
          f" slot under the guard rail {GUARD_Z0 * (CH_Y1 - CH_Y0):.0f} mm2")
    # cyclone
    check("ring runs into the chamber rear wall", 0.0 < CYC_C[0] + CYC_RO - CH_XR < THIN)
    check("ring runs into the bulkhead", 0.0 < BULK_X1 - (CYC_C[0] - CYC_RO) < THIN)
    check("inlet duct clear of the encoder allowance", -CYC_IN_Y0 + WALL <= M_YT - 1.0,
          f"{M_YT - (-CYC_IN_Y0 + WALL):.2f}")
    ab = (CYC_IN_Y1 - CYC_IN_Y0) * (CYC_IN_Z1 - CYC_IN_Z0)
    dp = 0.6 * (5e-3) ** 2 * 16 / (ab * 1e-6 * (2 * VT_RI * 1e-3) ** 2)
    print(f"cyclone: chamber dia {2*CYC_R:.1f}, inlet {ab:.0f} mm2 ({5000/ab:.1f} m/s),"
          f" outlet dia {2*VT_RI:.0f}, loss about {dp:.0f} Pa at 5 L/s")
    col = (COL_X1 - CH_X0) * (Z_SEAL1 - (ROLL_Z + ROLL_R))
    print(f"collector: {COL_X1 - CH_X0:.1f} wide all along, {col:.0f} mm2 above the roll"
          f" -> {5000 * 0.65 / col:.1f} m/s where the longer branch meets the duct")
    check("inlet fits the annulus", CYC_IN_Y1 - CYC_IN_Y0 <= CYC_R - VT_RO)
    check("vortex tube reaches 5 below the inlet", VT_Z0 <= CYC_IN_Z0 - 5.0)
    check("duct floor under the inlet", DUCT_FLOOR_Z1 <= CYC_IN_Z0)
    vr = hypot(VENT[0] - CYC_C[0], VENT[1] - CYC_C[1]) - VENT_D / 2
    check("vent lies under the duct, outside the ring and the cup's flange", vr > max(CYC_RO, CUP_FLANGE_R) + 1.0
          and VENT[0] + VENT_D / 2 < CH_XR - 2.0 and CYC_IN_Y0 + 1.0 < VENT[1] - VENT_D / 2
          and VENT[1] + VENT_D / 2 < CYC_IN_Y1 - 1.0, f"{vr - max(CYC_RO, CUP_FLANGE_R):.2f}")
    check("flange fits its recess", VT_FLANGE_R < CYC_RO and VT_RIB_R1 < CYC_R)
    check("locating ribs clear of the inlet", all(not (270.0 - 12 < a < 323.0 + 12) for a in VT_RIB_A))
    check("filter frame fits the tube", FC_R_TOP < VT_RI and FC_TOP_Z1 < VT_FLANGE_Z0)
    check("stop tabs catch the filter frame", VT_TAB_R0 < FC_R_TOP - 1.0)
    check("stop tabs clear of the fan's nose", VT_TAB_R0 > IMP_CUP_R1 + 2.0)
    check("fan nut inside the filter frame", 4.5 + 2.0 < FC_R_IN)
    check("baffle leaves 12 to the cup wall", CUP_RI - BAFFLE_R >= 12.0, f"{CUP_RI - BAFFLE_R:.1f}")
    check("baffle sits on the cone's step", FC_POST_R < BAFFLE_HOLE_R < FC_CONE_R1)
    check("cone is at 45 degrees", abs((FC_R_RIB - FC_CONE_R1) - (FC_BASE_Z1 - FC_CONE_Z1)) < 1e-9)
    check("cone wall at least 1.6 thick, hollow closed by the post", FC_CONE_T / sqrt(2) >= 1.6
          and FC_CONE_R1 - FC_CONE_T < FC_POST_R - 1.5)
    check("ribs stand on the cone's rim", FC_R_RIB - FC_CONE_T <= FC_R_IN)
    check("cup flange clear of the tank", CYC_C[0] - CUP_FLANGE_R > TANK_NOTCH_X + 0.5)
    check("cup flange clear of the guard", CUP_FLANGE_X1 < GUARD_X0 - 0.2)
    check("cup flange seals on at least 0.8", CUP_FLANGE_X1 - (CYC_C[0] + CYC_R) >= 0.8,
          f"{CUP_FLANGE_X1 - (CYC_C[0] + CYC_R):.2f}")
    check("cup ears clear of the tank", CYC_C[0] - CUP_EAR_X > TANK_X1 + 2.0)
    cup = pi * CUP_RI ** 2 * (CUP_Z1 - CUP_Z0 - CUP_FLOOR) / 1000
    rc = FC_R_RIB - (FC_BASE_Z1 - CUP_Z1)      # the cone's radius at the cup's rim
    cone = pi / 3 * (rc ** 2 + rc * FC_CONE_R1 + FC_CONE_R1 ** 2) * (CUP_Z1 - FC_CONE_Z1) / 1000
    print(f"dust cup about {cup - cone - 4:.0f} ml gross (the cone, post and baffle take about {cone + 4:.0f})")
    # front
    check("bumper hook lies behind the front wall", hypot(BUMP_HEAD_X1, BUMP_HEAD_Y0) < R_FR_IN - 3.0
          and BUMP_SLOT_Y0 - BUMP_HEAD_Y0 >= 5.0)
    check("bumper hook clear of the wire slots when pushed in", BUMP_HEAD_Y0 - WIRE_Y1 >= 2.0)
    check("bumper has travel before the wheel boxes", BUMP_X0 - (BOX_X + BOX_T) >= 3.0)
    check("bumper face proud of the Base and the Top by its stroke", R_OUT - R_FR_OUT > BUMP_STROKE
          and R_OUT - R_UP > BUMP_STROKE)
    check("band clears the nose floor", BUMP_Z0 - NOSE_Z1 >= 0.2 - 1e-9)
    check("necks rest 0.2 above the keyhole bottoms", abs(BUMP_NECK_Z0 - BUMP_SLOT_Z0 - 0.2) < 1e-9)
    check("keyhole cuts start behind the front wall and ahead of the chamber",
          CH_XF + 0.5 < BUMP_SLOT_X0 < sqrt(R_FR_IN ** 2 - BUMP_SLOT_Y1 ** 2) - 0.5)
    lo, hi = BUMP_SLOT_Z1 - BUMP_NECK_Z0, BUMP_SLOT_Z2 - BUMP_NECK_Z1
    check("bumper goes on when held 9.2 to 13 high", hi - lo >= 3.0, f"{lo:.1f} .. {hi:.1f}")
    for x, y in BUMP_LEG:
        check(f"bumper leg corner ({x}, {y}) behind the front wall, further off it than the hook",
              R_FR_IN - hypot(x, y) >= (R_FR_IN - BUMP_HOOK_R1) + 0.1, f"{R_FR_IN - hypot(x, y):.2f}")
        check(f"bumper leg corner ({x}, {y}) under the neck and inside the keyhole's narrow part",
              BUMP_SLOT_Y0 < y < BUMP_SLOT_Y1 and x >= BUMP_HEAD_X0)
    legx = min(x for x, _ in BUMP_LEG) - BUMP_STROKE
    check("pushed-in bumper leg clear of the chamber", legx - CH_XF >= 0.3, f"{legx - CH_XF:.2f}")
    check("pushed-in bumper leg clear of the guard boss", legx - (GUARD_BOSS[0] + INSERT_BOSS_D / 2) >= 0.5)
    check("bumper leg above the nose floor", BUMP_Z0 - NOSE_Z1 >= 0.2 - 1e-9)
    check("lips reach 1 under the deck plate", R_UP - BUMP_LIP_R0 >= 1.0)
    check("notch bottoms below the lips", NOTCH_Z0 <= BUMP_LIP_Z0 - 0.5 and NOTCH_Z0 > BUMP_SLOT_Z2)
    for a in BUMP_LIP_A:
        side = BUMP_STROKE * abs(sin(radians(a)))       # a lip's sideways travel in its notch
        check(f"lip at {a:.0f} deg has room in its notch", NOTCH_W / 2 >= BUMP_LIP_W / 2 + side + 0.9,
              f"{NOTCH_W / 2 - BUMP_LIP_W / 2 - side:.2f}")
        if a:
            a0, _ = arc_span(NOTCH_W, R_FR_IN, abs(a))
            check(f"notch at {a:.0f} deg clear of the keyhole", R_FR_IN * sin(radians(a0)) > BUMP_SLOT_Y1 + 2.0)
    nx = BUMP_HEAD_X0 - BUMP_STROKE      # neck's rear end with the bumper pushed right in
    roof_x = (ROLL_X + ROLL_Z + CH_RF * sqrt(2) + THIN * sqrt(2)) - BUMP_NECK_Z0
    check("pushed-in bumper neck clear of the chamber roof", (nx - roof_x) / sqrt(2) >= 0.5,
          f"{(nx - roof_x) / sqrt(2):.2f} square to the roof")
    check("bumper head cannot leave by the wide slot", BUMP_NECK_Z1 - 3.0 + 2.0 < BUMP_SLOT_Z1)
    # level 2
    worst = min(R_UP_IN - hypot(*p) for p in scroll_pts(360, THIN))
    check("scroll inside the Top's wall", worst > 2.0, f"min gap {worst:.2f}")
    trays = tray_rects()
    names = "ABC"
    for nm, (x0, x1, y0, y1) in zip(names, trays):
        far = max(hypot(x, y) for x in (x0, x1) for y in (y0, y1))
        check(f"cell {nm} tray inside the Top's wall", far < R_UP_IN - 0.5, f"{far:.2f} < {R_UP_IN}")
        gap = 1e9
        for i in range(0, 41):
            for j in range(0, 41):
                if 0 < i < 40 and 0 < j < 40:
                    continue
                x = x0 - THIN + (x1 - x0 + 2 * THIN) * i / 40
                y = y0 - THIN + (y1 - y0 + 2 * THIN) * j / 40
                a = degrees(atan2(y - FAN_C[1], x - FAN_C[0]))
                gap = min(gap, hypot(x - FAN_C[0], y - FAN_C[1]) - scroll_out(a))
        check(f"cell {nm} tray outside the scroll", gap > 0.3, f"{gap:.2f}")
    ch_in = SCROLL_R0 - THIN        # outer face of the exit channel's inner wall (Y)
    check("cell A tray clear of the exit channel", trays[0][2] - THIN > exit_outer_y(trays[0][0] - THIN) + THIN + 1.0)
    check("cell C tray clear of the exit channel", trays[2][3] + THIN <= ch_in + 1e-9)
    check("cells under the lid", CELL_Z + CELL_D / 2 < Z_FANTOP - 0.5)
    pr = DECK_PAD_D / 2
    for sx in (1, -1):
        for sy in (1, -1):
            p = (sx * BOSS[0], sy * BOSS[1])
            a = degrees(atan2(p[1] - FAN_C[1], p[0] - FAN_C[0]))
            gap = hypot(p[0] - FAN_C[0], p[1] - FAN_C[1]) - pr - scroll_out(a)
            check(f"base screw pad {p} clear of scroll", gap > 0.0, f"{gap:.2f}")
    check("base screw pads do not reach into the exit channel", BOSS[1] - pr > SCROLL_R1 + 0.5)
    check("base screw pads do not reach into the cell trays", BOSS[1] + pr <= trays[0][2])
    check("base screws lie ahead of the diffuser", -BOSS[0] - pr > EXIT_DIV_X)
    check("motor slots clear of exit channel and trays", MOTOR_SLOT_Y0 > SCROLL_R1 + THIN
          and MOTOR_SLOT_Y1 < trays[0][2] - THIN)
    check("motor slots clear of base screw pads", BOSS[0] - pr > MOTOR_SLOT_X + 2.0)
    br = LID_BOSS_D / 2
    obstacles = [(p, br, "lid boss") for p in lid_bosses()] + [(p, br, "board boss") for p in PCB_BOSS] + \
                [((sx * BOSS[0], sy * BOSS[1]), pr, "base screw pad") for sx in (1, -1) for sy in (1, -1)]
    for i, (p, r, nm) in enumerate(obstacles):
        if nm == "base screw pad":
            continue
        tag = f"{nm} ({p[0]:.1f}, {p[1]:.1f})"
        a = degrees(atan2(p[1] - FAN_C[1], p[0] - FAN_C[0]))
        d = hypot(p[0] - FAN_C[0], p[1] - FAN_C[1])
        check(f"{tag} hole outside the scroll's air", d - INSERT_D / 2 > scroll_out(a) + 0.4)
        check(f"{tag} inside the Top's wall", hypot(*p) + r < R_UP_IN + 0.5)
        check(f"{tag} clear of exit channel",
              not (p[0] < FAN_C[0] and ch_in - r < p[1] < exit_outer_y(p[0]) + THIN + r))
        for tn, (x0, x1, y0, y1) in zip(names, trays):
            dx = max(x0 - THIN - p[0], 0, p[0] - x1 - THIN)
            dy = max(y0 - THIN - p[1], 0, p[1] - y1 - THIN)
            check(f"{tag} clear of cell {tn} tray", hypot(dx, dy) > r + 0.5, f"{hypot(dx, dy):.2f}")
        for q, r2, nm2 in obstacles[i + 1:]:
            check(f"{tag} clear of {nm2} ({q[0]:.1f}, {q[1]:.1f})", hypot(p[0] - q[0], p[1] - q[1]) > r + r2 + 1.0)
        check(f"{tag} clear of wire slots", not (WIRE_X0 - r < p[0] < WIRE_X1 + r
                                                and WIRE_Y0 - r < abs(p[1]) < WIRE_Y1 + r))
    check("rotor to tongue gap 2 mm", SCROLL_R0 - THIN - IMP_R >= 2.0)
    check("fan nose inside the vortex tube", IMP_CUP_R1 < VT_RI)
    check("motor screw heads inside the bell radius",
          hypot(FANMOTOR_M3_X / 2, 0) + CS_D / 2 < FANMOTOR_BELL_R and hypot(0, FANMOTOR_M3_Y / 2) + CS_D / 2 < FANMOTOR_BELL_R)
    bl = impeller_blade()
    print(f"impeller: {N_BLADES} blades, {IMP_BETA1:.0f} to {IMP_BETA2:.0f} deg, each wraps {-bl[-1][1]:.0f} deg;"
          f" inlet blockage {N_BLADES * IMP_BLADE_T / sin(radians(IMP_BETA1)) / (2 * pi * IMP_BLADE_R0) * 100:.0f} %")
    xo = -chord_y(R_UP_IN, 45.0)
    port = hypot(-chord_y(R_UP_IN, SCROLL_R0) - xo, exit_outer_y(xo) - SCROLL_R0) * (Z_SEAL2 - Z_INLET - 2.0)
    print(f"exhaust port about {port:.0f} mm2 -> {5000/port:.0f} m/s at 5 L/s")
    print(f"fan front edge at X = {FAN_C[0] + scroll_out(0):.1f}: electronics bay ahead of it,"
          f" {R_UP_IN - FAN_C[0] - scroll_out(0):.0f} mm deep on the centre line")
    # tank
    gross = seg_area(R_OUT, -TANK_X1) - (-TANK_NOTCH_X + TANK_X1) * 2 * TANK_NOTCH_Y
    inner = seg_area(R_IN, -TANK_X1 + WALL) - (-TANK_NOTCH_X + TANK_X1) * 2 * (TANK_NOTCH_Y + WALL)
    ribs = sum((xf - xr) * THIN * (1 if y == 0 else 2) for y, xf, xr in tank_ribs())
    print(f"tank footprint {gross:.0f} mm2 gross, cavity about"
          f" {(inner - ribs) * (TANK_Z1 - TANK_Z0 - 2 * WALL) / 1000:.0f} ml")
    ys = sorted(y for y, _, _ in tank_ribs())
    check("tank roof spans under 13", max(b - a for a, b in zip(ys, ys[1:])) - THIN <= 13.0)
    check("tank outlets clear of ribs", all(abs(TANK_OUTLET[1] - y) > 2.0 for y in ys))
    print("ALL OK" if ok else "CHECKS FAILED")

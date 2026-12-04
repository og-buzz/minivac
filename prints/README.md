# Minivac: files to print

These are the 3MF files for the slicer, one per part. The build writes them: do not edit them
by hand. After a change in `cad/layout.py` or in a part generator, rebuild with
`python3 cad/build.py` (needs `solidcraft-cli` on the path). STEP files and pictures are in
`cad/out/`.

Nothing has been printed yet (`README.md`). The part files hold each part where it sits in the
robot, not lying on the bed. In the slicer, put the face named in the table on the bed ("place
on face"); the last column says which parts need turning. The fit-test pieces already lie on
the bed as they print.

## Parts

From `docs/BOM.md`. Volumes and masses are in that file.

| File | Part | Qty | Material | Sits on the bed | Turn in the slicer |
|---|---|---|---|---|---|
| `base.3mf` | Base | 1 | PETG | underside | no |
| `top.3mf` | Top | 1 | PLA or PETG | underside | no |
| `lid.3mf` | Lid | 1 | PLA or PETG | flat | no |
| `tank.3mf` | Tank | 1 | PETG | underside | no |
| `bumper.3mf` | Bumper | 1 | PLA or PETG | bottom edge, with a brim | no |
| `guard.3mf` | Guard | 1 | PETG | underside | no |
| `cup.3mf` | Cup | 1 | PLA or PETG | underside | no |
| `vortextube.3mf` | VortexTube | 1 | PLA or PETG | flange down | upside down (the flange is its top) |
| `filtercandle.3mf` | FilterCandle | 1 | PLA or PETG | top ring down | upside down |
| `baffle.3mf` | Baffle | 1 | PLA or PETG | disc down | upside down (the disc is its top) |
| `impeller.3mf` | Impeller | 1 | PETG | back plate down; support inside the centre cup | upside down (the back plate is its top) |
| `wheel.3mf` | Wheel | 2 | PLA or PETG | side face | onto its side (axle upright) |
| `wheel.3mf` | Tyre | 2 | TPU | side face | onto its side (axle upright) |
| `motorcap.3mf` | MotorCap | 2 | PETG | underside | no |
| `roll.3mf` | Roll | 1 | TPU | standing on its plain end, with a brim | upright, onto its plain end (the -Y end) |
| `rollhub.3mf` | RollHub | 1 | PETG | collar down | axis upright, collar on the bed |
| `glide.3mf` | Glide_F | 1 | PLA or PETG | underside | no |
| `glide.3mf` | Glide_R | 1 | PLA or PETG | underside | no |

"No" means the part only has to be dropped onto the bed. The last column comes from the print
faces in `cad/SPEC.md` and from the position of each part in its file; it has not been tried in a
slicer.

Notes from `docs/BOM.md`:

- `wheel.3mf` holds the wheel and its tyre as two bodies, and `glide.3mf` holds both glides:
  split them in the slicer.
- Print everything with a 0.4 mm nozzle, no supports, except the impeller, whose centre cup
  needs support inside it.
- `Top` (175 mm) and `Lid` (170 mm) fit a 180 x 180 mm bed with 2.5 mm to spare, so no brim.
- Give the `Roll` and the `Bumper` a brim: both stand tall on a small footprint.
- The `Roll`'s fins are 1.0 mm thick: thinner fins press on the floor more softly, thicker
  ones harder (`ROLL_FIN_T` in `cad/layout.py`).
- Print the `Base` in PETG: the two snap fingers that hold the brush roll's motor bend across
  the layers.
- The insert holes are 4.2 mm, a middle value for common M3 inserts. Print one boss as a test
  before committing; the diameter is `INSERT_D` in `cad/layout.py`.

The documents give no layer height, wall count or infill. `docs/prototype-fit-tests.md` says
to print the fit tests with the same layer height, wall count and infill that the real part
will get, because the fit depends on them.

## Fit-test pieces: print these first

`fit-tests/` holds five small pieces: `coupon_fits`, `coupon_bores`, `coupon_roll_end`,
`coupon_motor_pocket` and `coupon_cradle`. They are step 0 of `docs/PROTOTYPE.md`. Each one
holds a real bought part, or a real printed part, against the numbers in `cad/layout.py`.
What each tests, its material and its size are in `docs/prototype-fit-tests.md`. Rebuild them
with `python3 cad/coupons.py`.

Step 0 of `docs/PROTOTYPE.md` also has one glide, the roll hub and a motor cap printed "as
drawn" (`glide.3mf`, `rollhub.3mf`, `motorcap.3mf`). Go on when every fit is right, or when
its one number in `cad/layout.py` has been corrected.

## Parts that should wait

From `docs/PROTOTYPE.md`:

- Step 1 (the suction rig) prints the Base, Top, Lid, Impeller, Cup, VortexTube (the centre
  tube), FilterCandle (the filter frame), Baffle and Guard.
- Before the Lid and the Impeller are printed, the lid's motor mount and the impeller's hub
  are redrawn for the fan motor actually bought. The lid has been redrawn for the 16 x 16 mm
  mounting pattern of the EMAX ECO II 2207 1900 KV; which speed constant is right is settled
  by the suction rig.
- Wheels, Roll, Bumper and Tank belong to step 2 (rolling chassis).
- The documents say the insert holes may need a different size: the inserts found want a
  4.0 mm hole, where the design has 4.2 mm (`docs/PROTOTYPE.md`). The fit tests settle it.

# pcb/pack/parts

Components of the pack board.

1. Copied unchanged from the stock KiCad 9 libraries (hand-made components in `parts.ato`): `MountingHole_3.2mm_M3.kicad_mod` (MountHoleM3),
`TestPoint_Pad_1.5x1.5mm.kicad_mod` (TestPointPad), `SolderWire-1sqmm_1x01_D1.4mm_OD2.7mm.kicad_mod` (WirePad18AWG),
`SolderWire-0.15sqmm_1x01_D0.5mm_OD1.5mm.kicad_mod` (WirePadSense), `TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod` (inside the BQ7791501 folder),
`VSONP-8-1EP_5x6_P1.27mm.kicad_mod` (inside the CSD17581Q5A folder), `R.kicad_sym` (stand-in symbol of the hand-made parts).
Licence of the KiCad files: CC-BY-SA 4.0 with the KiCad exception that designs using them are not forced onto that licence (attribution: KiCad Community, https://kicad.github.io/).
`parts.ato` is this project's own.

2. Written by atopile from the part search (`<Manufacturer>_<PartNumber>/`: .ato, footprint, symbol, 3D model), downloaded from the supplier's EasyEDA library.
Their licence is not known. The 3D models (.step) are git-ignored. Every `ato build` rewrites these files (new date and checksum, new footprint UUIDs): expect noise.

3. `Littelfuse_0451015_MRL/` (the pack fuse F1, Littelfuse 0451015.MRL, LCSC C44480; soldered). It was written by `ato create part` on 2026-12-03, replaced by a Keystone 3549-2 holder (`Keystone_3549_2/`, since removed) the same day, and restored on 2026-12-05 from the earlier commit:
the supplier's symbol is kept, the `.ato` file is hand-written (no `is_auto_generated` trait, so a build does not rewrite it), and the FOOTPRINT `Littelfuse_NANO2_451_2410.kicad_mod` is redrawn by hand from the maker's recommended pad layout (datasheet "451/453 Series", rev. 09/10/15, page 4):
pads 1.96 x 3.15 mm at +-2.455 mm, body 6.1 x 2.69 mm on F.Fab, courtyard 0.25 mm outside the pads, two short silk lines; the supplier's footprint (2.91 mm square pads at +-2.33 mm) and 3D model are not used. Designator prefix F.

4. Added 2026-12-05: `KUU_KNTC0603_10KJ3380/` (the protector's NTC thermistor R16, LCSC C22389963). Hand-made: `ato create part` found neither the LCSC number nor the part number. Footprint: the 10 kohm 0603 resistor's two pads (`UNI_ROYAL_0603WAF1002T5E/R0603.kicad_mod`, EasyEDA) with its silkscreen and 3D model removed and a 2.6 x 1.2 mm courtyard added; symbol: that resistor's, renamed; file `.ato` written by hand (no `is_auto_generated` trait).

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

3. Added 2026-12-03 with the fuse holders: `Keystone_3549_2/` (the pack fuse holder, EasyEDA C3206081). Written by `ato create part`, then hand-edited: footprint redrawn from Keystone's mounting detail
(Keystone catalog M65 page 42), 3D model dropped, the two clips tied as signals `clip_a` / `clip_b`, designator prefix `XF`; the part file no longer carries `is_auto_generated`. The supplier's symbol is kept.
`Littelfuse_0451015_MRL/` (the soldered 15 A NANO2 fuse) was removed.

4. Added 2026-12-05: `KUU_KNTC0603_10KJ3380/` (the protector's NTC thermistor R16, LCSC C22389963). Hand-made: `ato create part` found neither the LCSC number nor the part number. Footprint: the 10 kohm 0603 resistor's two pads (`UNI_ROYAL_0603WAF1002T5E/R0603.kicad_mod`, EasyEDA) with its silkscreen and 3D model removed and a 2.6 x 1.2 mm courtyard added; symbol: that resistor's, renamed; file `.ato` written by hand (no `is_auto_generated` trait).

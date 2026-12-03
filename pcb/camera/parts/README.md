# pcb/camera/parts

Part definitions, footprints, symbols and 3D models used by the camera board. This folder was seeded from the main board's `parts/`; only what this board uses is kept.

## 1. Copied from the stock KiCad 9 libraries (hand-made `component`)

| file | copied from | used by |
|---|---|---|
| `MountingHole_3.2mm_M3.kicad_mod` | `footprints/MountingHole.pretty/` of KiCad 9.0.8, unchanged | `MountHoleM3` in `parts.ato` (two holes) |
| `TestPoint_Pad_1.5x1.5mm.kicad_mod` | `footprints/TestPoint.pretty/` (unchanged) | `TestPointPad` in `parts.ato` (four test pads) |
| `JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical.kicad_mod` (inside `JST_BM05B_SRSS_TB_LF__SN/`) | `Connector_JST.pretty/` (unchanged) | the lead connector J1 (hand-completed part, see ../NOTES.md) |
| `R.kicad_sym` | `Device:R` of the KiCad 9.0.8 symbol library | stand-in symbol of `MountHoleM3`, `TestPointPad` and the module (never drawn) |

Licence: the KiCad libraries are CC-BY-SA 4.0 with an exception that waives the share-alike article for the electronic designs that use them
("To the extent that the creation of electronic designs that use 'Licensed Material' can be considered to be 'Adapted Material', then the copyright holder waives article 3 of the license
with respect to these designs and any generated files which use data provided as part of the 'Licensed Material'", from the Debian copyright file of the KiCad libraries). The files above stay
under CC-BY-SA 4.0 (attribution: KiCad Community, https://kicad.github.io/); the board that uses them is not forced to carry that licence. `parts.ato` is this project's own.

## 2. Written by atopile from the part search (`<Manufacturer>_<PartNumber>/`)

`MDD_SS14/` (D1), `Alpha___Omega_Semicon_AO3400A/` (Q1; its footprint was edited to the stock KiCad `SOT-23`), `Samsung_Electro_Mechanics_CL31A226KAHNNNE/` (C1, C2),
`YAGEO_CC0603KRX7R9BB104/` (C3), `UNI_ROYAL_0603WAF1000T5E/` (R2..R5), `UNI_ROYAL_0603WAF1003T5E/` (R1), `JST_S2B_PH_K_S_LF__SN/` (J2, the light's connector).
Each holds `<name>.ato` (marked `is_auto_generated`, source `easyeda:C...`), the footprint, the symbol and a 3D model (`.step`, not kept in the repository: see `../.gitignore`), fetched from EasyEDA's
library through the LCSC number. Licence of these supplier footprints, symbols and models: NOT KNOWN (user-contributed EasyEDA / LCSC data, no licence text came with them): treat as unclear
before this repository is published or the board is sold, or redraw the footprints from the manufacturers' datasheets.

## 3. Written by atopile on every build

`../layouts/default/fp-lib-table` lists `parts/` and each folder above as a footprint library (relative paths). atopile only adds lines: after removing a part folder, delete its line too.

## The XIAO module footprint

`XIAO-ESP32-S3-Sense-SMD.kicad_mod` is written by `../gen_xiao_fp.py` from the maker's own footprint (Seeed Studio, `XIAO-ESP32-S3-SMD` in `New_XIAO_Series_Footprints.zip`: pad geometry),
with courtyard, silk, fab outline and the antenna-end drawing added. Its origin is Seeed's: x = 0 is the module's left edge (pad column 1..7 at x = 0.835, column 14..8 at x = 17.0),
the USB-C edge is at y = -21.037 and the antenna end at y = -0.082 (+y downwards). The maker's schematic states the licence of that footprint as CC BY-SA 4.0 (as reported by the author of the
main board's vision block). Treat the file, and the generated footprint derived from it, as CC BY-SA 4.0 (attribution: Seeed Studio, share-alike) until the licence is confirmed with the maker.

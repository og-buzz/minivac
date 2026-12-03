# pcb/board/parts

Part definitions, footprints, symbols and 3D models used by the atopile board. Three kinds of content.

## 1. Copied from the stock KiCad 9 libraries (hand-made `component`)

| file                              | copied from                                              | used by                         |
|-----------------------------------|----------------------------------------------------------|---------------------------------|
| `MountingHole_3.2mm_M3.kicad_mod` | `footprints/MountingHole.pretty/` of KiCad 9.0.8, unchanged (checked with `diff`) | `MountHoleM3` in `parts.ato`    |
| `TestPoint_Pad_1.5x1.5mm.kicad_mod` | `footprints/TestPoint.pretty/` (unchanged, `cmp`) | `TestPointPad` in `parts.ato` (14 test pads) |
| `Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm.kicad_mod` | `Package_DFN_QFN.pretty/` (unchanged, `cmp`) | `Texas_Instruments_BQ25798RQMR/` (U2) |
| `TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod` | `Package_SO.pretty/` (unchanged, `cmp`) | `Texas_Instruments_BQ7791501PWR/` (U4) |
| `VSSOP-10_3x3mm_P0.5mm.kicad_mod` | `Package_SO.pretty/` (unchanged, `cmp`) | `Texas_Instruments_INA228AIDGSR/` (U3) |
| `SOT-583-8.kicad_mod`             | `Package_TO_SOT_SMD.pretty/` (unchanged, `cmp`) | `Texas_Instruments_TPS62933DRLR/` (U1, U5) |
| `VSONP-8-1EP_5x6_P1.27mm.kicad_mod` | `Package_SON.pretty/` (unchanged, `cmp`); pads S = 1, G = 2, D = 3 | `Texas_Instruments_CSD17581Q5A/` (Q2, Q3) |
| `USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod` | `Connector_USB.pretty/` (unchanged, `cmp`); pads A1..B12, shell `S1` | `Korean_Hroparts_Elec_TYPE_C_31_M_12/` (J1) |
| `R.kicad_sym`                     | `Device:R` of the KiCad 9.0.8 symbol library, extracted to its own file | stand-in symbol of `MountHoleM3` (the hole has no pads; the symbol is never drawn) |

Licence: the KiCad libraries are CC-BY-SA 4.0 with an exception. The wording from the Debian packages
(`/usr/share/doc/kicad-footprints/copyright`, `/usr/share/doc/kicad-symbols/copyright`, "Like all KiCad
libraries the license for the files is CC-BY-SA 4.0 with an exception"):

> To the extent that the creation of electronic designs that use 'Licensed Material' can be considered
> to be 'Adapted Material', then the copyright holder waives article 3 of the license with respect to
> these designs and any generated files which use data provided as part of the 'Licensed Material'.

So the KiCad files above (footprints and the symbol) stay under CC-BY-SA 4.0 (attribution: KiCad Community, https://kicad.github.io/);
the board that uses them is not forced to carry that licence. `parts.ato` itself is this project's own.
(Older hand-made copies of generic 0603/1206 footprints, an SOT-583 footprint and R/C/L/TPS62933 symbols
were here too; they were removed when the passives and the IC came from the part search.)

## 2. Written by atopile from the part search / picker (`<Manufacturer>_<PartNumber>/`)

Each folder holds `<name>.ato` (marked `is_auto_generated`, with the source `easyeda:C...` and a checksum),
`<package>.kicad_mod`, `<partno>.kicad_sym` and a 3D model (`.step`/`.STEP`). atopile downloads them from
EasyEDA's library through the LCSC number (the cache is `build/cache/parts/easyeda/`, git-ignored) when it
picks or searches a part, and copies them here; they are committed so that the board opens without network.
`ato create part -s "<manufacturer>:<partnumber>" -a` makes such a folder by hand.

The six stock IC and connector footprints in the table of section 1 now replace the supplier's footprint (and 3D model) of six of these parts (the part folders keep the supplier's symbol); their 3D models are the stock
`${KICAD9_3DMODEL_DIR}` ones, referenced by the footprint, not copied.
CSD17575Q3 (ship FET) has no stock footprint and keeps the supplier's.
Licence of the REMAINING supplier footprints, symbols and models: NOT KNOWN. They are user-contributed EasyEDA / LCSC
library data; no licence text came with them and none was found in atopile's files. Treat them as
unclear before this repository is published or the board is sold, or redraw the footprints from the
manufacturers' datasheets.

Several folders are used by more than one position (same LCSC part).
Every part of `regulator_3v3.ato` comes from one of these folders (ten of them; `UNI_ROYAL_0603WAF1003T5E`, 100 kohm, is the pull-down of the switched rail and was added with `ato create part -s C25803 -a`).
The module imports them directly, so a build needs no network (NOTES.md, "Ready-made components").

## 3. Written by atopile on every build

`../layouts/default/fp-lib-table` lists `parts/` and each folder above as a footprint library
(`${KIPRJMOD}/../../parts/...`, relative). atopile only adds lines: after removing a part folder,
delete its line too (a stale line is harmless but untidy).

## Folders added by the integration

Folders for the protector, monitor, charge input and charger blocks (BQ77915, INA228, BQ25798, FETs, JST and USB-C connectors, fuse, TVS, shunt, inductor, LED, button and about twenty resistors and capacitors) were made by the block authors with
`ato --non-interactive create part -s ... -a` and copied here; where a folder existed in several working copies one was kept (same part; only the dates and random ids differ).
The designator prefix is a trait line in each part's `.ato` (`trait has_designator_prefix<prefix="...">`) and is the one place where a part's reference letter can be changed: the shunt (`Milliohm_HoLLR1206_1W_5mR_1`) is `R`,
the three JST connectors and the USB-C receptacle are `J`. The edit survives builds (rebuild with `ato build --no-keep-designators`); it is lost if the part is created again.

New since the review fixes: `Texas_Instruments_TVS2200DRVR/` (surge clamp, EasyEDA C523793), `Texas_Instruments_ESD2CAN24DBZRQ1/` (CC ESD diode, two channels, EasyEDA C5736151; the part file is edited by hand: pins 1 and 2 are separate signals IO1, IO2), `UNI_ROYAL_0603WAF3652T5E/` (36.5 kohm, C23029, ILIM_HIZ divider); `Littelfuse_SMBJ20A/`, `Nexperia_PESD24VS1UB_115/` (datasheet not obtainable) and `UNI_ROYAL_0603WAF4702T5E/` were removed (nothing uses them).
The pin maps of the CSD17581Q5A and the USB-C receptacle were rewritten by hand for the stock pad names (comments in the files); they are not touched by builds (NOTES.md).

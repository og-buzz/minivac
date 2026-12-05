# pcb/board/parts

Part definitions, footprints, symbols and 3D models used by the atopile board. Three kinds of content.

## 1. Copied from the stock KiCad 9 libraries (hand-made `component`)

| file                              | copied from                                              | used by                         |
|-----------------------------------|----------------------------------------------------------|---------------------------------|
| `MountingHole_3.2mm_M3.kicad_mod` | `footprints/MountingHole.pretty/` of KiCad 9.0.8, unchanged (checked with `diff`) | `MountHoleM3` in `parts.ato`    |
| `TestPoint_Pad_1.5x1.5mm.kicad_mod` | `footprints/TestPoint.pretty/` (unchanged, `cmp`) | `TestPointPad` in `parts.ato` (13 test pads) |
| `Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm.kicad_mod` | `Package_DFN_QFN.pretty/` (unchanged, `cmp`) | `Texas_Instruments_BQ25798RQMR/` (U2) |
| `VSSOP-10_3x3mm_P0.5mm.kicad_mod` | `Package_SO.pretty/` (unchanged, `cmp`) | `Texas_Instruments_INA228AIDGSR/` (U3) |
| `SOT-583-8.kicad_mod`             | `Package_TO_SOT_SMD.pretty/` (unchanged, `cmp`) | `Texas_Instruments_TPS62933DRLR/` (U1, U5) |
| `USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod` | `Connector_USB.pretty/` (unchanged, `cmp`); pads A1..B12, shell `S1` | `Korean_Hroparts_Elec_TYPE_C_31_M_12/` (J1) |
| `AMASS_XT30PW-M_1x02_P2.50mm_Horizontal.kicad_mod` | `Connector_AMASS.pretty/` (unchanged, `cp`); pad 1 = "-", pad 2 = "+" by its silkscreen (UNVERIFIED against AMASS's drawing) | `Xt30PwM` in `parts.ato` (pack power connector, used by `pack_input.ato`) |
| `Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical.kicad_mod` | `Connector.pretty/` (unchanged) | `TagConnectTC2030` in `supervisor_parts.ato` (debug connector, no part to buy) |
| `SOT-23.kicad_mod` (inside `Alpha___Omega_Semicon_AO3400A/`) | stock KiCad `Package_TO_SOT_SMD.pretty/SOT-23` | the AO3400A folder (supervisor's edit; the supplier's footprint and model are gone) |
| `LQFP-64_10x10mm_P0.5mm.kicad_mod` (inside `STMicroelectronics_STM32G0B1RET6/`) | stock KiCad `Package_QFP.pretty/` | the supervisor MCU (U12) |
| `TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod` (inside `Texas_Instruments_TCA9548APWR/`), `JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical.kicad_mod` (inside `JST_BM04B_SRSS_TB_LF__SN/`), `JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical.kicad_mod` (inside `JST_BM05B_SRSS_TB_LF__SN/`) | stock KiCad libraries | the I2C switch, the 4-pin sensor connectors, the 5-pin camera-lead connector |
| `Fuse_Littelfuse-NANO2-451_453.kicad_mod` (inside `Littelfuse_0451005_MRL/`, 2026-12-05) | stock KiCad `Fuse.pretty/Fuse_Littelfuse-NANO2-451_453` (unchanged, `cp`; its 3D model path points at KiCad's own library); equal to the "Recommended pad layout" of Littelfuse's 451/453 Series datasheet (revised July 13, 2010: pads 1.96 x 3.15 mm, 2.95 mm gap, 6.86 mm overall), unlike the supplier's footprint (pads 2.91 x 2.91 mm at +/-2.33 mm) | the three soldered 5 A fuses F1 to F3 (charge input, motor, fan); it replaced the holders' `Fuseholder_Littelfuse_Nano2_154x` (folder `Littelfuse_01550900M/`, removed) |
| `JST_VH_S2P-VH_1x02_P3.96mm_Horizontal.kicad_mod` (inside `JST_S2P_VH_LF__SN/`) | stock KiCad `Connector_JST.pretty/` (unchanged, `cp`) | the fan power header J18 (side entry; layout stage 2) |
| `JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical.kicad_mod` (inside `JST_B3B_XH_A_LF__SN/`) | stock KiCad `Connector_JST.pretty/` (unchanged, `cp`); replaced the supplier's footprint, whose holes were 0.90 mm (stock: 0.95 mm) | the fan signal header J19 (layout stage 2) |
| `VSON-8_3.3x3.3mm_P0.65mm_NexFET.kicad_mod` (inside `Texas_Instruments_CSD17575Q3/`) | stock KiCad `Package_SON.pretty/`, replaced the supplier's footprint (whose source and gate pads sat about 0.2 mm further out than TI's land pattern) in layout stage 2; since layout stage 4 (2026-12-04) EDITED: TI's recommended pattern (CSD17575Q3 data sheet SLPS489A, 7.2: pads 0.63 long at 0.65 mm pitch, outer edges 3.50 mm apart, drain pad 2.31 x 2.45 mm with three 0.15 x 0.41 mm notches) with pads 1-4 narrowed from 0.50 to 0.45 mm (and their paste), so that the gate pad is 0.20 mm from the source pad beside it (JLCPCB: 0.15 mm minimum between SMD pads of different nets; the stock pattern had 0.14); the leads are 0.28-0.40 mm wide. The file keeps the stock name so that the part file needs no change. Pads 1..3 source, 4 gate, 5 drain (one pad for the four drain leads and the drain pad; the part file maps D to pad 5) | the ship FET Q1 (layout stages 2 and 4) |
| `R.kicad_sym`                     | `Device:R` of the KiCad 9.0.8 symbol library, extracted to its own file | stand-in symbol of `MountHoleM3` (the hole has no pads; the symbol is never drawn) |
| `Texas_DPY0002A_0.6x1mm_P0.65mm.kicad_mod` and `TPD1E10B06DPYR.kicad_sym` (inside `Texas_Instruments_TPD1E10B06DPYR/`, 2026-12-05) | stock KiCad `Package_SON.pretty/` (pads 0.3 x 0.5 mm at 0.7 mm, as TI's example board layout for DPY0002A in SLLSEB1G) with ONE edit: the silkscreen pin-1 dot (a filled circle) became a 0.5 mm line at the same place, because atopile 0.15.9 stops on a footprint whose silkscreen is only circles; the symbol is `Device:D_TVS` of KiCad 9, renamed. The part file was written by hand offline (no `ato create part`): TI TPD1E10B06DPYR, LCSC C48260 | the thermistor lead's ESD clamp D3 (`chg.d_ntc`) |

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

The stock IC and connector footprints in the table of section 1 replaced the supplier's footprint (and 3D model) of six of these parts (two of them, the BQ7791501 and the CSD17581Q5A, left with the protector) (the part folders keep the supplier's symbol); their 3D models are the stock
`${KICAD9_3DMODEL_DIR}` ones, referenced by the footprint, not copied.
CSD17575Q3 (ship FET) kept the supplier's footprint until layout stage 2 (2026-12-04), when the stock NexFET footprint replaced it (table above); the two JST fan headers changed at the same time.
Licence of the REMAINING supplier footprints, symbols and models: NOT KNOWN. They are user-contributed EasyEDA / LCSC
library data; no licence text came with them and none was found in atopile's files. Treat them as
unclear before this repository is published or the board is sold, or redraw the footprints from the
manufacturers' datasheets.

Several folders are used by more than one position (same LCSC part).
Every part of `regulator_3v3.ato` comes from one of these folders (ten of them; `UNI_ROYAL_0603WAF1003T5E`, 100 kohm, is the pull-down of the switched rail and was added with `ato create part -s C25803 -a`).
The module imports them directly, so a build needs no network (NOTES.md, "Ready-made components").

Added 2026-12-03 with the fuse holders: `Littelfuse_01550900M/` (bare NANO2 fuse holder, EasyEDA C108518; hand-edited part file without `is_auto_generated`, designator prefix `XF`, stock footprint above, supplier symbol).
`Littelfuse_0451005_MRL/` (the three soldered 5 A fuses) was removed: the fuse is now bought separately and pushed into the holder (see `../../BOM.md`); `ato create part -s C48467 -a` makes the folder again.
Changed back 2026-12-05: the fuses are soldered again. `Littelfuse_01550900M/` was removed; `Littelfuse_0451005_MRL/` is back, hand-edited (no `is_auto_generated`): the supplier's symbol from the folder of 2026-12-03, the stock footprint above, designator prefix `F`.

## 3. Written by atopile on every build

`../layouts/default/fp-lib-table` lists `parts/` and each folder above as a footprint library
(`${KIPRJMOD}/../../parts/...`, relative). atopile only adds lines: after removing a part folder,
delete its line too (a stale line is harmless but untidy).

## Folders added by the integration

Folders for the protector, monitor, charge input and charger blocks (BQ77915, INA228, BQ25798, FETs, JST and USB-C connectors, fuse, TVS, shunt, inductor, LED, button and about twenty resistors and capacitors) were made by the block authors with
`ato --non-interactive create part -s ... -a` and copied here; where a folder existed in several working copies one was kept (same part; only the dates and random ids differ).
The designator prefix is a trait line in each part's `.ato` (`trait has_designator_prefix<prefix="...">`) and is the one place where a part's reference letter can be changed: the shunt (`Milliohm_HoLLR1206_1W_5mR_1`) is `R`,
the three JST connectors and the USB-C receptacle are `J`. The edit survives builds (rebuild with `ato build --no-keep-designators`); it is lost if the part is created again.

New since the review fixes: `Texas_Instruments_TVS2200DRVR/` (surge clamp, EasyEDA C523793), `Texas_Instruments_ESD2CAN24DBZRQ1/` (CC ESD diode, two channels, EasyEDA C5736151; the part file is edited by hand: pins 1 and 2 are separate signals IO1, IO2), `UNI_ROYAL_0603WAF3652T5E/` (36.5 kohm, C23029, ILIM_HIZ divider); `Littelfuse_SMBJ20A/`, `Nexperia_PESD24VS1UB_115/` (datasheet not obtainable) and `UNI_ROYAL_0603WAF4702T5E/` were removed then (nothing used them; the 47 k part was made again by the control-side integration).
The pin maps of the CSD17581Q5A and the USB-C receptacle were rewritten by hand for the stock pad names (comments in the files); they are not touched by builds (NOTES.md).

## Folders added by the control-side integration

From the motor drive: `Texas_Instruments_DRV8231ADDAR/`, `NCC_EMVE250ARA101MF80G/` (100 uF bulk capacitor, 8 mm tall), `JST_SM06B_SRSS_TB_LF__SN/`, `UNI_ROYAL_0603WAF1501T5E/`, `YAGEO_CC0603JRX7R9BB103/`.
From sensing: `Texas_Instruments_TPS22917DBVR/`, `Texas_Instruments_TCA9548APWR/`, `Texas_Instruments_TPD4E001DBVR/`, `STMicroelectronics_LSM6DSVTR/`, `STMicroelectronics_LPS27HHWTR/`, `JST_BM03B_SRSS_TB_LF__SN/`, `JST_BM04B_...`, `JST_BM06B_...`, `JST_BM07B_...`, `YAGEO_CC0603KRX7R9BB102/`.
From vision and fan: `COILANK_INTERNATIONAL_APS0650M6R8A/` (6.8 uH), `MDD_SS14/` (removed since), `Texas_Instruments_SN74LVC1G17DBVR/`, `JST_B3B_XH_A_LF__SN/`, `UNI_ROYAL_0603WAF5232T5E/`, `Alpha___Omega_Semicon_AO3400A/` (see below), and the hand-made `vision_parts.ato` with `XIAO-ESP32-S3-Sense-SMD.kicad_mod` (both removed since).
From the supervisor: `STMicroelectronics_STM32G0B1RET6/`, `Alpha___Omega_Semicon_AO3400A/`, `Hubei_KENTO_Elec_KT_0603R/`, `Jiangsu_Huaneng_Elec_MLT_8530/`, and the hand-made `supervisor_parts.ato` with the Tag-Connect footprint.
Made by the integration: `UNI_ROYAL_0603WAF4702T5E/` (47 k, C25819, the CC sense resistors) and `UNI_ROYAL_0603WAF3301T5E/` (3.3 k, C22978, the I2C pull-ups). The XT30 pack connector is hand-made in `parts.ato` (`Xt30PwM`, no folder).
`JST_B2P_VH_LF__SN/` is now used only by the fan's power connector (the pack has the XT30).
Where one folder existed in several working copies, the copies were compared with `diff -r`: all identical except `Alpha___Omega_Semicon_AO3400A` (the vision copy keeps the supplier's SOT-23 footprint and model; the supervisor copy, edited to the stock `SOT-23.kicad_mod`, was kept).
Every connector part already had the designator prefix `J` in all copies (none differed).

Stock KiCad footprints now include the ones above; the footprints that are still the supplier's (EasyEDA) are listed in NOTES.md.

## Folders added and removed by the control-side review fixes (2026-12-03)

Added (all `ato create part` output, EasyEDA footprints and models, licence unclear as above): `PANASONIC_EEHZA1E101XP/` (hybrid-polymer bulk capacitor, C264047, replaces the three NCC electrolytics),
`Texas_Instruments_TPS2553DBVR/` (current-limited switch, C55266: sensor rail and two encoder supplies), `Diodes_Incorporated_DFLS130L_7/` (30 V Schottky, C110493, blocks 12.6 V at the encoder supply pins; pad 1 = cathode),
`Diodes_Incorporated_BAT54S_7_F/` (dual Schottky clamps, C83574; pins `1`, `2`, `3`), `Murata_Electronics_PKLCS1212E4001_R1/` (piezo sounder, C113159; pins `pos`, `neg`, no polarity in the Murata specification),
`UNI_ROYAL_0603WAF1502T5E/` (15 k, C22809, motor reference divider), `UNI_ROYAL_0603WAF2703T5E/` (270 k, battery divider), `UNI_ROYAL_0603WAF4700T5E/` (47 ohm, C23179, sensor-rail discharge), `UNI_ROYAL_0603WAF5902T5E/` (59 k, C23085, current-limit resistor).
Removed (no longer used): `NCC_EMVE250ARA101MF80G/`, `Jiangsu_Huaneng_Elec_MLT_8530/`, `Texas_Instruments_TPS22917DBVR/`. The 1 M part `UNI_ROYAL_0603WAF1004T5E/` already existed.


## Folders added and removed when the board was split in three (2026-12-03)

Added: `JST_BM05B_SRSS_TB_LF__SN/` (JST BM05B-SRSS-TB(LF)(SN), C160391, the 5-pin connector of the camera lead): made with `ato create part -s C160391 -a`, then edited by hand (stock KiCad footprint, no model, prefix `J`, generated-file trait removed), as the BM04B. Its symbol is the generated one (never drawn).
Removed (the protector and the vision processor left this board): `Texas_Instruments_BQ7791501PWR/`, `Texas_Instruments_CSD17581Q5A/` (and the stock footprints copied into them), `JST_B4B_XH_A_LF__SN/` (pack sense connector), `YAGEO_PA2512FKF7W0R004E/` (4 mohm sense resistor), `onsemi_MMSZ5246BT1G/` (16 V zener), `UNI_ROYAL_0603WAF3304T5E/` (3.3 M), `MDD_SS14/` (module supply diode),
and the hand-made `vision_parts.ato` with `XIAO-ESP32-S3-Sense-SMD.kicad_mod` (the footprint written by `gen_xiao_fp.py`, also removed). The earlier section on the XIAO footprint was removed with them; its licence note (CC BY-SA 4.0, attribution Seeed Studio) belongs to the camera board's copy.
`JST_B2P_VH_LF__SN/` (fan power) and the other folders stay. Part folders for the pack board and the camera board are in their own folders.

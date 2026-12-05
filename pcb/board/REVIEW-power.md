# Main board, power side: independent review

Date: 2026-12-02. Scope: the merged power side in this folder (`main.ato`, `protector.ato`,
`monitor.ato`, `charger.ato`, `charge_input.ato`, `regulator_3v3.ato`), checked against the
manufacturers' datasheets, pad by pad from `netlist.md`. `netlist.md` was regenerated from
`layouts/default/default.kicad_pcb` with `readback.py` in a scratch copy and is identical to the
committed one, so the tables below describe the board as built.

Marks used throughout:

- **[V]** verified in the manufacturer's document named (document number, section, table or figure).
- **[E]** my estimate or arithmetic from verified figures, or a reading of a graph.
- **[?]** not checked or not checkable from the documents I had.

Documents used:

| Part | Document | How obtained |
|---|---|---|
| BQ77915 | TI SLUSCU0L, rev. Aug 2023 | ti.com |
| BQ25798 | TI SLUSDV2C, rev. Jun 2026 | ti.com |
| INA228 | TI SLYS021A, rev. May 2022 | ti.com |
| TPS62933 | TI SLUSEA4D, rev. Aug 2022 | ti.com |
| CSD17581Q5A | TI SLPS630, Sep 2016 | ti.com |
| CSD17575Q3 | TI SLPS489A, rev. Aug 2014 | ti.com |
| TVS2200, TVS2700 | TI SLVSED5C (rev. Aug 2023), SLVSED6A (rev. Mar 2018) | ti.com |
| SMBJ20A | Littelfuse SMBJ series, "Revised 06/03/20" | Littelfuse's PDF, copy hosted on TI E2E (littelfuse.com refused automated download) |
| 0451005.MRL | Littelfuse 451/453 series, rev. 12/19/13 and GD 08/23/21 | Littelfuse PDFs, distributor and CERN copies |
| NTCLE100E3103 | Vishay 29049, rev. 07-May-2025 | vishay.com |
| TNPW060331K2BEEA | Vishay 28758, rev. 10-Apr-2026 | vishay.com |
| MMSZ5246BT1G | onsemi MMSZ5221BT1/D rev. 17, Mar 2024 | onsemi.com |
| 1N4148WS-7-F | Diodes DS30097 rev. 29-2, Feb 2025 | Diodes' PDF, Farnell copy |
| 19-217/GHC-YR1S2/3T | Everlight DSE-0006617 rev. 2, 2012 | Everlight's PDF, distributor copy |
| SPM6530T-2R2M | TDK parametric sheet, 2016-08-30 | third-party copy of TDK data (TDK site refused) |
| APS0650M4R7A | Coilank "APS series" sheet, 2023; lists the size as APS07A50M4R7 | distributor copy |
| PA2512FKF7W0R004E | YAGEO PA_E 2512 spec V.10, Jan 2018 (automotive PA_E sheet; plain PA sheet not obtained) | distributor-data copy |
| HoLLR1206-1W-5mR-1% | Milliohm "HoLLR1206" spec Ho-A0, 2022-01-06 | LCSC copy |
| TYPE-C-31-M-12 | HRO drawing, 2020-12-08 | LCSC copy |
| JST VH, XH, PH | JST catalogue pages eVH, eXH, ePH | jst-mfg.com |
| Samsung MLCCs | CL31A106KBHNNNE (2013 sheet), CL31A106KAHNNNF (2019, suffix differs from the fitted NNNE), CL10A475KO8NNNC | distributor copies |
| UNI-ROYAL 0603WAF | not obtained | distributor listings only |

---

## 1. Summary of findings

MUST FIX = before layout: the fix changes nets, parts or footprints, or the issue is a safety
issue. SHOULD FIX = before the board is ordered (values, firmware duties, cheap additions).
NOTE = known and acceptable, or to be measured.

| # | Rank | Finding | Evidence | Proposed change |
|---|---|---|---|---|
| 1 | MUST | The balance connector's outer pins are the power nets: J4.4 is `PACK+` and J4.1 is `PACK-`, the same nets as J3.1/J3.2. On the board the thin balance leads are wired in parallel with the power leads, so they carry part of every load and short-circuit current, and all of it if a VH contact is loose or unplugged. The VC3 and VC0 inputs also pick up the power-path drop. | `netlist.md`: net PACK+ = J3.1, J4.4, …; PACK- = J3.2, J4.1, … JST XH is rated 3 A with AWG 22 only [V eXH]. | Give J4.4 and J4.1 nets of their own (e.g. `PACK_SNS+` to RIN3 only, `PACK_SNS-` to RIN0 only). Keep VDD (RVDD), PRES (RHIB) and VSS on the power nets. This also makes an open sense wire on VC3/VC0 detectable (OW, SLUSCU0L 9.3.2.3). |
| 2 | MUST (decision) | After an OCD1, OCD2 or SCD trip the pack does not come back by itself: the loads hold system GND about 6…9 V above PACK-, so LD reads about 1.8…2.8 V, above VLDT. It comes back when a USB-C source is plugged in (the BQ25798 drives BAT-to-GND up and pulls GND below PACK- + 4.2 V) or when the pack is unplugged. | SLUSCU0L Table 6-2 (BQ7791501: load removal only), 8.5 (VLDT 1.25…1.35 V, RLD_INT 200 kΩ), 9.3.2.10; SLUSDV2C 7.3.6 ("open pack protector"), 7.3.9.2 ("tries to close the battery pack protector FET"). | Recommended: accept charger recovery, make sure the dock delivers VBUS, and have the supervisor shed motor load from an INA228 over-current alert set below OCD1 (7 A minimum) so the protector only trips on a real short. Bench-test the recovery. If the robot must restart by itself after a hard short, the protector has to change (section 4.1). |
| 3 | MUST | No fuse anywhere in the pack line. The protector is the only short-circuit protection, and a failed-short MOSFET leaves none. | Netlist: PACK+ goes J3.1 to the shunt with no series part. | Fuse in the pack itself, between the cells and the VH connector, about 15 A and slow enough to survive OCD2 (18 A for 205 ms, about 70 A²s, my estimate). Choose it from the manufacturer's time-current curve. |
| 4 | MUST | BQ25798 footprint (supplier, named `BQ25792RQMR`): the corner pads 1, 9, 16, 24 fail KiCad DRC, pads 16–17 are 0.19 mm apart, pads are 0.22 mm wide (TI: 0.2) and the side rows sit at ±1.95 mm (TI: ±1.9). | SLUSDV2C RQM0029A example land pattern, p. 149; NOTES.md. | Use the stock `Package_DFN_QFN:Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm`: its 25 rectangular pads match TI's drawing in size and position, and its corner pads are TI's L shapes. |
| 5 | MUST | USB-C footprint: the two locating pegs are plated pads with drill = pad = 0.6 mm (zero annular ring). | Supplier `.kicad_mod`; NOTES.md DRC. | Use the stock `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` (pegs are NPTH). Same pin names. |
| 6 | SHOULD | Input current default is about 3 A (ILIM_HIZ 47 k/100 k from REGN) on a port that is a plain Rd sink. A Type-C source advertising only Default USB power may be loaded to its current limit, and VINDPM (default VBUS0 − 0.7 V = 4.3 V for a 5.0 V source) then holds it there. | SLUSDV2C 7.3.4.3 (Eq. 1), 7.3.4.4, Table 7-4. | Hardware default about 0.5 A: 100 kΩ from REGN, 38.3 kΩ to GND (0.34…0.48 A at VBUS 5 V). Firmware reads CC1/CC2, then sets EN_EXTILIM = 0 and IINDPM to 1.5 A or 3.0 A as advertised, and sets EN_EXTILIM = 1 again when VBUS goes away. |
| 7 | SHOULD | SMBJ20A clamps at 32.4 V at its rated 18.6 A (10/1000 µs), above the BQ25798's 30 V absolute maximum. It also starts conducting at 22.2 V, below the charger's 24 V operating limit. | Littelfuse SMBJ, rev. 06/03/20; SLUSDV2C 6.1, 6.3. | Use TI TVS2200: 22 V stand-off, VBR 24.6…27.6 V, 28.0 V max clamp at 40 A (8/20 µs), USB Type-C VBUS listed as an application [V SLVSED5C]. |
| 8 | SHOULD | Supplier footprints of BQ7791501, INA228, TPS62933 (two of them) and CSD17581Q5A (two of them) differ from TI's land patterns by 0.1…0.35 mm. | Section 3.3. | Stock `TSSOP-24_4.4x7.8mm_P0.65mm`, `VSSOP-10_3x3mm_P0.5mm`, `SOT-583-8` and `VSONP-8-1EP_5x6_P1.27mm` (that one numbers its pads S = 1, G = 2, D = 3, so the part's pin map changes). CSD17575Q3: no stock match; draw it from SLPS489A 7.2. |
| 9 | SHOULD | No pack thermistor on the protector: no hardware over-temperature cut-off in discharge. The charger's NTC acts only on charging. | SLUSCU0L Table 7-1 (TS), 9.3.2.12; SLUSDV2C 7.3.9.5. | Second NTC (103AT type) on the protector TS, referenced to PACK-. That is one extra wire if its low end goes to the stack's negative tab inside the pack. |
| 10 | SHOULD | CC1 and CC2 are bare nets intended for the supervisor; they have no ESD protection and no limit against a CC-to-VBUS short (up to 20 V from a faulty source). | Netlist CC1 = J1.A5, R4; CC2 = J1.B5, R5. | At the connector, an ESD diode on each CC line. At the MCU, a series resistor of about 100 kΩ. No divider is needed: CC stays at or below 2.04 V in normal use (from memory, see 4.3). |
| 11 | SHOULD | QON has an internal pull-up to 3.6…3.8 V. If a supervisor pin joins `CHG_QON`, an unpowered MCU (ship mode) can clamp QON low through its protection diode. Low for 1 s ends ship mode; low for 10 s resets system power. | SLUSDV2C Table 5-1 (QON), 6.5 (RQON 200 kΩ), 7.3.12.2, 7.3.12.3. | Drive QON only through an open-drain output, or through a diode (cathode at the MCU). Do not connect a push-pull or clamped input directly. |
| 12 | SHOULD | No bulk capacitance on VSYS for the motor and fan loads to come (about 40 µF effective ceramic today); no test points. | Netlist VSYS; [E] DC bias in section 3. | On the motor board: 100…470 µF low-ESR bulk near the drivers. Keep the total under about 2 mF so the DSG turn-on inrush stays clear of SCD (4.2). Test pads on PACK+, PACK-, GND, BAT, VSYS, VBUS, +3V3_AON, CELL1, CELL2, PROT_DSG_G, PROT_CHG_G, PROT_LD, CHG_SDRV, SDA, SCL. |
| 13 | NOTE | Off-state drain is set by the protector and its gate resistors: 8 µA IC, 11…14 µA in RGS_DSG 1 MΩ, 3…4 µA in RGS_CHG 3.3 MΩ. In ship mode the pack lasts about 7…10 years on the electronics alone, so cell self-discharge dominates. | Section 4.7. | RGS_DSG 10 MΩ would save about 10 µA but departs from SLUSCU0L 8.3 (1 MΩ). Owner's call; I would keep 1 MΩ. |
| 14 | NOTE | VTB current is not specified. A continuous 10 k + 10 k load would be about 100…150 µA, far above the 8 µA ICC, so VTB is probably pulsed. | SLUSCU0L 8.5 ICC; no VTB figure. | Measure the protector's current on the first board. |
| 15 | NOTE | Cell balancing runs only while the charge current is above 0.47 A (state comparator 1.875 mV / 4 mΩ), so in CC, not in the taper. Balancing current is about 19 mA. | SLUSCU0L 9.3.4, Table 9-6, 8.5 VSTATE_C, RBAL. | None; firmware charge current ≥ 1 A keeps balancing active in CC. |
| 16 | NOTE | Regenerative braking (a drone ESC with active braking) can push more than 4 A into the pack for more than 10 ms and trip OCC (both FETs off; recovers on load detection). | SLUSCU0L Table 6-1 (OCC 20 mV = 4…6 A, 10 ms). | Choose an ESC without regenerative braking, or limit it. |
| 17 | NOTE | The HoLLR1206 shunt's "31.6 A" belongs to the 1 mΩ end of its family. At 5 mΩ the datasheet's own formula gives 14.1 A at 1 W. At 5 A it dissipates 0.125 W: fine. | Milliohm Ho-A0. | None. Kelvin pick-off in layout (2-terminal part). |
| 18 | NOTE | D+/D- are left open at the charger. The BQ25798 datasheet does not say what its detection then reports (BC1.2 would give SDP 500 mA; "unknown adapter" is 3 A). | SLUSDV2C 7.3.4.5, Table 7-4. | Either route A6/B6 and A7/B7 to D+/D- (standard BC1.2), or set AUTO_INDET_EN = 0 in firmware. With finding 6 the hardware clamp covers both outcomes. |
| 19 | NOTE | STAT LED from REGN: when REGN is off (battery only), the LED is reverse-biased 3.3 V from `+3V3_AON` through the 10 k STAT pull-up. Everlight allows 50 µA at 5 V reverse, so the worst case is a small drain path into the TS and ILIM dividers. | Everlight DSE-0006617 (VR 5 V, IR 50 µA max). | Measure. If it shows, power the LED from `+3V3_AON` as on TI's EVM. |

---

## 2. Per-IC pin tables

Pad-to-net from `netlist.md`; pin name to pad from the part's `.ato`; required connection from the
datasheet pin table and application circuit. Every pad number was compared with the datasheet
pinout: every IC and MOSFET pad carries the right pin name for its package.

### 2.1 U4, BQ7791501PWR (TSSOP-24), SLUSCU0L Table 7-1, Figure 9-11, Table 10-1

| Pad | Pin | Net | Verdict |
|---|---|---|---|
| 1 | VDD | PROT_VDD: 1 kΩ from PACK+, 1 µF to PACK- | OK [V 8.3 RVDD/CVDD, Fig 9-11] |
| 2 | AVDD | PROT_AVDD: 1 µF to PACK- | OK [V Table 7-1 "only connect to a capacitor"] |
| 3 | VC5 | PROT_VC3 | OK, shorted to the top cell input [V Fig 9-11, section 11] |
| 4 | VC4 | PROT_VC3 | OK, as pad 3 |
| 5 | VC3 | PROT_VC3: 100 Ω from PACK+ | OK electrically. Should come from its own sense net (finding 1). |
| 6 | VC2 | PROT_VC2: 100 Ω from CELL2 | OK |
| 7 | VC1 | PROT_VC1: 100 Ω from CELL1 | OK |
| 8 | VC0 | PROT_VC0: 100 Ω from PACK- | OK electrically. Should come from its own sense net (finding 1). |
| 9 | VSS | PACK- | OK |
| 10 | SRP | PROT_SRP: 100 Ω from PACK- (battery side of RSNS) | OK [V Table 7-1 "battery side"; Fig 10-8] |
| 11 | SRN | PROT_SRN: 100 Ω from PROT_SNS_OUT (pack side) | OK [V Table 7-1 "pack side"] |
| 12 | DSG | 4.7 kΩ to the DSG FET gate; 1 MΩ gate to source | OK [V Table 10-1: 4.5 kΩ, 1 MΩ] |
| 13 | CHG | 1 MΩ ∥ 1N4148WS (anode at CHG) to the CHG FET gate; 3.3 MΩ and a 16 V zener gate to source | OK [V Fig 10-4, 10.1.1.4, Table 10-1] |
| 14 | LD | 470 kΩ to GND (pack-terminal side of the FETs) | OK [V 8.3 RLD]. Behaviour on trip: section 4.1. |
| 15 | LPWR | open | OK [V Table 7-1] |
| 16 | CBI | PACK- (balancing on) | OK [V Table 7-1, 9.3.4] |
| 17 | OCDP | 100 kΩ 1 % to PACK- | OK: EEPROM delays, 180 ms / 180 ms for the -01 [V Table 9-3, Table 6-1] |
| 18 | TS | 10 kΩ to PACK-, 10 kΩ from VTB | OK [V Table 7-1 "10 kΩ to VSS if not used"; 50 % of VTB lies between all thresholds of 8.5]. VTB current: finding 14. |
| 19 | VTB | 10 kΩ to TS | OK |
| 20 | CCFG | PACK- | OK, 3 cells [V Table 9-7] |
| 21 | CBO | open | OK [V Table 7-1] |
| 22 | PRES | 10 kΩ to PACK+ | OK, NORMAL mode, never HIBERNATE [V 9.3.5, Table 10-1]. PRES sees 12.6 V, recommended maximum 16 V [V 8.3]; current about 0.03 µA [V Fig 8-1]. |
| 23 | CTRC | PACK- | OK [V 10.2.2.1] |
| 24 | CTRD | PACK- | OK |

Variant [V Table 6-1, 6-2]: BQ7791501. OV 4.25 V (hysteresis 200 mV, delay 1 s); UV 2.80 V
(400 mV, 1 s, load-removal recovery); OCD1 35 mV, OCD2 60 mV, both 180 ms; SCD 120 mV, 0.96 ms;
OCC 20 mV, 10 ms; OTD 70 °C. With 4 mΩ and ±20 % comparator accuracy (VCCAH) the trip currents
are: OCD1 7.0…10.5 A, OCD2 12…18 A, SCD 24…36 A, OCC 4…6 A. The 5 A / 1 s load case sits below
OCD1's 7.0 A minimum. All of this is as the author computed [V + E].

Cell inputs: the CIN arrangement (VC3–VC2, VC2–VC1, VC1–VSS, VSS–VC0) is exactly that of
Figure 9-11 [V]. RIN = 100 Ω gives a balancing current of 4.1 V / (200 + 8…20 Ω) = 19…20 mA
[E from 8.5 RBAL]. That is 38 mW in each 0603 RIN, within the 50 mA internal maximum [V 8.1].

### 2.2 U3, INA228AIDGSR (VSSOP-10), SLYS021A Table 5-1, Figure 8-1

| Pad | Pin | Net | Verdict |
|---|---|---|---|
| 1 | A1 | GND | OK; with A0 = GND the address is 1000000b = 0x40 [V Table 7-2]. The charger is at 0x6B: no clash. |
| 2 | A0 | GND | OK |
| 3 | ALERT | MON_ALERT, 10 kΩ to +3V3_AON | OK (open drain; pulled up to VS itself, within VS + 0.3 V) [V 6.1] |
| 4 | SDA | SDA | OK |
| 5 | SCL | SCL | OK |
| 6 | VS | +3V3_AON, 100 nF | OK [V section 9, 0.1 µF] |
| 7 | GND | GND | OK |
| 8 | VBUS | PACK+ | OK. Draws 1 MΩ (0.8…1.2 MΩ) to GND while active, 12.6 µA at 12.6 V; 10 nA in shutdown mode [V 6.5 ZVBUS, IVBUS]. Unpowered (VS = 0) leakage is not specified [?]. |
| 9 | IN- | SENSE_N: 10 Ω from BAT | OK [V 8.1.4: ≤ 100 Ω, 10 Ω recommended against dV/dt] |
| 10 | IN+ | SENSE_P: 10 Ω from PACK+; 100 nF across | OK [V Fig 8-1: 0.1…1 µF] |

The range choice is right: ADCRANGE = 1 gives ±40.96 mV, ±8.19 A with 5 mΩ, and 78.125 nV, i.e. 15.6 µA, per LSB [V 6.5]. Inputs above VS with
VS = 0 are allowed; no sequencing is needed [V 7.3].

### 2.3 U2, BQ25798RQMR (VQFN-HR 29), SLUSDV2C Table 5-1, Figure 8-2, Table 7-5

| Pad | Pin | Net | Verdict |
|---|---|---|---|
| 1 | STAT | CHG_STAT: 10 kΩ to +3V3_AON; LED + 2.0 kΩ from REGN | OK [V Table 5-1; Fig 8-1/8-2 show 2.2 kΩ]. Finding 19. |
| 2, 3 | VBUS | VBUS: 2 × 10 µF 50 V + 100 nF + 2 Ω/2.2 µF snubber | OK [V Table 5-1; Fig 8-1 note 1] |
| 4 | BTST1 | 47 nF 50 V to SW1 | OK [V Table 5-1] |
| 5 | REGN | 4.7 µF 16 V; supplies the TS, ILIM and LED networks | OK [V Table 5-1, 7.3.4.1] |
| 6 | D+ | CHG_DP, open | QUESTION: the datasheet gives no rule for open D+/D-; finding 18 |
| 7 | D- | CHG_DM, open | QUESTION, as pad 6 |
| 8 | VAC2 | VBUS | OK [V Table 7-5] |
| 9 | VAC1 | VBUS | OK [V Table 7-5] |
| 10 | ACDRV2 | GND | OK [V Table 5-1, Table 7-5] |
| 11 | ACDRV1 | GND | OK |
| 12 | QON | CHG_QON: push button to GND | OK as built; finding 11 for the supervisor connection |
| 13 | CE | CHG_CE: 100 kΩ to GND (charging enabled when floating) | OK [V Table 5-1 "must not float", 7.3.9.1] |
| 14 | SCL | SCL (10 kΩ to +3V3_AON in main) | OK |
| 15 | SDA | SDA | OK |
| 16 | TS | NTC: 7.87 kΩ from REGN, 64.9 kΩ to GND, NTC to GND via J2 | OK. Thresholds verified: section 3, item TS network. |
| 17 | ILIM_HIZ | 47 kΩ from REGN, 100 kΩ to GND | Pin use OK; value should change (finding 6) |
| 18 | BATP | 100 Ω to BAT (battery side of the ship FET), 47 nF | OK [V Table 5-1, Fig 8-2] |
| 19 | BTST2 | 47 nF to SW2 | OK |
| 20 | PROG | 13.7 kΩ 1 % to GND: 3 cells, 750 kHz | OK [V Table 7-1]; defaults 12.6 V, 1 A, VSYSMIN 9 V [V Table 7-2] |
| 21 | INT | CHG_INT, 10 kΩ to +3V3_AON | OK [V Table 5-1, 7.3.4.1 (not REGN)] |
| 22, 23 | BAT | CHG_BAT_IC: 2 × 10 µF 25 V, ship FET source | OK [V Table 5-1; Fig 8-2 puts the 2 × 10 µF on the IC side] |
| 24 | SDRV | ship FET gate, no capacitor | OK [V Fig 8-2; the 1 nF of Table 5-1 is only for "ship FET not used"] |
| 25 | SYS | VSYS: 5 × 10 µF 25 V + 100 nF (+ the regulators' inputs) | OK [V Table 5-1] |
| 26 | SW2 | inductor | OK |
| 27 | GND | GND | OK (no exposed pad on this package [V RQM0029A]) |
| 28 | SW1 | inductor | OK |
| 29 | PMID | 3 × 10 µF 50 V + 100 nF, not tied to VBUS | OK [V Table 5-1] |

Ship FET Q1 (CSD17575Q3) orientation is as in Figure 8-2: source at the BAT pins, drain at the
battery, so the body diode blocks battery to IC. I checked the symbol in a 600 dpi rendering of the
figure [V]. VGS from SDRV is about 5 V [V 7.3.12], giving 2.6/3.2 mΩ typ/max [V SLPS489A 5.1 at 4.5 V].

### 2.4 U1 and U5, TPS62933DRLR (SOT-583), SLUSEA4D Table 7-1, 9.3, 10.2

| Pad | Pin | U1 (always-on) | U5 (switched) | Verdict |
|---|---|---|---|---|
| 1 | RT | open | open | OK, 500 kHz (450…550 kHz) [V Table 7-1, 8.5] |
| 2 | EN | open (internal pull-up) | VIS_EN, 100 kΩ to GND | OK. Floating means on [V Table 7-1]. 0.7 µA × 100 kΩ = 0.07 V, below VEN_FALL min 1.1 V [V 8.5]. Keep the U1 EN trace short: its pull-up is only 0.7 µA. |
| 3 | VIN | VSYS: 2 × 10 µF 25 V + 100 nF | same | OK [V 10.2.2.9] |
| 4 | GND | GND | GND | OK |
| 5 | SW | 4.7 µH; BST cap | same | OK |
| 6 | BST | 0 Ω + 100 nF 50 V X7R to SW | same | OK [V 10.2.2.5: 0.1 µF, ≥ 16 V, R < 10 Ω] |
| 7 | SS | 33 nF | 33 nF | OK, about 4.8 ms (33 nF × 0.8 V / 5.5 µA) [V 8.5 ISS; 10.2.2.4] |
| 8 | FB | 31.2 kΩ 0.1 % / 10 kΩ 1 % | same | OK: 0.8 V × (1 + 3.12) = 3.296 V [V 8.5 VFB; Table 10-2: 31.3 k/10 k]. The divider draws 80 µA from each 3.3 V rail while it is on. |

### 2.5 Q2, Q3 (CSD17581Q5A) and Q1 (CSD17575Q3)

| Ref | Pads 1–3 (S) | Pad 4 (G) | Pads 5–8 + tab (D) | Verdict |
|---|---|---|---|---|
| Q3 DSG FET | PROT_SNS_OUT | PROT_DSG_G | PROT_FET_MID (pad 9 = tab) | OK [V SLPS630 pinout] |
| Q2 CHG FET | GND | PROT_CHG_G | PROT_FET_MID (pad 9 = tab) | OK, common drain back to back [V Fig 9-11] |
| Q1 ship FET | CHG_BAT_IC | CHG_SDRV | BAT (tab numbered "8", so it joins the drain) | OK [V SLPS489A pinout] |

CSD17581Q5A: VGS(th) 1.0/1.3/1.7 V; RDS(on) 3.5/4.2 mΩ at 4.5 V and 2.9/3.4 mΩ at 10 V; IDSS ≤ 1 µA
at 24 V; RθJA 50 °C/W on 1 in² of 2 oz copper [V SLPS630 5.1, 5.2]. The gate drive available
(VFETON 11…14 V for VDD ≥ 12 V, VDD − 1.5 V below [V SLUSCU0L 8.5]) is at least 6.9 V for DSG and
about 6.3 V for CHG (after the 0.715 V max diode [V DS30097]) at UV (8.4 V pack). Two FETs at 5 A
drop 35 mV typ and 42 mV max at 25 °C; hot they can pass 50 mV. Dissipation is 0.1 W each [E].

---

## 3. Part checks

### 3.1 Values against the IC datasheets, and part ratings

| Part number (role) | Value / rating used | Verified, and from what | Verdict |
|---|---|---|---|
| YAGEO PA2512FKF7W0R004E (RSNS) | 4 mΩ 1 %, 2 W, 100 ppm/°C, 2512 | "7W" = 2 W, second "F" = ±100 ppm/°C [V YAGEO PA_E V.10, ordering code]. Land pattern for 1…4 mΩ: 7.37 × 3.68 mm overall, 1.27 mm gap [V Table 6]. Supplier footprint: 2 pads 3.0 × 3.4 mm at 5.1 mm, close to that. At 8.75 A (OCD1) it dissipates 0.31 W. | OK. Sense lines from the inner pad edges (Kelvin), YAGEO Fig. 9 |
| Milliohm HoLLR1206-1W-5mR-1% (INA228 shunt) | 5 mΩ 1 %, 1206 | Alloy, 2-terminal, ±1 %, ±50 ppm/°C for 1…35 mΩ; rated 1/2…1 W by code; 31.6 A is the 1 mΩ family figure [V Milliohm Ho-A0] | OK (finding 17) |
| Littelfuse 0451005.MRL (F1) | 5 A very fast, 2410 | 125 V; cold resistance 0.0125 Ω; melting I²t 5.566 A²s; interrupting 50 A at 125 V, 300 A at 32 VDC [V Littelfuse 451/453]. At 3 A (60 % of rating) it dissipates 0.11 W cold. | OK. Temperature derating not checked [?] |
| Littelfuse SMBJ20A (D1) | TVS | VR 20.0 V; VBR 22.2…24.5 V at 1 mA; VC 32.4 V at 18.6 A, 10/1000 µs; IR 1 µA at VR [V Littelfuse SMBJ rev. 06/03/20]. No 8/20 µs rating in that document. Linear estimate: clamp below 30 V up to about 13 A [E]. | Replace: finding 7, section 4.4 |
| KR Hroparts TYPE-C-31-M-12 (J1) | USB-C 16-pin sink | 5 A, 20 V connector rating, no per-contact figure; pinout A5 = CC1, B5 = CC2, A4/A9/B4/B9 VBUS, A1/A12/B1/B12 GND [V HRO drawing]. Footprint pad order matches. | OK; footprint: finding 5 |
| UNI-ROYAL 0603WAF5101T5E ×2 (Rd) | 5.1 kΩ 1 % | Value as Type-C Rd (from memory: 5.1 kΩ ±10 %) [?]. With CC shorted to 20 V: 78 mW in a 100 mW part [E]. | OK |
| TDK SPM6530T-2R2M (charger L) | 2.2 µH ±20 % | Isat 8.4 A typ (−20 % L), Irms 8.2 A typ (+40 °C), DCR 17.3 mΩ nominal / 19 mΩ max [V TDK sheet, third-party copy]. 750 kHz needs 2.2 µH [V SLUSDV2C 8.2.2.2]. Need: about 4.3 A peak at 5 V/3 A input [E]; 6.8 A worst case only with a 20 V source at 3 A input. | OK (23 % margin on a typical, not minimum, Isat at the 20 V worst case) |
| COILANK APS0650M4R7A ×2 (3.3 V L) | 4.7 µH | Isat 10.1 A typ at −40 % L, Irms 7.07 A, DCR 24.7 mΩ max, but under the code APS07A50M4R7 [V Coilank sheet]. 4.7 µH at 500 kHz [V SLUSEA4D Table 10-2]; Isat ≥ IHS_LIMIT 5.8 A [V 10.2.2.7]. | QUESTION: confirm the part-number equivalence with Coilank or the supplier |
| Vishay TNPW060331K2BEEA ×2 (RFBT) | 31.2 kΩ 0.1 % 25 ppm/K | [V Vishay 28758] | OK |
| UNI-ROYAL 0603WAF1002/1003/1372/4702/7871/6492/2001/1000/1001/1004/3304/4701/4703/100J/0000 | 10 k / 100 k / 13.7 k / 47 k / 7.87 k / 64.9 k / 2.0 k / 100 Ω / 1 k / 1 M / 3.3 M / 4.7 k / 470 k / 10 Ω / 0 Ω | Values against the IC datasheets are in section 2. Ratings (100 mW, 75 V, ±100 ppm/°C; the 10 Ω part ±400 ppm/°C) are from distributor listings only [?]. Highest load is RIN at 38 mW. | Values OK; manufacturer ratings not verified |
| YAGEO RC0603FR-072RL (snubber R) | 2 Ω 1 % | Fig 8-1 note 1: 2 Ω + 2.2 µF [V SLUSDV2C]. Hot-plug energy ½CV² = 0.44 mJ at 20 V [E]. | OK |
| onsemi MMSZ5246BT1G (CHG gate zener) | 16 V | VZ 15.2/16/16.8 V at 7.8 mA; IR 0.1 µA at 12 V; cathode band [V MMSZ5221BT1/D rev. 17]. Fig 10-4 calls for a 16 V zener [V SLUSCU0L]. | OK |
| Diodes 1N4148WS-7-F (CHG gate diode) | 75 V, 150 mA | VF 0.715 V max at 1 mA; IR 25 nA at 20 V; cathode band [V DS30097]. | OK |
| Everlight 19-217/GHC-YR1S2/3T (STAT LED) | green 0603 | VF 2.70/3.30/3.70 V at 20 mA; VR 5 V; IR 50 µA max at 5 V; cathode marked [V DSE-0006617]. At about 1 mA from REGN through 2.0 kΩ it is dim but visible [E]; it stays dark while STAT is pulled to 3.3 V (REGN − 3.3 V ≈ 1.5 V). | OK (finding 19) |
| C&K KSR221GLFS (QON button) | tactile switch | 50 mA, 32 V (author, supplier listing) [?] | OK for a 200 kΩ pull-up |
| JST B2P-VH(LF)(SN) (J3, pack power) | 3.96 mm, 2 pins | 10 A with AWG 16 on the standard header, 7 A with AWG 18 on the shrouded one; 250 V [V JST eVH]. | OK for 5 A; use AWG 16…18. Keying not checked [?] |
| JST B4B-XH-A(LF)(SN) (J4, sense) | 2.5 mm, 4 pins | 3 A with AWG 22, 250 V [V JST eXH] | OK only once finding 1 is fixed |
| JST S2B-PH-K-S(LF)(SN) (J2, NTC) | 2 mm, 2 pins | 2 A, 100 V [V JST ePH] | OK |
| Vishay NTCLE100E3103JB0 (charger NTC, off board) | 10 kΩ, B25/85 3977 K | R(0 °C) = 32 554 Ω, R(45 °C) = 4372 Ω [V Vishay 29049, R/T table]. With 7.87 k / 64.9 k from REGN: 73.4 % of REGN at 0 °C (VT1_RISE 73.3 %) and 34.2 % at 45 °C (VT5_FALL 34.2 %) [V SLUSDV2C 6.5]. Open NTC: 89 % = "cold"; shorted: 0 % = "hot". Both stop charging. | OK, the author's network is right |
| Samsung CL31A106KAHNNNE (VSYS, BAT, regulator inputs; 13 pcs) | 10 µF 25 V X5R 1206 | Rated voltage from listing. DC bias, read from the NNNF variant's curve: −60…−65 % at 12.6 V, i.e. about 3.5…4 µF each [E from graph]. Minimum effective SYS 6 µF and BAT 3 µF [V SLUSDV2C 6.3]: about 18 µF and 7 µF result. | OK |
| Samsung CL31A106KBHNNNE (VBUS 2, PMID 3) | 10 µF 50 V X5R 1206 | 50 V X5R [V Samsung sheet 2013]; −15…−20 % at 5 V, about −75 % at 20 V [E from graph]. VBUS needs ≥ 2 µF effective and PMID ≥ 4 µF [V 6.3]: at 20 V about 5 µF and 7.5 µF result. | OK |
| Samsung CL31A226KAHNNNE ×4 (3.3 V outputs) | 22 µF 25 V X5R 1206 | Ratings from listing; no DC-bias data [?]. TI asks ≥ 15 µF effective, 40 µF typical [V SLUSEA4D Table 10-2]; two parts at 3.3 V are probably 30…36 µF [E]. | OK, to be measured |
| Samsung CL10A475KO8NNNC (REGN) | 4.7 µF 16 V X5R 0603 | 16 V X5R [V Samsung]; TI asks 10 V or more [V Table 5-1] | OK |
| Samsung CL31B225KBHNNNE (snubber C) | 2.2 µF 50 V X7R 1206 | listing only [?] | OK |
| Samsung CL10B105KA8NNNC ×2 (CVDD, CAVDD) | 1 µF 25 V X7R 0603 | listing only [?]; ≤ 12.6 V on the net | OK |
| Samsung CL05B104KB54PNC ×3; YAGEO CC0402KRX7R9BB473 ×3; CC0603KRX7R9BB104 ×13; CC0603JRX7R9BB333 ×2 | 100 nF 50 V; 47 nF 50 V; 100 nF 50 V; 33 nF 50 V | listings only [?]; every net is ≤ 24 V | OK |

### 3.2 Polarity and pad numbering of polarised and multi-pin parts

| Ref | Part | Pad 1 / pad 2 in the netlist | Manufacturer marking | Footprint mark | Verdict |
|---|---|---|---|---|---|
| D1 | SMBJ20A | 1 = VBUS (K), 2 = GND (A) | cathode band | band line beside pad 1 | OK |
| D2 | 1N4148WS | 1 = PROT_CHG_G (K), 2 = PROT_CHG (A) | cathode band [V DS30097] | band beside pad 1 | OK, anode at the CHG pin as Fig 10-4 |
| D3 | MMSZ5246B | 1 = PROT_CHG_G (K), 2 = GND (A) | cathode band [V onsemi] | double line beside pad 1 | OK: clamps VGS at +16 V and −0.7 V |
| LED1 | 19-217/GHC | 1 = CHG_STAT (K), 2 = CHG_LED_A (A) | cathode mark [V Everlight p. 2] | arrow points to pad 1 | OK |
| Q1–Q3 | CSD175xx | see 2.5 | [V SLPS630, SLPS489A] | counter-clockwise numbering, pin 1 at the source row | OK |
| J1 | TYPE-C-31-M-12 | A5 = CC1, B5 = CC2, A4B9/B4A9 = VBUS_RAW, A1B12/B1A12 + shell = GND | [V HRO drawing] | pad order matches the 16-pin standard | OK |
| J3 | VH 2-pin | 1 = PACK+, 2 = PACK- | [?] keying | pad 1 square | OK if the harness follows it |
| J4 | XH 4-pin | 1 PACK-, 2 CELL1, 3 CELL2, 4 PACK+ | [?] | — | Order OK; nets: finding 1 |
| J2 | PH 2-pin | 1 = NTC, 2 = GND | [?] | pad 1 square | OK |

### 3.3 IC and MOSFET footprints against TI land patterns

| Part | TI land pattern | Supplier footprint | Stock KiCad 9 footprint |
|---|---|---|---|
| BQ25798 | RQM0029A (SLUSDV2C p. 149): 0.2 mm pads, side pads 0.6 mm long (17: 0.7, 18: 0.65, 19: 0.68) at x ±1.9 mm, top row 0.2 × 1.0 mm at y −1.7 mm, 4 L-shaped corner pads, no exposed pad | 0.22 mm wide; sides at ±1.95; side rows offset 0.02 mm; corner polygons fail DRC | `Package_DFN_QFN:Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm`: identical to TI's figures. **Use it.** |
| BQ7791501 | PW0024A (SLUSCU0L p. 54): 24 × 1.5 × 0.45 mm, rows 5.8 mm apart | 1.65 × 0.4 mm, rows 6.04 mm apart | `Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm` (1.475 × 0.4 mm, 5.725 mm): closer. Use it. |
| INA228 | DGS0010A (SLYS021A p. 46): 10 × 1.45 × 0.3 mm, rows 4.4 mm apart | 1.3 × 0.3 mm, rows 4.7 mm apart (heel 0.225 mm short) | `Package_SO:VSSOP-10_3x3mm_P0.5mm`: identical to TI. Use it. |
| TPS62933 | DRL0008A (SLUSEA4D p. 49): 8 × 0.67 × 0.3 mm, rows 1.48 mm apart | 0.68 × 0.28 mm, rows 1.28 mm apart (0.1 mm inward) | `Package_TO_SOT_SMD:SOT-583-8`: identical, and cites the TPS62933 datasheet. Use it. |
| CSD17581Q5A | SLPS630 7.2: overall 6.2…6.3 mm, drain land 4.9…5.0 × 4.46…4.56 mm, source pads 0.7…0.8 × 0.65…0.7 mm | source pads 1.2 × 0.58 mm, gap to drain 0.9 mm (TI 0.55), drain 4.4 × 4.6 mm | `Package_SON:VSONP-8-1EP_5x6_P1.27mm` (drawn from the same Q5A package): 6.3 mm overall, drain 4.995 × 4.51 mm, pads 0.7 × 0.7 mm. Use it, with the pin map changed to S = 1, G = 2, D = 3. |
| CSD17575Q3 | SLPS489A 7.2: source pads 0.5 × 0.63 mm, 0.56 mm gap, drain land 2.45 mm wide incl. fingers 0.41 mm | source pads 0.4 × 0.7 mm centred 0.17 mm further out; drain fingers 0.4 mm wide; exposed drain pad 2.45 × 1.9 mm matches | None. `VSON-8_3.3x3.3mm_P0.65mm_NexFET` is for the dual CSD87334Q3D. Redraw from TI 7.2, or keep (solderable). |

Other stock footprints that fit as they are: `Fuse:Fuse_Littelfuse-NANO2-451_453`,
`Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical`, `JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical`,
`JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal`, `Diode_SMD:D_SMB`, `D_SOD-323`, `D_SOD-123`,
`LED_SMD:LED_0603_1608Metric`. For the 2512 sense resistor use YAGEO's own land pattern (Table 6).

---

## 4. System questions

### 4.1 Restart after a protector trip

**What the protector needs.** After OCD1, OCD2 or SCD, the BQ7791501 recovers only on load removal: LD below VLDT
(1.25…1.35 V) for tLD_DEG (1…2.3 ms) [V SLUSCU0L Table 6-2, 9.3.2.4–9.3.2.7, 8.5]. During
the fault, LD is pulled to VSS through RLD_INT (200 kΩ typ, no limits) [V 8.5, 9.3.2.10].
With RLD = 470 kΩ, LD = 0.30 × V(GND − PACK-) [E]. Recovery therefore needs V(GND − PACK-) below
about 4.2 V.

**What holds GND up.** With both FETs off, GND is connected to PACK- only through RLD + RLD_INT (670 kΩ),
through the 16 V zener's forward diode and RCHG (about 1 MΩ to the CHG pin, which is clamped to
VSS when off), and through the DSG FET's leakage (≤ 1 µA [V SLPS630]). In parallel that is about
400 kΩ [E]. To keep GND below 4.2 V, everything from PACK+ to GND must draw less than about
10 µA while it has 8 V or more across it [E].

The loads draw far more:

- the BQ25798's battery current, 17 µA typ at 8 V [V SLUSDV2C 6.5 IQ_BAT_ON];
- the INA228 VBUS pin, 1 MΩ while powered [V SLYS021A 6.5];
- the two TPS62933s, 12 µA IQ each while enabled [V SLUSEA4D 8.5];
- the supervisor, mA.

So the load side collapses until it draws only about 10…30 µA. That happens near the regulators'
UVLO (3.1…3.8 V [V 8.5]), so V(GND − PACK-) ≈ 6…9 V and LD ≈ 1.8…2.8 V: "load present" [E].
The pack stays off. The leakage through the pull-down paths (about 20 µA) slowly recharges VSYS,
so the always-on regulator and the supervisor may brown-out-cycle every several seconds [E].
The supervisor's brown-out reset must tolerate that.

**What the charger does.** With no input source, below VBAT_UVLO the BQ25798 turns off its I2C
[V 6.5]. The BATFET turns off below "battery depletion" (not quantified, 7.3.8.2), but its body
diode still feeds SYS. The datasheet does not say what SDRV does when the IC loses its supply [?].
Plugging in a source fixes the trip, and TI designs for this:

- 7.3.6 describes operation with an "open pack protector";
- 7.3.9.2: trickle and pre-charge drive BAT "as it tries to close the battery pack protector FET".

With VBUS present the ship FET is on (SDRV_CTRL = 00 [V 7.3.12]). The pre-charge or trickle
current has no return path, so BAT-to-GND rises to about SYS, 9.2 V [V 6.5 VSYSMIN_REG_ACC].
That puts GND at most 12.6 − 9.2 = 3.4 V above PACK-, so LD ≤ 1.0 V [E] and the protector
recovers within milliseconds. This matches SLUSCU0L 10.2.2.1: "Recovery by connecting the charger
is acceptable."

UV behaves the same way: it needs the cells above 3.2 V *and* load removal [V Table 9-5], and
while charging GND sits about one diode drop below PACK-, so LD reads "removed". In practice UV
always needs the charger.

**Conclusion.** The robot does not restart by itself after OCD or SCD. It restarts when USB-C power is applied or the pack is
re-plugged. OCC behaves differently: it recovers on load *detection* [V Table 6-2], which the
permanently connected loads provide as soon as no charger holds GND down.

**Smallest reliable fix, by cost:**

1. *No hardware change (recommended).* Accept charger recovery and make sure the dock supplies
   VBUS. Set the INA228 shunt over-limit alert (SOVL, SLYS021A 7.3) to about 6 A on `MON_ALERT`,
   and have the supervisor shed motor and fan load at once. The protector then trips only on a
   real short, where staying off until someone docks the robot is the safe outcome. Bench test: trip SCD on a
   full pack (12.6 V), plug a 5 V source, confirm recovery.
   *Correction 2026-12-05 (board review):* 5 A or below, not about 6 A. All of the discharge
   current flows through the BQ25798's battery switch, rated 6 A RMS continuous and 10 A for up
   to 1 s (SLUSDV2C 6.3, IBAT); an alert at 6 A would let the load sit at that rating. `SPEC.md`
   carries the new figure.
2. *Self-restart without a charger.* No orderable BQ77915 variant has timer-only recovery. TI lists
   tCD_REC 250/500 ms options (8.5) but refers custom configurations to TI (10.2.2.1 step 4).
   TI BQ76905 (SLUSE97, 7.6.3) offers programmed-delay recovery with a retry limit ("Current
   Protection Latch"). It needs OTP or I2C configuration referenced to PACK-, so it is a redesign.
   I would not build an RC retry timer on LD without TI's backing.

### 4.2 First connection and cold start

**Pack plugged in, no charger:**

1. VDD rises through 1 kΩ/1 µF (1 ms) above VPOR (4 V max).
2. Both drivers are held off for 5 ms, plus the CTRC/CTRD deglitch (8 ms).
3. DSG turns on unless a fault is present. The device assumes OV at POR, so CHG stays off for the
   OV delay (0.8…1.4 s) [V SLUSCU0L 9.4.1.1, 8.5]. Discharge current meanwhile flows through the
   CHG FET's body diode, and the state comparator turns the CHG FET on above 0.47 A [V Table 9-6].
   Open-wire and UV checks complete over the next 1…4.5 s.
4. GND now sits near PACK-. BATP, which is always connected through 100 Ω, powers the BQ25798.
   After about 20 ms its BATFET turns on, and the ship FET is commanded on by default (SDRV_CTRL = 00,
   SFET_PRESENT = 0 only locks that) [V SLUSDV2C 7.3.3, 7.3.12, REG11, REG14].
5. The SDRV charge pump gives 100 nA at about 50 % duty in battery-only mode [V 7.3.12]. Q1's gate
   charge (Qg 23 nC at 4.5 V, Qg(th) 4.6 nC [V SLPS489A]) therefore takes about 0.05…0.1 s to reach
   threshold and 0.2…0.5 s to full enhancement [E]. Q1 is a slow soft-start for the board.
6. VSYS rises. The always-on TPS62933 starts above 3.6 V UVLO with a 4.8 ms soft start, and
   `+3V3_AON` comes up. The switched rail stays off (EN pulled down).

**Inrush against SCD.** VSYS carries 9 × 10 µF + 3 × 100 nF = 90.3 µF nominal (C2, C3, C19–C23,
C40, C41 and C4, C24, C42). BAT_IC adds 2 × 10 µF. Effective at 12.6 V that is about 40 µF in all [E,
DC-bias curve].

Worst case: Q1 already on and the caps empty when DSG closes. The path resistance is about 0.14 Ω
(cells about 90 mΩ, RSNS 4, two FETs 7, shunt 5, Q1 3, BATFET 11, connectors and wire about 20;
cell and connector figures not verified). That gives a peak near 90 A with τ ≈ 6 µs. The current
stays above SCD's 24 A minimum for about 8 µs, against tSCD ≥ 528 µs [V 8.5]. No trip [E]; the
filtered detection (9.3.7.1) adds margin.

With future bulk capacitance the margin holds up to roughly 2 mF in total (τ < 400 µs) [E]. At first
connection the slow Q1 ramp keeps the inrush far lower still.

**Charger plugged in, pack missing.** The NTC is in the pack harness, so TS is open, reads "cold", and charging is disabled.
SYS is regulated to VSYSMIN (9.2 V), BAT is held near 2.5 V [V 7.3.6 case 1], and the supervisor
runs from USB.

**Charger plugged in, pack after a UV trip** (CHG on, DSG off):

- Pre-charge at 120 mA (VBAT < VBAT_LOWV, about 72 % of 12.6 V) flows through the DSG body diode,
  about 0.1 W [E]. The state comparator does not engage below 0.47 A.
- UV recovers once every cell is above 3.2 V and LD reads "removed", which it does because charging
  pulls GND below PACK-.
- Fast charge then starts [V SLUSDV2C Table 7-10; SLUSCU0L Table 9-5].

**Charger plugged in, pack below about 1 V per cell.** VDD is below VSHUT, the protector is in SHUTDOWN, and charging is inhibited
[V 9.3.14]. That is the safe outcome for an over-discharged pack.

### 4.3 USB-C input current

**What the Type-C specification allows** (from memory; I could not reach the USB-IF document). This is
USB Type-C Cable and Connector Specification, Release 2.x, §4.6.2 "Sink power" and the vRd table.

A sink with Rd only that does not read CC may draw only Default USB power. Under USB 2.0 that is
500 mA (strictly 100 mA until configured, which this port can never be); under USB 3.x it is 900 mA.
It may draw 1.5 A or 3.0 A only after it sees vRd-1.5 (0.70…1.16 V) or vRd-3.0 (1.31…2.04 V) on
the active CC pin. Default advertisement shows 0.25…0.61 V.

**What the BQ25798 does at plug-in** [V SLUSDV2C 7.3.4]:

- POR, then the poor-source test at 10 mA, then ILIM_HIZ is read, then D+/D- detection, then
  VINDPM = VBUS0 − 0.7 V (4.3 V for a 5.0 V source).
- With D+/D- open, the datasheet does not say whether detection ends at SDP (500 mA) or "unknown
  adapter" (3 A, Table 7-4) [?].
- Either way IINDPM is clamped by ILIM_HIZ. The present 47 k/100 k divider gives 0.680 × REGN =
  3.13…3.40 V at VBUS 5 V (REGN 4.6…5.0 V [V 6.5]), i.e. a 2.66…3.0 A clamp (Eq. 1).
- On a source good for only 0.5 A the charger draws until VBUS falls to 4.3 V, then regulates
  there. The source sits in current limit for hours, or trips and retries.

**Hardware default.** 100 kΩ from REGN and 38.3 kΩ to GND: 1.27…1.39 V, a clamp of 0.34…0.48 A at
5 V input [E, Eq. 1]. Above 1.08 V the 100 mA floor of 7.3.4.3 does not apply. A dead supervisor
then charges at about 1.7…2.4 W, about 0.13…0.18 A into the pack (a full charge in roughly 17…23 h),
and no source is overloaded. The divider draws 36 µA from REGN, only while VBUS is present.

**Firmware, when alive:**

1. Read CC1/CC2 by ADC and classify Default / 1.5 A / 3.0 A.
2. Write EN_EXTILIM = 0 and IINDPM to the advertised current (EN_EXTILIM and IINDPM are reset only by
   REG_RST, not by the watchdog [V REG14, REG06]).
3. When VBUS disappears (INT), write EN_EXTILIM = 1 again so the next plug-in starts from the
   hardware clamp.
4. Optionally enable ICO, and set AUTO_INDET_EN = 0 if D+/D- stay open.

Residual risk: if the firmware dies between steps 2 and 3, the next source is not clamped.

**CC1/CC2 to the supervisor.** Directly, the level is right (≤ 2.04 V). Add protection against a
CC-to-VBUS short (adjacent pins A4/A5; up to 20 V from a faulty source): about 100 kΩ in series at
the MCU pin, giving 0.16 mA injection at 20 V [E], plus an ESD diode at the connector. No divider.
Keep the added capacitance on CC to a few hundred pF.

### 4.4 The surge clamp

**Range the port should survive.** Steady 0…21 V: a faulty source stuck at 20 V PD +5 %. A
compliant source never gives this Rd-only sink more than 5 V. Plus hot-plug ringing up to about 2 ×
the source voltage on long cables; the 2 Ω/2.2 µF snubber [V SLUSDV2C Fig 8-1 note 1] already damps
that.

The BQ25798 tolerates VBUS up to 30 V absolute maximum (converter not switching) and stops
switching at VBUS_OVP 25.2…26.2 V [V 6.1, 6.5].

**SMBJ20A** [V Littelfuse rev. 06/03/20]:

- It begins to conduct at 22.2 V (VBR min), so a legitimate 24 V input, the charger's own operating
  maximum, would overheat it.
- At its rated 18.6 A (10/1000 µs) it clamps at 32.4 V, above 30 V.
- Linear interpolation puts the clamp under 30 V only below about 13 A [E].

**Recommended: TI TVS2200** [V SLVSED5C]:

- VRWM 22 V; VBR 24.6…27.6 V at 1 mA.
- VCLAMP 27.7 V max at 24 A and 28.0 V max at 40 A (8/20 µs); 28.35 V max at 35 A from VRWM at
  125 °C. All below 30 V.
- IPP 40 A (8/20 µs), 5 A (10/1000 µs); leakage 62 nA max at 22 V, 27 °C.
- USB Type-C VBUS is a listed application. Package DRV, 2 × 2 mm SON-6.
- Fast plug-in edges above 2.5 V/µs make it conduct briefly; TI states this is harmless unless it
  repeats constantly (8.5.3).

TVS2700 (27 V stand-off) clamps at 34.1 V max [V SLVSED6A], too high for the charger.

Place the TVS on the charger side of the fuse, as now. A sustained source above about 25 V then
fails the TVS short and opens the 5 A fuse if the source can deliver the current, which is a
fail-safe outcome.

**If the 12 V vehicle input** mentioned in `docs/ELECTRONICS.md` is ever wired straight to VBUS,
none of this is enough. Load dump and reverse battery need a dedicated front end (surge stopper or
ideal diode with OVP).

### 4.5 Low-side protection and a shared ground

**Charge path.** Charger BAT → Q1 → INA228 shunt → PACK+ → cells → PACK- → RSNS → DSG FET (source
to drain) → CHG FET → GND. The protector sees charge as positive SRP − SRN [V Table 7-1].

The BQ25798 measures BATP against system GND, so it sees the protector-path drop: at 1.5 A charge
about 17 mV in RSNS + FETs plus 7.5 mV in the INA228 shunt. The cells therefore end slightly below
the set VREG. That is harmless [E].

**CHG FET opening while charging.**

- *OV* (one cell above 4.25 V for 1 s) is possible with the 12.6 V hardware default and an imbalanced
  pack; with firmware at 12.3 V it is unlikely. CHG opens and BAT-to-GND rises only to BATOVP
  (13.1 V), so GND drops at most about 0.6 V below PACK-. The charger hiccups at BATOVP
  [V SLUSDV2C 7.3.13.1.6], VBUS still powers the system, and charging resumes after OV recovers
  (4.05 V).
- *OCC* (4…6 A for 10 ms): the charger cannot produce it. Charge current is regulated to 1 A
  (default) or 1.5 A (firmware). From 5 V at 3 A the input is about 15 W, which is at most 1.2 A
  into the pack [E]. A load step on VSYS is absorbed by the charge-current loop well inside 10 ms
  [E]. OCC could come from a firmware ICHG above 4 A or from regenerative braking (finding 16).
- Below VSS the CHG pin "follows" the gate network [V 10.1.1.1, Fig 10-2]. The 1N4148WS and
  3.3 MΩ keep the gate off. Q3 and the LD diode are needed only below −30 V [V 10.1.1.2], and this
  board stays above about −5 V [E].

**References to PACK- vs GND.** Correct as built:

- On PACK- (= VSS): VSS, VC0 filter, CVDD, CAVDD, CIN, the CS caps, ROCD, RTS, CCFG, CBI, CTRC,
  CTRD.
- On GND: RLD, RGS_CHG and the zener anode (CHG FET source).
- On PROT_SNS_OUT: RGS_DSG (DSG FET source).

Nothing else sits on PACK-.

**Charger NTC.** The thermistor is referenced to system GND but taped to a cell whose can sits at up
to 8.4 V above PACK-. If a lead's insulation wears through, TS (6 V absolute maximum
[V SLUSDV2C 6.1]) sees cell voltage. Use a sleeved, insulated NTC and route its leads away from
cell edges.

**USB shell to GND.** Fine. When the protector is open, GND floats relative to the cells, but
nothing on the pack side is earth-referenced.

### 4.6 The protector's temperature input

**Unused-input rule.** SLUSCU0L Table 7-1: "Connect a 10-kΩ resistor to the VSS pin if the function is not used". With the
10 kΩ pull-up kept, TS sits at 50 % of VTB, between OTD (18.22 %), OTC (29.38 %), UTC (73.18 %) and
UTD (87.14 %) [V 8.5]. This is correct: without the pull-up TS would read 0 % = "hot" and trip
OTD.

**VTB current.** Not specified, and the datasheet does not say whether VTB is pulsed. A continuous
20 kΩ load would cost about 100…150 µA [E], which cannot coexist with ICC = 8 µA typ [V 8.5]. So it
is probably duty-cycled [E]. Measure it.

**Second thermistor.** Worth it for a reliability-first design.

- It gives a hardware discharge cut-off at 70 °C (OTD) and a charge window (OTC 50 °C, UTC 0 °C),
  independent of the charger and the firmware. Today nothing stops discharge of an overheating pack.
- Use a 103AT-type NTC (B 3435 K) so the -01 thresholds hold. With the 3977 K Vishay part the
  same ratios trip at about 63 °C OTD, 46 °C OTC and 4 °C UTC [E from Vishay 29049 table].
- TS is referenced to VSS. Tie the NTC's low end to the stack's negative tab inside the pack: one
  extra wire, or a third pin on the NTC connector.

### 4.7 Battery drain budget

Assumptions:

- Pack at 11.1…12.6 V; typical values at 25 °C.
- 3.0 Ah to empty; months of 730 h.
- The supervisor is not on this board. I assume 3 mA at 3.3 V while awake ("a few mA",
  `docs/ELECTRONICS.md`, not verified).
- Always-on regulator about 85 % efficient at a few mA [E].

| Item | On, idle (supervisor awake, nothing moving) | Ship mode (SDRV_CTRL = 10) | Shutdown (SDRV_CTRL = 01) | Source |
|---|---|---|---|---|
| BQ7791501 IC | 8 µA (15 max) | 8 µA | 8 µA | [V 8.5 ICC] |
| DSG gate: VFETON across RGS_DSG 1 MΩ | 11…14 µA | 11…14 µA | 11…14 µA | [E from V 8.5 VFETON] |
| CHG gate: (VFETON − 0.7 V) / 3.3 MΩ | 3…4 µA | 3…4 µA | 3…4 µA | [E] |
| PRES pull-up, zener leakage | < 0.2 µA | < 0.2 µA | < 0.2 µA | [V Fig 8-1; onsemi IR 0.1 µA at 12 V] |
| VTB / TS divider | [?] (pulsed?) | [?] | [?] | finding 14 |
| BQ25798 | 17 µA (24 max), ADC off | 11 µA (16 max) | 0.5 µA (0.7 max) | [V 6.5 IQ_BAT_ON / IQ_BAT_OFF / ISD_BAT] |
| Ship FET Q1 leakage | — | ≤ 1 µA | ≤ 1 µA | [V SLPS489A IDSS at 24 V] |
| INA228 VBUS pin | 12.6 µA (active) | 0…12.6 µA, unpowered, not specified | same | [V 6.5; ?] |
| INA228 supply (3.3 V) | 640 µA → ≈ 0.22 mA from pack | 0 | 0 | [V 6.5 IQ] |
| FB divider of the always-on regulator, 80 µA at 3.3 V | ≈ 28 µA from pack | 0 | 0 | [E] |
| Switched regulator off: ISHDN + EN pull-up | 2…3 µA | 0 | 0 | [V SLUSEA4D 8.5] |
| Pull-ups (I2C, INT, ALERT, STAT), LED | 0 (idle high; REGN off) | 0 | 0 | [E] |
| Supervisor (assumed 3 mA at 3.3 V) | ≈ 1.0 mA from pack | 0 | 0 | [?] |
| **Total** | **≈ 1.35 mA** (≈ 0.31 mA without the supervisor) | **≈ 33…51 µA** | **≈ 23…40 µA** | |
| **3.0 Ah lasts** | **≈ 3 months** (≈ 13 months without the supervisor) | **≈ 80…125 months (7…10 years)** | **≈ 100…180 months (8…15 years)** | |
| **Biggest item** | supervisor; then INA228 supply | protector with its gate resistors (≈ 23 µA) | protector with its gate resistors | |

*Correction 2026-12-05 (board review; the table above is left as it was written).* Two always-on
dividers were missing from the "On, idle" column:

- the motor drivers' current-reference divider (15 k + 10 k on `+3V3_AON`, `motor_drive.ato`):
  132 µA at 3.3 V, about 46 µA from the pack (11.1 V, 85 %) all the time. **Now switched:** since
  2026-12-05 its top is fed from supervisor pin PA8 (`MOT_VREF_EN`), so it draws only while a
  motor may run; 0 when idle.
- the battery-voltage divider `VSYS_SNS` (1.0 M + 270 k from VSYS, `main.ato`): 12.6 V / 1.27 M =
  9.9 µA (8.7 µA at 11.1 V) straight from the pack whenever VSYS is up. **Remains.** It is 0 in
  ship mode and shutdown (VSYS is then off).

With the reference divider switched, the idle total grows by the 9.9 µA only: ≈ 1.36 mA (≈ 0.32 mA
without the supervisor); the ship-mode and shutdown columns do not change.

In ship mode and shutdown, the electronics drain less than a typical Li-ion cell's own
self-discharge of a few percent per month [E, general knowledge]. In practice that sets the shelf
life.

To halve the idle figure:

- run the INA228 in triggered mode, or shut it down between readings (saves about 0.22 mA);
- keep the BQ25798 ADC off on battery (540 µA if on [V 6.5]).

Firmware should enter shutdown mode at about 3.3 V per cell. From there the remaining charge (about
10 %) lasts more than a year against 25 µA before UV at 2.8 V [E]. If UV is reached, the protector
still draws about 10…25 µA (ICFAULT plus the gate path), and months later the cells over-discharge.

### 4.8 What is missing for a complete power side

- **Pack fuse:** finding 3.
- **Reverse pack connection.** Nothing protects against it. The VH/XH headers prevent wrong mating
  [? keying not read], not a mis-crimped harness. A reversed pack puts −12.6 V on BQ77915 VDD
  (absolute minimum −0.3 V) and on BQ25798 BAT/BATP (−0.3 V), destroying both. The cheapest
  defence is a checked harness and a polarity test before first connection. A series P-FET costs
  drop and parts. Owner's call.
- **VSYS bulk** for motors: finding 12. The branch fuses for fan and motors are planned in
  `docs/ELECTRONICS.md`.
- **Test points:** finding 12.
- **ESD on CC lines:** finding 10.
- **Supervisor load shedding** from `MON_ALERT`: 4.1.
- **Datasheet items nobody fitted.** None found missing on the IC pins. Every pin is accounted for
  in section 2.

---

## 5. Decisions for the owner

1. **Behaviour after a short or overload trip.**
   - (a) Stay off until docked (no hardware change), plus supervisor load shedding below OCD1.
   - (b) Change the protector for one with timed retry and a retry limit (e.g. BQ76905, configured
     by OTP).

   *Recommendation: (a), bench-tested as in 4.1.*
2. **Pack fuse rating and place.**
   - (a) In the pack, between the cells and the VH connector.
   - (b) On the board at J3.

   *Recommendation: (a), about 15 A, chosen from its time-current curve so that 18 A for 205 ms
   does not open it.*
3. **Hardware input-current default.**
   - (a) 0.5 A, firmware lifts it per CC.
   - (b) 1.5 A.
   - (c) Keep 3 A.

   *Recommendation: (a).*
4. **D+/D- at the charger.**
   - (a) Route the receptacle's D+/D- to the BQ25798 for BC1.2 detection.
   - (b) Leave open and set AUTO_INDET_EN = 0 in firmware.

   *Recommendation: (a). It costs two traces and makes the hardware default correct for legacy
   chargers too.*
5. **Surge clamp.**
   - (a) TVS2200.
   - (b) Keep SMBJ20A and accept the 22 V upper limit and the 32 V clamp.

   *Recommendation: (a).*
6. **Second thermistor on the protector.** Yes or no. *Recommendation: yes, 103AT, low end tied
   in the pack.*
7. **Reverse-polarity protection for the pack.** Harness discipline or a series P-FET.
   *Recommendation: harness discipline plus a polarity check, given the fuse.*
8. **RGS_DSG 1 MΩ or 10 MΩ.** About 10 µA of shelf drain against TI's recommended value.
   *Recommendation: keep 1 MΩ.*
9. **Undervoltage lock-out on the always-on regulator.** An EN divider, e.g. TI's
   example: start 8 V, stop 7 V [V SLUSEA4D 10.2.2.6; the datasheet's values are 511 k/80.7 k]. It prevents brown-out cycling of the
   supervisor in the tripped state and while Q1 ramps, and costs about 20 µA only while VSYS is
   up. *Recommendation: fit it if the supervisor's brown-out behaviour is not proven.*
10. **Vehicle 12 V input.** If wanted, it needs its own front end. Not part of this port.

---

## 6. What I could not check

- **Protector unknowns.** Whether VTB is pulsed, and the protector's real idle current on the board
  (finding 14). Whether HIBERNATE entry clears a latched OCD/SCD fault: the text of 9.3.5 and the
  state diagram of Figure 9-15 disagree. It is not usable here anyway, because PRES is tied high.
- **Charger unknowns.** What the BQ25798 reports with D+/D- open. Whether a later change of the
  ILIM_HIZ voltage takes effect after POR: 7.3.4.3 says it is read at POR. What SDRV does when
  the IC loses its supply. The recovery sequence in 4.1 is my reading of both datasheets and needs
  a bench test.
- **INA228 unpowered.** Leakage of its VBUS and IN± pins when VS = 0 (ship and shutdown modes).
- **USB specification.** The Type-C clauses and vRd thresholds in 4.3 are from memory; I could not
  reach the USB-IF document.
- **Documents not obtained or not matching:**
  - Littelfuse's current SMBJ datasheet (the 2020 revision was used);
  - YAGEO's plain PA (non-automotive) sheet;
  - a Coilank document naming APS0650M4R7A;
  - UNI-ROYAL's 0603WAF datasheet: resistor ratings and TCR from listings only;
  - Samsung DC-bias data for CL31A226KAH, CL31B225KBH, CL10B105KA8, CL05B104KB54, and for the
    exact NNNE suffix of CL31A106KAH (curve read from NNNF);
  - JST keying and pin-1 drawings;
  - fuse temperature derating.
- **Estimates not measured.** Cell internal resistance and connector resistance in the inrush
  estimate. The supervisor's current. Li-ion self-discharge.
- **Footprints.** I compared pad positions and sizes only; I did not check solder-paste
  apertures, solder mask or courtyards.

Reviewer: Claude (independent check)

---

## 7. Changes made after the review

Applied to `protector.ato`, `charge_input.ato`, `main.ato`, `monitor.ato`, `parts/`. Checked by: `ato build` (two builds after adding nets, also with the network blocked), a comparison of the old and new
`netlist.md` by atopile address and pin function (only the differences below, nothing else), `kicad-cli pcb drc` before and after. The decisions of section 5 that are still open were not touched
(ILIM_HIZ divider, the protector's temperature input, pack fuse, reverse polarity, gate resistors).

- **Finding 1, sense leads.** `J4.4` is now net `PACK+_SNS` (to `RIN3` only) and `J4.1` is `PACK-_SNS` (to `RIN0` only); VDD (RVDD), PRES (RHIB), VSS and the other returns stay on `PACK+` and `PACK-`.
  Checked against BQ77915 SLUSCU0L Figure 9-11 (page 28): every RIN starts at the cell stack's own end taps while RVDD and RHIB hang on PACK+ and the VSS/CIN returns on PACK-, so nothing else has to move.
  Netlist: `PACK+_SNS` = J4.4, R29.1; `PACK-_SNS` = J4.1, R26.1; `PACK+` lost J4.4 and R29.1, `PACK-` lost J4.1 and R26.1.
- **Findings 4, 5, 8, footprints.** Stock KiCad 9 files copied into the part folders and unchanged (`cmp`): `Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm` (BQ25798), `USB_C_Receptacle_HRO_TYPE-C-31-M-12`,
  `TSSOP-24_4.4x7.8mm_P0.65mm` (BQ7791501), `VSSOP-10_3x3mm_P0.5mm` (INA228), `SOT-583-8` (TPS62933, two), `VSONP-8-1EP_5x6_P1.27mm` (CSD17581Q5A, two). Pad names equal the pin numbers for the first four ICs.
  The CSD pin map is now S = 1, G = 2, D = 3; the USB-C map is A1/B12/B1/A12 = GND, A4/B9/B4/A9 = VBUS, A5 CC1, B5 CC2, A6/B6 D+, A7/B7 D-, A8/B8 SBU, S1 = shell.
  Each stock footprint was fitted to the supplier's pad pattern as a pure rotation (no mirror), largest pad-centre mismatch 0.4 mm, so each function is on the same physical pad; the netlist comparison shows no net change on any function of these parts.
  CSD17575Q3 keeps the supplier's footprint (no stock match). DRC: the padstack, annular-width and clearance errors on U2 and J1 are gone (table below). `NOTES.md`, "Stock KiCad footprints", says what survives rebuilds
  (the edited part files do) and what atopile does to footprints already on the board (swaps in place if only same-named pads; crashes or stops otherwise; the five affected footprints were removed and re-placed).
- **Finding 7, surge clamp.** `SMBJ20A` replaced by TI `TVS2200DRVR` (WSON-6 2 x 2 mm, DRV; SLVSED5C). All three IN pins to VBUS (after the fuse), the three GND pins and the exposed pad to GND, as Table 6-1 and Figure 9-1 (Section 9.2).
  Figures (Section 7.6): VRWM 22 V, VBR 24.6 / 25.9 / 27.6 V at 1 mA, VCLAMP 27.7 V max at 24 A and 28 V max at 40 A (8/20 us), 28.35 V max at 35 A from VRWM at 125 C, against the BQ25798's 30 V absolute maximum: 2 V margin at 40 A. Fuse F1 stays between receptacle and clamp. Part folder `Littelfuse_SMBJ20A` removed.
- **Finding 10, CC pins.** An ESD diode on each CC line at the connector (`PESD24VS1UB,115`, Nexperia, SOD-523, unidirectional, VRWM 24 V, 23 pF, 1 nA: supplier-listing figures, the Nexperia datasheet could not be downloaded here, so they are not verified against it)
  and 100 kohm from each CC line to the new nets `CC1_SNS` and `CC2_SNS`; the 5.1 kohm pull-downs stay on CC1/CC2. The TI ESD751DYAR (VRWM 24 V, 1.6 pF typ, 50 nA max leakage, SLVSH10C Figure 8-1 shows it on CC1/CC2) is the better part but the part service has no entry for it.
  Effect on Rd: the diode's leakage (1 nA listed; even 1 uA would be 5 mV across 5.1 kohm) is negligible. The 100 kohm branch lowers Rd from 5.1 k to 4.85 k at worst (supervisor input held at 0 V), 5.076 k with a 1 Mohm input:
  with the default / 1.5 A / 3.0 A source currents (80 / 180 / 330 uA, from memory [?]) CC reads 0.388 / 0.873 / 1.60 V at worst, inside the bands 0.25...0.61 / 0.70...1.16 / 1.31...2.04 V; with a high-impedance input 0.407 / 0.914 / 1.67 V.
  At the supervisor: input leakage times 100 kohm is the error (50 nA gives 5 mV); an ADC needs a sampling time that suits 100 kohm (or a few nF on `CCx_SNS`, not fitted).
- **Finding 12, test pads.** 14 pads `TP1`..`TP14` (stock `TestPoint_Pad_1.5x1.5mm`, hand-made `TestPointPad` in `parts/parts.ato`, prefix `TP`) on PACK+, PACK-, GND (two), BAT, VSYS, VBUS, +3V3_AON, +3V3_VIS, SDA, SCL, NTC, CHG_INT, MON_ALERT, as the task listed
  (the review's own list in finding 12 also names CELL1, CELL2, PROT_DSG_G, PROT_CHG_G, PROT_LD, CHG_SDRV; those were not added). The round `TestPoint_Pad_D1.5mm` crashes atopile 0.15.9 (silk is a circle only), so the square one is used.
- **Tidy.** The comment in `monitor.ato` on the shunt's designator prefix now says the trait in the part file sets it.

Netlist differences old to new (all intended): D1 SMBJ20A -> TVS2200 (K/A -> IN/GND); new D4, D5 (ESD), R44, R45 (100 k), TP1..TP14; the four pads of finding 1 above; nothing else.
DRC (violations by type, before / after): padstack_invalid 4 / 0, annular_width 2 / 0, padstack 2 / 0, clearance 1 / 0, lib_footprint_mismatch 1 / 1 (now J1; the board copy carries atopile's property fields, cosmetic), silk_overlap 145 / 168,
silk_over_copper 69 / 78, silk_edge_clearance 5 / 6 (more reference texts in the holding rows), unconnected items 233 / 256 (more pads and nets; nothing is routed).
- **Finding 6, input-current limit (changed afterwards).** ILIM_HIZ divider is now 100 kohm from REGN and 36.5 kohm to GND (`UNI-ROYAL 0603WAF3652T5E`, C23029), not the 38.3 kohm suggested above: with 1 % resistors and REGN 5.0 V (SLUSDV2C 6.5) 38.3 k can reach 0.506 A at 5 V in (0.56 A with the +/-1.5 uA pin leakage), 36.5 k stays at 0.22 .. 0.50 A in every corner (nominal 0.35 A); the pin is never below 1.17 V, against 1.0 V resume / 0.75 V stop (7.3.4.3) and the 1.08 V "100 mA" level. Netlist: R of rilim_bot 100 k -> 36.5 k, R of rilim_top 47 k -> 100 k. Firmware lifts it with EN_EXTILIM = 0 and IINDPM.
- **Finding 10, CC ESD diodes (changed afterwards).** The Nexperia manufacturer's data sheet could not be downloaded (nexperia.com answered 403 to every request), so PESD24VS1UB,115 was not accepted and was replaced by TI ESD2CAN24DBZRQ1 (SLVSFW5D, rev. March 2026, read): one SOT-23 with two bidirectional channels, VRWM +/-24 V, VBR 25.5 .. 35.5 V at 10 mA, VCLAMP 37 V max at 5.7 A (8/20 us), leakage 50 nA max at +/-24 V, 3 pF typ (5 pF max). One part (D4) replaces D4 and D5: CC1 on pin 1, CC2 on pin 2, GND on pin 3.

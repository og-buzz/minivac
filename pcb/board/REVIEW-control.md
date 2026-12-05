# Main board, control side: independent review

Date: 2026-12-03. Scope: the control side of the merged board in this folder (`supervisor.ato`,
`motor_drive.ato`, `sensing.ato`, `vision_fan.ato`, `regulator_5v.ato`, how `main.ato` joins them) and
the power-side items that changed since `REVIEW-power.md` (XT30 pack connector, 47 kΩ CC sense
resistors, 3.3 kΩ main I2C pull-ups, the switched 5 V rail). Every pad-to-net statement below is
taken from `netlist.md` (287 components, 214 nets), which was generated from the built board.
Nothing in the design was changed by this review.

**Note added 2026-12-04 (layout stage 6), not part of the review.** Two things this review describes have changed since:
`MUX_RST` moved from pin 33 (PB13) to pin 55 (PD5) of the supervisor, and the two test pads of the I2C switch's spare channel 7
(SD7/SC7, `MUX7_SDA`, `MUX7_SCL`) were taken out. Where the review names PB13 as MUX_RST's pin (finding 17, the pin table in 4.1, the
paragraph on RESET in 4.4) it describes the board before that; the places are marked. By the review's own pin table the ROM bootloader
does not drive or pull PD5, so on the new pin MUX_RST is held low in reset and in the bootloader by its 470 kΩ pull-down alone (before,
the bootloader's pull-down on PB13 did the same besides). That consequence was drawn from the table below, not checked against ST's
documents again. The pin table's rows 37, 42, 55 and 56 were already out of date (DBG_TX and DBG_RX moved to PA9 and PA10 after
finding 10); `netlist.md` is the current pin list.

Marks used throughout:

- **[V]** verified in the manufacturer's document named (document number, section, table or figure).
- **[E]** my estimate or arithmetic from verified figures, or a reading of a graph.
- **[?]** not checked, or not checkable from the documents I had.

Documents used (all fetched or re-read for this review; none is kept in the repository):

| Part | Document | How obtained |
|---|---|---|
| STM32G0B1RET6 | ST DS13560 Rev 6 (Feb 2026); RM0444 Rev 6 (Dec 2024); AN2606 Rev 71 (Nov 2026) | st.com |
| DRV8231A | TI SLVSFZ8A (rev. Jan 2026) | ti.com |
| TPS22917 | TI SLVSDW8B (rev. Dec 2021) | ti.com |
| TCA9548A | TI SCPS207H (rev. Sep 2024) | ti.com |
| LSM6DSV | ST DS13476 Rev 5 (Aug 2023) | st.com |
| LPS27HHW | ST DocID032730 Rev 1 (Jul 2019) | st.com |
| TPD4E001 | TI SLLS682P (rev. Jan 2025) | ti.com |
| SN74LVC1G17 | TI SCES351Y (rev. Oct 2025) | ti.com |
| TPS62933 | TI SLUSEA4D (rev. Aug 2022) | ti.com |
| ESD2CAN24-Q1 | TI SLVSFW5D (rev. Mar 2026) | ti.com |
| DRV5032 (on the bumper leads) | TI SLVSDC7H | ti.com |
| AO3400A | Alpha & Omega, Rev 3.1, Jul 2023 | aosmd.com |
| 1N4148WS | Diodes Inc. DS30097 Rev 28-2, Sep 2024 | maker's PDF, distributor copy |
| SS14 | MDD (Microdiode) SS12 thru SS1200, Rev 2025A5 | maker's PDF, distributor copy |
| KT-0603R | Hubei KENTO spec. Rev A.0, 2018-12-06 | maker's PDF, distributor copy |
| MLT-8530 | Jiangsu Huaneng "Specification for Electro-Magnetic Buzzer (SMD Type)", 2017-05-22 | maker's PDF, distributor copy |
| 0451005.MRL, 0452005.MRL | Littelfuse 451/453 rev. 12/19/13; 452/454 rev. Nov 2008 | maker's PDFs, distributor copies (littelfuse.com refused) |
| EMVE250ARA101MF80G | Nippon Chemi-Con MVE series, CAT. No. E1001X 2023 | maker's catalogue, distributor copy |
| EEH-ZA1E101XP (proposed) | Panasonic ZA type, 2017-11-07; Chemi-Con HXD/HXE catalogues 2026 | maker's PDFs |
| APS0650M6R8A, APS0650M4R7A | Coilank "APS Series" | maker's PDF hosted by the distributor |
| JST SH, PH, XH, VH | JST eSH (2024-10), ePH (2024-12), eXH (2025-03), eVH (2026-01) | jst-mfg.com, jst.com |
| AMASS XT30PW-M | AMASS specification V1.2 (2017), one page | distributor copy of the maker's PDF |
| Tag-Connect TC2030 | "TC2030-CTX" connection sheet (2012); footprint drawing TC2030-IDC-NL-FP rev A (third-party copy of the maker's drawing) | tag-connect.com; third-party host |
| Seeed XIAO ESP32S3 Sense | Seeed KiCad library (New_XIAO_Series_Footprints, Seeed_Studio_XIAO_Series.kicad_sym) | files.seeedstudio.com |
| Carriers on the leads | Pololu #3419 and #3692 product pages and schematics; ST VL53L8CX DS14161 Rev 7; ST VL53L4CD DS13812 Rev 8; PixArt PAA5100JE-Q R1; Pimoroni PIM573 schematic (2021-05-17) | maker sites |
| Hobby speed controllers | BLHeli_32 manual Rev 32.x and BLHeli_S manual Rev 16.x; AM32 README and source code; Bluejay README; Hobbywing XRotor Micro 30A manual (2016) and XRotor G2 4in1 AM32 manual (2025); Holybro Tekko32 F4 45A spec | github, maker sites |

---

## 1. Summary of findings

MUST FIX = before layout: the fix changes nets, parts or footprints, or the issue is a safety issue.
SHOULD FIX = before the board is ordered (values, cheap additions, firmware duties).
NOTE = known and acceptable, or to be measured.

| # | Rank | Finding | Evidence | Proposed change |
|---|---|---|---|---|
| 1 | MUST | The sounder is wired across pads 1 and 3, which are **diagonal** corners of its footprint. The maker puts the coil on two **adjacent** pads of one edge ("+ Lead" and "− Lead") and calls the other two "Dummy Pad". One of pads 1 and 3 is a dummy: the sounder will be silent. | Huaneng MLT-8530 spec. p. 2, section 2 dimension drawing; footprint `BUZ-SMD_4P…`: pad 1 (−3.6, +3.6), 3 (+3.6, −3.6); netlist BUZZER1.1 = +3V3_AON, .3 = SUP_BUZZ_DRV, .2 and .4 alone. | Measure a sample (16 ± 3 Ω between the coil pads [V p. 2]) or check the 3D model, then wire + and − to the adjacent pair (pad 1 with pad 2 or pad 4). Leave the dummies on no net. |
| 2 | MUST | The motor bulk capacitors are rated 100 mA rms ripple. Each sits next to a 25 kHz H-bridge with 0.75…1.1 A motor current; it carries an estimated 0.3…0.5 A rms. The part also has only 1000 h life at 105 °C. | Chemi-Con MVE E1001X: EMVE250□RA101MF80G, 100 mArms at 105 °C, 120 Hz; multiplier 1.08 at 10…100 kHz; 1000 h [V]. Ripple [E] section 4.6. | Same footprint, same size (6.3 × 7.7 mm): Panasonic EEH-ZA1E101XP, 100 µF 25 V hybrid polymer, ESR 30 mΩ, 2000 mA rms at 100 kHz, 10 000 h at 105 °C [V Panasonic ZA type]. Equivalent: Chemi-Con HHXD250ARA101MF80G [V HXD]. |
| 3 | MUST (decision) | The 1 A hardware current limit (0.91…1.09 A with tolerances) never acts in a stall: the N20 stall current is 0.75 A, 0.79…0.87 A at 12.6 V with a cold winding. So nothing in hardware limits a stalled motor (about 10 W into an N20) if the firmware hangs with the PWM still running, and the stall or limit current sits at or above the 1.0 A rating of the JST SH motor contacts. | DRV8231A SLVSFZ8A Eq. 3, 6.5 (AERR ±6 %) [V]; JST eSH "1.0 A AC/DC (AWG #28)" [V]; stall figures from the spec [E]. | Lower ITRIP to about 0.55…0.6 A (top divider resistor 4.7 kΩ → 15 kΩ gives VREF 1.32 V, ITRIP 0.59 A). Keep firmware stall detection and the hardware watchdog. Optionally a PTC per motor (decision 1). |
| 4 | MUST | `+3V3_SNS` has no current limit and is fed from the supervisor's own regulator. It goes out on ten connectors, two of which also carry the 12.6 V motor wires one 1 mm pitch away (pin 4 `+3V3_SNS` next to pin 5 motor −). A short on any sensor lead pulls `+3V3_AON` down and resets the supervisor (then again each time firmware turns the rail on); a motor wire touching pin 4 puts up to 12.6 V on every sensor. The TPS22917 itself is rated 2 A continuous, 2.5 A for 300 µs, while the always-on buck can deliver 4.2…5.8 A. | TPS22917 SLVSDW8B 7.1 (IMAX 2 A, IPLS 2.5 A), no current limit in 7.5 [V]; TPS62933 SLUSEA4D 8.5 IHS_LIMIT 4.2…5.8 A [V]; netlist J6/J7 pins 4, 5, 6. | Use a load switch with a set current limit (about 0.4…0.5 A) for `+3V3_SNS`. Feed the two encoder supplies through their own small limit (for example 22…33 Ω plus a 3.6 V clamp, or a second limited switch) so a motor-wire fault cannot reach the I2C sensors. |
| 5 | SHOULD | Encoder inputs, fan throttle and fan telemetry rely on a "clamp" that does not exist. The STM32's FT pins have **no** diode to VDD ("Positive injection is not possible"); a 12 V fault through the 1 kΩ drives the pin above its VDD + 4.0 V maximum. The ESD2CAN24 on the fan lines starts conducting only above 24 V, so it does not hold 5 V or 12 V either. | DS13560 Table 21 (VIN max VDD + 4.0 V on FT), Table 22 note 3 [V]; ESD2CAN24 SLVSFW5D 6.5 VRWM ±24 V [V]; comments in `motor_drive.ato` and `vision_fan.ato`. | Add a dual Schottky (BAT54S class) from the supervisor side of each 1 kΩ to `+3V3_AON` and GND on ENC_L_A/B, ENC_R_A/B and FAN_THR (the always-on rail always draws more than the 9 mA a clamp would return). The telemetry buffer may stay as the sacrificial part. Correct the comments. |
| 6 | SHOULD | Forward sensor supply is at the bottom of its range. Pololu's carrier needs VIN 3.2…5.5 V and says below about 3.4 V its AVDD falls under 3.3 V; the VL53L8CX needs AVDD ≥ 3.13 V. Here VIN is `+3V3_AON` (3.25…3.35 V) minus the switch and lead drop at up to 150 mA: about 3.19…3.30 V. Pololu also asks for leads under 8 cm because its level shifter is "more sensitive to external loads"; the plan is 5…15 cm with 2.0 kΩ pull-ups on the channel. | Pololu #3419 page [V]; DS14161 Rev 7 Table 10 (AVDD 3.13…3.47 V) [V]; TPS22917 RON 110…175 mΩ [V]. | Bench-measure AVDD on the carrier at full ranging. If it is below 3.15 V: raise `+3V3_AON` to about 3.45 V (feedback top resistor 31.2 kΩ → 33.2 kΩ; every AON part allows 3.6 V), or choose a carrier powered at 3.3 V directly. Keep the ToF lead under 8 cm or drop the board pull-ups on channel 0 (decision 2). |
| 7 | SHOULD | Fan load and the protector. Fan start (5 A for 1 s by the spec) plus three motors at stall (2.4…3.3 A) plus about 0.4 A of logic is 7.8…8.7 A for longer than OCD1's 180 ms; OCD1 trips at 7.0…10.5 A, and after OCD1 the robot stays off until it is plugged in (decision taken 2026-12-03). Separately, BLHeli-family ESCs brake regeneratively by default ("damped light"), which can exceed OCC (4…6 A for 10 ms). | REVIEW-power.md 2.1 (OCD1 7.0…10.5 A, 180 ms; OCC 4…6 A, 10 ms) [V there]; BLHeli_32 manual: "All codes implement damped light mode as default. Damped light does regenerative braking" [V]. | Firmware: never start the fan while a motor is loaded; ramp the fan up and down over ≥ 1 s. ESC: non-damped / brake off (BLHeli_32 ≥ 32.4, or AM32 brake settings). Finding 3 (lower ITRIP) also cuts 1.2…1.5 A. |
| 8 | SHOULD | `FLOW_CS` pull-up goes to `+3V3_AON` while the flow sensor is on the switched rail. | Netlist R79 (+3V3_AON → FLOW_CS). | Move R79 to the connector side of R80 and to `+3V3_SNS`. A sensor that has no supply needs no deselect. |
| 9 | SHOULD | Battery voltage has no path independent of the I2C bus. INA228 and BQ25798 both measure it, but over the one bus. | Netlist; PA2 and PA6 are spare ADC inputs (ADC_IN2, ADC_IN6) [V DS Table 12]. | Divider VSYS → PA6: 1.0 MΩ / 270 kΩ, 100 nF at the pin (2.68 V at 12.6 V, 10 µA). PA6 is driven by the bootloader (SPI1_MISO): harmless into 270 kΩ. |
| 10 | SHOULD | The debug serial port (PD5/PD6, USART2) is on pins the ROM bootloader does not use, so the pads cannot program the supervisor. PA9/PA10 (USART1, which the bootloader does use) are spare. | AN2606 Rev 71 Table 112 (USART1 PA9/PA10, USART2 PA2/PA3, USART3 PC10/PC11) [V]. | Move DBG_TX/DBG_RX to PA9/PA10. The pads then also reflash a blank or jumped-to-bootloader part without SWD (decision 7). |
| 11 | SHOULD | Off-board leads in the airflow of a vacuum (triboelectric charge) have no ESD protection except the bumpers, the duct barometer and the fan/button leads: the forward sensor, three drop sensors, flow sensor and both encoders have none. | Netlist; `sensing.ato` comment says "UNVERIFIED that this is enough". | One 4- or 6-channel low-capacitance ESD array (TPD4E001 class, VCC on the sensor rail) per connector group, at the connectors. |
| 12 | SHOULD | Channel pull-ups 2.0 kΩ plus the carriers' own (10 kΩ on each VL53L4CD carrier; a level shifter that pulls up on the VL53L8CX carrier) plus the main 3.3 kΩ give about 2.6…3.0 mA sink current at 0.4 V when a channel is selected: at the 3 mA limit of fast mode. | TCA9548A SCPS207H 8.2.2 Eq. 1 [V]; Pololu #3692 schematic (10 kΩ to VIN) [V]. | 3.3…4.7 kΩ on the channels (the leads are short; rise time stays under 300 ns, section 4.4). |
| 13 | SHOULD | The gyro shares SPI with the flow sensor. Until firmware writes I2C_I3C_disable = 1, the LSM6DSV listens for I2C on SCK/MOSI while the flow sensor is addressed and could answer by pulling MOSI low. | LSM6DSV DS13476 §6: "In order to disable the I²C block, I2C_I3C_disable = 1 must be written in IF_CFG (03h)" [V]. | Firmware duty, first SPI write after every gyro reset (SPEC firmware list). |
| 14 | SHOULD | Option bytes: besides BOR_EN and IWDG_SW, decide IWDG_STOP / IWDG_STDBY. With a hardware watchdog running in Stop mode (factory value), a supervisor that sleeps in Stop to save the battery must wake to refresh it or be reset. In hardware mode the IWDG runs from reset; the bootloader sets its prescaler to the maximum, but the application must refresh it within its first timeout after reset. | RM0444 3.7.8 FLASH_OPTR bits 16…18, factory values [V]; AN2606 Table 112 (IWDG) [V]. | Add to the SPEC's manufacturing list: BOR_EN = 1 (levels are already 11 from the factory), IWDG_SW = 0, and a chosen IWDG_STOP. |
| 15 | NOTE | XT30 polarity is **not** settled by AMASS's drawing (it carries no + / − marks). The stock KiCad footprint puts "+" silk beside pad 2 and "−" beside pad 1, which matches the netlist (J3.2 = PACK+, J3.1 = PACK−). Pitch (5.00 mm), locating holes (Ø1.0 at 11.00 mm, 10.00 mm behind the pins) match AMASS; the pin drill is 1.9 mm against AMASS's 1.7 mm. Rated 15 A, 30 A momentary. | AMASS XT30PW-M spec V1.2 [V]; footprint file. | Check the moulded marks on a real part and the pack lead with a meter (SPEC already requires the meter check). The footprint name says P2.50 but the geometry is 5.00 mm: harmless. |
| 16 | NOTE | Tag-Connect pin order is right: 1 VCC, 2 SWDIO, 3 nRESET, 4 SWCLK, 5 GND, 6 SWO, and the stock footprint numbers its pads as Tag-Connect's drawing (1 bottom-left, 2 top-left, 5 bottom-right, 6 top-right). | TC2030-CTX connection table [V]; TC2030-IDC-NL-FP drawing (third-party copy) [V]. | None. Keep the drawing's keep-out (no tracks or vias, no paste). |
| 17 | NOTE | The ROM bootloader (blank part) drives or pulls only pins that carry no motor input, fan throttle, rail enable, charger line or QON pull. Side effects: FLOW_CS driven high (0.57 mA into the unpowered flow board through 4.7 kΩ), TOF_INT pulled up (about 0.07 mA into the unpowered carrier), MOT_B_ISNS pulled up (0.1 V on IPROPI), LED off, MUX_RST pulled **down** (good) [since layout stage 6 MUX_RST is on PD5, which the bootloader leaves alone: note at the top]. | AN2606 Rev 71 Table 112 [V]; part 2 table. | None. |
| 18 | NOTE | Stale or wrong comments: SPEC net table and `supervisor.ato` still say 100 kΩ for CC sense (fitted: 47 kΩ, R44/R45); `main.ato` gives the TCA9548A 10 pF / 7 pF (datasheet: 20 pF typ, 28 pF max on SDA/SCL); `vision_fan.ato` warns the fan VH header has "the same keying as J3" (J3 is now the XT30); `regulator_5v.ato` doubts the 6.8 µH inductor's Isat (it is 7.07 A typ at 40 % L drop, above the 5.8 A limit). | SCPS207H 5.5 [V]; Coilank APS table [V]; netlist. | Edit the comments. The main-bus rise time with 28 pF still passes (section 4.4). |
| 19 | NOTE | LPS27HHW footprint has an 11th, centre pad (tied to GND). The package drawing shows a centre land, but the pin table lists only pins 1…10. | DocID032730 Table 2, Figure 27 [V]. | Ask ST, or solder it to copper on no net. Not a blocker. |
| 20 | NOTE | A supervisor stuck in reset or in the bootloader cannot enter ship mode; the pack then drains at about 1.3 mA (in reset) or about 2.5…3 mA (in the bootloader, which runs at 60 MHz), i.e. 1…3 months to the protector's undervoltage. | Sections 4.1 and REVIEW-power.md 4.7 [E]. | None in hardware; production test must leave a programmed supervisor. |

Already known and not repeated as findings (weighed where they matter): the courtyard sum
(section 4.8), the camera board's height, `FLOW_CS` pulled to the always-on rail (finding 8 gives
the fix).

---

## 2. The microcontroller's pin table (U12, STM32G0B1RET6, LQFP64)

The ordering code without "N" is the "GP" version [V DS13560 section 7, "x = N ('N' product
version), otherwise blank"], so the **LQFP64 – GP** column of Table 12 applies: pins 40/41 are PD8/PD9
(in the "N" version they are VSS/VDDIO2). All 64 pad-to-net pairs below are from `netlist.md`;
function and alternate-function numbers from DS13560 Table 12 (pins) and Tables 13…20 (AF). Reset
state: "Upon reset, all I/Os are set as analog inputs, unless otherwise specified" (Table 11 note);
PA13 has a pull-up and PA14 a pull-down (Table 12 note 6). "Bootloader" = state set by the ROM
bootloader on a blank part, AN2606 Rev 71 Table 112.

| Pin | Name (I/O type) | Net | Function used, AF [V] | Bootloader state [V] | Verdict |
|---|---|---|---|---|---|
| 1 | PC11 (FT) | CHG_STAT | GPIO in, EXTI11 | USART3_RX, pull-up | OK |
| 2 | PC12 (FT) | BUZZ | TIM14_CH1, AF2 (T17) | — | OK |
| 3 | PC13 (FT) | SUP_QON_RD | GPIO in, EXTI13, WKUP2 | — | OK (input only; PC13…15 may only sink, T12 note 1) |
| 4 | PC14-OSC32_IN (FT) | FLOW_INT | GPIO in, EXTI14 | — | OK; enable an internal pull while the sensor rail is off |
| 5 | PC15-OSC32_OUT | SW_FAULT [since 2026-12-05; was spare, `SUP_NC_PC15`] | GPIO in with pull-up, EXTI15: the FAULT outputs (open drain) of the sensor-rail TPS2553 (U17) and the left encoder-supply one (U8) | — | OK (input only; PC13…15 may only sink, T12 note 1) |
| 6 | VBAT | +3V3_AON | 1.55…3.6 V (3.7.1) | — | OK |
| 7 | VREF+ | +3V3_AON | 2 V…VDDA when VDDA ≥ 2 V (3.7.1); 100 nF (Fig. 15; 1 µF only with VREFBUF) | — | OK |
| 8 | VDD/VDDA | +3V3_AON | 100 nF + 4.7 µF (Fig. 15, C72, C73) | — | OK |
| 9 | VSS/VSSA | GND | — | — | OK |
| 10 | PF0-OSC_IN (FT) | BUMP_L | GPIO in, EXTI0 | — | OK |
| 11 | PF1-OSC_OUT (FT) | BUMP_R | GPIO in, EXTI1 | — | OK |
| 12 | PF2-NRST | NRST | reset, 100 nF (C71), Tag-Connect pin 3 | — | OK |
| 13 | PC0 (FT_a) | VIS_EN | GPIO out | — | OK |
| 14 | PC1 (FT_a) | MOT_B_IN1 | TIM15_CH1, AF2 (T17) | — | OK |
| 15 | PC2 (FT) | MOT_B_IN2 | TIM15_CH2, AF2 (T17) | — | OK |
| 16 | PC3 (FT) | SNS_EN | GPIO out | — | OK |
| 17 | PA0 (FT_a) | MOT_L_ISNS | ADC_IN0 | — | OK |
| 18 | PA1 (FT_ea) | CC1_SNS | ADC_IN1; switchable diode (FT_e) | — | OK (see 4.2 for the time before firmware enables the diode) |
| 19 | PA2 (FT_a) | SUP_NC_PA2 | spare (ADC_IN2) | USART2_TX, push-pull | OK |
| 20 | PA3 (FT_ea) | TOF_INT | GPIO in, EXTI3 | USART2_RX, pull-up | OK |
| 21 | PA4 (TT_a) | IMU_INT | GPIO in, EXTI4 | SPI1_NSS, pull-down | OK (3.6 V-tolerant pin; signal is AON) |
| 22 | PA5 (TT_ea) | SPI_SCK | SPI1_SCK, AF0 (T13) | SPI1_SCK, pull-down | OK |
| 23 | PA6 (FT_ea) | SUP_NC_PA6 | spare (ADC_IN6) | SPI1_MISO, push-pull | OK (proposed for VSYS divider, finding 9) |
| 24 | PA7 (FT_a) | MOT_R_ISNS | ADC_IN7 | SPI1_MOSI, pull-down | OK |
| 25 | PC4 (FT_a) | CHG_CE | GPIO out | — | OK |
| 26 | PC5 (FT_a) | SUP_QON_PULL | GPIO out | — | OK |
| 27 | PB0 (FT_ea) | MOT_R_IN1 | TIM3_CH3, AF1 (T15) | — | OK |
| 28 | PB1 (FT_ea) | MOT_R_IN2 | TIM3_CH4, AF1 (T15) | — | OK |
| 29 | PB2 (FT_ea) | CC2_SNS | ADC_IN10 | — | OK |
| 30 | PB10 (FT_fa) | CHG_INT | GPIO in, EXTI10 | I2C2_SCL, open-drain pull-up | OK |
| 31 | PB11 (FT_fa) | MOT_B_ISNS | ADC_IN15 | I2C2_SDA, open-drain pull-up | OK (0.1 V on IPROPI, harmless) |
| 32 | PB12 (FT_fa) | MON_ALERT | GPIO in, EXTI12 (also TIM15_BKIN AF5, TIM1_BKIN AF2) | SPI2_NSS, pull-down | OK |
| 33 | PB13 (FT_fs) | MUX_RST [spare, `SUP_NC_PB13`, since layout stage 6; MUX_RST is on pin 55: note at the top] | GPIO out | SPI2_SCK, pull-down | OK (keeps the I2C switch in reset) |
| 34 | PB14 (FT_fs) | LED_STAT | GPIO out, sinks 1.2 mA | SPI2_MISO, driven high once DMA armed | OK (LED off) |
| 35 | PB15 (FT_fcs) | SUP_NC_PB15 | spare | SPI2_MOSI, pull-down | OK |
| 36 | PA8 (FT_fcs) | MOT_VREF_EN [since 2026-12-05; was spare, `SUP_NC_PA8`] | GPIO out, push-pull: top of the motor drivers' VREF divider (132 µA) | — | OK (reset: analog, or the UCPD1 dead-battery pull-down, T12 note 4: VREF 0 V, no motor current) |
| 37 | PA9 (FT_fds) | SUP_NC_PA9 | spare | USART1_TX, push-pull | OK; proposed for DBG_TX (finding 10) |
| 38 | PC6 (FT_s) | MOT_L_IN1 | TIM3_CH1, AF1 (T17) | — | OK |
| 39 | PC7 (FT_s) | MOT_L_IN2 | TIM3_CH2, AF1 (T17) | — | OK |
| 40 | PD8 (FT_s) | VIS_TX | USART3_TX, AF0 (T18) | — | OK (GP column) |
| 41 | PD9 (FT_s) | VIS_RX | USART3_RX, AF0 (T18); USART3 wakes from Stop (Table 9) | — | OK |
| 42 | PA10 (FT_fds) | SUP_NC_PA10 | spare | USART1_RX, pull-up | OK; proposed for DBG_RX |
| 43 | PA11 [PA9] (FT_fus) | TOF_LPN | GPIO out | USB_DM, no pull | OK |
| 44 | PA12 [PA10] (FT_fus) | IMU_CS | GPIO out | USB_DP (DFU active) | OK (gyro deselected) |
| 45 | PA13 (FT_es) | SWDIO | SWDIO, AF0, pull-up at reset | — | OK |
| 46 | PA14-BOOT0 (FT_s) | SWCLK | SWCLK, AF0, pull-down at reset; 100 kΩ (R95) | — | OK (BOOT0 pin ignored with factory nBOOT_SEL = 1) |
| 47 | PA15 (FT_s) | ENC_R_A | TIM2_CH1_ETR, AF2 (T13) | — | OK |
| 48 | PC8 (FT_s) | ENC_L_A | TIM1_CH1, AF2 (T17) | — | OK |
| 49 | PC9 (FT_s) | ENC_L_B | TIM1_CH2, AF2 (T17) | — | OK |
| 50 | PD0 (FT_cs) | SUP_NC_PD0 | spare | FDCAN1_RX, pull-up | OK |
| 51 | PD1 (FT_ds) | SUP_NC_PD1 | spare | FDCAN1_TX, push-pull | OK |
| 52 | PD2 (FT_cs) | SUP_NC_PD2 | spare | — | OK |
| 53 | PD3 (FT_ds) | SUP_NC_PD3 | spare | — | OK |
| 54 | PD4 (FT_s) | CAM_LED | GPIO out | — | OK |
| 55 | PD5 (FT) | DBG_TX | USART2_TX, AF0 (T18) | — | OK; better on PA9 (finding 10) |
| 56 | PD6 (FT) | ENC_R_FAULT [since 2026-12-05; DBG_RX at this review, then spare `SUP_NC_PD6`] | GPIO in with pull-up, EXTI6: FAULT output (open drain) of the right encoder-supply TPS2553 (U16) | — | OK (not touched by the ROM bootloader) |
| 57 | PB3 (FT_a) | ENC_R_B | TIM2_CH2, AF2 (T15) | — | OK |
| 58 | PB4 (FT_a) | SPI_MISO | SPI1_MISO, AF0 (T15) | — | OK |
| 59 | PB5 (FT) | SPI_MOSI | SPI1_MOSI, AF0 (T15) | — | OK |
| 60 | PB6 (FT_fa) | SCL | I2C1_SCL, AF6 (T15) | I2C1 target 0x5D, open-drain pull-up | OK (0x5D is not on the main bus) |
| 61 | PB7 (FT_fa) | SDA | I2C1_SDA, AF6 (T15) | same | OK |
| 62 | PB8 (FT_f) | FAN_THR | TIM16_CH1, AF2 (T15); DMAMUX requests 44 TIM16_CH1, 46 TIM16_UP [V RM0444 Table 55] | — | OK |
| 63 | PB9 (FT_f) | FAN_TLM | TIM17_CH1 AF2 (capture) or USART6_RX AF8 (T15/T16). USART3_RX AF4 is taken by the vision link. | — | OK |
| 64 | PC10 (FT) | FLOW_CS | GPIO out | USART3_TX, push-pull high | OK (deselects; see finding 17) |

**Can all functions run at once?** [V, by the tables above]

- Timers: TIM3 CH1…CH4 (both wheels), TIM15 CH1/CH2 (brush), TIM1 CH1/CH2 and TIM2 CH1/CH2 (two
  encoders, encoder mode uses TI1/TI2 = channels 1 and 2), TIM16 CH1 (fan), TIM17 CH1 (telemetry
  capture), TIM14 CH1 (sounder). No channel is used twice. TIM4 and both LPTIMs are free.
- PWM resolution: TIM3 and TIM15 at 64 MHz give 2560 steps at 25 kHz edge-aligned (11.3 bits),
  1280 centre-aligned (10.3 bits) [E]. TIM1 and TIM15 may also run from PLLQCLK up to 128 MHz [V RM0444
  section 5].
- EXTI: lines 0, 1, 3, 4, 10, 11, 12, 13, 14 (and 15 for `SW_FAULT`, 6 for `ENC_R_FAULT`, since 2026-12-05) are used once each (EXTI line n can serve only one
  port's pin n) [E]. USART3 wake-up does not need a GPIO EXTI line.
- DMA: 12 channels through DMAMUX [V DS13560 features]; ADC, SPI1 RX/TX, I2C1 RX/TX, USART3 RX/TX,
  TIM16 (DShot) and USART6 RX or TIM17 need about 10 [E].
- Serial ports: USART3 vision, USART2 debug, USART6 or TIM17 telemetry, SPI1, I2C1: no clash.
- ADC: five channels (IN0, IN1, IN7, IN10, IN15), within the sequencer's eight [E].

**Analogue source resistance** [V DS13560 Table 63, 64]: RAIN max is 50 kΩ (12 bits, 160.5 cycles at
35 MHz), 15 kΩ at 39.5 cycles. The motor readings (10 kΩ, then 10 nF at the pin) and the CC readings
(47 kΩ, then 47 nF at the pin, C69/C70) both meet it even without the capacitor; with the capacitor
any sampling time works, because 5 pF / 10 nF = 0.05 % charge sharing [E]. Note Table 21 note 3: an
FT_a pin used by the ADC must stay below 4 V. The DRV8231A clamps IPROPI relative to VREF
(SLVSFZ8A 7.4.2.1) [V]; CC normally stays below 2.1 V [E].

**Supply and decoupling** [V Figure 15 and its caution]: one VDD/VDDA pin with 100 nF + 4.7 µF,
VREF+ to VDD with 100 nF, VBAT to VDD. This is the full scheme for this package. The ADC's reference
is therefore `+3V3_AON` (±1.5 % from the TPS62933's VFB tolerance [V SLUSEA4D 8.5]); readings are
ratiometric to that rail.

**Option bytes** [V RM0444 Rev 6, 3.7.8, factory row of the option-byte table]: factory FLASH_OPTR
reads BOR_EN = 0 (brown-out reset off; power-on reset by POR/PDR only), BORF_LEV = BORR_LEV = 11
(2.8 V falling / 2.9 V rising, already the highest), IWDG_SW = 1 (software watchdog), IWDG_STOP =
IWDG_STDBY = 1 (watchdog runs in Stop and Standby), nBOOT_SEL = nBOOT0 = nBOOT1 = 1 (boot from flash,
BOOT0 pin ignored), NRST_MODE = 11, RDP = 0xAA. The SPEC's claim "both off in a factory-fresh part"
is right.

**Blank part** [V AN2606 Rev 71, 50.1, Table 112, Figure 66; RM0444 2.5]: the empty check boots
the system bootloader, which runs at 60 MHz from HSI, refreshes the IWDG if it is in hardware mode,
and opens USART1/2/3, I2C1/2 (target address 0b1011101 = 0x5D), SPI1/2 (slave), USB DFU and FDCAN1.
None of these pins is a motor input (PC6, PC7, PB0, PB1, PC1, PC2), the fan throttle (PB8), a rail
enable (PC0, PC3, PD4), the charger enable (PC4), the QON pull (PC5) or the sounder (PC12). The
assignment avoids not only the bootloader's outputs but also its pull-ups (PA10, PA3, PC11, PD0): a
pull-up of about 40 kΩ against a 100 kΩ pull-down would read high on a motor input. Keep that rule if
pins are moved.

---

## 3. Other ICs and parts of the control side

### 3.1 Pin tables

**U5, U6, U7 — DRV8231ADDAR (HSOP-8 + pad)** [V SLVSFZ8A Table 5-1]

| Pad | Pin | U6 (left) | U7 (right) | U5 (brush) | Verdict |
|---|---|---|---|---|---|
| 1 | IPROPI | MOT_L_IPROPI | MOT_R_IPROPI | MOT_B_IPROPI | OK: 1.5 kΩ to GND, then 10 kΩ / 10 nF to the ADC |
| 2 | IN2 | MOT_L_IN2 | MOT_R_IN2 | MOT_B_IN2 | OK: 100 kΩ to GND (internal 100 kΩ typ, 6.5) |
| 3 | IN1 | MOT_L_IN1 | MOT_R_IN1 | MOT_B_IN1 | OK, same |
| 4 | VREF | MOT_VREF | MOT_VREF | MOT_VREF | OK: 2.245 V shared, 100 nF each (0…3.6 V allowed, 6.3) |
| 5 | VM | VMOT | VMOT | VMOT | OK: 100 nF + 10 µF + 100 µF each |
| 6 | OUT1 | MOT_L_A | MOT_R_A | MOT_B_A | OK |
| 7 | GND | GND | GND | GND | OK |
| 8 | OUT2 | MOT_L_B | MOT_R_B | MOT_B_B | OK |
| 9 | pad | GND | GND | GND | OK ("connect to board ground") |

Values: ITRIP = VREF / (RIPROPI × AIPROPI) = 2.245 V / (1.5 kΩ × 1500 µA/A) = 0.998 A (Eq. 3) [V];
with AERR ±6 % (6.5) and 1 % parts and ±2 % on the 3.3 V rail, 0.91…1.09 A [E]. Reading 2.25 V/A,
filter corner 1.59 kHz [E]. VIH 1.5 V / VIL 0.5 V, tSLEEP 0.8…1.5 ms, tWAKE 250 µs, tOFF 25 µs,
IOCP ≥ 3.7 A with 3 ms retry, RθJA 42.8 °C/W [V 6.4, 6.5]. Note also the absolute maximum VM ramp of
2 V/µs (6.1) [V]: see 4.5.

**U8 — TPS22917DBVR (SOT-23-6)** [V SLVSDW8B Table 6-1]

| Pad | Pin | Net | Verdict |
|---|---|---|---|
| 1 | VIN | +3V3_AON | OK, 1 µF (C64) |
| 2 | GND | GND | OK |
| 3 | ON | SNS_EN | OK: 470 kΩ to GND; ION ±10 nA gives ≤ 5 mV, VIL 0.35 V (7.3, 7.5) |
| 4 | CT | CT, 1 nF to VIN | OK: tR = 1.6 µs/pF × 1 nF ≈ 1.6 ms at 3.6 V (7.6); 7 V rating needed, 50 V fitted |
| 5 | QOD | +3V3_SNS | OK: tied to VOUT, 150 Ω when off (7.5) |
| 6 | VOUT | +3V3_SNS | OK; but no current limit (finding 4) |

**U9 — TCA9548APWR (TSSOP-24)** [V SCPS207H Table 4-1; the hand-completed part file maps the same]

| Pad | Pin | Net | Verdict |
|---|---|---|---|
| 1, 2, 21 | A0, A1, A2 | GND | OK: address 0x70 ("connect directly to VCC or ground") |
| 3 | RESET | MUX_RST | OK, 470 kΩ to GND (see 4.4) |
| 4…11, 13…16 | SD0/SC0 … SD5/SC5 | TOF, DROP_L, DROP_C, DROP_R, BARO_B, BARO_D (SDA, SCL) | OK, 2.0 kΩ each to +3V3_SNS (finding 12) |
| 17…20 | SD6/SC6, SD7/SC7 | MUX6_*, MUX7_* to test pads [channel 7's two pads were taken out in layout stage 6: note at the top] | OK if never selected (the table asks for pull-ups on every channel; an unused, never-selected channel does no harm) |
| 12 | GND | GND | OK |
| 22, 23 | SCL, SDA | SCL, SDA (main bus) | OK |
| 24 | VCC | +3V3_AON, 100 nF | OK |

**U10 — LSM6DSVTR (LGA-14)** [V DS13476 Table 2]: 1 SDO/SA0 = SPI_MISO; 2 SDx, 3 SCx = GND ("connect to
Vdd_IO or GND", mode 1); 4 INT1 = IMU_INT; 5 VDD_IO, 8 VDD = +3V3_AON with 100 nF each ("recommended
100 nF"); 6, 7 GND; 9 INT2 = open (output); 10 OCS_Aux, 11 SDO_Aux = +3V3_AON ("connect to Vdd_IO or
leave unconnected"); 12 CS = IMU_CS with 100 kΩ to AON (internal pull-up by default, Table 22); 13 SCL =
SPI_SCK; 14 SDA = SPI_MOSI. All OK. Firmware: finding 13.

**U11 — LPS27HHWTR (CCLGA-10)** [V DocID032730 Table 2, section 6, Figure 27]: 1 Vdd_IO, 10 VDD = +3V3_SNS
with 100 nF each; 2 SCL = BARO_B_SCL; 3 Reserved = GND ("connect to GND"); 4 SDA = BARO_B_SDA; 5 SA0 =
GND (address 0x5C); 6 CS = +3V3_SNS ("CS must be tied to Vdd_IO" for I2C); 7 INT_DRDY open; 8, 9 GND.
OK. Pad 11: finding 19. Power-off ≥ 10 ms at 0 V is met by QOD [E].

**D5 — TPD4E001DBVR (SOT-23-6)** [V SLLS682P Pin Functions, Figure 4-2 DBV]: 1 IO1 = BUMP_L_LEAD, 2 GND,
3 IO2 = BUMP_R_LEAD, 4 IO3 = BARO_D_SCL, 5 VCC = +3V3_SNS (100 nF, as asked), 6 IO4 = BARO_D_SDA. OK.
(The DBV pinout differs from the DRL/DRS one; the netlist follows the DBV column.) IO limit VCC + 0.3 V
(5.1): with the rail off every protected line sits at 0 V, so nothing conducts.

**U13 — SN74LVC1G17DBVR (SOT-23-5)** [V SCES351Y Pin Functions, Table 5-1, 5.x]: 1 NC open, 2 A =
FAN_TLM_BUF, 3 GND, 4 Y = FAN_TLM, 5 VCC = +3V3_AON with 100 nF. OK. Inputs to 5.5 V with Ioff, VT+
1.48…1.92 V and VT− 0.89…1.20 V at 3 V: a 3.3 V or 5 V telemetry signal both switch it.

**U15 — TPS62933DRLR, switched 5 V** [V SLUSEA4D Table 7-1, 8.5, 10.2]: 1 RT open (500 kHz), 2 EN = VIS_EN
with 100 kΩ (0.07 V typ against VEN_FALL ≥ 1.1 V), 3 VIN = VSYS with 2 × 10 µF + 100 nF, 4 GND, 5 SW,
6 BST with 0 Ω + 100 nF, 7 SS 33 nF (≈ 5 ms; ≥ 6.8 nF required), 8 FB = 52.3 kΩ / 10.0 kΩ. VOUT =
0.8 V × 6.23 = 4.98 V; with VFB 788…812 mV and 1 % resistors 4.83…5.14 V [V + E], below the XIAO's 5.5 V
regulator input. Inductor APS0650M6R8A: 6.8 µH, DCR 41 mΩ max, Irms 5.5 A, Isat 7.07 A at 40 % L drop
[V Coilank APS table; another Coilank copy gives 54.5 mΩ]. The datasheet asks "ideally" for Isat ≥
IHS_LIMIT (5.8 A max) and "in any case" not below the full-load peak (10.2.2.7): met. Output 2 × 22 µF
25 V X5R (≈ 28 µF effective at 5 V [E]). OK. The part is rated 3 A for a 0.4 A load: see fit, 4.8.

**Q4, Q5, Q6 — AO3400A (SOT-23)** [V AOS Rev 3.1, page 1 drawing: G, S, D; the standard SOT-23 order
gives 1 = G, 2 = S, 3 = D, which the part file uses]: Q4 sounder (G = BUZZ, D = SUP_BUZZ_DRV), Q5 QON
pull (G = SUP_QON_PULL, D = CHG_QON), Q6 camera light (G = CAM_LED_G, D = CAM_LED_K); all S = GND, all
gates with 100 kΩ to GND. VGS(th) 0.65…1.45 V, RDS(on) ≤ 48 mΩ at 2.5 V, IDSS ≤ 1 µA at 30 V / 25 °C,
≤ 5 µA at 55 °C, Ciss 630 pF [V]. Q5 leakage × the charger's 200 kΩ QON pull-up: ≤ 1 V at 55 °C, QON
stays above its 1.3 V VIH [E]. OK.

**D9, D10 — ESD2CAN24DBZRQ1 (SOT-23)** [V SLVSFW5D Table 4-1, 6.5]: pins 1, 2 IO, pin 3 GND. D9: IO1 =
FAN_THR_OUT, IO2 = FAN_TLM_IN; D10: IO1 = QON_LEAD, IO2 open. VRWM ±24 V, leakage ≤ 50 nA. OK as ESD
protection; not a low-voltage clamp (finding 5).

**D8 — SS14 (SMA)** [V MDD Rev 2025A5]: pad 1 = K = XIAO_5V, pad 2 = A = +5V_VIS ("color band denotes
cathode end"; part file K = 1). VF 0.55 V max at 1 A; about 0.45 V at 0.35 A [E, curve]; IR 0.3 mA at
40 V, 25 °C. Dissipation about 0.16 W at the module's 0.35 A peak [E]. OK.

**D6, D7 — 1N4148WS-7-F (SOD-323)** [V DS30097 Rev 28-2: "Cathode Band", pin 1 = cathode]: D6 K =
+3V3_AON, A = SUP_BUZZ_DRV (flyback); D7 K = CHG_QON, A = SUP_QON_RD (read diode). IR ≤ 25 nA at 20 V,
about 10 nA at 4 V [V table, E curve]; VF ≤ 0.715 V at 1 mA. With 7 µA from 470 kΩ the read pin sits at
about 0.35…0.5 V when QON is low, below VIL 0.99 V [E]. OK.

**LED2 — KT-0603R** [V KENTO Rev A.0, section 2]: terminal ② (cathode bar, green mark) = pad 2 =
LED_STAT; pad 1 = SUP_LED_A. VF 1.8…2.4 V at 20 mA; here about 1.2 mA through 1 kΩ [E]. OK.

**BUZZER1 — MLT-8530**: finding 1. Coil 16 ± 3 Ω, 2.5…4.5 V o-p, 2700 Hz, "Max. 95 mA at 2700 Hz 50 %
square wave 5 V o-p" [V]. At 3.3 V the average current is about 60 mA [E]; C68 (10 µF) and the AON
loop carry the 2.7 kHz pulses.

**U14 — Seeed XIAO ESP32S3 Sense (hand-made footprint)**: all 25 pads of
`XIAO-ESP32-S3-Sense-SMD.kicad_mod` have the same position, shape and size as Seeed's own
`XIAO-ESP32-S3-SMD.kicad_mod` (largest difference 0.000 mm) [V, compared by script]. Seeed's symbol
numbers them 1…11 D0…D10, 12 3V3_OUT, 13 GND, 14 VBUS, 15 MTDI, 16 MTDO, 17 EN, 18 GND, 19 MTMS,
20 MTCK, 21 USB_DN, 22 USB_DP, 23 VBAT, 24 GND, 25 PAD [V], as the part file does. Netlist: 13, 18,
24, 25 = GND; 14 = XIAO_5V; 7 (D6, TX) = VIS_MOD_TX; 8 (D7, RX) = VIS_MOD_RX; the rest on single-pad
nets. OK. I did not re-read the Seeed datasheet sections the block author cites (GPIO43/44 = U0TXD/
U0RXD, the 5 V-through-Schottky rule); note that the ESP32's ROM prints its boot log on U0TXD, which
the supervisor will receive at every vision power-up [E].

### 3.2 Connectors

| Ref | Part | Pins (netlist) | Mates with | Rating against worst current | Verdict |
|---|---|---|---|---|---|
| J3 | AMASS XT30PW-M | 1 PACK−, 2 PACK+ | pack lead, XT30 female | 15 A rated, 30 A momentary [V AMASS] against the 15 A pack fuse | NOTE: polarity unverified (finding 15) |
| J5 | JST S2B-PH-K-S | 1 MOT_B_A, 2 MOT_B_B | brush motor | 2 A (AWG 24) [V ePH] against ITRIP ≤ 1.09 A | OK |
| J6, J7 | JST SM06B-SRSS-TB | 1 GND, 2 ENC_A, 3 ENC_B, 4 +3V3_SNS, 5 MOT_B, 6 MOT_A, 7/8 GND | BJ-N20 encoder cable SH1.0-6P (order from the vendor's sheet, as cited by the author) [?] | 1.0 A (AWG 28) [V eSH] against 0.79…0.87 A stall and ITRIP 1.09 A | finding 3 (current), finding 4 (12.6 V next to +3V3_SNS) |
| J8, J11, J12, J13 | JST BM04B-SRSS-TB | 1 +3V3_SNS, 2 GND, 3 SDA, 4 SCL, MP GND | duct barometer, drop sensors (harness to carrier headers) | 1.0 A against ≤ 40 mA | OK |
| J9, J10 | JST BM03B-SRSS-TB | 1 +3V3_SNS, 2 GND, 3 BUMP lead | DRV5032FA boards (push-pull, omnipolar, 20 Hz [V SLVSDC7H]) | OK | OK |
| J14 | JST BM07B-SRSS-TB | 1 +3V3_SNS, 2 GND, 3 SCK, 4 MOSI, 5 MISO, 6 CS, 7 INT | Pimoroni PIM573 header GND, INT, MISO, MOSI, SCK, CS, VCC (read from the maker's schematic image) | ~30 mA | OK; the harness crosses the order |
| J15 | JST BM06B-SRSS-TB | 1 +3V3_SNS, 2 GND, 3 SDA, 4 SCL, 5 INT, 6 LPn | Pololu #3419 (SPI_I2C_N must be strapped low on the carrier: Pololu pulls it high = SPI) [V Pololu] | 150 mA peak | finding 6 |
| J16 | Tag-Connect TC2030 pads | 1 +3V3_AON, 2 SWDIO, 3 NRST, 4 SWCLK, 5 GND, 6 open | TC2030-CTX | — | OK (finding 16) |
| J17 | JST S2B-PH-K-S | 1 QON_LEAD (1 kΩ to CHG_QON), 2 GND | shell button | µA | OK |
| J18 | JST B2P-VH | 1 VFAN, 2 GND | fan ESC power | 10 A (AWG 16, standard header) [V eVH] against 3 A / 5 A | OK |
| J19 | JST B3B-XH-A | 1 GND, 2 FAN_THR_OUT, 3 FAN_TLM_IN | ESC signal lead | 3 A [V eXH] | OK (but large: fit) |
| J20 | JST S2B-PH-K-S | 1 CAM_LED_A, 2 CAM_LED_K | white LED | 2 A against ~60 mA | OK |

JST's SH catalogue draws "No. 1 circuit" on the header and on the SHR housing but does not state in
words that they mate 1-to-1 [?]; that is the usual arrangement for these crimp connectors.

### 3.3 Part checks (every control-side part number)

| Part number | Use | Verified, and from what | Not verified |
|---|---|---|---|
| ST STM32G0B1RET6 | U12 | Pins, AF, reset and bootloader states, supply scheme, ADC limits, option bytes: DS13560, RM0444, AN2606 (section 2) | footprint is the stock LQFP-64 10 × 10 mm; not compared dimension by dimension |
| TI DRV8231ADDAR | U5…U7 | pins, ITRIP, logic thresholds, sleep, IPROPI behaviour, VM slew limit: SLVSFZ8A | land pattern |
| TI TPS22917DBVR | U8 | pins, ON, CT, QOD, RON, limits: SLVSDW8B | — |
| TI TCA9548APWR | U9 | pins (hand-completed part matches Table 4-1), address, RESET text, capacitances, IOL: SCPS207H | behaviour with the carriers' translators [?] |
| ST LSM6DSVTR | U10 | pins, I2C-disable bit, CS default: DS13476 | 3.3 V current [?] |
| ST LPS27HHWTR | U11 | pins, power-off rule, address: DocID032730 | centre pad function [?] |
| TI TPD4E001DBVR | D5 | DBV pinout, IO limit, VCC capacitor: SLLS682P | — |
| TI SN74LVC1G17DBVR | U13 | pins, thresholds, Ioff: SCES351Y | — |
| TI TPS62933DRLR | U15 | pins, FB, SS, EN, current limit: SLUSEA4D | — |
| Coilank APS0650M6R8A | L3 | L, DCR, Irms, Isat (40 % definition): Coilank APS table | DCR differs between Coilank copies (41 / 54.5 mΩ) |
| AOS AO3400A | Q4, Q5, Q6 | thresholds, RDS(on), IDSS, Ciss: AO3400A Rev 3.1 | pin numbers (not printed; standard SOT-23 order) |
| TI ESD2CAN24DBZRQ1 | D9, D10 | pins, VRWM, leakage: SLVSFW5D | — |
| MDD SS14 | D8 | VF, IR, cathode band: MDD Rev 2025A5 | VF at 0.35 A (curve) |
| Diodes 1N4148WS-7-F | D6, D7 | pin 1 = cathode, IR, VF: DS30097 | — |
| Hubei KENTO KT-0603R | LED2 | polarity, VF: KENTO Rev A.0 | — |
| Jiangsu Huaneng MLT-8530 | BUZZER1 | coil on adjacent pads, ratings: Huaneng spec. (finding 1) | which supplier pad number is "+" |
| Littelfuse 0451005.MRL | F2, F3 | 12.5 mΩ, 5.566 A²s at 8 ms, 4 h at 100 %, 5 s max at 200 %, 25 % continuous derating plus temperature curve (≈ 96…97 % at 60…70 °C, read from graph): 451/453 rev 12/19/13 | current revision of the sheet |
| Nippon Chemi-Con EMVE250ARA101MF80G | C39, C44, C49 | ripple 100 mA, 1000 h: MVE E1001X (finding 2); polarity: seat-plate chamfer on pad 1 = + = VMOT in the footprint [E] | ESR at 100 kHz (not published) |
| Samsung CL31A106KAHNNNE, CL31A226KAHNNNE, CL10B105KA8NNNC, CL05B104KB54PNC, CL10A475KO8NNNC; YAGEO CC0603…/CC0402…; UNI-ROYAL 0603WAF… | passives | values from the supplier lines only | DC-bias of each MLCC, resistor ratings [?] |
| JST SM06B-SRSS-TB, BM03B/04B/06B/07B-SRSS-TB, S2B-PH-K-S, B3B-XH-A, B2P-VH | connectors | current ratings: eSH, ePH, eXH, eVH | the motor vendor's cable order |
| AMASS XT30PW-M | J3 | pitch, holes, rating: AMASS V1.2 | polarity (finding 15) |
| Tag-Connect TC2030-IDC-NL | J16 | pin map and pad order (finding 16) | — |
| Seeed XIAO ESP32S3 Sense | U14 | footprint and pad names against Seeed's library | the block author's datasheet citations |

---

## 4. System questions

### 4.1 Default states

**(a) Supervisor held in reset.** All supervisor pins are analogue (high impedance) [V Table 11
note]. Then [V by part, E by circuit]:

- Motors: IN1 = IN2 = 0 through 100 kΩ external plus about 100 kΩ internal; after 0.8…1.5 ms every
  DRV8231A sleeps (1 µA). No motor can run.
- Fan: FAN_THR held low by 10 kΩ. An ESC needs valid pulses or DShot frames to arm, so a static level
  cannot spin it. AM32 enables the MCU's own pull-up on its signal input (source code, [V]); with a
  25…55 kΩ pull-up the idle level is 0.6…1.0 V, read as low. 4.7 kΩ would give more margin
  (a NOTE, not a finding).
- Rails: VIS_EN 100 kΩ (5 V off), SNS_EN 470 kΩ (sensor rail off, 150 Ω discharge), CAM_LED 100 kΩ on
  the gate (light off; it is also on the off 5 V rail).
- Charger: CHG_CE has its own 100 kΩ pull-down: charging allowed with the hardware defaults (safe by
  `REVIEW-power.md`). QON: Q5's gate held low, Q5 off; the read diode cannot load the line. Ship mode
  can be neither entered (I2C only) nor ended by the supervisor.
- I2C switch: held in reset by 470 kΩ; the main bus is unaffected (the supervisor is its only master).
- Drain: about 1.3 mA from the pack (the INA228 converting continuously after power-up, the charger,
  the always-on regulator, the supervisor in reset) [E from `REVIEW-power.md` 4.7]: about 3 months to
  the protector's undervoltage cut-off.

**(b) Blank, in the bootloader.** As (a), plus the pins of section 2's bootloader column. No motor
input, throttle, rail enable, charger or QON line is driven or pulled [V AN2606 Table 112]. FLOW_CS is
driven high and the gyro CS gets the USB D+ pull-up [E: AN2606 says no external pull-up is needed, so the internal one is switched on]: both deselect. The bootloader runs at 60 MHz from
HSI: about 3…5 mA more at 3.3 V, about 1.5 mA more from the pack [E], so the pack drains in about 1…2 months.

**(c) Running but hung, outputs frozen.** Timers keep producing PWM without the CPU, so:

- A motor keeps its last duty. The only hardware limits are ITRIP (0.91…1.09 A, above stall: finding
  3), the driver's 3.7 A over-current with retry, its thermal shutdown (150 °C), the 5 A motor fuse and
  the protector. A stalled N20 would take about 10 W until the watchdog acts.
- The fan keeps spinning if the throttle is a timer-generated servo pulse. With DShot frames that the
  firmware re-arms frame by frame, a hung CPU stops the frames; ESCs then stop on signal loss [?, not
  found in the documents read]. Recommendation: DShot, one DMA transfer per frame, no circular DMA.
- Rails stay as they were. The charger's own watchdog (40 s default) returns it to its safe hardware
  defaults [V SLUSDV2C, per `REVIEW-power.md`]. The protector acts independently.
- What limits the damage: the independent watchdog in hardware mode (option bytes, finding 14) resets
  the supervisor; all pins return to (a). This is the one backstop, and it only works if the firmware
  refreshes it from a place that proves the control loop is alive.
- Missing: any hardware interlock between bumper, stall or over-current and the motors. The cheapest
  partial ones: lower ITRIP (finding 3); the INA228 alert already reaches PB12, which is TIM15_BKIN
  (AF5) [V Table 15]: if TIM15 drives the brush (it does), a configured break input stops the brush
  roll in hardware on an over-current alert. The wheel PWM is on TIM3, which has no break input; moving
  it to TIM1 (BKIN, BKIN2) would need a pin plan that again avoids every bootloader pull-up and output
  (decision 6).

### 4.2 Power domains and back-powering

Domains: always-on 3.3 V (supervisor, gyro, I2C switch, monitor, telemetry buffer, VREF divider,
sounder, LED, pull-ups), switched sensor 3.3 V (carriers, barometers, encoders, bumper boards, the
ESD array's VCC, channel pull-ups), switched 5 V (XIAO with its own 3.3 V, camera light), battery rail
(motor drivers, fan ESC, charger).

| Signal | From → to | Current into the unpowered side | Can it hold a rail up? | Fix |
|---|---|---|---|---|
| SPI_SCK, SPI_MOSI | supervisor (AON) → 2.0 kΩ → flow board (SNS) | ≤ 1.35 mA each if the board clamps; the Pimoroni schematic puts single-gate buffers on these inputs and notes "inputs and outputs are both turned off when VCC is off" [V schematic note; buffer type and Ioff [?]], so probably µA | No: 150 Ω discharge holds SNS below 0.8 V even at the worst 5 mA [E] | Firmware drives them low before SNS off (SPEC) |
| SPI_MISO | flow board → 2.0 kΩ → shared MISO | none: its output buffer (M74VHC1GT125) is off with VCC off and tri-states with CS high [V schematic] | No | — |
| FLOW_CS | AON 100 kΩ + supervisor → 4.7 kΩ → flow board | 26 µA through the pull-up, 0.57 mA if driven high (bootloader does) | No | finding 8 |
| FLOW_INT | flow board → 1 kΩ → supervisor | none; the line floats with the rail off | — | internal pull in firmware |
| TOF_INT | carrier (SNS) → 1 kΩ → supervisor | none normally; 0.07 mA in the bootloader (pull-up) | No | — |
| TOF_LPN | supervisor → 4.7 kΩ → carrier level shifter | 0.57 mA if driven high with the rail off | No (QOD) | firmware releases it (SPEC) |
| I2C channels 0…5 | switch (AON, pass gate) ↔ SNS pull-ups and sensors | none while the channel is deselected or the switch is in reset [V SCPS207H 7.4]. If a channel is left selected with SNS off: about 1 mA per line from the main 3.3 kΩ into the dead pull-ups, the main bus sits near 1.3 V (unusable for charger and monitor) | No (150 Ω) | firmware: deselect or MUX_RST low before SNS off (SPEC) |
| IMU_CS, IMU_INT, MUX_RST, SDA/SCL main | AON ↔ AON | — | — | — |
| ENC_x_A/B | encoder (SNS, pull-ups to SNS) → 1 kΩ → supervisor | none: no AON source on these lines | — | finding 5 for over-voltage |
| BUMP_L/R | DRV5032 (SNS) → 1 kΩ → supervisor; 100 kΩ pull-down | none | — | firmware ignores them with SNS off (SPEC) |
| VIS_TX | supervisor → 4.7 kΩ → ESP32 U0RXD (VIS) | 0.55…0.68 mA if driven high with VIS off, into the module's 3.3 V net through the pin diode | Possibly partly: the module's 3.3 V net is lightly loaded when off, so 0.6 mA can lift it some way; the ESP32's behaviour there is not specified [?] | firmware keeps VIS_TX high-impedance while VIS_EN is low (SPEC); hardware cannot do better without a buffer with Ioff |
| VIS_RX | ESP32 U0TXD → 4.7 kΩ → supervisor, 100 kΩ pull-down | none (supervisor always powered when the module is) | — | — |
| CAM_LED | supervisor → 100 Ω → Q6 gate | none (gate) | — | — |
| FAN_THR | supervisor → 1 kΩ → ESC signal input | up to 2.7 mA into an unpowered ESC MCU (fuse open or lead off) if driven high [E] | It can half-power the ESC's MCU, but the ESC has no motor supply then | none needed |
| FAN_TLM | ESC (3.3 V push-pull on AM32 [V source], may be 5 V elsewhere) → 1 kΩ → LVC1G17 on AON | none: the buffer input has Ioff and accepts 5.5 V [V SCES351Y] | No | — |
| MOT_x_INx, MOT_VREF | AON logic → DRV8231A (VMOT) | small if the motor fuse is open; input structures relative to VM not specified [?] | No | — |
| CHG_QON | read through D7, pull through Q5 | none when the supervisor is off (diode reverse-biased, IR ≤ 25 nA) [V] | No | — |
| CC1_SNS, CC2_SNS | CC (VBUS domain) → 47 kΩ → FT_ea pins | ≤ 0.35 mA even with a 20 V fault once the switchable diode is on; until firmware turns it on, the FT pin has no clamp and a CC fault above about 7 V exceeds its limit | No | accept (needs a faulty source while the supervisor is in reset), or add a clamp to AON |

**Sequencing at pack connection** [E from `REVIEW-power.md` 4.2 and the parts]: protector VDD (1 ms)
→ DSG on after about 13 ms → charger BATFET after about 20 ms → ship FET Q1 ramps over 0.05…0.5 s, so
VSYS (and VMOT behind its fuse) rises slowly → the always-on TPS62933 starts above its UVLO with a
5 ms soft start → `+3V3_AON`. The supervisor leaves reset at POR (about 1.7 V) with factory option
bytes, i.e. while the rail is still ramping; this is allowed (functional down to VPDR [V DS 3.7.1]),
but BOR_EN = 1 (2.9 V rising) makes it wait for a settled rail. The switched rails stay off until
firmware enables them; the motor drivers see VM rise with both inputs low; the ESC powers up unarmed.

### 4.3 The always-on 3.3 V regulator

Load [E, from verified parts where stated]:

| Load | Current |
|---|---|
| Supervisor at 64 MHz | 8.6 mA typ run [V DS Table 28], about 10…15 mA with peripherals |
| Gyro, monitor, switch, VREF divider, LED, pull-ups when low | 0.65 + 0.64 + 0.02 + 0.22 + 1.2 + up to 3 mA |
| Sounder while sounding | about 60 mA average, up to 0.2 A in each pulse (16 Ω coil) |
| Sensor rail | VL53L8CX carrier 100 mA typ, 150 mA peak [V Pololu]; one VL53L4CD carrier ranging 25 mA typ, 40 mA peak [V Pololu, ST 22…24 mA]; flow board 6 mA plus two white LEDs [V PixArt, LED current not stated]; two encoders (not stated, about 5…10 mA each); barometers 12 µA; about 175 mA typical, 250 mA peak, in line with the author's 245 mA |
| Total | about 0.2 A typical, 0.37 A peak |

Against the design: the block's design point is 0.5 A, the TPS62933 is a 3 A part, the 4.7 µH
APS0650M4R7A has Isat 10.1 A and Irms 7.07 A [V Coilank], the load switch 2 A [V]. Loss in the
regulator at 0.37 A from 12.6 V: about 0.2…0.25 W at 85 % efficiency, some 20 °C rise in SOT-583 [E].
All within limits.

Dip when the sensor rail switches on: the slew is 3.3 V over about 1.6 ms (CT = 1 nF [V 7.6]), so the
inrush is C × 2 V/ms: 40 mA for 22 µF, about 120 mA if the carriers add 40 µF of their own [E]. When
the forward sensor fires, its supply pulses reach 150 mA [V Pololu]. Against 2 × 22 µF output (about
30 µF effective) and a loop of a few tens of kHz, a 150 mA step costs about 20 mV [E]. Far from the
2.8 V brown-out level. The real risk on this rail is not a dip but a short: finding 4.

### 4.4 The I2C buses

**Main bus** (charger 0x6B, monitor 0x40, switch 0x70, supervisor; 3.3 kΩ to AON): capacitance
about 10 (charger, not specified) + 4 (monitor, not specified) + 28 (TCA9548A max [V SCPS207H 5.5]) +
5 (supervisor) + 1 (pad) + 20 (10 cm of trace) = 68 pF [E]; tr = 0.8473 × 3.3 kΩ × 68 pF = 190 ns,
under 300 ns [V Eq. 2 form]. Sink current alone: 1.0 mA. Bootloader target 0x5D does not collide.

**Channels** (2.0 kΩ to SNS each, leads 5…15 cm, carriers with their own pull-ups): with a channel
selected the two sides are joined below the pass-gate voltage, so the pull-ups add up: 3.3 kΩ ‖ 2.0 kΩ
‖ 10 kΩ (VL53L4CD carrier [V Pololu schematic]) = 1.13 kΩ, about 2.6 mA at VOL = 0.4 V and 2.9 mA at
0 V [E]: at the 3 mA fast-mode limit (finding 12). Rise time with about 110 pF joined (68 pF main +
7.5 pF channel + 15 pF lead + 10…20 pF carrier) is about 105 ns [E]; with 4.7 kΩ on the channels about
150 ns. Addresses behind each channel: 0x29 (VL53L8CX, VL53L4CD, each alone on its channel), 0x5C
(each barometer alone); plus the main bus's 0x40, 0x6B, 0x70 which are visible on every channel: no
conflict [V ST/Pololu addresses].

**A stuck sensor or a shorted lead** (SDA or SCL held low): it blocks the main bus only while its
channel is selected; nothing on other channels is affected. Recovery is in hardware: MUX_RST low
deselects every channel within 500 ns [V SCPS207H trst], the main bus is free, then the firmware
power-cycles the sensor rail. A lead shorted to the sensor rail is harmless. A lead touching a motor
wire (12.6 V) exceeds the switch's 7 V channel rating [V 5.1]; the pass gate then still limits the
main side to about its pass voltage, so the charger and monitor survive [E]. Only the bumper and duct
barometer lines have ESD protection (finding 11).

**RESET held low by a pull-down.** Acceptable. Table 4-1 asks for a pull-up "if not used"; sections
7.4.1 and 7.5.5 say it "must be connected to VCC through a pull-up resistor", whose purpose is a defined
level, not a high one. The pin is driven push-pull by the supervisor, the pull-down gives a defined low
while the supervisor is in reset or in the bootloader (which itself pulls PB13 down [MUX_RST is on PD5 since layout stage 6, where the
bootloader does not pull: note at the top]), and 470 kΩ × ±1 µA
input leakage is at most 0.47 V against VIL 0.99 V [V 5.3, 5.5]. The cost is that the switch is
disabled until the firmware releases it; the charger and monitor do not depend on it.

### 4.5 Inrush and charge-direction current

Capacitance counted from the netlist:

| Node | Parts | Nominal | Effective at 12.6 V [E] |
|---|---|---|---|
| VSYS | C2, C3, C19…C23, C81, C82 (10 µF 1206 X5R), C4, C24, C83 (100 nF) | 90.3 µF | about 36 µF |
| BAT_IC | C8, C9 | 20 µF | about 8 µF |
| VMOT (behind F2) | C39, C44, C49 (100 µF electrolytic), C42, C47, C52 (10 µF), C41, C46, C51 (100 nF) | 330 µF | about 252…372 µF |
| VFAN (behind F3) | C79 (10 µF) + the ESC's own | 10 µF + ESC | 4 µF + typically 220…470 µF (Holybro ships a 330 µF part for 6S [V]) |
| Total | | | about 0.3 mF without the ESC, 0.6…0.85 mF with it |

Inrush when the protector closes with Q1 already on (the worst case of `REVIEW-power.md` 4.2, path
0.14 Ω): peak about 90 A, τ = 0.14 Ω × 0.85 mF ≈ 0.12 ms, above 24 A for about 1.3 τ = 0.16 ms against
tSCD ≥ 0.53 ms [V there]. No trip, with less margin than before; the earlier limit of about 2 mF total
still holds [E]. At first connection Q1's slow ramp keeps it far lower.

Fuses: the energy into an RC charge is I²t = V²C / 2R. Into VMOT (312 µF, R ≈ 0.16 Ω): 0.16 A²s; into
an ESC with 470 µF: 0.23 A²s; hot-plugging the fan lead with only the board's ceramics as source (R ≈
0.05 Ω, 330 µF): 0.5 A²s. Against 5.566 A²s melting (8 ms) [V], that is 3…9 %, below the usual 20…30 %
for many repeated pulses [E]. No nuisance opening.

VM ramp: the DRV8231A allows at most 2 V/µs on VM [V 6.1]. In the same worst case the ceramics on
VSYS and VMOT (about 50 µF) charge first through 0.14 Ω (τ ≈ 7…8 µs, about 1.6…1.8 V/µs) while the
electrolytics' ESR holds them back [E]. Close to the limit; hybrid capacitors (finding 2, 30 mΩ) bring
it to about 0.3 V/µs.

Charge direction: in slow decay the braking current circulates in the low-side FETs, not into VM.
Regeneration happens only when the duty drops below the back-EMF; each N20 can return at most about
EMF / R ≈ 0.75 A, three of them 2.3 A, below OCC's 4 A minimum [E]. A fan ESC braking regeneratively is
the real risk (finding 7); OCC recovers on load detection, so
it would cut the robot off briefly rather than until docking [V SLUSCU0L Table 6-2 as read in `REVIEW-power.md` 4.1], but a trip during cleaning is still a
fault.

### 4.6 Motor drive

- **Current limit.** At 1 A it is a short-circuit limit only: the stall current (0.79…0.87 A at
  12.6 V, cold) never reaches it. In a stall the motor dissipates about 12.6 V × 0.8 A = 10 W, which an
  N20 does not survive for long, and the SH contacts carry 80…109 % of their 1.0 A rating. Firmware
  stall detection (current reading plus encoder) remains the primary protection; a limit of about
  0.55…0.6 A makes the hardware act in a stall, keeps the contacts at 60 %, and still gives about
  70 % of the stall torque, far above what wheels and brush need in normal running [E] (finding 3).
- **Slow decay** (one input high, the other with inverted PWM): right for this part. The current
  mirror is on the low-side FETs, so the reading is valid in both drive and brake phases
  ("allowing for the motor winding current to be sensed in both the drive and brake low-side
  slow-decay periods") [V 7.4.2.1]. Coast (both low) gives no reading and puts the driver to sleep
  after 0.8…1.5 ms.
- **PWM:** 25 kHz with 11 bits (TIM3, TIM15 at 64 MHz) [E]. tPD ≤ 1 µs and 220 ns edges [V 6.5] leave
  the duty usable from about 3 % to 97 % [E]. tOFF of the current regulation is 25 µs, shorter than the
  40 µs period: fine.
- **What the supervisor sees:** 2.25 V/A (1.5 kΩ × 1500 µA/A), averaged by 10 kΩ / 10 nF (corner
  1.59 kHz, 0.1 ms lag), gain error ±6 % at 1 A [V AERR], larger at small currents (Figure 6-9, by
  eye). The regulation comparator sees the unfiltered IPROPI (blanking 1.4 µs); TI suggests a small
  capacitor at the pin if switching noise causes false chopping [V 7.4.2.2]. Pads for one would cost
  nothing.
- **Bulk capacitance:** ripple per driver about I × √(D(1−D)): 0.4 A rms at 0.8 A and 50 % duty; the
  electrolytic, with lower impedance than the derated 4 µF ceramic at 25 kHz, takes most of it [E].
  Rated 100 mA: finding 2.

### 4.7 The fan connection

- **Fuse F3:** 5 A very fast. 3 A continuous is 60 % of rating; with the datasheet's 25 % continuous
  derating and about 96 % at 60…70 °C (graph), the allowance is about 3.6 A [V + E]. The spec's 5 A for
  1 s is 100 % of rating, whose opening time is "4 hours minimum" [V]. Capacitor inrush is 3…9 % of the
  melting I²t (4.5). Adequate. The time-lag 0452005 (53.72 A²s, 200 % opens in 1…60 s [V 452/454]) would
  be more tolerant of a brutal start and slower on a real fault; keep the very-fast part unless a chosen
  ESC opens it.
- **What a typical open-firmware ESC needs and gives** (documents read; assumptions marked):
  BLHeli_S: servo PWM 1…2 ms, Oneshot125/42, Multishot, DShot150/300/600 [V manual]; BLHeli_32 the
  same and DShot up to 1200, KISS-compatible serial telemetry from 32.1 [V manual]; AM32: servo PWM,
  DShot300/600, bidirectional DShot, KISS telemetry [V README]; its code enables the signal input's
  MCU pull-up, and sends telemetry push-pull at 115200 baud, 8N1, 10-byte frames [V source code];
  Bluejay: DShot only, telemetry only over the signal wire [V README]. Signal levels are not stated in
  any document found; a 3.3 V high suits ESCs whose input is a 3.3 V MCU pin (ASSUMPTION, consistent
  with the code). Telemetry is at the ESC MCU's level, 3.3 V on the STM32 targets (ASSUMPTION from the
  code); the board's buffer accepts up to 5.5 V either way.
- **Braking:** damped light (regenerative) is the BLHeli default [V]; non-damped is selectable from
  BLHeli_32 32.4 on "for most ESCs" [V]; AM32 has brake-on-stop and drag-brake settings whose shipped
  defaults I could not read [?]. Finding 7.
- **Bulk on the board:** none needed beyond the 10 µF. The ESC's power stage needs its own low-ESR
  bulk at its terminals (manufacturers ship or recommend one [V Holybro]); capacitance on this board
  would sit behind the lead's inductance, add inrush to the protector and the fuse, and do nothing for
  the ESC's switching loop.

### 4.8 Fit

Courtyard areas from the board file (courtyard where the footprint has one, else pads and body
grown by 0.25 mm; this gives 5268 mm², slightly more than `NOTES.md`'s 5124 mm² by a different box
rule). "Top only" = connectors and parts taller than about 2.3 mm (XIAO, three electrolytics, three
power inductors, sounder 3.0 mm, push-button 2.8 mm) [E heights from the STEP models].

| Block | Connectors (top) | Tall (top) | Rest | Test pads, holes | Sum (mm²) |
|---|---|---|---|---|---|
| Vision and fan | 297 (4) | 455 (XIAO) | 264 (24) | — | 1016 |
| Motor drive | 175 (3) | 207 (3 caps) | 458 (40) | — | 840 |
| Sensing | 330 (8) | — | 410 (44) | 34 | 773 |
| Pack protector | 316 (2) | — | 384 (31) | — | 701 |
| Charger | 56 (1) | 101 (L2, SW1) | 370 (34) | — | 528 |
| Supervisor | 29 (Tag-Connect) | 102 (sounder) | 312 (18) | 34 | 476 |
| USB-C input | 102 (1) | — | 86 (7) | — | 188 |
| 5 V regulator | — | 65 (L3) | 123 (12) | — | 188 |
| 3.3 V regulator | — | 65 (L1) | 116 (11) | — | 181 |
| Monitor | — | — | 74 (7) | — | 74 |
| main.ato (pull-ups, 14 test pads, 4 holes) | — | — | 14 | 94 + 196 | 304 |
| **Total** | **1304** | **997** | **2610** | **357** | **5268** |

| Board | Top side: top-only parts | Bottom side: everything else | Both sides: all |
|---|---|---|---|
| 39.6 cm² (3962 mm²) | 2301 mm² = 58 % | 2967 mm² = 75 % | 66 % |
| 49 cm² (4900 mm²) | 47 % | 61 % | 54 % |

A routable two-sided four-layer board of this kind tops out at roughly 50…60 % courtyard fill per side
[E, practice]. So 39.6 cm² does not fit as drawn, 49 cm² is marginal, and the top side is the binding
constraint at 39.6 cm². With the board lowered to 2.5 mm underneath, bottom parts must stay under about
1.5 mm to keep a real gap: the 1206 MLCCs (1.6 mm class), 2410 fuses, SMA diode and HSOP drivers then
also belong on top [E].

Ways to make it fit, most effective first [E, savings are courtyard areas]:

1. **Take the XIAO off the board** onto a small carrier at the camera, joined by one 4-wire lead (5 V,
   GND, TX, RX): −470 mm² of top area, and it removes the 15.0 mm vs 12.3 mm height conflict. Its
   decoupling, diode and series resistors can go with it.
2. **Move the pack protector into the pack** (BQ77915, two FETs, sense resistor, cell filters, the
   4-pin XH sense connector): −700 mm². The pack then has power, NTC and nothing else; this is how
   packs are normally built, and it also puts the 15 A fuse and the protector side by side.
3. **0402 passives** for the 153 resistors and small capacitors now in 0603: about −650 mm².
4. **Fewer, smaller connectors:** one lead to a small nose board for the forward sensor and the three
   drop sensors (with the I2C switch or just their four channels on it): −4 connectors, about −150 mm²;
   SH instead of XH for the fan signal (104 → 35 mm²) and instead of PH for the camera light, the button
   and the thermistor (56 → 25…35 mm² each), or camera light and button on one 4-pin SH: about −200 mm²;
   a vertical XT30 or soldered pack leads with strain relief instead of the horizontal XT30 (229 mm²):
   about −100 mm².
5. **0805 instead of 1206 MLCCs** where the value exists at the voltage (10 µF 25 V, 22 µF 10 V): 29
   parts, about −270 mm².
6. **Hybrid capacitors** (finding 2) in 6.3 × 5.8 mm, or two 22 µF 35 V 1210 MLCCs per driver instead of
   the electrolytic: −100…150 mm² and less height.
7. **Bare test vias or 1.0 mm pads** instead of 1.5 mm square pads (24): about −110 mm².
8. **Smaller packages:** DRV8231A in WSON (2 × 2 mm, 66.5 °C/W, fine at ≤ 1 A): about −100 mm²; sounder
   of 5 mm class: −70 mm²; 1206 fuses where a 5 A part exists [?]: about −50 mm²; the 5 V converter
   rated for its 0.4 A load (smaller inductor) instead of the 3 A design: about −80 mm².
9. **Motor drivers at the motors:** possible but each would need its own connector and supply; it
   saves about 300 mm² here and adds two boards. Not recommended before items 1…8.

Items 3…8 alone remove about 1800 mm² (to about 3450 mm²: 44 % of two sides at 39.6 cm², 35 % at
49 cm²). With items 1 and 2 as well, about 2300 mm²: comfortable on 39.6 cm².

**Layers: four** (signal and parts / solid GND / power pours for VSYS, VMOT, 3.3 V / signal and parts).
Reasons: parts on both sides need a reference plane under each; three switching converters (two at
500 kHz, the charger at 750 kHz) and three PWM bridges need short, closed current loops over unbroken
ground; the ADC readings and the gyro sit next to them; leads leaving the board need a low-impedance
ESD return; and the 0.4 mm-pitch charger QFN and the LQFP64 escape more easily. Six layers would add
cost without solving anything that four do not [E].

### 4.9 What the control side still lacks

- **Supply supervisor or reset chip:** not needed once BOR_EN = 1 is programmed and read back
  (finding 14). An external voltage detector on NRST would cover a missed option-byte step; cheap,
  optional.
- **Protection on leads that run through a vacuum:** findings 4, 5, 11. SH connectors have no latch;
  use the shrouded housings with adhesive or a retention clip, or JST GH where stock allows.
- **Motor return grounding:** the motor current loop is VMOT capacitor → high-side → motor →
  low-side → GND pin and pad → capacitor; keep it local to each driver, with the bulk capacitor's
  ground, the driver's pad vias and RIPROPI's ground together, and keep the encoder ground (J6/J7 pin
  1) and the sensor grounds out of that area. The motor current does not use the encoder GND wire.
- **Battery voltage if the monitor fails:** the charger's ADC also measures it, but over the same
  bus; finding 9 adds an independent divider.
- **Programming in the robot:** the Tag-Connect needs an access hole or a cable route in the shell;
  finding 10 makes the debug pads a bootloader port too. The vision module has its own USB and Wi-Fi
  for its updates. An update of the supervisor through the vision module would need the link on a
  bootloader USART (USART1 PA9/PA10 or USART3 PC10/PC11) and a firmware jump to the bootloader
  (decision 7).
- **Conformal coating keep-outs:** barometer port (U11, and the duct barometer), XIAO module and its
  antenna connector, USB-C, XT30, every JST header, Tag-Connect and test pads, the push-button, the
  sounder's sound port, electrolytic vents.
- **Fiducials and a board version marking** for assembly and service.

---

## 5. Decisions for the owner

1. **Motor current limit.** (a) Keep 1 A (short-circuit limit only); (b) about 0.6 A, acting in a
   stall; (c) (b) plus a resettable PTC per motor (independent of firmware). *Recommendation: (b);
   add (c) for the brush roll if jams are expected.*
2. **Forward sensor supply.** (a) Keep 3.3 V, measure AVDD on the carrier; (b) raise the always-on rail
   to about 3.45 V; (c) a carrier powered directly at 3.3 V AVDD. *Recommendation: (a) first, then (b)
   if AVDD < 3.15 V; keep that lead under 8 cm in either case.*
3. **Vision module place.** (a) On this board (height conflict, 470 mm²); (b) on a small carrier at the
   camera with a 4-wire lead. *Recommendation: (b).*
4. **Pack protector place.** (a) On this board; (b) in the pack. *Recommendation: (b) if the pack is
   built for this robot anyway.*
5. **Sensor-rail protection.** (a) As is; (b) current-limited switch; (c) (b) plus a separate, limited
   encoder supply. *Recommendation: (c).*
6. **Hardware motor interlock.** (a) None (watchdog and firmware); (b) INA228 alert as break input on
   TIM15 (brush) as wired today, configured in firmware; (c) wheel PWM moved to TIM1 with break inputs,
   a new pin plan that avoids every bootloader pin. *Recommendation: (b) with decision 1(b).*
7. **Updating the supervisor in the robot.** (a) Tag-Connect through an access hole; (b) bootloader
   serial on the debug pads (PA9/PA10); (c) through the vision module. *Recommendation: (a) and (b).*
8. **Board size and layers.** (a) 39.6 cm² with parts moved off the board (decisions 3, 4); (b)
   49 cm² with 0402 and fewer connectors. *Recommendation: four layers either way; (b) if the bay
   allows, plus decision 3 for the height.*

---

## 6. What I could not check

- **XT30 polarity:** AMASS's drawing has no + / − marks; only the KiCad contributor's silk supports the
  netlist. A real part must settle it.
- **Sounder pad numbers:** the maker's drawing shows which corners are coil and dummy, but not the
  supplier footprint's numbering; I only know that pads 1 and 3 cannot both be coil.
- **Carriers:** the dropout of the 3.3 V regulator on the VL53L8CX carrier; how its NXS0108 translator
  behaves with 2.0 kΩ external pull-ups and 5…15 cm leads; the type and Ioff of the input buffers on the
  flow board (read from a schematic image, not a parts list); the white-LED current on the flow board;
  the encoder output stage, supply current and wire gauge of the N20 motors and their cable's pin order.
- **ESCs:** documented signal levels, the input pull-up value, AM32's shipped brake defaults, whether
  an ESC stops on DShot signal loss, and real input capacitance and start current of the ESC finally
  chosen.
- **Documents:** the current Littelfuse revisions (littelfuse.com refused automated download; 2013 and
  2008 sheets used); the NCC MVE ESR at 100 kHz (not published); a Tag-Connect-hosted copy of the
  TC2030-IDC-NL footprint drawing (a third-party copy was used); the Seeed datasheet sections cited by
  the vision block (I checked the footprint and pad names against Seeed's library files only); the USB
  Type-C VCONN behaviour on the second CC pin; the Coilank DCR discrepancy.
- **Passives:** UNI-ROYAL, YAGEO and Samsung datasheets (values from supplier lines only), MLCC DC-bias
  curves, which set the effective capacitances in 4.5.
- **Not measured:** every [E] above, in particular the ripple share of the bulk capacitors, the
  inrush, the dips on `+3V3_AON`, and the pack drain in each default state.

Reviewer: Claude (independent check)

---

## 7. Changes made after the review

Date: 2026-12-03, same day. Only the items A to K below were changed in the `.ato` files; the board was rebuilt (two builds after the new nets, the offline build succeeds), the footprints were re-parked
(`place_new.py --repark`: 312 footprints, courtyard sum 5462 mm2 = 137.9 % of the 3962 mm2 outline, against 129 % before; nothing is laid out), `netlist.md` was rewritten (312 components, 222 nets). DRC: 199 `silk_overlap`,
199 `silk_over_copper`, 1 `silk_edge_clearance` (silk only, holding-area reference text), 499 `unconnected_items` (nothing is routed), 2 `lib_footprint_mismatch` warnings (stock USB-C and Tag-Connect footprints).
Designators of freed numbers were handed out again (C39, C44, C49, R91 ...): the numbers in sections 1 to 4 above refer to the board as reviewed.

- **A (finding 2, bulk capacitors).** Three NCC EMVE250ARA101MF80G replaced by Panasonic EEH-ZA1E101XP (C264047, the part service found it by LCSC number only). Panasonic ZA sheet: 2000 mArms at 100 kHz / 105 C, ESR 30 mohm max at 100 kHz,
  10 000 h at 105 C, 6.3 x 7.7 mm, negative marking on the can. Polarity: pad 1 = plus (chamfer side of the footprint), as for the old part; to be checked on a real part (footprint not compared with Panasonic's land pattern).
- **B (finding 3, current limit).** `rvr_t` 4.7 k to 15 k: VREF = 3.296 V x 10 / 25 = 1.318 V, ITRIP = 1.318 / (1.5 k x 1500 uA/A) = 0.586 A (Eq. 3). Range 0.52 to 0.65 A (rail +-2 %, 1 % resistors, AERR about +7 / -5.5 % at 0.6 A read from Fig. 6-9;
  the data sheet's +-6 % is for 1 A only). Reading unchanged at 2.25 V/A, full scale at 3.3 V = 1.47 A; the IPROPI clamp relative to VREF holds the reading near 1.32 V at the limit. Comments now say the limit acts in a stall and at start-up.
- **C1 (finding 4, sensor rail).** TPS22917 replaced by TI TPS2553DBVR (SLVS841G, read): limit set by 59 k 1 % = 0.40 to 0.50 A (Eq. 1 and 3; 396..502 mA with the resistor), default off through the existing 470 k on EN, auto-retry (constant current, then thermal cycling at
  135 C), 2 us response. No output discharge in this version (only TPS25530-1, not in the part service): added q_dis AO3400A + 47 ohm, gate held high by 100 k to AON and pulled low by q_inv (gate = SNS_EN), so the discharge is on whenever SNS_EN is low or floating.
  Into a short: 0.45 A for as long as the thermal cycle allows, about 60 mV dip on `+3V3_AON` (same method as 4.3), no reset.
- **C2 (encoder supplies).** Nets `+3V3_ENC_L` and `+3V3_ENC_R`, one per connector: AON -> TPS2553DBVR (ILIM tied to IN: 50 / 75 / 100 mA) -> DFLS130L-7 Schottky (30 V) -> pin 4. Fed from AON so that a motor-connector fault cannot touch the sensor rail; EN wired to `+3V3_SNS`
  so the encoders are off with the sensor rail (a sensor-lead short therefore also switches them off). Short to ground: at most 100 mA, no thermal cycling (0.25 W). 12.6 V from 1 A: blocked by the diode, about 0.15 mA leakage at 25 C (Fig. 2), pull-ups pass 1.1 mA per line into the clamps.
  At 10 mA per encoder: 3.22 V - 0.13..0.17 V diode (Fig. 1, 25 to 0 C) = 3.05 V or more. ASSUMPTION: encoder minimum supply 2.7 V (the motor sheet says 3.3 / 5 V; no encoder datasheet found); a 100 k pull-down per feed holds the nets at 0 V when off.
- **D (finding 5, clamps).** Five BAT54S (Diodes DS11005, read: IO 200 mA, IFRM 300 mA, VF 0.4 V at 10 mA) to GND and AON on ENC_L_A/B, ENC_R_A/B and FAN_THR, supervisor side of the 1 k. Injection into AON for a 12.6 V fault = 8.9 mA, 1.4 mA for 5 V. Comments in
  `motor_drive.ato` and `vision_fan.ato` corrected (the ESD2CAN24 is an ESD part only).
- **E (finding 11, lead ESD).** Four more TPD4E001DBVR (u6 forward sensor, u7 drop L and C, u8 drop R and flow SCK/MOSI, u9 flow MISO/CS/INT), VCC on `+3V3_SNS`, 100 nF each. 1.5 pF typ per channel: 2 ns on the 165 ns I2C rise time; no series resistance on I2C.
- **F (finding 8).** `r_fl_cs_pu` (100 k) now goes to `+3V3_SNS`; it stays on the supervisor side (net FLOW_CS), not on the connector side of R80 as the review wrote, to keep the divider with the 4.7 k out of the low level.
- **G (finding 12).** Channel pull-ups 2.0 k to 4.7 k (12 parts): low-level sink 1.8 mA (3.3 k || 4.7 k || 10 k = 1.62 k), rise time 165 ns at 120 pF, 206 ns at 150 pF.
- **H (finding 9).** VSYS -> 1.0 M -> `VSYS_SNS` (PA6, ADC_IN6) -> 270 k -> GND, 100 nF at the pin: 12.6 V -> 2.68 V, 14 V -> 2.98 V, 9.9 uA at 12.6 V. Source resistance 213 k needs the capacitor (20 000 x the 5 pF sample capacitor); sample at 100 Hz or slower.
- **I (finding 10).** DBG_TX/DBG_RX moved to PA9/PA10 (USART1, AF1), the ROM bootloader's USART1 (AN2606 Rev 71 Table 112, 8E1). PA9/PA10 are the UCPD dead-battery pins (DS Table 12, note 4): at reset a pull-down may appear on PA8 and PB15, which are unconnected here,
  and the pads see only FT_d's higher leakage (4.5 uA). Firmware should strobe UCPD1_STROBE (RM0444 7.3.16). PD5/PD6 are spare now (`SUP_NC_PD5`, `SUP_NC_PD6`); `SUP_NC_PA6/PA9/PA10` are gone.
- **J (finding 1, sounder).** MLT-8530 with its transistor, diode, 10 uF and gate resistor removed; Murata PKLCS1212E4001-R1 (JGB40-1584B, read) on BUZZ through 1 k (sheet 12-4: 1 to 2 k), no DC (12-3). 75 dB min at 10 cm for 1.5 V square wave at 4 kHz, max 12.5 Vo-p; the sheet gives no
  capacitance or resonance besides the 4 kHz test frequency. The part is marked last-time-buy by one distributor (2027-03-31): check before ordering. Land pattern not compared with Murata's (12.4 / 10.0 mm).
- **K (finding 18, comments).** CC sense 47 k (supervisor.ato), TCA9548A 20 / 28 pF and the main-bus sum 68 pF, 190 ns (main.ato), fan VH header (XT30 now), the 6.8 uH inductor's Isat 7.07 A, the "clamp" claims in the motor and fan blocks. SPEC.md was not edited (still says 100 k, `+3V3_SNS` switch text, debug on PD5/PD6).

### Not acted on yet

- Finding 6 and decision 2: forward-sensor supply at the bottom of its range (measure AVDD; maybe 3.45 V on AON; keep that lead under 8 cm).
- Finding 7: fan start against OCD1 and ESC braking (firmware and ESC settings).
- Finding 13: gyro I2C-disable bit as the first SPI write (firmware). Finding 14: option bytes BOR_EN, IWDG_SW, IWDG_STOP (manufacturing list in SPEC.md, not edited).
- Finding 15: XT30 polarity (check on a real part). Finding 19: LPS27HHW centre pad. Findings 16, 17, 20: notes, no change.
- Decisions 3 and 4 (vision module and pack protector off this board), 5 is done as option (c), 6 (hardware motor interlock, TIM15 break input and the wheel PWM on TIM1), 7 (PA9/PA10 pads now exist; the Tag-Connect access hole is open), 8 (board size, layers), decision 1(c) (PTC per motor).
- Section 4.8 fit (137.9 % of the board's area in courtyards now), 4.9: reset chip, conformal-coating keep-outs, fiducials. SPEC.md net tables and module lists (new nets `VSYS_SNS`, `+3V3_ENC_L/R`; moved DBG pins).

### Review items I think are wrong or incomplete

- Finding 5 says the always-on rail "always" draws more than the 9 mA a clamp returns: in sleep it does not; the clamp is safe because a motor wire can only be at 12.6 V while the drivers are awake (supervisor running, more than 10 mA).
- Finding 10 does not mention that PA9/PA10 are the UCPD dead-battery pins; the move is safe here for the reason given in I.
- Finding 3: the +-6 % current-mirror error holds at 1 A only; at 0.6 A the graph shows about +7 / -5.5 %.
- Finding 4 asks for a switch with discharge "or" a limit: the only TPS255x with output discharge (TPS25530-1) latches off and was not in the part service.

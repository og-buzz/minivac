# Power and motor-drive parts research (3S 18650 robot vacuum)

Researched 2026-12-02. Load: 3 x 18650 in series (9.0 to 12.6 V), 10 to 15 W brushless fan, three N20 brushed motors, camera/wifi controller, I2C sensors. Aims: reliability and battery life.

**How to read this file.**
- "DS" means I downloaded the manufacturer datasheet PDF and read the figure from its text. The URL is the PDF.
- "DS graph" means I read the figure off a plotted curve in the datasheet (approximate).
- "Page" means a manufacturer or shop page read through the fetch tool.
- "Excerpt" means a search-result excerpt of a manufacturer page. The PDF itself could not be opened because analog.com blocked the download. Treat these as weaker.
- "Listing" means a seller claim that is not a datasheet.
- Anything marked **NOT VERIFIED** was not confirmed. Where a part number is given without a price, no price was shown on the pages I read.
- Typ = typical, max = guaranteed maximum. Quiescent figures are at room temperature unless stated.
- Text under "Reading" is my interpretation, not a manufacturer statement.

---

## 1. Cell protection and balancing (3S)

| Part | What it is | Key figures | Source |
|---|---|---|---|
| **BQ77915** (TI) | 3S to 5S (stackable to 20S) protector IC, thresholds factory-programmed per orderable variant, with autonomous balancing | OV 3 to 4.575 V (+/-10 mV); UV 1.2 to 3.0 V (+/-18 mV); OCD1 -10 to -85 mV; OCD2 -20 to -170 mV; SCD -40 to -340 mV across a sense resistor; supply 8 typ / 15 max uA normal, 2 typ / 3 max uA HIBERNATE, 0.5 uA max SHUTDOWN; internal balancing FETs up to 50 mA (external FETs allowed); balancing adds to 48 typ / 80 max uA supply; fault recovery by timer or load removal, selected per variant; open-wire detection; separate charge/discharge over-temperature | DS: https://www.ti.com/lit/ds/symlink/bq77915.pdf |
| **BQ76905** (TI) | 2S to 5S monitor + protector, I2C, with a coulomb counter (also covers topic 6) | Normal 32 to 175 uA, SLEEP 6 uA, DEEPSLEEP 2.7 uA, SHUTDOWN <1 uA; host-controlled balancing (needs the MCU); low-side NFET drivers with optional autonomous recovery; 16-bit voltage ADC (4 mV typ cell accuracy); 24-bit coulomb counter, +/-200 mV range; 45 V tolerance on cell pins | DS: https://www.ti.com/lit/ds/symlink/bq76905.pdf |
| **S-8254A** series (ABLIC) | 3- or 4-cell protection IC, no balancing, external FETs, thresholds set by variant suffix | OV 3.90 to 4.45 V (+/-25 mV); overdischarge 2.0 to 3.0 V (+/-80 mV); overcurrent 1 at 0.05 to 0.30 V (+/-25 mV), overcurrent 2 at 0.5 V, overcurrent 3 at VC1 - 1.2 V (three-level); supply 12 typ / 30 max uA operating, 0.1 uA max power-down; operating 2 to 24 V; delays set by external capacitors; 0 V charge option; Abs max 26 V | DS: https://www.ablic.com/en/doc/datasheet/battery_protection/S8254A_E.pdf |
| **BQ29330** (TI) | 2S to 4S AFE, I2C, needs a host or bq803x gauge | Supply 100 uA typ; sleep 30 typ / 50 max uA; shutdown 0.1 typ / 1 max uA; 4.5 to 28 V; integrated 2.5 V and 3.3 V LDOs and a cell-balance drive. Datasheet is from 2005. Orderable/active status **NOT VERIFIED**. | DS: https://www.ti.com/lit/ds/symlink/bq29330.pdf |
| **FIT0869 "18650 Battery Protection Module (12V 10A)"**, model HX-3S-01 (DFRobot) | Ready-made 3S board | $3.90 each. Overcharge 4.25 to 4.35 V +/-0.05 V per cell; overdischarge 2.3 to 3.0 V +/-0.05 V (a range, so the exact trip is not stated); working current 5 to 8 A, 9 to 10 A transient; short-circuit protection with delayed self-recovery; standby <6 uA. Balancing: **not stated on the page**. Chip and MOSFET brand are not stated. | Page: https://www.dfrobot.com/product-2476.html |
| Generic 3S "balance" boards (Newegg, Walmart, Lazada and similar) | Many sellers | Seller figures vary widely (overdischarge 2.3 to 3.0 V, standby "<6 uA" to a typo-looking "<30"). Cannot be relied on. **NOT VERIFIED** per board. | Listing: https://www.newegg.com/p/2S7-090G-01EN1 and https://www.walmart.com/ip/5579795658 (examples only) |

Behaviour after a trip (from the datasheets):
- BQ77915 and S-8254A are programmed per variant. BQ77915 recovers after a timer or once the load is removed. Confirm which variant is ordered.
- The DFRobot board says short-circuit recovery is delayed and automatic.

Known reliability problems with cheap boards (anecdotal forum evidence, not a survey):
- One teardown reports a cheap board whose output FETs failed shorted (suspected counterfeit MOSFETs): https://endless-sphere.com/sphere/threads/circuit-analysis-of-a-cheap-bms-and-why-you-shouldnt-use-one.103527/
- Another write-up reports a 3S 25 A board that stays latched after discharge protection while any load is still connected, and that needed a charger to recover. It also reports delay times set by loose component values (25 ms changed to 300 ms by one capacitor): https://320volt.com/en/bms-mosfet-modification/
- Cheap boards typically have no cell-count or thermistor protection, and balance current is only a bleed resistor (see the DFRobot listing, which states no balance data).

**Reading (shortlist, mine).** A bought-in 3S board gives you no verified thresholds, no temperature cutoff and no guarantee of the FETs. For maximum reliability use a chip-level design:
- BQ77915, with the variant chosen for 4.2 V OV, about 2.8 V UV, and a recovery mode that suits a robot that can be docked. It gives balancing with no firmware, 2 uA hibernate and temperature protection.
- BQ76905 if you also want the pack current and coulomb count from the same chip and are happy to have the MCU involved in balancing.
- S-8254A is the simplest and lowest-power option, but it has no balancing and no temperature protection.

---

## 2. Charging 3S inside the robot

| Part | Key figures | Source |
|---|---|---|
| **BQ24610** (TI) switching charger controller, 1 to 6 cells | VCC 5 to 28 V; +/-0.5% charge voltage; +/-3% charge current; up to 10 A (set by sense resistor); termination at a user-set minimum current; programmable safety timer; thermistor hot/cold suspend; input over-voltage and reverse protection; <15 uA off-state battery drain; <1.5 mA off-state input quiescent; "automatic system power selection from adapter or battery" (power path with external FETs) or a non-power-path option. In sleep it draws about 15 uA from the battery (DS table). | DS: https://www.ti.com/lit/ds/symlink/bq24610.pdf |
| **LT3652HV** (ADI), 2 A step-down charger | Input 4.95 to 34 V; up to 2 A (100 mV across sense resistor); float set by a divider, range covers 12.6 V; "recommended for new designs". Excerpt only: I did not read the electrical table. | Excerpt: https://www.analog.com/media/en/technical-documentation/data-sheets/3652hvfb.pdf and https://www.analog.com/en/products/lt3652hv.html |
| Ready-made 3S 12.6 V charger boards | One DC-jack 2 A board (Tinytronics) is listed as discontinued; others are Type-C boost boards or protection-only boards. Seller claims only; a "2 A" rating sometimes refers to input current. **NOT VERIFIED.** MP26123 2S/3S 2 A module (Tindie) returned HTTP 403, so I could not read it. | Listing: https://www.tinytronics.nl/en/li-ion-charger-with-dc-jack-3s-12.6v-2a |

Can the robot run while charging? Only with a power-path design. The BQ24610 datasheet says it can select the system supply from adapter or battery, but I read this from the feature list, not from a design example. Without power path, the load sits on the battery terminal and the charger sees the load current as battery current, which confuses termination.

**Reading (shortlist, mine).** BQ24610 plus a BQ77915 (or S-8254A) protector for a dock-contact charger. Input needs more than the 12.6 V full voltage plus headroom (a 15 to 19 V dock supply is typical; the datasheet range is 5 to 28 V). I did not find a ready-made BQ24610 3S module with verified numbers.

---

## 3. Step-down regulators from the pack

Pack range 9.0 to 12.6 V (a regulator must also survive the charger input if it sits on that rail).

| Part | Key figures | Source |
|---|---|---|
| **TPS62933** (TI), 3 A synchronous buck, SOT583 | 3.8 to 30 V in; 0.8 to 22 V out; Iq 12 uA typ (non-switching, PFM versions); shutdown 2 uA typ; 76 and 32 mOhm FETs; 200 kHz to 2.2 MHz. TPS62932 is the 2 A version with the same Iq. TPS62933F (forced PWM) is 125 uA; TPS62933O (out-of-audio) is 45 uA. | DS: https://www.ti.com/lit/ds/symlink/tps62933.pdf |
| **TPS560430** (TI), 600 mA, SOT-23-6 | 4 to 36 V in; Iq 80 typ / 120 max uA; shutdown 3 typ / 10 max uA; fixed 3.3 V option | DS: https://www.ti.com/lit/ds/symlink/tps560430.pdf |
| **LT8618** (ADI), 100 mA synchronous buck | 3.4 to 60 V in (65 V transient); about 2.5 uA no-load in Burst Mode (typ); spec table 1 to 4 uA with EN low, 1.7 to 12 uA enabled not switching. **Excerpt only.** | Excerpt: https://www.analog.com/media/en/technical-documentation/data-sheets/lt8618-8618-3_3.pdf |
| **TPS7A16A** (TI), 100 mA LDO | 3 to 60 V in; Iq 5 uA; 1 uA at shutdown; fixed 3.3 V or 5 V, or adjustable; 60 mV dropout at 20 mA; current limit and thermal shutdown | DS: https://www.ti.com/lit/ds/symlink/tps7a16a.pdf |
| **Pololu D24V22F5** (ready-made module, 5 V 2.5 A) | $26.95; 5.3 to 36 V in; about 1 mA no-load quiescent (typ), 85 to 95% efficiency depending on conditions; EN low draws about 5 to 10 uA per volt of VIN | Page: https://www.pololu.com/product/2858 |

Efficiency from the TPS62933 datasheet, Figure 8-18 (VIN 12 V, VOUT 3.3 V, 500 kHz, L = 4.7 uH). **Read by eye from the graph, so approximate (+/- 2 points):**

| Load | Efficiency |
|---|---|
| 1 mA | about 81% |
| 10 mA | about 89% |
| 100 mA | about 91% |
| 1 A | about 94% |

Efficiency at 1, 10, 100 mA and 1 A for the other parts was **NOT VERIFIED** (not extracted). The TPS560430 Iq of 80 uA means it cannot be an always-on rail. The Pololu module at about 1 mA quiescent is also unsuitable for always-on use.

**Reading (shortlist, mine).**
- Main 5 V rail (camera, wifi, 3.3 V LDO or second buck): TPS62933, which is the best verified figure in this list for light-load current (12 uA) with 3 A output.
- Always-on rail (MCU, gauge, wake logic): LT8618 if its excerpt numbers hold, or TPS7A16A in 3.3 V fixed (5 uA Iq, simple, but linear: at 12 V in, losses equal 3x the output power, so keep that rail under about 10 mA).

---

## 4. Brushed motor drivers for the N20 motors

| Part | Supply | Current | RDS(on) | Sleep | Sensing / limit | Faults | Source |
|---|---|---|---|---|---|---|---|
| **DRV8231A** (TI), single H-bridge, WSON 2x2 or HSOP | 4.5 to 33 V | 3.7 A peak (OCP trip) | 300 mOhm HS + 300 mOhm LS (600 total) | 1 uA typ at 24 V (entered with IN1 = IN2 = 0; no nSLEEP pin) | IPROPI current mirror with VREF current regulation; DRV8231 (no A) uses an external shunt | UVLO, auto-retry OCP (3 ms retry typ), thermal shutdown; datasheet lists "Vacuum robot" as an application | DS: https://www.ti.com/lit/ds/symlink/drv8231a.pdf |
| **DRV8876** (TI), single H-bridge | 4.5 to 37 V | 3.5 A peak, 700 mOhm HS + LS; DRV8874 is 200 mOhm, 6 A peak | 700 mOhm | 1 uA typ / 5 uA max at 24 V (nSLEEP) | IPROPI (1000 uA/A) and adjustable current regulation, two IMODE options | UVLO, OCP (3.5 to 5.5 A trip, 2 ms retry typ), thermal, charge-pump UV; nFAULT | DS: https://www.ti.com/lit/ds/symlink/drv8876.pdf |
| **TB6612FNG** (Toshiba), dual H-bridge | VM 4.5 to 13.5 V (abs max 15 V) | 1.2 A avg / 3.2 A peak per channel | about 0.5 Ohm (upper + lower, typ) | standby IM(STB) <1 uA max | none | thermal shutdown, low-voltage detect | DS: https://www.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf |
| **DRV8837/8838** (TI) | VM 0 to 11 V, **abs max 12 V**. Not suitable above 11 V, so not for a 12.6 V pack. | 1.8 A | 280 mOhm | 30 nA typ / 95 nA max | none | OCP, UVLO, thermal | DS: https://www.ti.com/lit/ds/symlink/drv8837.pdf |
| **DRV8833** (TI), dual | VM 2.7 to 10.8 V, abs max 11.8 V. Not suitable for 12.6 V. | 1.5 A RMS per bridge | 360 mOhm | 1.6 typ / 2.5 max uA | current limit by external sense resistor | OCP, UVLO, thermal | DS: https://www.ti.com/lit/ds/symlink/drv8833.pdf |

Ready-made modules:
- **Pololu #4035, DRV8874 carrier**, $11.94: 4.5 to 37 V, about 2.1 A continuous, current limit about 4.4 A, current sense about 1.1 V/A, reverse-voltage protection. Sleep current is not given on the page. https://www.pololu.com/product/4035
- **Pololu #713, TB6612FNG carrier**, $4.95: 4.5 to 13.5 V, 1 A continuous and 3 A peak per channel; reverse-power protection on the motor supply. Standby current not given on the page. https://www.pololu.com/product/713
- **Pololu #2961, MAX14870 carrier**, $11.94: 4.5 to 36 V, 1.7 A continuous, 2.5 A peak, optional current limit by trace cut. https://www.pololu.com/product/2961

**6 V or 12 V N20 windings?** Pololu's N20 table gives:

| Variant | Rated | Stall current | No-load current |
|---|---|---|---|
| 12 V HPCB | 12 V | 0.75 A | 100 mA (5:1), 80 mA (10:1) |
| 6 V HPCB | 6 V | 1.5 A | 170 mA (5:1), 150 mA (10:1) |
| 6 V HP | 6 V | 1.6 A | 120 mA (5:1), 100 mA (10:1) |
| 6 V MP | 6 V | 0.67 A | 80 mA (5:1), 70 mA (10:1) |

Source: https://www.pololu.com/category/60/pololu-micro-metal-gearmotors. Pololu says motors can run above or below their nominal voltage but "higher voltages could start negatively affecting the life of the motor", that stalls can cause thermal damage "on the order of seconds", and that continuous use should stay at 25% or less of stall current.

Reading (mine): the 1.6 A stall figure in the brief matches a 6 V HP motor at 6 V. On 9 to 12.6 V that motor would be at 1.5 to 2.1 times its rating and would stall near 3 A (my arithmetic, not a datasheet value). A 12 V winding gives a stall of about 0.75 A at 12 V (about 0.79 A at 12.6 V, my arithmetic), so a 12 V winding suits the pack with lower current, lower driver heating, and no need to cap duty at 50% to 70%. Use 12 V windings. Stall protection is then mainly a matter of current regulation (DRV8231A or DRV8876) rather than only sizing.

**Reading (shortlist, mine).** DRV8231A (smallest, 1 uA sleep, current regulation, vacuum-robot application) for each motor. DRV8876 is pin-compatible with the DRV8874 family and adds nSLEEP, but has the higher on-resistance (700 mOhm), so the DRV8231A is the better fit at these currents. Ready-made: Pololu DRV8874 carrier for bench work. TB6612 is cheap and verified for 12.6 V but has no sensing, so it cannot protect the motors from stalls on its own.

---

## 5. Driving the brushless fan motor

### 5a. Hobby ESCs (BLHeli_S, Bluejay, AM32)

| Item | Finding | Source |
|---|---|---|
| Bluejay (BLHeli_S-compatible firmware) | Digital signal DShot 300 and 600; bidirectional DShot gives RPM telemetry and extended DShot telemetry; current telemetry not mentioned on the page; supports SiLabs EFM8 BB21 and BB51 (BB10 deprecated); PWM 24/48/96 kHz selectable; "startup power and RPM protection" settings | Page: https://github.com/bird-sanctuary/bluejay |
| AM32 | Servo PWM, DShot 300/600, bidirectional DShot; "KISS standard ESC telemetry"; sinusoidal startup; MCUs STSPIN32F0, STM32F051, STM32G071, GD32E230, AT32F415, AT32F421 and MCXA133; other features (stall protection, current limit) not on that page | Page: https://github.com/am32-firmware/AM32 |
| Reported telemetry accuracy | Forum reports of AM32 showing plausible RPM but implausible current/temperature (scaling mismatched to hardware); current is only available if the ESC has a shunt; one report of 4 A shown when the draw was about 0.2 A | https://discuss.ardupilot.org/t/esc-telemetry-sequre-28120-blheli-32-vs-am32-with-ardurover-on-h743-slim-mateksys/141100 and https://discuss.ardupilot.org/t/4-in-1-esc-fc-current-read/144232 |
| Idle current | **NOT VERIFIED.** No manufacturer figure found for any 10 to 20 A BLHeli_S/Bluejay/AM32 ESC. | |
| Known failure modes at low continuous load | **NOT VERIFIED from a primary source.** I found only generic forum material: AM32 release notes mention low-speed control improvements and a dynamic-idle fix; one forum user reports vibration with sinusoidal mode at very low rpm. | https://github.com/am32-firmware/AM32/releases and https://discuss.ardupilot.org/t/skystars-esc-with-am32-causes-motors-without-props-to-shake-in-stabilize/132160 |

No specific ESC part number was verified. A part number for this list would need a manufacturer page with a stated idle current.

### 5b. Integrated sensorless brushless drivers

| Part | Key figures | Source |
|---|---|---|
| **MCF8316A** (TI), sensorless FOC, VQFN-40 | 4.5 to 35 V; 8 A peak; 95 mOhm HS + LS; PWM / analog / frequency / I2C speed input (PWM 0.01 to 95 kHz); EEPROM stand-alone operation; FG speed output; sleep 3 typ / 5 max uA; operating current 11 typ / 18 max mA with its buck regulator (25 to 30 mA with the resistor option); 3.3 V 20 mA LDO and 3.3/5 V 170 mA buck; protections: UVLO, motor lock (5 types), OCP, thermal warning/shutdown, nFAULT, DRVOFF pin. **Recommended application range: motor electrical speed up to 1500 Hz.** | DS: https://www.ti.com/lit/ds/symlink/mcf8316a.pdf |
| **MCF8316AEVM** (TI evaluation module) | DigiKey listings show e.g. GBP 138.01 (UK) / EUR 154.43 (Austria); an MCF8315EVM board is listed at USD 178.80 (US). Prices are retailer pages and may be stale. | https://www.digikey.co.uk/en/products/detail/texas-instruments/MCF8316AEVM/15926499 and https://azcus.digikey.com/en/products/detail/texas-instruments/MCF8315EVM/17748433 |
| **DRV10975 / DRV10975Z** (TI), sensorless sinusoidal | 6.5 to 18 V; 1.5 A continuous, 2 A peak; 250 mOhm HS + LS; I2C, or SPEED pin with PWM/analog (PWM 1 to 100 kHz); FG tach; built-in 5 V/3.3 V regulator; supply current 5 typ / 7 max mA running (buck); standby version (DRV10975) 4.5 typ / 6 max mA; sleep version (DRV10975Z) **80 typ / 150 max uA**; overcurrent, lock detect, voltage surge, UVLO. Max electrical frequency not extracted. **NOT VERIFIED.** | DS: https://www.ti.com/lit/ds/symlink/drv10975.pdf |
| **DRV11873** (TI), sensorless, TSSOP-16 | 5 to 16 V; 1.5 A continuous, 2 A peak; 450 mOhm; PWMIN 7 to 100 kHz; FG and RD outputs; 5 V 20 mA LDO; adjustable overcurrent limit by resistor; lock detection, UVLO, thermal. 2014 datasheet; orderable/active status **NOT VERIFIED**. | DS: https://www.ti.com/lit/ds/symlink/drv11873.pdf |

**Reading (which is more reliable for continuous fan duty).** This is my reading, not a manufacturer claim.
- The integrated drivers are built for fans. They have lock detection and retry, a current limit, an FG rpm output and a real sleep mode (MCF8316A 3 uA; DRV10975Z 80 uA). There is no firmware to arm, and you can power-gate them.
- Hobby ESCs are rated far above 1 to 2 A, so the FETs are lightly loaded, but I found no verified idle figure, and their telemetry current figures are reported as unreliable. Their firmware has startup and desync behaviour tuned for propellers that is not documented for a fan on 12 V.
- **A speed check that decides the choice.** The MCF8316A recommended range stops at 1500 Hz electrical. At 14 poles (7 pole pairs) that is about 12,860 rpm; at 12 poles about 15,000 rpm (my arithmetic). Your 10,000 to 20,000 rpm range can exceed that, so check the motor pole count first. The DRV10975's limit was not read.
- Reading: if the fan speed fits within 1500 Hz electrical, the MCF8316A (or MCF8315A, not read) is the more reliable option for continuous duty. If it does not, DRV10975 (limit unverified) or an ESC with a load switch to remove power when off.

---

## 6. Measuring battery state

| Part | Key figures | Source |
|---|---|---|
| **INA228** (TI) | 20-bit current/voltage/power/energy/charge monitor; bus voltage 0 to 85 V (can sit directly on the pack); shunt offset +/-1 uV max, gain error +/-0.05% max, VBUS gain error +/-0.05%; power accuracy 0.5% full scale; charge/energy accuracy 1.0% full scale; supply 2.7 to 5.5 V; operating 640 uA typ; shutdown 2.8 typ / 5 max uA; I2C up to 2.94 MHz, 16 addresses | DS: https://www.ti.com/lit/ds/symlink/ina228.pdf |
| **Adafruit INA228 breakout #5832** | $14.95 (1 to 9); 15 mOhm 0.1% shunt on board, up to 10 A; "better than 1%" accuracy (Adafruit claim); STEMMA QT | Page: https://www.adafruit.com/product/5832 |
| **LTC2944** (ADI) | Multi-cell gas gauge up to 60 V; coulomb counter plus voltage, current, temperature ADC; 3.6 V minimum supply; 80 uA with ADC asleep, 150 uA with ADC running, 15 uA shutdown. I2C. **Excerpt only; accuracy not read.** | Excerpt: https://www.analog.com/media/en/technical-documentation/data-sheets/2944fa.pdf |
| **BQ34Z100-G1** (TI) | Impedance Track gauge for 3 V to 65 V packs via external voltage divider; supports about 1% SOC error "with as little as 1% error across a wide variety of operating conditions"; 145 uA normal / 84 uA sleep / 30 uA full sleep (averages); I2C or HDQ; needs configuration and learning cycles | DS: https://www.ti.com/lit/ds/symlink/bq34z100-g1.pdf |
| **BQ76905** | see section 1: 24-bit coulomb counter, 3.5 mm QFN | https://www.ti.com/lit/ds/symlink/bq76905.pdf |

**Reading (shortlist, mine).** INA228 for the simplest and most accurate current/charge data and the cleanest wiring (bus pin straight on the pack). Its 640 uA operating current is high for an always-on part, so put it in shutdown (5 uA max) between samples, accepting that charge counting stops. If you pick BQ76905 for protection, its counter gives you a gauge for little extra. BQ34Z100-G1 only if you need a trained state-of-charge estimate.

---

## 7. Load switches and ideal diodes

| Part | Key figures | Off-state leakage | Source |
|---|---|---|---|
| **TPS22810** (TI), 2.7 to 18 V load switch | 79 mOhm at 12 V; 2 A (SOT23-6) or 3 A (WSON); abs max 20 V in; quiescent 62 typ / 80 max uA at 12 V; thermal shutdown; UVLO; adjustable quick output discharge; no current limit | Shutdown (VIN = 12 V, -40 to +85 C): 0.5 typ / 2.3 max uA; 3.8 uA max to 105 C | DS: https://www.ti.com/lit/ds/symlink/tps22810.pdf |
| **TPS22918** (TI), 1 to 5.5 V load switch | 52 mOhm at 5 V; 2 A; quiescent 8.3 uA typ at 3.3 V; on the 5 V rail only (it cannot sit on the pack) | Shutdown at VIN = 5 V: 0.5 typ / 4.5 max uA (-40 to +105 C) | DS: https://www.ti.com/lit/ds/symlink/tps22918.pdf |
| **TPS25947** (TI), 2.7 to 23 V eFuse | 28 mOhm; adjustable current limit 0.5 to 6 A (+/-10% above 1 A); fast short-circuit trip 500 ns; back-to-back FETs with reverse-current blocking; load current monitor +/-6%; over-voltage clamp options | Shutdown (EN low): 4.4 typ / 28.7 max uA from VIN; on-state quiescent 428 typ / 610 max uA | DS: https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| **LM74700-Q1** (TI), ideal-diode controller (needs an external N-FET) | 3.2 to 65 V; 20 mV forward regulation; reverse-polarity and reverse-current protection; 80 uA operating | Shutdown (EN low): 0.9 typ / 1.5 max uA | DS: https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf |

**Reading (shortlist, mine).** TPS22810 for switching the 5 V regulator or motor rail off (0.5 uA typical leakage on the pack side) when no current limit is needed; the downstream drivers already have their own limiting. TPS25947 on the motor rail if you want a hard current limit and short-circuit trip, at the cost of a 428 uA on-state quiescent (a design choice, not an error). LM74700-Q1 plus an N-FET if you need reverse-polarity protection on the dock input.

---

## What I could not verify

- Efficiency at 1 mA, 10 mA, 100 mA, 1 A for any regulator except TPS62933 (and that one from a graph, by eye).
- LT8618, LT3652HV and LTC2944 figures come from search excerpts; the PDFs could not be opened (analog.com download blocked).
- Idle current, failure modes at low continuous load, and telemetry accuracy of any named BLHeli_S/Bluejay/AM32 ESC; no ESC part number was verified.
- DRV10975 maximum electrical frequency; DRV11873 and BQ29330 active/orderable status.
- Ready-made 3S boards: thresholds, FET brand and balancing current of generic boards; DFRobot FIT0869 balancing not stated.
- Ready-made 3S 12.6 V charger modules (seller claims only; Tindie MP26123 page returned 403).
- Prices for the TI and ADI ICs (none shown on pages I could read); stock/availability of every part.
- BQ77915 orderable variant matching 4.2 V / about 2.8 V thresholds (variant table not read).

# Bill of materials: stock and price check of the three boards

Check run: 2026-12-03, finished 16:09 EST (machine clock), with the `jlcpcb-search-mcp` 1.2.1 lookup server (tool `get_component_details`, one call per LCSC number, 83 numbers in all). Stock and prices are LCSC's as that server returned them at that time, in US dollars; they change daily. Prices are for the quantity breaks LCSC lists, with no minimum-order rounding, so a real order costs a little more. Nothing here was bought or ordered.

The part lists come from `board/netlist.md`, `pack/netlist.md` and `camera/netlist.md` (read back from the built boards) and from the `parts/` folders of each board. The lookup server's local database leaves the package and manufacturer fields empty, so the check of what it returned rests on the part number in the returned title and on the value fields (resistance, capacitance, inductance, voltage, current).

The stock and prices here are LCSC's and JLCPCB's. The boards are now made and assembled by PCBWay, which quotes and sources parts itself: its BOMs are `board/fab/pcbway/main-bom.csv`, `pack/fab/pcbway/pack-bom.csv` and `camera/fab/pcbway/camera-bom.csv` (all parts, with maker part numbers). This file stays as the stock and price check of the parts and as the list the JLCPCB files were written from.

## How to read the tables

- Quantity is the number of components of that part on one board. The counts add up: main board 246 LCSC parts + 26 hand-made items = 272 components (272 until the two test pads of the spare I2C channel 7 were taken out, 2026-12-04, then 270; 272 again since the review fixes of 2026-12-05 added the thermistor lead's ESD diode and its 100 ohm resistor), pack board 32 + 16 = 48, camera board 12 + 7 = 19, each equal to the component count in its `netlist.md`. The main board's three 5 A fuses are soldered parts again since 2026-12-05 (from 2026-12-03 they sat in holders, and the holders were counted here in their place). The pack board's 15 A blade fuse sits in a holder: the holder is counted as a soldered part, and the fuse pushed into it is listed and priced but is not a component of the board.
- Price at 1 is the unit price at quantity 1, or at the lowest break LCSC offers when that break is above 1 (shown as "from N"). Price at 10 boards is the unit price at the highest break not above 10 times the quantity per board; the break is shown in brackets.
- Flag `OUT`: stock is 0. `LOW`: stock under 20 times the quantity for one robot. `?`: the lookup found nothing, or the part did not match exactly. No part was flagged `LOW`.
- Stock 0 and "not found" both come from the lookup server's database; "not found in database" is the server's own answer for those numbers (retried once after 10 s with the same answer). It does not prove the part cannot be bought.

## Main board (pcb/board)

| Part | LCSC | What it is | Qty | Unit price at 1 | Unit price at 10 boards | Stock | Flag |
|---|---|---|---|---|---|---|---|
| Alpha & Omega Semicon AO3400A | C20917 | MOSFETs, footprint SOT-23 | 3 | $0.0789 (from 5) | $0.0789 (5+) | 479,585 |  |
| C&K KSR221GLFS | C221785 | Tactile Switches, footprint KEY-SMD_2P-L6.0-W3.8-LS7.30-L | 1 | $0.6957 | $0.5615 (10+) | 5,335 |  |
| COILANK INTERNATIONAL APS0650M4R7A | C47327217 | Power Inductors, 4.7uH 7.07A, footprint IND-SMD_L7.7-W6.6_APS0650 | 1 | $0.1025 (from 5) | $0.1025 (5+) | 40,740 |  |
| COILANK INTERNATIONAL APS0650M6R8A | C47327218 | Power Inductors, 6.8uH 5.5A, footprint IND-SMD_L7.7-W6.6_AAPS0650M | 1 | $0.1431 (from 5) | $0.1431 (5+) | 55 |  |
| Diodes Incorporated 1N4148WS-7-F | C60580 | Switching Diodes, footprint SOD-323_L1.8-W1.3-LS2.5-RD | 1 | $0.0332 (from 20) | $0.0332 (20+) | 278,340 |  |
| Diodes Incorporated BAT54S-7-F | C83574 | Schottky Diodes, footprint SOT-23_L2.9-W1.3-P1.90-LS2.4-BR | 5 | $0.1457 (from 5) | $0.1171 (50+) | 103,515 |  |
| Diodes Incorporated DFLS130L-7 | C110493 | Schottky Diodes, footprint POWERDI-123_L2.8-W1.8-LS3.7-RD | 2 | $0.2572 (from 5) | $0.2572 (5+) | 6,220 |  |
| Everlight Elec 19-217/GHC-YR1S2/3T | C72043 | Everlight Elec 19-217/GHC-YR1S2/3T, footprint LED0603-RD | 1 | - | - | not found | ? |
| Hubei KENTO Elec KT-0603R | C2286 | LED Indication - Discrete, footprint LED-SMD_L1.6-W0.8-R-RD | 1 | $0.0078 (from 100) | $0.0078 (100+) | 5,177,900 |  |
| JST S2P-VH(LF)(SN) | C160355 | Wire to Board Connector, 10A, side entry (right angle), fan power J18; replaced the top-entry B2P-VH(LF)(SN) (C160315) in layout stage 2, 2026-12-04, because the mated top-entry plug stood 16.5 mm in a 12.3 mm bay; footprint: stock KiCad JST_VH_S2P-VH_1x02_P3.96mm_Horizontal. Stock from the part search of `ato create part` on 2026-12-04; price not looked up | 1 | not looked up | not looked up | 5,406 |  |
| JST B3B-XH-A(LF)(SN) | C144394 | Wire to Board Connector, 3A, footprint CONN-TH_3P-P2.50_A2501WV2-3P | 1 | $0.0484 (from 10) | $0.0484 (10+) | 49,140 |  |
| JST BM03B-SRSS-TB(LF)(SN) | C160389 | Wire to Board Connector, 1A, footprint CONN-SMD-3P-P1.00_BM03B-SRSS-TB-LF-SN | 2 | $0.2104 (from 5) | $0.2104 (5+) | 7,040 |  |
| JST BM04B-SRSS-TB(LF)(SN) | C160390 | Wire to Board Connector, 1A, footprint JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical | 4 | $0.3129 (from 5) | $0.3129 (5+) | 0 | OUT |
| JST BM05B-SRSS-TB(LF)(SN) | C160391 | Wire to Board Connector, 1A, footprint JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical | 1 | $0.3610 (from 5) | $0.3610 (5+) | 33,370 |  |
| JST BM06B-SRSS-TB(LF)(SN) | C160392 | Wire to Board Connector, 1A, footprint CONN-SMD-6P-P1.00_BM06B-SRSS-TB-LF-SN | 1 | $0.3556 (from 5) | $0.3556 (5+) | 21,385 |  |
| JST BM07B-SRSS-TB(LF)(SN) | C160393 | Wire to Board Connector, 1A, footprint CONN-SMD_7P-P1.00_BM07B-SRSS-TB | 1 | $0.3747 (from 5) | $0.3747 (5+) | 22,990 |  |
| JST S2B-PH-K-S(LF)(SN) | C173752 | Wire to Board Connector, 2A, footprint CONN-TH_S2B-PH-K-S-LF-SN | 3 | $0.0402 (from 20) | $0.0402 (20+) | 129,520 |  |
| JST SM06B-SRSS-TB(LF)(SN) | C160405 | Wire to Board Connector, 1A, footprint CONN-SMD_SM06B-SRSS-TB-LF-SN | 2 | $0.8783 | $0.7261 (10+) | 13,984 |  |
| Korean Hroparts Elec TYPE-C-31-M-12 | C165948 | USB Connectors, footprint USB_C_Receptacle_HRO_TYPE-C-31-M-12 | 1 | $0.1888 (from 5) | $0.1888 (5+) | 346,295 |  |
| Littelfuse 0451005.MRL | C48467 | Disposable Fuses, 5A 125V, footprint Fuse_Littelfuse-NANO2-451_453 (F1..F3, soldered and machine-placed again since 2026-12-05; in holders from 2026-12-03); looked up again 2026-12-05 with the same lookup tool | 3 | $0.2394 (from 5) | $0.2394 (5+) | 46,830 |  |
| Milliohm HoLLR1206-1W-5mR-1% | C2988648 | Shunt Resistors, 5mΩ ±1%, footprint R1206 | 1 | $0.0556 (from 10) | $0.0556 (10+) | 38,420 |  |
| Murata Electronics PKLCS1212E4001-R1 | C113159 | Buzzers, footprint BUZ-SMD_2P-L12.0-W12.0-L_PKLCS1212E4001-R1 | 1 | $1.02 | $0.8729 (10+) | 0 | OUT |
| PANASONIC EEHZA1E101XP | C264047 | Hybrid Aluminum Electrolytic Capacitors, 100uF 25V ±20%, footprint CAP-SMD_BD6.3-L6.6-W6.6-FD | 3 | $0.8171 (from 5) | $0.8171 (5+) | 7,765 |  |
| STMicroelectronics LPS27HHWTR | C3010792 | Pressure Sensors, footprint CLGA-10_L2.7-W2.7-P0.60-TL-EP0.6 | 1 | $5.32 | $4.62 (10+) | 4,579 |  |
| STMicroelectronics LSM6DSVTR | C5267399 | STMicroelectronics LSM6DSVTR, footprint LGA-14_L3.0-W2.5-P0.50-TL | 1 | - | - | not found | ? |
| STMicroelectronics STM32G0B1RET6 | C2829307 | Microcontroller Units (MCUs/MPUs/SOCs), footprint LQFP-64_10x10mm_P0.5mm | 1 | $8.00 | $6.89 (10+) | 26 |  |
| Samsung Electro-Mechanics CL05B104KB54PNC | C307331 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 100nF 50V ±10%, footprint C0402 | 6 | $0.0102 (from 100) | $0.0102 (100+) | 0 | OUT |
| Samsung Electro-Mechanics CL10A475KO8NNNC | C19666 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 4.7uF 16V ±10%, footprint C0603 | 2 | $0.0141 (from 10) | $0.0141 (10+) | 118,430 |  |
| KUU KNTC0603/10KJ3380 | C22389963 | NTC Thermistors, 10kΩ ±5% at 25 C, B25/50 3380 K, 0603 (R16, thermistor of the protector, next to Q2); JLCPCB extended part; added and looked up 2026-12-05 with the same server (the manufacturer name is the one in LCSC's picture file names, unverified) | 1 | $0.0250 (from 20) | $0.0250 (20+) | 3,520 |  |
| Samsung Electro-Mechanics CL10B105KA8NNNC | C29936 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 1uF 25V ±10%, footprint C0603 | 3 | $0.0105 (from 10) | $0.0105 (10+) | 2,653,530 |  |
| Samsung Electro-Mechanics CL31A106KAHNNNE | C9807 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 10uF 25V ±10%, footprint C1206 | 16 | $0.0376 (from 10) | $0.0297 (100+) | 1,520,920 |  |
| Samsung Electro-Mechanics CL31A106KBHNNNE | C13585 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 10uF 50V ±10%, footprint C1206 | 5 | $0.1072 (from 10) | $0.1072 (10+) | 0 | OUT |
| Samsung Electro-Mechanics CL31A226KAHNNNE | C12891 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 22uF 25V ±10%, footprint C1206 | 4 | $0.0746 (from 20) | $0.0746 (20+) | 1,685,280 |  |
| Samsung Electro-Mechanics CL31B225KBHNNNE | C50254 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 2.2uF 50V ±10%, footprint C1206 | 1 | $0.0601 (from 10) | $0.0601 (10+) | 135,910 |  |
| TDK SPM6530T-2R2M | C76855 | Power Inductors, 2.2uH 8.2A, footprint IND-SMD_L7.1-W6.5-P5.60 | 1 | $0.1752 (from 5) | $0.1752 (5+) | 8,525 |  |
| Texas Instruments BQ25798RQMR | C2876593 | Battery Management ICs, footprint Texas_RQM0029A_VQFN-29_4x4mm_P0.4mm | 1 | $3.01 | $2.58 (10+) | 5,223 |  |
| Texas Instruments CSD17575Q3 | C529277 | MOSFETs, footprint VSON-CLIP-8_L3.3-W3.3-P0.65-BL | 1 | $1.11 | $0.9006 (10+) | 5,723 |  |
| Texas Instruments DRV8231ADDAR | C5218849 | Texas Instruments DRV8231ADDAR, footprint SOPOWERPAD-8_L4.9-W3.9-P1.27-LS6.0-BL-EP | 3 | - | - | not found | ? |
| Texas Instruments ESD2CAN24DBZRQ1 | C5736151 | Texas Instruments ESD2CAN24DBZRQ1, footprint SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | 3 | - | - | not found | ? |
| Texas Instruments INA228AIDGSR | C2887910 | Texas Instruments INA228AIDGSR, footprint VSSOP-10_3x3mm_P0.5mm | 1 | - | - | not found | ? |
| Texas Instruments SN74LVC1G17DBVR | C7836 | Buffers, Drivers, Receivers, Transceivers, footprint SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | 1 | $0.1730 (from 5) | $0.1730 (5+) | 0 | OUT |
| Texas Instruments TCA9548APWR | C130026 | Signal Switches, Multiplexers, Decoders, footprint TSSOP-24_4.4x7.8mm_P0.65mm | 1 | $0.8619 | $0.7262 (10+) | 13,036 |  |
| Texas Instruments TPD1E10B06DPYR | C48260 | Electrostatic and Surge Protection (TVS/ESD), footprint X1SON-2 (DPY) 1.0 x 0.6 mm; added 2026-12-05 (review fix, thermistor lead D3); looked up that day | 1 | $0.0452 (from 20) | $0.0452 (20+) | 292,580 |  |
| Texas Instruments TPD4E001DBVR | C465736 | Electrostatic and Surge Protection (TVS/ESD), footprint SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL | 6 | $0.3936 (from 5) | $0.3082 (50+) | 3,565 |  |
| Texas Instruments TPS2553DBVR | C55266 | Power Distribution Switches, footprint SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 3 | $0.5459 | $0.3821 (30+) | 33,007 |  |
| Texas Instruments TPS62933DRLR | C3200405 | DC-DC Converters, footprint SOT-583-8 | 2 | $0.4731 | $0.3610 (10+) | 21,554 |  |
| Texas Instruments TVS2200DRVR | C523793 | Electrostatic and Surge Protection (TVS/ESD), footprint WSON-6_L2.0-W2.0-P0.65-BL-EP | 1 | $1.54 | $1.36 (10+) | 0 | OUT |
| UNI-ROYAL 0603WAF0000T5E | C21189 | Chip Resistor - Surface Mount, 0Ω ±1%, footprint R0603 | 2 | $0.0020 (from 100) | $0.0020 (100+) | 3,590,300 |  |
| UNI-ROYAL 0603WAF1000T5E | C22775 | Chip Resistor - Surface Mount, 100Ω ±1%, footprint R0603 (the second one, R23 in the thermistor lead, added 2026-12-05) | 2 | $0.0017 (from 100) | $0.0017 (100+) | 5,312,400 |  |
| UNI-ROYAL 0603WAF1001T5E | C21190 | Chip Resistor - Surface Mount, 1kΩ ±1%, footprint R0603 | 14 | $0.0015 (from 100) | $0.0015 (100+) | 6,584,100 |  |
| UNI-ROYAL 0603WAF1002T5E | C25804 | Chip Resistor - Surface Mount, 10kΩ ±1%, footprint R0603 | 14 | $0.0017 (from 100) | $0.0017 (100+) | 10,153,900 |  |
| UNI-ROYAL 0603WAF1003T5E | C25803 | Chip Resistor - Surface Mount, 100kΩ ±1%, footprint R0603 | 21 | $0.0020 (from 100) | $0.0020 (100+) | 6,359,600 |  |
| UNI-ROYAL 0603WAF1004T5E | C22935 | Chip Resistor - Surface Mount, 1MΩ ±1%, footprint R0603 | 1 | $0.0016 (from 100) | $0.0016 (100+) | 1,531,300 |  |
| UNI-ROYAL 0603WAF100JT5E | C22859 | Chip Resistor - Surface Mount, 10Ω ±1%, footprint R0603 | 2 | $0.0015 (from 20) | $0.0015 (20+) | 0 | OUT |
| UNI-ROYAL 0603WAF1372T5E | C22793 | Chip Resistor - Surface Mount, 13.7kΩ ±1%, footprint R0603 | 1 | $0.0020 (from 100) | $0.0020 (100+) | 168,000 |  |
| UNI-ROYAL 0603WAF1501T5E | C22843 | Chip Resistor - Surface Mount, 1.5kΩ ±1%, footprint R0603 | 3 | $0.0016 (from 100) | $0.0016 (100+) | 675,300 |  |
| UNI-ROYAL 0603WAF1502T5E | C22809 | Chip Resistor - Surface Mount, 15kΩ ±1%, footprint R0603 | 1 | $0.0033 (from 100) | $0.0033 (100+) | 576,100 |  |
| UNI-ROYAL 0603WAF2001T5E | C22975 | Chip Resistor - Surface Mount, 2kΩ ±1%, footprint R0603 | 4 | $0.0016 (from 100) | $0.0016 (100+) | 2,055,400 |  |
| UNI-ROYAL 0603WAF2703T5E | C22965 | Chip Resistor - Surface Mount, 270kΩ ±1%, footprint R0603 | 1 | $0.0016 (from 100) | $0.0016 (100+) | 0 | OUT |
| UNI-ROYAL 0603WAF3301T5E | C22978 | Chip Resistor - Surface Mount, 3.3kΩ ±1%, footprint R0603 | 2 | $0.0019 (from 100) | $0.0019 (100+) | 629,300 |  |
| UNI-ROYAL 0603WAF3652T5E | C23029 | Chip Resistor - Surface Mount, 36.5kΩ ±1%, footprint R0603 | 1 | $0.0017 (from 100) | $0.0017 (100+) | 44,500 |  |
| UNI-ROYAL 0603WAF4700T5E | C23179 | Chip Resistor - Surface Mount, 470Ω ±1%, footprint R0603 | 1 | $0.0022 (from 100) | $0.0022 (100+) | 1,587,300 |  |
| UNI-ROYAL 0603WAF4701T5E | C23162 | Chip Resistor - Surface Mount, 4.7kΩ ±1%, footprint R0603 | 16 | $0.0016 (from 100) | $0.0016 (100+) | 3,781,600 |  |
| UNI-ROYAL 0603WAF4702T5E | C25819 | Chip Resistor - Surface Mount, 47kΩ ±1%, footprint R0603 | 2 | $0.0036 (from 100) | $0.0036 (100+) | 2,361,600 |  |
| UNI-ROYAL 0603WAF4703T5E | C23178 | Chip Resistor - Surface Mount, 470kΩ ±1%, footprint R0603 | 3 | $0.0018 (from 100) | $0.0018 (100+) | 399,600 |  |
| UNI-ROYAL 0603WAF5101T5E | C23186 | Chip Resistor - Surface Mount, 5.1kΩ ±1%, footprint R0603 | 2 | $0.0015 (from 100) | $0.0015 (100+) | 10,296,400 |  |
| UNI-ROYAL 0603WAF5232T5E | C23198 | Chip Resistor - Surface Mount, 52.3kΩ ±1%, footprint R0603 | 1 | $0.0016 (from 100) | $0.0016 (100+) | 181,800 |  |
| UNI-ROYAL 0603WAF5902T5E | C23085 | Chip Resistor - Surface Mount, 59kΩ ±1%, footprint R0603 | 1 | $0.0019 (from 100) | $0.0019 (100+) | 163,000 |  |
| UNI-ROYAL 0603WAF6492T5E | C14891 | Chip Resistor - Surface Mount, 64.9kΩ ±1%, footprint R0603 | 1 | $0.0022 (from 100) | $0.0022 (100+) | 141,400 |  |
| UNI-ROYAL 0603WAF7871T5E | C23236 | Chip Resistor - Surface Mount, 7.87kΩ ±1%, footprint R0603 | 1 | $0.0027 (from 100) | $0.0027 (100+) | 27,800 |  |
| Vishay Intertech TNPW060331K2BEEA | C4212132 | Vishay Intertech TNPW060331K2BEEA, footprint R0603 | 1 | - | - | not found | ? |
| YAGEO CC0402KRX7R9BB473 | C272875 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 47nF 50V ±10%, footprint C0402 | 5 | $0.0048 (from 100) | $0.0048 (100+) | 258,200 |  |
| YAGEO CC0603JRX7R9BB103 | C115056 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 10nF 50V ±5%, footprint C0603 | 3 | $0.0067 (from 100) | $0.0067 (100+) | 242,100 |  |
| YAGEO CC0603JRX7R9BB333 | C327162 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 33nF 50V ±5%, footprint C0603 | 2 | $0.0084 (from 100) | $0.0084 (100+) | 212,200 |  |
| YAGEO CC0603KRX7R9BB102 | C100040 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 1nF 50V ±10%, footprint C0603 | 2 | $0.0076 (from 50) | $0.0076 (50+) | 93,550 |  |
| YAGEO CC0603KRX7R9BB104 | C14663 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 100nF 50V ±10%, footprint C0603 | 28 | $0.0052 (from 100) | $0.0052 (100+) | 4,200 |  |
| YAGEO RC0603FR-072RL | C185341 | Chip Resistor - Surface Mount, 2Ω ±1%, footprint R0603 | 1 | $0.0046 (from 100) | $0.0046 (100+) | 564,000 |  |
| AMASS XT30PW-M | C431092 | Plug (LCSC lists it as XT30PW-M30.G.Y; the board names XT30PW-M, suffix differs) | 1 | $0.3761 | $0.3281 (10+) | 53,956 | ? |

## Pack board (pcb/pack)

| Part | LCSC | What it is | Qty | Unit price at 1 | Unit price at 10 boards | Stock | Flag |
|---|---|---|---|---|---|---|---|
| Diodes Incorporated 1N4148WS-7-F | C60580 | Switching Diodes, footprint SOD-323_L1.8-W1.3-LS2.5-RD | 1 | $0.0332 (from 20) | $0.0332 (20+) | 278,340 |  |
| Littelfuse 0451015.MRL | C44480 | Disposable Fuses, 15A 65V very fast acting, 2410 (F1, soldered by the machine, extended part), footprint drawn by hand from the maker's pad layout (parts/Littelfuse_0451015_MRL); back on the board 2026-12-05 in place of the Keystone 3549-2 holder; looked up 2026-12-05 | 1 | $0.2484 (from 5) | $0.2484 (5+) | 22,160 |  |
| Samsung Electro-Mechanics CL10B105KA8NNNC | C29936 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 1uF 25V ±10%, footprint C0603 | 2 | $0.0105 (from 10) | $0.0105 (10+) | 2,653,530 |  |
| Texas Instruments BQ7791501PWR | C2876947 | Battery Management ICs, footprint TSSOP-24_4.4x7.8mm_P0.65mm | 1 | $1.68 | $1.51 (10+) | 147 |  |
| Texas Instruments CSD17581Q5A | C471056 | MOSFETs, footprint VSONP-8-1EP_5x6_P1.27mm | 2 | $0.4274 | $0.3329 (10+) | 6,207 |  |
| UNI-ROYAL 0603WAF1000T5E | C22775 | Chip Resistor - Surface Mount, 100Ω ±1%, footprint R0603 | 6 | $0.0017 (from 100) | $0.0017 (100+) | 5,312,400 |  |
| UNI-ROYAL 0603WAF1001T5E | C21190 | Chip Resistor - Surface Mount, 1kΩ ±1%, footprint R0603 | 1 | $0.0015 (from 100) | $0.0015 (100+) | 6,584,100 |  |
| UNI-ROYAL 0603WAF1002T5E | C25804 | Chip Resistor - Surface Mount, 10kΩ ±1%, footprint R0603 | 2 | $0.0017 (from 100) | $0.0017 (100+) | 10,153,900 |  |
| UNI-ROYAL 0603WAF1003T5E | C25803 | Chip Resistor - Surface Mount, 100kΩ ±1%, footprint R0603 | 1 | $0.0020 (from 100) | $0.0020 (100+) | 6,359,600 |  |
| UNI-ROYAL 0603WAF1004T5E | C22935 | Chip Resistor - Surface Mount, 1MΩ ±1%, footprint R0603 | 2 | $0.0016 (from 100) | $0.0016 (100+) | 1,531,300 |  |
| UNI-ROYAL 0603WAF3304T5E | C26096 | Chip Resistor - Surface Mount, 3.3MΩ ±1%, footprint R0603 | 1 | $0.0021 (from 100) | $0.0021 (100+) | 212,800 |  |
| UNI-ROYAL 0603WAF4701T5E | C23162 | Chip Resistor - Surface Mount, 4.7kΩ ±1%, footprint R0603 | 1 | $0.0016 (from 100) | $0.0016 (100+) | 3,781,600 |  |
| UNI-ROYAL 0603WAF4703T5E | C23178 | Chip Resistor - Surface Mount, 470kΩ ±1%, footprint R0603 | 1 | $0.0018 (from 100) | $0.0018 (100+) | 399,600 |  |
| YAGEO CC0603KRX7R9BB104 | C14663 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 100nF 50V ±10%, footprint C0603 | 7 | $0.0052 (from 100) | $0.0052 (100+) | 4,200 |  |
| YAGEO PA2512FKF7W0R004E | C326588 | Shunt Resistors, 4mΩ ±1%, footprint RES-SMD_L6.4-W3.2-A | 1 | $0.1652 (from 5) | $0.1652 (5+) | 9,795 |  |
| onsemi MMSZ5246BT1G | C52809 | Zener Diodes, footprint SOD-123_L2.8-W1.8-LS3.7-RD | 1 | $0.0439 (from 20) | $0.0439 (20+) | 29,200 |  |

Thermistor on the pack board (R16, C22389963, added 2026-12-05): an NTC 10 kohm (B 3380 K, 5 %, 0603) from the protector's TS pin to its ground, with the 10 kohm pull-up R15 to VTB, as in TI's BQ77915 datasheet (SLUSCU0L, section 10.1.1.5, Figure 9-11). Trip temperatures of the BQ7791501 variant (datasheet Table 6-2; section 8.5 electrical-characteristics table for the voltage fractions; each after 4.5 s):
charge cut above 50 C (recovers at 40 C), charge and discharge cut above 70 C (recovers at 60 C), charge refused below 0 C (recovers at 10 C), charge and discharge cut below -20 C (recovers at -10 C). The part sits on the board next to the MOSFET Q2, so it senses that spot of the board and not the cells: the robot will refuse charging when that spot is below 0 C and the pack switches off below -20 C.
It is a JLCPCB extended part (assembly fee per extended part type); no basic 10 kohm NTC near B 3380 to 3435 K was found. The lookup server's figures on 2026-12-05: stock 3,520, $0.0250 each from 20 pieces.

## Camera board (pcb/camera)

| Part | LCSC | What it is | Qty | Unit price at 1 | Unit price at 10 boards | Stock | Flag |
|---|---|---|---|---|---|---|---|
| Alpha & Omega Semicon AO3400A | C20917 | MOSFETs, footprint SOT-23 | 1 | $0.0789 (from 5) | $0.0789 (5+) | 479,585 |  |
| JST BM05B-SRSS-TB(LF)(SN) | C160391 | Wire to Board Connector, 1A, footprint JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical | 1 | $0.3610 (from 5) | $0.3610 (5+) | 33,370 |  |
| JST S2B-PH-K-S(LF)(SN) | C173752 | Wire to Board Connector, 2A, footprint CONN-TH_S2B-PH-K-S-LF-SN | 1 | $0.0402 (from 20) | $0.0402 (20+) | 129,520 |  |
| MDD SS14 | C2480 | Schottky Diodes, footprint SMA_L4.2-W2.6-LS5.0-RD_1 | 1 | $0.0193 (from 50) | $0.0193 (50+) | 355,200 |  |
| Samsung Electro-Mechanics CL31A226KAHNNNE | C12891 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 22uF 25V ±10%, footprint C1206 | 2 | $0.0746 (from 20) | $0.0746 (20+) | 1,685,280 |  |
| UNI-ROYAL 0603WAF1000T5E | C22775 | Chip Resistor - Surface Mount, 100Ω ±1%, footprint R0603 | 4 | $0.0017 (from 100) | $0.0017 (100+) | 5,312,400 |  |
| UNI-ROYAL 0603WAF1003T5E | C25803 | Chip Resistor - Surface Mount, 100kΩ ±1%, footprint R0603 | 1 | $0.0020 (from 100) | $0.0020 (100+) | 6,359,600 |  |
| YAGEO CC0603KRX7R9BB104 | C14663 | Multilayer Ceramic Capacitors MLCC - SMD/SMT, 100nF 50V ±10%, footprint C0603 | 1 | $0.0052 (from 100) | $0.0052 (100+) | 4,200 |  |

## Split boards (pcb/power, pcb/drives, pcb/control)

Not priced line by line here: each split board's part list is the BOM that `ato build` writes in its folder
(`build/builds/default/default.bom.csv`), the main board's parts shared out over the three boards plus the additions listed in
`control/split_equiv.py` (ADDITIONS). On 2026-12-09 CONTROL gained three 100 nF return-current capacitors, C97, C98 and C99
(YAGEO CC0603KRX7R9BB104, C14663, the part priced in the main board's table above at $0.0052 from 100): about $0.016 more per
robot. That part was not looked up again.

## Hand-made items: not an LCSC part

These have a footprint in the board but no supplier number (the `supplier_partno` in their `.ato` is a placeholder, not an LCSC number). Nothing was looked up for them.

| Board | Item | Qty | What must be bought elsewhere |
|---|---|---|---|
| Main | M3 mounting hole (footprint only) | 4 | Nothing on the board; four M3 button-head screws into the board bosses (`docs/BOM.md`, Fasteners and hardware) |
| Main | Test pad 1.5 x 1.5 mm (footprint only) | 21 | Nothing |
| Main | Tag-Connect TC2030-IDC-NL footprint | 1 | Nothing on the board (it is copper pads). The programming cable that mates with it is bought separately from Tag-Connect; no price in the repository |
| Pack | M3 mounting hole | 2 | Nothing (screws as above) |
| Pack | Test pad 1.5 x 1.5 mm | 6 | Nothing |
| Pack | Solder wire pad for 1 sq mm (18 AWG) wire | 4 | 18 AWG silicone wire for `B+`, `B-`, `OUT+`, `OUT-` (`pcb/pack/README.md`); length as needed, no price in the repository |
| Pack | Solder wire pad for 0.15 sq mm wire | 4 | Thin sense wire for `S+`, `C2`, `C1`, `S-` (`pcb/pack/README.md`); no price in the repository |
| Camera | M3 mounting hole | 2 | Nothing (screws as above) |
| Camera | Test pad 1.5 x 1.5 mm | 4 | Nothing |
| Camera | Seeed Studio XIAO ESP32S3 Sense module (footprint made by hand) | 1 | The module itself, soldered flat on the camera board. Price seen: $18.90 (`docs/BOM.md`, Electronics table). Its placeholder supplier number is not an LCSC number; Seeed's SKU 113991114 is noted in `pcb/camera/parts/vision_parts.ato` and was not re-checked |

The XT30PW-M on the main board is also hand-made in the project (stock KiCad footprint) but its `.ato` carries a real LCSC number, C431092, so it is in the main board table above.

## Off-board items (not on any of the three boards)

Named in `pcb/board/SPEC.md` ("Leads between the boards and to the pack", "The control side" sensor table), `pcb/pack/README.md`, `pcb/camera/README.md` and `docs/BOM.md`. Prices only where a file in the repository already states one; the others are "no price in the repository".

| Item | Qty | Connects to | Price in the repository |
|---|---|---|---|
| 18650 lithium-ion cell, 3.0 to 3.5 Ah, welded tabs | 3 | pack board and cell tabs (`docs/BOM.md`, Battery) | none |
| Nickel strip or 18 AWG silicone wire for cell links and leads | as needed | pack board, XT30 lead (`docs/BOM.md`) | none |
| XT30 female plug on the 2-wire 18 AWG lead from pack board `OUT+`/`OUT-` to the main board | 1 | main board XT30PW-M (`board/SPEC.md`, Leads) | none |
| 10 kohm NTC thermistor, Vishay NTCLE100E3103JB0, B 3977 K, taped to the middle cell, 2 wires | 1 | main board JST PH 2-pin (`chg.j_ntc`) (`board/SPEC.md`, Leads) | none |
| 5-wire lead with JST SH 5-pin at both ends, straight (not reversed) | 1 | main board `vf.j_cam` to camera board J1 (`board/SPEC.md`, `camera/README.md`) | none |
| White LED on its own 2-wire lead with a mating JST PH 2-pin plug | 1 | camera board J2 (`camera/README.md`); LED not chosen | none |
| N20 gearmotor, 12 V winding, about 100 rpm, with two-channel magnetic encoder, soldered leads or top-entry connector, and mating JST SH 6-pin leads | 2 | main board `mot.port_l.j`, `mot.port_r.j` (`docs/BOM.md`, Motors) | none |
| N20 gearmotor, 12 V winding, 300 to 500 rpm, no encoder, with JST PH 2-pin lead | 1 | main board `mot.j_brush` (`docs/BOM.md`) | none |
| Brushless outrunner fan motor, 22xx size, 28 mm can, M5 shaft, about 1,700 to 1,900 rpm per volt | 1 | fan speed controller (`docs/BOM.md`) | none |
| Fan speed controller (hobby brushless, 20 A or more); not chosen | 1 | main board `vf.j_fanpwr` (JST VH 2-pin power) and `vf.j_fansig` (JST XH 3-pin throttle and telemetry) (`board/SPEC.md`, The control side) | none |
| ST VL53L8CX 8 x 8 zone distance sensor on a carrier board (forward) | 1 | main board `sns.j_tof` (JST SH 6-pin) | US$24.95 at Pololu, seen 2026-12-03 (`docs/BOM.md`) |
| ST VL53L4CD distance sensor on carrier boards (drop edges) | 3 | main board `sns.j_dl`, `j_dc`, `j_dr` (JST SH 4-pin) | none ("not checked" in `docs/BOM.md`) |
| PixArt PAA5100JE optical-flow sensor on a carrier board | 1 | main board `sns.j_flow` (JST SH 7-pin) | none ("not found" in `docs/BOM.md`) |
| Barometric pressure sensor on a lead in the duct (second barometer; the first is the LPS27HHW on the board) | 1 | main board `sns.j_bd` (JST SH 4-pin); type "not chosen" in `docs/BOM.md` | none |
| TI DRV5032 hall switch on a lead, each with a small magnet on the bumper | 2 | main board `sns.j_bl`, `sns.j_br` (JST SH 3-pin) | none |
| Mating leads and crimp housings for the JST connectors on the main board (SH, PH, VH, XH) | as needed | all main board connectors | none |
| Second push button on the shell, in parallel with the board button | 1 | main board `vf.j_btn` (JST PH 2-pin) | none |
| USB-C charging cable and supply | 1 | main board USB-C receptacle | none |
| Printed parts, M3 screws, heat-set inserts, magnets, foam, steel rod and dowels | see `docs/BOM.md` | the body | none (no prices there) |

## Totals (LCSC parts only)

The totals were brought up to date on 2026-12-03 for the fuse holders: three holders added on the main board; on the pack board the soldered 15 A fuse taken out, and the blade fuse and its holder added. Each fuse is counted once, without spares. On 2026-12-05 the pack board went back to the soldered 15 A fuse (Littelfuse 0451015.MRL, C44480, $0.2484): the Keystone holder (C3206081, $1.8511) and the blade fuse ($0.1095) were taken out, so the pack lines and totals fell by $1.71 (the all-board totals and the ten-robot figure were adjusted by that amount, not re-added line by line). Also on 2026-12-05 the pack board's fixed 10 kohm resistor R16 became an NTC thermistor (C22389963, looked up the same day): the pack lines and totals above were raised by that part's price less the resistor's (about $0.023), not looked up again. On 2026-12-05 the main board's two parts of the review fixes (TPD1E10B06DPYR, C48260, at $0.0452, and a second 100 ohm, C22775, at $0.0017) were added to the rounded totals of 2026-12-03; nothing else was looked up again. Later on 2026-12-05 the main board's three fuse holders (C108518, 3 x $0.4729 at 1, 3 x $0.3241 at 30+) were taken out of the totals, since the fuses are soldered again; the three fuses (C48467) were counted already, now at $0.2394 (looked up again that day, 3 x $0.0003 more). The all-boards row was then summed again from the three board rows.

Counted: LCSC parts that returned a price, quantity times unit price. Not counted: the six parts the server did not find (listed under Watch), the hand-made items, boards, assembly, shipping, duties and the off-board items. So these totals are lower than the true parts cost; the six missing parts include the supervisor-side gyro, the three motor drivers, the pack monitor and the CAN ESD diodes. Prices of parts at 0 stock are the listed prices and may not be obtainable.

| Board | Components | LCSC lines priced | Cost for one robot (price at 1) | Cost per robot when buying for ten (price at 10 boards) |
|---|---|---|---|---|
| Main board (pcb/board) | 272 | 71 of 77 | $39.21 | $34.32 |
| Pack board (pcb/pack) | 48 | 18 of 18 | $3.13 | $2.77 |
| Camera board (pcb/camera) | 19 | 8 of 8 | $0.66 | $0.66 |
| All three boards | 339 | 97 of 103 | **$43.00** | **$37.75** (total for ten robots: about $377.5) |

The main board counts the XT30PW-M at C431092. Unpriced lines: main board 6 (C72043, C5267399, C5218849, C5736151, C2887910, C4212132); pack 0; camera 0.

## Watch

Every part flagged `LOW`, `OUT` or `?`.

| Flag | Part | LCSC | Qty on board | Stock | What it is for |
|---|---|---|---|---|---|
| ? | Everlight Elec 19-217/GHC-YR1S2/3T (board board) | C72043 | 1 | not found | charger status LED (chg.led1) |
| ? | STMicroelectronics LSM6DSVTR (board board) | C5267399 | 1 | not found | gyro and accelerometer (sns.u3), no cheaper stand-in chosen |
| ? | Texas Instruments DRV8231ADDAR (board board) | C5218849 | 3 | not found | the three motor drivers: left wheel, right wheel, brush roll (mot) |
| ? | Texas Instruments ESD2CAN24DBZRQ1 (board board) | C5736151 | 3 | not found | CAN-rated two-channel ESD diodes on the USB-C CC lines and the second-button/fan lines (chg_in.desd, vf.d2, vf.d3) |
| ? | Texas Instruments INA228AIDGSR (board board) | C2887910 | 1 | not found | pack monitor, current and voltage (mon.u1) |
| ? | Vishay Intertech TNPW060331K2BEEA (board board) | C4212132 | 1 | not found | 0.1 % 31.2 k feedback resistor of the always-on 3.3 V regulator (aon.rfbt); sets the 3.3 V level |
| ? | AMASS XT30PW-M (board board) | C431092 | 1 | 53,956 | pack power connector on the main board (pk). Stock is fine; the flag is for the name difference |
| OUT | JST BM04B-SRSS-TB(LF)(SN) (board board) | C160390 | 4 | 0 | four 4-pin SH connectors: barometer in the duct and the three drop sensors (sns.j_bd, j_dc, j_dl, j_dr) |
| OUT | Murata Electronics PKLCS1212E4001-R1 (board board) | C113159 | 1 | 0 | sounder (sup.bz1) |
| OUT | Samsung Electro-Mechanics CL05B104KB54PNC (board board) | C307331 | 6 | 0 | six 100 nF decoupling capacitors, 0402 (charger high-frequency, supervisor) |
| OUT | Samsung Electro-Mechanics CL31A106KBHNNNE (board board) | C13585 | 5 | 0 | five 10 uF 50 V capacitors on the charger input and PMID (chg.cvbus1, cvbus2, cpmid1..3) |
| OUT | Texas Instruments SN74LVC1G17DBVR (board board) | C7836 | 1 | 0 | Schmitt buffer for the fan telemetry input (vf.u_tlm) |
| OUT | Texas Instruments TVS2200DRVR (board board) | C523793 | 1 | 0 | USB-C input surge clamp (chg_in.d1) |
| OUT | UNI-ROYAL 0603WAF100JT5E (board board) | C22859 | 2 | 0 | two 10 ohm resistors in the pack monitor sense filter (mon.rfp, mon.rfn) |
| OUT | UNI-ROYAL 0603WAF2703T5E (board board) | C22965 | 1 | 0 | 270 k resistor (r_vs_b) |

Notes on the list:
- `OUT` parts: the server reports stock 0 for them. The server's own price tiers are still returned for those, so they exist as LCSC listings; check them again on the ordering day or choose an in-stock equivalent (for example the same capacitor in another voltage or the same resistor value from the same maker).
- `?` parts, six of them: the server answered "not found in database" for the numbers on the board. These numbers are in the part files that the part search wrote (`source="easyeda:C..."`), so they were valid when the board was built; the local database may simply be out of date or incomplete. Look them up on the LCSC site before ordering.
- XT30PW-M: LCSC C431092 is listed as `XT30PW-M30.G.Y`, a 2-pin male model-aircraft plug rated 15 A, in stock. The board's part name is `XT30PW-M` without the suffix. This is flagged `?` only because the name is not identical; check the suffix against the AMASS drawing (the polarity of this part is also still marked UNVERIFIED in `board/NOTES.md`).

## Match check

Every priced lookup returned the same manufacturer part number as the board's part folder (compared in the returned title, ignoring case and punctuation), and for the passives the value agrees with the code in the part number: for example 0603WAF1002T5E returned 10 kohm, CL31A226KAHNNNE 22 uF 25 V, APS0650M6R8A 6.8 uH, 0451015.MRL 15 A, PA2512FKF7W0R004E 4 mohm. No mismatch was found, so no board carries a supplier number that points to a different part. The one name difference is the XT30 suffix above. For the six parts not found, no check was possible.

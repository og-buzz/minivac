# Minivac prototype shopping list

Date seen: 2026-12-03 for every price (US dollars unless stated), after a second check the same day. Organised by the steps of `PROTOTYPE.md`.

How to read it:

- "Seen" means the price was on a product page that loaded. "not seen" means the page would not load (403, 429, 503 or blank), showed a placeholder, or showed no price. Where a search result listing showed a figure for such a page, it is given in the note as "listing showed", and it is not counted in any total.
- Totals add only prices seen, at the quantity in the table. Lines marked "not seen" are left out and named under the total, so every total is a lower bound.
- Lines starting **CONTRADICTION** are places where a real product differs from what `BOM.md`, `ELECTRONICS.md` or `SPEC.md` assumed. These are what the prototype is meant to find.
- The builder already owns an anemometer, bench power supplies, oscilloscopes, welders including a spot welder, presses, a hot-air rework station, connectors and crimp tools. These are not on the buy list. Each step has an "Owned, not bought" list that says how the owned item is used in the tests.
- Several shops (Zoro, Dwyer, GetFPV, Amazon, Walmart, K&J Magnetics, Polymaker, Pimoroni) refused automated fetches. Where that happened the page is listed at the end.

## Order first (2026-12-03)

What can be ordered today, in three carts. Sums add only prices seen.

**Cart 1. ReadyMadeRC (Ohio, US)**

| Item | Qty | Price seen | Stock words |
|---|---|---|---|
| EMAX ECO II 2207 1900 KV (ECO222071900) | 2 (one spare) | $12.99 each, $25.98 | "In Stock" |
| Hobbywing Skywalker Mini 30A V2 ESC (2S-4S) | 1 | $21.99 | "In Stock" |
| RMRC Servo Tester & Centering Tool | 1 | $4.99 | "In Stock" |
| **Cart 1 sum** | | **$52.96** | |

Pages: https://www.readymaderc.com/products/details/EMAX-ECO-II-2207-Brushless-Motor-1900KV , https://www.readymaderc.com/products/details/86450-hobbywing-skywalker-mini-30a-v2-esc-2s-4s , https://www.readymaderc.com/products/details/rmrc-servo-tester-centering-tool . The speed controller page does not say "1 to 2 ms" (see Step 1).

**Cart 2. Pololu**

| Item | Qty | Price seen | Stock seen |
|---|---|---|---|
| #5224 drive motor with encoder, back connector | 3 | $32.45 each, $97.35 | 21 |
| #3040 brush roll motor | 2 | $26.45 each, $52.90 | 119 |
| #4766 6-pin lead | 3 | $3.61 each, $10.83 | 279 |
| #4770 6-pin breakout | 3 | $1.49 each, $4.47 | 301 |
| **Cart 2 sum** | | **$165.55** | |
| Only if the bench build goes ahead: #4036 driver carrier | 4 | $8.15 each, $32.60 | not stated |
| Cart 2 sum with the carriers | | $198.15 | |

**Cart 3. Digi-Key**

| Item | Qty | Price seen |
|---|---|---|
| Only if the bench build goes ahead: ST NUCLEO-G0B1RE | 1 | $20.13 (first check, bulk packaging) |
| **Cart 3 sum of prices seen** | | **$0.00** (no price read today); with the Nucleo, $20.13 |

Total of the three carts, prices seen only: $52.96 + $165.55 = **$218.51**; with the two "if the bench build goes ahead" lines, $218.51 + $32.60 + $20.13 = $271.24.

## Contradictions with the design, in one place

1. **Fan motor mounting.** The design says "M3, 16 x 19 mm". The only 22xx motor whose maker drawing was read (Scorpion MII-2204) has **four M2.5 holes on a 16 mm pattern and two M3 holes on a 19 mm pattern**. Most current 5 inch drone motors (EMAX ECO II 2207, iFlight XING2 2207) have a plain **16 x 16 mm M3** pattern, and the EMAX E3 2207 has **19 x 19 mm**. The "M3 x 5 countersunk" fan screws fit only the M3 holes. The lid as first drawn has four countersunk M3 holes: two 16 mm apart on one axis and two 19 mm apart on the other (`cad/parts/lid.py`). **The lid has been redrawn for 16 x 16 mm** (`FANMOTOR_M3_X` and `FANMOTOR_M3_Y` in `cad/layout.py`), the pattern of the EMAX ECO II 2207 chosen for the first test. The Scorpion would be held by the 19 mm pair only, so it does not fit the redrawn lid without another change.
2. **Fan motor shaft.** The design wants an M5 threaded shaft. Scorpion MII-2204 has it (M5, 9 mm thread, 12 mm shaft out of the can). XING2 2207 has a 5 mm shaft with no thread size on the page. Hobbywing XRotor 2205 G2 has a 5 mm shaft, thread not stated. KDE2306XF-2050 has a **plain 3 mm shaft, no thread**. The Scorpion can is 27.9 mm and the body is 17 mm long; 2207 motors are about 27.5 to 29 mm across and 32 to 33 mm long including the shaft, so the lid pocket depth differs by motor.
3. **Fan motor speed.** See the arithmetic below: 1,700 to 1,900 rpm/V leaves almost no speed margin on a nearly empty pack. Motors on sale are mostly 1,700 to 2,400 kV.
4. **Insert hole.** The design's 4.2 mm hole is larger than the 4.0 mm the Ruthex maker manual gives for its 4.6 mm insert (as quoted by CNC Kitchen), and a printed 4.0 mm hole comes out about 0.1 mm small, so 4.1 mm is the value to test.
5. **Brushed driver.** No DRV8231A carrier is sold. The nearest sold carrier is the Pololu DRV8876. Differences are listed under Step 2.
6. **DRV8231A current setting.** Not a contradiction with the board: `pcb/board/motor_drive.ato` sets the limit with a reference voltage on VREF (1.32 V from a divider) and a resistor on the IPROPI current output, as the datasheet describes for the A version. Only the short wording in `ELECTRONICS.md` ("set by a resistor") was loose, and it has been corrected.
7. **Hall switch threshold.** A search result gave 3.9 mT for the DRV5032. That is the DU (unipolar) version. For the FA version the datasheet figures seen in distributor listings are operate 1.5 to 4.8 mT, release 0.5 to 3 mT. Design for 4.8 mT.
8. **Barometer.** No LPS27HHW breakout is sold in the US. The nearest is the LPS28DFW (a different chip, with a 4,060 hPa mode and its own driver).
9. **Optical flow.** No US seller of the PAA5100JE was found. Only Pimoroni (UK) and a Dutch shop.
10. **Encoder length and plug.** The Pololu encoder adds about 7 mm behind the motor (motor 25 mm without it, 32 mm with it, per Pololu's size lines), which meets the 9 mm limit. But the 12 V 100 rpm motors with encoder carry a **6-pin JST SH-style plug on the encoder board**, not soldered leads. `BOM.md` said there is no room for a rear plug; the side-connector version (#5225) is the alternative if the rear plug does not fit.
11. **XT30.** No AMASS-branded pair was found at a US distributor. The DFRobot pair is a substitute. No page showed polarity marks on the housing.
12. **BQ25798 "breakout".** None sold. Only TI's evaluation module, US$199.20.
13. **Tabbed cells.** No tabbed cell of 3.0 Ah or more was found at a US vendor; the only tabbed cells are 2.6 and 2.8 Ah. Not needed: the pack uses bare flat-top cells of the primary type (Samsung INR18650-35E, 3.5 Ah). The tabbed cells stay in Step 4 as an alternative.
14. **Spot-welded joints.** The design's "welded tabs" are made by the builder, who owns a spot welder, with pure nickel strip on the bare cells. No welder, tabbed cells or holders are bought. The holders stay in Step 4 as an alternative that is not needed.
15. **Sensor carriers.** Pololu's VL53L8CX and VL53L4CD carriers have **0.1 inch header pins, no JST SH connector**. The SH leads in Step 3 are for the SparkFun/Adafruit boards only.

## The fan arithmetic (check of the design's kV figure)

Worked from the assumed numbers, not from a maker figure. All motors found are 12N14P (14 poles), so 15,000 rpm is 1,750 Hz electrical, as in `ELECTRONICS.md`.

| Pack voltage | Cell voltage | No-load speed at 100 % duty, 1,800 kV | Share of no-load speed that 15,000 rpm needs |
|---|---|---|---|
| 12.6 V | 4.2 | 22,700 rpm | 66 % |
| 11.1 V | 3.7 | 20,000 rpm | 75 % |
| 9.0 V | 3.0 | 16,200 rpm | 93 % |

- 15,000 rpm divided by the pack voltage gives the kV needed with no losses: 1,190 at 12.6 V, 1,350 at 11.1 V, 1,670 at 9.0 V. So 1,700 to 1,900 rpm/V is the **lowest** that still holds 15,000 rpm near an empty pack. A loaded motor runs below its no-load speed, so a 1,800 kV motor will fall short of 15,000 rpm at the bottom of the discharge. A cut-off near 3.3 V per cell under load (9.9 V) leaves 1,500 rpm/V needed and a 1,800 kV motor about 16 % margin on no-load speed.
- Higher kV costs current for the same torque. At 15 W shaft power and 15,000 rpm the torque is 9.5 mN m. Torque per amp is 9.55 / kV in N m/A, so a 1,800 kV motor needs about 1.8 A and a 2,300 kV motor about 2.3 A at the motor, before no-load current. Motor current is higher than battery current at part throttle.
- Conclusion: kV between 1,800 and 2,300 works. 1,800 is the efficient choice if the pack is kept above 3.3 V per cell; 2,300 kV (Scorpion) gives margin at the cost of about 25 % more motor current and a throttle near 60 % at 11.1 V. Step 1 runs the 1,900 kV motor from the bench supply between 12.6 V and 9 V to find where it stops holding 15,000 rpm.

---

## Step 0. Fits

Buy first, because it also fixes the screws, inserts and magnets for every later step. Step 0 also needs one N20 motor: use one of the three encoder motors from Step 2 (buy it first). It is not counted twice.

### Fasteners and inserts

| Item | Exact product | Spec that matters, and why this one | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| M3 x 8 countersunk socket screw | Zoro Select FHS1XX0308-100P1, 316 stainless, 100 pack | M3-0.5 x 8, flat head hex socket (the listing called it DIN 7991, same family as ISO 10642) | 1 pack (20 needed) | https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-flat-plain-316-stainless-steel-8-mm-length-100-pk-fhs1xx0308-100p1/i/G2168433/ | not seen (403) | listing showed $7.95 per 100. Alternative, 18-8, 50 pack, M510600300008: listing showed $1.89, page not loaded: https://www.zoro.com/zoro-select-m3-050-socket-head-cap-screw-flat-plain-18-8-stainless-steel-8-mm-length-50-pk-m510600300008/i/G9464497 |
| M3 x 5 countersunk | none found | A McMaster 90550A114 (M3 x 5, flat head, 6.00 mm head, 5 per pack) is a venting screw with a hole through it, so it is wrong for the fan mount | 6 | https://www.mcmaster.com/product/90550A114/ | not seen (placeholder) | Cut-down M3 x 8 countersunk screws are the stopgap; the fan motor's thread depth decides. See contradiction 1: on the Scorpion only two holes are M3 |
| M3 x 8 button head (ISO 7380) | boltsandnuts.com M3C08BSHCSA2D-100, 18-8, 100 pack | M3 x 8 | 1 pack (4 needed) | https://www.zoro.com/boltsandnutscom-m3-050-socket-head-cap-screw-button-plain-18-8-stainless-steel-8-mm-length-100-pk-m3c08bshcsa2d-100/i/G614475246/ | not seen (403) | listing showed $6.15 per 100. Aspen Fasteners sells this size only in boxes of 3,000 at $308.21 (seen): do not buy |
| M3 heat-set insert, candidate A | CNC Kitchen "VORON Heat Set Insert M3x5x4", 100 pieces | Page says length 4 mm. OD not stated in text; the name implies about 5 mm. Hole and depth only in an image that could not be read. | 30 (24 plus spares) | https://cnckitchen.store/products/made-for-voron-gewindeeinsatz-threaded-insert-m3x5x4-100-stk-pcs | EUR 9.90 (a euro store; no USD price) | page says in stock but also "Sold out": unclear |
| M3 heat-set insert, candidate B (the one to name) | Ruthex M3S, 4.0 mm long, 100 pieces | Spec table: 4.6 mm OD, 4.0 mm long. Recommended hole **4.0 mm** (from the maker manual, as quoted at https://www.cnckitchen.com/blog/threaded-inserts-for-3d-prints-cheap-vs-expensive). That blog reports printed holes about 0.1 mm small, so draw 4.1 mm. Hole depth: no published figure found; use insert length plus 1 mm (5 mm) as a starting value | 30 | https://www.3djake.com/ruthex/threaded-insert-m3s-100-pieces | $8.13 per 100, ex VAT and delivery (seen) | EU shop shown in USD: check it ships to the US. 22 left |
| Insert, reference only | Prusa M3 "short" (3 mm) and "standard" (5.7 mm) | Neither is 4 mm | none | https://www.prusa3d.com/en/product/heat-set-inserts-m3-short-100-pcs/ | $10.99 per 100 (seen) | do not buy for this design. McMaster 94459A140 (5.7 mm, hole 22 gauge drill) price not seen |
| Insert-setting tip | Prusa "Installation Tips SET for TS100 and TS101" (6 tips plus adapter) | Fits the TS100 and TS101 irons. The listing text also said Pinecil, M2 to M8, but the page did not | 1 | https://www.prusa3d.com/en/product/ts100-101-soldering-adapter-tips-set/ | $24.90 (seen) | 4 to 7 business days. Adafruit's M3 / 4-40 tip page (via Micro Center) returned 403, price not seen |

### Magnets, pins, rod, foam

| Item | Exact product | Spec that matters | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Disc magnet 6 x 2 mm | supermagnete S-06-02-N, N45, nickel, 80 C max | exactly 6 mm diameter, 2 mm thick | 12 (8 plus spares) | https://www.supermagnete.us/eng/disc-magnets-neodymium/disc-magnet-6mm-2mm_S-06-02-N | not seen (page loaded blank) | Sold in tens per the European listing. Do NOT buy Apex "2 x 6 mm", which is a 2 mm x 6 mm long cylinder (https://www.apexmagnets.com/magnets/2mm-x-6mm-cylinders-neodymium-magnet, $6.99 per 50 seen). K&J Magnetics returned 403 |
| Dowel pin 4 x 12 mm | McMaster 97049A212, undersized dowel pin, ISO 2338 h8 | 4 mm, tolerance -0.018 to 0 | 3 | https://www.mcmaster.com/dowel-pins/undersized-dowel-pins | not seen | part number and size came from a search summary; the part page was not opened. Alternative: Zoro Select DIN 6325 4 x 12, 100 pack, https://www.zoro.com/zoro-select-standard-dowel-pin-4-mm-nominal-dia-12-mm-l-hardened-steel-100-pk-dp5004012-100p1/i/G3313414 (403, not seen). Glued into the tank, so m6 press-fit or h8 both work |
| 3 mm steel rod | McMaster precision-ground 3 mm 12L14 shaft (200 mm length), or metric O1 drill rod 3 mm | 3 mm, ground, straight. Cut to 87 mm, deburr | 1 (200 mm cuts to two) | https://www.mcmaster.com/shafts/diameter~3millimeters ; drill rod https://www.mcmaster.com/products/metric-drill-rods | not seen | no part number captured. Amazon O1 3 mm x 3 ft (https://www.amazon.com/Metric-Precision-Ground-Diameter-Length/dp/B09PHSSTVT) gave 503. 12L14 is unhardened: fine for a journal turning in plastic |
| Foam strip 1 x 4 mm, self-adhesive, closed cell | no exact product found | 1 mm thick, about 4 mm wide, 1.2 m | 2 m | https://mcmaster.com/products/foam-tape-strips (loaded without widths or prices) | not seen | The listings found (tesa 4772 and 60402, 3M 4516, 4726, 4508) are 1.6 mm and thicker and wide. Cut a wider 1 mm closed-cell tape (e.g. a 1 mm EPDM or PE foam tape from McMaster) into 4 mm strips; the part number still has to be chosen at the page |

### Filament

Amounts, worked from the BOM volumes (405 cm3 total; TPU is 2 x 2.2 + 9.1 = 13.5 cm3; the rest, 391.5 cm3, assumed all PETG at 1.25 g/cm3; add 25 % for infill difference, brims and failed or test prints):

- PETG: 391.5 x 1.25 = 489 g, with the 25 % about **610 g**. One 1 kg spool.
- TPU 95A: 13.5 x 1.2 = 16 g, with the 25 % about **20 g**. Any spool is far more than needed, but the Roll and Tyres need two or three test prints. Only 750 g spools were found for the Polymaker product.
- The BOM's "PLA or PETG" parts are all assumed PETG here, so one filament type serves.

| Item | Exact product | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|
| PETG 1.75 mm, 1 kg | Prusament PETG Prusa Galaxy Black 1 kg (clearance) | 1 | https://www.prusa3d.com/product/prusament-petg-prusa-galaxy-black-1kg-clearance/ | $20.46 (seen) | stock not stated. Alternative: Polymaker PolyLite PETG 1 kg, PB01007, https://www.bhphotovideo.com/c/product/1809124-REG/polymaker_pb01007_polylite_petg_1_75mm_1000g.html (403; listing showed $19.99 to $22.99) |
| TPU 95A 1.75 mm | Polymaker PolyFlex TPU95, 750 g (PD01001) | 1 | https://www.bhphotovideo.com/c/product/1809173-REG/polymaker_pd01001_polyflex_tpu95_1_75mm_750g.html | not seen (403) | Polymaker's own page (https://shop.polymaker.com/products/polyflex-tpu95) gave 429; a listing showed black at $29.99. MatterHackers sells it too: https://www.matterhackers.com/store/l/polymaker-polyflex-3d-printer-filament/sk/MPL4WL4J (no price shown) |

### Step 0 total (seen prices only)

| Line | Amount |
|---|---|
| Ruthex M3S inserts, 100 | $8.13 |
| Prusa insert tip set | $24.90 |
| Prusament PETG 1 kg | $20.46 |
| **Step 0 total, seen** | **$53.49** |

Not in the total (price not seen): M3 screws (three kinds), supermagnete magnets, dowel pins, steel rod, foam, TPU, and the one motor (counted in Step 2). From listings, the screws, pins and magnets are each under about $15.

---

## Step 1. Suction rig

### Fan motor: three motors with published figures

The design assumed a 28 mm can, 16 x 19 mm M3 pattern, M5 shaft, 1,700 to 1,900 rpm/V. Each row says how it differs.

| Motor | Maker drawing | Can, body, shaft | Mounting | Thread | kV, no-load | Difference from the design |
|---|---|---|---|---|---|---|
| **Scorpion MII-2204-2300kv** (the closest match) | Full dimension PDF read: https://www.scorpionsystem.com/files/i3,123_full_dimension.pdf | can 27.9 mm; body 17 mm; shaft sticks out 12 mm, of which 9 mm threaded; stator 22 x 4 | **4 x M2.5 on 16 mm and 2 x M3 on 19 mm** | **M5** | 2,300 kV; 0.7 A no-load at 10 V; 24 A max continuous; 26 g | kV is 20 to 35 % above the assumed range. Holes are M2.5 on the 16 mm pattern, M3 only on the 19 mm pair. Shaft thread length 9 mm, so "trim to 8 mm" leaves almost nothing for the nut; the 12 mm shaft needs trimming from the end only if the impeller hub is deep |
| **Hobbywing XRotor 2205 G2, 2300 KV** (30405114) | Manuals linked from the page, not read: https://www.hobbywing.com/en/products/xrotor-2205-g2177.html | motor 28.1 mm diameter; length 15.8 mm without shaft, 29.2 mm with; shaft 5 mm; stator 22 x 5 | not on the page | not on the page | 2,300 KV; 1.6 A no-load at 10 V; 0.057 ohm; 25 A max; 29.5 g; recommended ESC 30 A, 3 to 4S | 5 mm shaft whose thread is not stated: it may be a plain shaft with a prop adapter. Pattern has to be taken from the manual. Price not on the page |
| **KDE Direct KDE2306XF-2050** | Drawing read (KDE PDF): https://cdn.shopify.com/s/files/1/0496/8205/files/KDE_Direct_2306XF-2050Kv_-_PRS.pdf | can 28.3 mm (27.8 mm at the base); body 24.5 mm overall; **3 mm shaft, 3.5 mm out, no thread** | M3 on 16 mm (dual 90 degree) and M3 on 19 mm (single 180 degree); also M2.5 on 16 | none | 2,050 kV | Pattern is the best match (M3 on both 16 and 19), but no M5 thread and the product page says **archived, no longer sold** (https://www.kdedirect.com/products/kde2306xf-2050). Use as a drawing reference only |

Other motors seen with prices, without a maker drawing:

| Motor | Price seen | Notes |
|---|---|---|
| EMAX ECO II 2207 1900 KV (model ECO222071900) | $12.99, "In Stock", ships from Ohio (https://www.readymaderc.com/products/details/EMAX-ECO-II-2207-Brushless-Motor-1900KV). The 1700 KV version is the same price and in stock at the same shop. The 2400 KV version is on backorder there ("Backorder Availability Date: December 2026") and at AMain Hobbies ($15.99, "Back Order Now") | Sellers' text (the maker's own shop page could not be loaded). ReadyMadeRC: "Mounting Pattern: M3x16", "Shaft Size: M5", "Weight: 31g (approx.)". AMain (2400 KV page): "16x16mm Mounting Pattern", "115mm 20 AWG silicone wire", "Framework: 12N14P", "Length: 33.2mm", "Diameter: 27.5mm", "Weight (W/O wires): 33.5g", "Prop adapter: M5", "Shaft Thread: CW". **Not seen anywhere:** no-load current, the length of the M5 shaft, a dimension drawing. kV is in the design's range |
| EMAX E3 2207 1900 KV | $14.99, in stock (https://www.readymaderc.com/products/details/87015-emax-e3-series-2207-brushless-motor-1900kv) | **19 x 19 mm** pattern, 28.6 mm x 32.8 mm, **4 mm** shaft (not M5), 1.5 A at 10 V no-load, 31.6 g. No drawing |
| iFlight XING2 2207 1855 KV | $21.07, backorder to December 2026 (readymaderc, https://www.readymaderc.com/products/details/86757-xing2-2207-fpv-motor-unibell-motor-1855kv); $20.99 at iFlight, 1855 KV shown out of stock (https://shop.iflight.com/xing2-2207-4s-6s-fpv-motor-unibell-pro1464) | 5 mm shaft, 16 x 16, 29.08 mm x 32.6 mm, 31.6 g. No drawing |
| EcoPower 2204 2300 KV | $18.99, discontinued (https://www.amainhobbies.com/ecopower-2204-brushless-multirotor-motor-2300kv-ecp-2071/p441720) | 16.0 x 19.0 pitch, 27.7 mm x 17 mm, 3 mm / 5 mm shaft. Not for sale |
| EMAX RS2205 2300 KV | $17.99, discontinued (https://www.amainhobbies.com/emax-rs2205-2300kv-brushless-motor-ccw-rotation-cw-thread-emx-rs2205-2300-ccw/p506666) | 27.9 mm x 31.7 mm, M5 prop adapter thread. Not for sale. GetFPV and Hobbyking pages gave 403 |

**Scorpion MII-2204-2300kv, second check:** still "In stock" at the maker's site at $11.25 beside a struck-out $44.98; the page says "One box included two motors". Where it ships from and how long delivery to the USA takes are not on the site (the company is Scorpion Power System Limited; the contact address is on a Hong Kong domain). No US seller with stock was found. The maker's table gives a 2.98 mm motor shaft; the earlier reading of the maker's drawing gave an M5 thread on the part that sticks out. Both are recorded; the two readings are not reconciled.

**Choice for the first test:** two EMAX ECO II 2207 1900 KV from ReadyMadeRC (one is a spare), because they are in stock in the USA and their size fits the design: 27.5 mm diameter against the 27.9 mm the impeller's cup was drawn round, and the lid has been changed to the 16 x 16 mm pattern. The suction rig runs from a bench supply, so running this motor from 12.6 V down to 9 V shows directly at which pack voltage it stops holding 15,000 rpm. That settles 1,900 kV against about 2,400 kV. The Scorpion pair becomes an optional second order, for a higher-kV comparison (it needs a lid with the 19 mm holes, see contradiction 1).

**Before printing the lid and the impeller**, measure on the real motor: the bell diameter; the distance from the mounting face to the propeller seat (the design allows 19.5 mm); the length of the M5 shaft (the design uses 8 mm); and the depth of the M3 threads in the base. A screw that goes in too deep can reach the windings: with the 2 mm lid an M3 x 5 screw enters 3 mm.

| Item | Exact product | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|
| Fan motor (first test) | EMAX ECO II 2207 1900 KV (ECO222071900) | 2 (one spare) | https://www.readymaderc.com/products/details/EMAX-ECO-II-2207-Brushless-Motor-1900KV | $12.99 each, $25.98 (seen) | "In Stock", ships from Ohio |
| Fan motor, optional second order (not in the total) | Scorpion MII-2204-2300kv | 2 | https://www.scorpionsystem.com/catalog/fpv_racer/motors_6/mii_2204_2300/ | $11.25 each (seen; $44.98 struck out beside it) | "In stock"; shipping origin and delivery time to the USA not seen |

### Speed controller and throttle source

| Item | Exact product | Spec that matters, and why this one | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Single brushless ESC, first choice (ReadyMadeRC) | Hobbywing Skywalker Mini 30A V2 ESC (2S-4S) | Page: 30 A continuous, 40 A burst, 2S to 4S (3 cells fits), 5 V / 3 A BEC, low-voltage cutoff, signal-loss protection. An airplane ESC, which takes a plain servo throttle signal; **the page does not state the 1 to 2 ms pulse range or the firmware**. A servo tester has no supply of its own: the usual arrangement is that the ESC's 5 V BEC powers it through the throttle lead, which is why an ESC with a BEC suits this rig (the tester's page was not read for this; check its instructions) | 1 | https://www.readymaderc.com/products/details/86450-hobbywing-skywalker-mini-30a-v2-esc-2s-4s | $21.99 (seen) | "In Stock" (JSON-LD availability InStock). Low-voltage cutoff may stop the fan early on a nearly empty pack: check it |
| Single ESC, second candidate (ReadyMadeRC) | STRIX Rocket 30A ESC - XT60, Direct Solder Bullets & JST Tap | Page: 30 A, 2S to 4S, XT60 lead of 10 cm, "Based on the Flycolor 30A Flydragon Lite architecture for flashing and programming". **The page does not state the pulse range or the firmware** | 0 | https://www.readymaderc.com/products/details/strix-rocket-30a-esc-xt60-jst | $14.99 (seen) | "In Stock". Not counted; a spare choice. The shop's other 3S to 6S single ESCs found were Castle Talon 25 A ($59.95) and bigger Hobbywing and TBS units |
| Single brushless ESC, candidate from the first check | Thobby (Mepsking) F35A 3-6S single ESC, AM32 | 35 A, 3 to 6S, AM32 firmware, auto-detects 1 to 2 ms PWM and DShot up to 1200, 5.8 g, no BEC. Runs at about a tenth of its rating | 0 | https://www.mepsking.shop/thobby-fpv-drones-esc-f35a-3-6s.html | $28.90, marked down from $39.90 (seen) | page says in stock, ships in 48 hours. Origin not stated: probably China, so delivery may take weeks. Its page is the only one that states the PWM range |
| Single ESC, candidate from the first check | T-Motor F35A 3-6S AM32 single ESC | same class | 0 | https://www.racedayquads.com/products/t-motor-f35a-3-6s-am32-single-esc | not seen (429) | search listings showed it at GetFPV (discontinued page) and Race Day Quads |
| Servo tester / throttle source | RMRC Servo Tester & Centering Tool | A plain tester sends 1 to 2 ms PWM (the page was not read for this). Use manual mode with the knob at minimum before connecting the supply; auto mode can spin the motor | 1 | https://www.readymaderc.com/products/details/rmrc-servo-tester-centering-tool | $4.99 (seen) | "In Stock". The shop also sells the ToolKitRC ST8 Advanced Servo Tester at $54.64 ("In Stock"), https://www.readymaderc.com/products/details/toolkitrc-st8-advanced-servo-tester . First-check alternative: VXB 3-channel tester, listing showed $39.99 |

Prove that the speed controller accepts the tester's pulses before relying on it: at the bench supply, with a current limit set and no blades fitted.

### Owned, not bought (Step 1)

The builder owns these, so none is on the buy list. The rows show how each is used, so the test method stays readable.

| Item | How it is used |
|---|---|
| Bench power supply (was Korad KA3005P, $120.04 seen) | Powers the fan through the speed controller. Set 12 V and a 3 A limit first: a stalled fan will not damage the ESC or the motor. Run from 12.6 V down to 9 V to find the voltage at which the motor stops holding 15,000 rpm. A linear supply can be pushed up by a motor braking into it: add a diode or a battery in parallel if throttle is cut fast |
| Inline watt meter (was Adafruit 3624, $24.95 seen) | Not bought. The bench supply shows volts and amps; watts are the product. Adafruit 3624 or 3626 remain the product candidates if a watt-hour reading is wanted |
| Anemometer (was Extech AN100, $179.54 seen) | Airflow at the exhaust, against the 8 CFM target. A 5 L/s exhaust through a small duct needs a tube adapter to be read accurately |
| Oscilloscope, as the tachometer (was McMaster 1905T22, not seen) | Not bought. Clip it on one phase wire of the fan motor: it reads the electrical frequency. These motors are 12N14P (7 pole pairs), so rpm = frequency x 60 / 7, and 15,000 rpm is 1,750 Hz. Cross-check with the blade tone: the impeller has nine blades, so its tone is at rpm x 9 / 60 Hz (2,250 Hz at 15,000 rpm), which a phone spectrum analyser can show. Not tried here |
| 3-cell pack with protection (was TalentCell YB1203000, price not seen) | Not bought. The bench supply stands in for the pack in this step |
| Manometer, by a U-tube of clear hose | The builder did not say they own one, and none is bought. A U-tube of clear hose with water and a ruler reads it: 0.6 kPa is 61 mm of water, and 1 mm of water is 9.8 Pa. The product candidates stay as options only: Dwyer 1222 Flex-Tube U-tube (Alpha Controls page: "series starts at $76.10", no model price seen; listings $84 to $119) and Dwyer 475-1-FM digital (page gave 403; listings $394.75 and $492.99) |

### Dust-bin filter samples (added 2026-12-05)

For the rig's comparison of the cyclone against a plain bin with a pleated filter, and so that a
bin can be drawn round a filter that anyone can buy. No size below is verified: each is a
seller's figure from a search listing, so the samples are measured before anything is drawn.
Not counted in the step total.

| Item | Why | Qty | Page | Price | Notes |
|---|---|---|---|---|---|
| Filter for Roomba e, i and j series (not the Combo j7+ or j9+), genuine iRobot 3-pack | First choice: the only common robot-vacuum filter near the space (about 75 × 45 mm). Listings give 65 × 51 × 21 mm without saying which figure is the thickness | 1 pack | https://www.irobot.com/en_US/high-efficiency-filter%2C-3-pack-for-roomba-e%2C-i%2C-and-j-series/4639161.html | $36.99 for 3 (seen) | Sold as "high-efficiency", no filter class stated; not sold as washable |
| The same filter from another maker, any multi-pack | Copies may differ in size from the genuine part, and the copy is what most builders will buy | 1 pack | none chosen: packs of 9 to 12 appeared in search listings | not seen | Buy from any seller; note the seller with the measurements |

To measure on both: length, width and thickness of the frame and of the pleats; which way the
air passes; pleat height and count; the seal (foam or rubber, where, how far it compresses);
whether the frame is stiff enough to push into a pocket by hand; and the pressure drop on the rig
at 5 to 8 L/s. Too long for the space, by their listings, and not bought: the Eufy 11S family
(about 146 × 56 × 22 mm) and the Roborock S5/S6 family (about 165 × 52 × 13 mm, washable).

### Step 1 total (seen prices only)

| Line | Amount |
|---|---|
| EMAX ECO II 2207 1900 KV x 2 | $25.98 |
| Hobbywing Skywalker Mini 30A V2 ESC x 1 | $21.99 |
| RMRC Servo Tester x 1 | $4.99 |
| **Step 1 total, seen** | **$52.96** |

Not in the total: the optional Scorpion pair ($22.50), the Strix and Mepsking speed controllers, any manometer product. The bench supply, anemometer, oscilloscope and the rest are owned.

---

## Step 2. Rolling chassis

### Motors and leads

| Item | Exact product | Spec that matters | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Drive motor with encoder, 12 V, about 100 rpm | Pololu #5224, 298:1 Micro Metal Gearmotor HPCB 12V with 12 CPR encoder, **back connector** | 110 rpm no-load at 12 V, 80 mA free-run; **stall 0.75 A** (extrapolated; Pololu warns stalling can damage the gearbox); stall torque 3.3 kg cm; 10 x 12 mm gearbox, 3 mm D shaft 9 mm long; encoder 12 CPR (both edges, both channels) at the motor shaft, so about 3,576 counts per output turn; **encoder supply 2.7 to 18 V**; hall effect. Size 10 x 12 x 32 mm (25 mm without the encoder, so the encoder adds about 7 mm) | 3 (2 plus a spare) | https://www.pololu.com/product/5224 | $32.45 each (seen) | 21 in stock (page data, 2026-12-03); "active and preferred". Side-connector twin #5225, same price, 74 in stock: https://www.pololu.com/product/5225 . The pages name "DigiKey Marketplace (ships from the USA, direct from Pololu)" as a distributor |
| Brush roll motor, 12 V, 300 to 500 rpm, no encoder | Pololu #3040, 75:1 Micro Metal Gearmotor HPCB 12V | 450 rpm no-load at 12 V, 80 mA; stall 0.75 A; 3 mm D shaft 9 mm; terminals are 2 mm wide, 6 mm apart (other versions 1.5 mm, 7 mm) | 2 (one spare) | https://www.pololu.com/product/3040 | $26.45 each (seen) | 119 in stock. A 100:1 330 rpm version is #3041 ($26.45, 213 in stock) if 450 rpm is too fast for the roll |
| 6-pin lead for each drive motor | Pololu #4766, 6-pin female-female JST SH-style cable, 16 cm, 28 AWG | rated 1 A, 50 V | 3 | https://www.pololu.com/product/4766 | $3.61 each (seen) | 279 in stock. Single-ended 30 cm #4763 ($3.00, https://www.pololu.com/product/4763) if the other end is to be soldered |
| Breakout to take the lead to 0.1 in pins | Pololu #4770, 6-pin male top-entry JST SH-style breakout | 0.1 in through holes, 1 A | 3 | https://www.pololu.com/product/4770 | $1.49 each (seen) | 301 in stock. Labels are on the board's silkscreen only |

**Lead wire order (all Pololu 6-pin motor/encoder products, page-stated):** pin 1 green, encoder GND; pin 2 white, encoder channel B; pin 3 yellow, encoder channel A; pin 4 blue, encoder Vcc (2.7 to 18 V); pin 5 black, motor M2; pin 6 red, motor M1 (+). The cable pages give this map once for both ends, which means the lead is straight (pin 1 to pin 1), but no page uses the word. Check with a meter. Pololu also sells a "standard colour" version (black on pin 1): items 5540 to 5547, not priced here.

**Connector order against the main board:** the board's 6-pin drive-motor connector (`pcb/board/motor_drive.ato`) is wired 1 ground, 2 encoder A, 3 encoder B, 4 encoder supply, 5 motor, 6 motor. The Pololu lead is 1 ground, 2 encoder B, 3 encoder A, 4 encoder supply, 5 motor, 6 motor. Only A and B are swapped, which reverses the counting direction and is settled in firmware. No pin carries power where the board expects a signal. The encoder supply range of 2.7 to 18 V includes the board's 3.05 V.

**CONTRADICTION (rear plug):** see item 10 above. The brush motor (#3040) has bare solder terminals, no connector, so the 2-pin brush-motor connector on the board needs leads soldered to it.

### Controller and drivers

Digi-Key and Mouser pages (the Nucleo, the fuses) could not be read on the second check (403 and a bot wall). Every figure for those parts in this file is from the first check.

| Item | Exact product | Spec that matters | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Supervisor board | ST NUCLEO-G0B1RE (STM32G0B1RET6, Nucleo-64) | the same microcontroller as the main board | 1 | https://www.digikey.com/en/products/detail/stmicroelectronics/NUCLEO-G0B1RE/13693669 | $20.13 (seen, bulk packaging) | **377 in stock but a 99-week standard lead time shown**, plus a purchase limit per 30 days (first check; the Digi-Key and Mouser pages could not be read on the second check, see below). ST's own store page (https://estore.st.com/en/nucleo-g0b1re-cpn.html) loaded only its menus: price not seen. Mouser was not found in the search |
| Brushed motor driver carrier, closest sold part | Pololu #4036, DRV8876 Single Brushed DC Motor Driver Carrier | 4.5 to 37 V; 1.3 A continuous; current limit set by the VREF voltage and the CS resistor, **default about 2 A** with 5 V on SLEEP; CS output about 2.5 V/A; FAULT output (open-drain, needs a pull-up); PMODE pin selects PH/EN (default) or IN/IN; SLEEP low puts it asleep, outputs high impedance; reverse-polarity protection on the carrier; 0.6 x 0.7 in | 4 (three plus a spare) | https://www.pololu.com/product/4036 | $8.15 each (seen; $7.50 at 5) | no stock count; backorder allowed |
| Alternative carrier | Pololu #4035, DRV8874 | 2.1 A continuous; limit about 4.4 A by default (the Features list said 3.5 A: the page contradicts itself); CS about 1.1 V/A | 0 | https://www.pololu.com/product/4035 | $11.94 (seen) | too much current for 0.75 A stall unless the limit is lowered; the DRV8876 is the better fit |
| Pack monitor | Adafruit #5832 INA228 breakout | STEMMA QT / Qwiic, 85 V, 20-bit, **integrated 15 milliohm shunt, up to 10 A (high-current mode) or 2.75 A continuous** | 1 | https://www.adafruit.com/product/5832 | $14.95 (seen) | in stock. I2C address options not on the page. The fan branch (about 1.5 to 2 A) fits, but a stalled fan or three motors together could pass 2.75 A |

**What differs from the DRV8231A (the design's part), from the pages and search summaries read:**

- The DRV8231A (per a TI datasheet summary): 4.5 to 33 V, 3.7 A peak, two inputs IN1 and IN2, current regulation set by VREF, current mirror output IPROPI. The DRV8876 carrier: up to 37 V, 3.5 A overcurrent trip, PH/EN or IN/IN modes chosen by PMODE, VREF-based limit plus a CS resistor, extra FAULT, IMODE and PMODE pins, and a reverse-voltage circuit the DRV8231A board will not have.
- Pololu's default limit is about 2 A and the design wants about 1 A: add a resistor from VREF to GND (page instruction), or drive VREF from a DAC.
- Set PMODE high for IN/IN to match the design's IN1 and IN2 signals, and tie IMODE per the datasheet.
- SLEEP on the carrier: low is asleep and default low, which matches "sleep pins pulled low".
- Both parts are in TI's DRV887x/823x family, so firmware that sets PWM on two inputs and reads an analog current output carries over; the current-limit and sense-scale numbers do not.
- The nearest DRV8231A hardware found was a community board design on PCBWay (35 x 35 mm, trim-pot limit), a design not a product.

### Wire, jumpers, crimps

| Item | Exact product | Spec | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Hook-up wire | Adafruit #1311, 22 AWG solid core, 6 x 25 ft | solid wire is good on a bench and poor on a moving robot; use the stranded jumpers below for anything that flexes | 1 | https://www.adafruit.com/product/1311 | $15.95 (seen) | in stock |
| Jumper leads, male-male | Pololu #1730, premium jumper wire 10-pack, 6 in, 26 AWG stranded | black; other colours #1731, #1734 to #1739 | 1 | https://www.pololu.com/product/1730 | $5.95 each (seen) | no stock count; the page offers a stock notification, so it may be out of stock |
| Jumper leads, male-female | Pololu #1720, 10-pack, 6 in | for Nucleo header pins to carriers | 1 | https://www.pololu.com/product/1720 | $5.95 each (seen) | backorder allowed. Adafruit #758 male-male (40 x 6 in, $3.95) is **out of stock** |
| Connectors for the motor leads | the Pololu leads and breakouts above | the encoder motors need no crimping. The brush motor's two terminals are soldered; for a plug use a JST PH 2-pin (the thermistor connector family in `SPEC.md`) | 1 set | (see Step 3 for JST SH crimp parts, search only) | not seen | Pololu's connector category lists no crimp housings or contacts |

### Step 2 total (seen prices only)

| Line | Amount |
|---|---|
| 3 x Pololu #5224 | $97.35 |
| 2 x Pololu #3040 | $52.90 |
| 3 x Pololu #4766 cables | $10.83 |
| 3 x Pololu #4770 breakouts | $4.47 |
| Nucleo G0B1RE | $20.13 |
| 4 x Pololu #4036 | $32.60 |
| Adafruit INA228 | $14.95 |
| Adafruit hook-up wire | $15.95 |
| 2 x Pololu #1730 and #1720 packs, one each | $11.90 |
| **Step 2 total, seen** | **$261.08** |

One motor from this order serves Step 0.

---

## Step 3. Sensing

### Distance, motion and pressure sensors

| Item | Exact product | Spec that matters, and why this one | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Forward sensor | Pololu #3419, VL53L8CX carrier | 8 x 8 zones; VIN 3.2 to 5.5 V; on-board 1.8 V and 3.3 V regulators; 13 x 23 mm; **0.1 in header pins, no JST connector**; pins VIN, GND, CORE/IOVDD, AVDD, SDA/MOSI, SCL/MCLK, MISO, CS, INT, SPI/I2C, LP, SYNC; I/O level-shifted to VIN | 1 | https://www.pololu.com/product/3419 | $24.95 (seen) | no stock count; backorder allowed |
| Drop sensor | Pololu #3692, VL53L4CD carrier | VIN 2.8 to 5.5 V; 13 x 18 mm; 0.1 in pins; pins VDD, VIN, GND, SDA, SCL, XSHUT, GPIO1 | 4 (three plus a spare) | https://www.pololu.com/product/3692 | $13.95 each (seen) | no stock count; backorder allowed |
| Optical flow | Pimoroni PIM573 "PAA5100JE Near Optical Flow SPI Breakout" | PixArt PAA5100JE; 15 to 35 mm working height (listing); SPI, 3 to 5 V | 1 | https://shop.pimoroni.com/en-us/products/paa5100je-optical-tracking-spi-breakout | not seen (429 on both Pimoroni URLs) | Pimoroni ships from the UK. No US seller or Tindie listing found; a Dutch shop (Kiwi Electronics) listed 9 in stock with about 55 EUR shipping to the US (listing). Nearest alternative sold in the US: SparkFun SEN-24904, PAA5160E1 with IMU and MCU, Qwiic, 10 to 27 mm height, listed $84.95 in stock (listing, not loaded): https://www.sparkfun.com/products/24904. What decides: the PAA5160's working height is 10 to 27 mm, the design's window height has to fit |
| Gyro and accelerometer | SparkFun SEN-21325, LSM6DSV16X breakout (1 in square) | I2C, SPI and I3C; 0x6B default, 0x6A alternate; 2 Qwiic (JST SH 4-pin) connectors plus 0.1 in pins | 1 | https://www.sparkfun.com/sparkfun-6dof-imu-breakout-lsm6dsv16x-qwiic.html | $24.54 (seen) | in stock. Micro version SEN-21336, $25.50, stock contradictory: https://www.sparkfun.com/sparkfun-micro-6dof-imu-breakout-lsm6dsv16x-qwiic.html . Adafruit has no LSM6DSV16X. The page did not give the header pin order |
| Barometer (two, plus a spare) | Adafruit #6067, LPS28DFW (LPS28) breakout | 260 to 1260 hPa or 260 to 4060 hPa, 0.5 hPa accuracy, 24 bit; address 0x5C default, 0x5D by jumper; gel-filled, rated to 10,000 hPa, O-ring sealable metal port for tubing; 2 STEMMA QT connectors (VIN, GND, SCL, SDA) | 3 | https://www.adafruit.com/product/6067 | $12.50 each (seen) | 62 in stock. **Difference from LPS27HHW:** different chip and register map (driver needs changing), it adds the 4,060 hPa mode, same family and address pair. Alternative: SparkFun SEN-21221 LPS28DFW, $19.95, https://www.sparkfun.com/sparkfun-absolute-digital-barometer-lps28dfw-qwiic.html (stock contradictory). ST's STEVAL-MKI213V1 holds the real LPS27HHW (Digi-Key 497-STEVAL-MKI213V1-ND, $18.82 by a keyword search, 3 in stock, 7 weeks) but is a DIL24 socket adapter that needs a STEVAL-MKI109 board, not a breakout. Both barometers share one address, so each sits on its own mux channel, as the design says |
| I2C multiplexer | Adafruit #2717 TCA9548A, 8 channel | 0x70 to 0x77 by solder jumpers; header pins shipped loose | 1 | https://www.adafruit.com/product/2717 | $6.95 (seen) | in stock. Alternative SparkFun BOB-16784 with 10 Qwiic ports, $6.95 (seen): https://www.sparkfun.com/sparkfun-qwiic-mux-breakout-8-channel-tca9548a.html . What decides: the Qwiic board needs no soldering for the Qwiic sensors; the Adafruit board gives access to bare channel pins for the Pololu carriers |
| Camera and wifi board | Seeed XIAO ESP32S3 Sense, 113991115 | board, plug-in camera (OV5640 listed, "may ship OV5640 or OV3660"), antenna, two 7-pin headers, heat sinks | 1 | https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html | $18.90 (seen) | stock not shown; a Mouser listing (713-113991115) showed none in stock, 6,892 on order (listing; Mouser timed out). The page offers pre-soldered and un-soldered options, not stated which the price covers |

### Hall switches and magnets

| Item | Exact product | Spec that matters | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Hall switch, bare chip | TI DRV5032FADBZR (SOT-23-3), Digi-Key 296-47765-1-ND | 1.65 to 5.5 V; omnipolar; push-pull output; 20 Hz sample; **operate 1.5 to 4.8 mT, release 0.5 to 3 mT** (distributor listings); pins 1 VCC, 2 OUT, 3 GND (from a datasheet search snippet; the TI PDF could not be read: check before wiring) | 5 (two plus spares) | https://www.digikey.com/en/products/detail/texas-instruments/DRV5032FADBZR/7400094 | $0.29 each at 5 (seen; $0.33 at 1) | 28,371 in stock; 26-week standard lead time. The DBZT version is obsolete ($1.01, 572 in stock): https://www.digikey.com/en/products/detail/texas-instruments/DRV5032FADBZT/7403250 . Mouser timed out |
| SOT-23 adapter | SparkFun BOB-00717, SOT-23 to DIP | 0.34 x 0.46 in; the page has no pin map (schematic only) | 3 | https://www.sparkfun.com/sparkfun-sot23-to-dip-adapter.html | $1.25 each (seen) | in stock. Adafruit's SOT-23 adapter is #1230 (13-pack, $4.95 at Digi-Key, 0 in stock, 18 weeks: https://www.digikey.com/en/products/detail/adafruit-industries-llc/1230/5022801), not #1210, which is a SOIC/TSSOP-14 board |
| Breakout, alternative | ScoutMakes DRV5032 Hall Sensor Breakout (Adafruit ID 6051 per a listing) | carries the **FB** variant (DRV5032FBDBZR), not FA; 3-pin JST PH 2 mm connector plus 3-pin header | 0 | https://learn.adafruit.com/scoutmakes-drv5032-hall-sensor/overview | not seen (Adafruit product page not fetched) | different part; FB has different thresholds. Not equal to the design's FA |
| Disc magnet for the hall switches | Apex Magnets M5X2MMDI, 5 x 2 mm N48 disc, pack of 30 | surface field about 316 mT, pull 1.18 lb. By my own on-axis estimate (not a maker figure) the field is roughly 20 to 30 mT at 5 mm and about 4 mT at 10 mm, against the worst-case operate level of 4.8 mT. Omnipolar, so either pole works. **Test it at the real gap** | 1 pack | https://www.apexmagnets.com/5mm-x-2mm-disc-neodymium-magnet | $9.99 per 30 (seen) | in stock |

### JST SH leads (straight or reversed)

| Item | Exact product | Wiring as the page states | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| 4-pin SH to male-pin pigtail | SparkFun PRT-17912, 150 mm | black GND, red 3.3 V, blue SDA, yellow SCL, bare pin end | 3 | https://www.sparkfun.com/products/17912 | $1.95 each (seen) | in stock. For the LSM6DSV16X, barometers and mux |
| 4-pin SH to SH | Adafruit #4210, 100 mm | red 3.3 V, black GND, blue SDA, yellow SCL, same colours at both ends (straight; the page does not use the word) | 0 | https://www.adafruit.com/product/4210 | $0.95 (seen) | **out of stock**. Also out of stock: #4209 (male pins), #4397 (female pins) |
| 5-pin SH, female-female | Pololu #5533, 10 cm | black on pin 1, red on pin 2, other colours not given. Straight is implied by a single colour map; no page says "reversed" | 2 | https://www.pololu.com/product/5533 | $2.81 each (seen) | no stock count; backorder allowed. Adafruit sells no 1 mm 5-pin or 6-pin SH cable. This is the camera-board lead of `SPEC.md` (wired pin 1 to pin 1) |
| 6-pin SH, standard colours | Pololu #5543, 10 cm, female-female | black pin 1, red pin 2 | 0 | https://www.pololu.com/product/5543 | $3.32 (seen) | optional, for motor leads if encoder colours are unwanted |

SH crimp parts, listing only: JST SHR-04V-S-B 4-position housing and SSH-003T-P0.2-H contact (Digi-Key listings, $0.15 and $0.03, US product pages not captured); SHR-09V-S at $0.17 with 17,883 in stock shows the SHR family is stocked. A crimp tool for 28 to 32 AWG is not listed here.

### Step 3 total (seen prices only)

| Line | Amount |
|---|---|
| VL53L8CX | $24.95 |
| 4 x VL53L4CD | $55.80 |
| LSM6DSV16X (SEN-21325) | $24.54 |
| 3 x Adafruit LPS28 | $37.50 |
| TCA9548A | $6.95 |
| 5 x DRV5032FADBZR | $1.45 |
| 3 x SOT-23 adapter | $3.75 |
| Apex 5 x 2 mm magnets | $9.99 |
| XIAO ESP32S3 Sense | $18.90 |
| 3 x SparkFun PRT-17912 | $5.85 |
| 2 x Pololu #5533 | $5.62 |
| **Step 3 total, seen** | **$195.30** |

Missing from the total: the PAA5100JE (not seen; the SparkFun alternative is listed at about $85, the Pimoroni one is UK).

---

## Step 4. Power

Two notes added after the list was researched:

- **The charger evaluation module can be left out.** No small board carries the BQ25798, and TI's module is $199.20. For the first charge and discharge tests the bench supply of Step 1 does the same job: set 12.6 V and a 1.0 A current limit and charge the pack through its protector, in the bag, attended. The charger chip is then first tried on the main board. Without the module the base total of this step is $58.76.
- **The pack board has a soldered 15 A surface-mount fuse again** (Littelfuse 0451015.MRL, machine-fitted by the assembler, 2026-12-05); it no longer takes a blade fuse. The stopgap harness below still uses its own ATO blade fuse and inline holder; the spares are not common with the pack board.

### Cells and joining

The builder owns a spot welder. The pack uses bare flat-top cells of the primary type, welded with pure nickel strip by the builder. No tabbed cells, holders or welder are bought.

| Item | Exact product | Spec that matters | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| 18650 cell, primary | Samsung INR18650-35E, flat top, unprotected | page: 3,500 mAh (min 3,350), 8 A continuous | 4 (three plus a spare) | https://www.18650batterystore.com/products/samsung-35e-18650-3500mah-8a-battery | $7.45 each at 1; $5.50 each from 10 (first check) | second check: not seen (403 by curl, 429 by the fetch tool). First check: in stock, ships in about 1 business day |
| Pure nickel strip, 0.15 x 8 mm | 18650BatteryStore pre-cut pack of 200, 99.7 % pure | 0.1, 0.15 or 0.2 mm; 5 or 8 mm | 1 | https://www.18650batterystore.com/products/pure-nickel-strip-tabs-pre-cut-pack-of-200 | not seen (403, then 429) | first-check listing showed rolls from $6.79. Pure nickel only: nickel-plated steel strip is not wanted |
| 18650 cell, second | Panasonic NCR18650B 3,400 mAh, flat top, unprotected | about 4.9 A continuous (sellers say 4.8 to 6.8) | 0 | https://www.illumn.com/18650-panasonic-3400mah-ncr18650b-flat-top.html | not seen (403) | listing showed $7.99 in stock. 18650BatteryStore and Orbtronic listings showed it sold out |

### Owned, not bought (Step 4)

| Item | How it is used |
|---|---|
| Spot welder (was VEVOR 11.6 kW, $189.90 seen) | Welds the pure nickel strip to the bare cells. Learn on scrap cells first |
| Crimp tools and connector kits | Used for the pack leads and the JST SH leads, so no tool is bought for them |
| Bench power supply | First charge and discharge tests (set 12.6 V and a 1.0 A limit, attended, in the bag), in place of the charger board |
| Optional 3-cell pack (TalentCell, Step 1) | Not bought |

### Alternatives not needed

| Item | Exact product | Notes |
|---|---|---|
| Cells with tabs already welded | Only Batteries Molicel P28A INR18650-P28A, 2,800 mAh, welded tabs both ends; $37.69 for the 3-pack, $14.69 single (first check) | 2.8 Ah, below the design's 3.0 Ah floor; the page said "not available at the moment" while its data said in stock. SparkFun PRT-13189, 2,600 mAh with solder tab, 1C max, $10.54, https://www.sparkfun.com/lithium-ion-battery-18650-cell-2600mah-solder-tab.html |
| Holder | Keystone 1042 single 18650 holder, Digi-Key 36-1042-ND, $5.99 each (first check) | spring contact resistance, SMT tabs poor for 3 A to 15 A leads. A bench test only |

### Charger, protector, sensing and wiring

| Item | Exact product | Spec that matters | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| Charger board | TI BQ25798EVM, Digi-Key 296-BQ25798EVM-ND | 1 to 4 series cells (3S supported); 3.6 to 24 V input | 1 | https://www.digikey.com/en/products/detail/texas-instruments/BQ25798EVM/15286863 | $199.20 (seen) | 75 in stock; **12-week manufacturer lead time**; a purchase limit notice. TI's own page showed "Log in to order" and gave conflicting stock. No breakout from Adafruit, SparkFun or Tindie found. USB-PD-CHG-EVM-01 (BQ25798 plus a USB-C PD controller): https://www.digikey.com/en/products/detail/texas-instruments/USB-PD-CHG-EVM-01/14004336 , price not seen, listing showed a 12-week lead time |
| NTC thermistor | Vishay NTCLE100E3103JB0, Digi-Key BC2301-ND | 10 kohm, radial, 5 % | 3 | https://www.digikey.com/en/products/detail/vishay-beyschlag-draloric-bc-components/NTCLE100E3103JB0/769411 | $0.61 each (seen) | 21,074 in stock; 15-week lead time. B25/85 = 3977 K was **not confirmed on the page**; Mouser timed out |
| XT30 pair | DFRobot FIT0586, XT30 male and female pair, Digi-Key 1738-1436-ND | the substitute for AMASS XT30U-M/F, which was not found at Digi-Key, Mouser, Adafruit or Pololu. Rated 15 A continuous, 30 A peak (Pimoroni listing for XT30) | 2 pairs | https://www.digikey.com/en/products/detail/dfrobot/FIT0586/9559255 | $1.90 per pair (seen) | 12,805 in stock; 9-week lead time. XT30 housings are keyed by one bevelled corner; no polarity marks were confirmed on any page, so mark them and check with a meter (see `SPEC.md`) |
| 18 AWG silicone wire | ProtoSupplies ultra-flexible silicone wire, 18 AWG, red and black | 600 V, 200 C (listing) | 3 m of each colour | https://protosupplies.com/product/silicone-wire-18awg-ultra-flexible/ | $0.55 per foot (seen); 10 ft of each is $11.00 | stock not stated. Adafruit's silicone wire is 22 and 26 AWG only. Remington 18STRREDGPT25 is PVC, not silicone, $23.72 per 25 ft |
| 15 A fuse | Littelfuse 0ATO015.V, 15 A ATO blade, Digi-Key F5043-ND | 32 V AC/DC | 3 | https://www.digikey.com/en/products/detail/littelfuse-inc/0ATO015-V/2519127 | $1.35 each (seen) | 12,672 in stock; 16-week lead time |
| Fuse holder | MPD BF353 inline blade holder, Digi-Key BF353-ND | 15 A; ATC/ATO fit not confirmed on the page (BF352 is stated for ATC/ATO) | 2 | https://www.digikey.com/en/products/detail/mpd-memory-protection-devices/BF353/8119223 | $4.14 each (seen) | 11,387 in stock; 20-week lead time. Lead gauge not seen: BF352 has 16 AWG leads, so the 18 AWG pack wire needs checking. BF352 at $2.48 is out of stock until 2027-01-14: https://www.digikey.com/en/products/detail/mpd-memory-protection-devices/BF352/8119222 |
| Charging bag | Zeee large fireproof LiPo bag, 14.17 x 7.87 x 9.84 in, ASIN B0C2YW2QVJ | claims 1000 F heat resistance; Zeee says it limits damage and does not guarantee containment | 1 | https://www.amazon.com/Zeee-Battery-Fireproof-Explosionproof-Capacity/dp/B0C2YW2QVJ | not seen (503) | listing showed $26.99 for a variant (B07KZQZBN2). A metal ammo can with a ceramic tile is the other common choice |

### Pack protector for early tests (BQ77915 has no breakout)

| Option | Exact product | Spec | Qty | Source and URL | Price seen | Stock and notes |
|---|---|---|---|---|---|---|
| (a) ready-made 3S protection board | generic 3S 12.6 V, 20 A BMS module (marketplace). Example: Walmart item 5579795658 | listings: 12.6 V charge, 20 A max discharge, over-charge, over-discharge, over-current and short-circuit protection. Balancing is not consistently stated. Balance leads follow the order 0 V, 4.2 V, 8.4 V, 12.6 V | 1 | https://www.walmart.com/ip/5579795658 | not seen (blocked by a human check) | no Adafruit, Pololu, SparkFun or Digi-Key 3S board found. **Thresholds not read on any page**: check with a meter before trusting it. Common 3S boards trip near 4.25 V and 2.5 V per cell, which is looser than the design's protector (unverified) |
| (b) TI evaluation module | TI BQ77915EVM-014, Digi-Key 296-50752-ND | 3 to 5 series cells, with FETs and a thermistor, autonomous balancing | 1 (optional) | https://www.digikey.com/en/products/detail/texas-instruments/BQ77915EVM-014/9686079 | $211.15 (seen) | 3 in stock; 12-week lead time; purchase limit once per 30 days. Thresholds not read (TI user guide SLUUBU2 would not convert). TI's own page: https://www.ti.com/tool/BQ77915EVM-014 (login) |

### Step 4 total (seen prices only)

Base (what the plan needs, without the optional items):

| Line | Amount |
|---|---|
| 4 x Samsung 35E (first-check price) | $29.80 |
| BQ25798EVM | $199.20 |
| 3 x NTC | $1.83 |
| 2 x XT30 pair | $3.80 |
| Silicone wire, 10 ft red plus 10 ft black | $11.00 |
| 3 x fuse | $4.05 |
| 2 x fuse holder | $8.28 |
| **Step 4 base total, seen** | **$257.96** |

Optional and not in the base: BQ77915EVM-014 $211.15. Not seen: nickel strip, charging bag, generic BMS. The spot welder is owned; the tabbed Molicel cells and the holders are alternatives not needed.

---

## Overall total (seen prices only)

| Step | Seen total | Sum |
|---|---|---|
| 0. Fits | $53.49 | |
| 1. Suction rig | $52.96 | $25.98 + $21.99 + $4.99 |
| 2. Rolling chassis | $261.08 | |
| 3. Sensing | $195.30 | |
| 4. Power (base) | $257.96 | |
| **All steps** | **$820.79** | $53.49 + $52.96 + $261.08 + $195.30 + $257.96 |
| All steps without the charger evaluation module (see Step 4) | $621.59 | $820.79 - $199.20 |

Add for the optional protector EVM: $211.15, giving $1,031.94. The overall figure is a lower bound: lines marked "not seen" (screws, magnets, pins, rod, foam, TPU, PAA5100JE, nickel strip, charging bag, generic BMS) are missing, and what they add was not estimated. Not in it because the builder owns them: bench supplies, anemometer, oscilloscopes, spot welder, hot-air station, crimp tools and connector kits. Shipping and tax are not counted. The optional Scorpion pair ($22.50) is not in it either.

Lead-time warnings from the pages: Nucleo G0B1RE 99 weeks (377 in stock now), BQ25798EVM 12 weeks (75 in stock), BQ77915EVM 12 weeks (3 in stock), XIAO ESP32S3 Sense (Mouser none in stock), iFlight XING2 backorder to December 2026, Digi-Key lead times of 9 to 26 weeks on the cheap parts that are in stock now. Order from stock, soon.

## Pages that would not load or showed no price

- 403: Digi-Key and Mouser (second check: fuses and Nucleo; first-check figures kept), 18650BatteryStore (curl; the fetch tool got 429), Zoro (all pages), B&H, Dwyer/DwyerOmega, Kele, GetFPV, Hobbyking, Microcenter, K&J Magnetics, Accu-Components, Bolt Depot, Hisco (blank), Newegg, Illumn, Powerwerx.
- 429: Polymaker shop, Pimoroni (both URLs), Race Day Quads, DefianceRC, KDE Direct product page (second try), 18650BatteryStore (Molicel and nickel strip), CNC Kitchen M3 x 5.7 page, Battery Junction, IMR Batteries.
- 503: Amazon (O1 rod, Zeee bag).
- Blank or without prices: supermagnete.us, McMaster category pages and product pages (placeholder price), Walmart (human check), ST eStore, TalentCell page (no price), Mouser (timeouts for the DRV5032, XIAO and NTC).
- Drawings read: Scorpion MII-2204 and KDE2306XF-2050. Not readable by the fetch tool: Pololu micro-metal dimension PDF, TI datasheets for DRV5032 and BQ77915EVM.

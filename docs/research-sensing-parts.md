# Sensing parts for a small robot vacuum: beyond the camera

Research date: 2026-12-03. Method: web search and page fetches on 2026-12-03. Where a figure came from a PDF datasheet, the PDF was downloaded and its text extracted; where it came from a retailer page, that page was fetched or a search result summarised it (marked "search summary"). Prices were seen on 2026-12-03 unless another date is given; most shop pages carry no date of their own, only a copyright footer, so a price here means "listed on the day I looked".

Labels used: **datasheet** = read from the maker's PDF; **page** = maker or shop page; **secondary** = a third-party write-up, forum, patent or search summary; **estimate** = my arithmetic; **my reading** = interpretation, not sourced; **not found** = I looked and did not find it; **from memory, unverified** = not from a source.

Related notes: `ELECTRONICS.md` (sections "Controller and sensors") and `research-controller.md` (2026-12-02). This file does not repeat the VL53L1X, VL53L5CX/L7CX, VL6180X, IMU, encoder and bumper-switch tables there. Where a finding here changes the plan, it is in "What changes the present plan" at the end.

Robot constraints used: 175 mm wide, 75.5 mm tall, upper level about 20 mm of inside height, electronics bay with 6 mm under and 12 mm over the board, battery 9 to 12.6 V.

---

## 0. Answer to the owner's question

Newer robot vacuums do use sensors other than a plain camera: a rotating or fixed dToF lidar, structured light or line lasers for 3D obstacle shape, multi-zone ToF, ultrasonic floor-type sensors, optical floor-tracking sensors, and a camera on top for object recognition. The Ecovacs and Roborock pages found describe stacks of several of these (secondary: https://robovacguide.com/how-obstacle-avoidance-works/ , https://ecovacs.com/au/blog/robot-vacuum-with-obstacle-avoidance , both commercial pages, undated). For this robot the camera is not needed for avoiding obstacles or drops. A multi-zone ToF sensor does that without images, without a vision processor and at a fraction of the power. What the camera adds is recognising things (a sock, a cable) and a view for the owner. That is a feature choice, not a safety need.

---

## 1. Multi-zone time-of-flight sensors

| Part | Maker | Measures | Range (min / max) | FoV | Zones | Rate | Interface | Supply and current | Size | Window / mounting | Price in ones, where, date | Source and date |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VL53L8CX | ST | distance per zone, direct ToF, 940 nm | 2 cm / 400 cm (dark, 88% target); 285 cm at 5 klux (88%); 165 cm at 5 klux (17% grey), 4x4 at 30 Hz | 45 x 45 deg (65 deg diagonal) | 4x4 or 8x8 | up to 60 Hz (datasheet); 30 Hz typical use | I2C 1 MHz (0x52) or SPI 3 MHz | AVDD 3.3 V, CORE 1.8 V, IOVDD 1.2/1.8 V. Pololu board: 100 mA typical ranging, 150 mA peak | 6.4 x 3.0 x 1.75 mm LGA16 | cover glass opening must be at least the stated exclusion zone; ST says compatible with a wide range of cover glasses | Pololu carrier #3419 US$24.95 (1), 22.95 (5), 21.12 (25); "active, preferred", backorder allowed, no stock count shown (page, 2026-12-03). Digi-Key US$29.95, 175 in stock in one search-summary snapshot (undated) | datasheet DS14161 Rev 12, July 2025: https://www.st.com/resource/en/datasheet/vl53l8cx.pdf ; https://www.pololu.com/product/3419 |
| VL53L7CX | ST | as above | 2 cm / 350 cm | 60 x 60 deg (90 deg diagonal) | 4x4 or 8x8 | up to 60 Hz | I2C / SPI | same family; Pololu 100 mA typical, 150 mA peak | module size as L5CX/L8CX class (not re-checked) | as above | Pololu carrier #3418 US$19.95 (1), 18.35 (5); "active, preferred", backorder allowed; one Pololu category snapshot showed it out of stock (page, search summary, 2026-12-03). ST SATEL-VL53L7CX US$18.38 at Future Electronics with zero stock (search summary) | https://www.pololu.com/product/3418 ; datasheet in `research-controller.md` |
| VL53L8CH | ST | multizone with raw histogram bins for AI processing | not extracted | 45 x 45 deg (65 deg diagonal) | 32 zones with 36 bins at 15 Hz, or 16 zones with 48 bins at 25 Hz | 15 or 25 Hz | I2C / SPI (not re-checked) | not extracted | not extracted | not extracted | not found | search summary of ST product page; datasheet DS14310 Rev 9, July 2025: https://www.st.com/resource/en/datasheet/vl53l8ch.pdf |
| TMF8828 (TMF8820 3x3, TMF8821 4x4/3x6 are the smaller siblings) | ams OSRAM | distance per zone, direct ToF, 940 nm | 1 cm / 500 cm | up to 63 deg diagonal, adjustable | 8x8 in TMF8828; 8x8 mode runs at most 15 Hz | up to 30 Hz in 3x3 | I2C | 3 V supply; power-down 2 uA, standby 8 uA, ranging 57 mA typical (VCSEL on) | 2.0 x 4.6 x 1.4 mm | works with clear or IR-inked glass; "dynamic cover glass calibration" claimed to compensate dirt on the glass | bare chip EUR 7.22 (1, ex VAT) at Farnell, 5.54 at 100 (search summary); evaluation shield US$84.84 (1) at Digi-Key, 15 in stock; no hobby breakout found. | datasheet DS000693 v5-00, 2022-04-14: https://cdn.sparkfun.com/assets/0/d/8/3/a/TMF8828_datasheet.pdf ; https://www.digikey.co.uk/en/products/detail/ams-osram-usa-inc/TMF8828-EVM-EB-SHIELD/25863853 |
| VL53L9CX (new) | ST | depth, 2D IR image, ambient map, reflectance, confidence | below 5 cm / 8.8 m (8.5 m at 17% grey indoors, 6.0 m at 17% grey in outdoor sun, 54x42 ambient mode) | 55 x 42 deg (71 deg diagonal) | up to 54 x 42 = 2268 zones, binned modes 24x20, 12x10 | up to 100 Hz | MIPI CSI-2 (1 Gbps) default; I3C 12.5 MHz or I2C 1 MHz at a lower frame rate (datasheet) | AVDD 2.8 or 3.3 V (or VBAT 2.8 to 4.8 V), DVDD 1.2 V, IOVDD 1.8 or 1.2 V. Typical power from ST's profile table: 420 mW (54x42, 100 fps, 5 klx), 200 mW (54x42, 30 fps), 80 mW (24x20, 15 fps), 12.5 mW (12x10, 1 fps) | 12.8 x 6.1 x 4.6 mm, reflowable module | cover glass opening at least 62 x 48 deg exclusion zone; on-chip compensation of cover-glass crosstalk and glare claimed | chip price not disclosed. STEVAL-VL53L9 evaluation module US$75, X-NUCLEO-53L9A1 US$100 (CNX Software, 2026-06-22). Digi-Key UK GBP 51.80 with 0 in stock and 12 weeks lead time; element14 AU about US$103 (search summaries, undated). ST community: users could not find the board in stock (search summary) | datasheet DS14879 Rev 9, October 2026: https://www.st.com/resource/en/datasheet/vl53l9cx.pdf ; https://www.cnx-software.com/2026/06/22/st-vl53l9cx-direct-time-of-flight-3d-lidar-supports-5cm-to-9m-range-2-3k-zones-resolution/ |

Notes on the table:
- The L7CX figure "2.5 to 5.5 V board supply" and the 100 mA figure come from Pololu's pages. The datasheet current split for the L5CX/L7CX was not reconciled in `research-controller.md`; Pololu's 100 mA typical / 150 mA peak for the whole carrier is the easier number to design to.
- The datasheet for the L8CX does not state a single supply current in the text I extracted; I did not find one (**not found** for L8CX current from the datasheet). ST says it has reduced power consumption compared with the L5CX (datasheet text, no number). Pololu gives the same 100 mA for L7CX and L8CX carriers.
- VL53L9CX: initial datasheet release February 2025 (search summary of the revision history); the CNX article of 2026-06-22 says mass production starts in early July 2026. It is a module with a camera-style (MIPI) port, not a part for a small microcontroller board. See section 7: the ESP32-S3 has no MIPI CSI port (the XIAO Sense uses a parallel camera connector per `research-controller.md`), so the L9CX would be read over I2C/I3C at a reduced frame rate. How reduced: the datasheet says "decreases depending on the sensor resolution and the interface" and gives no figure in the text I read.
- The L9CX is the only part found that could look at the floor edge and the obstacle shape in one frame at useful resolution, and the first one with a stated "Robotics: SLAM, obstacle avoidance" application list. The L8CX datasheet also lists "cliff" among its robot applications (datasheet text, page 2).

Real-world behaviour (all secondary or datasheet; none measured by me):
- Dark floors: ToF measures time, not brightness, so a black target still returns a distance, only at shorter range. ST publishes worst-case range at 17% grey (L8CX table above) but I found no table at 5% black for the L8CX. The L9CX tables use 17% and 62% grey only. For a black carpet, "not found".
- Sunlight: the L8CX datasheet defines 5 klux daylight as 2 W/m2 at 940 nm and shows a drop from 400 cm to 285 cm (white) and 165 cm (grey) at 5 klux. Indoors under a lid this is the worst case you would plan for. Robot vacuums are used indoors.
- Glass: a window in front of the sensor causes crosstalk; ST and ams both claim on-chip compensation. ST's L8CX datasheet says all its range tests were done without cover glass and with crosstalk margin 0 kcps, so real range behind a window is lower by an amount not stated in the pages I read. TMF8828 gives a "dynamic cover glass calibration" claim. Independent measurements behind a window: **not found**.
- Dust on the window: ams claims the TMF8828 "compensates for dirt on glass"; no measured behaviour found. Dust at the front of a vacuum is certain; the window needs to be wiped or cleaned in service (my reading).

Which fits best ahead of a low robot: the VL53L8CX (current ST part, 45 x 45 deg, 8x8, I2C or SPI, 1.75 mm tall, in stock as a US$25 carrier). The L7CX covers 60 x 60 deg, about 1.3 times wider per side, and costs US$5 less, but Pololu snapshots disagree on its stock. For a 175 mm wide body a wide field matters (the plan already uses that argument). The TMF8828 has the wider claim (63 deg diagonal) and a lower standby current (8 uA vs the ST 45 uA LP idle in `research-controller.md`), but no one-off hobby breakout was found, a 15 Hz ceiling in 8x8 mode, and the datasheet is from 2022. The VL53L9CX is too much interface and power for this build today.

Can one also see the floor edge ahead? Yes by geometry, with stated conditions (my reading): tilt the sensor down so its lower rows hit the floor. For example, a sensor 40 mm above the floor with a 22 deg lower half-angle and no tilt first sees the floor at 40 / tan(22.5 deg) = about 97 mm ahead; tilted down 10 deg it sees the floor from about 40 / tan(32.5 deg) = 63 mm. Each zone is a distance: a floor zone that suddenly reads far, or invalid, is a step down; a zone that reads shorter than the floor distance is an obstacle. A patent search summary says multi-zone SPAD ToF can anticipate a cliff edge before the body is over it, while single-zone ToF and ultrasonic sensors under the body "cannot detect the cliff until a portion of its body is physically over the edge" (US 12,304,085 B2, granted 2025-05-20, https://patentsgazette.uspto.gov/week20/OG/html/1534-3/US12304085-20250520.html; the quoted summary is a search summary, not read in full). Whether it works on this robot depends on the minimum range (2 cm) and on testing over a dark carpet. I found no maker or community test of a VL53L5CX/L8CX used as a cliff sensor on a vacuum. Reading: it can replace the forward-most drop sensor, not the ones beside the wheels, which still need a short-range sensor.

---

## 2. Single-zone and short-range sensors (drop edges, wall following)

| Part | Maker | Measures | Range | FoV | Rate | Interface | Supply and current | Size / window | Price in ones, where, date | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| VL6180X | ST | ToF + ambient light | 0 to 100 mm, dark and strong-light table in datasheet | narrow (not extracted) | not extracted | I2C 0x29 | 2.6 to 3.0 V, 1.7 mA ranging | small LGA; window sizing in datasheet | Pololu carrier #2489 US$19.95, status **"End-of-Life Rationing"**, backorders allowed (page, 2026-12-03). Another search snapshot showed US$18.95 (undated) | https://www.pololu.com/product/2489 ; datasheet figures in `research-controller.md` |
| VL53L4CD | ST | ToF | 0 to 1200 mm (datasheet), 1 to 1300 mm (Adafruit/SparkFun pages) | 18 deg diagonal | up to 100 Hz | I2C | 22 mA ranging average, 24 max; standby 5 uA | 4.4 x 2.4 x 1.0 mm class (not extracted) | Pololu #3692 US$13.95 (1) (page via search, 2026-12-03; a second page showed 12.95); Adafruit #5396 US$14.95; SparkFun SEN-18993 US$22.45 | https://pololu.com/product/3692 ; https://www.adafruit.com/product/5396 ; https://www.sparkfun.com/sparkfun-distance-sensor-1-3-meter-vl53l4cd-qwiic.html |
| VL53L1X | ST | ToF | to 400 cm | 15 to 27 deg | 50 Hz | I2C | 16 mA ranging | see `research-controller.md` | not re-checked | `research-controller.md` |
| TCRT5000 / QRE1113 | Vishay / onsemi | IR reflection, analog | 0.2 to 15 mm useful (TCRT5000) | wide | analog | analog / digital | 10 to 20 mA LED, can be pulsed | through-hole / SMD, need to be within about 15 mm of the floor | cents to US$1 (not seen) | see `research-controller.md` |

What current robots use: the sources found for vacuums say infrared reflective emitter/receiver pairs. Xiaomi's support page: the cliff sensor sends a beam and judges a drop if no echo returns, and "black floor tile material is too light-absorbing" so the robot mistakes it for a cliff (secondary: https://www.mi.com/global/support/article/KA-07748/, undated). Roborock says dark carpets trigger cliff sensors the same way as a drop (secondary: https://support.roborock.com/hc/en-us/articles/360035369912-Why-does-robot-cleanner-refuse-to-clean-the-dark-carpet , undated). TP-Link's FAQ says its cliff sensor cannot detect on black floors (https://tapo.com/us/faq/254 , undated). Wyze users report black rugs read as cliffs (https://forums.wyze.com/t/robot-vac-the-black-rug-blues/176448 , undated). SwitchBot's support page offers marking dark-carpet zones, but warns the cliff sensitivity drops there (https://support.switch-bot.com/hc/en-us/articles/25741722804247, last updated 2024-10-09 per the page).

Most reliable on dark carpet and shiny floors: a distance-measuring sensor (ToF) rather than a brightness-measuring one, because the failure reported for reflective IR is the loss of returned light. I found no controlled test of VL6180X, VL53L4CD or VL53L1X on black carpet; only a student lab note that a VL53L1X read the same on different colours if the surface was flat and matte, with the largest error on beige carpet from unevenness (secondary: https://sean-zhen.github.io/MAE-5190-Sean-Zhen/projects/Lab%203). Shiny floors: a ToF beam hitting a mirror-like floor at a steep angle may reflect away; no source found either way. Test on the real floors.

Supply concern: Pololu lists the VL6180X carrier as end-of-life rationing. I did not find whether ST has declared the chip end-of-life (**not found**; check ST's product page and Digi-Key before committing). The VL53L4CD is the nearest ST part still carried by three shops, at 22 mA ranging against 1.7 mA, so it needs duty-cycling if it replaces the VL6180X. Its dark-surface table was not extracted (`research-controller.md` lists this as not verified).

---

## 3. Small 360 degree laser scanners

| Part | Maker | Size (L x W x H) | Weight | Range | Rate | Interface | Supply, current | Price in ones, where, date | Source |
|---|---|---|---|---|---|---|---|---|---|
| LD06 | LDROBOT | 38.59 x 38.59 x 33.30 mm | 42 g | 0.02 to 12 m (70% target) | 4500 pts/s, 10 Hz scan | UART 230400 | 5 V, 180 mA working, 300 mA start | US$69 at sensorlidar.com (listing also covers LD19/D300/D500, page undated, seen 2026-12-03); other listings US$115.63 (Newegg, China seller) | datasheet (Inno-Maker copy): https://enacrobotique.github.io/doc/datasheets/LDROBOT_LD06_Datasheet.pdf ; https://sensorlidar.com/products/ldrobot-ld06-ld19-d300-of-laser-radar-lidar-scanner-360-scanning-d500-lidar-kit-support-ros1-and-ros2-for-indoor-and-outdoor |
| STL-19P (kit name D500; LD19/D300 is the older generation, discontinued at Waveshare) | LDROBOT | 54.00 x 46.29 x 35.0 mm | 45 g | 0.03 to 12 m (80% target), 0.03 to 8 m (4% black target); +/-10 mm at 0.03 to 0.5 m | 5000 pts/s, 10 Hz (6 to 13), multi-echo glass wall detection | UART 230400 | 5 V, 290 mA working | Waveshare D500 kit US$95.99 (1) (search summary 2026-12-03); Botnroll EUR 98.90; Unmanned Tech Shop GBP 77.90 | datasheet v1.0 2023-09-28: https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0(1).pdf ; https://www.waveshare.com/product/d500-lidar-kit.htm |
| RPLIDAR C1 | Slamtec | 55.6 x 55.6 x 41.3 mm | 110 g | 0.05 to 12 m (70%), 0.05 to 6 m (10%); +/-30 mm | 5 kHz, 10 Hz, 0.72 deg | UART 460800 | voltage and current not listed on the maker's spec page | DFRobot US$69.00, Waveshare US$79.99 (search summary, 2026-12-03) | http://www.slamtec.com/en/c1/spec |
| YDLIDAR T-mini Plus | YDLIDAR | 38.6 x 38.6 x 33.9 mm | not extracted | 0.05 to 12 m | 4000 Hz, 6 to 12 Hz | UART | not extracted | US$85 (backordered) at aifitlab; US$93.54 at RobotShop (search summary, 2026-12-03) | https://www.robotshop.com/products/ydlidar-t-mini-plus-2d-compact-lidar-sensor |
| unnamed YDLIDAR unit at 25.6 x 23.6 x 10.8 mm, EUR 46.80 | YDLIDAR (not confirmed) | 25.6 x 23.6 x 10.8 mm per a French shop blog | 140 g (the weight does not fit the size; treat the entry as doubtful) | not found | | | | EUR 46.80 | https://www.generationrobots.com/blog/?p=7964 (search summary only; model not named, not verified) |

Can any work INSIDE a 20 mm tall body looking out through a slot? None found. Every module above is 33 to 41 mm tall, with the rotating head and optical window above a motor. The LD06 and STL-19P datasheets both say the optical window "needs to be exposed in the structure" and that partial occlusion degrades ranging. The datasheet drawings with the window height were images and not extracted, so the exact scan-plane height is **not found**, but a 33 mm body cannot fit in 20 mm of inside height whatever the plane height. They must stand proud of the lid. This conflicts with "nothing can stand above the lid".

LDROBOT's page says the STL-19P is aimed at floor-mopping robots. Robot vacuums with a lidar turret (a bump on top) are the reason this class exists.

Real-world behaviour: the datasheets claim 30 klux (LD06) and 60 klux (STL-19P) ambient light tolerance; Slamtec claims 40 klux. These are makers' claims. Dust and a black target shorten range per the datasheets above (8 m at 4% vs 12 m at 80% for STL-19P). Glass walls: STL-19P claims multi-echo glass detection only within +/-5 deg of normal.

---

## 4. Line-laser, structured-light, 3D ToF and solid-state alternatives

| Option | What exists at hobby price | Resolution, range | Interface and processing | Price, where, date | Source |
|---|---|---|---|---|---|
| Line laser + camera (structured light), self-built | no ready module found. Built from a red line laser and a camera; a Spanish thesis uses a Raspberry Pi 4B, a red line laser and Pi Camera v2 with OpenCV (Hough, RANSAC, blob analysis) | each image column gives one depth reading from the line's shift | needs a camera with a clear view of the floor line, image processing in OpenCV on a Pi-class processor | parts price not found | https://uvadoc.uva.es/bitstream/handle/10324/54484/TFG-I-2335.pdf?sequence=1 (secondary, undated); a LOGI-Bone write-up explains the column method: https://community.element14.com/technologies/fpga-group/b/blog/posts/obstacle-detection-using-laser-and-image-processing-on-logi-bone |
| Structured light, in products | Roborock S8 MaxV Ultra described as structured light + RGB camera (secondary, robovacguide, undated) | not found | not found | not found | https://robovacguide.com/how-obstacle-avoidance-works/ |
| Sipeed MaixSense A010 (small ToF depth camera) | 100 x 100 depth, 0.2 to 2.5 m, no colour camera | UART / USB module with its own processor | US$25 crowdfunding price 2022; about EUR 30 in a European review; A$68.52 and out of stock at Core Electronics (search summary, 2026-12-03) | https://wiki.sipeed.com/hardware/en/maixsense/maixsense-a010/maixsense-a010.html ; size and power not extracted |
| Sipeed MaixSense A075V | 320 x 240 depth plus RGB, IMU, NPU | | price not found | https://www.hackster.io/news/sipeed-launches-its-metasense-a010-lite-a075v-ros-compatible-depth-sensing-camera-sensors-b1f77dd31cf5 |
| Arducam ToF camera | **not found** in this search | | | |
| VL53L9CX | see section 1 | 54 x 42 depth | needs MIPI or I3C host | US$75 to 100 eval boards | see section 1 |
| Low-cost solid-state lidar modules beyond the above | not found (I did not search Livox, Benewake, etc.) | | | |

My reading: the hobby route to 3D is a multi-zone ToF sensor, not a line laser, because the ToF part gives the same "distance per direction" as a laser line with no camera, no optics alignment, no image code, and at a few tens of dollars. A line laser plus the XIAO's camera might work for a row of floor points but needs a laser (eye safety is the builder's job; no safety rating was checked), a baseline between camera and laser inside a 20 mm tall front wall, and code on the ESP32-S3 that I found no example of.

---

## 5. Floor-looking optical-flow sensors

| Part | Maker | Working height | Max speed | Interface | Supply, current | Package | Surfaces | Price in ones, where, date | Source |
|---|---|---|---|---|---|---|---|---|---|
| PAA5100JE-Q | PixArt | 15 to 35 mm | not stated in text read; 242 fps | 4-wire SPI 2 MHz | VDD 1.8 to 2.1 V, VDDIO 1.8 to 3.6 V, 6 mA typical chip only, plus external LED up to 15 mA | 28-pin LGA with L214-ZSZ lens, 6 x 6 x 3.08 mm | datasheet tests include crimson carpet, grey vinyl, replicated wood at 25 mm (secondary description of the datasheet, search summary); "most suitable for motion and surface detection in robot application" | not retrieved (Pimoroni and The Pi Hut pages rate-limited me on 2026-12-03) | datasheet v1.00, 2018-07-25: https://core-electronics.com.au/attachments/localcontent/PAA5100JE-Q-GDS-R1_156734b7ed7.pdf |
| PAA5160E1-Q (newer) | PixArt | 10 to 27 mm | 2.5 m/s, 20 000 fps, 10 g | 4-wire SPI 4 MHz | typical 16.5 mA | 6 x 6 x 1.35 mm LGA, no lens | datasheet note: tested on aluminium, glossy stainless steel, glossy vinyl flooring, glossy gypsum board, glossy photo paper, green ESD mat, laminated wood | SparkFun SEN-24904 breakout (with an STM32 and 6-axis IMU, Qwiic, about 1 x 1 in) US$84.95, in stock (page, 2026-12-03). SparkFun says the sensor must sit exactly 10 mm from soft foam tiles | datasheet v0.8, 2022-09-15: https://cdn.sparkfun.com/assets/c/6/8/0/5/PAA5160_Datasheet_General.pdf ; https://www.sparkfun.com/products/24904 |
| PMW3901 | PixArt | far field, about 80 mm and up (secondary) | | SPI | | | meant for drones; poor for a floor robot at 15 to 30 mm | Tindie listing, secondary | https://www.tindie.com/products/onehorse/pmw3901-optical-flow-sensor/ |
| PAT9137E1, PAT9156E1 | PixArt | not found | PAT9137 up to 6 m/s (distributor text) | | | | | not found | https://www.epsglobal.com/products/semiconductors/sensing-and-haptics/optical-tracking/paa5160e1-q (search summary only) |

I found no part number named PAT9130 or PAA5101 as a robot-cleaner part in the pages read (a PAA5101EW-M datasheet link was listed in one search; not read).

Do robot vacuums use these to detect wheel slip? Confirmed in part, with the sensor model not found:
- IEEE Spectrum's Roomba 980 review says iRobot added an infrared floor-tracking sensor on the underside that "works like an optical mouse", that it accumulates drift, and that the camera corrects it (secondary, https://spectrum.ieee.org/review-irobot-roomba-980 , undated in the summary I saw). TechRepublic's teardown page also describes a mouse-like floor sensor (search summary; the page returned 403 to me).
- An iRobot patent says on deep carpet the wheels slip and an optical odometry sensor in a recess under the body can estimate translation and heading (US 9,744,670, https://patents.google.com/patent/US9744670), and other patents compare optical-flow motion with wheel-encoder motion and call a slip when the two differ by more than a threshold (US 11,756,231, via search summary).
- iRobot also has carpet-drift patents that compare odometry with visual observations (EP2858794B2, search summary).
- Not confirmed: which chip any current vacuum uses, and how widely this is used. No teardown naming a PixArt part was found.

Surfaces they fail on: sources are thin. A shop blog says avoid "glossy or uniformly coloured surfaces" and wants micro-texture (https://www.aliexpress.com/s/wiki-ssr/article/flow-sensor-module , retailer blog, undated); a PMW3901 user reported about 10% error varying with surface (secondary, Pimoroni forum); a PAA5100JE user found carpet more accurate than hardwood and that about 3 cm above the floor beat the minimum height (secondary, https://forums.pimoroni.com/t/request-new-floor-tracking-sensor-based-on-pmw3901-breakout/14360). The PAA5160 datasheet lists glossy surfaces as tested. A floor robot at 175 mm with a 15 to 35 mm working range needs the window within that range of the floor; the robot's ground clearance was not given to me, so fit is unchecked (my reading).

---

## 6. Other cheap sensors seen in robot vacuums

| Function | Method | Part or source | Notes and numbers | Source, date |
|---|---|---|---|---|
| Carpet / floor type | ultrasonic echo from the floor | patents describe a downward ultrasonic sensor at the front underside: 6 to 10 echo peaks on hard floor, 1 to 2 on carpet; TDK AN-000349 uses two CH101 ultrasonic ToF sensors in pitch-catch for floor type and cliff (longer echo time = cliff) | CH101 part price, size, current not retrieved. Patent notes stairs may be mistaken for carpet | https://invensense.tdk.com/wp-content/uploads/2022/04/AN-000349-Application-User-Guide-for-Floor-Type-Detection-and-Cliff-Detection-for-Robotic-Vacuums-v1.0.pdf (search summary; my fetch of the PDF returned 404), TI SLAA909 (PGA460), undated |
| Carpet / floor type, alternative | wheel motor current, IR reflectance level, IMU | Samsung-style patent reads low IR reflectance as carpet (secondary) | a drive-current method would cost no parts; no source read | search summary |
| Presence by radar | 24 GHz mmWave modules, e.g. HLK-LD2410 | US$8.90 to 12 (Walmart marketplace), US$13.99 to 27.32 (Newegg); street price US$3 to 6 (secondary guide); 5 V supply | built for human presence at metres. Use for carpet detection: **not found**. 60 GHz modules (MR60): not found | search summary, 2026-12-03; https://www.atomic14.com/esp32/sensors/hlk-ld2410/ |
| Bumper | Hall sensor + magnet on the bumper | TI app note SLIA098: Hall bump detection does not need a clean environment like IR; floating bumpers add noise (iRobot-style patent US 11,213,181) | DRV5032 current 0.54 to 5.2 uA, 5 to 80 Hz sampling (`research-controller.md`) | https://ti.com/lit/SLIA098 ; https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11213181 |
| Bumper | snap-action switch | Omron D2F, 10^5 to 10^6 operations (`research-controller.md`) | needs pull-up | `research-controller.md` |
| Bumper | optical (IR pair) | TI says optical sensing is vulnerable to dust | | https://ti.com/lit/SLIA098 |
| Wheel drop / lift | microswitch on a spring-loaded wheel module, or Hall + magnet | TI app note SLIA098, secondary summary | spring relaxes when lifted | same |
| Dust bin present | Hall sensor + magnet on the bin | search summary of a Hall design note | | same |
| Dirt / debris | piezo plate impact sensor | from memory, unverified; no source found | | not found |

---

## 7. Processors for the vision side

| Board | Price in ones, where, date | Size | Power measured (and what it was doing) | Camera interface | Wi-Fi | Detection speed measured | Mapping or localisation software known to run | Source |
|---|---|---|---|---|---|---|---|---|
| ESP32-S3 (XIAO ESP32S3 Sense, the plan) | US$18.90 (Seeed, `research-controller.md`, 2026-12-02) | 21 x 17.8 mm (from memory, unverified) | 110 mA Wi-Fi; about 155 mA average / 366 mA peak webcam at 3.8 V; deep sleep 3 mA (Seeed) | DVP parallel (OV2640/OV3660/OV5640 on a board connector; the datasheet extract in `research-controller.md` shows no MIPI) | Wi-Fi 4 + BLE | YOLO11n: about 26 000 ms at 640x640, about 7 700 ms at 320x320, no NPU (Espressif workshop page, undated). Espressif esp-detection's small "espdet_pico" models at 224x224: about 126 ms on ESP32-S3 (about 8 fps) and about 51 ms on ESP32-P4. Plumerai commercial people detection: 3.3 fps on one core in 166 kB RAM (vendor claim, announcement) | none found | https://developer.espressif.com/workshops/edge-ai-with-esp32-s3/assignment-6/ ; https://github.com/espressif/esp-detection ; https://www.hackster.io/news/plumerai-brings-its-tinyml-people-detection-model-to-espressif-s-low-cost-esp32-s3-22d1dc58cd72 |
| ESP32-P4 (e.g. ESP32-P4-EYE with C6 for Wi-Fi, FireBeetle 2 ESP32-P4) | not found | not found | not found | MIPI CSI (1080p30 and 720p88 on the DFRobot board) | via ESP32-C6 companion chip | workshop page: about 0.55 to 2.5 s per YOLO11n inference, P4 accelerated (per-model table not retrieved); esp-detection 51 ms at 224x224 | none found | https://documentation.espressif.com/esp-dev-kits/en/latest/esp32p4/esp32-p4x-eye/index.html ; https://wiki.dfrobot.com/SKU_DFR1172_FireBeetle_2_Board_ESP32_P4 |
| Luckfox Pico Pro / Max (Rockchip RV1106, 0.5 TOPS NPU) and Pico Mini (RV1103, 64 MB) | US$13.99 Pro, US$15.99 Max (2024 review listing; Waveshare current price not retrieved); camera SC3336 US$8.99 | not retrieved | **not found** | MIPI CSI, up to 5 MP | Pro/Max: Ethernet only; Wi-Fi 6 on the Core1106 module variant | **not found** (the element14 guide gives the workflow, no numbers) | none found | https://www.cnx-software.com/2024/02/29/luckfox-pico-pro-pico-max-rockchip-rv1106-boards-100m-ethernet-5mp-camera/ ; https://community.element14.com/challenges-projects/design-challenges/experimenting-with-extreme-environments/b/blog/posts/extreme-environment-home-assistance-sensors-5-implement-ai-vision-with-luckfox-pico-pro-board |
| Kendryte K230 (CanMV K230, 01Studio) | US$49 to 58 (CNX 2023 AnalogLamb US$49.99; Walmart US$58.43; 01Studio US$87.55) (search summary) | 85 x 56 x 15 mm | **not found**; rated 5 V / 1 A | MIPI CSI | not found | YOLOv5s at least 38 fps INT8 (Kendryte docs) | none found | https://www.kendryte.com/k230_canmv/en/dev/userguide/boards/canmv_k230d.html ; https://www.cnx-software.com/2023/10/24/canmv-k230-ai-development-board-features-kendryte-k230-dual-core-64-bit-risc-v-processor/ |
| Raspberry Pi Zero 2 W | about US$15 (Raspberry Pi page headline), in production to at least January 2030 per the page | 65 x 30 mm (from memory, unverified) | idle about 100 to 130 mA at 5 V, no sleep mode (from `research-controller.md`); no camera-running figure found | CSI-2, 22-pin | Wi-Fi 4 | no Zero 2 W figure; one 2026 comparison estimates about 1 fps for MobileNetV3-small CPU only (labelled an estimate by its author); Tom's Hardware about 1.75 fps peak on an ML test | slam_toolbox and Cartographer with an RPLIDAR A1 are reported on a Raspberry Pi (model usually Pi 4; no Zero 2 W report found) | https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/ ; https://specpicks.com/reviews/raspberry-pi-4-8gb-vs-zero-2w-ai-camera-2026 ; https://medium.com/robotics-weekends/2d-mapping-using-google-cartographer-and-rplidar-with-raspberry-pi-a94ce11e44c5 |
| Sipeed MaixCAM / MaixCAM-Pro (SG2002, 1 TOPS) | MaixCAM Lite US$27.90, kit US$39.00 (LinuxGizmos 2024, both out of stock then); Newegg US$97.99 | not retrieved | **not found** | MIPI CSI, up to 5 MP | Wi-Fi 6 (Pro) | **not found** | none found | https://linuxgizmos.com/risc-v-based-maixcam-with-1tops-npu-performance-and-5mp-camera-support/ |
| Sipeed MaixCAM2 (Axera AX630, 3.2 TOPS INT8) | US$69 (Hackster, one article) | not retrieved | about 2.5 W running a Qwen3-VL-2B model, excluding the sensor (Sipeed wiki) | MIPI CSI, 4K | yes | YOLO11n 640x640 up to 113 fps (Sipeed wiki claim) | none found | https://wiki.sipeed.com/hardware/en/maixcam/maixcam2.html ; https://www.hackster.io/news/sipeed-s-69-ai-camera-packs-a-serious-punch-a27b0146e9da |
| OpenMV AE3 | US$120 (official store listing) | not retrieved | under 60 mA at 5 V full power per the maker; a review measured 0.25 to 0.3 W during YOLO, 0.12 W idle, 80 uA deep sleep at 3.3 V | camera built in (global shutter module) | not found | YOLO about 20 fps (store text; the product page claims 30); a review measured a hand-landmark demo at 17 fps | none found | https://hackster.io/news/introducing-the-openmv-ae3-and-n6-cameras-e9ce2ee4ab1e ; https://www.derekmolloy.ie/the-openmv-ae3-a-time-of-flight-doorman-for-the-npu/ |
| OpenMV N6 | not found | not retrieved | maker: under 0.75 W while running YOLO (claim) | 1 MP global shutter | not found | maker: YOLOv8/YOLO11 about 30 fps; review measured the hand-landmark demo at 22 fps | none found | https://derekmolloy.ie/the-openmv-n6-a-micropython-camera-with-a-real-npu/ |

What an ESP32-S3 can and cannot do with a camera (sourced facts first, then reading):
- Facts: it takes frames from an OV2640 / OV3660 class sensor and streams JPEG over Wi-Fi at about 155 mA average (Seeed); it runs very small int8 networks, for example a 250 kB person-detection model (esp-tflite-micro example, no S3 frame rate on the page) and Espressif's pico detectors at about 8 fps at 224x224; a full YOLO11n takes seconds per frame without an NPU.
- Not found: any visual odometry or SLAM that runs on an ESP32-S3. A search summary said that mainstream visual-inertial SLAM needs "watts to tens of watts" and gave no S3 result (secondary, https://arxiv.org/html/2602.03294v1).
- My reading: use it as a streaming camera plus a small single-purpose classifier (floor type, "something is on the floor"), not as a mapper. Mapping on this robot should come from wheel encoders plus gyro plus the ToF zones, running on the supervisor or a phone/server. Everything that moves the robot should not wait on the camera's frame rate.

Mapping software known to run: with a 2D lidar, Cartographer and slam_toolbox on Pi-class boards (secondary tutorials, mostly Pi 4). With a camera only, ORB-SLAM2 needs a host far above an S3 (the project found says it takes a video stream and lacks automatic support for the Pi camera, https://core.ac.uk/download/211568725.pdf). I found nothing for RV1106, K230, MaixCAM or OpenMV.

---

## 8. My reading: three sensor sets

Everything in this section is my reading, built from the sourced figures above. Totals are carrier-board prices from section 1 and 2, so bare-chip builds would be cheaper; items not priced are marked.

### Set A: no camera at all

| Part | Qty | Price (one) | Current when ranging |
|---|---|---|---|
| VL53L8CX, forward, 8x8, tilted slightly down | 1 | US$24.95 (Pololu) | 100 mA (Pololu), duty-cycled |
| VL53L4CD, drop sensors (VL6180X is on end-of-life rationing at Pololu) | 3 | US$13.95 each (Pololu) | 22 mA each while ranging |
| LSM6DSV gyro/accelerometer | 1 | not priced | 0.65 mA |
| Wheel encoders | 2 | Pololu #3081 US$9.95 (1) per pair (`research-controller.md`) | not published |
| Hall bumper sensors (DRV5032) + magnets | 2 | not priced | 1 to 5 uA |
| Sum of priced parts | | about US$77 (24.95 + 3 x 13.95 + 9.95) | about 170 mA peak with everything ranging at once (estimate); average far lower with duty cycling |

Windows: front wall one window at least as wide as the ST exclusion zone for a 45 x 45 deg sensor (datasheet gives it as a figure; width not extracted); three floor windows (already present). No vision processor, no Wi-Fi unless the always-on microcontroller has it (not covered here).
Lets the robot: avoid obstacles seen at 2 cm to about 2 m in the dark and indoors, see a coarse shape, stop at drops, follow walls, dead-reckon with wheels + gyro, bump-detect.
Does not: recognise objects, stream video, show the owner a view, detect wheel slip on carpet (no flow sensor), see below the sensor's plane.

### Set B: the present plan

Set A parts, with the 3 VL6180X in place of the 3 VL53L4CD and the VL53L7CX in place of the L8CX (as in `ELECTRONICS.md`), plus the XIAO ESP32S3 Sense (US$18.90).
Price of sensors only: about US$20 (L7CX Pololu) + 3 x 19.95 (VL6180X Pololu, end-of-life rationing) + 18.90 + 9.95 = about US$109; the VL53L8CX substitution makes it about US$114.
Power: about 95 to 100 mA ranging for the forward sensor, 1.7 mA x 3 for the drop sensors, 0.65 mA gyro, and the camera board at about 155 mA average streaming (Seeed), supply switched off when not needed.
Windows: front wall: one for the ToF sensor and one for the camera; floor: the three existing.
Lets the robot: everything in A, plus streaming video and simple on-board classification at several frames per second at small image sizes (section 7).
Does not: general object detection on the robot, mapping from the camera, wheel-slip detection.
Risk found here: the VL6180X carrier is on end-of-life rationing at Pololu (2026-12-03); the chip's own status is not found.

### Set C: more capable

Set A with: a second VL53L8CX angled to look at the floor ahead of the brush (reading: replaces the forward-most drop sensor and gives a floor profile); keep two VL53L4CD beside the wheels as the safety drop sensors, read only by the supervisor; one PAA5100JE-Q or PAA5160E1-Q floor-tracking sensor in a floor window (15 to 35 mm or 10 to 27 mm above the floor); plus the XIAO ESP32S3 Sense.
Priced: 2 x 24.95 + 2 x 13.95 + 18.90 + 9.95 + flow sensor (SparkFun PAA5160 board US$84.95; PAA5100JE board price not retrieved) = about US$191 with the SparkFun board.
Power: adds about 100 mA for the second ToF sensor while ranging and 6 mA (PAA5100JE chip only, plus up to 15 mA for its LED) or 16.5 mA (PAA5160) for the flow sensor.
Windows: front wall: forward ToF window, floor-edge ToF window (lower in the wall), camera window; floor: one more window for the flow sensor, which must be within its working height of the floor.
Lets the robot: everything in B, plus floor-edge anticipation ahead of the brush roll, and slip detection on carpet by comparing flow with encoders.
Does not: build a room map by itself (no 360 lidar can fit in 20 mm of height), tell what object it saw beyond a small classifier, and a flow sensor will not be tested on this robot's real floors until bench-tested.

Not recommended for this body: any 360 degree lidar (33 to 41 mm tall, window must be exposed, section 3), and the VL53L9CX for now (module with a MIPI/I3C interface, 80 to 420 mW, US$75 to 100 evaluation boards with no stock at Digi-Key, no one-off chip, section 1).

---

## What changes the present plan

1. **VL53L8CX is the current ST part and should be compared with the VL53L7CX.** Same price class, datasheet Rev 12 (July 2025), 45 x 45 deg rather than 60 x 60 deg, with better range under 5 klux. Decide on field width versus ambient-light range; neither was tested behind a window.
2. **VL6180X supply risk.** Pololu's carrier is on "End-of-Life Rationing" (2026-12-03). Find out if ST has marked the chip end-of-life. VL53L4CD (22 mA ranging) is the fallback, and its dark-target table is still not read.
3. **A 360 degree lidar cannot be added in 20 mm.** All modules found are 33 to 41 mm tall and need an exposed window.
4. **VL53L9CX (54 x 42 zones) now exists** but is built for MIPI hosts and 80 to 420 mW, in evaluation form only. Keep the bay and the pin budget able to take an I2C/I3C ToF sensor later.
5. **The ESP32-S3 should not be planned as a detector.** Measured by Espressif: YOLO11n takes 7.7 to 26 seconds per frame on the S3; tiny purpose-built detectors reach about 8 fps at 224x224. The camera is a streaming and tiny-classifier part.
6. **Wheel slip: optical floor tracking is real in vacuums** (patents; one review of the Roomba 980), but I could not name the chip any vacuum uses. If slip on carpet matters, add a PAA5100JE-Q or PAA5160E1-Q window; the plan has no floor-tracking part now.
7. **Dark-carpet false drops are a documented failure of reflective IR drop sensors** in four makers' support pages. The plan's choice of a ToF drop sensor over reflective IR is consistent with that, but no maker test of any ST ToF sensor on black carpet was found; bench-test.

## Could not find

- VL53L8CX supply current in the datasheet text; VL53L8CH range, current and price; VL53L5CX price.
- Any measured ToF range behind a cover window, with dust or on black carpet, for any of the parts.
- A maker or community test of an 8x8 ToF sensor used as a cliff sensor on a vacuum.
- Which optical-flow chip any robot vacuum uses; PAA5100JE and PMW3901 board prices (shop pages rate-limited me); PAT9130 and PAA5101 as vacuum parts.
- Power in mA and measured detection speed for Luckfox RV1106/RV1103, K230, MaixCAM (original), ESP32-P4, OpenMV N6 price; any mapping software tested on them.
- Arducam ToF camera; any low-cost solid-state lidar beyond ST, ams and Sipeed; the scan-plane height inside the LD06 and STL-19P housings.
- A hobby breakout for TMF8828.
- A source for piezo dirt sensing, and for mmWave carpet detection.
- Size, supply voltage and price of TDK CH101 ultrasonic sensors; the TDK application note PDF itself (404).

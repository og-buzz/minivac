# Sensing in current robot vacuums (2024 to late 2026)

Written 2026-12-03 from web sources. Every claim has a URL and, where the page showed one, a date.
"Maker" means a manufacturer page or maker-written explainer. "Test" means an independent site that
publishes a method. "Review" means a reviewer's text without a published scoring method.
"Patent" means a patent filing. Where I could not find something, it says "not found".
Anything labelled "from memory, unverified" was not checked this session.

How to read dates: the Vacuum Wars pages all carry a "last updated" date in 2026 and a price
timestamp of 2026-12-03, so the score may have been revised after the stated date. The Roborock
page below says "last updated October 8, 2026" but covers a CES 2025 announcement.

Limits of this research: the fetch tool returned only navigation text for several key pages
(RTINGS test and review pages, Dreame explainers, Tapo page, Roborock sub-pages). RTINGS obstacle
numbers are behind a membership. Details below are therefore thinner for RTINGS than for Vacuum Wars.

---

## 1. Position and mapping

### 1.1 Spinning laser turret, triangulation (classic LDS)

- How it works: a laser and a lens-and-sensor board spin on top of the robot; distance is worked
  out from where the returning spot lands on a small detector set a little apart from the laser.
  Source (maker explainer, undated): https://www.dreametech.com/blogs/blog/lidar-navigation-robot-vacuum
  (search summary of the page; the page body did not load in full).
- Teardown evidence: the whole module spins with its own electronics and a separate MCU inside the
  rotating part (Xiaomi example, slideshare teardown, undated: https://www.slideshare.net/PaulTerrasi1/hacking-a-xiami-mi-vacuum-robot).
  Neato D7 teardown: power crosses to the spinning part by inductive coupling, data by optical link
  (EE World, undated: https://www.eeworldonline.com/teardown-d7-robot-vacuum-from-neato-robotics-faq/).
- Height: a turret adds "roughly 3.9 in (10 cm)" on standard models (Dreame maker blog, undated,
  via search summary: https://www.dreametech.com/blogs/blog/lidar-vs-vslam-navigation). TP-Link's
  table gives body height 9 to 10 cm for "traditional LiDAR" (maker, undated:
  https://www.tp-link.com/us/technology/magslim-lidar-navigation/).
- TP-Link table (maker claim): sampling 2,300 to 3,000 Hz, range 0.16 to 8 m, ambient-light
  tolerance 30,000 lux, lifespan 2,000 h. Same page, same caveat.
- Good at: mapping accuracy, working in the dark, speed of mapping. Bad at: height, moving part
  that wears, glass and black surfaces. A Dreame page says laser sensing struggles with transparent
  and black surfaces (maker, search summary). A third-party guide claims the opposite (lidar
  unaffected by glass) (https://householdrobot-net.pages.dev/guides/lidar-vs-camera-navigation,
  undated, low-quality source). The sources disagree; I did not find an independent test of glass or mirrors.
- Which current models still use a fixed turret: Dyson Spot+Scrub Ai (dual-laser lidar plus HD camera;
  4.3 in tall per Tom's Guide, via search summary,
  https://www.tomsguide.com/home/smart-home/dyson-spot-scrub-ai-robot-vacuum-review). Shark
  PowerDetect UV Reveal is 4.1 in (104 mm); its navigation type is not stated on the page
  (Test, updated 2026-09-15: https://vacuumwars.com/shark-powerdetect-uv-reveal-review/).
  Vacuum Wars' average height is 3.7 in per the Matic page (below) and 3.8 in (97 mm) per the Shark page; the two pages disagree.

### 1.2 Spinning laser turret, direct time-of-flight (dToF)

- How it works: each laser pulse is timed on its round trip, not triangulated (Dreame maker
  explainer, via search summary: https://www.dreametech.com/blogs/blog/lidar-navigation-robot-vacuum).
  Makers claim faster mapping and smoother navigation. I found no independent comparison of dToF
  against triangulation.
- Models: Dreame's liftable-lidar robots use dToF (same source); Xiaomi Mijia M40 S has a
  retracting dToF radar, 88 mm with it lowered (Review, published 2025-05-12, updated 2026-02-18:
  https://www.notebookcheck.net/Xiaomi-reveals-new-powerful-robot-vacuum-with-slim-body.1014540.0.html).
- Ecovacs T90 MAX Plus OMNI is listed with "TrueDetect 3D and dToF LiDAR" on the maker page
  (https://www.ecovacs.com/us/shop/deebot-robotic-vacuum-cleaner/deebot-t90-max-plus-omni,
  from a search summary; undated).

### 1.3 Retractable or lowered turret

- Roborock Saros 10 "RetractSense": 7.98 cm with lidar retracted (Maker news via Vacuum Wars, page
  last updated 2026-10-08, CES 2025 announcement:
  https://vacuumwars.com/roborock-expands-the-saros-series-with-saros-10-and-10r-at-ces-2025/).
- Dreame X60 Max Ultra Complete: 79.5 mm (3.13 in) with turret retracted; reviewers say "retracting
  LiDAR systems don't always perform as efficiently as fixed turret designs"; navigation efficiency
  0.64 m^2/min against a 0.71 average, 22/24 on obstacles (Test, last updated 2026-08-28:
  https://vacuumwars.com/dreame-x60-max-ultra-complete-review/). Dreame says 7.95 cm minimum
  entry height with VersaLift on (maker, via search summary:
  https://www.dreametech.com/blogs/innovation/dreame-versalift-explained; page body did not load).
- Dreame X40 Pro Ultra: highest point 88 mm (Notebookcheck news, via search summary, undated:
  https://www.notebookcheck.net/Dreame-unveils-X40-Pro-Ultra-powerful-robot-vacuum-and-mop-with-unusual-feature.830218.0.html).
- Dreame L60 Pro Ultra: "liftable LiDAR", 3.5 in (8.9 cm) (maker, via search summary; page not opened).
- Roborock P20 Ultra "retracting LDS" teaser: https://www.notebookcheck.net/Roborock-teases-new-P20-Ultra-robot-vacuum-with-retracting-LDS.973071.0.html
  (date not read).
- Mechanical cost: a lift mechanism with a moving window; sealing and dust tolerance not covered by any source I found.

### 1.4 Solid-state or "embedded" lidar, no turret

- TP-Link Tapo MagSlim: a "mini-dToF" sensor set into the front of the body, no moving part.
  Maker claims: range 0.03 to 8 m, 4,500 Hz, millimetre accuracy, 60,000 lux, 10,000 h, IEC
  60825 Class 1, body height 8 cm or less (graphic: 7.8 cm against 10 cm), "reduces the vacuum's height by 2 cm".
  Models named on the Tapo page: RV50 Omni and RV50 Pro Omni (page does not say which uses it).
  Source (maker, undated): https://www.tp-link.com/us/technology/magslim-lidar-navigation/ and
  https://www.tapo.com/en/technology/magslim-lidar-navigation. No independent test found.
- Ecovacs Deebot T90 Pro Omni: "embedded LiDAR", 94 mm (Test, updated 2026-11-30,
  https://vacuumwars.com/ecovacs-deebot-t90-pro-omni-review/) or 95 mm (Review, published
  2026-03-14, modified 2026-10-05, https://www.notebookcheck.net/Mid-range-robot-vacuum-puts-flagships-to-shame-Ecovacs-Deebot-T90-Pro-Omni-review.1249595.0.html).
  Notebookcheck says it has "Mini-ToF" in the front and no laser tower; "the 360-degree view of a
  classic laser tower is missing", so it sometimes turns on the spot to orient itself. Vacuum Wars
  navigation efficiency 0.75 against 0.71 average, "slightly inconsistent".
- Roborock Saros 10R, "StarSight 2.0": front and rear 3D ToF, "dual-transmitter", no top lidar,
  7.98 cm fixed (maker claim via Vacuum Wars, as 1.3). Notebookcheck (Review, 2025-03-04, "update 2026-10-05"
  also shown: https://www.notebookcheck.net/Roborock-Saros-10R-review-The-StarSight-vacuum-robot-is-super-flat-and-really-good.972254.0.html):
  scans with "3D time-of-flight instead of 2D detection", "only looks in two directions" so it
  sometimes rotates to reorient, adds "only a few minutes". Cybershack says lidar is more accurate
  for mapping, StarSight more precise close up, and the 10R "spun around a lot"
  (Review, via search summary: https://cybershack.com.au/cleaning/roborock-saros-10r-new-gen-5-mapping-and-obstacle-avoidance-tech-review).
  Notebookcheck's datasheet line says 7.98 mm; the text says 7.98 cm; I treat mm as a typo.
- ST VL53L9CX is described by ST as an all-in-one 3D dToF lidar module aimed at SLAM and robots
  (maker, undated: https://www.st.com/vl53l9cx). Whether any vacuum uses it: not found.

### 1.5 3D time-of-flight depth cameras used for mapping

- Eufy Omni S2 "3D MatrixEye 2.0": 3D ToF sensors plus one front camera and an automatic LED light.
  The Vacuum Wars page does not say it has a lidar and does not give height (Test, last updated
  2026-08-28: https://vacuumwars.com/eufy-s2-review/). Navigation efficiency 0.64 m^2/min against
  0.71 average. How it builds its map: not found on the pages I read.
- Roborock Saros 10R uses the same class of sensing (1.4).
- Dreame L60 Ultra lists "3D ToF Vision" (product label seen on Dreame's site; not opened).

### 1.6 Camera-only visual mapping

- Matic: five RGB-IR cameras, "replaces LiDAR"; 7.8 in (about 198 mm) tall, "the tallest robot vacuum
  Vacuum Wars has tested" (average 3.7 in); 14/24 obstacles against a 17 average; mapping took 227
  minutes where average robots take about an hour; 0.52 m^2/min against 0.75 (Test, last updated
  2026-09-16: https://vacuumwars.com/matic-robot-vacuum-review/). Dark and glass: not addressed.
- iRobot Roomba Combo 10 Max: no lidar, camera for obstacles; reviewers say it "seems to run into
  everything" (Review, via search summary: https://androidauthority.com/irobot-roomba-combo-10-max-review-3501726). Not verified in detail.
- Weakness: TP-Link states cameras (VSLAM) do not work in the dark (maker, as 1.4). Research:
  visual SLAM degrades in low light (Twilight SLAM paper 2023, https://arxiv.org/pdf/2304.11310).
  An older iRobot story: Roomba 980 camera alone was not enough, an IR floor-tracking sensor was
  added (IEEE Spectrum, about 2015, https://spectrum.ieee.org/irobot-brings-visual-mapping-and-navigation-to-the-roomba-980).
- Cost: camera-only is described as medium size, 10,000 h life, 8 to 10 cm body in TP-Link's table (claim).

### 1.7 Gyro and odometry only (cheap robots)

- TP-Link's table: gyroscope navigation has no map accuracy beyond two stars, no multi-floor maps,
  no no-go zones, no room selection, works in the dark, body 8 cm or less (maker claim, as 1.4).
- Dead reckoning from wheel rotation plus IMU, plus a ToF obstacle sensor (The Robot Report,
  2022-09-14, an old overview: https://www.therobotreport.com/sensor-breakdown-how-robot-vacuums-navigate-and-clean/).
  It says a lifted robot loses its position with VSLAM or lidar too.
- Specific current cheap models using only gyro: not found.

---

## 2. Small-obstacle avoidance

### 2.1 Test sources and what they say about their method

| Source | Kind | Method as published |
|---|---|---|
| Vacuum Wars | Test | Individual rounds plus a "torture test" worth 24 points combined; cords, shoes, fabric, toys, simulated pet waste; different lighting. Object sizes and counts not on the pages I read. Another page quotes "the smallest 0.8 cm obstacle" being missed by one robot (search summary, https://vacuumwars.com/best-robot-vacuums/, unverified). Page: https://vacuumwars.com/best-robot-vacuums-with-obstacle-avoidance, last updated 2026-11-25. |
| RTINGS | Test | Three runs, score from the worst run (search summary of RTINGS pages: https://www.rtings.com/robot-vacuum/learn/how-we-test and https://www.rtings.com/robot-vacuum/tests/changelogs/1-0). Metrics include "Always Avoided Pet Waste" and carpet intervention rate. Numbers are behind a membership. |
| Notebookcheck | Review with own objects | Small LEGO-type brick, socks, cables, shoelace (as quoted below). |

The repository already has a note, `vacuumwars-scoring.md` in this folder. It was not read for this
research, so it has not been compared with the above.

### 2.2 Vacuum Wars 24-point scores found (all Test, 2026)

| Model | Score | Sensor set as published | Height | Page, date |
|---|---|---|---|---|
| Eufy Omni S2 | 24/24 | 3D ToF sensors, one camera, LED light ("3D MatrixEye 2.0"); maker claims 1 cm detection | not stated | https://vacuumwars.com/eufy-s2-review/ updated 2026-08-28 |
| MOVA V70 Ultra Complete | 24/24 per one search summary; 23/24 per Vacuum Wars ranking page | camera plus LED, "300+ objects" (reviews) | not found | search summary; https://vacuumwars.com/best-robot-vacuums-with-obstacle-avoidance 2026-11-25. Sources disagree. |
| Narwal Freo 20 | 23/24 | dual cameras, LED, structured light ("NarMind Pro"); Android Authority adds hidden dToF lidar | not stated | https://vacuumwars.com/narwal-freo-20-review/ (date not shown) |
| Ecovacs Deebot T90 Pro Omni | 23/24 (missed one) | one AI camera, 3D structured light, LED, 3D edge sensors, embedded lidar | 94 mm | https://vacuumwars.com/ecovacs-deebot-t90-pro-omni-review/ 2026-11-30 |
| Dreame X60 Max Ultra Complete | 22/24 | binocular AI cameras, projector-style "Proactive Illumination", retractable lidar; maker claim: objects as small as 1 cm, 0.1 s reaction | 79.5 mm retracted | https://vacuumwars.com/dreame-x60-max-ultra-complete-review/ 2026-08-28 |
| Roborock Qrevo Edge 3 Pro | 21/24 | not found | not found | search summary only |
| Roborock Qrevo CurvX | 20/24 (as comparison figure) | line lasers plus camera (from memory, unverified) | not found | comparison in the X60 page |
| Shark PowerDetect UV Reveal | 20/24 | RGB camera, 3D sensors, NeuroNav AI | 104 mm | https://vacuumwars.com/shark-powerdetect-uv-reveal-review/ 2026-09-15 |
| Matic | 14/24 | five RGB-IR cameras only | about 198 mm | https://vacuumwars.com/matic-robot-vacuum-review/ 2026-09-16 |

Category averages quoted on the pages differ: 15.7, 16, about 16 and 17 out of 24. These are probably
taken on different dates.

Roborock Saros 10R and 10 (current Roborock flagships with the new sensors): I did not find a
Vacuum Wars 24-point score. RTINGS says the Eufy Omni S2 avoids obstacles "more reliably than the
Saros 20", and the Saros 10R's obstacle avoidance is "a step back" from the Saros 20
(Test, via search summaries, numbers not shown). RTINGS also says neither Saros 20 nor Qrevo Curv 2 Flow reliably avoids pet waste and that both are inconsistent on carpet.

### 2.3 Approaches

| Approach | How it works | Current models | Smallest object claimed (claim) | Independent result |
|---|---|---|---|---|
| Single line laser, forward | One laser line projected on the floor, a camera sees where the line bends | older and mid-range models (from memory, unverified) | not found | not found as a stand-alone approach |
| Crossed or vertical line lasers / structured light with IR camera | Projected pattern, depth from pattern shift | Narwal Freo 20, Ecovacs T90 Pro Omni, Roborock Saros 10 "VertiBeam" (vertical structured light) | Narwal: 1 cm and cleans within 5 mm (maker, 2025-07-21: https://us.narwal.com/blogs/robot-vacuum/obstacle-avoidance-sensors) | Narwal Freo 20 23/24; T90 Pro Omni 23/24; Notebookcheck T90: saw a 3x3 cm brick on the floor but not at half height, shoelace not touched; Notebookcheck Saros 10R: saw a 3x1 cm brick, socks, cables, a flat shoelace "defeated it" |
| 3D time-of-flight depth | Array of pulses gives a depth image | Eufy Omni S2, Roborock Saros 10R | Eufy: 1 cm (maker spec page via search summary); a Eufy blog says 2.5 cm; sources disagree | Omni S2 24/24 |
| RGB camera with object recognition | Neural net labels objects; no depth | Matic (camera only), Shark (camera plus 3D sensor) | none found | Matic 14/24 |
| Stereo cameras | Two RGB cameras give depth | Dreame X60 series (binocular), Narwal dual RGB | Dreame: 1 cm | Dreame X60 Max 22/24 |
| Combinations | Camera plus structured light or ToF plus LED | almost all top scorers | | the top five all use a camera plus an active depth source plus a light |

Pattern in the data: every robot with 23 or more out of 24 combines a camera with an active
depth source (ToF or structured light) and an LED. Camera-only is the worst in this list. This is my
reading of a small sample, not a published conclusion.

Obstacle crossing is a separate matter: AdaptiLift, retractable legs and so on come from the
chassis, not the sensors (https://vacuumwars.com/roborock-expands-the-saros-series-with-saros-10-and-10r-at-ces-2025/).

---

## 3. Basic sensors

Sources here are weak: patents and one 2022 overview. I found no current maker page listing them all.

| Sensor | What it is | Universal? | Source |
|---|---|---|---|
| Cliff sensors | Downward IR emitter and receiver pairs; weak or missing reflection means a drop | Yes (patents; every robot; from memory for "every") | https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9320398 (Patent). Eufy blog says shiny surfaces scatter the beam and dust causes misreads: https://www.eufy.com/blogs/robovac/do-robot-vacuums-fall-down-stairs |
| Wheel-drop switch | Spring-loaded wheel; switch or IR sees the wheel drop; patent says physical contact is more reliable than optical because paper on a drop fools ultrasonic or IR | Common | https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10568483 (Patent) |
| Bumper | Mechanical switch | Yes (Tom's Guide notes the X60 has one, search summary) | |
| Wall-following sensor | Side IR range sensor; Ecovacs "TruEdge 3D" and Dreame "edge sensors" are the current versions | Common; newer models use a 3D or line-laser version | https://www.notebookcheck.net/Mid-range-robot-vacuum-puts-flagships-to-shame-Ecovacs-Deebot-T90-Pro-Omni-review.1249595.0.html; Eufy S2 Pro "edge detection upgraded from one line-laser module to two" (maker, via search summary, https://www.anker.com/ca/products/t210t1111) |
| Wheel encoders | Wheel rotation; combined with IMU for dead reckoning; motor controllers precise enough to separate a 90 degree from an 88 degree turn | Yes | https://www.therobotreport.com/sensor-breakdown-how-robot-vacuums-navigate-and-clean/ (2022-09-14) |
| Gyro / IMU | Heading; "essential" for efficient cleaning and resuming | Yes | same page |
| Optical-flow floor sensor | Mouse-style sensor looking at the floor; unaffected by wheel slip but sensitive to height change, and plush carpet lowers the robot toward the floor | Extra; used in some (iRobot patents); current models: not found | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4481980/ (paper, 2015); https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9744670 (Patent); example chip PixArt PAA5160E1 on a SparkFun board, https://github.com/sparkfun/SparkFun_Optical_Tracking_Odometry_Sensor |
| Carpet detection | Ultrasonic or short-range ToF (Robot Report, 2022); also inferred from gyro versus odometry heading error (patent: https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11918175); motor current (from memory, unverified) | Common on mopping models (MOVA V70 lifts pads, geardiary review via search summary) | |
| Carpet drift | Compensation via gyro and wheel disagreement | Extra | https://patents.google.com/patent/EP2858794B2 (Patent) |
| Dirt detection | Acoustic or optical (from memory, unverified); Robot Report mentions dustbin pressure sensing | Extra; not found in current sources | |
| Pressure sensors | Dustbin fullness from airflow | Extra | Robot Report |

Wheel slip: wheel encoders alone do not see it; the sources point to gyro, optical-flow floor
sensor, or lidar scan matching. A current-model source saying which robot does which: not found.

---

## 4. What changed in 2024 to 2026

- Lower robots, each with what replaced the turret:

| Model | Year first shown | Height | What replaced or hides the turret | Source |
|---|---|---|---|---|
| Roborock Saros 10R | CES 2025 | 7.98 cm fixed | front and rear 3D ToF (StarSight 2.0) and VertiBeam vertical structured light; no lidar | Vacuum Wars, updated 2026-10-08 |
| Roborock Saros 10 | CES 2025 | 7.98 cm, lidar retracted | retractable lidar | same |
| Dreame X60 Max Ultra Complete | 2025/2026 (date not found) | 79.5 mm retracted | liftable lidar | Vacuum Wars, 2026-08-28 |
| Dreame X40 Pro Ultra | 2024 | 88 mm | turret sinks into body | Notebookcheck (date not read) |
| Xiaomi Mijia M40 S | 2025-05 | 88 mm | retracting dToF radar | Notebookcheck, 2025-05-12 |
| Ecovacs Deebot T90 Pro Omni | 2026 | 94 to 95 mm | embedded lidar plus mini-ToF, no turret | Vacuum Wars 2026-11-30; Notebookcheck 2026-03-14 |
| TP-Link Tapo RV50 series | about 2025/2026 (date not found) | 8 cm or less | MagSlim solid-state mini-dToF | Maker pages |
| Eufy Omni S2 | 2026 | not found | 3D ToF plus camera | Vacuum Wars |

- New sensor types: solid-state mini-dToF in the body front (MagSlim, Ecovacs mini-ToF); dual-transmitter 3D ToF
  replacing the lidar (Roborock); vertical structured light (VertiBeam); LED or projector light for
  dark-room and clear-liquid detection (Dreame "Proactive Illumination"); on-device recognition
  claims of 108 to 360+ object types (Roborock 108, Eufy S2 Pro 360+, MOVA 300+, Dreame 280).
- Where tests say new approaches are worse or better than a turret:
  - Worse in mapping consistency: Cybershack and Notebookcheck say the front-looking designs turn on the spot to find their bearing (Saros 10R, T90).
  - Worse in efficiency: Dreame X60 Max 0.64 m^2/min, Eufy S2 0.64, against 0.71 average; but the older turret-based Shark PowerDetect is 0.72 and the T90 (embedded lidar) 0.75.
    Efficiency numbers depend on the robot's path planner as much as on the sensor.
  - Better in obstacle avoidance: the top Vacuum Wars scores are lidar-less or low-profile robots (Omni S2 24/24, T90 23/24); the one tall camera-only robot scores worst.
  - RTINGS: the Saros 10R has "a much better obstacle avoidance system" than the turret Qrevo Curv (search summary,
    https://www.rtings.com/robot-vacuum/tools/compare/roborock-qrevo-curv-roborock-saros-10r/74367/88296), though the Saros 20 is better still.
  - Retractable turrets: "don't always perform as efficiently as fixed turret designs" (Vacuum Wars, X60 Max).
  - Low power: reviews note short runtime for the Saros 10R (85 m^2 per charge, 14% left) and higher energy use than the Saros 10 (Notebookcheck).
- Scale of the field: Vacuum Wars says it has tested 205+ robots (https://vacuumwars.com/robot-vacuum-reviews, search summary).

---

## 5. Teardowns and part identities

Published identities are scarce. What I found:

- Neato XV-11: triangulation lidar with a serial port (SparkFun/Make teardown, 2010, https://makezine.com/2010/11/22/neato-robotics-xv-11-tear-down). Old.
- Neato D7: custom AM335x Sitara processor with secure boot (EE World, https://www.eeworldonline.com/teardown-d7-robot-vacuum-from-neato-robotics-faq/). Old design.
- Xiaomi/Roborock LDS: lidar MCU "Piccolo" on the spinning board, photodiode on a relay board (slideshare, undated). Replacement guides for Roborock Q Revo, S5, S7 laser sensors exist on iFixit but give no chip names in the search result (https://www.ifixit.com/Guide/Roborock+Q+Revo:+Laser+Distance+Sensor+Replacement/177534).
- Allwinner MR133 (2019): quad Cortex-A7 SoC marketed for robot sweepers (CNX Software, 2019-03-22, https://www.cnx-software.com/2019/03/22/allwinner-mr133-processor-robot-vacuums/). Announcement, not a teardown of a 2024+ robot. Cybovac S31 review mentions visual SLAM (https://cnx-software.com/?p=83828, date not read).
- Candidate dToF parts (not shown to be used in vacuums): ST VL53L5CX (8x8 zones, sold as hobby modules) and VL53L9CX (3D dToF module, ST); Benewake TF-series single-point micro lidars; DFRobot 64x8 dTOF module for robot obstacle avoidance; MRDVS says it makes iToF and dToF modules for vacuum cleaners (sources: https://www.st.com/vl53l9cx, https://en.benewake.com/NewsUpdates/info_itemid_2098.html, https://www.vision-systems.com/directory/image-sensors/detectors-infrared/product/55275606/mrdvs-technology-customized-tof-modules-itof-dtof). Guess: these are plausible suppliers, no vacuum design win is shown.
- Camera sensors, line-laser modules and current-model main processors: not found. Not found at all for 2024+ models: a published teardown of the Saros 10R, Eufy S2, T90 or MagSlim.
- Guess, labelled as such: low-power vacuum SoCs in this class are Allwinner or Rockchip parts (from memory, unverified).

---

## 6. Closing table

"Transfer" columns are my reading, not sourced. The target is a robot 175 mm across and 75 mm tall with a low-power processor.

| Approach | Example models (year, height) | Needs mechanically | Independent results | My reading for 175 x 75 mm, low-power CPU |
|---|---|---|---|---|
| Fixed spinning lidar turret | Dyson Spot+Scrub Ai (4.3 in, 2025), Shark PowerDetect UV Reveal (104 mm, 2026) | a 9 to 10 cm tall turret with a clear 360 degree window | Shark 20/24; Dyson mixed (reviews) | Does not fit in 75 mm. Reject. |
| Retractable turret | Roborock Saros 10 (79.8 mm, 2025), Dreame X60 Max (79.5 mm, 2026), Xiaomi M40 S (88 mm, 2025) | a lift mechanism and a hatch; still above 75 mm | X60 Max 22/24, efficiency below average | Still above 75 mm and a moving part to seal. Reject. |
| Embedded or solid-state mini-dToF in the front | Ecovacs T90 Pro Omni (94 mm, 2026), Tapo MagSlim (about 78 mm claimed) | a front window for a small sensor; no moving part | T90 23/24, nav 0.75 (Vacuum Wars); MagSlim: no independent test | Fits. It looks forward only, so the robot must turn to localise. On a 175 mm robot a small 8x8 dToF array is the closest hobby-grade part (my guess). Needs a scan-matching map algorithm that a low-power CPU can do. |
| 3D ToF front and rear without lidar | Roborock Saros 10R (79.8 mm, 2025), Eufy Omni S2 (2026, height not found) | two small windows front and rear, a camera, an LED | Omni S2 24/24; Saros 10R good by reviews, step back from Saros 20 per RTINGS | Fits. Best-scoring obstacle result; mapping needs rotation. |
| Structured light plus IR camera | Narwal Freo 20 (23/24), T90 Pro Omni (23/24) | a forward window for projector and camera, about 94 mm robot | 23/24 both | Window size not published; needs a camera and an image-processing chip. Probably too heavy for a low-power CPU unless a dedicated depth chip does it. |
| Stereo or RGB camera with object recognition | Dreame X60 (binocular), Matic (5 cameras, 198 mm) | camera windows and an LED; neural network | X60 Max 22/24; Matic 14/24 | Recognition needs a neural accelerator; camera-only did worst and darkness is a problem. Reject for the main sensor. |
| Gyro and wheel odometry only | cheap robots (no model found) | nothing beyond encoders and IMU | none found | Fits easily and is what a small robot can run, but no map and no recovery from lifting or slipping. |
| Optical-flow floor sensor | iRobot patents; no current model found | a view of the floor, 1 to 2 mm height tolerance | none found | Cheap addition for wheel-slip tolerance; carpet height is a known error source (2015 paper). |
| Basic cliff and bump | all | 3 to 4 IR pairs under the front, a bumper | not tested | Required. Universal. |

---

## 7. Not found

- A published teardown (chips) of any 2024 to 2026 robot vacuum's ToF module, line laser or camera.
- Per-object sizes in the Vacuum Wars 24-point test. One search summary says the smallest is 0.8 cm.
- RTINGS numbers (behind a membership), height and obstacle data for Omni S2, Saros 10R in its own scoring.
- Independent tests of glass, mirror, or dark-room mapping for any of the new front-looking designs.
- Which current cheap robots use gyro only.
- Dates of launch for Dreame X60 Max, Tapo RV50, Eufy Omni S2.
- Window size for any front sensor.

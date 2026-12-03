# Controller, camera and sensor parts for a small 3S 18650 robot vacuum

Research date: 2026-12-02. Method: figures were read from manufacturer datasheets (downloaded and text-extracted) or from the vendor product page named beside each figure. Where a figure is a third-party measurement or a search-result summary it is marked "secondary". Anything not verified is marked **NOT VERIFIED** rather than filled in. Sections marked "my reading" are interpretation, not sourced fact.

Pack note: 3 x 18650 in series is about 9.0 V to 12.6 V, so every part below needs a regulator. The regulator's quiescent current counts against battery life as much as any part's sleep current. No regulator was researched here.

---

## 1. Controller with camera and Wi-Fi

| Item | Idle / modem-sleep | Wi-Fi | Camera / streaming | Light sleep | Deep sleep | Source |
|---|---|---|---|---|---|---|
| ESP32-S3 chip (datasheet v2.2, no PSRAM) | Modem-sleep, CPU idle (WAITI), clocks gated: 13.2 mA @40 MHz, 22.0 @80, 27.6 @160, 32.9 @240 (typ, Table 5-9; with peripheral clocks on: 18.8 / 36.1 / 42.3 / 47.6) | RX peak 88 mA (HT20); TX peak 283 to 340 mA by rate (Table 5-7) | not given at chip level | 240 uA (Table 5-10); add 140 uA for 8 MB 8-line PSRAM at 3.3 V | 7 uA (RTC memory only), 8 uA with RTC peripherals, 18 uA with touch at 1% duty (Table 5-10) | https://documentation.espressif.com/esp32-s3_datasheet_en.pdf |
| Seeed XIAO ESP32S3 Sense (ESP32-S3R8, 8 MB PSRAM, 8 MB flash, camera + mic + SD). US$18.90 (1 pc) | 38.3 mA @5 V, 43.2 mA @3.8 V battery (idle, with expansion board); modem-sleep 44 mA | Wi-Fi active 110 mA (with expansion board), 100 mA without | Webcam app: about 140 mA avg / 347 mA peak @5 V; about 155 mA avg / 366 mA peak @3.8 V | 5 mA (board, Sense) | **3 mA** on the Sense board (14 uA on the plain XIAO ESP32S3). Seeed does not say why the Sense is higher | https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html and https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ |
| Espressif ESP32-S3-EYE (8 MB flash, 8 MB PSRAM, 2 MP camera, LCD, mic, TF slot). Sample price US$45 | **NOT VERIFIED** (page gives no current figures) | **NOT VERIFIED** | **NOT VERIFIED**; the page says only "2MP camera", sensor model not stated | NOT VERIFIED | NOT VERIFIED | https://www.espressif.com/en/products/devkits/esp32-s3-eye |
| Raspberry Pi Zero 2 W (quad Cortex-A53 1 GHz, 512 MB, CSI-2 connector, about US$15 per Raspberry Pi page headline) | 100 mA (0.6 W) without Wi-Fi, 120 mA (0.7 W) with Wi-Fi, HDMI and LEDs off (secondary, Pi Dramble). Other secondary readings: about 127 mA (CNX Software, Otii Arc), about 130 mA @5.01 V (Jeff Geerling); Tom's Hardware 280 mA idle / 580 mA stress, which disagrees with the others | Included in the idle figures above | **NOT VERIFIED**: no measured camera-streaming current found | **No sleep mode**. "Halted" draw 45 mA (secondary, Hackaday) | none; same 45 mA halted figure | https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/ , https://www.pidramble.com/wiki/benchmarks/power-consumption , https://www.cnx-software.com/2021/12/09/raspberry-pi-zero-2-w-power-consumption/ , https://jeffgeerling.com/node/3137 , https://hackaday.com/2021/11/01/the-pi-zero-2-w-is-the-most-efficient-pi |
| Third candidate: ESP32-C3 chip (single RISC-V, no camera interface of its own) | Modem-sleep 160 MHz CPU idle 16 mA, running 23 mA; 80 MHz idle 13 mA, running 17 mA (Table 5-8, clocks off) | RX peak 84 mA (HT20); TX 276 to 335 mA | no DVP camera interface on this chip: **NOT VERIFIED** whether SPI camera modules are practical | 130 uA | 5 uA | https://documentation.espressif.com/esp32-c3_datasheet_en.pdf |
| Third candidate: ESP32-C6 chip | Modem-sleep 160 MHz idle 17 mA, running 27 mA; 80 MHz idle 14 mA, running 19 mA | RX peak 78 mA (HT20); TX 252 to 354 mA | not applicable (no camera interface verified) | 180 uA (35 uA with CPU, radio and peripherals powered down) | 7 uA | https://documentation.espressif.com/esp32-c6_datasheet_en.pdf |

Pins and interfaces:

| Board | GPIO / peripherals after camera | Source |
|---|---|---|
| ESP32-S3 chip | 45 programmable GPIOs, 2 x 12-bit SAR ADC up to 20 channels, 3 UART, 2 I2C, LED PWM and MCPWM | datasheet above |
| XIAO ESP32S3 Sense | Seeed lists 11 GPIO (PWM) plus 2 extra on the B2B connector that conflict with the microphone; 1 UART, 1 I2C, 1 I2S, 1 SPI, 9 ADC. Camera takes GPIO10-18, 38-40, 47, 48; SD uses GPIO21, 7, 8, 9; mic uses GPIO41, 42. Strapping pins GPIO0, 3, 45, 46. 3V3 output up to 700 mA. Wiki warns GPIO41/42 are labelled A11/A12 but have no ADC | https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html , https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ |
| Raspberry Pi Zero 2 W | 40-pin header footprint (unpopulated on base model); 2-lane MIPI CSI-2 on a 22-pin 0.5 mm connector. Exact free GPIO / PWM / I2C / UART / ADC count not retrieved; the Pi has **no ADC** (my reading from general knowledge, NOT VERIFIED here) | https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/ , https://www.raspberrypi.com/documentation/computers/zero.html |

Camera sensors:

| Sensor | Figures | Source |
|---|---|---|
| OV2640 | Active about 125 mW (15 fps UXGA YUV) to 140 mW (compressed); standby about 600 uA typ per OmniVision copy, 900 uA in the Espressif-hosted copy. Seeed says OV2640 is discontinued on the XIAO | https://files.waveshare.com/wiki/common/OV2640DS_en.pdf , https://dl.espressif.com/dl/schematics/Camera_OV2640.pdf (secondary summary via search; PDFs themselves not text-extracted) |
| OV5640 / OV3660 (XIAO Sense ships either) | OV3660 up to 2048 x 1536 (Seeed). Sensor-only current: **NOT VERIFIED** | https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html |
| Pi Camera Module | Current **NOT VERIFIED** | not found |

Boot time: ESP32-S3 **NOT VERIFIED**. Pi Zero 2 W: one project reports an optimised boot of about 3.5 s (secondary, Hackster), stock boot **NOT VERIFIED**. https://hackster.io/news/manawyrm-digs-deep-into-raspberry-pi-power-optimization-to-slash-the-boot-time-to-just-3-5-seconds-40bcbb427189

On-board vision workloads:

| Claim | Source |
|---|---|
| Plumerai commercial people-detection model: 3.3 fps in 166 kB RAM on one ESP32-S3 core (licensed model, not open) | https://www.hackster.io/news/plumerai-brings-its-tinyml-people-detection-model-to-espressif-s-low-cost-esp32-s3-22d1dc58cd72 |
| Espressif esp-tflite-micro person-detection example uses a 250 kB int8 network; no frame rate given on the page | https://components.espressif.com/components/espressif/esp-tflite-micro/versions/1.3.3/examples/person_detection |
| Frame rate for a simple floor / obstacle classifier on ESP32-S3 or Pi Zero 2 W | **NOT VERIFIED**. No published figure found |

---

## 2. Two-processor arrangement (always-on supervisor + camera processor powered on demand)

| Supervisor candidate | Run | Sleep | Source |
|---|---|---|---|
| STM32U575 (Cortex-M33) | 19.5 uA/MHz run at 3.3 V (so about 1.6 mA at 80 MHz, my arithmetic) | Stop 2: 4.0 uA (16 kB SRAM retained), 8.95 uA (full SRAM); Standby 210 nA (24 wake pins), 530 nA with RTC | https://st.com/resource/en/datasheet/stm32u575zg.pdf (secondary, via search summary of DS13737 Rev 10) |
| nRF52840 (Cortex-M4F) | 52 uA/MHz running CoreMark from flash (so about 3.3 mA at 64 MHz, my arithmetic; secondary) | System ON idle about 0.97 uA; System OFF 0.4 uA (no retention), 1.86 uA (full RAM retention) (product brief, secondary) | https://www.mouser.com/datasheet/3/926/1/nrf52840-soc-v3.0.pdf , https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/cpu.html |
| RP2040 | datasheet has no run-current table (searched the extracted text). Pico 2 idle 16 mA vs original Pico 20 mA is a secondary informal measurement | Raspberry Pi says RP2040 DORMANT about 180 uA (secondary); a forum user measured 1.4 to 1.8 mA on whole Pico boards | https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf , https://jeffgeerling.com/node/3398 , https://forums.pimoroni.com/t/rp2350-low-power-modes/27235 |
| RP2350 | RP2350 datasheet run/sleep tables **NOT VERIFIED** | "about 10 uA" is a SparkFun summary; Jeff Geerling could not find it in the datasheet; Raspberry Pi engineers said "under 100 uA" in practice | https://sparkfun.com/rp2350 , https://jeffgeerling.com/node/3398 |
| ESP32-C3 | 13 to 23 mA CPU running or idle with Wi-Fi clock gated (see section 1) | Light-sleep 130 uA, deep 5 uA | https://documentation.espressif.com/esp32-c3_datasheet_en.pdf |
| ESP32-C6 | 14 to 27 mA | Light-sleep 180 uA (35 uA stripped), deep 7 uA | https://documentation.espressif.com/esp32-c6_datasheet_en.pdf |

My reading (not sourced fact):
- The datasheet figures separate cleanly. A Cortex-M supervisor (STM32U5 class, nRF52) sits in the single-digit uA range asleep and about 1 to 4 mA running. A Wi-Fi SoC with the CPU idle but clocked sits at 13 to 48 mA (S3 table above). That is a ratio of roughly 10x to 20x while the robot is doing nothing but watching its sensors.
- The ESP32-S3 can only approach the supervisor's sleep figures in deep sleep (7 uA chip, but 3 mA on the XIAO Sense board per Seeed) and in light sleep (240 uA chip, 5 mA on the Sense board). On the Sense, the board-level numbers are much worse than the chip numbers, and Seeed does not say why. If one ESP32-S3 does everything, the module's real sleep floor is therefore a measurement to make on the chosen board, not a datasheet read.
- With a second processor, the camera processor can be fully unpowered through a load switch, so its sleep current is zero. It then costs a full cold boot every time it is woken (boot time NOT VERIFIED for S3, about 3.5 s optimised for a Pi). That matters only if the camera is used rarely. If the camera is needed continuously while cleaning, the camera processor's streaming current (about 155 mA on the Sense at 3.8 V per Seeed) dominates and the supervisor saves little.
- The two-processor design also gives a safety benefit that does not depend on energy: motor stop, bumper and cliff reaction stay on a small part that does not run Wi-Fi or a camera driver.
- Whether total energy over a run is lower cannot be settled from datasheets because it depends on the duty cycle of the camera. Wheel motors will probably dominate the pack current anyway; motor current was not researched here.

---

## 3. Forward distance sensing (time of flight)

| Part | Range | FoV | Zones | Rate | Current | Address handling | Source |
|---|---|---|---|---|---|---|---|
| VL53L1X | up to 400 cm | 27 deg typical full; ROI programmable, receiver FoV 15 to 27 deg | single, multizone via ROI (4x4 to 16x16 SPAD) | up to 50 Hz | ranging average 16 mA typ, 18 max (AVDD + AVDDVCSEL); 20 mW max at 10 Hz / 33 ms budget; 0.9 mW at 1 Hz / 20 ms with no target; HW standby 5 uA typ, SW standby 6 uA typ | default 0x52 (8-bit), programmable; XSHUT pin per device lets you boot them one at a time and re-address. XSHUT must always be driven | https://www.st.com/resource/en/datasheet/vl53l1x.pdf |
| VL53L4CD | 0 to 1200 mm | diagonal 18 deg | single | up to 100 Hz | active ranging average 22 mA typ, 24 max; peak up to 40 mA; HW standby 5 uA, SW standby 6 uA; ULP mode "down to 55 uA" claimed in the features list | default 0x52, XSHUT per device; I2C to 1 MHz | https://www.st.com/resource/en/datasheet/vl53l4cd.pdf |
| VL53L5CX | 2 to 400 cm per zone | 65 deg diagonal square | 4x4 or 8x8 | up to 60 Hz | active ranging AVDD 45 mA typ (50 max) plus IOVDD 50 mA typ (80 max), as printed in the table, I did not reconcile the two rails; LP idle 45 uA typ AVDD; HP idle 1.3 mA AVDD | default 0x52; LPn pin per device; I2C 400 kHz to 1 MHz | https://www.st.com/resource/en/datasheet/vl53l5cx.pdf |
| VL53L7CX | 2 to 350 cm per zone | 60 x 60 deg (90 deg diagonal); "three sensors can cover 180 x 60 deg" and vacuum cleaners are listed as an application | 4x4 or 8x8 | up to 60 Hz | same table as L5CX: active 45 mA AVDD + 50 mA IOVDD typ; LP idle 45 uA | default 0x52; LPn per device | https://www.st.com/resource/en/datasheet/vl53l7cx.pdf |
| Comparable non-ST part | not researched | | | | | |

Reading: the L5CX/L7CX are about 3 to 6 times the L1X current while ranging (using the printed totals), so duty cycling (power down between reads) matters more for them. Multi-sensor use needs one XSHUT or LPn GPIO per sensor, or a re-address at boot.

---

## 4. Floor drop (cliff) sensing, 10 to 30 mm above floor

| Part | Type | Supply | Current | Range / behaviour as documented | Source |
|---|---|---|---|---|---|
| VL6180X | ToF + ALS | 2.6 to 3.0 V | ranging 1.7 mA typical average; ALS 300 uA; standby below 1 uA | ranging 0 to 100 mm (beyond 100 mm depends on conditions). Worst-case max range, 3% reflectance target: more than 100 mm in the dark, more than 80 mm at 1 klux halogen, more than 40 mm at 5 klux halogen (ST states 5 klux halogen approximates 10 to 15 klux natural sunlight). 88% target: more than 70 mm at 5 klux. Indicates 10 to 30 mm is within range for very dark surfaces even in strong light. Default I2C 0x29 (7-bit); address changeable in a register, XSHUT-style GPIO0 pin | https://www.st.com/resource/en/datasheet/vl6180x.pdf |
| VL53L4CD | ToF | see section 3 | 22 mA avg ranging | minimum range 0 mm stated in the feature list; "improves performance under ambient light" (datasheet wording). Dark-surface and sunlight table not extracted | https://www.st.com/resource/en/datasheet/vl53l4cd.pdf |
| TCRT5000 | IR reflective, phototransistor | not specified for the part; test at VCE 5 V | emitter IF test 10 mA; absolute max 60 mA | peak distance 2.5 mm; useful range (output above 20% of relative) 0.2 to 15 mm; "daylight blocking filter" integrated. Behaviour on dark carpet not documented. At 10 to 30 mm it is outside the specified range | https://www.vishay.com/docs/83760/tcrt5000.pdf |
| QRE1113 / QRE1113GR | IR reflective | VCE test 5 V | IF 20 mA test; Ic(on) 0.10 mA min at IF 20 mA, d=1 mm, mirror | datasheet curves are for about 1 mm reflector distance; no sunlight or carpet statement found | https://www.onsemi.com/pdf/datasheet/qre1113-d.pdf |
| GP2Y0A51SK0F | IR triangulation (PSD) | 4.5 to 5.5 V (not compatible with 3.3 V rail without a boost) | average supply 12 mA typ, 22 mA max | 2 to 15 cm; measuring cycle 16.5 ms +/- 3.7 ms; Sharp says reflectivity of the object influences the reading little. Sunlight behaviour not found in the datasheet | https://global.sharp/products/device/lineup/data/pdf/datasheet/gp2y0a51sk_e.pdf |

Reading: only the VL6180X publishes a dark-target and strong-ambient table. The simple IR parts can be pulsed to cut average current, but the datasheets do not document dark carpet behaviour. That would have to be tested on the real floor.

---

## 5. Inertial sensors

| Part | Gyro noise | Zero-rate offset | Offset vs temperature | Current (accel + gyro) | Interface | Source |
|---|---|---|---|---|---|---|
| BMI270 | typ below 7 mdps/sqrt(Hz) in performance mode | +/-0.5 dps (25 C, soldered, over life) | +/-0.015 dps/K | 685 uA normal-mode IMU, 970 uA performance-mode IMU; accel only 210 uA; suspend 3.5 uA | I2C / SPI (assumed from family, not grepped) | https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf |
| LSM6DSO | 3.8 mdps/sqrt(Hz) high-performance; 75 mdps RMS in normal/low-power | +/-1 dps | 0.010 dps/C | 0.55 mA combo high-performance; power-down 3 uA | SPI/I2C (I3C not verified for this part) | https://www.st.com/resource/en/datasheet/lsm6dso.pdf |
| LSM6DSV | 2.8 mdps/sqrt(Hz) high-performance; 60 mdps RMS low-power | +/-1 dps | 0.006 dps/C | 0.65 mA combo high-performance; power-down 2.6 uA | SPI / I2C / MIPI I3C v1.1 | https://www.st.com/resource/en/datasheet/lsm6dsv.pdf |
| ICM-42688-P | 2.8 mdps/sqrt(Hz) | not listed on TDK product page; datasheet PDF could not be retrieved | not retrieved | 0.88 mA in 6-axis low-noise mode | I3C 12.5 MHz, I2C 1 MHz, SPI 24 MHz | https://invensense.tdk.com/products/motion-tracking/6-axis/icm-42688-p/ |

Bias stability (Allan deviation, in-run bias instability in deg/hr): **NOT VERIFIED** for all four. None of the extracted datasheets states it. The offset and temperature drift above are the closest published figures. Heading drift therefore needs a stationary bias calibration at startup (my reading).

---

## 6. Wheel encoders on N20-class gearmotors

| Item | Figures | Source |
|---|---|---|
| Pololu Magnetic Encoder Pair Kit for Micro Metal Gearmotors, #3081 | 12 counts per motor-shaft revolution (both edges, both channels); 2.7 to 18 V; two digital quadrature outputs, each driven low or pulled to Vcc through 10 kohm; board 10.6 x 11.6 mm; US$9.95 (1), 9.15 (5); encoder current **not stated**. Fits Pololu micro metal gearmotors with extended back shaft (not stated to fit all N20) | https://www.pololu.com/product/3081 , https://www.pololu.com/product/3081/specs |
| Waveshare DCGM-N20-12V-EN-200RPM (N20 12 V gearmotor with AB hall encoder) | encoder 3.3 V or 5 V; 7 pulses per revolution per channel before gearing (so 1050 for a 1:150 gearbox); 14-pole magnet ring; square AB output, response frequency 100 kHz; open outputs, MCU pull-up needed. Encoder current not retrieved (wiki page timed out) | https://www.waveshare.com/product/robotics/motors-servos/dcgm-n20-12v-en-200rpm.htm |
| Generic BJ-N20-12-1000 datasheet (via search) | encoder 3.3/5 V, 7 PPR | secondary, URL not fetched |
| Adafruit / Little Bird N20 with encoder (6 V, 1:50 etc.) | they quote 14 counts per revolution, a different product. A Thinkrobotics FAQ says 8 CPR, which conflicts and should be treated as unreliable | https://www.adafruit.com/product/4638 |

Counting convention differs: 7 pulses per channel is 28 edges per revolution at x4, 12 CPR (Pololu) is already the x4 count of its disc. Check the board in hand. Encoder supply current: **NOT VERIFIED** for any board. Encoders run from 3.3 V or 5 V, never directly from the pack.

---

## 7. Bumper sensing

| Option | Part | Rated life / current | Source |
|---|---|---|---|
| Snap-action microswitch | Omron D2F series (SPDT) | Mechanical 1,000,000 operations min (60/min). Electrical 100,000 operations min (general purpose, as read from the list), 30,000 min and 10,000 min for other models, all at 30 ops/min and at the rated load (I could not map columns to models with certainty). Minimum applicable load: 100 mA at 5 VDC (D2F, silver contacts) or 1 mA at 5 VDC (D2F-01, gold contacts). The gold-contact D2F-01 is the one meant for logic-level signals. Operating force 0.74 N (low force) to 1.47 N (general) max. Operating current through a pull-up: set by the resistor, so can be near zero | https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf |
| Hall sensor + magnet | TI DRV5032 (SOT-23, TO-92, other packages) | average supply current 0.54 uA at 1.8 V (FB version, 5 Hz sampling), 1.3 uA at 1.8 V (20 Hz versions), 5.2 uA at 1.8 V (DG version, 80 Hz). Supply 1.65 to 5.5 V. Max operate threshold 3.4 mT (DG) or 4.8 mT (FA/FB/FC/FD). Open-drain and push-pull options. No wear mechanism, but no operations-count rating is given. Sampling at 5 to 80 Hz sets the response time (12.5 ms to 200 ms) | https://www.ti.com/lit/ds/symlink/drv5032.pdf |
| Optical interrupter | Vishay TCST2103 (transmissive, 3.1 mm gap, 24.5 x 6.3 x 10.8 mm leaded) | emitter IF max 60 mA, 950 nm, daylight blocking filter; Ic test 4 mA. No operations rating (non-contact). Average current depends on pulsing the LED; not given | https://www.vishay.com/docs/81147/tcst2103.pdf |

Reading: the hall option has by far the lowest current but a 12.5 ms to 200 ms sampling delay. The D2F is the only one with a published operations life (10^5 to 10^6). A switch contact is open when idle, so its idle current is the pull-up leakage only.

---

## 8. Robustness

| Topic | What is documented | Source |
|---|---|---|
| ESP32-S3 watchdogs | Interrupt watchdog (Timer Group 1, enabled by default), Task watchdog (Timer Group 0, enabled by default, warns not panics unless CONFIG_ESP_TASK_WDT_PANIC), RTC/LP watchdog (watches boot to main, then disabled unless configured), XTAL32K watchdog (off unless CONFIG_ESP_XT_WDT) | https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/system/wdts.html |
| ESP32-S3 brown-out detector | The datasheet text I extracted did not mention brown-out, and the IDF power-management and watchdog pages do not either. **NOT VERIFIED** (thresholds, behaviour) | |
| ESP32 camera field problems (secondary, forum threads, no confirmed root cause) | "Camera init failed" 0x105 / probe failed / SCCB nack; reseating the flex cable fixed some; ESP32-S3 + OV2640 crash when the brown-out detector disabled; unstable supply under camera + Wi-Fi peaks suspected | https://github.com/eloquentarduino/eloquentesp32cam/issues/55 , https://forum.arduino.cc/t/camera-init-failed-with-error-0x105-esp-err-not-found-on-esp32-cam-with-ov2640-camera/1335300 , https://randomnerdtutorials.com/esp32-cam-troubleshooting-guide/ |
| XIAO ESP32S3 Sense cautions (Seeed) | Separate the Sense board by sliding sideways, prying vertically can damage the B2B connector; 5V pin has no voltage on battery; 3V3 output up to 700 mA; strapping pins GPIO0/3/45/46 | https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ |
| ESP32-S3 peak current | Wi-Fi TX peak 283 to 340 mA (datasheet), webcam peak 347 to 366 mA at board level (Seeed). The regulator and pack wiring must handle these peaks next to motor transients (my reading) | datasheet and Seeed page above |
| Pi Zero 2 W | CSI connector 22-pin 0.5 mm. No robustness or brown-out documentation retrieved. SD-card corruption on power loss is general knowledge, **NOT VERIFIED here** | https://www.raspberrypi.com/documentation/computers/zero.html |

---

## Shortlist (my reading)

- Controller topology: two processors. A small always-on Cortex-M part (STM32U5 or nRF52840 class, or ESP32-C3/C6 if one wants a Wi-Fi fallback) runs motors, encoders, IMU, bumper, cliff and ToF, and owns a load switch for the camera processor. Rationale: datasheet sleep and run figures above, and fault isolation.
- Camera processor: ESP32-S3 module with a camera (XIAO ESP32S3 Sense is the only one with measured board currents; US$18.90) over the Pi Zero 2 W. The Pi's measured idle is about 100 to 130 mA with no sleep mode and a long boot, against S3 modem-sleep 13 to 48 mA chip-level. If the camera processor is power-gated, its sleep current does not matter and its boot time and streaming current do (both only partly measured).
- Open item before committing: measure the real XIAO Sense sleep floor (Seeed says 3 mA), and measure boot-to-first-frame.
- Forward ToF: VL53L1X (about 16 mA while ranging, 50 Hz, 4 m, per-device XSHUT) for a single forward beam; VL53L7CX only if a 60 degree wide 8x8 picture is worth about 95 mA ranging.
- Cliff: three VL6180X (1.7 mA ranging each, published dark-target and sunlight table, address 0x29 changeable, standby below 1 uA). Fall back to a pulsed IR reflective part only after testing on the real carpet.
- IMU: LSM6DSV (2.8 mdps/sqrt(Hz), 0.006 dps/C, 0.65 mA, I3C/I2C/SPI) or ICM-42688-P (2.8 mdps/sqrt(Hz), 0.88 mA). BMI270 has the highest noise but the lowest current.
- Encoders: any 3.3 V hall AB encoder; confirm counts per revolution on the actual motor and measure encoder current.
- Bumper: Omron D2F-01 (gold contacts, 10,000 to 100,000 electrical operations, 1 mA at 5 V minimum load) if a contact is wanted; DRV5032 plus magnet if lowest current and no wear matter more than response time.

## Could not verify

- Zero 2 W camera-streaming current, light sleep, deep sleep, GPIO/PWM count, stock boot time.
- ESP32-S3-EYE camera sensor model and any current figure.
- ESP32-S3 boot time; any frame rate for floor/obstacle classification on S3 or Pi Zero 2 W.
- OV5640, OV3660 sensor-only current; Pi Camera current.
- Why the XIAO Sense has 3 mA deep sleep.
- ESP32 brown-out threshold and behaviour.
- RP2040 run current; RP2350 sleep figures; STM32U575 and nRF52840 numbers are from search summaries of the datasheets, not read from the PDF.
- ICM-42688-P zero-rate offset (datasheet fetch failed); bias instability for all IMUs.
- Encoder supply current for Pololu and Waveshare boards; whether Pololu 3081 fits an N20.
- Dark-carpet and sunlight behaviour for TCRT5000, QRE1113, GP2Y0A51SK0F and VL53L4CD.
- D2F electrical-life column-to-model mapping; operations rating for DRV5032 and TCST2103 (none published in text read).
- VL53L5CX/L7CX IOVDD vs AVDD current split; prices for all ToF, IMU and encoder parts except those quoted.

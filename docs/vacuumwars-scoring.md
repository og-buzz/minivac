# Vacuum Wars: how robot vacuums are tested and scored

Read 2026-12-02. All of this section is from vacuumwars.com unless a heading says otherwise. Pages were read through a fetch tool that summarises the page, so numbers are as the summary reported them; nothing here is from other sites. Anything not published is marked NOT PUBLISHED.

## 1. Sources read
- Method page (title "How We Test Robot Vacuums", last updated 16 Nov 2026): https://vacuumwars.com/how-vacuum-wars-tests-robot-vacuums/
- Top 20 ranking: https://vacuumwars.com/vacuum-wars-best-robot-vacuum/ (the last 449 characters were not read)
- Mopping article: https://vacuumwars.com/stain-scores-and-streaks-how-we-developed-a-better-mopping-test/
- Buyers guide: https://vacuumwars.com/robot-vacuum-buyers-guide/
- Obstacle page: https://vacuumwars.com/best-robot-vacuums-with-obstacle-avoidance/
- Budget page: https://vacuumwars.com/best-budget-robot-vacuum/ ; $300-600 page: https://vacuumwars.com/best-robot-vacuum-under-600/
- Reviews: Ecovacs T90 Pro Omni https://vacuumwars.com/ecovacs-deebot-t90-pro-omni-review/ ; Eufy Omni C28 https://vacuumwars.com/eufy-omni-c28-review/ ; Roborock Saros 20 https://vacuumwars.com/roborock-saros-20-review/
- Not found: https://vacuumwars.com/how-we-test-robot-vacuums/ (HTTP 404).
- A video is linked from the method page (https://youtu.be/ccFspGr1SIQ). Not watched.

## 2. Scoring categories and procedures

Overall figure: "Vacuum Wars Stars" (Top 20 range seen: 2.78 to 4.03; the scale maximum is NOT PUBLISHED on the pages read). Scores are measured against the average of all 205+ robots tested (ranking page). Weights: NOT PUBLISHED. The ranking page only says vacuuming performance carries the greatest weight; its changelog (v12.18) mentions reduced weight for self-cleaning bins, added coffee-test scores and a 25% cut to obstacle-avoidance scoring. No formula is given. Rankings also use Amazon star rating, share of 1-star reviews (only products with more than 50 reviews; others get a neutral default), price, and app experience.

Source for the procedures below: the method page, unless noted.

| Category | What is measured and how | Units / output | Gaps |
|---|---|---|---|
| Bench: airflow and suction | Anemometer (airflow) and manometer (suction), max power, measured at the brushhead housing, not the motor | CFM, kPa (reviews) | Floor, nozzle fitting: NOT PUBLISHED |
| Carpet deep clean | Sand embedded in medium-pile carpet; fixed-time run, max power, typically 3 runs; dustbin weighed before and after | % sand removed | Sand mass, run time, carpet product: NOT PUBLISHED |
| Crevice pickup | Coffee embedded in hard-floor crevices 1/8 in and 1/4 in deep; timed run at max power; scored by crevices cleared | Score (review averages about 2; Eufy C28 2.5, Dreame D20+ 1.0). Scale NOT PUBLISHED | Run time, count of crevices |
| Debris pickup (hard floor and carpet) | Various debris types and sizes. NOT scored; used to flag deal-breakers | none | Debris list NOT PUBLISHED |
| Pet hair | 2.5 in hair flattened into carpet; two consecutive runs (returns to dock if applicable); remaining hair weighed | % picked up | Hair mass NOT PUBLISHED |
| Hair tangle | 7 in hair on hard floor; two consecutive runs; hair caught in main roller and side brush weighed | % wrapped (average 26%) | Hair mass NOT PUBLISHED |
| Mopping | Original: 9 stains (4 coffee, 5 grape juice), increasing fluid per stain by syringe, 4 attempts, points x4/x3/x2/x1 for runs 1-4 weighted by stain difficulty (article). Method page cites a 14-stain test plus a newer coffee-only test. Run at max power and at medium (second tester), scores averaged. Water penalty: paper towel weighed before and after wiping a 4x4 ft area, low and max settings | Stain points; residual water in grams (31-robot average about 1 g, range about 0 to 3 g, article); combined mop score | Floor type, per-stain points, water-vs-stain weight, penalty formula: NOT PUBLISHED |
| Navigation | Same fixed floor plan, same furniture, every robot. Three runs: low power no mop; best setting (usually standard or medium, mop on); max power. Measures coverage speed, battery efficiency, area covered. Final navigation score = average of navigation efficiency, battery efficiency and coverage | m2/min; battery efficiency (units inconsistent, see below); sq ft per charge | Floor area NOT PUBLISHED |
| Obstacle avoidance | Individual rounds (cords, shoes, fabric, toys, simulated pet waste; obstacle page) plus a torture test with several obstacles; consistency across runs and lighting checked (obstacle page). Combined maximum 24 | objects avoided out of 24 | Object count per round NOT PUBLISHED |
| Threshold climbing | Start at 19 mm; add quarter-inch (about 6 mm) strips until the robot fails; smooth wooden surface, barrier securely mounted. Only single-threshold maximum recorded | mm | |
| Features and price | Bin size, virtual barriers, carpet boost, active hair removal, auto-empty, mop wash/dry, mop lift, mop pad drop-off | n/a | Point values NOT PUBLISHED |

Battery efficiency units conflict: the method page says minutes per percentage point; one review caption (T90) says square metres per percent; the Eufy C28 review says m2 per 1%; the Saros 20 and D20+ pages say minutes per 1%. Treat as unresolved.

NOT tested or NOT published anywhere I read: noise (dB), measured runtime in minutes, edge/corner cleaning test, bin capacity measurement, measured height (height is a spec quoted in reviews).

## 3. Published numbers

Averages quoted by the pages: carpet deep clean 78%; pet hair 82%; hair tangle 26%; obstacle 16/24 (15.7 on one page); suction 0.99 kPa; airflow 17 CFM; bin 377 mL; height 3.8 in (97 mm); coverage 1,170 sq ft per charge; navigation efficiency about 0.7 m2/min; battery efficiency 1.56.

### From the Top 20 page (https://vacuumwars.com/vacuum-wars-best-robot-vacuum/)
| Robot | Stars | Sand/carpet | Pet hair | Tangle | Obstacle /24 | Threshold |
|---|---|---|---|---|---|---|
| Roborock Qrevo Edge 3 Pro (1st) | 4.03 | 93% sand | n/a | none | n/a | 57 mm |
| Dreame L60 Pro Ultra | 4.02 | 90% sand | 93.5% | 0% | 22 | 51 mm |
| Ecovacs T90 Pro Omni | 3.97 | n/a | 100% | n/a | 23 | 32 mm |
| Narwal Freo 20 | 3.96 | 93% sand | n/a | none | 23 | n/a |
| Ecovacs T80S Omni | 3.95 | 91% sand | n/a | n/a | 21 | n/a |
| Dreame L60 Ultra PE | 3.92 | 94% carpet | 100% | n/a | 21 | passed 19, failed 25 mm |
| Eufy Omni S2 | 3.88 | 87% sand (S1: 61%) | over 88% | n/a | 24 | 42 mm |
| Roborock Saros 20 | 3.81 | 89% | 88% | 0% | 17 | 57 mm |
| Roborock Saros 20 Sonic | 3.81 | 92% | 78% | n/a | 19 | 57 mm |
| Eufy Omni C28 (19th) | 3.72 | 89% | n/a | n/a | 15 | n/a |
Other rows (Mova Mobius 60, Dreame Matrix10, Saros 20 Flow, Qrevo Edge 2, L50 Ultra, Qrevo CurvX) give only claimed specs.

### From individual reviews
| Robot | Stars | Source |
|---|---|---|
| Ecovacs T90 Pro Omni | 3.97 | https://vacuumwars.com/ecovacs-deebot-t90-pro-omni-review/ |
| Roborock Saros 20 | 3.81 | https://vacuumwars.com/roborock-saros-20-review/ |
| Eufy Omni C28 | 3.72 | https://vacuumwars.com/eufy-omni-c28-review/ |
| Dreame D20+ (poor) | 2.78 | https://vacuumwars.com/best-budget-robot-vacuum/ |
| Yeedi M14+ | 3.67 | https://vacuumwars.com/best-robot-vacuum-under-600/ |

| Test | T90 Pro Omni | Saros 20 | Eufy C28 | Dreame D20+ (poor) | Yeedi M14+ |
|---|---|---|---|---|---|
| Suction (bench) | 1.23 kPa | 0.41 kPa | n/a | 0.53 kPa | n/a |
| Airflow (bench) | 21 CFM | 15 CFM | n/a | 18 CFM | n/a |
| Carpet deep clean | 81% | 89% | 89% | 93% | 87% |
| Pet hair | 100% | 88% | 100% | 91% | 96% |
| Tangle | 0% | 0% | 0% | 0% | n/a |
| Crevice | not reported | not reported | 2.5 | 1.0 | n/a |
| Obstacle /24 | 23 | 17 | 15 | 0 | 16 |
| Threshold | 32 mm crossed (rated 40) | 57 mm (official 88) | not published | not reported | not reported |
| Dried stain test pts | 157 | 116 | 119 | 90 | below average |
| Residual water | 0.35 g | 0.8 g | 0.25 g | n/a | 0.10 g |
| Combined mop score | 34.6 | 25.2 | 29 | 1.60 on a different scale (page says avg 2.35) | n/a |
| Nav efficiency | 0.75 | 0.67 m2/min | 0.91 m2/min | 0.75 m2/min | n/a |
| Battery efficiency | 1.7 | 1.44 | 1.21 | 3.42 | below avg |
| Coverage per charge | about 1,372 sq ft | 1,038 sq ft | about 1,191 sq ft | about 2,761 sq ft | n/a |
| Height | 94 mm | 79.5 mm | 112 mm | n/a | n/a |
| Bin | 250 mL | 260 mL | not given | 500 mL | n/a |
| Listed runtime | not given | not given | 216 min (maker) | 285 min (maker) | up to 241 min (maker) |

Note the D20+ shows "Performance score 4.11 vs 3.54 average" yet 2.78 overall, mostly dragged by 0/24 obstacles and weak mopping; the page does not break this down. Obstacle detail from the buyers guide (average objects avoided by sensor type): single-line laser 3.6; structured light only 7.1; structured light plus another sensor 17.0; plus one camera 18.5; plus two cameras 20.1. Obstacle page scores: Eufy Omni S2 24; Narwal Freo 20, T90 Pro Omni, MOVA V70 Ultra Complete, Ecovacs X12 OmniCyclone 23; Dreame X60 Max Ultra Complete 22 (https://vacuumwars.com/best-robot-vacuums-with-obstacle-avoidance/).

Not found: any robot with a low carpet, pet hair or threshold number; the pages read only list the better or middling ones. Lowest figures seen: Eufy S1 sand 61%; Roborock Saros 20 Sonic pet hair 78%; Saros 20 suction 0.41 kPa; D20+ 0/24 obstacles and crevice 1.0.

## 4. Small-robot topics (Vacuum Wars only)
- Height and furniture clearance (buyers guide): typical about 4 in (102 mm), shortest about 3.14 in (80 mm); compare stated height with the gap under furniture; raised sensor towers and sagging furniture cause trouble. Measured heights in reviews: Saros 20 79.5 mm, T90 94 mm, C28 112 mm; average 97 mm. Footprint/diameter: NOT PUBLISHED.
- Thresholds (buyers guide + method page): traditional limit about 20 mm; test starts at 19 mm; active-lift models reach 32 to 57 mm in test; double-tier and chair legs block robots.
- Run time and battery: only battery efficiency, coverage per charge and the maker's listed minutes. Charge-and-resume is mentioned. T90 PowerBoost recovers 10% in about 3 min at dock visits.
- Noise: NOT PUBLISHED on any page read.
- Navigation and coverage: LiDAR or VSLAM; method as in section 2. D20+ mapping 5 min vs 9.78 min average, vacuum-and-mop run 48 min vs 56.36 min average (budget page).
- Obstacle avoidance: see above; the page says results do not guarantee avoidance of every real obstacle.
- Mopping: three designs (flat pad, dual spinning pads, roller); dual spinning pads suit routine and stains, roller better for wet spills; mop lift over carpet 10.8 to 20 mm in reviews (C28 10.8, T90 15, Saros 20 mm); no-mop zones for plush rugs.
- Bin: under 300 mL is "small" for pet homes (buyers guide). Reviews: 250, 260, 500 mL; average 377 mL.
- Brush: bristled brushes agitate carpet better than all-rubber; anti-tangle designs are dual brushes with a gap or a single brush tapering to one end (buyers guide). Hair tangle result is the objective check (7 in hair, average 26% wrapped, best 0%).
- Carpet versus hard floor (buyers guide): robots still do not match uprights on deep carpet, best for frequent maintenance; on hard floor, basic pickup is strong and edge coverage and mopping matter more.
- Pet hair: tested as above; no tests beyond that.
- Edge and corner cleaning: no numeric test. Extending mop pads or rollers reach edges (buyers guide, reviews). C28 hard-floor test noted "a small amount of debris scattering near the edges".

## 5. What I could not confirm
- Category weights, formula, star scale maximum, per-test point scales.
- Sand, hair and coffee amounts, run durations, floor and carpet products, crevice count, obstacle object list, navigation floor plan area.
- The 14-stain test details; the article gives only the original 9 stains.
- Noise, measured runtime, edge-cleaning test, footprint.
- Video content.

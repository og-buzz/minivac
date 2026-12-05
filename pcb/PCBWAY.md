# PCBWay: what their pages say and where the three boards fall short

The board house is PCBWay (decided 2026-12-05). This file holds the figures from PCBWay's own pages (read 2026-12-05), the three boards measured against them, and what could not be established. Nothing was ordered, uploaded or signed in anywhere. The order files are in `board/fab/pcbway/`, `pack/fab/pcbway/` and `camera/fab/pcbway/`, written by the same scripts that write the JLCPCB files (`pcbway_fab.py` is the shared part). The per-board "How to order" and "Before ordering" sections are in each board's README.

The pages were read through a fetch tool that summarises; the capabilities table and the assembly file page were fetched a second time and agree with the figures below. Most PCBWay pages carry no date. The pages disagree with each other in places (marked). Re-read the pages on the day of the order.

## Capabilities (PCBWay's figures)

| Item | Figure | Source (all under https://www.pcbway.com) |
|---|---|---|
| Track / space, outer layer, normal process, 18 / 35 / 70 / 105 um copper | at least 4/5, 5/6, 7/8, 10/12 mil (0.10/0.13, 0.127/0.152, 0.178/0.203, 0.25/0.30 mm) | /capabilities.html, advanced table ("before compensation") |
| Track / space, inner layer, normal process, 18 / 35 / 70 um | at least 4/4, 4/5, 6/8 mil | same |
| Standard minimum trace and spacing | 4 mil (0.1 mm) | same, standard table |
| Same, other page | outer 1 oz 0.12 mm normal (0.10 at the limit); 2 oz 0.15 mm (0.13) | /pcb_prototype/PCB_Manufacturing_tolerances.html (differs from the table above) |
| 6-layer specific track and space | not found; the page splits by copper weight, not by layer count. 6-layer: inner isolation ring at least 8 mil, minimum thickness 0.9 mm | /capabilities.html |
| 2 oz, 2 layers | the 70 um outer row: 7/8 mil (0.178/0.203 mm) | /capabilities.html |
| Copper weights | outer 1 to 8 oz; inner (4 to 10 layers) 1, 1.5, 2, 3, 4 oz: 0.5 oz inner is not listed (18 um appears only as a base copper in the track table) | /capabilities.html |
| Annular ring | pads with vias: at least 0.15 mm (6 mil), standard; advanced table, outer ring, normal: via hole 5 mil (0.127 mm), component hole 10 mil. No 2 oz ring figure | /capabilities.html |
| Minimum drill | standard 0.15 mm, extra charge below 0.2 mm; advanced mechanical 0.20 to 6.5 mm; finished hole 0.15 to 6.0 mm, plated tolerance +-0.08 mm | /capabilities.html; the tolerances page says CNC drill 0.2 to 6.3 mm, extra charge below 0.3 mm |
| Via in pad | vias in BGA pads are defined as via-in-pad and need resin filling with an electroplated cap; the customer can ask for no resin fill; if all through-holes are asked to be resin filled, the vias of surface-mount parts count too; "may be more expensive than traditional PTHs" and longer production time (no amounts) | /helpcenter/ordering_parameter_instruction/Via_in_Pad.html (updated 2024-08-26) |
| Resin-filled via size | HDI page: diameter 0.254 to 6.5 mm. Capabilities page, plugged holes: 0.20 to 0.40 mm hole gives 70 % fullness, over 0.40 to 0.70 mm gives 100 % | /hdi-pcb.html; /capabilities.html (the two disagree; the HDI page may not apply to a standard board) |
| Order form wording for via filling | not read (a search snippet only says the quote form offers "All vias filled with resin and capped" and "Via in pad"; not confirmed) | /orderonline.aspx (not opened) |
| 6-layer 1.6 mm default stackup | dielectric 0.11 mm (Dk 4.29) for 1-2, 3-4 and 5-6; 0.53 mm (Dk 3.96) for 2-3 and 4-5; outer 18 um base plated to 35 um, inner 35 um; "Old version 2019" table, a newer one is said to exist (Oct 2020) and was not read | /blog/Engineering_Technical/stackup___pcbway.html |
| Custom stackup | yes: choose "Custom Stackup" when ordering (that page); the stackup page says PCBWay builds a custom or impedance stackup to the requirement, then checks it and confirms with the customer | same; /multi-layer-laminated-structure.html |
| Assembly BOM | .xls, .xlsx or .csv. Consigned/kitted: line number, quantity, reference designator, part number, description, package, type (surface mount, through hole or hybrid). Turnkey and partial turnkey also: manufacturer name, manufacturer part number, distributor part number. No PDF | /assembly-file-requirements.html; /smt_ordering_guide.html |
| Centroid file | reference designator, X, Y, rotation, side (Top or Bottom); surface-mount parts only (the ordering guide says through-hole designators may be left out); unit mm; Excel, .txt or .pos | /assembly-file-requirements.html; /helpcenter/pcb_assembly_ordering/What_files_are_requested_for_assembly_production_.html (2020-05-12) |
| Centroid origin, rotation convention, bottom-side convention, mirrored X | not found | |
| Both sides | "single or double-sided placement" | /pcb_prototype/PCB_assembly_Capabilities.html |
| Smallest parts | 01005, 0201, 0402; "0.25 mm fine pitch parts"; BGA 0.25 mm with X-ray. No QFN pitch stated | same |
| Minimum board size for assembly | 50 x 100 mm; smaller boards must be panelised (50 x 50 mm minimum panel, 330 x 530 mm maximum); non-rectangular boards: break-away rails on the two longer parallel edges | same; /pcb_prototype/Panel_Requirements_for_Assembly.html; /assembly-faq.html (Q13) |
| Fiducials and rails | panels: usually three fiducials, 1.0 mm with a 1.7 mm mask opening, centred on the edge rails; a search summary of their panelisation page says rails at least 3 mm (process edges of 5 to 10 mm listed), fiducials 1.0 mm with a clear zone, three in an L, on each side when both sides are fitted, 2 mm non-plated tooling holes (not opened; other pages give other values). Whether fiducials or a 5 mm edge are mandatory: not found | /pcb_prototype/Panel_Requirements_for_Assembly.html; /helpcenter/design_instruction/PCB_Panelization__Breakaway_Rails__Fiducial_Marks__Tooling_Holes.html |
| Parts the customer supplies, parts left unfitted | not found how either is marked in the BOM; unused parts are not returned by default; a substituted part is shown to the customer for approval; passives (0201, 0402) carry a minimum of 100 pieces plus 50 over the order quantity | /assembly-faq.html (Q6, Q7) |

## The boards against those figures

Measured with KiCad's design-rule check (rules tightened to PCBWay's figures, on copies of the boards), with pcbnew scripts for track widths, via sizes and vias in pads, and a free-space search for fiducials. Coordinates are in the Gerber and drill origin of each board (the main board's is the robot origin; the pack and camera boards' is the top-left corner of the outline, y down in KiCad, y up in the centroid files). Copper was not changed in these measurements; the pack and camera sections give the result after the change of 2026-12-05 as well.

### Main board (6 layers, 1 oz outer, 0.5 oz inner as laid out)

1. **Outer tracks below 0.127 mm:** 306 segments are 0.10 mm (F.Cu 136 including 2 at 0.12, B.Cu 170), on 31 nets, among them CHG_CE, CHG_BATP, CHG_BTST2, CHG_REGN, CHG_INT, ENC_R_FAULT, SCL, SDA, VIS_EN, VIS_RX, GND. Examples: CHG_CE F.Cu (-1.25, -55.2), (-1.7, -57.11); CHG_BATP B.Cu (6.4, -48.95), (8.79, -42.4); CHG_BTST2 B.Cu (14.6, -42.86); GND F.Cu (-10.44, -53.76), (21.25, -66.9). PCBWay's outer figure at 35 um is 5 mil (0.127 mm); 0.10 mm is their standard headline and the limit of the tolerance page, below the normal row of both tables.
2. **Outer spacing below 0.152 mm (6 mil):** 7 places at 0.150 to 0.151 mm, one hundredth of a mil short; B.Cu: CHG_BTST1 to CHG_REGN at (15.4, -39.1), (15.3, -38.65), (15.0, -39.1); C17 pad 2 (GND) to a via of NRST at (12.6, -37.35). F.Cu: a GND via to J8 pad 1 at (-17.4, -61.97); a GND via to a VIS_RX track at (-4.51, -56.17); a via of BARO_D_SDA to an AON_SS track at (-12.5, -67.05, inner layer In3).
3. **Inner copper:** the board assumes 0.5 oz inner copper; PCBWay's list of inner copper for 4 to 10 layers starts at 1 oz. With 1 oz inner the track row is 4/5 mil. In2.Cu has 200 and In3.Cu 185 segments of 0.10 mm (3.94 mil, 0.002 mm under 4 mil); the spacing found on the inner layers is at least 0.127 mm everywhere (no violation at 5 mil). The order form's copper choice therefore changes the stackup (item 6).
4. **Annular ring of the small vias:** 264 vias are 0.45 mm over 0.20 mm hole: ring 0.125 mm, against 0.15 mm standard and 0.127 mm (5 mil) in the advanced table. The 497 vias of 0.60 / 0.30 mm have exactly 0.150 mm. Examples of the small ones: AON_SS at (-9.86, -71.55), (-2.93, -70.58), (-2.4, -66.7); AON_BST at (-3.0, -68.1).
5. **Drill:** the 264 holes of 0.20 mm are at the lower limit of the advanced mechanical range (0.20 mm; extra charge below it). Nothing is below 0.2 mm.
6. **Vias in pads (resin filled and capped):** 131 vias lie on a pad of their own net (the README has said 130; a pcbnew overlap test counts 131): 14 have a 0.20 mm hole (9 on bottom pads, 5 on top pads) and 117 have a 0.30 mm hole. Against PCBWay: the HDI page gives 0.254 to 6.5 mm for resin-filled vias, so the 14 holes of 0.20 mm fall under it; the capabilities page's plug table gives 70 % fullness for 0.2 to 0.4 mm and 100 % only above 0.4 mm, which covers all 131. No page read gives the extra cost or the lead-time effect. This needs PCBWay's answer before the order (see "Before ordering" in the main board README).
7. **Stackup:** the board file carries JLCPCB's build (prepreg 0.0994, core 0.55, prepreg 0.1164, core 0.55, prepreg 0.0994 mm; 0.5 oz inner). PCBWay's default 6-layer table is 0.11 / 0.53 / 0.11 / 0.53 / 0.11 mm with 1 oz inner. No impedance is controlled on this board, so no signal depends on the difference; the thickness comes to 1.6 mm either way.
8. **Assembly size:** the outline is 145.3 x 49.3 mm, 0.7 mm under the 50 mm of the minimum 50 x 100 mm, and not rectangular (rear edge, front arc, camera notch, two wings): PCBWay asks for break-away rails on the two longer parallel edges, or a panel.
9. **Fiducials:** none on the board. Parts on both sides are to be fitted, which PCBWay wants fiducials for on each side (not found as a firm rule). The board is crowded: a search for spots 2 mm clear of every footprint box, track and via and 1.5 mm from the edge found only 16 points of 0.5 mm grid, near (-54.1, -46.2), (-54.1, -53.7), (55.9, -48.7) and (55.9, -51.2). Three fiducials on the rails of a panel are the other way.
10. **QFN:** U2 (BQ25798, 0.4 mm pitch) is on the board; PCBWay's page gives "0.25 mm fine pitch" and no QFN figure.
11. **Small passives:** 11 parts are 0402 (6 x 100 nF, 5 x 47 nF); PCBWay's FAQ gives a minimum of 100 pieces plus 50 for 0201 and 0402 parts, which they buy.

### Pack board (2 layers, 2 oz outer)

Before and after the change of 2026-12-05 (measured with pcbnew scripts and KiCad's check on the board files before and after; "standard" is PCBWay's capabilities page, 70 um outer row for track and space):

| Item | PCBWay standard | Before | After |
|---|---|---|---|
| Track width | at least 0.178 mm | 0.25 mm and over: no violation | 0.25 mm and over: no violation |
| Space | at least 0.203 mm | no violation (rule 0.21 mm; KiCad's check 0 errors) | no violation (same) |
| Via drill | at least 0.20 mm (0.30 preferred) | **3 vias at 0.15 mm** (PROT_DSG_G (16.6, 16.28), PROT_TS (21.7, 16.25), PACK- (9.35, 9.03)); 24 at 0.20, 47 at 0.30 | none below; 69 at 0.30, 5 at 0.20 |
| Via ring | at least 0.15 mm (no 2 oz figure); the board's rule 0.25 mm | 0.255 mm and over | 0.25 mm and over (0.275 on the 0.85 / 0.3 vias, 0.25 on the five 0.7 / 0.2) |
| Fiducials | three per assembled side | none | three on the top side (the only fitted side) |
| Assembly size | 50 x 100 mm | 56.5 x 22.3 mm: under | still under: panel by PCBWay (below) |

The 0.20 mm holes remain at PCBWay's lower limit (the tolerances page lists an extra charge below 0.30 mm), in the five places where a 0.85 mm pad did not fit (DRC clearance 0.14 to 0.206 mm against 0.21 mm): PACK- (9.35, 9.03) and (18.0, 14.3), PROT_TS (21.7, 16.25), PROT_DSG_G (16.6, 16.28) and (7.3, 16.75). No part, track or zone was moved. After: KiCad's check 0 errors, 0 unconnected; `check_pack.py` exit 0 (`PACK+` narrowest section 5.05 mm against its limit of 5.0 mm); R16 1.46 mm (centre) and 1.00 mm (body) from both MOSFET bodies, unchanged.
Fiducials (top): FID1 (36.0, 10.5), FID2 (41.5, 13.5), FID3 (48.0, 13.5), from the outline's top-left corner, y down; 1.0 mm copper, 2.0 mm mask opening, in the channel between the `OUT+` and `OUT-` copper. The earlier search (near 50.0, 4.0; 50.0, 19.0; 33.5, 10.5) is replaced: those places were in or next to the pours and the screw-head circle; the new places were checked by measurement (copper 1.38 mm or more from the centre, parts and silkscreen 2.10 mm or more, the screw-head circle 1.35 mm or more outside the opening, the edge 8.5 mm or more). A 2.5 mm high channel is all there is, so the three stand in a flat triangle.
The mask opening of 2.0 mm follows PCBWay's design page (no copper or silkscreen in a clear zone of at least twice the dot's radius); their assembly page says 1.7 mm opening. Which one the machine needs is not settled.

### Camera board (2 layers, 1 oz)

| Item | PCBWay standard | Before | After |
|---|---|---|---|
| Track width | at least 0.127 mm | 0.25 mm and over: no violation | same |
| Space | at least 0.152 mm | no violation (net classes 0.2 mm; 0 errors) | same |
| Via drill | at least 0.30 mm (the figure asked for this board; PCBWay's advanced table starts at 0.20 mm) | 15 at 0.30, 4 at 0.40: no violation | same |
| Via ring | at least 0.15 mm | 0.15 mm exactly on the 15 vias of 0.6 / 0.3 (at the limit, not below) | same |
| Fiducials | three per assembled side | none | three on each side |
| Assembly size | 50 x 100 mm | 30 x 26 mm: under | still under: panel by PCBWay (below) |

Nothing on this board was below PCBWay's standard figures; only the design rules in the project were set to them (track 0.127, space 0.152, ring 0.15, drill 0.30, written by `layout_camera.py`), the net classes keep 0.2 mm clearance. After: `layout_camera.py check` 0 problems (KiCad: 0 errors, 0 unconnected, 42 warnings as before).
Fiducials: top FID1 (26.5, 17.0), FID2 (28.0, 21.0), FID3 (26.5, 24.5); bottom FID4 (2.5, 18.0), FID5 (2.5, 24.0), FID6 (6.0, 24.0); from the outline's top-left corner, y down, both seen from the top. They are in the ground pour (the pour is held 1.05 mm from each centre). Top: the module covers most of the side, only a strip 2 mm wide at the lower right is free, so the three stand in a narrow triangle (1.5 mm wide, 7.5 mm high), not an L; two diagonal ones would do the same job, a third gives a check. Measured: copper 2.88 mm or more from the centres, parts and silkscreen 1.56 mm or more, the antenna circle (5 mm radius, taken as a keep-out) 1.44 mm or more outside the opening, the screw-head circles 1.80 mm or more.
U1 (the XIAO module) and J2 (JST PH, through hole) were hand-fitted for JLCPCB; both are in the PCBWay BOM marked "previously hand-fitted". The module is not a part PCBWay will have unless they quote it.

## Panels

Both boards are under the 50 x 100 mm minimum for machine assembly. What PCBWay's pages say (all under https://www.pcbway.com, read 2026-12-05; no page was signed in to and nothing was uploaded):

| Question | Answer | Page |
|---|---|---|
| Minimum board size for assembly, and the remedy | 50 x 100 mm; smaller boards "need to be panelized"; non-rectangular boards also | /pcb_prototype/PCB_assembly_Capabilities.html; /assembly-faq.html (Q13) |
| Who makes the panel | the customer's own panel, or PCBWay's design to the request; leave a message about the panel design with the order | /pcb_prototype/Panel_Requirements_for_Assembly.html |
| Single board upload, panel by PCBWay | the order form's board type has "Single pieces", "Panel by Customer" (the panel in the customer's Gerber) and "Panel by PCBWay" ("based on the Gerber files you provide, PCBWay will consider the best panelization ... to save costs"); for SMT orders PCBWay adds two break-away rails, switchable to "No" | /helpcenter/ordering_parameter_instruction/Board_type.html (dated 2024-06-14 in a search snippet) |
| Charge | "can provide the service to help you panel the single board for free"; no charge named on the other pages | /helpcenter/panel_issues/Instructions_and_methods_for_panel_PCB___FPC_flexible_PCB.html |
| Minimum assembly panel | 50 x 50 mm (maximum 330 x 530 mm) | /pcb_prototype/Panel_Requirements_for_Assembly.html |
| Rails | break-away rail at least 3 mm, process edges of 5, 6, 7, 8, 10 mm offered, on the two longer sides or all four; "mini edge rail width at PCBWay: 5 mm"; the assembly FAQ: rails are required when copper is under 3.5 mm from the edge or the boards are panelised, on the two longer parallel edges | /helpcenter/design_instruction/PCB_Panelization__Breakaway_Rails__Fiducial_Marks__Tooling_Holes.html; the panel page above; /assembly-faq.html (Q14) |
| Fiducials and tooling holes on the panel | assembly page: usually 3 fiducials per panel, 1.0 mm with a 1.7 mm mask opening, in the middle of the edge rails, usually 4 mounting holes; design page: 1.0 mm (up to 3.0), clear zone at least twice the radius with no copper or silkscreen, at least three in an L, each assembled side its own, fiducial edge at least 5 mm from the PCB edge, tooling holes generally 2 mm and not plated. Whether PCBWay adds them to a "Panel by PCBWay" panel: not stated | the two pages above |
| Fiducials on the single boards in a panel | "should ideally have fiducials"; may be left out if there is no space | design page above |
| V-cut | board spacing 0 or 3 mm; V-score continuous across the panel; clearance from copper 0.4 mm; hole to V-cut edge 1.0 mm; minimum V-cut panel 45 x 60 mm on the board size page, 75 x 75 mm on the panel methods page (the two pages disagree); PCBWay suggests tab routes for many different boards | panel methods page above; /helpcenter/ordering_parameter_instruction/Board_Size.html; /helpcenter/Engineering_Questions/the_spacing_requirement_from_hole_to_the_edge_of_board.html |
| Tab routing | spacing 1.6 mm (2 mm as the usual value in a forum answer); tab at least 2 mm wide (solid) or stamp holes of at least 0.45 mm (regular 0.55 to 0.6 mm), hole spacing 0.35 mm or more (other pages: 0.25 or 0.3 mm), five or six holes per tab; the panel connection piece not under 1.5 mm; no size requirement for stamp-hole or tab-route panels; a panel file without stamp holes fails their review | panel methods page; Board_Size page; /helpcenter/panel_issues/The_tab_route_is_smaller_than_1_6mm.html; /helpcenter/panel_issues/There_is_no_stamp_holes_on_tab_routing.html |
| Parts near the edge or a V-cut | layout guide: component body to board edge at least 0.5 mm, component to V-cut 0.5 to 1.0 mm, pad to V-cut 0.3 mm, trace to board edge 0.5 mm; no tab-route figure found | /blog/PCB_Design_Layout/PCB_Layout_Best_Practices_for_Improved_Performance_and_Manufacturability_1d7f7e2e.html |

**Route chosen: (a), PCBWay panelises from the single-board files.** Why: PCBWay's pages offer exactly this, free, with rails added for assembly; the customer's work is one board-type choice and a remark. A customer-made panel (route b) would put a Gerber set of ours in front of a review that is strict about tab gaps, stamp holes, rail fiducials and tooling holes (their help pages list each as a reason to fail a file), with their rail and fiducial values disagreeing between pages (1.7 against 2.0 mm opening, 3 against 5 mm rails, 3 or 4 fiducials). No panel set is written by the scripts; the boards carry their own fiducials, so the machine has marks even if PCBWay adds none to the rails. The order steps are in each README.
Not established: that "Panel by PCBWay" is offered on the assembly quote form in this wording (the help page is for the board order form; the quote forms were not opened), that PCBWay adds rail fiducials and tooling holes themselves (the remark asks), the panel size and number of boards they would choose, the rail width they would use, and whether stamp holes at the board edge are acceptable where the copper comes to 0.3 mm of the edge (pack: the `OUT-` and `PACK-` copper; camera: the ground pours on both layers).
Parts closer to an edge than PCBWay's stated distances (measured on the board files; body is the footprint's fab box, pad the copper): pack: no surface-mount part under 0.5 mm; Q1 and Q2 (CSD17581Q5A) 0.70 mm from the bottom edge, pads 0.94 mm (inside the 0.5 to 1.0 mm V-cut range); wire pads (hand-soldered) C1, C2, S-, S+ 0.40 mm body and 0.35 mm copper from the top edge, B-, OUT-, OUT+ 0.9 mm. Camera: J2 (through hole) 0.32 mm from the top edge, under 0.5 mm; J1 courtyard 0.46 mm (body 1.10 mm, pads 0.95 mm); the module U1 flush with the left edge by design (USB-C shell) and its pads 0.76 mm from the bottom edge; test pads TP2, TP4 0.85 mm; the mounting hole H1 0.9 mm from the top edge (1.0 mm needed for a V-cut). So both boards ask for tab routing, with the tabs on the edges that carry least (pack: the short edges at mid height; camera: the right edge).

## Not established

- The centroid file's origin, rotation convention and bottom-side convention on PCBWay's side; the files use KiCad's own (origin at the Gerber origin, rotation counter-clockwise as KiCad writes it, bottom parts not mirrored). The rotations are to be confirmed in PCBWay's review.
- How PCBWay wants an unfitted or customer-supplied part marked in the BOM; the BOM carries a "PCBWay to fit" column and a "Previously hand-fitted" column, and a note to PCBWay is the safe way.
- The order form's wording for filled vias, the extra cost and the lead time of via-in-pad, whether 0.20 and 0.30 mm holes can be resin filled and capped, their 6-layer-specific track figures, the current stackup table, whether fiducials and a 5 mm tooling edge are mandatory, and whether a 0.4 mm QFN is within their assembly range. Ask PCBWay before ordering.
- Copper-to-edge, hole-to-hole, mask and silkscreen limits of PCBWay were not read; only the rows above were checked.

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

Measured with KiCad's design-rule check (rules tightened to PCBWay's figures, on copies of the boards), with pcbnew scripts for track widths, via sizes and vias in pads, and a free-space search for fiducials. Coordinates are in the Gerber and drill origin of each board (the main board's is the robot origin; the pack and camera boards' is the top-left corner of the outline, y down in KiCad, y up in the centroid files). Copper was not changed.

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

1. Tracks (at least 0.25 mm), spacing (at least 0.225 mm; no violation at 0.203 mm, the 8 mil of the 70 um row) and the annular ring (at least 0.255 mm) meet PCBWay's 2 oz figures.
2. **Drill:** three vias have a 0.15 mm hole (0.66 mm pad): PROT_DSG_G at (16.6, 16.28), PROT_TS at (21.7, 16.25), PACK- at (9.35, 9.03). 0.15 mm is PCBWay's standard minimum, but below the 0.20 mm of the advanced table and in the range with an extra charge; with 2 oz plating on a 1.6 mm board this is the hole to ask about (aspect ratio about 10:1).
3. **Assembly size:** 56.5 x 22.3 mm is under the 50 x 100 mm minimum: panel needed.
4. **Fiducials:** none. A free-space search (2 mm clear, 1.5 mm from the edge) found spots near (50.0, 4.0), (50.0, 19.0) and (33.5, 10.5) (only 124 grid points qualify); top side only is fitted.

### Camera board (2 layers, 1 oz)

1. Tracks (at least 0.25 mm), spacing (no violation at 0.152 mm), annular ring (0.15 mm exactly on the 0.6 / 0.3 vias, at the limit) and drill (at least 0.3 mm) meet PCBWay's 1 oz figures.
2. **Assembly size:** 30 x 26 mm is under 50 x 100 mm: panel needed.
3. **Fiducials:** none. Both sides are fitted (10 parts underneath, 3 on top). The free-space search found only the lower right: (28.5, 24.5), (28.5, 17.5), (25.5, 24.5), (25.5, 17.5) (105 grid points qualify); the module covers most of the top.
4. U1 (the XIAO module) and J2 (JST PH, through hole) were hand-fitted for JLCPCB; both are in the PCBWay BOM marked "previously hand-fitted". The module is not a part PCBWay will have unless they quote it.

## Not established

- The centroid file's origin, rotation convention and bottom-side convention on PCBWay's side; the files use KiCad's own (origin at the Gerber origin, rotation counter-clockwise as KiCad writes it, bottom parts not mirrored). The rotations are to be confirmed in PCBWay's review.
- How PCBWay wants an unfitted or customer-supplied part marked in the BOM; the BOM carries a "PCBWay to fit" column and a "Previously hand-fitted" column, and a note to PCBWay is the safe way.
- The order form's wording for filled vias, the extra cost and the lead time of via-in-pad, whether 0.20 and 0.30 mm holes can be resin filled and capped, their 6-layer-specific track figures, the current stackup table, whether fiducials and a 5 mm tooling edge are mandatory, and whether a 0.4 mm QFN is within their assembly range. Ask PCBWay before ordering.
- Copper-to-edge, hole-to-hole, mask and silkscreen limits of PCBWay were not read; only the rows above were checked.

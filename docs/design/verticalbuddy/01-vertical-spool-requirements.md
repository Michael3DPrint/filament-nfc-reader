# VerticalBuddy: requirements and validation

Status: draft for owner review. No model, firmware or hardware has been changed. Every number below says how it was established: **measured** (from the 3MF meshes), **sourced** (a named web page), **calculated** (arithmetic shown, inputs sourced or assumed) or **assumed** (needs the owner or a caliper).

## 1. Summary

The goal is to join the existing ES3C40P display and PN532 build to a SpoolBuddy-style scale, with the spool standing upright on its rim, no wider than 5 in (127 mm), and placeable centered, left or right of the screen.

It fits, with three consequences the owner should accept or change before any modeling starts:

1. **The three positions differ by about 23 mm, not by a lot.** Within the existing 125.8 mm case width, a 70 mm spool plus its guide wall and the reader pocket leaves 22.9 mm of travel to one side and 15.9 mm to the other. Offsets of about 20 mm left and right of center are the realistic range at the 5 in cap (section 5.3).
2. **The scale cannot reuse SpoolBuddy's scale case.** SpoolBuddy uses a 5 kg cell and an NAU7802 on a single beam channel. The owner is buying a 5 kg bar cell (AITRIP 5 kg kit with HX711 boards), the same cell class, but the case channel, spool plate and mounting were drawn for a different cell and a flat spool. Only the footprint and the idea carry over (section 4).
3. **The unit grows to about 261 mm deep and 229.7 mm tall.** The 200 mm spool must clear the strap of the new arm, which puts the spool center 161 mm from the front (calculated in `03-model-notes.md`, from the measured body and the modeled parts). The brief limits width only, so depth and height need an owner decision (Q3); the working assumption of 320 mm deep and 230 mm tall holds, with 0.3 mm to spare on height.

The first mockup (`vertical-spool-mockup.png`) shows the 263 mm concept and is superseded by the model previews in `cad/`.

Recommended concept (section 5): a low scale base behind the body, joined by the extended NFC arm (tray on the pillar, strap down the rear face, floor under the base). One 5 kg bar cell sits along the depth axis with its fixed end on the base and its free end carrying a platform with two rim cradles, two side guides and a reader pocket on the inboard guide. Weight goes through the cell to the base and its feet on the desk, not through the arm's dovetail.

## 2. Sources and what was not checked

| Source | Used for | Checked how |
|---|---|---|
| `8199709a-SpoolBuddy.3mf` (owner upload) | SpoolBuddy part sizes and plate names | Mesh bounding boxes read from the 3MF; item heights cross-checked against plate placement |
| `filament-selector-case_rigid-parts.3mf` and `cad/reader-case/README.md` | Existing case part sizes, joints, screws | Mesh bounding boxes; README text |
| `firmware/filament-selector.yaml`, `docs/reference/bom-verticalbuddy.md`, `CLAUDE.md` | Pins in use, hard rules, parts | Read in full where cited |
| Bambuddy wiki, SpoolBuddy assembly page | How the original scale mounts | Read; it gives no dimensions |
| MakerWorld SpoolBuddy listing and README mirror | Original BOM (5 kg cell, NAU7802, PN5180) | Search excerpts |
| Bambu forum and 3D-Fuel support page | Spool size: about 200 mm OD, 67 to 68 mm wide, 52 to 55 mm bore | Search excerpts |
| manuals.plus NEXTION 4-cell kit page | Earlier kit, now dropped | Not used for the single-cell design |
| Owner's cell listing images (AITRIP 5 kg load cell and HX711 kit) | Cell spec table and wiring | Read from the four product images the owner sent: 5 kg, 1.0 +/- 0.1 mV/V, 1000 ohm, 75 x 12.7 x 12.7 mm, red/black = input, green/white = output. Thread size of the mounting holes is not stated |
| `Spool.3mf` (owner upload, "Slim spool holder") | Cradle shape the owner wants | Mesh read: 6.0 x 69.2 x 5.6 mm, concave top fitted to R = 100 mm |

**Not checked:** the cell itself (nothing is in hand yet, so the spec is the seller's table from the owner's images), the mounting hole thread and spacing, deflection under load, free GPIOs on the ES3C40P, the assembled position of the arm on the pillar (the 3MF files hold parts in print orientation, not assembled), where the RFID tag sits on the owner's spools, and anything on the printer or on Bambuddy and Spoolman (hard rule 1 in `CLAUDE.md` forbids writes).

## 3. Inventory of existing parts

| Part | Source file | Size, mm (measured) | Role here |
|---|---|---|---|
| Case_Body | owner case | 125.8 x 110.6 x 79.9 | **Reused unchanged, owner requirement (no reprint).** Measured from section cuts of the mesh: 4 mm base plate 111 mm deep; tilted screen wall rising from 20 mm to about 52 mm from the front; pillar of two 6 mm walls about 28 mm apart, top about 57 mm above the desk, rear face about 67 mm from the front; a flat 4 mm rear shelf behind the pillar; four 9 mm foot recesses |
| Faceplate | owner case | 119.9 x 86.0 x 17.2 | Reused unchanged |
| NFC_Arm | owner case | 65.0 x 59.8 x 18.0 | **Replaced** by the new arm (reprint is expected and allowed). Its rail interface stays the same |
| NFC_Top_Lid | owner case | 62.8 x 50.0 x 10.0 | Reused or reshaped for the new reader pocket |
| Spine_Cover | owner case | 29.8 x 49.8 x 3.0 | Reused unchanged |
| case_part_2_scale | SpoolBuddy | 120.4 x 104.4 x 28.8 | Reference only: its channel was drawn for a different cell and spool plate |
| spool_holder (dish) | SpoolBuddy | Y extent 200 mm; X extent 304 mm in the mesh, cause not identified | Replaced: it holds a spool flat |
| spool_stopper | SpoolBuddy | 128.0 x 25.0 x 16.0 | Candidate rim cradle. Fitted arc radius is 94 mm (calculated from chord 128 and rise 25), close to a 100 mm spool flange radius |
| Display, Pi back cover, case cover, case part 1 | SpoolBuddy | various | Not used: the owner's display and body replace them |

The owner's arm already holds a PN532 between two 2.5 mm stops, takes a snap-in lid, and slides onto the body pillar on two dovetail rails with one M3 x 6 screw (README, sourced from the owner's text; the README says the hooks, grooves, rails and stops were not measured).

## 4. Requirements

IDs are stable so tests and later design documents can cite them. "Verify" says how each is proven.

### 4.1 Mechanical

| ID | Requirement | Verify |
|---|---|---|
| M-01 | Spool stands upright on its rim, axis horizontal, flanges facing left and right. No hub or axle. | Visual in CAD; real spool test |
| M-02 | Overall width of every printed part and every assembled variant is at most 127 mm (5.0 in). Target at most 125.8 mm, the body width. | Bounding box of each exported part and of the assembly |
| M-03 | Spool position is selectable: centered on the screen, offset left, or offset right. Default offset target 20 mm. See Q2 for build-time versus adjustable. | Assembly check per variant |
| M-04 | Holds a spool of 1.5 kg maximum, 200 to 202 mm flange diameter, 67 to 70 mm wide, 52 to 55 mm bore. Empty and full spools both seat correctly. | Seat test with an empty and a full spool |
| M-05 | Rim contact is under the flanges (two narrow bands), not under the filament, because winding diameter changes from about 200 mm down to the core. | CAD check at winding diameters 200, 150 and 90 mm |
| M-06 | Side guides keep the spool within 2 mm of center per side and prevent it tipping sideways. Spool lifts straight out with one hand. | Tilt and lift test |
| M-07 | All spool weight passes through the cell to the base and its feet on the desk. Weight must not pass through the arm's dovetail rails or the M3 x 6 screw. | Design review of the load path; deflection check of the body |
| M-08 | Only the platform touches the spool and the cell's free end. No part of the case body, no base-mounted guide and no cable may bridge the cell. | Zero-shift test: tap the body and watch the reading |
| M-09 | The cell is bolted at one end to a raised pad on the base and at the other end to the platform, with the load arrow on the cell label pointing down. The free end and the platform have at least 1 mm of clearance to everything fixed, and a hard stop limits travel so a 5 kg cell cannot be overloaded by hand pressure (stop gap to be set from the cell's deflection, not yet known). | Measure deflection with a known weight; CAD clearance check |
| M-10 | Unit does not tip at 1.5 kg spool plus platform (about 1.65 kg) with the spool placed fully offset. Tip margin at least 2x. | Calculation, then a push test |
| M-11 | Reader face sits at most 10 mm from the flange face, behind a front skin of at most 1.5 mm, centered at the height of the tag path. Tag path radius to be measured (G-02). | Read test with real spools |
| M-12 | Depth and height limits: none stated. Working assumption: at most 320 mm deep and 230 mm tall, which is what the geometry in section 5.5 needs. See Q3. | Owner confirms |
| M-15 | Two cradles, one under each flange, each a concave R = 100 mm arc about 6 mm wide and 60 to 70 mm long with end lips, matching the owner's Slim spool holder (measured: 6.0 x 69.2 x 5.6 mm, arc 4.6 mm deep over a 60 mm chord, 1.0 mm floor under the arc). The arc stops the spool rolling; the side guides stop it tipping. | Seat test with an empty and a full spool |
| M-16 | Metal washers under every screw head that clamps the cell, and a metal spacer or washer stack between the cell and the platform at the free end. No printed spacer in the load path, because printed parts creep. | Zero drift over a 24 hour tare-free soak with a fixed load |
| M-17 | The overload stop is an adjustable M3 screw threaded into a heat-set insert in the platform, set after the cell's deflection is measured. The insert is not in the load path. | Gap measured with a feeler gauge at assembly |
| M-18 | The existing body, faceplate, spine cover and display board are used exactly as they are: no reprint, no drilling, no glue. The new arm attaches only through the existing dovetail rails and the existing M3 x 6 screw hole. It must not block the display board's USB-C port or the spine cover opening, and it must come off again without damage to the body. | Test fit on the real body; check for port access and cover fit |
| M-14 | The arm's link to the base passes below the spool's lower arc and behind the body, never through the spool's circle. Spool center is at least 5 mm beyond the clearance point in section 5.5. | CAD interference check with a 200 mm spool |
| M-13 | Parts print in PLA or PETG with the existing 0.4 mm, 0.20 mm, no-support profile, each within the printer bed. Cell-bearing parts use PETG for lower creep (assumption, sourced from the SpoolBuddy listing recommending PETG). | Slice check |

### 4.2 Electrical

| ID | Requirement | Verify |
|---|---|---|
| E-01 | One 5 kg bar cell and one HX711 from the kit. HX711 powered from the 3.3 V rail so DT and SCK are 3.3 V safe. Excitation is then 3.3 V instead of the recommended 5 V; output scales with it (section 5.4). | Bench check with a multimeter |
| E-02 | HX711 uses two free GPIOs plus 3.3 V and GND, chosen from pins that are free on the ES3C40P and do not clash with display SPI (GPIO10 to 13, 45, 46), touch (GPIO17) and I2C (GPIO15, 16). | Read the vendor schematic (G-06) |
| E-03 | PN532 stays on the I2C socket. Its cable moves with the platform, so it must be slack and light and must not load the cells. | Zero-shift test with the cable flexed |
| E-04 | Cell wires to the HX711: red to E+, black to E-, green to A+, white to A-, from the listing image. The board silk order is E+, E-, A-, A+, so match by label, not by position. The spare HX711 and cell in the 2-set kit stay spare. | Compare to the listing figure; swap A+ and A- if the reading falls when weight is added |
| E-05 | Added current draw stays within the existing USB-C 5 V supply. HX711 is about 1.5 mA (assumed from the datasheet, not read here). | Measure total current |

### 4.3 Firmware (ESPHome)

| ID | Requirement | Verify |
|---|---|---|
| S-01 | Weight shown on the existing screen, in grams, with tare. | Mock reading in a local fake |
| S-02 | Use ESPHome's built-in `hx711` sensor with a two-point calibration, no external library. This is the plan to confirm during the design step, because component options were not read here. | `esphome config` |
| S-03 | Scope of weight: display only, or also written to Spoolman. Decided 2026-11-22: written, directly with Spoolman's measure call (`02`, section 5.4). A write to the owner's servers is never made as a test (`CLAUDE.md` rule 1). | Local mock server |
| S-04 | Follows the repository rules: a design file `docs/design/NN-name.md` before code, `scripts/check.sh` green, docs updated everywhere a fact appears, README keys and API paths documented. | `scripts/check.sh` |

### 4.4 Print, assembly and documents

| ID | Requirement | Verify |
|---|---|---|
| P-01 | One parametric script generates the three position variants so dimensions stay in one place. | Re-run, compare bounding boxes |
| P-02 | Owner preference: M3 screws only, since the owner has a stock of them. Every joint in the printed parts uses M3, and any heat-set insert is M3. The exception is the cell mount: the cell's tapped hole size is not stated (G-05), so the cell takes M3 only if its holes measure M3. Otherwise four screws of the cell's own size are bought, or an M3 bolt and nut is used through the holes as a fallback (not tested). | Measure the cell; BOM check |
| P-03 | `docs/reference/bom-verticalbuddy.md`, `cad/reader-case/README.md`, the wiring diagram and the assembly notes are updated together. | Standards check |
| P-04 | Licensing of every reused part is checked before anything derived is published. SpoolBuddy: the MakerWorld text says open source but no license was read. Slim spool holder (`Spool.3mf`): the file metadata says Standard Digital File License, designer Mika Htg, so the mesh is not copied into this repository. The cradle is modeled from scratch using the measured R100 mm arc. | Read the licenses; no third-party mesh in the repository |

## 5. Concept and validation

### 5.1 Parts

| New or changed part | What it does |
|---|---|
| New arm (replaces NFC_Arm) | One printed part that mates with the existing pillar rails exactly: a short tray on the pillar top, a strap down the pillar's rear face, a bridge that clears the rear shelf by 1 mm, and a floor beyond the body with its own desk feet. Carries the reader cable and the HX711. Attaches only through the existing rails and the existing M3 x 6 screw hole, with no change to the body |
| Scale base | Rigid tray with a raised pad for the cell's fixed end, rear feet, side lips, overload stops and a cable channel |
| Platform | Bolted to the cell's free end, carries two cradles in the style of the owner's Slim spool holder (R100 mm arc), two side guides, and a reader pocket in the inboard guide |
| Reader pocket and lid | Holds the PN532 flat against the inboard guide, antenna side toward the spool |
| Overload stops | Printed ribs limiting platform travel to about 1 mm |

Reused unchanged: Case_Body, Faceplate, Spine_Cover and the display board.

### 5.2 Load path

Weight goes platform, cell, base, rear feet, desk. The arm carries only the base's location and the reader cable.

Why it matters: a cantilever would put roughly 1.3 N·m on the dovetail (calculated: 1.65 kg x 9.81 m/s2 x 0.08 m). The body is a light printed shell on four small recesses meant for stick-on feet, and the dovetail is held by one M3 x 6 screw. The README does not rate either for this load, and nothing was tested.

### 5.3 Width budget, calculated

| Item | mm |
|---|---|
| Spool width, design maximum (Bambu spec 67 to 68; one third-party refill 69.2) | 70.0 |
| Clearance, each side | 2.0 |
| Guide wall, non-reader side | 3.0 |
| Reader side: wall, 6 mm pocket for the PN532, 1.5 mm front skin | 10.0 |
| **Half width, non-reader side** (35 + 2 + 3) | **40.0** |
| **Half width, reader side** (35 + 2 + 10) | **47.0** |
| Half width of body | 62.9 |
| **Spare to the 125.8 mm envelope** | 22.9 non-reader side, 15.9 reader side |

Reading: with the reader on the inboard side, the spool can sit up to 22.9 mm off center in either direction (mirrored variants). With a fixed reader side the symmetric limit is 15.9 mm. Offsets beyond that need a wider cap, a thinner reader pocket or a narrower spool.

Cell footprint: the 5 kg bar is 12.7 mm wide, so it does not affect the width limits above (the earlier four-cell layout would have; that gap is closed).

### 5.4 Signal and resolution, calculated

Inputs: cell spec read from the owner's listing images (5 kg, 1.0 mV/V, 1000 ohm). HX711 gain 128 on 3.3 V, so the input range is about +/-12.9 mV. HX711 input noise 50 nV RMS at 10 samples per second is from memory and not checked.

| Quantity | Value |
|---|---|
| Full-scale output at 3.3 V excitation | 3.3 mV at 5 kg, so 0.66 µV per gram |
| ADC counts per gram | about 430 |
| 10 g change | about 4,300 counts |
| One-sample noise | about 32 counts, which is about 0.08 g |
| Cell zero offset (spec -0.15 mV/V) | about -0.5 mV, well inside the HX711 range; removed by tare |
| Load at the platform (about 1.65 kg of spool, platform and reader) | about 1.1 mV, one third of full scale |

The converter is not the limit. The cell is. From the listing: non-linearity, hysteresis and repeatability are 0.03% of full scale each (1.5 g each), corner load error 0.05% (2.5 g), creep 0.05% in 3 minutes (2.5 g), and zero drift 0.3% per 10 degrees C (15 g per 10 degrees C).

So what: a 10 g change is easy, with several times margin. Expect about 1 to 3 g of real uncertainty, and tare before each weighing because temperature moves the zero more than anything else. A reading good to 0.1 g is not realistic with this cell, although the converter noise alone would allow it.

### 5.5 Clearance and footprint, calculated

**Superseded by `03-model-notes.md`.** The numbers below were the first estimate, made before the arm was modeled. The model changed the strap position (3.5 mm behind the pillar to clear the spine cover), removed the tall side lips from the tray, and moved the stack one millimeter up. Current figures: spool center 161 mm from the front and 129.7 mm high, unit 261 mm deep and 229.7 mm tall.

Inputs, all read from section cuts of the owner's Case_Body mesh (plots, about 1 mm accuracy): pillar top about 57 mm above the desk, its rear face about 67 mm from the front of the base; screen wall top about 75 mm high at about 52 mm from the front; flat rear shelf 4 mm thick from the pillar to the rear edge at 111 mm. The existing NFC_Arm is 18 mm tall, so the new tray top is about 75 mm high. Strap 6 mm thick on the pillar's rear face, so its outer face is about 73 mm from the front. Spool flange radius 100 mm; spool center 128.7 mm above the desk (100 mm radius plus 28.7 mm for floor 8, cell 12.7, gap 1, platform 6 and the 1 mm cradle floor; cell height from the listing, cradle floor measured, the rest assumed).

At 75 mm height the circle is 53.7 mm below its center, so its front edge is sqrt(100^2 - 53.7^2) = 84.3 mm ahead of the center. To clear the strap by 5 mm the center sits at 73.3 + 84.3 + 5 = 162.6 mm, rounded to 163 mm. Rear of the spool is then 263 mm from the front. Total height is about 128.7 + 100 = 229 mm. The circle's leftmost point is then 63 mm from the front, above the pillar and the screen, which are lower.

Why the floor does not sit on the body: the rear shelf is a 4 mm plate held up by four small foot recesses, and it was not designed to carry a spool. The floor therefore starts beyond the body's rear edge (111 mm) with its own desk feet, and a bridge connects it to the strap while clearing the shelf by about 1 mm.

### 5.6 Cell choice

Decision (owner, 2026-11-22): one AITRIP 5 kg bar cell from the 2-set kit. The cell is a full bridge with four wires, so it connects to the HX711 directly, with no resistors and no other cells. The second cell and second HX711 are spares. This replaces the earlier four-cell and two-cell options, which were dropped because they came from a different kit.

Mechanics that follow from a bar cell (design rules, not yet tested):

1. One end is fixed to a raised pad on the base. The other end carries the platform, with the label arrow pointing down.
2. The cell lies along the depth axis, and its free-end holes sit under the spool's center of gravity, so the spool load acts where the cell expects it.
3. Everything else keeps at least 1 mm away from the free end and the platform, and a stop limits travel.
4. The cell's own corner load error is 2.5 g on the listing, which sets how much the spool may shift without changing the reading.

## 6. Gaps and risks

| ID | Gap or risk | Impact | Proposed resolution |
|---|---|---|---|
| G-01 | "Vertical" read as upright on the rim, axis horizontal. Not confirmed. | Wrong geometry if the owner meant a horizontal spindle | Q1 |
| G-02 | Owner said 2026-11-22: the tag is on the flange face near the rim. A spool standing on its rim rotates the tag away from a fixed reader. | The spool must be turned until the tag is within about 22 degrees of straight down (calculated in `02`, section 5.6, with the tag radius revised to 80 mm in `03-model-notes.md`; the read window is assumed) | Read test with a real spool |
| G-03 | SpoolBuddy reads Bambu tags with a PN5180 (ISO 15693 per its README); the PN532 does not. The existing build reads NTAG stickers by UID. | Factory Bambu tags may not scan | Keep scope to the stickers, or confirm factory tag type |
| G-04 | Scale parts differ from SpoolBuddy (HX711 here, NAU7802 there). Same 5 kg bar-cell class. | No reuse of the scale case; new mounting | Section 5.1 |
| G-05 | The cell's mounting hole thread (M4 or M5) and hole spacing are not stated in the listing images. A forum-sourced seller note says some 5 kg cells ship with two M5 and two M4 holes and others with four M4. | Mount geometry cannot be fixed | Measure the cell on arrival, then freeze the mount |
| G-06 | The vendor manual names IO2, IO3, IO14 and IO21 as idle, but the socket and pin order are not confirmed (`02`, G-21). | Firmware cannot be wired until confirmed | Read the vendor schematic |
| G-07 | Body shape is now measured, but the rail profile on the pillar top and the M3 pilot hole position are not yet extracted, so the new tray cannot be sized. | Cannot finish the arm | Measure the rails from the mesh or the printed body, using a caliper on the real part |
| G-08 | Zero drift with temperature: the listing gives 0.3% of full scale per 10 degrees C, which is 15 g per 10 degrees C on a 5 kg cell. | Reading wanders between tares | Tare before each weighing; keep the unit out of drafts and sun (section 5.4) |
| G-09 | Tilting spool, spool wobble and PLA creep under load. | Slow drift, tare errors | PETG cell-bearing parts, tare on demand, 40 mm minimum guide height (to validate) |
| G-10 | Cable stiffness and the reader mass shift the zero. | Weight jumps when the cable moves | Slack service loop, reader on the platform side, zero-shift test |
| G-11 | Depth about 261 mm and height about 229.7 mm were not requested but follow from a 200 mm spool and the modeled arm (`03-model-notes.md`). | May not fit the desk or shelf | Q3 |
| G-16 | Closed: cell footprint no longer matters with a single 12.7 mm wide bar. | None | Closed |
| G-17 | Flange thickness and flange-to-flange spacing at the rim are unknown, so cradle placement at about 31.5 mm either side of center is a first guess. | Cradle may miss the flange | Measure a real spool |
| G-15 | Closed: the body's side profile was measured from section cuts of the mesh (section 5.5). Heights are within about 1 mm, read from plots. | None | Closed |
| G-12 | Closed in part: Spoolman has `PUT /api/v1/spool/{id}/measure` (`02`, section 5.4). Bambuddy was not checked, and the measure code path for an unknown empty weight was not visible (`02`, G-22). | Save may fail for spools without an empty weight | `02`, G-22 |
| G-13 | Resolved: design documents and all other project files live in `VerticalBuddy` (owner, 2026-11-22). Rules and checks still come from `filament-nfc-reader`. | None | Closed |
| G-14 | No test counts or measured prints exist for any new part. | Overclaim risk | Report only what was measured, as the repository rules require |

## 7. Open questions for the owner

1. **Q1.** Answered 2026-11-22: the spool stands upright on its rim, axis horizontal, with a holder or rest to keep it from moving (section 5.1).
2. **Q2.** Is left, center or right chosen when printing and assembling, or should one unit let you move the spool day to day?
3. **Q3.** Any limit on depth, height or desk footprint? Working assumption: 320 mm deep, 230 mm tall.
4. **Q4.** Partly answered 2026-11-22: weight is written to Spoolman (`02`, section 5.4). Accuracy target still open: about 2 g or closer to 0.1 g? The cell supports about 1 to 3 g (section 5.4).
5. **Q5.** Answered 2026-11-22: one AITRIP 5 kg bar cell (kit with HX711), section 5.6.
6. **Q6.** Answered 2026-11-22: `VerticalBuddy` holds the design documents and everything else.
7. **Q7.** Answered 2026-11-22: Bambu, Polymaker, Sunlu, Giantarm, Flashforge and Creality spools. Each needs its width and empty weight measured (`02`, G-24 and G-25).
8. **Q8.** Is the reader allowed on the inboard side in the left and right variants (mirrored parts)?

## 8. Plan and acceptance

1. **Measure:** the cell on arrival (hole thread and spacing, deflection under a known weight), GPIO map, pillar and rail profile, tag position. Close G-02, G-05, G-06, G-07.
2. **Design file:** `docs/design/NN-vertical-spool.md` with the chosen answers above.
3. **Model:** one parametric script, three variants, bounding-box check against M-02.
4. **Firmware:** `hx711` sensor, calibration, display line, mock tests.
5. **Print and test:** seat a real empty and full spool, zero-shift test, read test, tip test.

Done means every M, E, S and P row above has its "Verify" step recorded, and `scripts/check.sh` is green. The firmware, display, NFC and cell readings stay unproven until the owner flashes and tries them.

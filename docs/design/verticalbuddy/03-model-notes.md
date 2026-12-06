# VerticalBuddy: model notes (draft 1)

Status: draft for owner review. The parts are modeled and checked against the owner's case mesh. Nothing has been sliced, printed or flashed. The owner's Case_Body, Faceplate and Spine_Cover are read, never changed. Every number says how it was established: **measured** (from the case mesh), **sourced**, **calculated**, **assumed**.

## 1. Summary

Five new printed parts per spool position, fifteen files in all, plus a fit-test print, and no change to the owner's body. Two of the five are small plates that carry the estimated cell hole pattern:

| Part | What it is | Files |
|---|---|---|
| Arm_Floor | One piece: the owner's own arm plate (same dovetail groove and screw hole), a two-leg strap down behind the pillar, a bridge over the rear shelf, and a floor with the cell pad, stop-screw boss, HX711 tray and four foot recesses | `Arm_Floor_center/left/right.stl` |
| Cradle_Platform | Plate that rests on the free end of the load cell, two R100 cradles, two side guides, and the reader pocket on one guide | `Cradle_Platform_center/left/right.stl` |
| Reader_Lid | Cap for the reader pocket, two M3 screws | `Reader_Lid_center/left/right.stl` |
| Cell_Pad_Plate | 18.2 x 26.4 x 4 mm plate in a seat on the arm floor pad. Carries the fixed-end hole pattern. The cell rests only on this plate | `Cell_Pad_Plate_center/left/right.stl` (same part, moved in x) |
| Cell_Clamp_Plate | 20 x 24 x 6 mm plate in a recess in the top of the platform. Carries the free-end hole pattern and the head counterbores | `Cell_Clamp_Plate_center/left/right.stl` (same part, moved in x) |
| Cell_Fit_Test | Not part of the build. A short print that checks the estimated hole pattern against the real cell before the real parts are printed | `Cell_Fit_Test.stl`, made by `cad/verticalbuddy/src/fit_test_plate.py` |

So what: the cell's hole pattern is an estimate, and only the two small plates depend on it. If the estimate is wrong, reprint those plates; the arm floor and the platform have windows that clear the bolts wherever the holes turn out to be.

So what: the arm plate is the owner's existing plate geometry, so the proven joint stays as it is. The model changes everything behind the strap and nothing in front of it.

Results of the checks (section 5): width 125.8 mm in every variant, no part overlaps the spool, the body or another part, the arm slides on from the rear without hitting the body, and a support-chain check finds nothing floating. The first mockup is superseded. Unit size is 258 mm deep and 233.2 mm tall.

The first previews showed the platform with nothing visibly under it, because the load cell was not drawn. The cell, the PN532 board and the HX711 board are now modeled as reference parts (`cad/verticalbuddy/src/ref/`, not printed) and the check in section 5 proves each one is supported.

## 2. Sources and what was not checked

| Source | Used for | Checked how |
|---|---|---|
| `filament-selector-case_rigid-parts.3mf` (owner's repo) | Body, arm, lid and spine cover geometry | Meshes read and sectioned; the joint position found by an interference scan |
| `01-vertical-spool-requirements.md` and `02-firmware-and-spoolman.md` | Spool, cell and reader requirements | Cited by ID |
| Seller table for the 5 kg cell (owner's images) | Cell size 75 x 12.7 x 12.7 | Read in `01` |

**Not checked:** how a printed part behaves (strength, warp, tolerances), the real thread and spacing of the cell's mounting holes (spacing estimated from the seller photo, 4.8 mm from the end and 10.4 mm pitch, +/-0.5 mm; thread not stated), the PN532 board size (assumed; the HX711 size, 34 x 20.5 mm, is from the seller diagram), the cable route, USB-C access, supports and orientation in a slicer, and whether the joint fits the owner's printed body (the mesh fits; the print was not measured).

## 3. How the arm joint was found

The owner's old arm mesh and body mesh have no stated assembly pose. An interference scan placed the arm on the pillar: with the arm moved 21.45 mm toward the rear and 25.81 mm up from its mesh origin, the arm and body overlap by 0.1 mm^3 or less (surfaces touching), and moving it any farther forward makes the overlap grow, so the groove stops against the ridge. Four facts agree:

- the pillar top carries a dovetail ridge on each wall at x = +/-18.0 mm, 1.5 mm tall, 3.4 mm neck and 5.8 mm head, 16.75 mm long (measured);
- the old arm groove is 4.0 mm at the opening and 6.4 mm wide inside, which is 0.3 mm clearance per side (measured);
- the body's M3 pilot hole (2.5 mm, x = +18, 64.5 mm from the front) lines up with the arm's 3.8 mm screw hole at that pose (measured);
- the arm plate underside lands exactly on the pillar top at 56.81 mm above the desk (measured).

This closes G-07.

## 4. Design

Frame: x lateral (0 = body center), depth from the front of the body, height above the desk.

| Item | Value | Basis |
|---|---|---|
| Pillar top, rear face | 56.81 mm high, 67.8 mm from the front | Measured |
| Strap front and rear faces | 71.3 and 77.3 mm from the front | Assumed: 3.5 mm clear of a 3 mm spine cover (cover thickness from the mesh, mounting pose not known) |
| Strap | Two legs, x = 17.5 to 32.5 each side; the center stays open so the spine cover can be reached | Design |
| Bridge | 5 to 13 mm high, 1 mm above the 4 mm shelf | Measured shelf, 1 mm by design |
| Floor | 112 to 246 mm from the front, 5 mm thick, 125.8 mm wide | The shelf ends at 110.6 mm (measured) |
| Cell | 75 x 12.7 x 12.7, bottom at 9 mm, fixed end rear (pad), free end under the spool center | Sourced size; layout from `01` section 5.6 |
| Platform | 6 mm plate, 1 mm above the cell top, rests on a 1 mm boss at the free end | Design |
| Cell position | Cell body centered under the spool in both axes (the spool center and the cell center are both at depth 161 mm; lateral offset 0 in every variant). Fixed end at the rear on the pad, free end at the front under a boss. The platform plate is symmetric about the spool and cell centers (3.5 mm past each end of the cell) | Owner's report that the cell was not centered; measured from the STLs. Parallel-beam load-position tolerance was not checked against the seller datasheet |
| HX711 tray | Beside the cell on the side away from the display cable, centered on the spool depth, board turned so its 34 mm side runs front to back; tray inner size 35 x 21.5 mm, 0.5 mm clear all round the 34 x 20.5 mm board | The earlier tray position lay across the cable route in all three variants (point-in-box test of the route) |
| Floor length | Symmetric about the spool center in depth (floor from 112 to 210 mm, spool center at 161 mm); the pad is 20 mm wide | Owner's report that the spool and scale did not look centered on the floor; the earlier floor ran 85 mm behind the spool and only 49 mm in front |
| Cradles | R100 arc plus 0.5 mm, 6.0 x 69.2 mm each, 1 mm thick at the low point | Slim spool holder size (read earlier), arc fitted to R100; the mesh itself is not copied (license) |
| Guides | 1 mm clear of a 70 mm spool, 3 mm walls, 41.6 mm above the platform | Assumed height |
| Reader pocket | 7.5 mm deep cavity, 1.5 mm skin to the flange face, 0.5 mm above the platform; board 42.7 x 40.4 mm | Assumed PN532 size |
| Tag radius | 80 mm from the spool center, so 49.7 mm high | Design: puts the tag at the center of the board |
| Spool center | 161 mm from the front, 129.7 mm high | Calculated: clears the strap top corner by 10 mm (nearest point of the printed arm is 7.8 mm from the spool, measured on the STLs) |
| Cable path | Two cables, no ties. The PN532 cable leaves the pocket notch into a snap clip on the pocket rear face, hangs about 20 mm free, and enters a floor channel. The HX711 cable leaves the tray through a notch in the lip into its own floor channel. Both channels meet in a junction pocket, climb a sloped trough into the groove on the bridge cross bar (3 pairs of snap lips), run up the window behind the strap through two C-clips on the +x leg, cross the plate through a hole, and run forward in the groove on the plate top into the pillar opening. Channels and clips are printed with the arm and the platform: a 2.6 mm bore for a 2.4 mm cable, a 1.8 mm slit, 1.6 mm walls | Design; PN532 route 262 mm (left, right) or 282 mm (center), HX711 route 200 mm (left, right) or 180 mm (center), calculated from the route polylines; the centerlines clear every printed part |
| USB-C | Window in the +x side wall of the body, 13.3 mm deep by 16.2 mm high, 21.4 to 34.7 mm from the front and 29.2 to 45.4 mm up | Measured from the body mesh; the owner confirmed the USB-C exits the side of the screen |
| Positions | Center 0 mm, left -20 mm, right +20 mm; reader on the inboard side in left and right, on the right in center | Defaults from `01` section 5.3 |

Load path: spool, cradles, platform, cell, pad, floor, desk. The arm only locates the floor against the body, so the dovetail does not carry the spool.

Cell mounting holes: the real holes are not measured. The model uses an estimate read off the seller's product photo (scale taken from the 75 mm length): two holes at each end, 4.8 mm and 15.2 mm from the cell end (10.4 mm pitch), 5.5 mm clearance holes that pass M5 and also M4 loosely. The pattern lives only in two small plates:

- **Fixed end (rear):** the arm floor has a raised pad with a 18.6 x 26.8 mm seat and a 12.5 x 22.4 mm window under it, open at the bottom. Bolts go up from below, with their heads and washers inside the window, through the Cell_Pad_Plate and into the cell. The pad block stands 1 mm below the cell, so only the plate touches the cell.
- **Free end (front):** the platform has a 7.8 x 18 mm window through the plate and boss, and a 20.4 x 24.8 mm recess on top for the Cell_Clamp_Plate. Bolts go down through the clamp plate (head counterbores 9.6 mm wide, 2.5 mm deep), the window and the cell top. The clamp plate presses the platform ledge and boss onto the cell.

The platform plate is now 84 mm long (was 82), still symmetric about the spool and cell centers, so the recess keeps a wall at the front. The plates were thickened (pad 2.5 to 4 mm, clamp 4 to 6 mm), so the cell sits 1.5 mm higher (`pad_top_h`) and the platform plate is 8 mm instead of 6 mm (`plate_t`), which makes the unit 3.5 mm taller and 3 mm shallower; the pad seat window keeps its 6.5 mm height. The overload stop boss moved to the middle between the two free-end holes and is 6 mm across. Washers go in the clamp path as in `01`. The owner's M3-only rule holds for every joint except these cell holes (G-05).

## 5. Checks run

Run 2026-11-27 (after the interface-plate change; every check from the 2026-11-22 run gives the same result) by `cad/verticalbuddy/src/verticalbuddy_model.py` (results in `cad/model_report.json`). Overlap is the volume of the boolean intersection in cubic millimeters; 0.1 or less is surface contact, not interference.

| # | Check | Result, all three variants |
|---|---|---|
| 1 | Width of arm, platform and lid together | 125.8 mm, at most 127 mm (M-02) |
| 2 | Spool (modeled as a solid 200 x 70 mm cylinder) against arm, platform, lid, body | 0 overlap |
| 3 | Platform against arm and body; cell against platform and arm | 0 overlap |
| 4 | Arm against body at the assembled pose | 0.08 mm^3, contact only |
| 5 | Arm moved 2 to 60 mm toward the rear, 2 mm steps, against body | Largest overlap 0.07 mm^3, so it slides on from the rear |
| 6 | Arm plate zone against the owner's old arm, outside the new cable groove (x within 3.2 mm of center) | 0 difference in volume, so the dovetails, screw hole and plate are unchanged |
| 7 | Spine cover envelope (x +/-15, 3.2 mm behind the pillar rear face) | 0 overlap with the arm |
| 8 | Bridge gap to the shelf | 1.0 mm |
| 9 | Every exported part | Watertight |
| 10 | Support chain: bodies that reach the desk through contact (gap under 0.15 mm), counting body, arm, cell, platform, lid, PN532, HX711 and spool | None floating. Chain: desk, arm floor, cell pad, cell, platform boss, cradles, spool; the body rests on the desk and carries the arm plate; PN532 and lid on the platform; HX711 on the floor |
| 11 | USB-C plug and cable envelope (45 mm outward from the +x wall, 8 mm margin around the window) against arm, platform, lid, spool and cell | 0 overlap |
| 12 | Cable route length | 244 to 264 mm to the pillar opening, not counting the run inside the pillar |
| 13 | Cell_Pad_Plate and Cell_Clamp_Plate against the arm, platform, cell, spool and the USB-C envelope; HX711 board against the arm | 0 overlap |
| 14 | Arm against cell, after lowering the pad block | No contact: the cell touches only the pad plate and the platform boss (a first run found the cell resting on the pad block wall 23 to 26 mm from its end, which would bypass the plate) |
| 15 | Support chain with the two plates added | None floating. The cell rests on the pad plate, which rests on the pad seat; the clamp plate sits in the platform recess |

Check 2 uses a solid cylinder, which is stricter than the real flanged spool.

## 6. Gaps and risks

| ID | Gap or risk | Consequence | Next step |
|---|---|---|---|
| G-29 | Cable route and snap fit are designed, not tested. The slit (1.8 mm for a 2.4 mm cable), the 0.4 mm lips, the 12 degree trough into the bridge groove and the bend radius at the leg clips are guesses until printed | A cable does not snap in, pops out, or kinks | Print a 30 mm channel test piece in the final material, then adjust `CH` in the script |
| G-30 | Closed: USB-C exits the +x side wall; the plug envelope clears every new part | None | Closed |
| G-31 | The cover mounting pose is unknown, so the 3.5 mm strap gap is a guess | Strap rubs the cover | Print a short strap test and try it |
| G-32 | The hole pattern (4.8 mm from the end, 10.4 mm pitch, 5.5 mm holes) is an estimate from a photo, good to about 0.5 mm. The thread (M4 or M5) is unknown | Bolts do not line up | Print `Cell_Fit_Test.stl` first (a few minutes). If it does not line up, change `hole_off`, `hole_pitch` or `hole_clr` in the script and reprint only the two plates |
| G-33 | The HX711 tray now uses the seller's 34 x 20.5 mm size (thickness and mounting holes not given). The PN532 pocket is still sized for an assumed 42.7 x 40.4 mm | The PN532 does not fit | Measure the PN532 |
| G-34 | Printed strength: strap legs are 15 x 6 mm in bending, the platform plate is 8 mm of printed plastic under 1.5 kg. The owner prints in Polymaker PolyLite PLA Pro (heat deflection 57.6 C at 1.8 MPa, glass transition 62 C per Polymaker). The spool sits on the platform only long enough to scan and weigh, so long-term creep is not a design driver | Platform flexes or a strap leg cracks | Test with a full spool (G-09); thicken if it flexes |
| G-35 | Depth 258 mm and height 233.2 mm: height is 3.2 mm over the 230 mm shelf assumption (the thicker plates added 3.5 mm) | May not fit the owner's shelf | Q3 |
| G-36 | Print orientation and supports not planned | Poor surface on the dovetail | Print the arm on its back so the groove runs vertically; slicer pass needed |
| G-38 | Cable lengths, calculated from the route polylines in the model (sharp corners, so real runs are slightly longer). Arm side: PN532 262 mm (left, right) or 282 mm (center); HX711 200 mm (left, right) or 180 mm (center); load cell to HX711 about 60 mm. Plus a run inside the pillar to the display sockets (position not known from the mesh; 60 mm assumed) and 10% slack. Result: PN532 cable 400 mm, HX711 cable 300 mm. The BOM's 1.25 mm pigtail is probably much shorter (length not stated) | A cable does not reach | Build both at those lengths, or measure on the printed arm |
| G-39 | Board retention is not designed. The PN532 sits in a pocket 0.5 mm larger than the assumed board in depth and 1.9 mm in thickness, held only by the lid above it. The HX711 sits in a 5 mm lip tray with no clearance to the assumed board size and no hold-down. The cell is bolted through placeholder slots (G-05) | Boards rattle or shift, and a shifting PN532 changes the read distance to the tag | Printed board clips and foam or crush ribs; need the real board dimensions and hole positions (G-33) |
| G-40 | The PN532 cable joins the weighed platform to the fixed arm, so its stiffness adds a small force to the scale reading. The model leaves about 20 mm of free cable between the platform clip and the floor channel. The force was not measured or calculated | A weight offset or drift of a few grams | Use ultra-flexible silicone wire, then zero the scale and flex the cable while watching the reading; lengthen the free span if it moves |
| G-41 | Bolt length. At the free end the bolt tips should stay inside the cell: the overload stop boss sits between the two bolts, and its top is 2 mm below the cell bottom, so a tip that sticks out more than 2 mm would hit it. At the fixed end an M5 socket head with a 1 mm washer is 6 mm tall and the window is 6.5 mm tall, so the head clears the desk by 0.5 mm. The cell's hole depth is unknown | A bolt bottoms out or presses the desk | Choose lengths when the cell arrives |
| G-42 | The plates are 4 mm (pad) and 6 mm (clamp), thickened from 2.5 and 4 mm at the owner's request. The platform's hold on the cell relies on two bolts 10.4 mm apart. Not calculated or tested | Plate cracks or the platform rocks under a full spool | Print flat with 4 or more walls and 100% infill, test with a full spool, thicken further if they flex (G-09) |
| G-37 | The sticker must be 80 mm from the spool center on every spool, on the flange facing the reader | Tag not read | Template for placing stickers (not modeled) |

## 7. Next steps

0. Print `Cell_Fit_Test.stl` when the cell arrives and compare. It takes a few minutes. Hold the cell against the stop wall with the rails around it and read each hole through its slot from underneath (grooves 1 mm apart from the cell end, long groove every 5 mm). The model expects 4.8 mm and 15.2 mm.
1. Owner reviews the previews in `cad/` and answers Q2, Q3 and Q8 in `01`.
2. Send the arm to the slicer, print it, and test the cable route (G-29) with the real cable (G-38).
3. When the cell arrives, measure it and fix G-32.

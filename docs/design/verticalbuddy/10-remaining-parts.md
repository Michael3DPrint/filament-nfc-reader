# Design 10: the remaining items of VerticalBuddy

Status: designed first, then modeled (section 11). Nothing here is printed or tested on real parts. Basis: design 09 (sections 9, 20, 25 to 33), the v6 CAD in `cad/`, and a ray scan of the owner's body mesh (`Case_Body_assembled.stl`, rays from the rear at y = 100 toward the front, run this session). Open measurements are listed per item and again at the end.

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

## 1. What is left

| Item | State before this design | Decision here |
|---|---|---|
| Sensing plate | Envelope only (x +/-35.5, y 120 to 190, z 26.2 up, minus the spool cylinder) | Section 2 |
| Free-end spacers | "3 mm, a stack of washers" (design 09, section 21) | Section 3: two printed rings instead |
| Overload stops | One TBD screw in the BOM | Section 4: two printed posts, no screw |
| Screen pegs | Proposed in design 09, section 9, unmodeled | Section 5 |
| Top cap | Proposed in section 9, superseded by the faceplate of design 12 | Section 6 |
| Spine cover | Reused unchanged | Section 7 (fit not checked) |
| Harness to P4 and Expand, wire cover strip | Run from the base mouth to the sockets guessed at about 100 mm | Section 8 |

## 2. Sensing plate

Geometry (computed from the envelope, not yet a mesh): the plate is the box x +/-35.5, y 120 to 190, z 26.2 to 100, minus the spool cylinder (R 100.0, axis x, at y 155, z 138.2). The result is 70.0 cm3 and 12.0 mm thick at the center line, 14.0 mm at 20 mm from it, 18.3 mm at the ends (y 120 and 190). Its top is the spool's own radius, so the spool rests on a 70 mm arc across the full 70 mm flange gap with no edge contact. The saddle caps are at R 101.5, so the plate stands 1.5 mm proud of them radially, the intended contact.

Fixing: two heat-set M3 inserts from the underside at x 0, y 149.8 and 160.2 (same rows as the free-end cell bolts), 4.2 mm holes, 7 mm deep. Material above the holes at the center is 12.1 - 7 = 5.1 mm (computed). Bolt length: head seats at z 10.5 under the cell, so the thread must cross the 12.7 mm cell, the 3 mm spacer and reach into the insert: 15.7 mm to the plate underside plus engagement. M3 x 20 engages about 4.3 mm (computed from the 5.7 mm assumed insert), M3 x 22 about 6.3 mm. M3 x 22 is the recommended length if it can be bought; the cell's own thread depth was not measured.

Print: flat underside down, curved top up, no supports. The top is the contact surface, so 0.12 mm layers with ironing are advisable (the curved top shows steps at 0.2 mm). Side gap 1.0 mm to each plate, 1.0 mm to each cap (all from the install test).

Not checked: plate deflection or creep under 1.5 kg, whether the plate touches a cap when the cell flexes, thread depth in the cell.

## 3. Spacers

Two printed rings, 3.0 mm tall, 8 mm outside, 3.4 mm inside, printed flat. Reason: six stacked 0.5 mm washers are fiddly and the stack shifts; a ring is one part. The 3 mm height comes from design 09, section 21 (1 mm sealant, 1 mm travel, 1 mm spare). PLA creeps under a sustained load; at 1.5 kg split over two rings the stress is low, but this was not tested, so use steel washers if the reading drifts down.

## 4. Overload stops

Two printed posts on the base floor at x -13 and +13, y 152 to 158 (6 x 6 mm), top at z 25.2, so 1.0 mm below the plate underside at 26.2. They stop a hard press from bending the cell past its limit. The CAD check (Base solid, cell envelope assumed 12.7 mm wide over y 90 to 165) found no overlap with any of them, computed this session. Cell deflection at rated load is not in the repo, so the 1.0 mm gap is a guess: measure the plate drop under a known weight and set the post height so the gap is about twice that drop. Replaces the TBD stop screw in the BOM. Needs a change in `build_model.py` (not made).

## 5. Screen pegs

Known (design 09, section 9, read from the saved case notes): PCB 112.2 x 61.0 mm, holes 104.2 x 53.04 mm apart, four standoffs. Proposal unchanged: four printed pegs, 2.8 mm for an M3 clearance hole, tips heat-staked (option A, recommended for the first print). Peg length equals standoff top to PCB top: standoff height and PCB thickness are not in the repo. Pegs would be added to the owner body mesh by a boolean union at the standoff centers.

Needed from the owner: the hole diameter on the real PCB and the standoff height (calipers).

## 6. Top cap (superseded by design 12)

Closes the pocket above the screen. It carries the mic port only. Printed with the open side up so the roof needs no supports. The sound path was not checked. Its outline depends on the pocket opening of the owner body, which this design did not measure. Not modeled.

## 7. Spine cover

Reused as is. The ray scan shows the rear of the body is open between the two posts (x -12 to 12) down the full slanted back, and the Base starts at y = 68.0, so the base does not reach the cover's area. Not checked: the cover mesh itself, which was not loaded this session.

## 8. Harness to P4 and Expand, wire cover strip

Established from the scan: behind the screen housing the rear face slants from y = 22 at z = 6 to y = 52 at z = 74. Two posts at x +/-15 to +/-21.5 reach y = 68 from z = 10 to z = 54 (top step y = 60 at z 58). Between the posts the rear is open, so wires from the base mouth (y = 68) can run up the back directly toward the display PCB without a cut or channel. The cover strip over the base wire groove is a flat 1.2 mm strip printed flat; it is not designed beyond that.

Missing, and it decides the length and the clip positions: where P4 and Expand sit on the back of the display PCB, and how far they are from the spine cover opening. Please send a photo of the PCB back with a ruler beside it. Until then the 100 mm run in the instructions stays a guess.

## 9. Needed from the owner, in order of effect

1. A photo of the display PCB back with a ruler (socket positions, section 8).
2. Calipers: HX711 hole size and spacing (design 09, section 33), PCB hole size and standoff height (section 5).
3. Cell thread depth and the measured plate drop under a known weight (sections 2 and 4).
4. Decision: printed spacer rings or steel washers (section 3).

## 10. Verification plan

After the CAD for sections 2 to 4: rerun `check.py` and `install_test.py` with the plate, rings and posts added (plate straight down onto the rings, posts clear, spool onto the plate), then update the BOM and the instructions. Fit on the real printed parts remains untested.

## 11. Modeled results (computed on the CAD, 2026-11-29)

Owner instruction: no calipers are available, so the open measurements in section 9 are replaced by data from the project's case notes (`docs/builds/verticalbuddy-display-board.md`) and by first-print checks.

| Item | Result |
|---|---|
| Sensing_Plate | Modeled as designed (69.8 cm3, two 4.2 mm insert holes from below). Lowers straight onto the rings with no collision against the base, plates, caps, cell and rings. |
| Spacer_Ring | Two printed rings, 8 mm OD, 3.4 mm ID, 3.0 mm tall. |
| Overload stops | Two 6 x 6 mm posts at x +/-10 to 16, y 152 to 158, top at z 25.2, merged into the base. Clear of the cell and plate. |
| Screen pegs | Four 2.8 mm pegs on the standoff tops, pilot holes filled, tips 1.6 mm proud of the PCB for heat staking. The PCB (4 holes, 3.2 mm assumed) lowers onto them along the screen normal without collision. |
| Top_Cap (superseded by `Faceplate`, design 12) | 119.8 x 15.6 x 12.4 mm, 3.3 cm3, flange plus two snap fingers copied from the repo's faceplate design, lifted 0.2 mm off the slab. |
| Mic port | The design 09 section 9 note that the mic port moves to the cap is withdrawn: the mic hole is at the PCB end, outside the lens, so with no faceplate it is open. Sound path not checked. |
| Body source | The owner mesh has no snap grooves; the repo generator has. `Body_Merged` is built from the generator. Which was printed is open (VB-02). |
| Harness | Route found from behind the divider notch down the open rear of the pillar to the base mouth: about 70 mm in free space with 1.8 mm clearance (2 mm grid). P4 about 92 mm in all, the second socket about 125 mm. The second socket is assumed to be Expand (VB-06). Cover strip: dropped, the caps already cover the lanes. |
| Spine cover | Reused. Not checked against the new base (the base starts at y = 68.0). |

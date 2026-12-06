# VerticalBuddy: one set of parts, M3 strap mount (draft 3)

Status: draft for owner review. The parts were rendered in OpenSCAD and every part was moved along its insertion path against everything already in place, in all three spool positions. Nothing has been printed or assembled for real. Each claim says how it was established.

## 1. Summary

One set of printed parts serves the center, left and right spool positions. To change position, lift the cell assembly and the platform, set them down 20 mm over, and move one screw and the PN532 board. No new part is printed.

So what: the position is an assembly choice, not a print choice. The cost is a wider platform (94 mm), 4 more heat-set inserts and a second lid, and a PN532 cable that lies loose over its last 11 mm in the left and right positions. The risk that remains is the friction clamp on the cell (not tested; needs the full-spool test).

## 2. What changed from the per-position build

| Part | Before | Now |
|---|---|---|
| Arm_Base, Arm_Hook, Arm_Plate (see design 07) | A different arm for each position | One arm, printed as three flat parts that screw together (design 07). The base plate seat is 74 mm wide, with a locating peg pair and a stop-screw insert hole for each of the three positions. The HX711 tray is fixed at x = -45.5 mm. |
| Cell_Base_Plate | Same part in each position | Same part, plus two blind 6.4 mm holes underneath that take the arm's 6.0 mm pegs. |
| Cell_Strap_Rear, Cell_Strap_Front | Same part in each position | Unchanged. |
| Cradle_Platform | Reader pocket on one side, mirrored for the right position. A boss under the plate needed supports | A reader pocket on both sides. Width 94 mm. Flat underside, so it prints plate-down with no supports (bridges only: 18 mm over the pad recess, 14 mm over the rear strap pocket, 9 mm over the cable tunnels). The load boss is now the loose Cell_Pad. |
| Cell_Pad (new) | Boss printed on the platform | A loose 18 x 24 x 2 mm pad on the free end of the cell. It sits in a 1 mm recess in the platform underside. |
| Reader_Lid | One lid, mirrored for the right position | Print two. One covers the PN532 pocket, the other closes the empty pocket on the far side. |

How it was established: the arm STL is identical in all three positions (same volume and bounds), and the platform and base plate in the left and right positions are the center part shifted by 20 mm (volume of the difference under 0.5 mm3). The straps are unchanged code.

## 3. Positions

| Position | Spool offset x | Reader pocket used | PN532 cable route | Stop screw insert |
|---|---|---|---|---|
| Left | -20 mm | +x side | Floor groove at x = +22.25, then the cross channel | x = -20 |
| Center | 0 | +x side | Snap channel at x = +42.25, then the cross channel | x = 0 |
| Right | +20 mm | -x side | Floor groove at x = -22.25, then the cross channel | x = +20 |

The HX711 board stays in its tray in every position. Its cable runs to the junction at x = 0 through the cross channel.

## 4. Changing position

1. Take the spool off. Remove the PN532 lid screws, the PN532 board and the two front bolts. Lift off the platform.
2. Lift out the front strap. Lift out the base plate with the cell, rear strap and rear bolts as one piece.
3. Set the base plate on the pegs of the new position, the front strap under the free end of the cell (lower it first, then the cell assembly, as in section 5), and put the platform back on. Fit the two front bolts.
4. Move the stop screw to the insert hole of the new position.
5. Fit the PN532 board and lid in the pocket for the new position (section 3), and lay its cable in the groove or channel for that position. Close the other pocket with the second lid.

How it was established: steps M1 to M3 move the front strap, the base plate with cell and rear strap, and the platform straight down onto the mounted arm with the body in place. All pass in all three positions. Time and finger access for the screws were not measured; the driver paths to the bolts and lid screws are checked from above.

## 5. Assembly order (new build)

| Step | Action | Result |
|---|---|---|
| 00 | Screw Arm_Hook onto Arm_Base from below (2 screws, M3 x 6), then Arm_Plate onto the leg tops from above (2 screws, M3 x 6, one per leg). Do this before the arm goes near the case | Clear (`check_split.py`) |
| 0 | Thread the M3 stop screw into the insert of the chosen position | Clear |
| 1 | Drop the base plate on the pegs of the chosen position | Clear |
| 2 | Drop the HX711 board into its tray, then slip HX711_Cover over the tray (design 08) | Clear (`check_hxcover.py`) |
| 3 | Lower the front strap onto the arm | Clear |
| 4 | Lower the load cell between the strap blocks | Clear |
| 5 | Lower the rear strap onto the cell | Clear |
| 6 | Fit the two rear washers and bolts | Clear |
| 7 | Driver reaches the rear bolts from above | Clear |
| 8 | Slide the arm with all of that onto the pillar from the rear and fit the M3 arm screw | Clear |
| 9 | Glue the pad into its recess on the platform underside (recess face only, thin film, wipe off squeeze-out), let it cure, then lower the platform onto the cell | Clear |
| 10 | Fit the two front washers and bolts | Clear |
| 11 | Driver reaches the front bolts from above | Clear |
| 12 | Lower the PN532 board into its pocket | Clear |
| 13 | Lower the lid onto it, then the second lid onto the other pocket, and fit the lid screws | Clear |
| 14 | Lower the spool between the guides | Clear |

Order rules (the first three are unchanged): lay the cables before the platform goes on, drive the arm screw before the spool (in the left position the arm screw stays reachable with the spool on, because the spool stands clear of it), and fit the stop screw before the cell. Both cables share the last 22 mm of cross channel in the right position; the bore there is widened to 3.8 mm.

## 6. Fit results

All steps 0 to 14, the second lid, the three move steps and the service slide (arm with everything on it slides off the pillar) pass in all three positions. No floating bodies in any position. Measured clearances are the same in all three positions: base plate in its seat 0.2 mm each way (the pegs set this), cell between the strap blocks 0.3 mm each side, platform underside to front strap blocks 1.5 mm, platform to rear strap 1.0 mm to the pocket wall, spool to front bolt heads 6.4 mm, HX711 board in its tray 0.5 mm.

## 7. Hardware

| Item | Count |
|---|---|
| M3 x 6 socket or button head screw | 4 (arm parts, design 07) |
| M3 x 12 socket head bolt, 9 to 14 mm works (`m3_len`) | 4 (cell straps), plus lid and arm screws |
| M3 washer, 7 mm | 4 |
| M3 heat-set inserts | 15: 2 base plate, 2 front strap, 3 arm (one stop screw per position, one screw), 4 arm parts (2 in the Hook ears, 2 in the Hook leg tops), 4 lids (the 2 for the empty pocket are optional) |

## 8. Assumptions and what was not checked

- **Platform overhang.** At the left and right positions the empty reader pocket reaches x = -67 or +67 mm. The arm floor is 62.9 mm each side, so the pocket overhangs the floor by 4.1 mm. Nothing in the model collides (the body ends at y = 110.6 mm, the platform starts at y = 113 mm). Whether 4 mm of overhang is acceptable on your desk was not checked.
- **PN532 cable.** In the left and right positions the cable drops from the platform clip at y of about 185 mm and lies loose for about 11 mm before it reaches the groove (y = 175 mm). Cable bending and retention were not tested.
- **Cable sharing.** HX711 and PN532 cables share the last 22 mm of the cross channel in the right position. Whether both cables fit a 3.8 mm bore with the slit was not tested.
- **Unchanged assumptions:** M3 socket head bolt (head 5.5 x 3 mm), 7 mm washers, 4.0 mm insert holes 6 mm deep for inserts about 5.7 mm long, a 6 mm driver, the stop screw head position.
- **Not checked:** the friction clamp on the cell faces (full-spool test), insert pull-out, PLA creep, snap-fit flex, printed tolerances, peg fit (6.4 mm holes on 6.0 mm pegs, 0.2 mm each side) and finger access to the cables during a move.
- **Fallback:** `uni = false` in `lib.scad` builds the previous per-position parts, and `mount="holes"` the through-hole mount.

## 9. How to rerun

    cd cad/scad
    ./render_all.sh strap out_uni
    python3 -I check_assembly.py out_uni out_uni/assembly_report.json
    python3 -I make3mf_vb.py        # needs the saved case.3mf unpacked in /home/claude/tpl

Needs OpenSCAD (tested with 2021.01) and Python with trimesh, manifold3d, shapely, networkx and rtree.

## 10. Printing the platform

Print it plate-down with supports off. The layer-by-layer overhang check (45 degree limit) found only bridges, listed in section 2. This was checked in the model only; a real print may still sag on the 18 mm and 14 mm bridges, which is a reason to watch the first print.

## 11. Seams to the existing body (fix after the first print)

The first print left three gaps in the arm floor (two of about 3 mm at the body, one of 1.2 mm inside the floor). The first two were measured on `Case_Body_assembled.stl` and are now closed to 0.3 mm, and the third is closed by overlap.

| Seam | Cause | Fix (key in `params.scad`) |
|---|---|---|
| Vertical slot between the body spine and the floor upright | The spine ends at y=68.0 and the upright started at y=71.3 | `leg_front_d` = 68.3 extends the upright and the bridge bars forward |
| Slot of 1.2 mm between the bridge bars and the PN532 cross channel | The bars ended at y=114.0, the channel wall starts at y=115.2 | `bridge_end` in `lib.scad` runs the bars to the channel wall; the cable groove at x=0 stays open on purpose |
| Gap at the rear of the body, widest at the rounded corners | The floor started at y=112.0, the body ends at y=110.56 and rounds back to y=108.7 at the sides | `floor_front_d` and `body_clear`: a filler trimmed to the body outline plus 0.3 mm |

Verified against the mesh: closest distance from the arm floor to the body is 0.314 mm at the upright and 0.30 mm at the rear seam, and the full assembly check still reports no failed steps. Not verified: a real print of the new floor. The case plates in `FilamentNFC_Full_Print.3mf` come unchanged from the saved `case.3mf`.

## 12. Full assembled-pose validation (cards and wiring in place)

`check_full.py` loads one pose per position: the owner's body, every printed part, the PN532 card, HX711, load cell, spool, bolts and the three wire bundles, from `assembly_model.py`. `render_assembly.py` draws the same model (`cad/verticalbuddy/render/assembly_hero.png`, `assembly_positions.png`, `assembly_detail.png`). Result: no interference between any two parts and no wire inside a wall, in the left, center and right positions, and the assembly-sequence check (`check_assembly.py`) still reports no failed steps.

What the validation found and what changed:

| Finding | Evidence | Change |
|---|---|---|
| The owner's NFC_Arm cannot stay on. Arm_Floor contains a copy of its mounting plate, and the spool also hits it | Overlap of 6,841 mm3 with Arm_Floor and 6,070 to 8,762 mm3 with the spool | NFC_Arm is left out of the assembly. It stays on plate 1 of the full 3MF because that plate is the owner's saved case |
| Left and right positions: the floor groove was sealed under the cross channel by a 0.2 mm sheet at z 4.8 to 5.0 | Cable path blocked at the step from groove to bore | The groove is cut again after the channel walls are added (`lib.scad`, reopen comment) |
| Two 4-wire bundles cannot pass the arm plate lips (2.0 mm gap) | Bundles pressed 0.85 mm into the lips | Plate lips moved out to a 3.8 mm gap. The bridge lips stay at 2.0 mm because the bundles sit under them |
| Square 90 degree corners in the 2.6 mm bore | A bundle cannot turn there | 45 degree relief with 5 mm legs at the PN532 corner (center position) and the HX711 corner (`CH_corner`). The right position's front strap limits the leg length |
| Groove to bore step was a 1.8 mm window for a 1.8 mm bundle | Wire touched both walls | Groove now starts at y=116.7, the front of the bore |

Wire route lengths along the modeled paths, before slack and stripping: PN532 cable 287 mm (center), 276 mm (left), 278 mm (right); HX711 cable 177 mm; load cell wires 53 to 91 mm. Tightest bends are about 2.1 to 2.4 mm radius at the snap entry, the junction and the arm plate hole, so use soft silicone 28 AWG wire.

Not verified, and why:

- **Wire size.** Each bundle is modeled as 1.8 mm across (four 28 AWG silicone wires). A flat Dupont ribbon does not fit the 2.6 mm bore.
- **Load cell wires.** The CAD does not define where they leave the cell or how they reach the HX711. The route in the render is approximate and the check only shows it does not hit a part.
- **Real PN532 card.** The model uses a bare 42.7 x 40.4 x 5.6 mm board in a 7.5 mm pocket (1.9 mm spare in thickness). Soldered pins and the wire exit were not measured.
- **Real prints.** Nothing here is checked against a printed part. Wire drawn in the renders is 1.6 times the model thickness for visibility.

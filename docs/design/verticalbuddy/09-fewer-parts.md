# 09 Fewer parts, no supports (concept for owner decision)

Status: decided on 2026-11-29, one fixed spool position (V2 in section 3). Concept only. Nothing is modeled yet. The owner first said the screen casing stays as is, then added two changes (section 9): the screen sits flush with the plastic, and pegs replace the four display screws. Everything behind the body (arm, platform, cell mount, covers) can change.

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

How each claim was established: **counted** from the current part list, **measured** from `Case_Body_assembled.stl` or the current STL files, **computed** from `params.scad`, or **proposed** (a design choice that has not been modeled or checked). Nothing here has been printed.

## 1. Where the part count comes from

The current build prints 11 pieces: Arm_Base, Arm_Hook, Arm_Plate, Cradle_Platform, Reader_Lid x2, HX711_Cover, Cell_Base_Plate, Cell_Strap_Rear, Cell_Strap_Front, Cell_Pad (counted). It uses 15 heat-set inserts and 8 screws plus 8 more fasteners (counted from the BOM).

Four causes account for almost all of it.

| Cause | Evidence | Pieces it creates |
|---|---|---|
| The arm underside is 1.0 mm above the body shelf, so the arm cannot print in one orientation | Shelf top z = 4.0, arm slab underside z = 5.0 (`shelf_top_h`, `bridge_h0`, measured). The floor on the desk starts at z = 0, the slab over the shelf at z = 5 | Arm_Base and Arm_Hook (flipped print), plus 2 screws and 2 inserts |
| The top plate overhangs the pillar | Plate spans y = 46.9 to 77.3, the legs start at y = 68.3 (STL bounds), so about 21 mm of the plate hangs forward with nothing under it while printing | Arm_Plate, plus 2 screws and 2 inserts |
| Three spool positions (left, center, right) | Base plate on pegs, 3 stop-screw inserts, a 94 mm wide platform, a second reader pocket with its own lid | Cell_Base_Plate, Reader_Lid x2 |
| Parts that only close or fill a gap | HX711 tray is open on top; the card pocket needs a lid; the platform needs a glued pad | HX711_Cover, Reader_Lid, Cell_Pad |

## 2. Proposed concept

### Frame (replaces Arm_Base, Arm_Hook, Arm_Plate legs)

One print, floor down, flat bottom at z = 0. The vertical legs and the flat slab at z = 5 to 13 are replaced by two inclined struts that run from the floor up to the pillar top. An inclined underside prints without supports as long as it stays steeper than 45 degrees from horizontal. The struts rise at about 52 degrees (proposed).

Why the geometry allows it (measured on the body mesh): behind the pillar rear face (y = 67.8) the only body material is the shelf at z = 4.0, so the space above and behind is free. A strut from the pillar top rear edge (y about 72, z = 56.8) to the floor top (z = 5) at 52 degrees lands at y about 112.5. At the shelf edge (y = 110.6) its underside is at about z = 7.4, which clears the shelf (computed, not yet modeled).

The cable channels, snap tabs, HX711 tray, overload stop and cell seat stay on the floor as they are now.

### Cap (replaces Arm_Plate)

A flat plate printed flat that sits on the pillar top and screws to the strap tops. This stays a separate piece because 21 mm of it overhangs the pillar. 2 screws and 2 inserts, one less pair than now.

### Platform (absorbs both lids)

One print, plate down, as now. The two reader lids are replaced by printed crush ribs plus a small snap barb at the top of each pocket (proposed). The card drops in and the barb holds it. This needs a test print, because PLA flex and the PN532 thickness at the header (up to 6 mm) are unverified.

### Cell clamps (replace Base plate, Rear strap, Front strap)

One clamp design printed twice. The fixed end of the cell sits in a seat in the Frame floor, and one clamp bolts down on it. The free-end clamp is the same part bolted up into the platform. This keeps the friction-clamp principle that the notes already flag as untested.

### Cell_Pad

Stays a separate flat piece (0.9 cm3). A raised boss under the platform was already rejected because it forces supports. A better idea may appear during modeling.

## 3. The decision that changes the count (decided: V2, fixed position, spool centered at x = 0)

| | V1: keep three spool positions | V2: one fixed position (recommended) |
|---|---|---|
| Printed pieces | 8 | 6 |
| Pieces | Frame, Cap, Platform, Base plate, 2 clamps, Pad, HX711 cover | Frame, Cap, Platform, 2 clamps, Pad |
| Heat-set inserts | 9 | 7 |
| Screws | 8 (+4 washers) | 8 (+4 washers) |
| HX711 cover | Needed. The platform shifts 20 mm, so it no longer covers the tray in the right position | Not needed. The tray moves to x = -44.5 to -23.0, fully under the platform (x = -47 to 47), clear of the strap blocks at x = -16.3 (computed) |
| Base plate, pegs, 3 stop inserts | Kept | Gone |

Both variants keep two reader pockets, so the card can go on either side of the spool. V2 only drops the 20 mm sideways shift of the whole spool.

Today: 11 pieces, 15 inserts, 16 screws and washers (counted).

## 4. Support plan

| Part | Print orientation | Expected unsupported overhang |
|---|---|---|
| Frame | Floor down | None. Struts at about 52 degrees, tunnel roofs bridged as now |
| Cap | Flat | None |
| Platform | Plate down | Bridges only (18, 14 and 9 mm today), plus the snap barbs at 45 degrees |
| Clamp x2 | Flat | None |
| Pad | Flat | None |

The same layer-by-layer overhang scan used for design 07 will check every part once modeled. Today's numbers for comparison: Base 417 mm2, Hook 88 mm2, Plate 172 mm2 of face area over the 45 degree limit (measured).

## 5. What stays the same

Case body outline, spine cover, the one arm-to-body screw hole, the drop-in harness order (design 06), the cable routes and the PN532 card position, the cell and spool geometry.

## 6. Ideas considered and rejected

| Idea | Why not |
|---|---|
| Raise the whole floor 5 mm so everything shares one flat bottom | The floor would hang off the pillar with one screw and no desk contact under a spool load |
| Tilt the print 45 degrees | It rests on an edge and needs supports |
| Integral blocks under the platform for the free-end clamp | The platform would bridge between the blocks at every layer, so it needs supports |
| Use the cell's own threaded holes | The owner wants M3 hardware only |
| Print the arm on its side | Pocket and channel roofs become wide bridges (the 74 mm base plate seat would bridge 74 mm) |

## 7. Not yet known

- Strut stiffness. The struts carry location, not the spool weight (the floor rests on the desk), but this was not analyzed.
- Whether a 52 degree PLA Pro underside prints clean at your cooling settings. 
- The snap barb retention and the friction clamp, as above.
- Whether the strut tops can take the cap's insert screws without splitting.

## 8. Verification plan

1. Model the chosen variant in OpenSCAD next to the current one (the current parts stay as the fallback).
2. Rerun the existing assembly, full-pose and drop-in checks, updated for the new parts, and the overhang scan on every part.
3. Before the full print, test print three small coupons: one strut, one card pocket with the barb, one clamp.

## 9. Screen: flush with the plastic, held by pegs

How this was established: the current screen mounting is **read** from the saved case notes and generator script (`case-design-notes.md`, `build_case.py`), not from the printed part. Pegs and flush geometry are **proposed** and unmodeled.

### Today

The display module (PCB 112.2 x 61.0 mm, holes 104.2 x 53.04 mm apart, lens 94.6 x 60.9 mm, visible area 83.8 x 56.0 mm) sits on four standoffs and is held by 4 M3x8 screws. A separate 1.6 mm faceplate presses over it with snap fingers. The faceplate covers the lens border, so the glass sits 0.2 mm below a raised bezel. That bezel is what keeps the screen from looking flush.

### Proposed

| Change | What it does |
|---|---|
| Lens front plane equals the body front rim plane (target within 0.2 mm) | The glass and the plastic form one surface. The visible area is smaller than the lens, so the black border of the lens stays visible as the frame, with a 0.3 mm print gap around it |
| Four printed pegs on the standoffs replace the four screws | Each peg passes through a PCB corner hole and locates the board in x and y. No screws, no pilot holes, no washers |
| The faceplate is replaced by a small top cap | The pocket is open at the top and the cable chamber above the screen needs a closing piece. Printing a roof over it would need supports (its underside is only about 25 degrees from horizontal, computed from the 65 degree slab). The cap carries the mic port and nothing else |

So-what: the big front plate disappears, four screws disappear, and the part count for the whole build drops by one even before the arm work in sections 2 and 3.

### How the pegs hold the board

| Option | Holds in z by | Risk | Verdict |
|---|---|---|---|
| A. Peg tips heat-staked (mushroom head) with a soldering iron | The melted tip | Permanent, removing the screen means cutting the heads | Recommended for the first print, strongest |
| B. Split barbed pegs | Barb flex | A 3 mm PLA split peg is fragile and untested | Try only on a coupon |
| C. Pegs locate only, 4 small hooks on the pocket end walls press the PCB front face at its ends, outside the lens footprint | Hooks | Needs wall flex or a top-down insertion order | Fallback if the owner wants to remove the screen |

The module is inserted from the top, slid forward onto the pegs, and the top cap closes the chamber.

### Not yet known

- Peg diameter. The owner said the PCB holes fit M3, so the peg is sized for an M3 clearance hole (proposed 2.8 mm, which leaves about 0.2 to 0.4 mm play for a 3.0 to 3.2 mm hole). The actual hole diameter was not measured, so a caliper reading on the board still confirms it.
- Whether the lens plane can reach within 0.2 mm of the rim. The tolerance on the 11.45 mm stack is not known, so the front standoff height may need a shim or a test fit.
- Heat-stake behavior of PLA Pro at your iron temperature.
- Touch response through a lens the plastic now touches around its edge. This is unlikely to matter for a capacitive panel but was not checked.
- The mic port moves to the top cap. Sound path not checked.

### Effect on the rest of the design

The arm, platform and clamp concept (sections 2 to 4) do not depend on this change, but the body is no longer untouched, so the body STL and the lid geometry need regenerating from `build_case.py` when this is modeled.

## 10. Decided scope (baseline for modeling)

Printed pieces: Frame, Cap, Platform, Clamp x2 (identical), Cell_Pad, plus the existing body and spine cover, and the new top cap in place of the faceplate (section 9). The Base plate, its pegs, the three stop-screw positions, the HX711 cover, the second reader lid and the lid-per-side set all drop out.

Dropped by the fixed position: the 20 mm sideways shift, so the platform can narrow from 94 mm toward the spool width plus guide walls (to be sized when modeled), and one overload stop boss is enough.

Still open for modeling: platform width, clamp screw positions, tray location relative to the cell, and the wire routes after the tray moves to x = -44.5 to -23.0.

## 11. Wiring: drop-in harness requirement (open gap found on review)

Finding: the concept in sections 2 to 4 does not yet provide a wire route. The render shows the frame floor and the struts with no channels, so as drawn it does not allow a harness to be wired in advance and dropped in. The old arm had the channels (design 06); the frame concept dropped them without replacing them. This was found by the owner and confirmed by looking at the render, not by a test.

Why the NFC reader is the hard case (read from the case notes and the earlier design, not tested):
- The PN532 cable plugs into socket P4 on the back of the display PCB, behind the screen, and leaves through the divider notch, 10 mm above the socket.
- The card then sits in a pocket on the platform, 35 to 76 mm above the floor, on the far side of the strut gap. The harness must cross about 70 mm from the pillar to that pocket.
- The platform is installed after the frame and sits on the load cell, so the card end of the harness must be hand-fed into the pocket after the platform is on.

Requirements the redesign must meet (proposed):
1. Every wire is soldered and crimped before assembly on a bench. Nothing is soldered after a part is installed.
2. Each route is an open-top channel, so the finished harness is laid in from above and no connector is threaded through a closed hole.
3. The route from the pillar cavity exit to the floor is an open channel on the top face of one strut (this face prints as an inclined surface, no supports).
4. The floor channel, the HX711 tray and the card pocket entry are linked by open channels, as in design 06.
5. A strain relief clip holds the bundle at the card pocket so a pull does not load the PN532 header, and the platform keeps 1 mm of free travel for the load cell.
6. The install order is written out and checked for every connector: P4 plug first (before the display seats on its pegs), then the pillar cavity, strut channel, floor channel, tray and card.

Status: not designed. The next modeling step adds these channels to the Frame and checks the install order for the PN532 first.

## 12. Reel stability (open concern raised by the owner)

How this was established: **computed** from the assembly geometry (spool center z = 136.2 mm, rim contact z = 36.2 mm, guide wall top z = 76.8 mm, wall inner face at x = +/-36 mm) and an **assumed** spool mass of 1.25 kg. Nothing was measured or tested. The guide walls and the cradle are unchanged by this redesign, so this is a property of the current build too.

| Wall top height | Lift of the spool center needed to tip it over the wall | Energy | Equivalent bump speed |
|---|---|---|---|
| 76.8 mm (today) | 10.1 mm | 0.12 J | 0.44 m/s |
| 96 mm | 13.8 mm | 0.17 J | 0.52 m/s |
| 116 mm | 21.1 mm | 0.26 J | 0.64 m/s |

So-what: the spool is captured, but a hand knock or a hard filament tug can tip it. Taller walls help only slowly, so walls alone are a weak fix.

Other sources of wobble (reasoned, not measured): the whole spool rides on one cantilevered load cell through an 18 x 24 mm pad, and the spool center of mass is about 28 mm behind that pad, so the platform tilts a little under load.

Proposed mitigations to model and test, in order of preference:
1. A rear retaining bar or hook across the top of the spool flanges, printed on the Cap or the Frame, with 2 to 3 mm clearance so it never touches the spool in normal use (no load on the cell).
2. Raise the guide walls to about 96 mm and add a lean-in lip.
3. A second overload and tilt stop under the rear of the platform, so the platform cannot rock more than the stop gap.
4. Move the pad toward the spool center of mass if the cell geometry allows it.

Status: not designed. The Frame model should leave room for mitigation 1, and a tip test on the printed platform with a real spool is needed before trusting any of these.

## 13. Load cell support is missing from the concept (found on review of the concept render)

Finding: in the concept render, the load cell, the two clamps and their bolts hang in the air above a flat frame floor. The bolts end at z = 17.7 mm and 5.5 mm while the floor top is at z = 5 mm, and nothing in the concept frame holds the cell. The old arm floor carried the cell seat, the base plate and the clamp inserts, and the concept frame dropped them. As drawn, the platform is not supported. This was read from the concept geometry and the part bounds in the assembly model, not tested.

Load path the Frame must provide (reasoned, not analyzed):
1. Spool weight goes into the platform, through the 18 x 24 mm Cell_Pad, into the cell free end.
2. The cell is a cantilever, so the fixed end carries the full weight plus a bending moment (about 920 N mm for a 12.3 N load at the 75 mm cell length, plus the offset load from section 12).
3. The fixed-end clamp must resist that moment by friction on a 12.7 mm bar with M3 screws, which the design notes already flag as untested.

Required in the Frame:
- A rear pedestal that carries the fixed end of the cell, with heat-set inserts for the clamp, tall enough to keep the cell bottom clear of the floor.
- A front seat or inserts for the free-end clamp, sized so the cell can deflect about 1 mm.
- The overload stop boss under the platform.
- The HX711 tray under the platform as before.

Status: not designed. This must be added to the concept render before the Frame is modeled, and a clamp slip test on a printed pedestal is needed before relying on friction alone.

## 14. How the original SpoolBuddy carries the load cell (read from its assembly guide)

Source: the SpoolBuddy assembly guide on `wiki.bambuddy.cool/spoolbuddy/assembly/`, fetched on 2026-11-29. The repository and the MakerWorld page could not be fetched, so the CAD files and the exact hole sizes of the cell were not inspected. Nothing was printed or tested.

| Question | What the guide says |
|---|---|
| Fixed end | The cell lies in a channel in the scale housing and is held by 2 M4 x 25 mm socket screws through the cell's own mounting holes |
| Free end | The spool plate bolts to the cell with 2 more M4 x 25 mm screws, at one of several hole positions on the plate |
| Clamping | By bolts through the cell holes, not by friction |
| Overload protection | None described |
| Spool orientation | The spool lies flat on the plate, so the load is centered on the cell and the center of mass is low |
| NFC reader | Under the spool plate, so it moves with the plate |

So-what, two lessons for this design:
1. The original solves the fixed-end problem from section 13 by bolting through the cell's own holes. Our design avoids those holes (M3 hardware only, friction straps). The cell's holes are the right way to resist the 920 N mm end moment, so the Frame should use them with M4 hardware (or whatever the actual cell has, which still needs checking on the part), and the friction straps should be dropped.
2. The original has no stability problem of the kind in section 12, because a flat spool has a low center of mass. Standing the spool on its rim is what makes our design harder, so the retaining bar or the tilt stop has to be designed in rather than left optional.

Updated Frame requirement: the Frame floor gets a rear pedestal with the cell mounting bolts going into heat-set inserts (the original uses through screws into a printed channel), and the free end of the cell bolts to the platform the same way, which also removes the glued Cell_Pad.

## 15. Cell holes: M3 slides in loosely (owner measurement, by feel)

The owner reports that M3 screws fit the cell holes loosely and slide in rather than threading. The hole diameter was not measured, so the hole is probably a larger thread (cells like this commonly have M4 and M5 holes, per a PandaBalance warning on MakerWorld, not checked on this part) and the M3 sits in it with play.

Consequence: an M3 through-bolt clamps the cell but does not locate it. The cell can shift sideways by the hole play (up to about 0.5 mm for a 4 mm hole, estimated, not measured) until the bolt is tight.

Design response (proposed):
1. Pass M3 bolts through the cell holes into heat-set inserts in the pedestal, with a large washer (9 mm outer diameter, as the straps use now) so the head bears on the aluminum around the hole and the clamping load is carried by friction.
2. Locate the cell with the printed pedestal pocket (side walls and an end stop with about 0.2 mm clearance), so the bolts only have to clamp, not position.
3. Optional test: an M4 screw may thread straight into the cell. This was not tried and the owner prefers M3 hardware, so M3 with washers stays the baseline.
4. Same scheme at the free end, with the platform as the bolted part.

Not known: the real hole diameter and thread. One caliper reading or a test with an M4 screw settles it.

## 16. Owner decisions on mounting and orientation

- The cell is bolted with M3 screws through its holes into heat-set inserts, with 9 mm washers and a printed locating pocket (section 15). No M4 hardware, no purchase.
- The spool stays standing on its rim to save desk space, so the SpoolBuddy flat layout is not used. This makes the stability work in section 12 (retaining bar or tilt stop) a required part of the design, not an option.

Open items before modeling, in order: Frame pedestal and pocket (section 13 and 15), wire channels and install order (section 11), reel retaining feature (section 12), screen pegs and top cap (section 9).

## 17. Option: two load cells to carry the platform (owner idea, interpretation to confirm)

Interpretation: "two bars" means two identical bar load cells instead of one. This was inferred from the message, not confirmed. The concern is the single small support under the platform, shown in the render as one cell with a 24 mm wide contact.

Layout (proposed): the two cells run front to back, side by side at about x = -24 and x = +24 mm, both fixed at the rear pedestal, both bolted to the platform at their free ends (4 M3 bolts into inserts, 9 mm washers, as in section 15). The platform then rests on four bolt points spread about 48 mm apart instead of 10 mm.

| Effect | One cell | Two cells |
|---|---|---|
| Sideways roll of the platform (about the front to back axis) | Resisted by one cell only, a narrow base | Resisted by a base about 48 mm wide plus the cell torsion, so much stiffer (reasoned, not measured) |
| Weight on each cell | All | About half each, so each stays far below its 5 kg rating and overload is less likely |
| Front to back tilt (the 28 mm offset in section 12) | Cantilever moment on one cell | Same geometry, the moment is shared between two cells, so about half each. Not removed |
| Overload stop | One boss | Still needed, one per cell is simplest |
| Cost and hardware | None | One more 5 kg cell, a few dollars (not checked), 2 more bolts and 2 more inserts |

Wiring (reasoned, not tested): two identical four wire cells can be wired in parallel into one HX711, each wire color joined to the same color on the other cell (red to red, black to black, green to green, white to white). The reading is then the average of the two. Cells with different sensitivity will give a small position dependent error. The HX711 has a second channel B at fixed lower gain, but this would need firmware changes and was not designed.

Layout changes this causes: the Frame pedestal needs two cell pockets, the platform needs four bolt points, and the HX711 tray and wire channels gain one more cable. All of this must be redone in the sections 11 to 15 requirements.

Status: option only, pending the owner's decision on buying a second cell.

## 18. Alternatives for the cell support area (owner question: bring the platform down over the cell)

How this was established: reasoned from the part geometry and the print orientations already used (platform plate down, frame floor down). Nothing was modeled or tested.

| Option | What it does | Fixes | Does not fix | Prints without supports |
|---|---|---|---|---|
| A. Skirt on the platform, reaching down around the cell | The platform becomes a bell over the cell and HX711, a single load point on the cell | Covers the cell and the HX711 (the exposed underside from the earlier complaint), stiffer platform | The front to back moment from the center of mass offset (28 mm) | No. A skirt under a plate printed plate-down cannot be built without printing the platform upside down, which puts the guide walls and cradle arcs on the bed side |
| B. Same effect, walls on the Frame | A low tray wall rises from the Frame floor around the cell and the HX711, open at the top, with a gap of about 1 mm under the platform | Same cover, plus the walls act as the overload and tilt stop (the platform lands on the wall tops after about 1 mm) | Same moment as A | Yes. Vertical walls on a floor print cleanly |
| C. Two cells (section 17) | Spreads the load | Roll stability | Moment shared, not removed | Yes |
| D. Pins and slots | Two fixed pins on the Frame run in slots in the platform with 0.3 mm clearance, taking tilt but no weight | Tilt and roll, with no purchase | Does not stiffen the platform | Yes |
| E. Move the load point under the spool center of mass | Removes the moment completely | Everything | Originally rejected on the wrong assumption that the spool would have to move back. Correction in section 19: the cell moves instead | Yes |

So-what: the owner's idea is sound, but the skirt belongs on the Frame (B), not on the platform (A), because the platform prints plate-down. B also covers the HX711 and gives the overload and tilt stop that the cell needs, with no extra hardware. B plus D together would stabilize the platform without a second cell. A second cell (C) remains the stronger fix for roll.

Recommended baseline for modeling: B plus D, with C as a later upgrade the pedestal leaves room for (the pedestal is drawn wide enough for two cells).

Status: concept, pending the owner's choice.

## 19. Decision: load point under the spool center of mass

Correction: section 18 rejected option E because I assumed the spool had to move 30 mm back. That was wrong. The cell moves instead, and the spool, the platform and the cradle stay where they are.

Numbers, from `params.scad` and the assembly bounds (not re-measured on the part): the spool center is at y = 155 mm. The cell is 75 mm long. The cell holes are 4.8 mm from the end, 10.4 mm apart, so the free end load point (the middle of the two holes) is 10 mm from the cell end. Today the free end is at y = 117.5, so the load point is at y = 127.5, which is 27.5 mm in front of the center of mass.

| | Today | Proposed |
|---|---|---|
| Cell free end (front) | y = 117.5 | y = 145 |
| Cell fixed end (rear) | y = 192.5 | y = 220 |
| Load point (platform bolts) | y = 127.5 | y = 155, under the center of mass |
| Fixed end holes | near y = 187.7 and 177.3 | near y = 215.2 and 204.8 |
| Frame floor rear edge | y = 198 | about y = 227 |

So-what: the 28 mm offset moment is gone (section 12), so the platform no longer wants to tilt forward and back, and the pedestal bolts carry the same shear as before with no extra twisting.

Why the extra floor depth costs nothing on the desk: the spool occupies y = 55 to 255, so the rear 29 mm of floor sits in its shadow. At y = 227 the spool rim is at z = 66.8 mm (computed), well above the pedestal.

Still to check when modeling:
- The pedestal front is at about y = 200 (washer edge), and the platform rear edge is at y = 197. That is 3 mm, which is tight. The platform may need to be trimmed a few millimeters at the rear, or the pedestal moved back.
- The cell wires leave from the fixed end, now at y = 220, so the HX711 harness route is longer, about 60 mm to the tray (section 11).
- The tray walls and pins from section 18 (options B and D) are still needed for roll.

## 20. How the load cell sits (read from the owner's photo of the cell)

How this was established: from one photo of the cell lying on its side. Dimensions come from `params.scad` (12.7 x 12.7 x 75 mm, holes 4.8 mm from the end, 10.4 mm apart), not from calipers.

What the photo shows: a 5 kg aluminum bar cell. The face with the "5kg" text has four tapped holes, two at each end, in a line along the length. The figure-8 bore and the white sealant over the strain gauges are on the faces next to it. Wires leave beside the gauge sealant at one end.

Orientation in the build (reasoned from how this cell type works):
- The mounting holes run parallel to the load direction, so when the cell is installed the holes are vertical and the "5kg" face points up (or down). The figure-8 bore then runs horizontally across the width.
- The two holes at each end are in a line along the length, 10.4 mm apart. So each end has two bolt points on one line, not a wide pair. This is why the platform has no width of support at the cell (sections 17 and 18).
- The wire end is normally the fixed end. This was not verified on this cell, and which end has the larger threads (M5 vs M4) was not checked.

Consequences for the Frame:
1. Fixed end: bolts go down from above through the cell into heat-set inserts in the pedestal. After section 19 the pedestal is behind the platform rear edge, so these bolts can be reached from above with a driver.
2. Free end: bolts go up from below through the cell into heat-set inserts in the platform underside. A driver reaches them through two access holes of about 6 mm in the Frame floor. The bolt heads sit below the cell, in the 5.5 mm gap above the floor, and move with the cell.
3. The cell must have clear space above and below its middle section for about 1 mm of deflection, and the gauge sealant must not touch anything. The sealant looks thicker than 1 mm in the photo. If it is, the platform underside needs a shallow relief recess over the gauge. This is not measured yet.
4. The 5 kg face is symmetric, so the cell can be installed either face up. Wire orientation decides which.

Not known: the sealant height, which end is fixed, and the real hole diameters. One caliper reading each settles them.

Update to section 20 (owner measurement): the gauge sealant is 1 mm thick. The platform underside is currently 1 mm above the cell top, so the sealant would touch it with no room to flex. Fix (proposed): raise the free end spacer from 1 mm to 3 mm, which leaves 2 mm over the sealant, 1 mm for deflection and 1 mm spare. The platform then sits 2 mm higher, which shifts the spool up by 2 mm and needs no other change. A shallow relief recess over the gauge is the alternative if the height cannot move.

Update to section 20 (owner): both ends of the cell have mounting holes, so either end can be the fixed end. Pick the end that puts the wires nearest the HX711 tray. If the reading comes out negative, swap A+ and A- or flip the sign in firmware (reasoned, not tested).

## 21. Merge the screen body and the Frame into one print (owner question)

How this was established: from the part bounds and the print orientations already used. The combined outline was **computed** as 125.8 x 230 x 80 mm, which fits the 256 x 256 x 261 mm bed. Print time, weight and warping were not estimated or tested.

Why it works:
- The body already prints base down without supports, and the Frame prints floor down. Both have a flat bottom at z = 0, so they share one plate (the body shelf is 4 mm and the floor 5 mm, a 1 mm step that does nothing).
- The struts then grow out of the pillar side walls and need no separate Cap, no dovetail rails and no arm screw. The inclined strut undersides are about 52 degrees, steeper than the 45 degree limit.
- With no Cap the wire channel on the strut is open from above, so the drop-in harness (section 11) is not blocked.
- The cell clamps are no longer needed, because the cell bolts through its own holes (section 15). The 3 mm spacer is a stack of M3 washers, not a printed part.

Printed parts after the merge: Body with Frame, Platform, small top cap, spine cover. That is 4, down from 11 at the start.

Costs and risks (reasoned, not measured):
- One large flat part: warping on a 125 x 230 mm base is the main risk. Use the textured plate, a brim, and the PLA Pro settings you already use.
- A change to the cell mount means reprinting the whole body, including the screen pocket. Print test coupons of the pedestal and strut first.
- A failed print late in the job wastes more filament.
- The screen pocket geometry is unchanged except for the flush front and pegs (section 9).

Status: recommended. Concept render in the second concept set (cell moved back, pedestal, tray walls, pins).

## 22. The platform as a hood over the whole cell zone (owner idea)

How this was established: concept render geometry and the part bounds. Print behavior, fit and the platform weight effect were not tested.

Change from section 21: the platform plate is extended rearward from y = 197 to y = 233 (about 36 mm, at the same 11 mm plate thickness), so it covers the cell, both bolt ends, the pedestal and the HX711 tray. A perimeter wall on the Frame rises to 1 mm below the platform edge on all four sides, with its outer face flush with the platform edge. Nothing is exposed from the sides or above. The floor extends to y = 234.

Why it prints (reasoned): the platform stays plate down, a flat 94 x 120 mm plate, so no skirt is needed on the platform. The walls are vertical on the floor.

Checks:
- The spool rim is at about z = 72 mm at y = 232 (computed), above the extended plate top at z = 37 mm, so the extension does not touch the spool.
- The 1 mm gap under the platform stays the overload stop. The platform cannot drop more than 1 mm onto the wall tops.
- The extension adds about 45 g of platform mass (estimated from 36 x 94 x 11 mm of PLA, not weighed). The tare removes it, but the weight sits about 60 mm behind the load point, so it adds a small moment (about 0.03 N m).
- The HX711 moves to x = -42.5 to -22 so it clears the left wall.

Not yet designed: wire entry into the covered volume. The wires enter at the front wall or through the floor channel (section 11), and the retaining bar (section 12) still has to be placed.

## 23. Two different spool motions: sideways tipping and rolling (owner question)

Correction: sections 12 and 18 computed only sideways tipping over the guide walls (0.12 J for a 1.25 kg spool). Rolling forward or backward along the cradle is a separate motion, and it is easier, so it was the weaker case. Both numbers are computed from the geometry and an assumed spool mass, not tested.

| Motion | What resists it | Energy to escape |
|---|---|---|
| Tipping sideways over a guide wall | Wall height (76.8 mm top) | 0.12 J (0.44 m/s) |
| Rolling forward or backward out of the cradle | The cradle arc depth only: chord 69.2 mm on the 100 mm radius gives a 6.2 mm rise | 0.076 J (0.35 m/s) |

Rolling toward the body is stopped after about 12 mm by the pillar and strut area (the spool rim passes 11.8 mm above the cap top at y = 77, computed). Rolling backward has no stop, so it is the likelier escape.

Taller sides do nothing for rolling. Options for rolling (proposed, not modeled):
1. A front and rear lip on the cradle ends. A 15 mm lip lifts the barrier well above the 6.2 mm arc rise.
2. A longer arc. A chord of 100 mm gives 13.4 mm and 120 mm gives 20 mm of rise (computed), at the cost of a taller platform block.
3. A rear stop bar from the frame, reaching over the rear of the platform at rim height.

Status: open. Needs the owner's choice, and a push test with a real spool is the check.

## 24. Cradle end lips and the rear retaining bar (concept render)

How this was established: computed from the spool circle (center y = 155, z = 138.2 after the 2 mm raise, radius 100 mm) and the concept geometry. Not modeled in detail, not printed, not tested. The energies assume a 1.25 kg spool.

Correction to section 23: a 15 mm lip at the cradle arc ends cannot exist, because the spool rim is already there and the lip would collide with it. A barrier can only be as tall as the spool circle allows at its distance from the center. The lip therefore goes at the ends of the platform, as far out as the platform reaches.

| Barrier | Position | Top height | Rise the spool must climb | Energy to escape |
|---|---|---|---|---|
| Today (arc ends only) | y = 120 and 190 | n/a | 6.2 mm | 0.076 J |
| Front lip on the platform | y = 102 to 104.5 | z = 50.9 mm | 12.7 mm | 0.16 J |
| Rear lip on the platform | y = 230.5 to 233 | z = 71.6 mm | 33.4 mm | 0.41 J |
| Rear retaining bar on the Frame | y = 236 to 238.5 | z = 78.6 mm | 40.4 mm | 0.50 J |

Changes this needs:
- The platform plate extends forward to y = 102 (it was 113). The front strut tops are lower than the platform underside from y = 101.2, so they clear (computed).
- The Frame floor extends to y = 240.
- The front is limited to 0.16 J because the body and struts sit close in front of the platform.

The retaining bar here is a thin wall on the Frame behind the platform, with a 2 mm gap to the platform rear lip. It takes a hard hit into the Frame floor and not into the load cell. In the render it is full width. It can be narrowed to two posts at x = +/-33 if a lighter look is wanted.

The renders show the front and rear lips and, in the second set, the bar, with the spool circle drawn in the side view.

## 25. Concept B: one saddle block (cleaner layout, replaces the frame, hood, struts, lips and bar)

Why: the owner found the frame, hood, tall platform walls and rear bar ugly and asked for an overall cleaner design with the rear bar dropped. Concept B is a different form, not a modification of the earlier one.

How this was established: **computed** from the spool circle (center y = 155, z = 138.2, radius 100 mm) and a rough massing model. Not detailed, not printed, not tested. Energies assume a 1.25 kg spool.

The form:
- One block behind the screen body, the same width as the body (125.8 mm), y = 56 to 232, 78 mm tall, with the rear corners rounded. The body and the block are one print. There are no struts, no separate frame floor, no hood walls and no rear bar.
- The top has a saddle: a 73 mm wide slot cut by a 101.5 mm radius cylinder, which gives the spool 1.5 mm clearance on the radius and sides. The side walls of the slot are part of the block, so they cost nothing in load cell stiffness and they rise to the block top.
- A small sensing plate (71 x 70 mm, 70 cm3) sits in an opening in the saddle with a 1 mm reveal line around it. Its top follows the 100 mm spool radius, so the spool rests only on the plate. The plate is the only moving part and the only thing the cell carries.
- The cell, the pedestal, the HX711 and the cell wires are all inside the block, under the plate and under a roof behind it. Nothing is exposed.

Rolling and tipping barrier (computed): the saddle surface rises toward both ends. Rise above the spool rim bottom: about 15 mm at y = 100, 34 mm at the rear end (y = 232), and about 40 mm at the front (the block top meets the saddle at y = 73). That is 0.18 J at y = 100, 0.42 J at the rear and 0.49 J at the front, compared with 0.076 J today. Sideways tipping over the 78 mm walls is about 0.12 J (corrected in section 27; an earlier version of this line wrongly said 0.49 J).

Other effects:
- The NFC card moves out of the moving platform into the fixed side wall of the block. The card and its wires no longer move, which removes the wiring problem of section 11. This was not modeled.
- The platform weight on the cell drops to the 70 cm3 plate (about 85 g in PLA, estimated), and it can no longer tilt more than the 1 mm reveal.
- Printed parts: body with block, plate, top cap, spine cover, and a flat cover strip over the wire groove. That is 5.

Costs and risks:
- A large mostly solid part. The block volume is about 1.2 L before infill (computed). At typical settings the plastic is a few hundred grams and the print takes many hours (not sliced, not checked).
- The saddle must be a solid part with infill. A hollow shell would need supports under the curved roof.
- The pillar service cavity and its snap-on rear cover are now behind the block. Access must be redesigned, for example through a top opening. Not designed.
- The harness route from the pillar cavity to the card pocket is not designed. A groove in the side wall top under a flat cover strip is the leading idea.
- Gluing or bolting the cell fixed end from below needs the floor holes of section 20. Not detailed.

Status: concept, replaces sections 17 to 24 if the owner chooses it. Render files: concept5 (exterior and cutaway).

## 26. Concept B with the load cell flipped (fixed end at the front, owner idea)

How this was established: from the concept B model with the cell rotated. Computed or modeled, not printed, not tested. Energies assume a 1.25 kg spool.

Change: the cell is rotated end for end. The fixed end (wire end) is at the front, y = 90 to 110, and the free end is at the rear, under the plate. The load point is unchanged at y = 155, because the free end holes are 10 mm from the cell end (cell spans y = 90 to 165). The HX711 sits at the front too, y = 100 to 134, x = -35.5 to -15.

What this gains (reasoned):
- The cell wires leave at the front, next to the HX711, and the HX711 is about 50 mm from the pillar cavity where the ESP32 socket is. The harness is much shorter and does not run under the plate or the rear of the block.
- The pedestal and the HX711 pocket sit under the thick solid front of the block, which is stiffer, and the rear part of the block (y > 191) is plain solid with no cavity, so the block can end at y = 215 instead of 232.
- The block shrinks by about 150 cm3 (1035 vs 1189 cm3 before infill).

What it costs:
- The rear barrier is lower. At y = 215 the saddle rises 18 mm above the rim bottom, 0.22 J, against 0.42 J at y = 232. The front barrier is unchanged at about 0.49 J, and sideways tipping over the 78 mm walls is still about 0.12 J (corrected in section 27). If 0.22 J at the rear is too low, the block can be left at 232.
- The reading flips sign. Swap A+ and A- or invert in firmware.
- The pedestal roof and the HX711 pocket roof bridge about 21 mm, the same untested bridge sizes as elsewhere.

Status: recommended over the rear pedestal layout of section 25.

## 27. Concept B with side plates instead of a solid block (owner idea)

Correction first: sections 25 and 26 said the 78 mm side walls give 0.49 J against sideways tipping. That was wrong. It mixed up the rolling barrier with the tipping case. The sideways figure at a 78 mm wall is the same as today, about 0.12 J (section 12, computed, 1.25 kg spool). Wall height 107 mm gives 0.21 J and 136 mm gives 0.44 J (computed).

How this was established: concept massing model, volumes computed from it. Not printed, not tested, no slicer estimate.

Change: the block is replaced by a chassis plus two thin side plates.
- Chassis, printed with the body: the floor (89 mm wide, y = 56 to 215), a front saddle block (y = 56 to 119, x = +/-36.5) that holds the pedestal and the HX711, and a rear saddle block (y = 191 to 215) as the rear roll stop. Between them the floor is open, with the sensing plate sitting above the cell.
- Two side plates, 4 mm thick, 161 mm long, 78 mm tall, printed flat on the bed (no supports, strong in their plane). They stand on the floor edges and close the sides of the blocks and the open middle.
- The HX711 pocket and the cell channel are open on the left side, and the left plate closes them. Removing a plate gives full side access to the cell, the HX711, the bolts and the wiring, so the harness drops in from the side (solves the access problem of sections 11 and 25).
- Volume (computed from the model): chassis 396 cm3 and 44 cm3 per side plate, against 1035 cm3 for the solid block of section 26, before infill. That is about 55% less plastic.
- The rear saddle block is still solid, the same as before. The width behind the body drops from 125.8 mm to about 89 mm, a smaller footprint (computed).

Printed parts: body with chassis, two side plates, sensing plate, top cap, spine cover, wire cover strip. That is 7, up from 5, but all small and flat.

Side plate options (proposed):
- Fit: tabs on the bottom edge into slots in the floor, and a heat-set M3 at each end. Pegs are possible if the owner prefers.
- Height: 78 mm is flush with the body top. 107 mm raises the sideways margin to 0.21 J. Thin plates make this cheap, but they stand above the body top.
- The NFC card pocket goes on the inner face of the right plate with a local thickening (not modeled), so the card is fixed and its wires do not move.

Costs and risks (reasoned, not tested):
- Thin tall plates flex. A 4 mm plate that is 78 mm tall flexes under a sideways hit and should be ribbed or tied at the top by the front block and rear block (not modeled).
- More parts and fasteners than the solid block.

Status: recommended over section 26 because it saves plastic and gives side access. Renders: concept7 (assembled and with the right plate removed).

Owner decision on side plate height: the weigh is short and quick, so the spool does not need to be held stable for long. Side plates stay flush with the body top at 78 mm. The 107 mm and 136 mm options are dropped. The sideways tipping margin stays at about 0.12 J (computed, 1.25 kg spool, untested), which is accepted for a brief weigh. Still open: plate attachment (tabs plus one M3 per end), the NFC pocket on the right plate, and the wire route.

Owner decision on plate fastening: 4 heat-set M3 inserts per side wall (8 total), instead of one per end. Proposed split, not modeled: 2 in the front block and 2 in the rear block, each in a solid boss in the block's side face.

Proposed filament cut for the front block (reasoned, not modeled, not sliced): the flanks beside the cell channel are solid only to hold up the saddle arc. Replace them with a 4 mm front wall, a 4 mm arc skin and 2 or 3 vertical ribs running front to back, open to the side so the side plates close them. Keep solid bosses only at the 4 insert positions and solid walls around the cell channel, pedestal and HX711 pocket. Side-open pockets need no supports when printed upright.

## 28. CAD of the ribbed chassis, thick side plates and the NFC pocket (first model)

How this was established: modeled in `cad/verticalbuddy/archive/vb4/build_vb4.py` (volumes, overlaps and overhangs computed from the mesh by `check_vb4.py`), rendered, not printed, not sliced. Card size (42.7 x 40.4 mm, 6.0 mm thick at the header) comes from the case notes, not from a caliper. The tag position comes from design 02 (25 mm sticker on the flange face, center 85 mm from the spool center, owner turns the tag to the bottom). The 1.25 kg spool and the 100 mm flange radius are assumptions carried over.

Parts modeled: `Chassis` (floor, front block, rear block), `Side_Plate_R` (with the NFC pocket), `Side_Plate_L`. The sensing plate, cell, HX711 and card are reference parts only.

Changes from section 27:
- Side plates are 9.0 mm thick instead of 4.0 mm (x = 36.5 to 45.5). They stand on the bed beside the floor, not on it, so the floor is 73 mm wide. The inner face is lightened: 4 mm rim, 2 mm outer skin, 2.4 mm ribs, solid zones around the screws and the card. Printed with the outer face down, nothing needs support except small bridges (checked below).
- NFC pocket in the right plate, opening to the spool side. Card center y = 155, z = 53.2 (spool center 138.2 minus 85). Pocket 43.5 x 41.2 mm, 7.5 mm deep, leaving a 1.5 mm outer skin. The card's antenna face sits at x = 37.7, so the gap to a tag on the right flange face (x = 35) is 2.7 mm of air and no plastic (computed). Two printed lips hold the top edge, with relief notches behind them so the card can be lifted past a lip. A 5 mm wide, 3 mm deep groove runs forward from the card's front edge, at header height, to y = 112, where it opens into the right flank cavity.
- Front block flanks are hollow, open to the side so the plates close them. The ceiling is a flat 6 mm bridge, then 45 degrees, and always 4 mm below the saddle arc. Two solid insert columns per side run floor to ceiling so they need no bridges. The rear block stays solid: its columns fill it, and a 45 degree roof would leave almost no cavity.
- 4 heat-set M3 inserts per wall (8 total): (y, z) = (82, 48), (108, 30), (198, 28), (207, 36). Insert hole 4.2 mm by 7 mm (assumed for an M3 x 5.7 insert, not checked against the owner's inserts). Screws go through the plate with a 6.4 mm counterbore 2.6 mm deep; M3 x 12 is the length by geometry (assumed, not checked against the owner's stock).
- Cell channel has a gable roof (walls to z = 24, apex 34.4) so it prints without a 21 mm bridge, and runs forward to y = 60. The HX711 pocket roof rises 45 degrees toward the opening. Two wire windows connect the channel to the right flank (NFC cable) and to the HX711 pocket.

Results (computed):
- Chassis 278.7 cm3, against 365.2 cm3 with solid flanks (86.5 cm3 less, 24%). Plates 41.3 cm3 (right) and 38.7 cm3 (left). Total 358.7 cm3, against about 484 cm3 for concept 7 (chassis 396 plus two 44 cm3 plates). These are solid volumes before infill, so the real filament saving is smaller.
- Meshes are watertight. Overlaps of the chassis, plates, card, cell, HX711, sensing plate and spool are all 0 mm3. Closest chassis point to the spool axis is 101.5 mm (1.5 mm clearance). Card back to pocket floor clearance is 0.3 mm.
- Overhangs flatter than about 38 degrees: 491 mm2 on the chassis (mostly flat bridges 4 to 6 mm wide) and 163 mm2 and 92 mm2 on the plates (counterbore roofs and lip relief notches), against 70 000 mm2 of surface on the chassis.

Not verified:
- The merge with the owner's body. The old body mesh has a shelf up to y = 110.6 that overlaps the block by 19.5 cm3, so the real merged print must remove that shelf. A quick union of the two meshes gave 4 pieces, so it was not a clean merge. The channel's opening into the pillar cavity and the cable's last 60 mm are therefore not modeled.
- Whether the PN532 reads a 25 mm sticker at 2.7 mm and how large the read window is. It needs a read test.
- Card orientation (which board face carries the antenna and whether the header is at that corner), lip snap force, 0.3 mm back clearance, the 4.2 mm insert hole and bridges at real print quality. All need a test print.
- The inner faces of the plates show their ribs toward the spool. The spool hides them, but it is a visible choice.

## 29. Wire runs, open-top base and separate saddle caps (replaces the ribbed front block of section 28)

How this was established: modeled in `cad/verticalbuddy/archive/vb5/build_vb5.py`, checked by `cad/verticalbuddy/archive/vb5/check_vb5.py` (log in `cad/verticalbuddy/archive/vb5/check_log.txt`), rendered. Not printed, not sliced. The pillar rear face (y = 67.6) and the open cavity behind it (x +/-14.5, floor at z = 7, open at the rear and top) were measured on the owner's body mesh. The sockets, plug types and the HX711 pad layout come from `docs/reference/bom-verticalbuddy.md` and the case notes and are not checked on the hardware.

Owner requirements carried into this step (from earlier sections and the owner's messages):
- Every wire is soldered on the bench and the harness is dropped in; nothing is soldered after a part is installed.
- Channels are open at the top. No cable ties; printed snap barbs hold the bundles.
- Soft 28 AWG silicone wire, bundles about 1.8 mm (assumed). Bends of about 2.1 to 2.4 mm radius or more.
- Wire colors: red = 3V3 and E+, black = GND and E-, green = data (SDA, DT, A+), white = clock (SCL, SCK, A-).
- The PN532 plug goes into P4 before the display seats on its pegs. M3 only.
- The HX711 sits near the screen, and the cell's wire end is the fixed end at the front.

Structure (changed):
- The curved part is now two separate caps, `Cap_Front` and `Cap_Rear`. Each is a 4 mm arc skin with two webs and one insert boss, printed on its side (x axis up) so the arc prints as a plain extrusion with no supports. Cap_Front 40.5 cm3, Cap_Rear 25.6 cm3 (computed).
- The base (`Base`, 92.1 cm3, printed with the body, floor on the bed) is open-topped: floor, front and rear walls 32 mm high, spine walls beside the cell channel, and posts. Everything is a trough open to the top, so the harness lies in from above and the caps then close it.
- The base now starts at the pillar rear face, y = 67.6 here (corrected to 68.0 in section 31, where the install test measured the pillar). A 29 mm wide mouth in its front wall lines up with the pillar cavity.
- Plates keep 9 mm and now start at the same face (67.6 here, 68.0 after section 31). Four inserts per wall: front cap (y 82, z 50), front base (115.5, 18), rear base (198, 14), rear cap (207, 38). The cap screws hold the caps; the base screws hold the plates. To lift a cap, remove its two screws (one per side).
- Totals (computed, solid volume before infill): 240.0 cm3 for base, two caps and two plates, against 358.7 cm3 in section 28 (33% less).

The three runs (all open-top lanes: 3.4 mm channel, 1.2 mm walls, 4 mm high, a pair of 0.7 mm barbs on straight stretches, 2.0 mm mouth; 45 degree corners with 5 mm legs):

| Run | From | Route | Modeled length | Tightest bend |
|---|---|---|---|---|
| PN532 (red, black, green SDA, white SCL) | Card in the right plate, wire exit at its front edge, header height | 5 mm groove in the plate (retaining lips, 2.0 mm mouth) forward to y = 113, over the base post, down into the right trough, along x = 24 to y = 80, through an open-top notch in the right spine wall, across the cell channel at x = 6, out the mouth | 109 mm | 2.3 mm |
| HX711 out (red 3V3, black GND, green DT, white SCK) | HX711 front edge at x = -25 | Left trough lane at y = 73.5, through a notch in the left spine wall, out the mouth at x = -8 | 24 mm | 3.1 mm |
| Cell pigtail (red E+, black E-, green A+, white A-) | Cell fixed end (front), z = 17 | Down to a lane at y = 84, through a notch in the left spine wall to the HX711 input edge | 28 mm | 3.1 mm |

The HX711 board lies at x -35.5 to -14.9, y 76.6 to 110.6 (34 x 20.6 mm). The two output lanes leave through the mouth on either side (NFC right, HX711 left), so no run crosses another.

Install order (proposed, matches the open-top rule):
1. Bench: solder the card, the HX711 pads and the cell pigtail; crimp the plugs. Plug P4 and the Expand socket before the display seats on its pegs.
2. With the body, base and both plates in place, caps and sensing plate off: lift the card past its two lips into the right plate pocket from the inside, press the bundle into the plate groove, run it down and into the lane.
3. Lay the HX711 and its two bundles, then lower the cell onto the pedestal.
4. Close with the two caps (two screws each side), then the sensing plate.

Checks (computed on the meshes):
- Parts do not overlap each other or the cell, HX711, card, spool or sensing plate (all overlaps 0 mm3). Closest cap point to the spool axis is 101.5 mm.
- Each wire modeled as a 0.9 mm radius tube: no point of the tube is inside the base, plates, cell, HX711 or card in its final position, and every lane-level sample has a clear vertical column above it (0 blocked), so each run drops in from above. The groove section of the NFC run is placed sideways, from the open middle.
- Overhangs flatter than about 38 degrees: base 77 mm2 (insert hole tops), caps 14 mm2 each, plates 198 and 92 mm2 (counterbore roofs, lip reliefs). No supports in the printed orientations.

Not verified or not modeled:
- The run from the mouth to P4 and the Expand socket inside the pillar. Sockets, plug sizes and the Expand pin order are unconfirmed, so the modeled lengths stop at the mouth. Cut long (the earlier build notes used about 100 mm extra as a guess).
- The cell pigtail is 53 to 91 mm and the run is 28 mm, so 25 to 63 mm of slack must be stowed. No stowage is modeled.
- Which HX711 edge carries the cell pads and which carries the output header was assumed (cell on the edge toward the channel, output on the front edge).
- The 1.8 mm bundle, the 0.2 mm barb squeeze, the plate groove lips and the lane fit need a test print and a real harness.
- The merge of the base with the owner's body mesh (the old shelf overlap from section 28). Cap strength and rattle are untested.

## 30. SHT31 temperature and humidity sensor in VerticalBuddy (design, written before the CAD)

Requirement (owner, this step): add the SHT31 to VerticalBuddy. Carried over: pre-soldered harness, open-top lay-in wiring, no cable ties, M3 only, PLA Pro, no new purchases if avoidable.

Decisions and why:
- No new socket and no new GPIO. The SHT31 is an I2C device (default address 0x44, the PN532 is 0x24), so it shares the PN532 bus. Its four wires (3V3, GND, SDA, SCL) are spliced onto the PN532 bundle on the bench, in the same colors. The PN532 data pair is crossed at the plug on the owner's unit (section 21 notes); because the splice uses the wire colors of the NFC bundle, the SHT31 inherits whatever the PN532 wires carry, so SDA and SCL stay correct without a second decision.
- Location: the rear base block (y 191 to 215), which is empty, is 90 mm or more from the display ESP32 and the HX711, so their warmth reaches the sensor least.
- Mount (owner's call): the board's single mounting hole takes a printed pin, no screw, and there are no pocket walls, rails or lips. The hole is in a corner, at the end opposite the wiring (owner's statement; M3 size). A 6 mm seat under the hole holds the board at z 7.5, the pin passes through the hole and ends in a slit head (0.6 mm slit, 0.3 mm snap lip with a 45 degree lead-in) that squeezes through and snaps over the board. Two plain 3 mm feet under the front side keep the board level. The board can still pivot a little about the pin; the harness and the cap above (more than 15 mm higher) limit it.
- Air path: three 1.6 mm vent slots through the right plate (y 203 to 210.5, z 8 to 18) open into the plate's lightened cavity, which is open to the base interior. With no pocket walls the whole board is in open air.
- Wire run: one spur lane on the base floor from the NFC splice point (x 24, y 108) straight back to the pocket, under the sensing plate (its underside is at z 26.2; the lane top is at z 9). It crosses the front block's rear wall and the rear block's front wall through two open-top notches (4 mm wide) so it lays in from above like the other runs. Straight lane, about 88 mm, barbs every 30 mm.
- Board model (14 x 11 mm and 1.6 mm PCB from the earlier case work, where they were estimates; not measured here): long axis along x at x 11 to 25, y 199.4 to 210.4, pads on the +x end, one 3.2 mm hole (M3 size per the owner; 3.2 mm is a typical clearance, not measured) in the -x, +y corner, 2.5 mm in from each edge (the 2.5 mm offsets are assumed). Pin 2.8 mm shaft, 3.4 mm head.
- ESPHome: the sht3xd platform on the existing I2C bus, address 0x44. Not written or tested here (no flashing).

Known limits to state up front: the sensor shares a bus with the touch controller and PN532, so a long spur adds capacitance (about 100 mm of 28 AWG is small against the 400 pF I2C limit, but it was not measured); the reading is air inside the case, not the filament box, and will read warm if the case warms; the board size, pad edge and chip height are assumptions to confirm on the real board.

### 30 results (built in `cad/`, checked by `cad/verticalbuddy/src/check.py`, log in `cad/check_log.txt`)

Changed parts: `Base` (spur lane, two wall notches, pin mount, gap in the right lane wall at y 106.5 to 110.5) and `Side_Plate_R` (three vent slots). `Cap_Front`, `Cap_Rear` and `Side_Plate_L` are unchanged. Lane barbs are now placed about every 30 mm instead of once per segment.

Computed on the meshes:
- No overlaps between printed parts, the cell, HX711, card, spool, sensing plate or the assumed SHT31 board (the pin passes through a 3.2 mm hole with 0.2 mm radial clearance on the shaft; the 6 mm seat ends 0.1 mm short of the rear wall). Closest cap point to the spool axis is still 101.5 mm.
- Spur run (red 3V3, black GND, green SDA, white SCL from the NFC splice to the pads end): 96 mm modeled, tightest bend 6.2 mm, no point of the 0.9 mm tube inside a solid in the final position, every lane sample drops in from above. The wire passes beside the board's +x corner (0.4 mm clear) and the base post (0.3 mm clear), which is tight.
- The three earlier runs are unchanged (NFC 109 mm, HX 24 mm, CELL 28 mm, same bend radii, all clear).
- Solid volumes (after the section 31 fixes): Base 91.5 cm3, Cap_Front 40.0, Cap_Rear 25.4, Side_Plate_R 41.9, Side_Plate_L 39.8, total 238.4 cm3 (the sensor adds almost nothing because the two wall notches remove about as much as the lane and pin add).
- Overhangs flatter than about 38 degrees: base 80 mm2 (was 77; the extra is the 0.3 mm pin head lip), plates unchanged. No supports.

Not verified or not modeled:
- The SHT31 board size, hole offsets from the corner and the exact diameter, which end carries the pads, and the chip height (all assumed). The pin needs a test print: a 0.2 mm radial fit and a 0.3 mm head lip on a 2.8 mm PLA pin may be too stiff or too loose, and the slit pin can crack if printed with layers across it (print it standing, as modeled).
- Whether the 3V3 line has current margin for the PN532, display touch controller and the SHT31 on the P4 pigtail (the SHT31 draws well under 1 mA, but the pigtail current was not measured).
- Bus capacitance with the extra 96 mm, and the splice itself (a four-wire Y on the bench).
- Airflow and the warm-case offset: the sensor was placed far from the ESP32 but no temperature was measured. Plan on a one-point offset in ESPHome after a week of readings against a reference.
- The ESPHome entry (`sht3xd`, address 0x44) was not written, flashed or tested. Per the repo rules it needs its own design and an owner flash.


## 31. Fit and install test of the build (computed on the CAD; found and fixed four defects)

How this was established: `cad/verticalbuddy/src/install_test.py` replays the install order of sections 29 and 30 as rigid-body sweeps and boolean overlaps on the meshes (collision means more than 0.5 mm3 of overlap), against the owner's body mesh and the reference parts. Log: `cad/install_test_log.txt`. No part was printed or fitted by hand; this is a geometry test, not a physical one.

Defects found and what was done (five):
1. Pillar face. The body mesh's pillar reaches y = 68.0, not 67.6 (measured: max y of the pillar vertices at x +/-21.5, z 56.8). The front block overlapped it by 0.4 mm. `YB` is now 68.0 in `build_model.py`; mouth, lanes and plates follow it.
2. Old shelf. The owner's body has a 4 mm floor shelf (z 0 to 4, x +/-62.9) running back to y 110.6. It overlapped the base by 12.4 cm3 and each plate by 1.5 cm3. Remedy: cut the body at y = 68.0 (a trimmed copy; the owner's original file is untouched). The trimmed body fuses with the base into one solid, 198.3 cm3, watertight, one piece (`cad/verticalbuddy/stl/Body_Merged.stl`). Three parts (Base, both plates) are checked against the trimmed body with 0 overlap. Not resolved: the owner's decision whether the body and base print as one piece (Body_Merged) or as two glued or screwed parts.
3. Floating barbs. The lane barbs were separate shells 0.0 mm from the wall, so the Base was 9 pieces: the 8 wedges would have printed in the air. The barb root is now buried 0.1 mm in the wall (slope kept at 45 degrees); every printed part is now one solid piece.
4. Cap side clearance. The caps were exactly as wide as the gap between the plates (0.0 mm per side), so they could not be lowered in. Caps are now 0.3 mm narrower per side (`CG`). The insert holes stay at the cap ends, so each M3x12 screw engages about 5.3 mm of the insert instead of 5.6.

5. Missing cell bolt features. The Base had no insert holes in the pedestal and no access holes in the floor, so the cell could not be bolted (found while writing the new install steps; the earlier checks did not model the bolts). Added: two 4.2 mm, 7 mm deep insert holes in the pedestal top (y 94.8 and 105.2, from the cell's 10.4 mm hole spacing in `params.scad`, not calipered) and two 6 mm access holes through the floor under the free end (y 149.8 and 160.2). Base volume 91.5 cm3.

Install steps replayed (all pass after the fixes):
- Bed fit: largest footprint 147 x 78 mm (plates), tallest part 72 mm (a cap on its side), inside a 256 x 256 mm bed. The X2D bed size is from memory, not looked up.
- HX711 lowered from above into the base with plates on: clear.
- PN532 card into the right plate pocket: a collision-free path exists. The card enters tilted up to 20 degrees about the y axis, seats flat, and needs no lift. Searched family: x offset 24 mm, lift -1 to 3 mm, tilt up to 30 degrees. The path was found for a rigid card; the real 1 mm lips may need a gentler hand and a test fit.
- Cell lowered onto the pedestal: clear.
- SHT31 board lowered onto its pin: clear of the seat, feet, walls and posts. The pin head squeezes 0.1 mm per side through the 3.2 mm hole, relieved by the slit (assumed hole size).
- Both caps lowered between the plates with the cell, HX711 and SHT31 in: clear, 0.3 mm side gap, seated on the base walls with 0 overlap.
- Sensing plate envelope and the spool (R100 x 70) lowered straight down: clear.
- Cell bolts: a 9 mm washer and bolt lowered from above at each fixed-end hole has a clear column, the shaft clears the insert hole, and a 5.5 mm head passes up through each 6 mm floor hole. Driving the free-end bolts needs the driver from below, so the unit must be lifted for that step (not modeled).
- Screws: M3x10 engages the insert 3.6 mm, M3x12 engages 5.6 mm (the standard insert is about 5.7 mm long), M3x14 bottoms out and must not be used. Use M3x12.

Not tested (no model of it, or not in this repo's CAD): the PN532 plug and the Expand plug going into P4 and the Expand socket before the display seats on its pegs; the run of the harness inside the pillar from the mouth to those sockets; the display pegs, spine cover and top cap; the cell's bolts and the sensing plate's mounting; the splices and the plugs themselves (cable bundle size, crimp or solder); the wire climb from the lane (z 6) over the pillar's cavity floor (z 7) at the mouth, which needs about 2 mm of lift in the first 5 mm of wire and was not modeled; the force to snap the pin head and the card lips; print tolerances of every fit. These need the owner to print and try.


## 32. Independent replay of the install steps and what changed

How this was established: a separate agent, given only the rewritten `docs/builds/verticalbuddy-assembly.md` and the current files, wrote its own sweeps and arithmetic (scripts were under `/tmp/agent_test/` in the session, not kept) and read `install_test.py` and its log only after its own runs. It wrote nothing outside its scratch folder. Its report agreed with the passes of section 31 except where noted below.

Findings and what was done:

| Finding (agent) | Disposition |
|---|---|
| Counterbore 2.6 mm, ISO 4762 M3 head 3.0 mm: the head sits 0.4 mm proud | Fixed in CAD: counterbore 3.2 mm (`CB_DEPTH` in `build_model.py`). Plate screw now runs 5.8 mm through the plate and engages 6.2 mm (base) and 5.9 mm (caps). |
| Barbs and plate lips leave a 2.0 mm opening for a 1.8 mm bundle, so they cannot hold it | Fixed in CAD: opening 1.5 mm (barb 0.95 mm, plate lips 1.75 mm each), so the bundle presses in with about 0.3 mm of squeeze. The lay-in check now uses a 0.7 mm column half-width. Squeeze on real silicone wire is untested. |
| `Base.stl` not watertight in trimesh: one edge shared by four faces where a spine wall corner touched the mouth edge of the front wall | Fixed in CAD: a 1.5 x 1.5 mm block overlaps the spine end into the front wall. All five parts are now watertight, one piece each (checked with trimesh). |
| `Cap_Front` front face 0.005 mm from the pillar rear face (a 0.05 mm shift gives 1.3 mm3 overlap) | Fixed in CAD: the front cap starts 0.3 mm off the pillar. |
| Card pose: free at 20 degrees only if about 0.2 mm or more below nominal height; 25 degrees found none | Instruction rewritten (enter about 1 mm low at about 20 degrees). The earlier search path already started 1 mm low, so the first test was not wrong, but the instruction omitted it. |
| Splice stated at 45 mm from the card end; the CAD path gives about 57 to 60 mm | Instruction changed to about 60 mm, verify on the harness. The 120 mm spur cut then leaves about 24 mm of margin. |
| Cut lengths: "about 100 mm extra" does not match 300 - 109 = 191 and 280 - 24 = 256 | Instruction rewritten: the cuts are generous on purpose, the pillar run is a guess (about 100 mm), trim after a dry fit. |
| "134.5 mm along y" matched no card edge | Removed. |
| Cell row said "28 mm in the lane"; the lane is only 12.7 mm of it | Relabeled (28 mm from the cell end to the HX711 edge). |
| A 9 mm washer cannot pass the 6 mm floor hole at the free end | Documented; free-end washer use left open (the 5.5 mm head passes). |
| Step 1 said "plug" while the ends are bare and the plug type is undecided | Reworded; undecided. |
| "The HX711 relies on the cap above it" is false (the cap ceiling is more than 35 mm above the board) | Corrected: the board has no fastening. Open item: its mounting holes are not in the repo. |
| SHT31 on green (SDA) may land on the display's SCL, depending on which labels are the swapped ones | Not resolved by calculation. Instruction added: if the scan finds the PN532 but not the SHT31, swap SDA and SCL at the SHT31 pads. Section 30's statement that the SHT31 "inherits" the crossing holds only if the card's pad labels are the right ones. |
| Plates and the pillar-side seats touch the owner body at y = 68.0 with zero gap | Left as is (a butt joint to the body shelf); listed as a tolerance risk. |
| HX711 front edge has 0.2 mm to the lane wall (0.3 mm shift in y collides) | Left as is; listed. The HX711 board size is the assumed 34 x 20.6 mm. |
| Barbs and groove lips do not hold the NFC bundle over the base post (about 40 mm of free drop) | Documented in step 6; no retention added. |

After the fixes: `install_test.py` passes with no failures and 5 info lines (the info lines are the untrimmed-body overlaps that the trim resolves, and the M3 x 14 screw that bottoms out). `check.py`: no overlaps, every wire final-position clear and drops in from above. Solid volumes: Base 91.5 cm3, Cap_Front 39.9, Cap_Rear 25.4, Side_Plate_R 41.8, Side_Plate_L 39.7, total 238.4 cm3. Not re-run: the independent agent's own scripts against the fixed files (the fixes were checked only with `install_test.py` and `check.py`).


## 33. HX711 mounting pins

How this was established: the hole pattern was scaled from one photo of the owner's board (blurry, shot from above in its bag), using the 34 x 20.5 mm outline for scale (photo aspect 1.66 matches 34/20.5). Hole diameter about 3.0 mm, centers about 14.7 mm apart, 4.4 mm from the header edge, about 3 mm from each side edge. Not measured with calipers.

Design: two printed pins on the base floor at x -32.55 and -17.85, y 81.0, shaft 2.6 mm, 0.3 mm slit heads like the SHT31 pin. The board lies on the floor (floor z 5.0), so no seat is needed. The header edge faces the front (y 76.6), which is where the HX lane gap is; this orientation is taken from the existing model, not confirmed against the photo's board orientation (the photo shows the 4-pin header at the top edge and the 6-pad cell strip at the bottom).

Result: `install_test.py` passes with no failures and 5 info lines with the board modeled with 3.3 mm holes (a rigid test cannot show the slit head closing to pass a 3.0 mm hole). `Base.stl` and `Body_Merged.stl` are watertight, one piece each. Not re-run: the six illustrated renders (they predate the pins). The 3MF was rebuilt with the new Body_Merged (not opened in Bambu Studio).

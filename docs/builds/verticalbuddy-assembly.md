# VerticalBuddy build instructions (open-top base, saddle caps, SHT31, sensing plate, screen pegs)

Status: these steps were replayed on the CAD meshes by `cad/verticalbuddy/src/install_test.py` and `cad/verticalbuddy/src/install_test_display.py` and by separate agent runs whose findings were applied (design 11, section 1.5). Display board facts are in `docs/builds/verticalbuddy-display-board.md`. The owner reported on 2026-12-06 that VerticalBuddy has been printed, assembled and tested, and that it works. No measurements, fit results or changes were reported with that, so every number here is still the design value, and the items marked **verify** and the Not verified list below have no recorded result. The earlier arm-based instructions were removed from the tree and remain in the repository history.

Order: wiring and soldering on the bench (Part A), print and prepare the parts (Part B), assemble (Part C), first power-up (Part D). Wiring comes first because the harness is finished and tested before it goes in, and nothing is soldered after a part is installed (owner's rule, design 11, decision 8). The pre-built harness was checked against the CAD for length, for later parts dropping onto it and for the display run (design 11, decision 8).

## Part A. Wiring and soldering

### A1. What you need

- 28 AWG fine-stranded silicone wire in red, black, green and white; soldering iron, flux, heat shrink 1.5 mm, flush cutters, wire strippers, a multimeter.
- For the build: a heat-set insert tip for the soldering iron, a 2.5 mm hex key (a long one, or a magnetic bit and driver, for the free-end bolts from below), tweezers, thin CA glue.
- The PN532 card, the HX711 board, the load cell (keeps its own pigtail) and the GY-SHT31-D board.
- A way to power the ESP32 display board on the bench so the harness can be tested before it goes in (A8).

### A2. Set the PN532 mode first

Set the card to I2C: switch 1 ON, switch 2 OFF. The card reads the switches at power-up only, and it cannot be reached once it sits in the plate pocket.

### A3. Colors

Red is power, black is ground, green is data, white is clock. The same four colors are used on every bundle.

| Color | PN532 and SHT31 | HX711 out | Load cell pigtail |
|---|---|---|---|
| Red | 3V3 | VCC (3V3) | E+ |
| Black | GND | GND | E- |
| Green | SDA (card SDA pad) | DT | A+ |
| White | SCL (card SCL pad) | SCK | A- |

Check the cell's own wire colors before soldering. The seller's kit was not checked. If the weight reads negative when pressed, swap A+ and A- or flip the sign in firmware.

### A4. Cut the wire

| Bundle | Modeled run | Cut to | Ends |
|---|---|---|---|
| PN532, 4 wires | about 110 mm from the card to the mouth of the base | 300 mm | card pads at one end, bare tinned at the other |
| SHT31 spur, 4 wires | 96 mm from the splice to the board's pads | 120 mm | SHT31 pads at one end, soldered to the PN532 wires at the other (A6) |
| HX711 out, 4 wires | 24 mm from the HX711 to the mouth | 280 mm | HX711 pads at one end, bare tinned at the other |
| Load cell pigtail | 28 mm from the cell's end to the HX711 edge, of which 12.7 mm is in the lane (the kit wire is 53 to 91 mm) | 45 mm from the cell end: trim the HX711 end before soldering, so no slack is left to stow | soldered to the HX711 E+, E-, A-, A+ pads |

The run from the base mouth to the display sockets was routed on the CAD (`cad/verticalbuddy/src/harness.py`, voxel shortest path with 1.8 mm clearance, 2 mm grid): about 70 mm from the mouth up the open rear of the pillar to just behind the divider notch, then about 14 mm more to P4 (about 84 mm in all) or about 34 mm more to the second socket (about 104 mm in all; the second figure includes a fixed 20 mm estimate along the chamber, not routed geometry, which is **assumed** to be Expand, see `docs/builds/verticalbuddy-display-board.md`). Both cables pass through the one divider notch (x -19.5 to -9, 10.5 mm wide). Add 40 to 50 mm of slack at each end for the plug. The cuts (300 mm PN532, 280 mm HX711) are generous on purpose; trim after a dry fit. **Verify** against the real case. The cell pigtail is trimmed to 45 mm so its slack is about 17 mm.

Twist each bundle loosely (about one twist per 15 mm). A bundle of four 28 AWG silicone wires is modeled as 1.8 mm across, and the lanes are sized for that, so add no sleeving along the length. Tin the bare ends.

### A5. PN532 end and board end

1. Solder the four wires to the card's 4-pin header pads. Keep joints flat and short. The pocket takes the card up to 6 mm thick at the header.
2. The wires leave from the front, bottom corner of the card. Dress them straight toward the front.
3. SDA and SCL cross at the board end: on this build the card was only detected with them swapped (2026-11-14). The green wire (card SDA pad) goes to the board's SCL pin and the white wire (card SCL pad) to the board's SDA pin. Confirm with the I2C scan (A8).
4. Board end, I2C socket P4 (1.25 mm, BOM and vendor wiki): pin 1 = 3V3, 2 = GND, 3 = SCL, 4 = SDA. Red to pin 1, black to pin 2, green (from the card SDA pad) to pin 3, white (from the card SCL pad) to pin 4.

### A6. SHT31 splice

1. About 60 mm from the card end of the PN532 bundle (the point where the bundle reaches the start of the lane), strip a 3 mm window on each wire, staggering the four windows by 5 mm. **Verify** the distance on the real harness: it is the modeled path from the card's wire exit to the lane start (about 57 to 60 mm), not a measured one.
2. Solder each SHT31 spur wire to the PN532 wire of the same color: red to 3V3, black to GND, green to the wire from the card SDA pad, white to the wire from the card SCL pad. Heat shrink each splice separately.
3. SHT31 end: solder the four spur wires to the board's VIN, GND, SDA and SCL pads. Pad order and which edge carries them were assumed (pads on the +x end of the board); read the board's silkscreen. Leave ADDR and ALERT open (address 0x44).
4. The SDA and SCL crossing on this build is unexplained: it is not known whether the card's pad labels or the P4 labels are the swapped ones. The splice above follows the card's pad labels. If the I2C scan (A8) finds the PN532 but not the SHT31, swap the SDA and SCL wires at the SHT31 pads.

### A7. HX711 end and cell

1. HX711 header (VCC, DT, SCK, GND): red, green, white, black from the HX711 bundle.
2. Cell end: solder the cell's wires to E+, E-, A-, A+.
3. Board end: DT to GPIO14 and SCK to GPIO21 on the Expand socket, power from the I2C socket's 3V3 and GND (splice onto pins 1 and 2 of its pigtail). The Expand pin order is not in the vendor wiki, so check the vendor schematic first.
4. A bare 28 AWG end cannot grip a 1.25 mm socket, so solder each bundle's board end to the matching wires of an MX1.25 4-pin pigtail (BOM) and heat-shrink the joints.

### A8. Bench test before anything goes in

1. Connect the card, the HX711, the cell and the SHT31 to the display board and power it.
2. Flash `firmware/verticalbuddy.yaml` from the repository root yourself (design 06). The I2C scan in the log should find the PN532 (0x24) and the SHT31 (0x44), and holding a tag on the card should show a read.
3. Read the HX711 raw value and press the free end of the cell: it should change and return. The scale reads `Scale not calibrated` until it is calibrated in Part D.
4. Wiggle every joint during the test. A power LED can stay on with a broken data line.
5. Only after this passes, heat-shrink the joints, dress the bundles and label each end.

## Part B. Print and prepare the parts

1. Print from `cad/verticalbuddy/stl/` (or the four-plate `cad/verticalbuddy/3mf/VerticalBuddy.3mf`, which is not opened in Bambu Studio):
   - `Body_Merged`: the display body from the repo's `build_case.py`, trimmed at y = 68.0 and fused with the base, with the four screen pegs and the snap grooves. It prints as one part, floor down. `Base.stl` is already inside it, so do not print that separately. The owner mesh `Case_Body_assembled.stl` has no snap grooves and is not used (see `docs/builds/verticalbuddy-display-board.md`).
   - `Cap_Front` and `Cap_Rear`, each on its side (the x axis up).
   - `Side_Plate_R` and `Side_Plate_L`, outer face down.
   - `Sensing_Plate`, flat underside down, curved top up (0.12 mm layers with ironing advised for the curved top).
   - `Spacer_Ring`: print two, flat.
   - `Faceplate`, front face down, clamp posts and fingers up.
   - The spine cover is the reader case's part (`cad/reader-case/`), used as is (its fit against the new base was not checked; the base starts at y = 68.0).
2. Heat-set inserts (M3, 4.2 mm holes, 7 mm deep, about 5.7 mm long assumed, **verify** with a test insert): 2 in the pedestal top (from above), 4 in the base posts (from the sides, at y 115.5 and 198), 2 in each cap (from the ends), 2 in the underside of the sensing plate. 12 in all.
3. Hardware: M3 x 12 socket head screws, 8 (4 per plate). The plate screw runs 5.8 mm through the plate after the 3.2 mm counterbore (the 3.0 mm head sits inside it), then engages 6.2 mm in a base insert and 5.9 mm in a cap insert (the 7 mm hole is deeper than the 5.7 mm insert). M3 x 10 engages only 4.2 mm and M3 x 14 bottoms out. The inserts are only about 5.7 mm long, so real thread engagement stops at 5.7 mm and the screw tip sits 0.2 to 0.6 mm past the insert. Four M3 bolts for the cell: two at the fixed end with 9 mm washers, and two at the free end (head 5.5 mm, up through the 6 mm floor hole, so no 9 mm washer there). The free-end bolts are M3 x 22 (6.3 mm into the plate insert; M3 x 20 gives 4.3 mm and M3 x 25 bottoms out). The fixed-end bolts are M3 x 20 with a 0.8 mm thick washer (computed by the replay agent: the tip stops at z 4.0, above the 3.5 mm hole bottom, with 5.7 mm of engagement; M3 x 22 would bottom out). **Verify** on the real cell. The display needs no screws: the four printed pegs replace the four M3 x 8 screws.
4. Check the printed SHT31 pin on the base: it prints standing. Do not trim the slit head.

## Part C. Assembly (this is the order the install test replays)

| Step | Action |
|---|---|
| 1 | Before anything else, plug the PN532 harness pigtail into P4 and the HX711 harness pigtail into the Expand socket, with its power on the I2C socket's 3V3 and GND (A7). The display must not be on its pegs yet. The pillar cable route was computed in `cad/verticalbuddy/src/harness.py`. |
| 2 | Put the heat-set inserts in (B2). |
| 3 | Set `Body_Merged` on the bench. Put the right plate (card pocket) and the left plate against the sides. Fit the base screws (M3 x 12, y 115.5 z 18 and y 198 z 14, one per side per position). The cap screws come later. |
| 4 | Lower the HX711 into the left trough from above (x -35.5 to -14.9, y 76.6 to 110.6), pin header toward the front. Press its two corner holes onto the two printed pins until the slit heads snap through; the board then lies on the floor held by the pins. The holes are about 3.0 mm, read from a blurry photo and not measured, so **verify** the pin fit on the real board. |
| 5 | Hold the card tilted about 5 to 20 degrees about the y axis, top edge first, and about 1 to 1.5 mm below its final height (two separate searches on slightly different card models found a path at 20 degrees with 1 mm and at 5 to 12.5 degrees with 1.2 to 1.4 mm; the real pose depends on the card, **verify**). Slide it into the right plate pocket from the inside, then level it and raise it into place. Press the wires into the groove, then press `Plate_Cover` into its seat from the inside: it sits flush with the plate face and hides the card, the wires and the groove (design 11, decision 11). Four small snap arms on its top and bottom edges click behind a lip in the seat. To remove it, lift a corner with a fingernail. At nominal height and 20 degrees the top edge catches the lips (the test found it free only when about 0.2 mm or more lower), and 25 degrees or more found no path. Its wires leave from the front. |
| 6 | Lay the harness. NFC bundle: press it into the plate groove (retaining lips), over the base post, into the lane at x = 24, forward to y = 80, across the notch in the right spine wall, to x = 6 and out the mouth. SHT31 spur: from the splice straight back along the floor lane at x = 24, through the two wall notches to the SHT31 corner. HX711 bundle: from the board's front edge across the left spine wall to x = -8 and out the mouth. All lanes are open on top. The barbs and the plate lips leave a 1.5 mm opening for the 1.8 mm bundle, so it presses in with about 0.3 mm of squeeze (not tested on real silicone wire). Between the groove and the lane the bundle crosses the top of the right front post and drops down its front face: press it into the 12 mm retaining channel on the post face (3.4 mm wide, 1.5 mm lip opening, from the front), then curve it through the gap in the lane wall into the lane, entering at y = 100 heading forward. The modeled tightest bend is 3.8 mm radius, so leave the bundle in a smooth curve and do not pull it taut. |
| 7 | Press the SHT31 board over its pin (hole in the -x, +y corner). The slit head snaps over the board. Two feet under the front side keep it level. |
| 8 | Lay the cell pigtail in its lane at y = 84 (across the left spine wall notch). Lower the load cell onto the pedestal from above, fixed end at the front. |
| 9 | Fixed end: two M3 bolts with 9 mm washers down from above into the pedestal inserts (y 94.8 and 105.2). |
| 10 | Lower `Cap_Front` and `Cap_Rear` straight down between the plates (0.3 mm gap per side; the front cap also stands 0.3 mm off the pillar's rear face). Fit one M3 x 12 screw per side per cap through the plate into the cap insert (y 82 z 50 and y 207 z 38). |
| 11 | Free end: place the two printed `Spacer_Ring` on the cell at the free-end holes, lower the `Sensing_Plate` straight down onto them (the plate clears the plates, caps, cell and stops by at least 1.0 mm in the model). The two M3 x 22 free-end bolts go up from below through the 6 mm holes in the floor, through the cell and the rings, into the plate inserts (5.5 mm heads pass, 9 mm washers do not), so the unit must be lifted or tipped for this step. Nothing locates the loose rings: put a dab of thin CA glue under each ring on the cell top so it stays over its hole, and find the cell hole with the bolt before the plate goes on (blind, hard for a first try). The two overload stop posts on the floor stand 1.0 mm below the plate; the cell's real deflection is unknown, so measure the plate drop under a known weight and trim the posts if needed. |
| 12 | Lower the spool from above, seat it on the sensing plate saddle, with 1.5 mm to each plate. |
| 13 | Display: with the harness already on P4 and the second socket (step 1), drop the display PCB onto the four pegs from the front (3.2 mm hole assumed; the model passes the board straight down the screen normal). Nothing is staked, screwed or heat-set on the screen face. Route the two cables up through the divider notch. Lower the `Faceplate` along the screen normal until the two barbs click into the grooves; its four clamp posts end 0.1 mm in front of the PCB and keep it on the pegs. Snap on the existing spine cover. Not verified on a real part: peg and PCB hole fit, the faceplate snap, window alignment, and the cover. |

## Illustrated steps

Rendered from the CAD meshes by `cad/verticalbuddy/src/steps.sh` (center position). These are seven stages, not the 13 steps of Part C: the plates are fitted at step 3 and the caps at step 10, and the images show the caps first only so the interior stays visible. Stage 1 shows the screen pegs on the fused body. The sensing plate, spacer rings, side plates, caps and faceplate are the generator's parts; the load cell, bolts, boards, display and wires are simplified stand-ins (a bar, cylinders, boxes and 1.8 mm tubes), not their real shapes.

![Stage 1: Body_Merged on the bench, open top.](../images/verticalbuddy/s1_base.png)

*Stage 1: Body_Merged on the bench, open top.*

![Stage 2: HX711 and SHT31 placed, wires pressed into the lanes.](../images/verticalbuddy/s2_boards.png)

*Stage 2: HX711 and SHT31 placed, wires pressed into the lanes.*

![Stage 3: load cell on its pedestal with the four bolts.](../images/verticalbuddy/s3_cell.png)

*Stage 3: load cell on its pedestal with the four bolts.*

![Stage 4: caps down over the lanes.](../images/verticalbuddy/s4_caps.png)

*Stage 4: caps down over the lanes.*

![Stage 5: side plates and the PN532 card.](../images/verticalbuddy/s5_plates.png)

*Stage 5: side plates and the PN532 card.*

![Stage 6: the sensing plate on its two spacer rings.](../images/verticalbuddy/s6_final.png)

*Stage 6: the sensing plate on its two spacer rings.*

![Stage 7: display on its four pegs and the faceplate.](../images/verticalbuddy/s7_display.png)

*Stage 7: display on its four pegs and the faceplate.*

![Finished build: computed render with the display, faceplate, spool and all printed parts.](../images/verticalbuddy/s7_assembled.png)

*The finished build, as a computed render of the CAD in Blender rather than a photo. The picture on the screen is a sample drawing, not the firmware screen, and the colors and materials are illustrative.*

## Part D. First power-up

1. Confirm the PN532 still reads a tag, the SHT31 answers at 0x44 and the HX711 value changes when the free end of the cell is pressed, before the spool goes on.
2. Calibrate the scale on the device, as the [VerticalBuddy guide](verticalbuddy.md) describes under Configuration.
3. Expect the SHT31 to read warm and low on humidity if the case warms. Compare against a reference after a week and apply one offset.
4. Watch the first print of anything with a bridge or overhang. The owner has since printed it (reported 2026-12-06, without print results).

## Not verified

The owner reported on 2026-12-06 that the build was assembled and tested. The list below has no recorded measurements, so each item stays here until the owner gives a result.

- Screen flushness: the faceplate face and the glass front are both at w = -0.2, 0.2 mm below the pocket rim (design 11, decision 7, `LENS_W`), so the faceplate is flush with the glass and 0.2 mm recessed from the rim. The printed owner body differs from the generator by about 0.1 mm at the top, and no printed part was measured.
- The cell's M3 holes: design 11, decision 4 says an M3 bolt slides in loosely, and the real thread may be larger. At the free end a 5.5 mm head with no washer may pull into the hole.
- Wire lengths, the run inside the pillar, and the cell pigtail slack.
- The splice position and the real SHT31 board (size, hole, pad edge, pad order).
- Pin fit and snap force, the card lips, the cap side gap on a real print, and the screw and insert depths.
- The cell wire colors, the Expand socket pin order and how the bare ends join the sockets.
- The free-end cell bolts (driver access from below) and how far the cell really deflects (the 1.0 mm stop gap is a guess). The plate and rings were fitted by interference checks only; creep of the PLA rings and plate under 1.5 kg is untested.
- Display: the PCB hole diameter (3.2 mm assumed for the 2.8 mm pegs), the faceplate clamp posts, the faceplate snap (the fingers stand on the panel back so the part prints face down without supports; they bend across the layer lines at their base, so they may crack), and the Expand socket identity. The harness lengths come from a 2 mm voxel route, not a tape measure. The owner mesh and the repo generator body differ (no grooves in the mesh), so which one was printed is unconfirmed.
- The HX711 board is held only by two printed 2.6 mm pins with slit heads. The hole size (about 3.0 mm), spacing (14.7 mm) and 4.4 mm offset from the header edge were scaled from one blurry photo against the 34 x 20.5 mm board size, not measured. The owner reported on 2026-12-06 that the HX711 fit the printed pins perfectly, so the three values stand. If another board does not fit, adjust `HX_HOLES`, `HX_HOLE_Y` and `HX_PIN_D` in `cad/verticalbuddy/src/build_model.py` and reprint.
- The 0.2 mm clearance between the HX711 board's front edge and the lane wall, and the plates touching the owner body at y = 68.0 with no gap (tolerance risk).

## Print settings (baked into `cad/verticalbuddy/3mf/VerticalBuddy.3mf`)

Open the 3MF in Bambu Studio. It has four plates and no supports anywhere, and it was built on the saved project settings template. The owner reported on 2026-12-06 that the build was printed, so it has been opened and sliced; no slicing or plate-fit results were recorded. The repository's own check is by extents only (largest part 125.8 x 215.0 mm). The filament preset in the file is the owner's saved "Polymaker PLA Pro Black @Bambu Lab X2D 0.4 nozzle". Change the color there if the spool is not black.

| Setting | Value | Source |
|---|---|---|
| Printer, process, plate | Bambu Lab X2D 0.4 nozzle, 0.20mm Standard @BBL X2D, Supertack plate at 45 C | taken from the owner's saved FilamentNFC_Full_Print project (Studio 2.9.2) |
| Nozzle, flow | 220 C for every layer, maximum volumetric speed 15 mm3/s | Polymaker PLA Pro: 210 to 230 C nozzle, 30 to 60 C bed, top 15 mm3/s; Polymaker's wiki advises 220 to 230 C at 15 mm3/s (data sheet and wiki, read 2026-11-29; the 220 to 230 C advice is on the PolyLite PLA Pro page and is applied here by analogy). The saved project had 200 C and 12 mm3/s. |
| Plate 1, Body | Body_Merged: 4 walls, 30% infill, 5 top and 4 bottom layers | chosen here for the heat-set inserts and the spool load path; design value; the owner reports the build works, with no print results recorded |
| Plate 2, Caps | Cap_Front, Cap_Rear (printed on their sides): 4 walls, 30% infill | same |
| Plate 3, Side plates | Side_Plate_R, Side_Plate_L (outer face down): 4 walls, 30% infill | same |
| Plate 4, Plate, rings, faceplate, cover | Sensing_Plate: 4 walls, 40% infill, 6 top layers, 0.12 mm layers with top ironing (design 11). Spacer_Ring, Faceplate and Plate_Cover: 3 walls, 100% infill | same |

The 3MF also carries this BOM, the assembly guide and the wiring guide as PDFs (Project tab: Bill of Materials, Assembly Guide, Others). `cad/verticalbuddy/src/build_attachments.py` builds them from `docs/` into `cad/verticalbuddy/attach/`, and `cad/verticalbuddy/src/make3mf.py` packs them into the 3MF, so run both after a change to those documents. That the Project tab shows the attachments was not checked in Bambu Studio.

The values are the design values for the first print; the owner reports the build works, but no results were recorded. The caps stand 72 mm tall on a small footprint, because that is the only orientation without supports, so they get a 5 mm brim. The body is a large flat part, so use the auto brim already in the project and keep the door closed.

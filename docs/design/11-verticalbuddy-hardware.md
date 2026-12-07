# 11: VerticalBuddy hardware (VB items)
Status: BUILT, decided from the owner's requests in late November 2026 (the working documents did not record every date), and printed, assembled and tested by the owner (reported 2026-12-06). This document replaces the sixteen working documents of VerticalBuddy's own design series, which were condensed here and deleted; git history keeps them.

## 1. Write-up

### 1.1 Goal and requirements
A stand that holds one filament spool upright on a load cell, with the reader's display board and PN532 built into the same body, so the unit weighs a spool after its tag is scanned. Requirements, from the owner:
- The screen casing stays as it was; the screen sits flush with the plastic and drops onto printed pegs with no screws or inserts on its face.
- Every wire is soldered on the bench and laid into open-topped lanes afterward. Nothing is soldered after a part is installed, and there are no cable ties.
- Printable without supports, in PLA, with M3 hardware only and no new purchases where avoidable.
- The spool stands on its rim to save desk space, and the NFC card is hidden from the spool side.
- No calipers: every dimension comes from the project's case notes, the CAD or a first-print check.

### 1.2 Decisions
1. **One fixed spool position**, with the spool centered at x = 0. The earlier three-position design needed a base plate, stop-screw inserts, a second card pocket and a wide platform; dropping it removed all of them.
2. **Structure.** The display body (trimmed at y = 68.0 and fused with the base into `Body_Merged`, one part printed floor down), two side plates (9 mm, printed flat, outer face down), two saddle caps (`Cap_Front`, `Cap_Rear`, printed on their sides), a sensing plate, two spacer rings, the faceplate and the reader's spine cover. The base is open at the top: troughs and lanes lie open so the harness drops in, and the caps close them.
3. **Load point under the spool's center of mass.** The cell sits with its free end at y = 145 and its fixed end at y = 220 so the platform bolts are under the spool's center (y = 155). That removes a 28 mm lever arm and the forward and backward tilt it caused. The cell is bolted with M3 screws and 9 mm washers into heat-set inserts: fixed end from above into the pedestal, free end from below into the sensing plate through two 6 mm floor holes.
4. **Cell holes.** The owner found M3 screws slide loosely in the cell's holes, so the bolts clamp but do not locate the cell; the pedestal pocket locates it. The real thread diameter was not measured.
5. **Sensing plate and spacers.** The plate (about 70 cm3, 12 mm thick at the center line) has a curved top at the spool's own radius, so the spool rests on a 70 mm arc between the flanges. Two printed rings (3.0 mm tall, 8 mm outside, 3.4 mm inside) space it above the cell: the gauge sealant is 1 mm thick, and the rest is 1 mm of travel and 1 mm spare. Steel washers are the fallback if PLA creeps.
6. **Overload stops.** Two 6 x 6 mm printed posts on the base floor, tops 1.0 mm under the plate. The 1.0 mm gap is a guess that the cell's real deflection should set.
7. **Screen.** The PCB drops onto four printed pegs (2.8 mm, for M3-size holes) and the `Faceplate` covers the whole front with a window for the glass. Four printed clamp posts on the faceplate keep the PCB from lifting; two snap fingers with barbs click into the pocket's existing grooves. The face is flush with the glass, both 0.2 mm below the pocket rim, so a body printed earlier stays valid. The fingers stand on the panel back so the part prints face down without supports; a first version copied the owner's fingers, which hang in the air, and the slicer refused it. A small top cap was proposed earlier and dropped when the owner asked for a flush faceplate.
8. **Harness built in advance.** The NFC bundle, the HX711 bundle, the SHT31 spur and the cell pigtail are finished on the bench and tested before anything is installed. The lanes are open-topped 3.4 mm channels with 1.5 mm barbed openings (about 0.3 mm of squeeze on a 1.8 mm bundle of 28 AWG silicone wire). Colors: red 3V3 and E+, black GND and E-, green data (SDA, DT, A+), white clock (SCL, SCK, A-). Two gaps found in review were closed: a vertical retaining channel on the right front post holds the NFC bundle where it drops about 33 mm, and the cell pigtail is trimmed to 45 mm so it has about 17 mm of slack. The tightest bend is 3.1 mm radius against an assumed 3.0 mm rule.
9. **SHT31.** It shares the PN532 I2C bus (addresses 0x44 and 0x24), so there is no new socket or GPIO; its four wires are spliced onto the NFC bundle on the bench, about 60 mm from the card end. It sits in the empty rear base block, 90 mm or more from the display and the HX711, held by one printed pin with a slit head through its single hole, with three vent slots through the right plate. The firmware entry is `firmware/common/scale-sht31.yaml`.
10. **HX711.** It lies on the base floor, held by two printed 2.6 mm pins with slit heads at x -32.55 and -17.85, y 81.0, header edge to the front. The hole pattern was scaled from one photo of the board; the owner reported that the board fit perfectly.
11. **Hidden NFC card.** The plate's inner face is a flat solid wall. The card pocket and the 3.5 mm wire groove are closed by `Plate_Cover` (1.0 mm, four in-plane snap arms with 0.5 mm barbs on a 0.4 mm lip; it prints flat, so the arms are not loaded across layers). The tag reads through the 1.0 mm cover plus a 0.2 mm gap.
12. **Fasteners.** Eight M3 x 12 screws for the plates (a 3.2 mm counterbore so the head sits inside), twelve heat-set inserts, two M3 x 20 fixed-end bolts with washers and two M3 x 22 free-end bolts. M3 x 14 bottoms out and must not be used.

### 1.3 Printed parts
`Body_Merged`, `Cap_Front`, `Cap_Rear`, `Side_Plate_R`, `Side_Plate_L`, `Plate_Cover`, `Sensing_Plate`, `Spacer_Ring` (two), `Faceplate` and the reader case's spine cover: about 420 cm3 of solid volume before infill. The generator is `cad/verticalbuddy/src/build_model.py` with the display parts in `cad/verticalbuddy/src/build_display.py`; the volumes and print notes are in `docs/reference/bom-verticalbuddy.md`.

### 1.4 Alternatives rejected
- **Three spool positions, two load cells, a hood over the cell, a solid saddle block, a flipped cell, ribbed chassis and rear-pedestal layouts** were each considered in the working documents and replaced by the structure in decision 2.
- **The arm-based build** (an arm out of the display body carrying the cell, eleven printed pieces, fifteen inserts) was replaced by this design.
- **Heat-staked screen pegs and a small top cap** were replaced by the clamp-post faceplate (decision 7).
- **Sideways tipping margin** is about 0.12 J with the 78 mm side walls, the same as the arm build, computed for an assumed 1.25 kg spool and not measured; taller walls were not adopted.

### 1.5 How it was checked
All of this was computed on the CAD, with rigid bodies and wire as a 1.8 mm tube; nothing here was a physical test.
- `cad/verticalbuddy/src/install_test.py` and `install_test_display.py` replay the install order as sweeps and overlaps. They found and fixed defects: the body's pillar face is at y = 68.0, not 67.6; the owner's old floor shelf overlapped the base, so the body is trimmed and fused; barbs were floating shells; the caps had zero side clearance; the base lacked cell-bolt features; the counterbore left the screw head proud; the lane openings could not hold a bundle; one base edge was shared by four faces.
- An independent replay by a separate agent, working only from the assembly guide, agreed with these results apart from the findings above, which were fixed. Its own scripts were not kept and were not re-run against the fixes.
- `cad/verticalbuddy/src/check.py` and `check_prebuilt.py` check wire clearance and drop-in from above, bench cut lengths against the computed route plus slack, and the later parts dropped onto laid wire. All printed parts are watertight, one piece each, with no overhang needing supports in their print orientations.
- The 3MF (`cad/verticalbuddy/print/3mf/VerticalBuddy.3mf`) was checked by structure and part extents only; the sync check (`scripts/vb_sync_check.py`) keeps the documents, attachments and 3MF in step.

### 1.6 What the owner reported
On 2026-12-06 the owner reported that VerticalBuddy is printed, assembled and tested, that it works, and that the HX711 fit the printed pins perfectly. No measurements or fit results were reported, so every dimension above is still a design value, and the assembly guide's Not verified list keeps its entries until a result is recorded.

## 5. Steps
Built: the CAD, the install and harness checks, the 3MF with its attachments, and the assembly guide (`docs/builds/verticalbuddy-assembly.md`), the BOM (`docs/reference/bom-verticalbuddy.md`) and the display board data (`docs/builds/verticalbuddy-display-board.md`). The VerticalBuddy items are closed; see `docs/TASK_LEDGER.md`.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| The 1.0 mm overload gap is a guess | Measure the plate drop under a known weight and set the posts to about twice that drop |
| The snap fingers and arms load across layer lines | Print as modeled; expect the faceplate fingers to crack after a few cycles |
| PLA rings creep under a full spool | Use steel washers if the reading drifts down |
| The 3V3 current for the PN532, HX711, SHT31 and touch controller together was not measured | Watch for resets on the bench test |
| Bend radii and lane squeeze are assumed rules | Dry-fit the harness before closing the caps |
| The SHT31 reads warm if the case warms | Apply a one-point offset in ESPHome after comparing against a reference |

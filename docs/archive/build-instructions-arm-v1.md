# VerticalBuddy build instructions

Order: wiring and soldering first (Part A), then printed-part prep (Part B), then assembly (Part C), then first power-up (Part D). The wiring comes first because the harness is finished and tested on the bench before it goes in, and no soldering happens after the parts are in the case (owner's rule, design 05).

Status of every number here: lengths and clearances come from the CAD model (designs 04 to 08). Nothing has been assembled for real except that the arm, platform and cell parts were printed. Items marked **verify** were not checked against a real part.

## Part A. Wiring and soldering

### A1. What you need

- 28 AWG fine-stranded silicone wire in 4 colors (red, black, yellow, green is the scheme used below), a soldering iron, flux, heat shrink 1.5 to 3 mm, flush cutters, wire strippers, a multimeter.
- The PN532 card, the HX711 board and the load cell (it keeps its own pigtail).
- A way to power the ESP32 display board on the bench, so the harness can be tested before it goes in (A7).

### A2. Set the PN532 mode first

Set the card to I2C: switch 1 ON, switch 2 OFF. The card reads the switches at power-up only, and it is not reachable once it sits in the pocket. Source: the working build notes and the BOM.

### A3. Cut and prepare the wire

| Bundle | Modeled route | Cut to (suggested) | Ends |
|---|---|---|---|
| PN532 cable, 4 wires | 205 mm center, 185 mm left, 186 mm right | 300 mm | card pads at one end, bare tinned at the other |
| HX711 cable, 4 wires | 178 mm in all positions | 280 mm | HX711 pads at one end, bare tinned at the other |
| Load cell wires | 53 to 91 mm | the cell's own pigtail, as is | cell pigtail soldered to the HX711 E+ E- A- A+ pads |

The modeled routes stop at the arm plate, about 60 mm from the arm's front edge. The run from there to the sockets inside the case was not modeled. The 100 mm extra is a guess meant to cover it. Cut long, since a long tail can be trimmed and a short one cannot. **Verify** against the real case.

Twist each bundle loosely (about one twist per 15 mm). A bundle of four 28 AWG silicone wires is modeled as 1.8 mm across, and the channels are sized for that, so do not add sleeving or heat shrink along the length. Tin the bare ends.

### A4. Color scheme

Use the same four colors on both bundles. They run through the channels separately.

| Color | PN532 bundle | HX711 bundle |
|---|---|---|
| Red | 3V3 | VCC (3V3) |
| Black | GND | GND |
| Yellow | card SDA pad | DT |
| Green | card SCL pad | SCK |

### A5. PN532 end

1. Solder the four wires to the card's 4-pin header pads (GND, VCC, SDA, SCL). Keep the joints flat and short. The pocket takes the card up to 6 mm thick at the header, and a tall lump of solder or a long pin stub will not fit (design 05).
2. The card goes into the pocket with its wire edge toward the case (front). The wires leave from the front, bottom corner. Dress the wires so they leave straight toward the front.
3. Cross SDA and SCL at the board end. On this build the card was only detected with SDA and SCL swapped (2026-11-14). So the yellow wire (card SDA) lands on the board's SCL pin, and the green wire (card SCL) on the board's SDA pin. Confirm with the I2C scan in A7.
4. Board end, I2C socket (P4, 1.25 mm, per the BOM and vendor wiki): pin 1 = 3V3, 2 = GND, 3 = SCL, 4 = SDA. Red goes to pin 1, black to pin 2, yellow to pin 3 (SCL), green to pin 4 (SDA).

### A6. HX711 end

1. HX711 board header (VCC, DT, SCK, GND): solder red, yellow, green, black from the HX711 bundle.
2. Cell end: solder the load cell's own wires to E+, E-, A-, A+. Check the colors on your cell. Many cells use red E+, black E-, white A-, green A+, but the seller's kit was not checked. If the reading goes negative when you press down, swap A+ and A- or flip the sign in firmware.
3. Keep the cell wires as short as the board allows. They cross the rear tray wall at the notch in the HX711 cover. This route is approximate in the model (design 04).
4. Board end: DT to GPIO14 and SCK to GPIO21 on the Expand socket, power from the I2C socket's 3V3 and GND (splice onto pins 1 and 2 of its pigtail). These pins come from the firmware file `filament-nfc-ams-ui.yaml`. The BOM previously said GPIO2 and GPIO14, which does not match. The pin order of the Expand socket is not in the vendor wiki, so check the vendor schematic before soldering (BOM).

How the bare ends meet the sockets is not decided in the repo. Options: crimp the tinned ends into the 1.25 mm pigtail plugs from the BOM, or solder them to the pigtails inside the body. A bare 28 AWG end is too thin to grip a socket by itself.

### A7. Bench test before anything goes in

1. Connect the card, the HX711 and the cell to the display board as above and power it.
2. Flash the firmware yourself (it is not flashed from here). Check the I2C scan finds the PN532, and tap a tag to confirm a read.
3. Read the HX711 raw value. Press the free end of the cell with a finger: the value should change and return. Calibrate later with a known weight (the two values go into `calibrate_linear` in the YAML).
4. Wiggle every joint during the test. A power LED can stay on with a broken data line (that was the cause of the early failures on this build).
5. Only after this passes: heat shrink the joints, dress the bundles, and label each bundle end (PN532 or HX711).

## Part B. Print and part prep

1. Print: Arm_Base, Arm_Hook, Arm_Plate, Cradle_Platform, Cell_Base_Plate, Cell_Strap_Rear, Cell_Strap_Front, Cell_Pad, Reader_Lid x2, HX711_Cover. All use the plate layout in `FilamentNFC_Full_Print.3mf`.
2. Heat-set inserts (15 in the build, 4.0 mm holes, about 5.7 mm long assumed, **verify** hole depth with a test insert): 2 in Cell_Base_Plate, 2 in Cell_Strap_Front, 3 in Arm_Base (stop screw, one per position), 2 in the Arm_Hook ears, 2 in the Arm_Hook leg tops, 4 in the lids (2 for the empty pocket are optional).
3. Glue Cell_Pad into the recess on the platform underside: thin film on the recess face only, never the face against the cell. Wipe off squeeze-out and let it cure.

## Part C. Assembly

| Step | Action |
|---|---|
| 00 | Screw Arm_Hook onto Arm_Base from below (2 screws, M3 x 6), then Arm_Plate onto the leg tops from above (2 screws, M3 x 6). Do this before the arm goes near the case. |
| 0 | Thread the M3 stop screw into the insert for the chosen position. Its length is TBD (BOM). |
| 1 | Drop the base plate onto the pegs of the chosen position. |
| 2 | Lay the HX711 board in its tray with its bundle in the trough, then slip HX711_Cover over the tray. The cell wires pass through the rear notch of the cover. |
| 2b | Lay the PN532 bundle in the floor channel (card end free), leaving the card end up. |
| 3 | Lower the front strap onto the arm. |
| 4 | Lower the load cell between the strap blocks. |
| 5 | Lower the rear strap onto the cell. |
| 6 | Fit the two rear washers and bolts (M3 x 12). |
| 7 | The driver reaches the rear bolts from above. |
| 8 | Slide the arm with all of that onto the pillar from the rear, and fit the M3 arm screw. |
| 9 | Lower the platform onto the cell. The slot in the plate passes around the PN532 bundle. |
| 10 | Fit the two front washers and bolts. |
| 11 | The driver reaches the front bolts from above. |
| 12 | Lower the PN532 card, wires attached, into its pocket. |
| 13 | Lower the lid onto it, then the second lid onto the other pocket, and fit the lid screws (M3 x 8). |
| 14 | Lower the spool between the guides. |

The harness rows (2, 2b, 9, 12) follow the checked drop-in order in design 06: the platform lowers over a bundle that is already laid, and the card with its wires lowers into the pocket afterward. Design 04's table is the source for the other steps. The steps are checked in CAD in all three positions. Not checked: finger access to the cables, and anything about real printed fits.

## Part D. First power-up

1. Check the PN532 still reads a tag and the HX711 value changes when the free end of the cell is pressed, before the spool goes on.
2. With nothing on the scale, note the raw value. Put a known weight on and note it again. Put both into `calibrate_linear` in the YAML and flash.
3. Watch the first print of any bridge-heavy part, since bridges of 18 mm and 14 mm on the platform were not tested on a real print (design 04).

## Not verified

- Wire lengths and the run inside the case.
- Load cell wire colors and the load-cell wire route.
- Pin order of the Expand socket, and how the bare ends join the sockets.
- Insert depth and fit of the printed parts together.
- Cell clamp friction under a full spool.

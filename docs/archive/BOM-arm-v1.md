# Bill of materials: VerticalBuddy

**Current design (v6, design 09):** printed parts are Body_Merged, Cap_Front, Cap_Rear, Side_Plate_R and Side_Plate_L (about 238 cm3 together, computed from the STL files), plus the SHT31 board on its printed pin. Fasteners: M3 x 12 socket head screws, 8 for the plates; M3 heat-set inserts, 10 in the printed parts (4.2 mm holes, 7 mm deep); 4 M3 bolts for the cell (length not determined). Extra electronics: one SHT31 breakout, spliced onto the PN532 I2C bus. The arm, cradle and strap parts listed in the tables below belong to the superseded arm design (archived); the sensing plate, spacer, top cap and spine cover are not designed yet. Nothing here has been printed or assembled.

Status column: **Have** is part of the existing filament reader build (from its BOM), **Ordered** was ordered by the owner, **Buy** is not owned yet, **TBD** cannot be specified until something is measured. Sizes marked "assumed" come from the model and were not checked against a real part.

## Electronics

| Qty | Part | Status | Notes |
|---|---|---|---|
| 1 | LCDWiki ES3C40P 4.0" ESP32-S3 display board | Have | Printed body, faceplate and spine cover are reused unchanged. |
| 1 | PN532 NFC module V3, I2C mode | Have | Switch 1 ON, switch 2 OFF. |
| 1 | AITRIP 5 kg single-point bar load cell with HX711 board | Ordered | Cell body 75 x 12.7 x 12.7 mm (seller table; the seller's diagram says 12.5). HX711 board 34 x 20.5 mm (seller diagram). |
| 1 USB-C cable, 1 supply (5 V) | | Have | Cable exits the +x side of the body. |
| 1 per spool | NTAG213/215 sticker | Have | On the flange face, about 80 mm from the spool center. |

## Wire and connectors

| Qty | Part | Status | Notes |
|---|---|---|---|
| 4 colors, 1 m each minimum (3 m each to allow for mistakes) | 28 AWG fine-stranded silicone wire | Buy | The modeled routes are about 205 mm (PN532 cable) and 178 mm (HX711 cable) in the center position, 185 and 178 mm in the left and right positions (design 06; not measured on a real build). Cut each about 100 mm longer for stripped ends and slack, so about 0.6 m of each color is used. Four wires are about 2.4 mm across (estimate); the channels are cut for that. |
| 2 or more (a multipack) | 1.25 mm pitch (MX1.25) 4-pin pigtail | Buy | Two plugs are needed, both the same type per the vendor wiki: the I2C socket (PN532) and the Expand socket (HX711 signals, GPIO14 and GPIO21). Buy extras for fit testing, as the original BOM says. |
| Assorted | Heat shrink, 1.5 to 3 mm | Buy | Splices and strain relief at the boards. |
| 1 | Soldering iron and solder | Have | Tin the silicone wire ends first. |

## Display connections (from the vendor wiki and the project ledger)

| Socket | Pins | Use here | Not confirmed |
|---|---|---|---|
| I2C (P4) | 4, 1.25 mm: 1 = 3V3, 2 = GND, 3 = SCL, 4 = SDA | PN532 cable. Also the 3V3 and GND source for the HX711, spliced onto pins 1 and 2 of its pigtail inside the body. | |
| Expand | 4, 1.25 mm: GPIO2, 3, 14 and 21 only, no power | HX711 DT on GPIO14 and SCK on GPIO21 (2 of the 4 pins), as set in the project's `filament-nfc-ams-ui.yaml`. An earlier version of this table said GPIO2 and GPIO14; the firmware file is the one that counts. | Pin order of the Expand socket (the wiki does not give it; check the vendor schematic before wiring). |

## Fasteners

| Qty | Part | Status | Notes |
|---|---|---|---|
| 4 | M3 x 8 mm, board screws | Have | Already in the reused body. |
| 1 | M3 x 6 mm, arm-to-body screw | Have | The new arm uses the same hole as the old arm. |
| 2 | M3 x 8 mm, reader lid | Buy or Have | Lid is 3 mm, insert 6 mm deep. |
| 4 | M3 x 6 mm, arm parts | Buy or Have | 2 join Arm_Hook to Arm_Base from below, 2 join Arm_Plate to the Hook legs from above (design 07). Same size as the arm-to-body screw. |
| 1 | M3 screw, overload stop | TBD | Length depends on the cell's deflection under load, not yet known. |
| 3 | M3 heat-set inserts | Buy | 4.0 mm holes in the model: 2 in the pocket top for the lid, 1 in the floor for the stop. You asked about inserts earlier and then said M3 screws only, so confirm you want inserts here. |
| 4 | M3 x 12 socket head bolts (4) and M3 washers, 7 mm (4) | Have | Hold the cell with two printed straps, so the cell's own holes and thread are not used. Any length from 9 to 14 mm works (`m3_len` in `cad/scad/strap_params.scad`). |
| 4a | M3 heat-set inserts, 12 more (15 in the build) | Buy | 2 in Cell_Base_Plate, 2 in Cell_Strap_Front, 3 in Arm_Base (one stop-screw hole per position), 2 in the Arm_Hook ears and 2 in the Arm_Hook leg tops, 4 in the two lids (the 2 for the empty pocket are optional). 4.0 mm holes, 6 mm deep, about 5.7 mm inserts assumed. |
| 1 | Thin cyanoacrylate (superglue) or 5-minute epoxy | Buy | Glues Cell_Pad into its recess on the platform underside. Recess face only, never the face against the cell. |
| 4, optional | Stick-on feet, up to 9 mm across, 1.2 mm thick | Buy | Fit the four foot recesses on the arm floor. |

## Printed parts

One set per spool position you want to use (center, left or right). The arm is the same in all three positions; the platform and base plate are shifted per position (design 04).

| Part | Volume | Notes |
|---|---|---|
| Arm_Base | 57 cm3 | Floor with the cell seat, HX711 tray, cable channels and overload stop. Prints floor down. |
| Arm_Hook | 34 cm3 | Bridge slab, bars, legs and two ears, with the leg clips. Prints slab side down. |
| Arm_Plate | 7 cm3 | Top plate that rests on the pillar. Prints flat. |
| Cradle_Platform | 118 cm3 | Includes the cradles (18 mm wide spool rests), guides and the reader pocket with its open wire slot. Prints at the default 0.2 mm layers; optional: 0.12 mm layers with ironing for smoother curved rests. |
| HX711_Cover | 3 cm3 | Slips over the HX711 tray (design 08). Print top face down, no supports. Optional dab of thin CA glue. |
| Cell_Pad | 1 cm3 | Flat 2 mm pad, glued into the recess on the platform underside. |
| Reader_Lid (print 2) | 2 cm3 each | One covers the PN532 pocket, the other closes the empty pocket. |
| Cell_Pad_Plate | n/a | Only for the fallback `mount="holes"` build (`cad/stl_holes/`). Not used with the strap mount. |
| Cell_Clamp_Plate | n/a | Only for the fallback `mount="holes"` build (`cad/stl_holes/`). Not used with the strap mount. |
| Cell_Fit_Test | n/a | Only for the fallback `mount="holes"` build (`cad/stl_holes/`). Not used with the strap mount. |
| Cell_Base_Plate, Cell_Strap_Rear, Cell_Strap_Front | 4, 3 and 4 cm3 | Strap mount parts. Reprint alone if the clamp or inserts need changes. |

Solid volume is about 230 cm3 per set (computed from the STL files), roughly 287 g at 100% infill (PLA or PETG density 1.25 g/cm3, an assumed figure). Real use depends on the infill and walls. Material: Polymaker PolyLite PLA Pro (owner's choice). Strength and creep under a full spool are untested (G-34).

## Not included

Plain cable ties (replaced by printed channels and clips), a custom PCB, a second load cell.

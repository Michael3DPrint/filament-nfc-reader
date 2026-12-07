# Bill of materials: VerticalBuddy

This is the full list for building VerticalBuddy from scratch. It shares the display board, the PN532, the USB supply and the soldering iron with the reader, so the reader's list ([bom-reader.md](bom-reader.md)) covers those too. Sizes marked "assumed" come from the CAD model; the author's build was assembled and works with them, but no part-by-part measurements were recorded.

## Electronics

| Qty | Part | Notes |
|---|---|---|
| 1 | LCDWiki ES3C40P 4.0" ESP32-S3 display board | Data in `docs/builds/verticalbuddy-display-board.md`. |
| 1 | PN532 NFC module V3, I2C mode | Switch 1 ON, switch 2 OFF. |
| 1 | AITRIP 5 kg single-point bar load cell with HX711 board | Cell body 75 x 12.7 x 12.7 mm (seller table). HX711 board 34 x 20.5 mm; its two corner holes (about 3.0 mm, read from a photo; the author's board fit the printed pins) take the printed pins. |
| 1 | GY-SHT31-D temperature and humidity breakout | Shares the PN532 I2C bus (address 0x44 against 0x24). Board size, hole and pads are assumed in the CAD. |
| 1 | USB-C cable and 5 V supply | Cable exits the +x side of the body. |
| 1 per spool | NTAG215 sticker (NTAG213 fits with nothing to spare) | On the flange face, about 80 mm from the spool center. Write tag needs an NTAG21x tag or a Mifare Classic 1K with the default key; Bambu factory tags cannot be written. The record is about 144 bytes (calculated, not tried on a tag): an NTAG213 holds exactly that, an NTAG215 holds 504. |

## Wire and connectors

| Qty | Part | Notes |
|---|---|---|
| 4 colors, about 1 m each | 28 AWG fine-stranded silicone wire | Cuts in `docs/builds/verticalbuddy-assembly.md` (A4). Bundle of four is about 1.8 mm across (assumed). |
| 2 or more | 1.25 mm pitch (MX1.25) 4-pin pigtail | One for P4 (I2C), one for the second 4-pin socket assumed to be Expand. Buy extras in case one is damaged. |
| Assorted | Heat shrink, 1.5 to 3 mm | Splices and strain relief. |
| 1 | Soldering iron and solder | Wiring only; the screen pegs need no staking. |

## Fasteners and inserts

| Qty | Part | Notes |
|---|---|---|
| 8 | M3 x 12 socket head screws | Plate screws, 4 per plate. |
| 2 | M3 x 22 socket head screws | Free-end cell bolts into the sensing plate (6.3 mm engagement; M3 x 20 gives 4.3 mm). |
| 2 | M3 x 20 socket head screws | Fixed-end cell bolts, from above into the pedestal inserts, each with a washer (next row). The length is computed in the model with a 0.8 mm washer (M3 x 22 would bottom out) and not checked on the real cell. |
| 2 | M3 washers, about 9 mm across | Under the fixed-end bolt heads (step 9). |
| 12 | M3 heat-set inserts | 4.2 mm holes, 7 mm deep, about 5.7 mm long assumed: 2 pedestal, 4 base posts, 4 in the caps, 2 in the sensing plate. |
| 0 | Display screws | The four M3 x 8 screws are replaced by printed pegs. |

## Tools

These come from the tool list at the start of `docs/builds/verticalbuddy-assembly.md`.

| Tool | Used for |
|---|---|
| Heat-set insert tip for the soldering iron | The 12 M3 inserts. |
| 2.5 mm hex key, long, or a magnetic bit and driver | The free-end bolts, which go in from below. |
| Flux, flush cutters, wire strippers | The harness. |
| Multimeter | Checking each joint before the bench test. |
| Tweezers | Placing wires in the lanes. |
| Thin CA glue | Holding the two spacer rings over their holes (step 11). |

## Printed parts (single set, one fixed spool position)

| Part | Volume | Notes |
|---|---|---|
| Body_Merged | 199.7 cm3 | Display body from `build_case.py` fused with the base, four screen pegs, overload stops, SHT31 pin, HX711 pins, NFC bundle retaining channel. Floor down. |
| Cap_Front, Cap_Rear | 39.9, 25.4 cm3 | On their sides. |
| Side_Plate_R, Side_Plate_L | 87.3, 102.6 cm3 | Solid walls (no open hollow on the inner face), outer face down. Infill lightens them in the slicer. |
| Plate_Cover | 2.8 cm3 | Flat, 1.0 mm thick, with four snap arms; closes the card pocket and wire groove on the right plate (design 11, decision 11). Print a spare. |
| Sensing_Plate | 69.8 cm3 | Flat underside down. |
| Spacer_Ring (print 2) | 0.1 cm3 each | Steel washers are the fallback if the PLA creeps. |
| Faceplate | 6.0 cm3 | Front face down, posts and fingers up. |
| Spine cover | n/a | The reader case's spine cover (`cad/reader-case/`), printed the same way. |

Total about 420 cm3 (computed from the STL files), roughly 525 g at 100% infill (density 1.25 g/cm3, assumed). Real use depends on infill and walls. Material: Polymaker PLA Pro (preset in the 3MF: Polymaker PLA Pro Black). Strength and creep under a full spool were not measured.

## Not included

Plain cable ties (the lanes replace them), a custom PCB, a second load cell, any purchase of calipers (none needed: the fit is checked on the first print).

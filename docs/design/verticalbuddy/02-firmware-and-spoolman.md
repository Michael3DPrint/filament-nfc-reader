# VerticalBuddy: screen, scale and Spoolman design

Status: draft for owner review. No firmware has been changed, flashed or sent to any server. Every claim says how it was established: **measured** (from files in this project), **sourced** (a named page), **calculated** (arithmetic, assumptions stated) or **owner said**. This document builds on `01-vertical-spool-requirements.md`; its requirement IDs (M-, E-, S-) stay valid.

## 1. Summary

The existing 480 x 320 screen is enough for the SpoolBuddy information that matters at the bench: which spool this is, how much filament is left, and a stable weight. It is not enough to copy SpoolBuddy's screens, which are built for 800 x 480 and larger. The plan is one new "Spool" page in the existing LVGL firmware, reached by scanning a tag while no AMS slot is selected, plus a live weight readout and a Save button that writes to Spoolman.

Five decisions follow from the facts below:

1. **No resolution upgrade is possible or needed.** The panel is fixed at 480 x 320 and about 146 ppi (calculated from the vendor's 0.174 mm pixel pitch). Crispness comes from larger fonts and fewer items per page.
2. **The weight is written with Spoolman's measure call.** `PUT /api/v1/spool/{id}/measure` takes the gross spool weight in grams (read from Spoolman's source). It is the right call because it avoids `PATCH`, which replaces every `extra` field, and the tag lives in `extra`.
3. **Brand does not matter to the lookup.** The firmware matches a tag UID to a Spoolman record, so Bambu, Polymaker, Sunlu, Giantarm, Flashforge and Creality spools all work once each carries an NTAG sticker linked in Spoolman. What differs per brand is the empty spool weight and the spool width, and both need measuring.
4. **The tag must be turned to the bottom to be read.** The owner confirmed the tag sits on the flange face near the rim. The reader pocket is fixed, so the spool must be rotated until the tag is within about 22 degrees of straight down (calculated, section 5.6). The tag goes 80 mm from the spool center.
5. **The lookup may not scale to the owner's spool count.** The current lookup downloads the whole spool list into a 64 KB buffer. That limit needs one read-only check against the real Spoolman before anything else is built (G-23).

## 2. Sources and what was not checked

| Source | Used for | Checked how |
|---|---|---|
| `firmware/filament-selector.yaml` in `filament-nfc-reader` | Pins in use, existing flow, buffer sizes, status parsing | Read in full where cited |
| LCDWiki ES3C40P specification and user manual (PDF) | Resolution, pixel pitch, free GPIOs | Read through a text summary; the manual names IO2, IO3, IO14 and IO21 as idle but gives no pin order on the socket and contradicts itself about the I2C pins |
| Spoolman `spoolman/api/v1/spool.py` (GitHub) | `measure`, `use` and `PATCH` routes and bodies | Read; the page was cut off before the code that subtracts the spool weight |
| Spoolman API reference page | Vendor and filament weight fields (`empty_spool_weight`, `spool_weight`) | Search excerpt |
| Bambuddy SpoolBuddy pages and the MakerWorld listings | SpoolBuddy display sizes (800 x 480 and 1024 x 600) | Search excerpts |
| Printables "Filament weight scale spool holder" | Proof that ESPHome with HX711 can send weight to Spoolman | Search excerpt only |
| Owner, this conversation | Flange-face tag near the rim; brands; Spoolman writes wanted | Owner said |

**Not checked:** the real Spoolman (no call was made), its version, the size of its spool list, the code that `measure` runs when a spool has no empty weight, the HX711 board's sample rate, any spool's real dimensions or weight, tag read range at the flange, and anything on the device. ESPHome validation (section 7) proves syntax and component support only, as `CLAUDE.md` warns.

## 3. Screen and resolution budget

| Fact | Value | Basis |
|---|---|---|
| Panel | 480 x 320, ST7796S, IPS, 4.0 in | Sourced (LCDWiki), matches the firmware |
| Pixel pitch | 0.174 mm, about 146 ppi | Sourced pitch; ppi calculated (25.4 / 0.174) |
| Pixels vs SpoolBuddy's 800 x 480 | 153,600 vs 384,000, so 40% | Calculated |
| Best-case full-screen redraw | about 61 ms | Calculated: 480 x 320 x 16 bit = 2.46 Mbit at 40 MHz, no overhead |
| Fonts | LVGL built-in Montserrat, sizes 14, 20 and 24 already used by the firmware; 48 accepted by `esphome config` | Read from the YAML; scratch validation (section 7) |

So what: updates must be partial. Only the weight number and the fill bar change often, and neither needs a full redraw. A 5 s AMS refresh and a 1 s weight refresh fit easily.

## 4. Requirements

| ID | Requirement | Verify |
|---|---|---|
| F-01 | Scanning a tag while no AMS slot is selected opens the Spool page for that tag's spool. The existing slot-assign flow is unchanged. | Mock server run |
| F-02 | The Spool page shows vendor, filament name, material, color swatch, net grams left and percent, gross weight, and a stable or settling indicator. | Visual on device (owner) |
| F-03 | Live weight is read from one HX711 on two free GPIOs and shown in grams, rounded to 1 g. | Build check, then owner on device |
| F-04 | A Tare button zeroes the scale. Weight shown while settling is greyed, and Save is disabled until the reading is stable. | Mock and owner |
| F-05 | Save sends `PUT /api/v1/spool/{id}/measure` with the gross weight, once per press, never automatically. | Mock server only |
| F-06 | A spool with no empty weight known to Spoolman shows "Set the empty spool weight in Spoolman" and does not send. | Mock server |
| F-07 | Works for spools of Bambu, Polymaker, Sunlu, Giantarm, Flashforge and Creality, matched by the owner's own NTAG sticker UID. | Per-brand table in section 5.5 |
| F-08 | The tag is read from the flange face at a radius of 80 mm (20 mm in from the flange edge), with the reader at the bottom of the spool. | Read test (owner) |
| F-09 | Writes go to the owner's servers only on a button press, never as a test. Verification uses a local mock. | `CLAUDE.md` rule 1 |
| F-10 | Every new API path, message and `CHANGE ME` key is added to `docs/reference/API.md` and the README in the firmware repo when built. | `scripts/check.sh` |

## 5. Design

### 5.1 Pages

The existing main page (header plus four AMS cards, each 226 x 126) stays. Header content and spacing around the cards were not measured, so a weight chip on the main page is deferred until the YAML layout is checked.

The new Spool page, 480 x 320, landscape:

| Area | Position and size (px) | Content |
|---|---|---|
| Header | 0,0, 480 x 40 | Back arrow, "Spool #12", brand |
| Swatch | 12,52, 120 x 120 | Filament color, material label under it |
| Name block | 144,52, 324 x 70 | Vendor and filament name (24 px font), material and diameter (16 px) |
| Net weight | 144,124, 324 x 56 | Net grams left (48 px font) and percent |
| Fill bar | 144,184, 324 x 10 | Remaining fraction in the filament color |
| Gross line | 12,206, 456 x 24 | "Gross 1,012 g   settling" or "stable" (16 px) |
| Buttons | y 250, three 144 x 56 | Tare, Save, Back, with 12 px gaps |

The layout is a proposal sized to the 480 x 320 canvas (calculated: widths sum to 456 + 2 x 12 margins). It has not been rendered. A mockup is the next step before code.

### 5.2 Wiring and pins

| Signal | GPIO | Reason |
|---|---|---|
| HX711 DT (data) | GPIO2 | Idle per the manual; not a strapping pin on the ESP32-S3 |
| HX711 SCK (clock) | GPIO14 | Idle per the manual; not a strapping pin |
| Spare | GPIO3, GPIO21 | GPIO3 is a strapping pin, so avoid it |
| Power | 3.3 V and GND | The ESP32 is 3.3 V logic, so power the HX711 at 3.3 V |

Pins already used and not to be touched: GPIO10 to 13 (display SPI), 45 (backlight), 46 (display DC), 15 and 16 (I2C, touch and PN532), 17 (touch interrupt), all from the YAML. No clash with the new pins.

**Open (G-21):** which socket carries IO2, IO3, IO14 and IO21, its pin order, and whether it offers 3.3 V. The repo ledger says socket P4 is the I2C socket already in use; the manual summary calls the expansion socket "P3 / P4". Confirm on the vendor schematic before soldering.

### 5.3 Weight pipeline

1. **Read.** ESPHome's built-in `hx711` sensor on DT and SCK, gain 128, with a median filter then a moving average. The kit board's sample rate is probably 10 samples per second (HX711 default when RATE is low; unverified for this board). One sample takes about 100 ms at that rate, so the page refreshes once a second.
2. **Tare.** A button stores the current raw value as zero in a global. Because the listing's zero drift is 15 g per 10 C (from `01`), the page offers Tare before each weighing. Auto-zero is not used, so a spool lifted off the scale cannot silently reset the zero.
3. **Calibrate.** Two points: empty platform and one known mass. A full spool is not a known mass. Use a calibration weight or a kitchen-scale-checked object of at least 500 g. The stated real accuracy is 1 to 3 g (calculated in `01`, section 5.4), so the display rounds to 1 g and does not show tenths.
4. **Stable.** Stable means the last 5 readings differ by at most 1 g (a proposal, to tune on the device).

Net filament is gross weight minus the spool's empty weight. Spoolman holds the empty weight on the spool, the filament and the vendor (sourced). The firmware reads the value from the spool record and does not keep its own copy.

### 5.4 Spoolman flow

| Step | Call | Notes |
|---|---|---|
| Lookup | `GET /api/v1/spool` (existing) | Match `extra.tag` to the scanned UID. Existing behavior and buffer |
| Show | none | Vendor, filament, material, color, remaining and empty weight come from the same reply |
| Save | `PUT /api/v1/spool/{id}/measure` body `{"weight": <gross g>}` | Sourced from Spoolman's source. The code that subtracts the empty weight was not visible. In ESPHome use `http_request.send` with `method: PUT`; `http_request.put` does not exist (scratch validation) |

Why direct to Spoolman: the existing firmware already reads Spoolman directly, Spoolman sends no authentication header in the existing call, and measure is a Spoolman route, not a Bambuddy one. Whether Bambuddy notices the change at once is not checked.

Do not use `PATCH /spool/{id}` with `extra`: Spoolman replaces all extra fields, which would erase the tag (sourced).

### 5.5 Brands

| Brand | Needed in Spoolman | Per-brand facts to measure (all unmeasured) |
|---|---|---|
| Bambu Lab | Vendor, filament, empty weight | Spool OD, width, empty weight; cardboard or plastic |
| Polymaker | same | same |
| Sunlu | same | same |
| Giantarm | same; vendor may need adding by hand | same |
| Flashforge | same | same |
| Creality | same | same |

Each spool gets one NTAG sticker on the flange face. Factory tags on Bambu spools are not used, so no brand-specific tag format is involved. Whether Spoolman's built-in vendor database lists all six brands was not checked.

So what: the six brands could break only two things, the 67 to 70 mm width budget in `01` and the net weight. The width is a mechanical gap (G-24) and the net weight depends on the empty weight, which varies between spools of one brand by an amount nobody has measured (G-25).

### 5.6 Tag read geometry, calculated

Inputs: spool flange radius 100 mm, spool center 128.7 mm above the desk (`01`, section 5.5), a 25 mm NTAG sticker.

- Place the sticker center at radius 80 mm. The 25 mm sticker then spans radius 67.5 to 92.5 mm and stays 7.5 mm inside the 100 mm flange edge. The first draft used 85 mm; the model moved it to 80 mm so the reader board, which cannot sit lower than the platform top, is centered on the tag.
- With the tag at the bottom, its center is 129.7 - 80 = 49.7 mm above the desk (spool center height from the model, `03-model-notes.md`). The pocket cavity starts 0.5 mm above the platform top and holds a 40.4 mm board, so its center is at 49.4 mm. The two differ by 0.3 mm.
- Assume a usable lateral window of plus or minus 15 mm around the reader center (assumption; the PN532 range is typically a few centimeters and the real window needs a test). The angular window is then 2 x asin(15 / 80) = about 22 degrees.

So what: the owner must rotate the spool until the sticker is within about 22 degrees of straight down. The page should say "Turn the spool until the tag is at the bottom" when no tag is seen and a spool is present, but presence is only known from weight above about 20 g. One sticker per spool also means the spool must face the reader side, so the sticker goes on the flange that faces the reader in the owner's chosen variant (Q8).

## 6. Gaps and risks

| ID | Gap or risk | Consequence | Next step |
|---|---|---|---|
| G-21 | Partly closed. The vendor wiki lists a separate 4-pin 1.25 mm Expand socket carrying GPIO2, 3, 14 and 21 and no power pins, so the HX711 takes 3V3 and GND from the I2C socket (P4, pins 1 and 2). Still open: the Expand socket's pin order | Wrong pins wired | Read the vendor schematic before wiring |
| G-22 | The measure code path when the empty weight is unknown | The save may fail or compute nonsense | Read Spoolman's database layer, test on a mock |
| G-23 | The lookup loads the whole spool list into 64 KB. If one spool record is about 1.5 KB (assumption), the cap is about 43 spools | Lookup fails with "bad reply" once the list grows | Owner runs a read-only `GET /api/v1/spool` and reports the byte count; the buffer can grow because the board has 8 MB of PSRAM |
| G-24 | Real width and diameter of each brand's spool | A spool wider than 70 mm does not fit | Measure one spool per brand |
| G-25 | Empty weight varies between spools of the same brand | Net weight is off by that variation, which may exceed the 1 to 3 g scale error | Weigh the empties once, store per spool |
| G-26 | HX711 board sample rate | Slower settling than assumed | Measure on the device |
| G-27 | The tag read window at the flange is assumed, not measured | The 20 degree window may be much smaller | Read test with a real spool |
| G-28 | The panel renders the proposed layout untested | Text clipping or crowding | Mockup first, then the owner's device |

## 7. Validation

Run on 2026-11-22; results are in `02-validation-log.md`. The ESPHome check ran on version 2025.7.5 only, with two scratch edits, because that is the newest version this machine's Python 3.10 can install. The repository's own `scripts/check.sh` was not run.

Acceptance, by who must act:

- **Checked here, no device:** pins do not clash; `esphome config` accepts the new `hx711` sensor and the larger fonts on a scratch copy of the firmware; arithmetic reruns.
- **Needs the owner:** G-21 (schematic), G-23 (list size), G-24 and G-25 (spool measurements), then flashing and trying the build. Display, touch, NFC, HX711 and the HTTP calls are untested by any check here.

## 8. Next steps

1. Owner answers Q2, Q3 and Q8 in `01`, and runs the read-only list-size check (G-23).
2. Mockup of the Spool page at 480 x 320.
3. Firmware change in `filament-nfc-reader` after the design is approved, with `docs/reference/API.md`, README, ledger and open-items updated and `scripts/check.sh` green.

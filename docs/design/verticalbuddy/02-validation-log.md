# Validation log for 02-firmware-and-spoolman.md

Run 2026-11-22 on the owner's machine (Linux VM, Python 3.10, ESPHome 2025.7.5 in a scratch virtual environment in /tmp). Nothing in the firmware repository was changed, and no call went to Bambuddy or Spoolman.

| # | Check | Result | Limit |
|---|---|---|---|
| 1 | Pins GPIO2 and GPIO14 against every GPIO in the firmware YAML (10, 11, 12, 13, 15, 16, 17, 45, 46) | No clash. Neither is a strapping pin (GPIO0, 3, 45, 46 are) | Free-pin claim comes from a text summary of the vendor manual, not the schematic (G-21) |
| 2 | Arithmetic rerun: 146 ppi, 153,600 vs 384,000 pixels (40%), 61 ms transfer, the first-draft tag radius (85 mm, 20.3 degree window), revised to 80 mm in `03-model-notes.md` (tag height 49.7 mm, window 21.6 degrees), 65,536 / 1,500 = 43 spools | All match the document | Inputs marked as assumptions are still assumptions |
| 3 | Page layout arithmetic | **Found an error:** three 140 px buttons with 12 px gaps total 444, not the 456 px area. Fixed to 144 px buttons (456). Name block ends at 468, the right margin; bottom edge 306 of 320 | Layout never rendered |
| 4 | `esphome config` on a scratch copy of the real firmware | The unmodified firmware **fails** on 2025.7.5: `board` is required and `rotation` is unknown to `lvgl`. It passes once `board` is added and `rotation: 90` is removed. The owner's ESPHome is newer than this | The repository's `scripts/check.sh` was not run; it needs the owner's ESPHome version |
| 5 | Same scratch copy plus an `hx711` sensor on GPIO2 and GPIO14 with `calibrate_linear`, a template Tare button, a `montserrat_48` label, and a PUT request | Accepted. **Found an error:** `http_request.put` is not an action; `http_request.send` with `method: PUT` is accepted. The document now says so | Syntax and component support only. Display, touch, NFC, HX711 and HTTP are untested |
| 6 | Spoolman routes against Spoolman's source | `measure` takes `weight` (gross grams); `PATCH` replaces all `extra` fields; `use` takes length or weight | Code that subtracts the empty weight was not visible (G-22). Version of the owner's Spoolman unknown |
| 7 | Consistency with `01` | Q4, Q7, G-02, G-06, G-12 and S-03 updated to match; G-21 to G-28 are new and referenced | None |
| 8 | Em dash scan of both documents | Zero | None |

**Not validated:** any behavior on the device, the real Spoolman list size, spool dimensions, the tag read window, the HX711 board's sample rate, the vendor schematic.

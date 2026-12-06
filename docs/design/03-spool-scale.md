# 03: Spool scale (OI-26)
Status: DRAFT 2026-11-27, from the owner's request to weigh a spool after its tag is scanned and keep the weight.

In short: an external HX711 load-cell scale feeds the unit, and after a successful tag lookup the unit caches the spool's weight with its spool id. The HX711 board sits inside the case pillar, and the load cell and its platform are a separate part.

## 1. Write-up
**Goal.** After a tag scan identifies a spool, read the scale, keep the weight and the spool id, and show the weight on the confirm screen.

**Decisions.**
- The scan and lookup finish first, then the weight is read. The PN532 blocks the main loop for about a quarter second while it reads a tag, so reading the scale afterward keeps that delay out of the measurement (log line seen on the owner's unit: 254 ms).
- The load cell stays outside the case. The arm holds the PN532, and an aluminum load cell under its antenna would weaken tag reads. The arm is also a cantilever on two dovetail rails and one M3x6 screw, sized for a tag tap, not for a spool resting on a load cell.
- The HX711 board goes into the pillar's service cavity, which is 29 mm wide inside (`CX0`, `CX1` in `build_case.py`). The load cell cable leaves through the rear cover.
- Wiring uses GPIO14 (DT) and GPIO21 (SCK) from the display board's Expand connector. The wiring document lists both as free, and neither is a strapping pin.
- Firmware keeps `cached_weight` and `cached_weight_spool` as globals with `restore_value: true`, and publishes a "Last Spool Weight" sensor to Home Assistant.

**Alternatives rejected.** Load cell inside the arm under the pad (antenna and strength problems above). Reading the scale while the tag is read (the loop delay can skip readings).

**Not established.** The Expand connector pin order, and where its 3V3 and GND come from, are unmeasured (the LCDWiki table lists only the four GPIOs). The HX711 board and load cell dimensions are not measured. The calibration pair in `calibrate_linear` is a placeholder until the owner reads two raw values. No part of this was flashed or printed.

**Risks.** See section 6.

## 2. Wireframes
```
 main_page ... tap slot -> scan_page -> (tag read, lookup) -> confirm_page
                                                              "Spool #N (PLA) for slot S
                                                               Weight: 812 g
                                                               Put the filament in the AMS, then press OK"
```

## 3. Flowchart
```
tag read
  |-- no slot selected --> homeassistant.tag_scanned (unchanged)
  `-- slot selected --> Spoolman lookup
         |-- fail --> result_page (unchanged messages)
         `-- spool found --> capture_weight (wait 1 s, read scale_g)
                              --> cached_weight, cached_weight_spool, Last Spool Weight sensor
                              --> confirm_page shows the weight
```

## 4. Data flow
```
load cell -> HX711 -> GPIO14/GPIO21 -> scale_g (smoothed) -> capture_weight -> globals (flash) + Home Assistant sensor
```
No new outside calls and no writes to Bambuddy or Spoolman. Sending the weight to Spoolman as remaining weight is a later step and needs its own design.

## 5. Steps (each its own commit, check green between)
1. Measure the HX711 board, the load cell and the Expand connector, and record them here.
2. Add the `sensor`, `globals`, `capture_weight` script and confirm-screen line to `firmware/filament-selector.yaml`, with `CHANGE ME` on the calibration pair. Update the README tables, pin table, BOM and wiring SVG.
3. Add the HX711 pocket and the cable opening in the rear cover to `build_case.py`, update `cad/reader-case/README.md`, and rerun the case checks.
4. Owner flashes, calibrates and prints.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| HX711 board does not fit the pillar cavity | Measure first (step 1) and check clearance in the script before changing the case |
| Expand connector has no power pins | Take 3V3 and GND from the I2C socket, confirm with a multimeter |
| Weight drifts or jitters | Moving average in firmware, settle delay, owner checks on the real scale |
| Firmware change breaks the build | `scripts/check.sh` (syntax only; device behavior is untested by the check) |

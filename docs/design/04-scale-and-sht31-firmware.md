# 04: Firmware for the VerticalBuddy scale and SHT31 (OI-26)
Status: BUILT 2026-11-29, from the owner's instruction to update the firmware for the VerticalBuddy add-on (the HX711 sits in the VerticalBuddy base; an earlier pillar-based draft was removed and stays in the repository history).

## 1. Write-up
**Goal.** Read the spool scale and the SHT31 temperature and humidity sensor, show the spool weight on the Confirm screen, and publish all readings to Home Assistant. No new outside calls, and nothing is written to Bambuddy or Spoolman.

**Decisions.**
- HX711: `hx711` sensor on GPIO14 (DT) and GPIO21 (SCK), the Expand socket pins from the vendor table, read every 500 ms, smoothed with a moving average. The calibration pair lives in the substitutions as `scale_raw_empty`, `scale_raw_known` and `scale_known_g`, each marked `CHANGE ME`, and is documented in the README.
- The weight is shown on the Confirm screen only when `scale_enabled` is `"true"`. It defaults to `"false"`, because the placeholder calibration produces wrong numbers and a wrong weight on screen is worse than none.
- The weight is read from the smoothed sensor state after the Spoolman lookup, so the PN532 read delay (about a quarter second) is not part of the measurement. Design 03 proposed a one second wait; the moving average already provides it, so no wait is added.
- The captured weight and spool id are kept in `cached_weight` and `cached_weight_spool` (flash, restored after a reboot) and published as the "Last Spool Weight" sensor.
- SHT31: `sht3xd` at 0x44 on the existing I2C bus (the PN532 is 0x24, the touch controller 0x38), every 60 s, entities "Case Temperature" and "Case Humidity".

**Alternatives rejected.** Waiting one second before reading (redundant with the smoothing). Sending the weight to Spoolman as remaining weight (a separate design and a write to the owner's server).

**Not established.** The Expand socket pin order and which board socket it is (see `docs/builds/verticalbuddy-display-board.md`). The calibration pair. Whether the SHT31 pads and bus capacitance work at 80 kHz with the PN532. The HX711 reads correctly from 3V3 (the module is usually specified for 2.6 to 5.5 V, not checked here). Behavior on the device: the check validates syntax and components only.

## 2. Wireframes
```
Confirm screen with scale enabled:
   Assign spool #12 (PLA)
   to slot 2?
   Weight: 812 g
```

## 3. Flowchart
```
tag read -> Spoolman lookup -> spool found --> scale_enabled and a smoothed reading exists?
                                                  |-- yes --> cache weight, publish Last Spool Weight, add the Weight line
                                                  `-- no  --> Confirm screen as before
```

## 4. Data flow
```
load cell -> HX711 -> GPIO14/GPIO21 -> Spool Scale (g) -> Confirm screen, cached_weight (flash), Last Spool Weight (Home Assistant)
SHT31 -> I2C 0x44 -> Case Temperature, Case Humidity (Home Assistant)
```

## 5. Steps
1. Add the sensors, globals and substitutions to `firmware/filament-selector.yaml`. Update the README tables, pin table, BOM, wiring SVG and the overview map. (Done, `esphome config` valid.)
2. The owner flashes, reads the raw value with nothing on the scale and with a known weight, enters the three calibration values, sets `scale_enabled` to `"true"` and flashes again.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| Expand pins or power are not as assumed | Check with a multimeter before connecting the HX711; 3V3 and GND come from the I2C socket |
| SHT31 not found on the bus | Swap SDA and SCL at the SHT31 pads (design 11, decision 9); look at the I2C scan in the log |
| Calibration is wrong | `scale_enabled` stays `"false"` until the owner has calibrated |
| The extra 60 s and 500 ms polling slows the screen | Untested on the device; the HX711 read is fast and the SHT31 runs once a minute |

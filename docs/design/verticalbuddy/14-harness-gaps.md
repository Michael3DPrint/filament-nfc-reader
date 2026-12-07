# Design 14: closing the harness gaps

Status: modeled and computed on the CAD; nothing printed or laid. Closes the three gaps listed in design 13.

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

## 1. Gaps and fixes

| Gap (design 13) | Fix | Where |
|---|---|---|
| The NFC bundle dropped about 33 mm over the right front post with nothing holding it | A vertical retaining channel on the post front face: 3.4 mm wide, 1.5 mm lip opening (the same as the wire lanes), 2.8 mm deep, from z = 20 to the post top at z = 32, open to the front and the top. It prints vertical, so it needs no support. | `CLIP_X`, `CLIP_Z0`, `CLIP_D` in `cad/verticalbuddy/src/build_model.py`; part of `Body_Merged` |
| The cell pigtail had 25 to 63 mm of slack and nowhere to stow it | Trim the pigtail to 45 mm from the cell end at the HX711 end before soldering. The route is 28 mm, so about 17 mm of slack is left. No geometry change. | verticalbuddy-assembly.md A4 |
| The PN532 bundle bent at 2.3 mm radius where the drop meets the lane | The drop was re-routed down the channel and eased into the lane at y = 100 heading forward. Tightest bend is now 3.8 mm radius. The two display runs got rounded 90 degree turns (4.5 mm legs) and are 3.3 and 3.4 mm. | free-part waypoints in `cad/verticalbuddy/src/check.py` and `cad/verticalbuddy/src/check_prebuilt.py` |

## 2. Assumptions

- The bend rule is 3.0 mm, taken as three times the outer diameter of one 28 AWG silicone wire (about 1.0 mm). That is an assumed static-bend rule, not a measurement on the real wire.
- The bundle is 1.8 mm across, the same assumption as the lanes.
- The channel opening is 1.5 mm against a 1.8 mm bundle, so it presses in with about 0.3 mm of squeeze, like the lanes. Not tested on real silicone wire.

## 3. Checked (computed, `cad/verticalbuddy/src/check.py`, `cad/verticalbuddy/src/check_prebuilt.py`, `cad/verticalbuddy/src/install_test.py`)

- The new bundle path is clear of every solid in the final position and its lane-level samples drop in from above.
- About 13 mm of the path lies inside the 12 mm channel (0.3 mm model tolerance).
- Every wire run has a tightest bend of at least 3.0 mm: PN532 bundle 3.8, HX711 bundle 3.1, SHT31 spur 6.2, cell pigtail 3.1, display runs 3.3 and 3.4.
- The channel adds no new overhang in the print orientation, and the 39 install checks, the 27 display checks and the 26 pre-built harness checks pass.

## 4. Not checked

- Whether the bundle really stays in the channel, and how much force it takes to press it in.
- The wire is a rigid tube in the CAD; flexing and the order of handling are still the open dry run (VB-17).
- The HX711 bundle (3.1 mm) and the cell pigtail (3.1 mm) are only just above the assumed rule.

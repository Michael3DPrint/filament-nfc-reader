# 08 HX711 cover

Status: designed, built in the model and checked in CAD. Not printed.

## Problem

The owner printed the build and found the HX711 board exposed. The board sits in an open-top tray on Arm_Base. The platform above it starts at x = -47 mm, but the tray spans x = -59 to -32 mm, so the board is visible and reachable from above on its left side, and nothing closes the tray anywhere. Reported by the owner, not measured on the print.

## Decision

Add one small printed part, HX711_Cover, that slips over the tray. The arm is not reprinted: the cover is a separate part and fits the tray that is already printed.

| Item | Value | Reason |
|---|---|---|
| Shape | Flat top plate with a short skirt around the tray | Prints top-face down with no supports |
| Tray (existing) | x = tx +/- 13.5, y = 134 to 174, top at z = 10 | `HX711 tray lip` in `lib.scad` |
| Skirt clearance | 0.15 mm per side | Slip fit, no tools |
| Top plate | 2.0 mm, underside 0.2 mm above the tray top | The board top is at z = 8, so the board is never touched |
| Skirt | 1.6 mm wall, 3 mm deep | Holds the cover in place against sideways push |
| Front notch | 5 mm wide at the cable exit | The HX711 cable already leaves through the tray's front notch |
| Rear notch | 6 mm wide, 5 mm deep into the plate, full height | The load-cell wires cross the rear tray wall at z up to about 11.2 (approximate route, see design 04) and would be pinched by a closed plate |
| Retention | Friction only; one dab of thin CA glue on the skirt is optional | The cover carries no load. Nothing above it touches it: the platform underside is at z = 24.2 |

## What is not covered

The two notches stay open by design (about 5 x 3 mm at the front, 6 mm wide at the rear). The wire stays visible there. Closing them would pinch the wires.

## Checks

`check_hxcover.py` loads the cover with the arm base, the HX711 board, the three wire bundles and the platform in all three positions and asserts no volume overlap, correct clearance to the platform and the load-cell parts, and a watertight single body. It does not test fit on the printed tray; that needs the owner to try it.

## Assembly

New step 2b: after the HX711 and its cables are laid in, slip HX711_Cover over the tray. It must go on before the platform is lowered (the platform does not touch it, but the step order keeps the tray visible while wiring).

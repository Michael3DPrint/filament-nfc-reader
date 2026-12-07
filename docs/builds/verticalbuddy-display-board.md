# Display board data (ES3C40P) for VerticalBuddy

One home for everything known about the display module, so it is not looked up again. Each row says where it came from. Nothing here was measured on the owner's hardware by Claude; the values come from the vendor drawing as recorded in the project, the owner's own measurements recorded in the project notes, and the case generator script.

Sources, all in the "ESP32 NFC Build" project: `case-design-notes.md` (owner's notes, 2026-11-15), `build_case.py` (generator for the printed case, copy in `cad/verticalbuddy/src/ref/build_case.py`), and `working-build-notes.md`. The module drawing and STEP are the LCDWiki ones named in `build_case.py`.

## Module

| Fact | Value | Source |
|---|---|---|
| PCB | 61.04 x 112.21 x 1.6 mm | case notes |
| Mounting holes | 104.2 x 53.04 mm apart (half spacing 52.1 and 26.52), M3 clearance, hole diameter not recorded (peg sized 2.8 mm for it) | case notes, script |
| Lens outer | 94.57 x 60.88 mm | case notes |
| Visible area | 83.82 x 55.98 mm, centered 2.8 mm off the PCB center toward the non-USB end | case notes, script (`VA_U`) |
| Total thickness | 11.45 mm (stack, with back parts 5.0 mm) | case notes, script |
| Standoffs | 6.4 mm diameter, 5.95 mm tall, 2.5 mm pilot holes 7 mm deep, M3 x 8 screws (M3 x 10 bottoms out) | case notes, script |
| Lens position | 0.2 mm below the pocket rim | case notes |
| USB-C | on the right when facing the screen, opening 8.2 mm tall | case notes |

## Sockets on the back of the board

| Socket | Position | Source |
|---|---|---|
| P4, the I2C socket: 3V3, GND, SCL, SDA | Left when viewed from the back of the board; 14.5 mm left of the module center (u = -14.5) when facing the screen with USB-C on the right | owner, confirmed 2026-11-15 |
| The other 4-pin socket | u = -34.5. The notes call it "the other 4-pin socket". It is **assumed** to be the Expand socket (GPIO2, 3, 14, 21; the HX711 DT and SCK use GPIO14 and GPIO21). Not confirmed. | case notes |
| Cable behavior at P4 | The cable turns 90 degrees at 10 mm of straight run above the socket. That 10 mm already includes the turn. | owner measurement |
| Divider notch | Open top, floor 8 mm above the PCB top, spans x -19.5 to -9 over P4; the cable then runs straight back into the pillar cavity; centerline clearance 1.7 mm (1.5 needed) | script, case notes |
| Chamber above the screen | 12.7 mm (`TOPX`) between the PCB top and the cap | script |
| Faceplate snap grooves | In the pocket side walls above the PCB, 0.8 mm deep, v 68.5 to 77.5 | script |
| Pocket wall | 3.0 mm sides, 3.0 mm divider, pocket depth 12.6 mm | script |

## Frame

The case generator's frame is the VerticalBuddy frame shifted by 32 mm in y: `display_ref.py` applies that shift (the body mesh starts at y = 0). The screen plane is inclined 65 degrees from horizontal. The module's local axes: u along the long side, v up the slope, w out of the screen.

## One body source

The generator body (`cad/verticalbuddy/src/ref/build_case.py`) is the only source of the display body, and `Body_Merged` is built from it. The owner's older mesh `Case_Body_assembled.stl` is not in the repository and is no longer a source; it differed from the generator by about 1.8 cm3 in thin shells and had no faceplate snap grooves (a probe of the groove volume found solid). The owner reported the unit assembled and working, without saying which body was printed. A body printed from the old mesh has no grooves, so the Faceplate snaps need a body printed from `Body_Merged`.

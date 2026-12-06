# Open items (live status)
This file is the live list of open work. Finished work moves to `docs/TASK_LEDGER.md`, and an item is marked `[x]` here only while its ledger row is being written.

| ID | Item | Type | Who | Priority | Design |
|---|---|---|---|---|---|
| OI-07 | Confirm the PN532 header order | docs | owner | low | |
| OI-09 | Write assembly instructions for the case | docs | owner | medium | |
| OI-26 | Spool scale and SHT31: flash, calibrate, check on the device | feature | owner | medium | 03, 04 |
| OI-28 | Station UI: climate, weigh and save, link tag, assign from a scan | feature | owner | medium | 05 |
| OI-29 | One repository, two options: reader without the scale, VerticalBuddy with it; BOM check | feature | Claude, then owner | medium | 06 |
| OI-30 | Home screen with Scan spool and Config buttons | feature | owner, then Claude | medium | 07 |
| OI-31 | Pattern audit fixes and the slot card redesign | feature | owner, then Claude | medium | 08 |
| OI-32 | Repository layout: docs, firmware, cad and scripts each in one place | refactor | owner, then Claude | medium | 09 |

## OI-07 Confirm the PN532 header order  `[ ]`
Type: docs. Priority: low. The diagram uses VCC, SDA, SCL, GND, taken from the owner's prototype wiring drawing. On 2026-12-05 the owner reported that the reader worked only after the two I2C data wires were reversed, and the diagram now shows the crossing. Still open: whether the module's labels or the socket's are the swapped ones. Done when the owner has compared both against the silkscreen.

## OI-09 Write assembly instructions for the case  `[ ]`
Type: docs. Priority: medium. The documents list the parts, the screws and the print settings, but nothing says in what order to assemble the case, where the PN532 sits, or how the spine cover fits. Done when a builder can assemble the unit from the case README alone. The owner knows the order, so it needs their input.

## OI-26 Spool scale and SHT31: flash, calibrate, check on the device  `[ ]`
Type: feature. Priority: medium. Design: `docs/design/04-scale-and-sht31-firmware.md` (the firmware entries are written and `esphome config` is valid; design 03 is the earlier pillar-based draft). Done when the owner has flashed the unit, confirmed the Expand pins, calibrated the scale on the Scale screen (design 05 replaced the `scale_` calibration values and `scale_enabled`), and seen the SHT31 in Home Assistant. Nothing has been flashed or run on the device.

## OI-28 Station UI  `[ ]`
Type: feature. Priority: medium. Design: `docs/design/05-station-ui.md`, built in seven steps, each flashable on its own. Done when all seven steps are built with `scripts/check.sh` green, and the owner has flashed each step and checked the screens, the scale, and the weight, tag and assignment writes on the device. Status 2026-11-29: all seven steps built and pushed to `main`; `scripts/check.sh` is green. The generated firmware C++ passes a host syntax compile against ESPHome's and LVGL's headers, but a full ESP32 compile could not be run in the build environment (ESP-IDF and the PlatformIO registry could not be downloaded). Nothing has been compiled for the ESP32, flashed or sent to the owner's servers. Next, the owner: compile in the ESPHome dashboard (Install, Manual download), then flash and try each flow; check that the Bambuddy API key may read the inventory (tag data and brand weights).

## OI-29 One repository, two options  `[ ]`
Type: feature. Priority: medium. Design: `docs/design/06-reader-and-verticalbuddy-builds.md`. Done when both firmware files build from one shared body with `scripts/check.sh` green, VerticalBuddy lives in `cad/verticalbuddy/` and `docs/builds/` with its status merged here, both BOMs carry the design 06 findings, and the owner has flashed each unit. Status 2026-11-29: Q1 to Q4 answered and steps 1 to 5 built and pushed to `main`; `scripts/check.sh` is green. Both units validate and their generated C++ passes a host syntax compile, but neither was compiled for the ESP32 (ESP-IDF could not be downloaded here). VerticalBuddy is in `cad/verticalbuddy/` and `docs/builds/` with its items below as VB-01 to VB-18, and its rebuilt 3MF has not been opened in Bambu Studio (VB-09). Nothing has been flashed. Next, the owner: compile and flash each unit.

## VerticalBuddy hardware (VB items)

These items came with VerticalBuddy when it moved into this repository (design 06). Their Design column names VerticalBuddy's own designs in `docs/design/verticalbuddy/` ("VB 09 s33" is design 09, section 33). Nothing in VerticalBuddy has been printed, assembled, flashed or powered; every item that says "owner" needs the real parts. High blocks the first print, medium the first working scale, low is polish.

| ID | Item | Type | Who | Priority | Design |
|---|---|---|---|---|---|
| VB-01 | Print the first set and check the fits | test | owner | high | VB 09, VB 10 |
| VB-02 | Confirm which display body was printed (grooves) | check | owner | high | VB 10 |
| VB-03 | HX711 pin fit on the real board | test | owner | high | VB 09 s33 |
| VB-04 | Screen pegs: PCB hole fit and faceplate clamp posts | test | owner | medium | VB 10, VB 12 |
| VB-05 | Faceplate snap fit and window alignment | test | owner | medium | VB 12 |
| VB-06 | Confirm which socket is Expand and its pin order | check | owner | high | `docs/builds/verticalbuddy-display-board.md` |
| VB-07 | Overload stop height from the real cell deflection | test | owner | medium | VB 10 |
| VB-08 | Free-end bolt access and spacer ring creep | test | owner | medium | VB 10 |
| VB-09 | Open and slice `VerticalBuddy.3mf` in Bambu Studio | test | owner | high |  |
| VB-10 | SHT31: real board size, hole and pads | check | owner | medium | VB 09 s30 |
| VB-11 | Flash the scale and SHT31 firmware and calibrate: tracked as OI-26 | feature | owner | medium | 04, 05, 06 |
| VB-12 | NFC read through the side plate, and card insertion margin | test | owner | medium | VB 09 s28 |
| VB-13 | Wire lengths, splice position and 3V3 current margin | test | owner | medium | VB 09 s29 |
| VB-14 | Plates touch the body at y = 68.0 with no gap | tolerance | owner | low | VB 09 s31 |
| VB-15 | Reconcile the owner body mesh with the repo generator body | check | Claude | low | `docs/builds/verticalbuddy-display-board.md` |
| VB-18 | Print the right plate and Plate_Cover: cover fit, card read through the 1.0 mm cover | test | owner | high | VB 15 |
| VB-17 | Dry-run the pre-built harness in the printed body | test | owner | high | VB 13 |
| VB-16 | Re-render illustrated stages 1 to 6 with pegs, faceplate, display and the designed sensing plate | docs | Claude | low |  |

## VB-01 Print the first set and check the fits  `[ ]`
Type: test. Priority: high. Done when the owner has printed the parts, fitted the inserts and screws, and reported the plate and cap fit, the lane barbs on real wire and the insert depths. A first print of one side plate and one cap is enough to start. Nothing has been printed.

## VB-02 Confirm which display body was printed  `[ ]`
Type: check. Priority: high. The owner mesh `Case_Body_assembled.stl` has no snap grooves in the pocket walls and the repo generator `build_case.py` does. `Body_Merged` is built from the generator. Done when the owner says which one was printed and whether the pocket walls carry grooves. `Body_Merged` is a new print either way.

## VB-03 HX711 pin fit on the real board  `[ ]`
Type: test. Priority: high. The hole size, spacing and offset were scaled from one photo. Done when the board snaps onto the printed pins, or the three constants in `cad/verticalbuddy/build_model.py` are corrected and the part is reprinted.

## VB-04 Screen pegs  `[ ]`
Type: test. Priority: medium. The PCB hole diameter is not recorded (3.2 mm assumed for the 2.8 mm pegs). Done when the PCB drops onto the pegs and the faceplate clamp posts hold it with no staking.

## VB-05 Faceplate snap fit and window alignment  `[ ]`
Type: test. Priority: medium. The two snap fingers stand on the panel back so the faceplate prints face down with no overhang (a first version with the fingers hanging 0.8 mm above the panel would not slice: floating cantilevers). They bend across the layer lines at their base, so they may crack. Done when the faceplate clicks in and out without cracking, the clamp posts hold the PCB, and the window lines up with the lens.

## VB-06 Confirm which socket is Expand  `[ ]`
Type: check. Priority: high. The case notes name P4 (u = -14.5) and "the other 4-pin socket" (u = -34.5). The HX711 harness assumes the second socket is Expand with DT on GPIO14 and SCK on GPIO21. Done when the owner confirms the socket and its pin order on the board.

## VB-07 Overload stop height  `[ ]`
Type: test. Priority: medium. The stops stand 1.0 mm under the plate, a guess. Done when the plate drop under a known weight is measured and the post height is set to about twice that drop.

## VB-08 Free-end bolt access and ring creep  `[ ]`
Type: test. Priority: medium. The free-end bolts go in from below, so the unit has to be lifted. The printed 3 mm rings may creep under load; steel washers are the fallback. Done when both have been tried.

## VB-09 Open and slice the 3MF  `[ ]`
Type: test. Priority: high. The 3MF was built from the saved template and checked only by structure and part size. Done when Bambu Studio opens it and slices all four plates.

## VB-10 SHT31 real board  `[ ]`
Type: check. Priority: medium. Size, hole and pad positions are assumed. Done when the real board sits on its pin and the pads reach the wires.

## VB-11 Flash the scale and SHT31 firmware and calibrate  `[ ]`
The same work as OI-26, which holds its status and closes it. The firmware is `firmware/verticalbuddy.yaml` (design 06); the Expand pins it assumes are VB-06.

## VB-12 NFC read and card insertion  `[ ]`
Type: test. Priority: medium. The card read window through the plate and the 1 mm low, 20 degree insertion path are computed only. Done when a tag reads at the intended spool position.

## VB-13 Wire lengths and current  `[ ]`
Type: test. Priority: medium. Lengths come from the CAD route (2 mm grid) and the splice at about 60 mm. The 3V3 current for the PN532, HX711 and SHT31 together and the bus capacitance were not measured. Done when a dry fit confirms the cuts and the three boards run together.

## VB-14 Plates against the body  `[ ]`
Type: tolerance. Priority: low. The plates and base touch the body at y = 68.0 with no gap, so printing tolerance could bind. Done when the first print fits, or a gap is added.

## VB-15 Reconcile the two body sources  `[ ]`
Type: check. Priority: low. The mesh and the generator differ by thin shells and the grooves. Done when one source is declared the master.

## VB-18 Plate cover fit and read range  `[ ]`
Type: test. Priority: high. The right plate hides the NFC card behind a 1.0 mm flat cover (design 15). Computed only. Done when the owner has printed the plate and cover (and a spare cover), pressed the cover in with the card and wires installed, and reported whether the snap arms click and hold, the cover seats flush, and the spool tag still reads.

## VB-17 Dry-run the pre-built harness  `[ ]`
Type: test. Priority: high. The harness fit was computed with rigid tubes (design 13). Done when the owner has built the harness in Part A, laid it in the printed body in the Part C order and reported whether the card, the plugs and the display drop-on work with the wires attached.

## VB-16 Re-render illustrated stages 1 to 6  `[ ]`
Type: docs. Priority: low. The six stage images in `docs/images/verticalbuddy/` predate the screen pegs, faceplate, display and designed sensing plate. Done when the six images are re-rendered (Blender scene in `cad/verticalbuddy/export_scene.py` and `render_scene.py`) and `docs/images/verticalbuddy/` agrees with the steps.

## OI-30 Home screen with Scan spool and Config buttons  `[ ]`
Built from `docs/design/07-home-screen.md`; `scripts/check.sh` is green. The owner flashes it and tries Scan spool, Config, tapping a slot and the "Next:" line, and checks that long material names fit the slot cards.

## OI-31 Pattern audit fixes and the slot card redesign  `[ ]`
Approved by the owner on 2026-12-05 and built in the order of the plan in `docs/design/08-pattern-audit-and-fix-plan.md`; `scripts/check.sh` is green, which proves only that the config is valid and the host tests pass. Not done: the layout lint (no widget off screen or overlapping), mocks for the Config screen and a refresh of the older Spool and Scale mocks, and the spool, scale and empty-weight bottom buttons still declare their own geometry rather than using `parts/button.yaml` (they match the same row). The owner flashes and checks: card names (two lines, the `AMS data:` line), the Pick slot cards, the Insert screen, every Cancel button position, the Result OK button, and that the slot names appear. The reply shape of Bambuddy's slot-assignments call is unverified (`docs/reference/API.md`, Not verified).

## OI-32 Repository layout  `[ ]`
Designed in `docs/design/09-repository-layout.md`. Waiting for the owner to approve the layout before any file is moved.

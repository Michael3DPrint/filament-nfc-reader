# Open items (live status)
This file is the live list of open work. Finished work moves to `docs/TASK_LEDGER.md`, and an item is marked `[x]` here only while its ledger row is being written.

| ID | Item | Type | Who | Priority | Design |
|---|---|---|---|---|---|
| OI-09 | Write assembly instructions for the case | docs | owner | medium | |

## OI-09 Write assembly instructions for the case  `[ ]`
Type: docs. Priority: medium. The documents list the parts, the screws and the print settings, but nothing says in what order to assemble the case, where the PN532 sits, or how the spine cover fits. Done when a builder can assemble the unit from `docs/builds/reader-case.md` alone. The owner knows the order, so it needs their input.

## VerticalBuddy hardware (VB items)

These items came with VerticalBuddy when it moved into this repository (design 06). Their Design column names design 11 (VerticalBuddy hardware). The owner reported on 2026-12-06 that VerticalBuddy is printed, assembled and tested, so the hardware items that needed the real parts are closed (see the ledger). The two that remain are Claude's.

| ID | Item | Type | Who | Priority | Design |
|---|---|---|---|---|---|
| VB-16 | Re-render illustrated stages 1 to 6 with pegs, faceplate, display and the designed sensing plate | docs | Claude | low |  |

## VB-16 Re-render illustrated stages 1 to 6  `[ ]`
Type: docs. Priority: low. The six stage images in `docs/images/verticalbuddy/` predate the screen pegs, faceplate, display and designed sensing plate. Done when the six images are re-rendered (Blender scene in `cad/verticalbuddy/src/export_scene.py` and `render_scene.py`) and `docs/images/verticalbuddy/` agrees with the steps.


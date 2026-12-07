# Open items (live status)
This file is the live list of open work. Finished work moves to `docs/TASK_LEDGER.md`, and an item is marked `[x]` here only while its ledger row is being written.

| ID | Item | Type | Who | Priority | Design |
|---|---|---|---|---|---|
| OI-09 | Write assembly instructions for the case | docs | owner | medium | |
| OI-31 | Pattern audit fixes and the slot card redesign | feature | Claude | medium | 08 |

## OI-09 Write assembly instructions for the case  `[ ]`
Type: docs. Priority: medium. The documents list the parts, the screws and the print settings, but nothing says in what order to assemble the case, where the PN532 sits, or how the spine cover fits. Done when a builder can assemble the unit from `docs/builds/reader-case.md` alone. The owner knows the order, so it needs their input.

## OI-31 Pattern audit fixes and the slot card redesign  `[ ]`
Approved by the owner on 2026-12-05 and built in the order of the plan in `docs/design/08-pattern-audit-and-fix-plan.md`; `scripts/check.sh` is green, which proves only that the config is valid and the host tests pass. Not done: the layout lint (no widget off screen or overlapping), mocks for the Config screen and a refresh of the older Spool and Scale mocks, and the spool, scale and empty-weight bottom buttons still declare their own geometry rather than using `parts/button.yaml` (they match the same row). The owner reported on 2026-12-06 that the unit was tested and works, with no per-screen results. The reply shape of Bambuddy's slot-assignments call is still unverified (`docs/reference/API.md`, Not verified) until a real reply is recorded.

## VerticalBuddy hardware (VB items)

These items came with VerticalBuddy when it moved into this repository (design 06). Their Design column names VerticalBuddy's own designs in `docs/design/verticalbuddy/` ("VB 09 s33" is design 09, section 33). The owner reported on 2026-12-06 that VerticalBuddy is printed, assembled and tested, so the hardware items that needed the real parts are closed (see the ledger). The two that remain are Claude's.

| ID | Item | Type | Who | Priority | Design |
|---|---|---|---|---|---|
| VB-15 | Reconcile the owner body mesh with the repo generator body | check | Claude | low | `docs/builds/verticalbuddy-display-board.md` |
| VB-16 | Re-render illustrated stages 1 to 6 with pegs, faceplate, display and the designed sensing plate | docs | Claude | low |  |

## VB-15 Reconcile the two body sources  `[ ]`
Type: check. Priority: low. The mesh and the generator differ by thin shells and the grooves. Done when one source is declared the master.

## VB-16 Re-render illustrated stages 1 to 6  `[ ]`
Type: docs. Priority: low. The six stage images in `docs/images/verticalbuddy/` predate the screen pegs, faceplate, display and designed sensing plate. Done when the six images are re-rendered (Blender scene in `cad/verticalbuddy/src/export_scene.py` and `render_scene.py`) and `docs/images/verticalbuddy/` agrees with the steps.


# Design 15: clean side walls with the NFC card hidden

Status: modeled and computed on the CAD; nothing printed or sliced.

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

## 1. Why

The side plates were lightened shells. The inner face showed an open hollow with ribs and bosses, the card pocket and the wire groove. The owner wants to keep the full-height walls but not see the NFC board.

## 2. Assumptions

The ugly part is the open inner face, and "hidden" means nothing of the card, its wires or the groove is visible from the spool side. This was read from the owner's messages, not confirmed on a print.

## 3. Change

| Item | Before | After | Where |
|---|---|---|---|
| Plate inner face | Open hollow with ribs, keep-blocks and bosses | Flat solid wall | `build_plate()` in `cad/verticalbuddy/src/build_model.py` |
| Card pocket | Open to the inner face | Closed by a flat cover | `cover_box()`, `build_cover()` |
| Wire groove | Open, with retaining lips | 3.5 mm deep, closed by the cover from y = 119 forward; open at the front where the bundle leaves | `build_plate()` |
| New part | none | `Plate_Cover`: 1.0 mm, flush with the wall, 0.2 mm clearance per side in its seat | `build_cover()`, plate 4 in `cad/verticalbuddy/src/make3mf.py` |

The card installs from the inside as before (design 09 pose search still passes), then the cover is pressed in. The cover is 0.2 mm in front of the card PCB, so the tag reads through 1.0 mm of PLA plus the gap. The read range through the cover was not measured.

## 4. Checks run (CAD only)

Cover against plate, card, caps and base: no overlap, with the barbs in their notches. Pulling the cover out by 0.1 mm makes the barbs bite the lip. NFC bundle (0.9 mm tube) clear of the cover. Pressing the cover in from 30 mm out along x: no contact on the way. Install test, display install test, harness check and the pre-built harness check all pass.

## 5. Snap retention

Four in-plane snap arms hold the cover. The cover prints lying flat, so the arms lie in the print plane and are not loaded across layers. Each of the two long edges has two arms, running from the middle to each end, 1.2 mm wide with a 0.8 mm slot behind them and a 0.5 mm barb at the free end. The seat wall has a 0.4 mm lip and a notch behind it for each barb (`LIP`, `BARB_H`, `ARM_W`, `SLOT_W` in `cad/verticalbuddy/src/build_model.py`). The arms bend 0.3 mm to pass the lip, which the CAD check puts at about 0.06 percent strain at the arm root. Each barb engages the lip by 0.3 mm. To remove the cover, lift a corner with a fingernail. Snap force and the 0.4 mm lip printing cleanly are not known; print a spare cover.

## 6. Not checked

Printing, slicing, snap force, whether the 0.4 mm lip prints cleanly, and whether the card reads through the cover.

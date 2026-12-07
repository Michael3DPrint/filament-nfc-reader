# 05 Pre-soldered harness and the PN532 pocket

Status: built in the model, checked in CAD, not yet printed. The owner's requirement: the card, the HX711 and all wires are soldered together before installation and then dropped in as one unit, with no soldering after the parts are in the case.

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

## 1. What the current model gets wrong for this

Read from `lib.scad` and the full-assembly check, not from a printed part.

| Feature today | Why a finished harness cannot go in |
|---|---|
| Closed 2.6 mm cable bores with a 1.8 mm top slit | A bundle must be threaded end first, so a soldered card on one end and a connector or board on the other cannot pass |
| Pocket is an open slot with one small rear notch | Nothing seats the card, and the wires have no defined way out |
| Cables cross the arm plate through a hole | Only fits a bare wire end. A soldered connector or lug does not fit (not measured) |
| HX711 sits in a tray with a notch at one side | Wires from the cell and to the arm must be laid in after the board is placed |

## 2. Proposed approach

The whole harness is built on the bench, then laid in from above. Every channel is open at the top, and a printed part closes it afterward.

1. **Lay-in troughs.** Replace the closed bores in Arm_Floor with U-shaped troughs, open at the top, 3.0 mm wide and 3.8 mm deep for a 1.8 mm bundle. Where a bore exists today for a turn, cut a 45 degree trough instead. Small snap tabs, 0.4 mm, hold the bundle in while the platform is lowered.
2. **Card pocket with a seat.** Floor ledge at the card's lower edge, a back stop, and two crush ribs on the side walls so the card is held without play. A wire slot cut from the card's wire edge to the pocket exit, deep enough for the soldered pads and the wire jackets. The card drops in with its wires attached and the lid closes over it.
3. **Order of assembly.** Solder the card and cables on the bench. Drop the card into the platform pocket and close the lid. Lay the HX711, its wires and the cell wires into the arm troughs. Lower the platform. The platform and lids close every trough.
4. **Cable end at the body.** The far end must pass the arm plate hole. Width of that hole depends on the connector (see section 4).

## 3. What the model will check once built

- Harness laid in from above with no part moved: the wire centerline path must clear all parts using the existing `check_full.py` method.
- A new insertion sweep for the card with 4 wires attached, from above, into each pocket.
- Printed-part fit is not checked by any of this.

## 4. Open items for the owner

| Question | Why it matters |
|---|---|
| What is on the ESP32 end of each cable: bare tinned wires, Dupont, JST or something else? | Sets the arm plate hole size, or removes it if the end is bare |
| Which edge of the PN532 carries the solder pads, and which way do the wires leave? | Places the wire slot and the back stop |
| Thickest point of the card with its soldered wires and header | Sets the pocket width. The vendor lists the bare board at 4 mm. The model uses 5.6 mm, which is an assumption |
| Wire type and gauge for each cable | The model assumes a 1.8 mm bundle of four 28 AWG silicone wires |
| Do the cell wires stay on the cell's own pigtail, soldered to the HX711, or are they cut? | Sets the load-cell wire route, which the CAD does not define yet |

## 5. Owner answers (2026-11-28) and what was built

Answers: bare tinned wire ends at the ESP32 side, wire exit chosen by the model, card up to 6 mm at the thickest point but not 6 mm everywhere, wires are loose strands twisted into a bundle, load cell wires probably stay on the cell pigtail.

| Change | Where |
|---|---|
| Card seat: PCB edges sit in a 1.9 mm slot between the inner skin and a front rib. A 1.2 mm bottom lip holds the lower edge. The pocket stays 7.5 mm deep so the header block (6.0 mm) and the components (4.0 mm) have room. Ribs overlap a 1.2 mm margin of the PCB edge, assumed free of parts | `pocket_ribs` in `lib.scad` |
| Wires leave at the rear of the card, at its lower corner, through a 3.8 mm slot that is open at the top | `cradle_platform` in `lib.scad` |
| Snap clip block entry is open upward with a 2.0 mm mouth, so a 1.8 mm bundle snaps in | `cradle_platform` in `lib.scad` |
| Bridge lips moved to 1.55 mm from the center line so both bundles snap in from above (0.3 mm squeeze). Before, they slid in under a closed lip | `Arm_Floor` lips |
| Junction bore and the wide shared bore have no roof. The cross channel wall is notched above each floor groove | `Arm_Floor` |
| The floor groove for the left and right positions jogs 3.2 mm around the overload stop boss. Before, it ran under the boss as a closed tunnel | `groove_path` |
| Cradle rests tripled in width, 6 to 18 mm, outer edge unchanged | `cradle_w` |
| Cable model: the two bundles no longer share a centerline. They are separated in y under the arm plate and in the free span, and stacked side by side in the shared bore for the right position | `assembly_model.py` |

Checks run: `check_full.py` (parts and wires in place, now also wire against wire), `check_dropin.py` (each wire and board lowered rigidly from 60 mm above onto the bare arm floor or the platform), and `check_assembly.py` (assembly order). All three pass in the three positions. Lay-in passes at the squeeze limit of 0.3 mm on the lips.

Not covered by the checks: the climb up the back of the body (bundles are pressed sideways into the two C-clips), the arm plate hole (bare ends are threaded through it), the load cell wires (route not defined by the CAD), and any printed fit.

## 6. Print smoothness of the spool rests

Cause, from the geometry: the rests are an R100.5 arc, 69.2 mm long, printed face up. Near the lowest point the surface is almost flat, so a 0.2 mm layer step spans about 6 mm and shows as wide terraces. At the ends the slope is about 20 degrees and a step spans about 0.55 mm. The mesh itself is fine (facet error about 0.05 mm). Change: the platform object in the full 3MF carries a 0.12 mm layer height and ironing of top surfaces. The setting names follow Bambu Studio's process keys and were not checked in the slicer. If the terraces still show, the next step is a gentler arc with a flat seat, or a separate rest part printed on its side.

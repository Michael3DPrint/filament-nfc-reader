# Design 13: all wiring built in advance, then laid in

Status: checked on the CAD with `cad/verticalbuddy/src/check_prebuilt.py`; nothing built, laid or powered. Question from the owner: can all the wiring be done in advance and then laid in?

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

## 1. Answer

Yes on the CAD, with limits listed in section 4. Every joint (card pads, SHT31 splice and pads, HX711 pads, cell pigtail, the two MX1.25 pigtails) is made on the bench in Part A, tested in A8, and nothing is soldered after a part is installed. The assembly then only drops, presses and plugs.

## 2. What is built in advance (Part A)

| Assembly | Ends | Source |
|---|---|---|
| PN532 bundle | card pads; MX1.25 pigtail for P4; SHT31 splice; HX711 power tap on P4 pins 1 and 2 | `verticalbuddy-assembly.md` A4 to A7 |
| SHT31 spur | splice on the PN532 bundle; SHT31 pads | A6 |
| HX711 bundle | HX711 pads; MX1.25 pigtail for the second socket | A7 |
| Cell pigtail | cell kit wire, soldered to the HX711 E+, E-, A-, A+ pads | A7 |

## 3. What was checked (`cad/verticalbuddy/src/check_prebuilt.py`, computed on the generator body, wire as a 1.8 mm tube)

| Check | Result |
|---|---|
| Length budget: bench cut against the computed route plus 45 mm slack | PN532 bundle needs 246 mm of 300; HX711 bundle 181 mm of 280; SHT31 spur 96 mm of 120. The cell pigtail route is 28 mm against its 53 to 91 mm. |
| Later parts dropped onto laid wire, swept down in 2 mm steps (not only the final pose) | Both caps, the sensing plate, both spacer rings and the load cell touch none of the four base wire runs or the two display runs. For the load cell, the first 12 mm of its own pigtail was excluded because it moves with the cell. |
| Display run (socket, 10 mm up, divider notch, pillar rear, base mouth) | Clear of the pegs, the seated PCB and the faceplate in its final position, and the faceplate lowers on along the screen normal without touching either run. |
| Plug on the socket | The standoff gap behind the PCB is 5.95 mm against an assumed 4.0 mm plug; plug boxes on both sockets touch neither the body nor the pegs. |

The existing install test (design 09 section 31) separately checked the final wire clearance and the drop-in from above for the base lanes.

## 4. Not checked

- Wire is modeled as a rigid tube. Flexing, kinking and the order in which a real tangle can be handled were not modeled: the card goes into the plate pocket with the whole harness attached, and the display board is dropped onto the pegs with both cables already through the notch.
- The plug housing size is a generic MX1.25 4-pin value, not measured on the board. The Expand socket identity is still open (VB-06).
- The three gaps listed here at first (unretained NFC drop, cell pigtail slack, 2.3 mm bend) were closed in design 14.

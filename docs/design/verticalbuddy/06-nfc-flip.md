# PN532 card flipped to the body side, still a pure drop-in (design 06)

## Decision
The card's wire edge faces the body (front, toward -y) instead of the rear. The cable no longer travels around the rear of the platform and the arm floor. It leaves the card at the front, goes through an open slot in the pocket's front wall, and drops through an open-top, open-bottom slot in the plate into the floor channel at y = 118. The estimated route is about 185 to 205 mm in the model, down from about 284 to 292 mm.

## What changed in the CAD
- The pocket's wire slot moved from the rear to the front wall, open at the top.
- The rib that holds the card's edge moved to the rear wall, which is now solid.
- The rear snap clip block and its cuts were removed.
- A slot through the plate (y 116 to 123, same width as the pocket slot) lets the bundle drop to the floor channel. It is open top and bottom, so no wire is threaded through a closed hole.
- The header block in the card model sits at the front-bottom corner.

## Pure drop-in, as checked
- `check_dropin.py`: the platform lowers over the bundle already laid in the floor channel, and the card with its wires lowers into the pocket. Both pass in all three positions.
- `check_full.py`: no unintended part contact and no wire inside a wall, in all three positions. Wire-to-wire closest centerline distance is 1.62 mm.
- `check_assembly.py`: no FAIL lines in the assembly order checks.

## Not checked
- Nothing is printed. The 1.8 mm bundle width is an assumption, since loose strands may be thicker.
- The load cell wire route is approximate, because the CAD does not define it.
- The rib still assumes the card's edge margin has no components.
- Route lengths are model estimates, not measured wire.

## Cell_Pad
The pad stays a separate flat print and is glued into its recess on the platform underside before assembly. A boss printed on the platform was rejected, because it lifts the flat underside off the bed and needs supports. Only the recess face is glued, never the face against the cell.

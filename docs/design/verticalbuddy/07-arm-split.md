# Arm_Floor split into three flat prints (design 07)

## Decision
Arm_Floor is printed as three parts that screw together, so none of them needs supports under a large area. The assembled arm is the same shape as before, so the arm fits the case and the cell exactly as it did. Two things changed with it: the bridge bars end 0.35 mm short of the cross channel wall, and the Hook carries two ears.

| Part | What it is | Print orientation |
|---|---|---|
| Arm_Base | Floor with the cell seat, channels, grooves, tray and overload stop boss | Floor down, as modeled |
| Arm_Hook | Bridge slab, bars and the two legs, up to the pillar top (z 56.81), plus an arm and ear on each side | Slab side down |
| Arm_Plate | The 5 mm top plate that rests on the pillar | Flat, counterbores up |

## Fasteners (M3 x 6 screws and M3 heat-set inserts, no glue)
- Hook to Base: one screw per ear at x = ±55.5, y = 116, pushed up from under the Base floor. The head sits in a 2 mm well, the shank passes through 3 mm of floor and reaches 3 mm into an insert in the ear. The ears lie on the floor beyond the cable channels, which run from x = -45 to +42 at y = 118 and so block any joint closer to the slab.
- Plate to Hook: one screw per leg from the top of the Plate (x = ±25, y = 72.8) into an insert in the leg top. Same 2 mm head well and 3 mm of plate wall. The pillar top also locates the Plate, so two screws only have to hold it down.
- Total: 4 screws and 4 inserts. Fewer is possible but is not what was checked: with one ear screw the Hook could pivot, and with no plate screws the Plate is held only by the pillar.

## Assembly order
Screw the Hook onto the Base (from below), screw the Plate onto the Hook (from above), then continue with the existing steps. The assembled arm then slides onto the pillar as before.

## Checked
- Overhang area in print orientation, from the STL faces: single piece about 4,300 mm2; Base 417, Hook 88, Plate 172 mm2. What remains is the 1 mm desk-foot recesses, the cable clips and the retention lips that the single piece already had.
- `check_split.py`: Hook lowers onto Base and Plate onto Hook with no contact, no overlap among the three printed parts, and every screw clears its hole. All three positions pass.
- `check_full.py`, `check_dropin.py` and `check_assembly.py` still pass with the assembled arm.

## Not checked
- Nothing is printed. The 4.0 mm insert holes and 3.4 mm clearance holes are generic values, so test one insert first.
- The joints carry little load. Strength was reasoned, not tested.
- The Hook ears were only checked against the case body model, not against a printed case.
- Print-bed fit of plate 4 (Base, Hook and Plate together) is from the model, not the slicer.

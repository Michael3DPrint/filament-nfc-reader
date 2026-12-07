# Design 12: faceplate flush with the glass, on drop-on pegs

Status: modeled and computed on the CAD; nothing printed. Reverses the part of design 09 section 9 that replaced the faceplate with a small top cap. That replacement was proposed, and the owner did not approve it. The owner asked for a flush faceplate (flush with the display glass, on a second request), with the display dropped onto printed pegs and no heat-set inserts or screws on the screen face.

Update 2026-12-06: the owner reported that VerticalBuddy has been printed, assembled and tested and that it works. No measurements or fit results were reported, so the numbers and "not printed" statements below are the design record, not test results.

## 1. What changed

| Before (designs 09 and 10) | Now |
|---|---|
| Small `Top_Cap` closes the open top only; the screen glass is bare | `Faceplate` covers the whole front, with a window for the glass, and also closes the open top |
| The PCB is held by heat-staking each peg tip | The PCB drops onto the four pegs and four printed clamp posts on the faceplate hold it; no staking, no screws, no inserts on the screen face |
| Mic port on the cap | Mic port in the faceplate, same position as the owner's faceplate |

## 2. Geometry (source: `cad/verticalbuddy/src/build_display.py`, `faceplate_local()`; case data from `cad/verticalbuddy/src/ref/build_case.py`)

- The panel is 1.0 mm thick and sits inside the open pocket, back at w = -1.2 and face at w = -0.2, level with the glass front (`LENS_W`). Both are 0.2 mm below the pocket rim; a face level with the rim would need a deeper module, which changes the body, so the body is unchanged and a printed body stays valid.
- The panel is 113.0 mm wide in a pocket that is clear for 113.8 mm (probed on the generator body), 0.4 mm per side. The lens reaches the pocket's lower wall, so the window opens through the panel's bottom edge and the body wall is the bottom bezel. The panel is a U-shape: side strips and a top strip.
- A first version had the panel on the rim, 1.0 mm proud of it (the lens 1.2 mm behind the face). It was replaced by this one on the owner's request.
- Window: 94.97 x 61.28 mm (lens outline 94.57 x 60.88 plus 0.2 mm per side). The lens is assumed centered on the PCB. Not measured.
- Four clamp posts, 5.0 mm outer diameter, sit over the peg holes. Each has a 3.4 mm blind hole for the 1.6 mm peg tip, and ends 0.1 mm in front of the PCB. The posts press nothing; they stop the PCB from lifting off the pegs.
- Snap: two fingers with barbs into the existing pocket grooves. The fingers stand on the panel back (w = -1.2) so nothing hangs in the air when the part prints face down. A first version copied the owner's fingers, which hang 0.8 mm above the panel, and Bambu Studio refused to slice it (floating cantilevers). Removal: the bottom of the window is open, so a fingernail or thin tool lifts the panel from there (not tried on a part).
- The panel is lifted 0.2 mm off the slab top, as the old cap was.

## 3. Install

Seat the PCB on the standoffs and pegs, then lower the faceplate along the screen normal until the barbs click into the grooves. Remove it with a fingernail or coin in the pry notch.

## 4. Checked (computed on the CAD, `cad/verticalbuddy/src/install_test_display.py`)

- Faceplate against the body with grooves and pegs: contact of 0.36 mm3 (barbs only).
- Faceplate against the seated PCB and the glass: zero overlap.
- Lowered along the screen normal onto the seated PCB: interference on the way down is the barbs only.
- Prints as one watertight piece, 119.8 x 74.5 x 15.4 mm, front face down. A layer-by-layer test on the CAD (each layer against the one below, 0.45 mm tolerance) finds no unsupported area. Bambu Studio's own slicer was not run, because it cannot be downloaded in this environment.

## 5. Not checked

- Printed fit of the posts on the real peg spacing, and the PCB hole diameter (3.2 mm assumed).
- The snap fingers bend across the layer lines at their base (a vertical plate fixed to the panel), which is the weak direction for FDM; expect them to crack after a few cycles. Barb snap strength and the groove depth on the printed body (the owner mesh has no grooves; open item VB-02).
- Window alignment with the real lens, and the mic sound path.
- The panel flatness and any warp over 120 mm. Side strips are 9 mm wide, 1.0 mm thick.
- The real module bezel around the lens: the CAD models only the lens, so a bezel wider than the lens could touch the panel back.

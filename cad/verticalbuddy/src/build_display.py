"""Screen pegs (added to the owner body) and the flush Faceplate. Geometry from the repo's build_case.py via display_ref.py."""
import numpy as np, trimesh
from manifold3d import Manifold
import display_ref as R
C = R.C
PEG_D, PEG_TIP = 2.8, 1.6          # peg diameter (M3 clearance hole, 2.8 leaves 0.2 to 0.4 mm play); tip stands 1.6 mm proud of the PCB front for heat staking
W_TOP = -C.DS + C.SO_LEN           # standoff top plane = PCB back plane, local w
def to_tri(m):
    mm = m.to_mesh(); return trimesh.Trimesh(np.array(mm.vert_properties, dtype=float)[:, :3], np.array(mm.tri_verts), process=False)
def pegs_world():
    """Fill the 2.5 mm pilot holes and add four pegs, in world coordinates."""
    out = None
    for (u, v) in R.HOLES:
        fill = C.loc_cyl(u, v, W_TOP-7.0-0.2, W_TOP+0.01, 3.0, 32)   # fills the 2.5 mm pilot hole, 0.25 mm of overlap all round so it fuses
        peg = C.loc_cyl(u, v, W_TOP-0.5, W_TOP + C.PCB_T + PEG_TIP, PEG_D, 40)
        m = R.W(fill + peg); out = m if out is None else out + m
    return out
FPT = 1.0                          # panel thickness; the face is level with the glass front (w = LENS_W, 0.2 mm below the rim), body unchanged
PANEL_W, PANEL_V0 = 113.0, 6.4   # inset panel width and bottom edge (pocket clear width 113.8, 0.4 mm each side)
POST_OD, POST_ID, POST_GAP = 5.0, 3.4, 0.1   # clamp posts over the PCB hole annulus, hole for the peg tip, gap to the PCB front
def faceplate_local():
    """Flush faceplate in local (u, v, w): panel over the whole front, window for the lens, four clamp posts that hold the PCB on the pegs, top flange, two snap fingers."""
    HW, W, HS, FP_T, FPH = C.HW, C.W, C.HS, C.FP_T, C.FPH
    # inset panel: back at w = -1.2, face at w = LENS_W (flush with the glass front), inside the open pocket (clear width 113.8 mm, checked by probing the body)
    fp = Manifold.cube([PANEL_W, HS - PANEL_V0, FPT]).translate([-PANEL_W/2, PANEL_V0, C.LENS_W - FPT])
    fp = fp + Manifold.cube([W, FP_T, C.DS + C.DIV_T - 0.02 + C.LENS_W]).translate([-W/2, HS, -(C.DS + C.DIV_T) + 0.02])   # top flange closing the open top, face level with the panel
    LW, LH = 94.57 + 0.4, 60.88 + 0.4                                              # window: lens outline plus 0.2 mm per side (lens assumed centered on the PCB, not verified)
    fp = fp - Manifold.cube([LW, LH, FPT + 2]).translate([-LW/2, C.V0 - LH/2, C.LENS_W - FPT - 1])
    pcb_front = D_W_TOP + C.PCB_T
    for (u, v) in R.HOLES:                                                          # clamp post around each peg tip
        post = Manifold.cylinder(-(pcb_front + POST_GAP) + C.LENS_W - FPT + 0.01, POST_OD/2, POST_OD/2, 40).translate([u, v, pcb_front + POST_GAP])
        fp = fp + post
        fp = fp - Manifold.cylinder(PEG_TIP + POST_GAP + 0.6, POST_ID/2, POST_ID/2, 32).translate([u, v, pcb_front + POST_GAP - 0.01])
    for sg in (-1, 1):
        xo = sg*(HW-0.15); xi = sg*(HW-0.15-1.2)
        fp = fp + Manifold.cube([1.2, HS+0.01-C.FS_V[0], (C.LENS_W-FPT+0.01)-C.FS_W[0]]).translate([min(xo, xi), C.FS_V[0], C.FS_W[0]])   # finger stands on the panel back (w = -1.2), so nothing hangs in the air when printed face down
        bp = [(xo-sg*0.1, -12.0), (xo+sg*0.5, -11.2), (xo-sg*0.1, -10.7)]
        if sg < 0: bp = bp[::-1]
        from manifold3d import CrossSection
        fin = CrossSection([np.array(bp, dtype=float)]).extrude(HS+0.01-C.FS_V[0]).transform(np.array([[1,0,0,0],[0,0,1,C.FS_V[0]],[0,1,0,0]], dtype=float))
        fp = fp + fin
    fp = fp - Manifold.cylinder(FPT + 2, 0.7, 0.7, 24).translate([-50.0, C.V0 + 16.3, C.LENS_W - FPT - 1])    # mic port (outside the lens)
    return fp.translate([0, 0.2, 0])      # lifted 0.2 mm off the slab top
D_W_TOP = W_TOP
def faceplate_world(): return R.W(faceplate_local().transform(C.L2W()))
def faceplate_print():
    # front face (w = FPT) on the bed, posts and fingers up: (u, v, w) -> (x, y, z) = (u, -v, FPT - w)
    m = faceplate_local().transform(np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,FPT]], dtype=float))
    b = m.bounding_box(); return m.translate([0, -b[1], -b[2]])
if __name__ == '__main__':
    t = to_tri(faceplate_print()); print('Faceplate print', np.round(t.extents, 1).tolist(), 'vol', round(t.volume/1000, 2), 'watertight', t.is_watertight, 'pieces', len(t.split(only_watertight=False)))
    p = to_tri(pegs_world()); print('pegs', p.is_watertight, round(p.volume, 1))

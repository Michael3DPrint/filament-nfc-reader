"""Display module reference data and owner-body geometry, taken from the repo's build_case.py (not from the printed part).
World frame of VerticalBuddy = build_case frame shifted by -32 mm in y (the owner mesh Case_Body_assembled.stl starts at y = 0)."""
import sys, os, numpy as np, trimesh
os.environ.setdefault('CASE_OUT_DIR','/tmp/case_gen')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref'))   # build_case.py copied from the repo's hardware/case/scripts
import build_case as C
from manifold3d import Manifold
YSHIFT=-32.0
def W(m): return m.translate([0,YSHIFT,0])
body=W(C.body); cover=W(C.cover); faceplate=W(C.fp_world)
def local_to_world(u,v,w):
    p=np.array([u,v,w],float); M=C.L2W(); return M[:,:3]@p+M[:,3]+np.array([0,YSHIFT,0])
HOLES=[(su*C.HOLE_U, C.V0+sv*C.HOLE_V) for su in (-1,1) for sv in (-1,1)]     # local u,v

"""Geometry helpers and constants the VerticalBuddy generator and checks share (split out of the arm-era chassis script when the repository dropped its archive)."""
import sys, os, numpy as np, trimesh, shapely.geometry as sg
from manifold3d import Manifold, Mesh
import trimesh.creation as tc

def to_man(m):
    return Manifold(Mesh(vert_properties=np.asarray(m.vertices, dtype=np.float32), tri_verts=np.asarray(m.faces, dtype=np.uint32)))
def to_tri(m):
    mm = m.to_mesh(); return trimesh.Trimesh(np.array(mm.vert_properties, dtype=float)[:, :3], np.array(mm.tri_verts), process=False)
def mbox(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def xcyl(R, x0, x1, yc, zc, n=256): return Manifold.cylinder(x1-x0, R, R, n).rotate([0, 90, 0]).translate([x0, yc, zc])
def prism_yz(poly, x0, x1):
    """Polygon given as (y, z) points, extruded along x from x0 to x1."""
    m = tc.extrude_polygon(sg.Polygon(poly), x1-x0)                  # local (u=y, v=z, w=extrusion)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return to_man(m)
def prism_xz(poly, y0, y1):
    """Polygon given as (x, z) points, extruded along y from y0 to y1."""
    m = tc.extrude_polygon(sg.Polygon(poly), y1-y0)                  # local (u=x, v=z, w=extrusion)
    m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return to_man(m)
def xcylz(d, x0, x1, y, z, n=48): return Manifold.cylinder(x1-x0, d/2, d/2, n).rotate([0, 90, 0]).translate([x0, y, z])

# ---------------- parameters ----------------
ZC, YC = 138.2, 155.0            # spool center height and depth
R_SLOT = 101.5                   # saddle radius (1.5 mm over the 100 mm flange radius)
S = 36.5                         # inner half width between the side plates
T = 9.0                          # side plate thickness (was 4.0)
Y0, Y1, HT = 56.0, 215.0, 78.0   # block front, rear and top height
YF = 119.0                       # end of the front block
YR0 = 191.0                      # start of the rear block
FLOOR = 5.0
SKIN = 4.0                       # arc skin and walls of the hollow flank
PY0 = Y0 + 17.0                  # plate front end
CELL_Y = -27.5                   # cell moved back (section 19)
# NFC reader: tag center at radius 85 mm from the spool center, spool turned so the tag is at the bottom
TAG_R = 85.0
NZ = ZC - TAG_R                  # 53.2, card center height
NW, NH, NT = 42.7, 40.4, 6.0     # card along y, along z, total thickness at the header (from case notes, bare board)
NPLAY = 0.4
NPOCK_D = 7.5                    # pocket depth from the plate inner face, leaving a 1.5 mm skin on the outside
INS_D, INS_L = 4.2, 7.0          # heat-set insert hole diameter and depth for an M3 x 5.7 insert (assumed)
BOSS = [(82.0, 48.0), (108.0, 30.0), (198.0, 28.0), (207.0, 36.0)]   # (y, z) of the four insert axes per wall
SCREW_D, CB_D, CB_DEPTH = 3.4, 6.4, 2.6

def saddle(r=R_SLOT): return xcyl(r, -S-T-1, S+T+1, YC, ZC)
def arc_z(y, r): return ZC - np.sqrt(np.maximum(r*r - (y-YC)**2, 0.0))

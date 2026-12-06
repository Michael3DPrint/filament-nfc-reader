#!/usr/bin/env python3
"""Checks for build_model: overlaps, spool clearance, overhangs in print orientation, wire clearance and lay-in from above, bend radii and lengths."""
import numpy as np, trimesh, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
import build_model as B, assembly_model as A
from build_vb4 import mbox, xcyl, to_tri, to_man
P, paths = B.build_all()
S, T = B.S, B.T
parts, _, _ = A.load('center')
cell = parts['Load cell'].copy(); cell.apply_translation([0, B.CELL_Y, 0])
hxm = trimesh.creation.box(bounds=[[B.HX_BOARD[0], B.HX_BOARD[2], 5.0], [B.HX_BOARD[1], B.HX_BOARD[3], 8.0]])
card = mbox(S+1.2, S+2.8, B.YC-B.NW/2, B.YC+B.NW/2, B.NZ-B.NH/2, B.NZ+B.NH/2) + mbox(S+2.8, S+5.2, B.YC-B.NW/2+2.2, B.YC+B.NW/2-2.2, B.NZ-B.NH/2+2.2, B.NZ+B.NH/2-2.2) \
       + mbox(S+2.8, S+7.2, B.YC-B.NW/2+1.5, B.YC-B.NW/2+12.0, B.NZ-B.NH/2+1.5, B.NZ-B.NH/2+12.5)
spool = xcyl(100.0, -35.0, 35.0, B.YC, B.ZC)
sens = mbox(-35.5, 35.5, 120.0, 190.0, 26.2, 100.0) - xcyl(100.0, -40, 40, B.YC, B.ZC)
from manifold3d import Manifold
shb = (mbox(B.SHT_B0[0], B.SHT_B0[0]+B.SHT_BD[0], B.SHT_B0[1], B.SHT_B0[1]+B.SHT_BD[1], B.SHT_SEAT, B.SHT_SEAT+1.6) - Manifold.cylinder(3.0, B.SHT_HOLE_D/2, B.SHT_HOLE_D/2, 40).translate([B.SHT_HOLE[0], B.SHT_HOLE[1], B.SHT_SEAT-0.5])) + mbox(17.0, 22.0, 202.5, 207.5, B.SHT_SEAT+1.6, B.SHT_SEAT+2.8)
refs = {'SHT31 board': shb, 'cell': to_man(cell), 'HX711': to_man(hxm), 'PN532 card': card, 'spool': spool, 'sensing plate': sens}
print('--- overlap volumes (mm3) between printed parts and with reference parts; only nonzero shown ---')
names = list(P)
for i, a in enumerate(names):
    for b in names[i+1:]:
        v = (P[a] ^ P[b]).volume()
        if abs(v) > 1e-3: print(f'  {a} x {b}: {v:.2f}')
    for rn, rm in refs.items():
        v = (P[a] ^ rm).volume()
        if abs(v) > 1e-3: print(f'  {a} x {rn}: {v:.2f}')
print('  (end of nonzero overlaps)')
caps = to_tri(P['Cap_Front']); pts = caps.vertices[caps.vertices[:,2] > 30]
print('closest cap/base point to the spool axis:', min(np.sqrt((to_tri(P[k]).vertices[:,1]-B.YC)**2+(to_tri(P[k]).vertices[:,2]-B.ZC)**2).min() for k in ('Cap_Front','Cap_Rear','Base')).round(2), 'mm (spool radius 100)')

print('--- overhangs in print orientation (faces flatter than about 38 deg from horizontal, above the bed) ---')
def overhang(t, name):
    n = t.face_normals; c = t.triangles_center; a = t.area_faces
    bad = (n[:,2] < -0.78) & (c[:,2] > 0.2); idx = np.nonzero(bad)[0]
    print(f'{name}: {a[bad].sum():7.1f} mm2 of {a.sum():8.1f}')
    if not len(idx): return
    adj = t.face_adjacency; m = bad[adj[:,0]] & bad[adj[:,1]]
    g = sp.coo_matrix((np.ones(m.sum()), (adj[m,0], adj[m,1])), shape=(len(n), len(n))); k, lab = connected_components(g, directed=False)
    rows = []
    for L in np.unique(lab[idx]):
        f = np.nonzero((lab == L) & bad)[0]; ar = a[f].sum()
        if ar < 15: continue
        v = t.vertices[t.faces[f].ravel()]; rows.append((ar, v.min(0).round(0), v.max(0).round(0)))
    for ar, lo, hi in sorted(rows, key=lambda r: -r[0])[:6]: print(f'   {ar:7.1f} mm2  x {lo[0]:.0f}..{hi[0]:.0f}  y {lo[1]:.0f}..{hi[1]:.0f}  z {lo[2]:.0f}..{hi[2]:.0f}')
overhang(to_tri(P['Base']), 'Base (floor on bed)')
for k in ('Cap_Front', 'Cap_Rear'):
    t = to_tri(P[k]); M = np.eye(4); M[:3,:3] = [[0,1,0],[0,0,1],[1,0,0]]; M[2,3] = S - B.CG; t.apply_transform(M); overhang(t, f'{k} (on its side, x axis up)')
for side in ('R', 'L'):
    t = to_tri(P['Side_Plate_'+side]); c = S+T; M = np.eye(4)
    M[:3,:3] = [[0,0,1],[0,1,0],[-1,0,0]] if side == 'R' else [[0,0,-1],[0,1,0],[1,0,0]]; M[2,3] = c
    t.apply_transform(M); overhang(t, f'Side plate {side} (outer face down)')

print('--- wire runs: 28 AWG silicone bundle, 1.8 mm (assumed) ---')
def smooth(pts, per=6):
    pts = np.asarray(pts, float); i0 = int(np.argmax(np.abs(pts[:, 2] - 6.0) < 1e-9)) if (np.abs(pts[:, 2] - 6.0) < 1e-9).any() else len(pts)
    free = A.resample(A.catmull(pts[:i0+1], per), 1.0) if i0 > 0 else pts[:0]          # spline only for the free part; the lane part keeps its 45 degree polyline
    lanep = A.resample(pts[i0:], 1.0) if i0 < len(pts) else pts[:0]
    return np.vstack([free, lanep]) if len(free) else lanep
lane = {k: np.c_[v, np.full(len(v), 6.0)] for k, v in paths.items()}
W = {}
W['NFC'] = np.vstack([[(38.7,134.5,36.0),(38.7,117.0,36.0),(35.5,114.5,35.5),(33.5,111.6,34.5),(31.2,110.4,31.0),(31.0,110.4,22.0),(30.0,110.0,17.5),(27.8,109.2,13.0),(26.0,108.2,9.8),(24.8,106.8,7.6),(24.0,100.0,6.0)], lane['NFC'][lane['NFC'][:,1] < 99.5]])   # design 14: down the post face channel, then into the lane at y = 100 heading -y
W['HX'] = np.vstack([[(-25.0,77.5,8.3),(-25.0,74.8,6.8)], lane['HX']])
W['SHT'] = np.vstack([lane['SHT'], [(25.4, 198.0, 7.0), (26.3, 200.0, 8.0), (26.3, 203.5, 8.8)]])
W['CELL'] = np.vstack([[(0.0,90.0,17.0),(0.0,87.0,14.0),(-1.0,85.0,8.0)], lane['CELL'], [(-16.0,84.0,8.3)]])
solids = {k: to_tri(P[k]) for k in ('Base', 'Side_Plate_R', 'Side_Plate_L', 'Cap_Front', 'Cap_Rear')}
solids['SHT31'] = to_tri(shb); solids['cell'] = cell; solids['HX711'] = hxm; solids['card'] = to_tri(card)
ring = np.array([[np.cos(a), np.sin(a)] for a in np.linspace(0, 2*np.pi, 8, endpoint=False)])
res = {}
for k, pts in W.items():
    sm = smooth(pts)
    print(f'{k}: length along the modeled path {A.length(sm):.0f} mm, tightest bend radius {A.min_bend_radius(sm, 3.0)[0]:.1f} mm')
    d = np.gradient(sm, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    # final-position clearance: centerline and a 0.9 mm ring in the plane normal to the path
    bad = {}
    for p, t in zip(sm, d):
        u = np.cross(t, [0, 0, 1.0]); 
        if np.linalg.norm(u) < 1e-6: u = np.array([1.0, 0, 0])
        u /= np.linalg.norm(u); v = np.cross(t, u)
        q = p + 0.9*(ring[:, :1]*u + ring[:, 1:]*v)
        q = np.vstack([p, q])
        for nm, m in solids.items():
            if nm in ('Cap_Front', 'Cap_Rear'): continue
            if nm in ('cell', 'HX711', 'card', 'SHT31') and (np.linalg.norm(p - sm[0]) < 4.0 or np.linalg.norm(p - sm[-1]) < 4.0): continue     # the wire ends touch the device on purpose
            c = m.contains(q).sum()
            if c: bad[nm] = bad.get(nm, 0) + int(c)
    print('   points of the 0.9 mm tube inside a solid in the final position (0 = clear):', bad if bad else 0)
    # lay-in from above: lane-level samples (z < 10) must have no material in the column above them (caps are off)
    blocked = 0; bl_at = []
    for p in sm[sm[:, 2] < 10.0]:
        col = np.array([[p[0]+dx, p[1]+dy, z] for z in np.arange(p[2]+1.0, 60.0, 1.5) for dx, dy in ((0, 0), (0.7, 0), (-0.7, 0), (0, 0.7), (0, -0.7))])
        for nm in ('Base', 'Side_Plate_R', 'Side_Plate_L', 'cell'):
            n_ = int(solids[nm].contains(col).sum()); blocked += n_
            if n_: bl_at.append((nm, np.round(p, 1).tolist()))
    if bl_at: print('   blocked at', bl_at[:4])
    print('   lane-level samples blocked from above (0 = drops in from above):', blocked)
    res[k] = sm
np.save('out/wire_paths.npy', {k: v for k, v in res.items()}, allow_pickle=True)

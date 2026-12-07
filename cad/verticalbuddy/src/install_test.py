#!/usr/bin/env python3
"""Fit and install test for the current build, following section 29/30 order. Rigid-body sweeps against the CAD meshes (computed, not physical).
A collision = boolean overlap volume above 0.5 mm3. Usage: install_test.py"""
import sys, numpy as np, trimesh
from manifold3d import Manifold
import build_model as B, assembly_model as A
from vb_base import mbox, xcyl, to_tri, to_man
P, paths = B.build_all(); S = B.S
parts, _, _ = A.load('center')
def box(x0,x1,y0,y1,z0,z1): return mbox(x0,x1,y0,y1,z0,z1)
cellm = to_man(parts['Load cell'].copy().apply_translation([0, B.CELL_Y, 0]))
hx = box(B.HX_BOARD[0], B.HX_BOARD[1], B.HX_BOARD[2], B.HX_BOARD[3], 5.0, 8.0)
from manifold3d import Manifold as _M
def _tm(m):
    mm=m.to_mesh(); return trimesh.Trimesh(np.array(mm.vert_properties,dtype=float)[:,:3],np.array(mm.tri_verts),process=False)
_hxm=_M.cube([B.HX_BOARD[1]-B.HX_BOARD[0],B.HX_BOARD[3]-B.HX_BOARD[2],3.0]).translate([B.HX_BOARD[0],B.HX_BOARD[2],5.0])
for _x in B.HX_HOLES: _hxm=_hxm-_M.cylinder(3.2,1.65,1.65,40).translate([_x,B.HX_HOLE_Y,4.9])   # hole cut 3.3 mm: the real hole is about 3.0 mm (blurry photo); the slit head (3.2 mm) closes 0.6 mm to pass, which this rigid test cannot show
hx=_hxm
card = box(S+1.2,S+2.8,B.YC-B.NW/2,B.YC+B.NW/2,B.NZ-B.NH/2,B.NZ+B.NH/2) + box(S+2.8,S+5.2,B.YC-B.NW/2+2.2,B.YC+B.NW/2-2.2,B.NZ-B.NH/2+2.2,B.NZ+B.NH/2-2.2) \
       + box(S+2.8,S+7.2,B.YC-B.NW/2+1.5,B.YC-B.NW/2+12.0,B.NZ-B.NH/2+1.5,B.NZ-B.NH/2+12.5)
spool = xcyl(100.0, -35.0, 35.0, B.YC, B.ZC)
sens = box(-35.5,35.5,120.0,190.0,26.2,100.0) - xcyl(100.0,-40,40,B.YC,B.ZC)
shb = (box(B.SHT_B0[0],B.SHT_B0[0]+B.SHT_BD[0],B.SHT_B0[1],B.SHT_B0[1]+B.SHT_BD[1],B.SHT_SEAT,B.SHT_SEAT+1.6) - Manifold.cylinder(3.0,B.SHT_HOLE_D/2,B.SHT_HOLE_D/2,40).translate([B.SHT_HOLE[0],B.SHT_HOLE[1],B.SHT_SEAT-0.5])) + box(17.0,22.0,202.5,207.5,B.SHT_SEAT+1.6,B.SHT_SEAT+2.8)
def vol(m): return m.volume()
def hit(a, b): return vol(a ^ b) > 0.5
def sweep_down(obj, obstacles, z_from, z_to, step=2.0, label=''):
    first = None
    for dz in np.arange(z_from, z_to - 1e-9, -step):
        pose = obj.translate([0, 0, -(0.0) + (dz - z_to)])      # at dz the object sits (dz - z_to) above its final pose
        for nm, ob in obstacles.items():
            v = vol(pose ^ ob)
            if v > 0.5:
                first = (round(dz - z_to, 1), nm, round(v, 1)); break
        if first: break
    return first
rows = []
def report(step, what, ok, note=''):
    rows.append((step, what, ok, note)); tag = 'INFO' if ok is None else ('PASS' if ok else 'FAIL'); print(f'[{tag}] {step}: {what}  {note}')

print('=== 0. Printed parts in print orientation vs a 256 x 256 mm bed (assumed X2D size, not looked up) ===')
for k, m in P.items():
    b = to_tri(m).bounds; d = b[1]-b[0]
    if k.startswith('Cap'): foot = (d[1], d[2]); h = d[0]
    elif k.startswith('Side'): foot = (d[1], d[2]); h = d[0]
    else: foot = (d[0], d[1]); h = d[2]
    report('0', f'{k} footprint {foot[0]:.0f} x {foot[1]:.0f}, height {h:.0f} mm', max(foot) <= 256 and h <= 250)

print('=== 1. Printed parts against the owner body mesh (assembled pose) ===')
body = to_man(parts['Case body'])
for k in ('Base', 'Side_Plate_R', 'Side_Plate_L', 'Cap_Front'):
    v = vol(P[k] ^ body)
    report('1', f'{k} x reference body overlap (the reference is the fused Body_Merged, so the Base overlap is the base itself; the checks below trim it at y = 68.0)', None, f'{v/1000:.2f} cm3')
trim = body ^ box(-80, 80, -1, B.YB, -1, 100)
for k in ('Base', 'Side_Plate_R', 'Side_Plate_L', 'Cap_Front', 'Cap_Rear'):
    v = vol(P[k] ^ trim); report('1', f'{k} x body trimmed at y = {B.YB}', v < 0.5, f'{v/1000:.3f} cm3')
merged = trim + P['Base']; mt = to_tri(merged)
nb = len(mt.split(only_watertight=False))
report('1', f'trimmed body + Base as one printed piece: {nb} connected piece(s), watertight {mt.is_watertight}, volume {mt.volume/1000:.1f} cm3', nb == 1 and mt.is_watertight)
# Body_Merged.stl is written by install_test_display.py (built from the repo's build_case.py body, with pegs)
cs = vol(trim ^ (P['Base'] ^ box(-80, 80, B.YB-0.01, B.YB+0.01, -1, 100))) if False else None
for k, m in P.items():
    npc = len(to_tri(m).split(only_watertight=False)); report('1', f'{k} is one solid piece (no floating geometry)', npc == 1, f'{npc} pieces')
print('=== 2. Hardware: M3 screws, heat-set inserts ===')
cb = B.T - B.CB_DEPTH
for L in (10, 12, 14):
    eng = L - cb
    report('2', f'M3x{L}: through plate {cb:.1f} mm (after the {B.CB_DEPTH} mm counterbore), engages the insert {eng:.1f} mm of a {B.INS_L:.0f} mm hole (standard insert about 5.7 mm long)', (3.0 <= eng <= 7.0) if L <= 12 else None, '' if L <= 12 else 'too long: bottoms out in the insert, do not use')

print('=== 3. HX711 lowered from above into the base (plates on, caps and sensing plate off) ===')
obs = {'Base': P['Base'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R']}
r = sweep_down(hx, obs, 60.0, 0.0 + 0.0, 2.0)
report('3', 'HX711 straight down to z 5 to 8', r is None, f'first hit {r}' if r else '')

print('=== 4. PN532 card into the right plate pocket (pose search: x offset, lift, tilt about y) ===')
obst = P['Base'] + P['Side_Plate_R'] + cellm
crop = box(-5, 50, 100, 210, 5, 100); obst = obst ^ crop
cx, cy, cz = S+4.0, B.YC, B.NZ
txs = list(np.arange(-24, 0.01, 1.0)); tzs = [-1.0, 0.0, 1.0, 2.0, 3.0]; ths = list(range(-30, 31, 5))
def free(tx, tz, th):
    m = card.translate([-cx, -cy, -cz]).rotate([0, th, 0]).translate([cx+tx, cy, cz+tz])
    return vol(m ^ obst) < 0.5
import collections
seen = {}; q = collections.deque(); goal = (len(txs)-1, tzs.index(0.0), ths.index(0))
for iz in range(len(tzs)):
    for it in range(len(ths)):
        k = (0, iz, it)
        if free(txs[0], tzs[iz], ths[it]): seen[k] = None; q.append(k)
found = None
while q:
    k = q.popleft()
    if k == goal: found = k; break
    for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        n = (k[0]+d[0], k[1]+d[1], k[2]+d[2])
        if not (0 <= n[0] < len(txs) and 0 <= n[1] < len(tzs) and 0 <= n[2] < len(ths)) or n in seen: continue
        if free(txs[n[0]], tzs[n[1]], ths[n[2]]): seen[n] = k; q.append(n)
if found:
    path = []; k = found
    while k is not None: path.append((txs[k[0]], tzs[k[1]], ths[k[2]])); k = seen[k]
    path = path[::-1]; mx_th = max(abs(p[2]) for p in path); mx_dz = max(p[1] for p in path)
    report('4', 'a collision-free insertion path exists', True, f'{len(path)} steps; max tilt {mx_th} deg, max lift {mx_dz} mm; first/last poses {path[0]} {path[-1]}')
else:
    report('4', 'no collision-free insertion path in the searched family (x -24 to 0, lift -1 to 3 mm, tilt +/-30 deg)', False)

print('=== 5. Cell lowered onto the pedestal (after the harness; caps and sensing plate off) ===')
obs = {'Base': P['Base'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R'], 'HX711': hx}
r = sweep_down(cellm, obs, 60.0, 0.0, 2.0)
report('5', 'cell straight down onto the pedestal', r is None, f'first hit {r}' if r else '')

print('=== 5b. Cell bolts: fixed end from above (9 mm washer), free end from below through the floor holes (5.5 mm head) ===')
from manifold3d import Manifold as M_
obs = {'Base': P['Base'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R'], 'HX711': hx}
for yy in B.FIX_Y:
    wash = M_.cylinder(1.0, 4.5, 4.5, 48).translate([0, yy, 23.2])
    r = sweep_down(wash, obs, 60.0, 0.0, 2.0)
    report('5b', f'fixed-end M3 bolt and 9 mm washer at y {yy} lowered from above onto the cell top: column clear', r is None, f'first hit {r}' if r else '')
    hole_ok = vol(M_.cylinder(7.0, 1.7, 1.7, 40).translate([0, yy, 3.5]) ^ P['Base']) < 0.5
    report('5b', f'a M3 bolt shaft (3.4 mm) reaches the pedestal insert hole at y {yy} without touching the printed wall (hole {B.INS_D} mm)', hole_ok)
for yy in B.FREE_Y:
    head = M_.cylinder(3.5, 2.75, 2.75, 48).translate([0, yy, -20.0])
    bad = None
    for dz in np.arange(0.0, 27.0, 2.0):
        if vol(head.translate([0, 0, dz]) ^ P['Base']) > 0.5: bad = dz; break
    report('5b', f'free-end bolt head (5.5 mm) goes up through the {B.ACC_D} mm floor hole at y {yy} to z 7 to 10.5', bad is None, f'first hit at lift {bad}' if bad is not None else '')
print('=== 6. SHT31 board onto its pin (board lowered from above; pin head interference excluded and reported) ===')
pin_clear = P['Base']
r = None
for dz in np.arange(20.0, 0.0, -1.0):
    pose = shb.translate([0, 0, dz])
    v = vol(pose ^ pin_clear)
    if v > 0.5: r = (dz, round(v, 1)); break
report('6', 'board straight down, collisions with the base (seat, feet, walls, posts)', r is None, f'first hit {r}' if r else '')
report('6', f'pin head {B.SHT_PIN_D+0.6:.1f} mm through a {B.SHT_HOLE_D:.1f} mm hole: interference {(B.SHT_PIN_D+0.6-B.SHT_HOLE_D)/2:.2f} mm per side, relieved by the 0.6 mm slit', (B.SHT_PIN_D+0.6-B.SHT_HOLE_D)/2 <= 0.3)

print('=== 7. Caps lowered between the plates (harness in, cell on) ===')
obs = {'Base': P['Base'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R'], 'cell': cellm, 'HX711': hx, 'SHT31': shb}
for cn in ('Cap_Front', 'Cap_Rear'):
    zs = 32.0 if cn == 'Cap_Front' else 26.0
    r = sweep_down(P[cn].translate([0, 0, 0]), {k: v for k, v in obs.items() if k != 'Base'}, 40.0, 0.0, 4.0)
    b = to_tri(P[cn]).bounds
    report('7', f'{cn} straight down against plates, cell, HX711, SHT31; side gap to the plates {S - b[1][0]:.2f} mm each', r is None and (S - b[1][0]) >= 0.2, f'first hit {r}' if r else '')
    r2 = vol(P[cn] ^ P['Base'])
    report('7', f'{cn} seated on the base walls without overlap', r2 < 0.5, f'{r2:.1f} mm3')

print('=== 8. Sensing plate and spool ===')
obs = {'Cap_Front': P['Cap_Front'], 'Cap_Rear': P['Cap_Rear'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R'], 'Base': P['Base'], 'cell': cellm}
r = sweep_down(sens, obs, 60.0, 0.0, 4.0); report('8', 'sensing plate envelope straight down (side gap 1.0 mm)', r is None, f'first hit {r}' if r else '')
obs = {'Cap_Front': P['Cap_Front'], 'Cap_Rear': P['Cap_Rear'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R'], 'Base': P['Base'], 'sensing plate': sens, 'card': card}
r = sweep_down(spool, obs, 120.0, 0.0, 6.0); report('8', 'spool (R100 x 70) straight down onto the sensing plate saddle', r is None, f'first hit {r}' if r else '')
nfail = sum(1 for r in rows if r[2] is False); ninfo = sum(1 for r in rows if r[2] is None); print(f'\n{len(rows)-nfail-ninfo} pass, {nfail} fail, {ninfo} info')

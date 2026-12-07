#!/usr/bin/env python3
"""Pre-built harness check: every wire run is built on the bench (soldered, spliced, plugged) and then laid in. Computed on the CAD only.
1. length budget against the bench cut lengths; 2. later parts dropped onto the laid wire (swept, not only the final pose);
3. the display run (plugs, divider notch, pillar rear) against the pegs, PCB and faceplate; 4. plug housing against the socket gap."""
import numpy as np, trimesh
from manifold3d import Manifold
import build_model as B, build_display as D, display_ref as R, assembly_model as A
from build_vb4 import mbox, to_man, to_tri
C = R.C; rows = []
def report(tag, what, ok, note=''):
    rows.append(ok); print(f"[{'INFO' if ok is None else 'PASS' if ok else 'FAIL'}] {tag}: {what}  {note}")
P, _ = B.build_all(); parts, _, _ = A.load('center')
W = np.load('out/wire_paths.npy', allow_pickle=True).item()
HP = np.load('out/harness_path.npy')                        # mouth to behind the divider notch, from harness.py (z up)
# HP runs from just behind the divider notch (top) down to the base mouth
# ---- display run: socket -> up 10 mm -> notch -> pillar rear -> mouth (P4, and Expand which also travels 20 mm along the chamber)
V_TURN = C.V0 + C.PCB_W/2 + 10.0 - 0.3; W_NOTCH = -C.DS - C.DIV_T/2
def ws(u, v, w): return np.array(R.local_to_world(u, v, w))
def display_run(u):
    s = ws(u, C.V0 + C.PCB_W/2 - 4.0, D.W_TOP - 1.5); up = ws(u, V_TURN, D.W_TOP - 1.7)
    pts = [s, up]
    if u != -14.5: pts.append(ws(-14.5, V_TURN, D.W_TOP - 1.7))
    pts.append(HP[0])
    corner = A.resample(A.catmull(B.chamfer(np.array(pts), 4.5), 6), 1.0)          # 90 degree turns rounded: 4.5 mm legs, about 3.3 mm radius
    return np.vstack([corner[:-1], A.resample(HP, 1.0)])
def dens(p, step=1.0):
    out = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b-a)/step)))
        out += [a + (b-a)*k/n for k in range(1, n+1)]
    return np.array(out)
ring = np.array([[np.cos(a), np.sin(a)] for a in np.linspace(0, 2*np.pi, 8, endpoint=False)])
def tube(p, r=0.9):
    p = dens(p); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-12
    out = [p]
    for q, t in zip(p, d):
        u = np.cross(t, [0, 0, 1.0]); u = u/np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1.0, 0, 0]); v = np.cross(t, u)
        out.append(q + r*(ring[:, :1]*u + ring[:, 1:]*v))
    return np.vstack(out)
RUN = {'P4 run': display_run(-14.5), 'Expand run': display_run(-34.5)}
print('=== 1. Length budget (bench cut length against the computed route plus 45 mm plug slack) ===')
L = lambda p: A.length(p)
nfc = L(W['NFC']); p4 = L(RUN['P4 run']); ex = L(RUN['Expand run']); sht = L(W['SHT']); hx = L(W['HX']); cell_l = L(W['CELL'])
for nm, need, cut in (('PN532 bundle, card to P4', nfc + p4 + 45, 300), ('HX711 bundle, board to Expand', hx + ex + 45, 280), ('SHT31 spur', sht, 120)):
    report('1', f'{nm}: route {need:.0f} mm including slack, cut {cut} mm', need <= cut, f'margin {cut-need:.0f} mm')
PIG = 45.0   # the cell pigtail is cut to 45 mm from the cell end before it is soldered (design 11); the cell kit wire is 53 to 91 mm
report('1', f'cell pigtail cut to {PIG:.0f} mm: modeled route {cell_l:.0f} mm, slack {PIG-cell_l:.0f} mm (no stowage needed)', cell_l + 5.0 <= PIG <= cell_l + 25.0, f'{PIG-cell_l:.0f} mm slack')
# NFC bundle retention channel on the post face (design 11): how much of the drop lies between the lips
nf = dens(W['NFC'], 0.5); cx = B.CLIP_X
inside_ch = (np.abs(nf[:, 0]-cx) <= B.LANE_W/2-0.9+0.3) & (nf[:, 1] >= 111.5-B.CLIP_D+0.8+0.9-0.3) & (nf[:, 1] <= 111.5-0.9+0.3) & (nf[:, 2] >= B.CLIP_Z0) & (nf[:, 2] <= B.ZSF)
span = 0.5*int(inside_ch.sum())
report('1', f'NFC bundle drop held in the post channel (3.4 mm wide, 1.5 mm lip opening, bundle 1.8 mm): {span:.0f} mm of path inside the channel (0.3 mm tolerance on the model), channel {B.ZSF-B.CLIP_Z0:.0f} mm long', span >= 8.0, f'{span:.0f} mm')
BEND_MIN = 3.0   # assumed static-bend rule: 3x the outer diameter of one 28 AWG silicone wire (about 1.0 mm); not measured on the real wire
for nm, p in (('PN532 bundle in the base', W['NFC']), ('HX711 bundle', W['HX']), ('SHT31 spur', W['SHT']), ('cell pigtail', W['CELL']), ('P4 run', RUN['P4 run']), ('Expand run', RUN['Expand run'])):
    q = p
    r, at = A.min_bend_radius(q, 3.0); report('1', f'{nm}: tightest bend radius {float(r):.1f} mm against {BEND_MIN} mm', float(r) >= BEND_MIN, f'at {np.round(at, 0).tolist()}')
print('=== 2. Later parts dropped onto the laid wire (swept down in 2 mm steps; wire tubes 0.9 mm radius) ===')
cell = parts['Load cell'].copy(); cell.apply_translation([0, B.CELL_Y, 0])
movers = {'Cap_Front': to_tri(P['Cap_Front']), 'Cap_Rear': to_tri(P['Cap_Rear']), 'Sensing_Plate': to_tri(P['Sensing_Plate']), 'Spacer_Ring 1': to_tri(P['Spacer_Ring'].translate([0, B.FREE_Y[0], 23.2])), 'Spacer_Ring 2': to_tri(P['Spacer_Ring'].translate([0, B.FREE_Y[1], 23.2])), 'Load cell': cell}
base_wires = {'NFC': W['NFC'], 'HX': W['HX'], 'SHT': W['SHT'], 'CELL': W['CELL']}
T = {k: tube(v) for k, v in base_wires.items()}
for k, v in RUN.items(): T[k] = tube(v)
def inside(mesh, pts):
    lo, hi = mesh.bounds; m = np.all((pts >= lo) & (pts <= hi), axis=1)
    return int(mesh.contains(pts[m]).sum()) if m.any() else 0
for mn, mesh in movers.items():
    worst = {}
    for d in np.arange(40.0, -0.01, -2.0):
        mm = mesh.copy(); mm.apply_translation([0, 0, d])
        for wn, pts in T.items():
            q = pts
            if mn == 'Load cell' and wn == 'CELL': q = pts[np.linalg.norm(pts - base_wires['CELL'][0], axis=1) > 12.0]      # the pigtail leaves the cell and moves with it; free part only
            n = inside(mm, q)
            if n: worst[wn] = max(worst.get(wn, (0, 0)), (n, d))
    report('2', f'{mn} lowered onto the laid wire', not worst, f'hits {worst}' if worst else '')
print('=== 3. Display run against the display parts ===')
fp = D.faceplate_world(); pegs = D.pegs_world()
u0, u1 = -C.PCB_L/2, C.PCB_L/2
pcb = C.loc_box(u0, u1, C.V0-C.PCB_W/2, C.V0+C.PCB_W/2, D.W_TOP, D.W_TOP+C.PCB_T)
for (u, v) in R.HOLES: pcb = pcb - C.loc_cyl(u, v, D.W_TOP-1, D.W_TOP+C.PCB_T+1, 3.2, 32)
pcb = R.W(pcb)
for nm, m in (('Faceplate (final)', fp), ('pegs', pegs), ('PCB (final)', pcb)):
    tm = to_tri(m)
    for wn in ('P4 run', 'Expand run'):
        pts = T[wn]; pts = pts[np.linalg.norm(pts - RUN[wn][0], axis=1) > 5.0]      # the first 5 mm is the plug on the socket
        report('3', f'{wn} x {nm}', inside(tm, pts) == 0, f'{inside(tm, pts)} tube points inside' if inside(tm, pts) else '')
NH = np.array([0, -np.sin(np.radians(65)), np.cos(np.radians(65))]); ft = to_tri(fp); worst = {}
for d in np.arange(30.0, -0.01, -1.0):
    mm = ft.copy(); mm.apply_translation(list(d*NH))
    for wn in ('P4 run', 'Expand run'):
        pts = T[wn]; pts = pts[np.linalg.norm(pts - RUN[wn][0], axis=1) > 5.0]; n = inside(mm, pts)
        if n: worst[wn] = max(worst.get(wn, (0, 0)), (n, d))
report('3', 'Faceplate lowered on along the screen normal with both runs in place', not worst, f'hits {worst}' if worst else '')
print('=== 4. Plug on the socket (generic MX1.25 4-pin housing, assumed 6.0 x 4.5 x 4.0 mm, not measured on the board) ===')
gap = abs(D.W_TOP) - 0.0 - 0.0
report('4', f'room behind the PCB: standoff gap {C.SO_LEN:.2f} mm against a plug of about 4.0 mm that leaves upward', C.SO_LEN >= 4.0 + 0.5, f'{C.SO_LEN-4.0:.2f} mm spare')
body = R.body; per = {}
for u in (-14.5, -34.5):
    plug = R.W(C.loc_box(u-3.0, u+3.0, C.V0 + C.PCB_W/2 - 9.0, C.V0 + C.PCB_W/2 + 1.0, D.W_TOP-4.0, D.W_TOP))
    per[u] = (round(float((plug ^ body).volume()), 1), round(float((plug ^ pegs).volume()), 1))
report('4', 'plug boxes on both sockets against the body and pegs (volume mm3, body then pegs)', all(a < 0.5 and b < 0.5 for a, b in per.values()), str(per))
print(f'\n{sum(1 for r in rows if r is True)} pass, {sum(1 for r in rows if r is False)} fail')

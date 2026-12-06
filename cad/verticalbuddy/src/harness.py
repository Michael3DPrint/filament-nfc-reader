"""Route the two display cables (P4 and Expand) from the display sockets to the base mouth. Computed on the CAD: voxel shortest path with clearance. Sockets from the repo's case notes (P4 at u = -14.5; the other 4-pin socket at u = -34.5, ASSUMED to be Expand)."""
import numpy as np, heapq, trimesh
from scipy import ndimage
import build_model as B, build_display as D, display_ref as R
C = R.C
P, _ = B.build_all()
trim = R.body ^ __import__('build_vb4').mbox(-80, 80, -1, B.YB, -1, 100)
solid = trim + P['Base'] + P['Side_Plate_R'] + P['Side_Plate_L'] + P['Cap_Front'] + D.pegs_world()
tm = D.to_tri(solid)
STEP = 2.0; X0, X1, Y0, Y1, Z0, Z1 = -26.0, 26.0, 14.0, 78.0, 0.0, 90.0
xs = np.arange(X0, X1+1e-6, STEP); ys = np.arange(Y0, Y1+1e-6, STEP); zs = np.arange(Z0, Z1+1e-6, STEP)
G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
occ = np.concatenate([tm.contains(G[i:i+4000]) for i in range(0, len(G), 4000)]).reshape(len(xs), len(ys), len(zs))
CLEAR = 1.8      # cable half width 1.2 (two 4-wire cables side by side are about 4.8 mm) plus margin, in mm
free = ndimage.distance_transform_edt(~occ, sampling=STEP) >= CLEAR
def idx(p): return (int(round((p[0]-X0)/STEP)), int(round((p[1]-Y0)/STEP)), int(round((p[2]-Z0)/STEP)))
def path(a, b):
    ia, ib = idx(a), idx(b)
    if not (free[ia] and free[ib]): return None, f'endpoint blocked a={free[ia]} b={free[ib]}'
    dist = {ia: 0.0}; prev = {}; h = [(0.0, ia)]; nb = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
    while h:
        d, c = heapq.heappop(h)
        if c == ib: break
        if d > dist.get(c, 1e18): continue
        for o in nb:
            n = (c[0]+o[0], c[1]+o[1], c[2]+o[2])
            if not (0 <= n[0] < free.shape[0] and 0 <= n[1] < free.shape[1] and 0 <= n[2] < free.shape[2]) or not free[n]: continue
            nd = d + STEP*np.linalg.norm(o)
            if nd < dist.get(n, 1e18): dist[n] = nd; prev[n] = c; heapq.heappush(h, (nd, n))
    if ib not in dist: return None, 'no path'
    pts = [ib]
    while pts[-1] != ia: pts.append(prev[pts[-1]])
    pts = np.array([[X0+i*STEP, Y0+j*STEP, Z0+k*STEP] for i, j, k in pts[::-1]])
    return pts, dist[ib]
HX = B.HX_BOARD
V_TURN = C.V0 + C.PCB_W/2 + 10.0 - 0.3          # cable turns 90 degrees 10 mm above the PCB top edge (case notes)
W_NOTCH = -C.DS - C.DIV_T/2                       # through the divider notch
exit_p4 = R.local_to_world(-14.5, V_TURN, W_NOTCH - 3.0)     # just behind the divider
mouth = np.array([-8.0, B.YB - 0.5, 8.0])         # HX lane mouth (x = -8, z lane level); the NFC bundle arrives at the same area
for name, u, extra in (('P4 (3V3, GND, SCL, SDA)', -14.5, 0.0), ('Expand (DT, SCK)', -34.5, 20.0)):
    s = R.local_to_world(u, C.V0 + C.PCB_W/2 - 4.0, D.W_TOP - 1.5)
    up = R.local_to_world(u, V_TURN, D.W_TOP - 1.7)
    lead = np.linalg.norm(up - s) + extra                    # socket up 10 mm, and for Expand 20 mm along the chamber to the notch
    pth, d = path(exit_p4, mouth)
    if pth is None: print(name, 'no route:', d); continue
    print(f'{name}: socket-to-turn {lead:.0f} mm, turn to the base mouth {d:.0f} mm in free space with {CLEAR} mm clearance; total about {lead + (np.linalg.norm(up-exit_p4)) + d:.0f} mm before slack')
print('path waypoints (every 6th):', np.round(pth[::6], 0).tolist())
np.save('out/harness_path.npy', pth)

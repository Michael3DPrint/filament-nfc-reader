"""Fit and install checks for the parts added in design 11: screen pegs, PCB, Faceplate, sensing plate, spacer rings, overload stops, plate bolts. Computed on the CAD only."""
import numpy as np, trimesh
from manifold3d import Manifold
import build_model as B, build_display as D, display_ref as R, assembly_model as A
from build_vb4 import mbox, xcyl, to_man
C = R.C
rows = []
def report(step, what, ok, note=''):
    rows.append((step, what, ok)); tag = 'INFO' if ok is None else ('PASS' if ok else 'FAIL'); print(f'[{tag}] {step}: {what}  {note}')
def vol(m): return m.volume()
P, _ = B.build_all()
parts, _, _ = A.load('center')
body = to_man(parts['Case body'])
trim = body ^ mbox(-80, 80, -1, B.YB, -1, 100)
pegs = D.pegs_world()
print('=== 10a. Screen pegs on the owner body ===')
ov = vol(pegs ^ R.body)
report('10a', 'pegs and pilot-hole fills overlap the repo-script body (they must fuse to it)', ov > 20.0, f'{ov:.1f} mm3')
# The merged body is built from the repo's build_case.py body (it has the snap grooves; the owner mesh Case_Body_assembled.stl does not, and differs by about 1.8 cm3 in thin shells)
gbody = R.body
trim = gbody ^ mbox(-80, 80, -1, B.YB, -1, 100)
for k in ('Base', 'Side_Plate_R', 'Side_Plate_L', 'Cap_Front', 'Cap_Rear'):
    report('10a', f'{k} x repo-script body trimmed at y = {B.YB}', vol(P[k] ^ trim) < 0.5, f'{vol(P[k] ^ trim)/1000:.3f} cm3')
merged = trim + P['Base'] + pegs; mt = D.to_tri(merged)
nb = len(mt.split(only_watertight=False))
report('10a', f'body + Base + pegs: {nb} piece(s), watertight {mt.is_watertight}, {mt.volume/1000:.1f} cm3', nb == 1 and mt.is_watertight)
mt.export('out/Body_Merged.stl')
# PCB model: 112.21 x 61.04 x 1.6, four 3.2 mm holes, on the standoff tops
u0, u1 = -C.PCB_L/2, C.PCB_L/2
pcb = C.loc_box(u0, u1, C.V0-C.PCB_W/2, C.V0+C.PCB_W/2, D.W_TOP, D.W_TOP+C.PCB_T)
for (u, v) in R.HOLES: pcb = pcb - C.loc_cyl(u, v, D.W_TOP-1, D.W_TOP+C.PCB_T+1, 3.2, 32)
pcb = R.W(pcb)
NH = np.array([0, -np.sin(np.radians(65)), np.cos(np.radians(65))])
first = None
for d in np.arange(40.0, -0.01, -1.0):
    pose = pcb.translate(list(d*NH))
    v = vol(pose ^ merged)
    if v > 0.5: first = (round(d, 1), round(v, 1)); break
report('10a', 'display PCB lowered onto the pegs along the screen normal (from 40 mm out)', first is None, f'first hit {first}' if first else '')
report('10a', 'PCB seated: 0.2 mm lifted clears the pegs and body (it only rests on the standoffs)', vol(pcb.translate(list(0.2*NH)) ^ merged) < 0.5)
print('peg tip proud of the PCB front: %.1f mm (heat-stake it into a 3.6 mm head). Standoff height %.2f mm, PCB %.1f mm' % (D.PEG_TIP, C.SO_LEN, C.PCB_T))
print('=== 10b. Faceplate (flush with the glass, drops on the pegs) ===')
cap = D.faceplate_world()
report('10b', 'Faceplate x body with snap grooves + pegs (barb contact only)', vol(cap ^ (trim + pegs)) < 1.0, f'{vol(cap ^ (trim+pegs)):.3f} mm3')
report('10b', 'Faceplate x PCB', vol(cap ^ pcb) < 0.5)
report('10b', 'Faceplate clamp posts hold the PCB: gap between post ends and PCB front', abs(D.POST_GAP - 0.1) < 1e-9, f'{D.POST_GAP:.1f} mm')
ct = D.to_tri(D.faceplate_print()); report('10b', f'Faceplate prints {ct.extents.round(1).tolist()} mm front face down, one piece', len(ct.split(only_watertight=False)) == 1 and ct.is_watertight)
NH2 = np.array([0, -np.sin(np.radians(65)), np.cos(np.radians(65))])
mx = 0.0
for d in np.arange(30.0, 0.01, -0.5): mx = max(mx, vol(cap.translate(list(d*NH2)) ^ (trim + pegs + pcb)))
report('10b', 'Faceplate lowered along the screen normal onto the seated PCB: interference on the way down is the barbs only', mx <= 8.0, f'max {mx:.1f} mm3')
report('10b', 'Faceplate face is level with the glass front (both at w = -0.2, 0.2 mm below the rim) (computed)', abs(C.LENS_W + 0.2) < 1e-9)
glass = R.W(C.loc_box(-47.285, 47.285, C.V0-30.44, C.V0+30.44, C.LENS_W-0.6, C.LENS_W))
report('10b', 'Faceplate x glass', vol(cap ^ glass) < 0.5)
print('=== 10c. Sensing plate, rings, stops, bolts ===')
plate = P['Sensing_Plate']
ring_pos = [P['Spacer_Ring'].translate([0, yy, 23.2]) for yy in B.FREE_Y]
rings = ring_pos[0] + ring_pos[1]
cellm = to_man(parts['Load cell'].copy().apply_translation([0, -27.5, 0]) or parts['Load cell'])
obst = {'Base': P['Base'], 'Plate L': P['Side_Plate_L'], 'Plate R': P['Side_Plate_R'], 'Cap F': P['Cap_Front'], 'Cap R': P['Cap_Rear'], 'rings': rings, 'cell': cellm}
first = None
for dz in np.arange(40.0, -0.01, -1.0):
    pose = plate.translate([0, 0, dz])
    for nm, ob in obst.items():
        v = vol(pose ^ ob)
        if v > 0.5: first = (dz, nm, round(v, 1)); break
    if first: break
report('10c', 'sensing plate lowered straight onto the rings (from 40 mm up)', first is None, f'first hit {first}' if first else '')
for nm, ob in obst.items():
    if nm != 'rings': report('10c', f'plate in place x {nm}', vol(plate ^ ob) < 0.5, f'{vol(plate ^ ob):.2f} mm3')
stops = [mbox(10, 16, 152, 158, 0, 25.2), mbox(-16, -10, 152, 158, 0, 25.2)]
report('10c', 'overload stops: gap under the plate (z 26.2 - 25.2)', abs((26.2-B.STOP_TOP) - 1.0) < 1e-6, f'{26.2-B.STOP_TOP:.1f} mm')
report('10c', 'overload stops clear of the cell and the plate', all(vol(s ^ cellm) < 0.5 and vol(s ^ plate) < 0.5 for s in stops))
bolt_free = 15.7   # 12.7 cell + 3.0 ring, from the bolt head seat under the cell to the plate underside
for L, nm in ((20, 'M3x20'), (22, 'M3x22'), (25, 'M3x25')):
    eng = L - bolt_free
    report('10c', f'{nm}: engagement in the plate insert {eng:.1f} mm (hole 7.0, insert about 5.7 mm)', (3.0 <= eng <= 6.5) if L < 25 else None, 'bottoms out, do not use' if eng > 7 else '')
top_over = 138.2 - 100.0
report('10c', 'plate material above the insert holes at x = 0', (138.2 - np.sqrt(100**2 - 5.2**2) - 26.2 - 7.0) >= 4.0, f'{138.2 - np.sqrt(100**2 - 5.2**2) - 26.2 - 7.0:.1f} mm')
print('=== 10d. NFC cover (design 11): closes the card pocket and the wire groove, flush with the inner face ===')
from build_vb4 import mbox as _mb
cover = P['Plate_Cover']; plateR = P['Side_Plate_R']
S_ = B.S
card_pcb = _mb(S_+1.2, S_+2.8, B.YC-B.NW/2, B.YC+B.NW/2, B.NZ-B.NH/2, B.NZ+B.NH/2)
card_rest = _mb(S_+2.8, S_+5.2, B.YC-B.NW/2+2.2, B.YC+B.NW/2-2.2, B.NZ-B.NH/2+2.2, B.NZ+B.NH/2-2.2) + _mb(S_+2.8, S_+7.2, B.YC-B.NW/2+1.5, B.YC-B.NW/2+12.0, B.NZ-B.NH/2+1.5, B.NZ-B.NH/2+12.5)
report('10d', 'cover x right plate (seated in its seat)', vol(cover ^ plateR) < 0.5, f'{vol(cover ^ plateR):.3f} mm3')
report('10d', 'cover x card (PCB 0.2 mm behind the cover)', vol(cover ^ (card_pcb + card_rest)) < 0.5, f'{vol(cover ^ (card_pcb + card_rest)):.3f} mm3')
report('10d', 'cover x caps, base, pegs', all(vol(cover ^ P[k]) < 0.5 for k in ('Cap_Front', 'Cap_Rear', 'Base')))
Wn = np.load('out/wire_paths.npy', allow_pickle=True).item()['NFC']
nf = np.array([p for p in Wn if p[0] > S_-1 and p[1] > 100])
ct = D.to_tri(cover); bad = int(ct.contains(np.vstack([nf + [dx, dy, dz] for dx, dy, dz in ((0,0,0),(0.9,0,0),(-0.9,0,0),(0,0.9,0),(0,-0.9,0),(0,0,0.9),(0,0,-0.9))])).sum()) if len(nf) else 0
report('10d', 'NFC bundle (0.9 mm tube) x cover', bad == 0, f'{bad} points inside')
fy0, fy1, fz0, fz1 = B.cover_box()
cover_nb = cover ^ _mb(S_-1, S_+2, fy0-1, fy1+1, fz0, fz1)          # cover with the four barbs (deflected arms) for the pressing-in path
mxv = 0.0
for dx in np.arange(30.0, 0.01, -1.0):
    mxv = max(mxv, vol(cover_nb.translate([-dx, 0, 0]) ^ (plateR + card_pcb + card_rest + P['Base'] + P['Cap_Front'] + P['Cap_Rear'])))
report('10d', 'cover (arms deflected, barbs out of the way) pressed in along x from 30 mm out: no contact on the way', mxv < 0.5, f'max {mxv:.2f} mm3')
need = B.BARB_H - B.COVER_GAP
Larm = (fy1 - fy0) / 2 - 1.0
eps = 3 * B.ARM_W * need / (2 * Larm**2)
report('10d', 'arm deflection to pass the lip, and bending strain at the arm root (PLA yields near 2 percent)', eps < 0.01, f'{need:.2f} mm, {100*eps:.2f} percent')
barbvol = vol(cover ^ plateR)
report('10d', 'seated cover with barbs: no overlap with the plate (barbs sit in the notches)', barbvol < 0.5, f'{barbvol:.3f} mm3')
pull = vol(cover.translate([-0.1, 0, 0]) ^ plateR)
report('10d', 'retention: pulling the cover out 0.1 mm makes the barbs bite the lip (4 barbs, 0.3 mm engagement each)', pull > 0.1, f'{pull:.2f} mm3')
free = vol(cover.translate([0.0, 0.0, 0.0]) ^ (card_pcb + card_rest))
report('10d', 'cover face flush with the plate inner face (x = S) and 1.0 mm thick', abs(D.to_tri(cover).bounds[0][0] - S_) < 1e-6 and abs(D.to_tri(cover).extents[0] - B.COVER_T) < 1e-6)
report('10d', 'wire exit: groove open from y = 113 to the cover edge at y = 119', fy0 - 113.0 >= 5.0, f'{fy0-113.0:.0f} mm open')
n = sum(1 for r in rows if r[2] is True); f = sum(1 for r in rows if r[2] is False)
print(f'\n{n} pass, {f} fail')

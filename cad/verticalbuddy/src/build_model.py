#!/usr/bin/env python3
"""VerticalBuddy chassis v6 (design 09, sections 29 and 30: v5 plus the SHT31 pocket, spur lane and plate vent): open-top base with lay-in wire lanes, separate saddle caps (printed on their side),
9 mm side plates with the NFC pocket. Frame (mm): x lateral, y depth from the body front, z height.
Usage: build_vb5.py [outdir]  writes STLs and prints volumes. Not printed, not tested."""
import sys, os, numpy as np, trimesh
import shapely.geometry as sg
from shapely.ops import unary_union
import trimesh.creation as tc
from manifold3d import Manifold
from build_vb4 import (to_man, to_tri, mbox, xcyl, prism_yz, prism_xz, xcylz, saddle, arc_z,
                       ZC, YC, R_SLOT, S, T, HT, SKIN, CELL_Y, NZ, NW, NH, NPLAY, NPOCK_D, INS_D, INS_L, SCREW_D, CB_D, CB_DEPTH)

CB_DEPTH = 3.2                  # counterbore depth: an ISO 4762 M3 head is 3.0 mm, the earlier 2.6 mm left it 0.4 mm proud (found by the independent replay)
YB = 68.0                       # front of the base = rear face of the pillar (measured on the owner's body mesh: pillar max y 68.0 at x +/-21.5, z 56.8; first guess 67.6 overlapped by 0.4 mm)
CG = 0.3                        # side clearance of each cap to the plate inner faces (the install test found 0.0 mm before)
YF, YR0, Y1 = 119.0, 191.0, 215.0
FL = 5.0                        # floor thickness
ZSF, ZSR = 32.0, 26.0           # top of the base walls, front and rear (the caps sit on them)
WT = 4.0                        # front and rear wall thickness
SP0, SP1 = 10.4, 14.5           # spine walls beside the cell channel
# insert axes per wall: (y, z, which)
BOSS = [(82.0, 50.0, 'capF'), (115.5, 18.0, 'baseF'), (198.0, 14.0, 'baseR'), (207.0, 38.0, 'capR')]
# wire lanes (plan view, x y). Lane floor is the base floor. 28 AWG silicone bundle assumed 1.8 mm.
WIRE_D = 1.8
CLIP_X, CLIP_Z0, CLIP_D = 31.0, 20.0, 2.8       # NFC bundle retention channel on the right front post face: centre x, bottom z, depth (2.0 behind the lips + 0.8 lip)
LANE_W, LANE_WALL, LANE_H = 3.4, 1.2, 4.0
LANES = {
    'NFC':  [(24.0, 108.0), (24.0, 80.0), (6.0, 80.0), (6.0, YB)],        # right trough, across the right spine wall at y=80, out the mouth
    'HX':   [(-25.0, 73.5), (-8.0, 73.5), (-8.0, YB)],                    # HX711 output edge, across the left spine wall at y=73.5, out the mouth
    'CELL': [(-2.0, 84.0), (-14.7, 84.0)],
    'SHT':  [(24.0, 108.0), (24.0, 196.0)],                               # SHT31 spur: from the NFC splice straight back under the sensing plate to the rear pocket                                # cell pigtail across the left spine wall at y=84 to the HX711 input edge
}
SHT_NOTCH = [(115.0, 119.0), (191.0, 195.0)]                               # y ranges of the open-top notches (x 22 to 26) in the front block's rear wall and the rear block's front wall
SHT_BD = (14.0, 11.0)                                                      # assumed GY-SHT31-D board, x by y (mm); not measured
SHT_B0 = (11.0, 199.4)                                                     # board corner (min x, min y); long axis along x, pads on the +x end (assumed)
SHT_HOLE = (13.5, 207.9)                                                   # single mounting hole in the corner opposite the wiring end: 2.5 mm in from the -x end and from the rear (+y) edge (offsets assumed)
SHT_HOLE_D, SHT_PIN_D = 3.2, 2.8                                           # hole in the board (assumed M3 size), printed pin
SHT_SEAT = 7.5                                                             # board underside height (rails)
NOTCH = {'R': [(78.0, 82.0)], 'L': [(71.5, 75.5), (82.0, 86.0)]}          # open-top notches in the spine walls (y ranges)
FIX_Y, FREE_Y, ACC_D = (94.8, 105.2), (149.8, 160.2), 6.0                    # cell hole axes (y), floor access hole diameter
STOP_TOP = 25.2
HX_HOLES, HX_HOLE_Y, HX_PIN_D = (-32.55, -17.85), 81.0, 2.6
HX_BOARD = (-35.5, -14.9, 76.6, 110.6)                                    # x0, x1, y0, y1 of the HX711 board (34 x 20.6 mm), z 5 to 8

def chamfer(pts, leg=5.0):
    out = [np.array(pts[0], float)]
    for i in range(1, len(pts)-1):
        p, a, b = np.array(pts[i], float), np.array(pts[i-1], float), np.array(pts[i+1], float)
        da, db = (a-p)/np.linalg.norm(a-p), (b-p)/np.linalg.norm(b-p)
        out += [p + da*leg, p + db*leg]
    out.append(np.array(pts[-1], float)); return np.array(out)

def lane_solid(pts):
    path = np.array(chamfer(pts))
    ls = sg.LineString(path)
    outer = ls.buffer(LANE_W/2 + LANE_WALL, cap_style=2, join_style=2)
    inner = ls.buffer(LANE_W/2, cap_style=2, join_style=2)
    ring = outer.difference(inner)
    polys = list(ring.geoms) if hasattr(ring, 'geoms') else [ring]
    m = None
    for pg in polys:
        e = tc.extrude_polygon(pg, LANE_H); e.apply_translation([0, 0, FL])
        mm = to_man(e); m = mm if m is None else m + mm
    # barbs: one pair per straight segment longer than 14 mm, 8 mm long, 0.7 mm lip, 45 degree underside
    for a, b in zip(path[:-1], path[1:]):
        L = np.linalg.norm(b-a)
        if L < 14.0: continue
        th = np.degrees(np.arctan2(b[1]-a[1], b[0]-a[0])); nb = max(1, int(round(L/30.0)))
        z1 = FL + LANE_H
        for kb in range(nb):
            s0 = L*(kb+1)/(nb+1) - 4.0
            for sgn in (1, -1):
                tri = [(sgn*(LANE_W/2+0.1), z1-1.05), (sgn*(LANE_W/2-0.95), z1), (sgn*(LANE_W/2+0.1), z1)]     # root buried 0.1 mm in the wall so the barb fuses (it was floating before)
                w = prism_yz(tri, 0.0, 8.0).rotate([0, 0, th]).translate([a[0] + np.cos(np.radians(th))*s0, a[1] + np.sin(np.radians(th))*s0, 0])
                m = m + w
    return m, path

def build_base():
    floor = mbox(-S, S, YB, Y1, 0, FL)
    # front block
    fw = mbox(-S, S, YB, YB+WT, FL, ZSF) - mbox(-SP1, SP1, YB-1, YB+WT+1, FL, ZSF+1)              # front wall with the mouth into the pillar cavity
    rw = mbox(-S, S, YF-WT, YF, FL, ZSF) - mbox(-SP0, SP0, YF-WT-1, YF+1, FL, ZSF+1)              # rear wall, open at the cell channel
    spR = mbox(SP0, SP1, YB+WT, YF-WT, FL, ZSF) + mbox(SP1-1.0, SP1+0.5, YB+WT-0.5, YB+WT+1.0, FL, ZSF); spL = mbox(-SP1, -SP0, YB+WT, YF-WT, FL, ZSF) + mbox(-SP1-0.5, -SP1+1.0, YB+WT-0.5, YB+WT+1.0, FL, ZSF)     # overlap 0.5 mm into the front wall: the walls used to touch along one edge (non-manifold)
    for (a, b) in NOTCH['R']: spR = spR - mbox(SP0-1, SP1+1, a, b, FL, ZSF+1)
    for (a, b) in NOTCH['L']: spL = spL - mbox(-SP1-1, -SP0+1, a, b, FL, ZSF+1)
    ped = mbox(-SP0, SP0, 88.5, 110.0, FL, 10.5)
    postsF = [mbox(sx*27.5 if sx > 0 else -S, S if sx > 0 else -27.5, 111.5, YF, FL, ZSF) for sx in (1, -1)]
    # rear block base: front wall, rear wall, two posts; open top
    rfw = mbox(-S, S, YR0, YR0+WT, FL, ZSR); rrw = mbox(-S, S, Y1-WT, Y1, FL, ZSR)
    postsR = [mbox(27.5, S, 193.5, 202.5, FL, ZSR), mbox(-S, -27.5, 193.5, 202.5, FL, ZSR)]
    base = floor + fw + rw + spR + spL + ped + rfw + rrw
    # load cell bolts: fixed end (front) bolts come down from above into two heat-set insert holes in the pedestal top; free end bolts go up from below, driver through two 6 mm holes in the floor
    for yy in FIX_Y: base = base - Manifold.cylinder(INS_L+0.01, INS_D/2, INS_D/2, 40).translate([0, yy, 10.5-INS_L])
    for yy in FREE_Y: base = base - Manifold.cylinder(FL+0.02, ACC_D/2, ACC_D/2, 40).translate([0, yy, -0.01])
    for p in postsF + postsR: base = base + p
    # retention channel for the NFC bundle on the front face of the right front post (design 14): open to the front and at the top, same 3.4 mm channel and 1.5 mm lip opening as the lanes; vertical, so it prints without supports
    cx, y0, z0 = CLIP_X, 111.5, CLIP_Z0
    for sgn in (-1, 1):
        wx0 = cx + sgn*LANE_W/2; wx1 = cx + sgn*(LANE_W/2 + LANE_WALL)
        base = base + mbox(min(wx0, wx1), max(wx0, wx1), y0-CLIP_D, y0+0.1, z0, ZSF)                                   # side wall, fused 0.1 mm into the post
        lx0 = cx + sgn*(LANE_W/2 - 0.95); lx1 = cx + sgn*(LANE_W/2)
        base = base + mbox(min(lx0, lx1), max(lx0, lx1), y0-CLIP_D, y0-CLIP_D+0.8, z0, ZSF)                              # lip, 0.8 mm thick at the front edge
    lanes, paths = None, {}
    for k, pts in LANES.items():
        m, pa = lane_solid(pts); paths[k] = pa
        lanes = m if lanes is None else lanes + m
    base = base + (lanes ^ mbox(-40, 40, YB, Y1, 0, 20))          # keep the lane walls behind the pillar face
    base = base - mbox(-28.0, -22.0, 75.0, 76.6, FL, FL+LANE_H)   # gap in the HX lane wall where the wire comes off the board edge
    base = base - mbox(25.5, 27.2, 106.5, 110.5, FL, FL+LANE_H)   # gap in the right lane wall where the NFC bundle drops in and the SHT31 spur leaves
    for (a, b) in SHT_NOTCH: base = base - mbox(22.0, 26.0, a-0.5, b+0.5, FL, 40.0)   # spur crosses the two walls through open-top notches
    # SHT31 mount: one printed pin through the board's single hole on a 6 mm seat, two plain feet under the front side, no walls or lips
    hx, hy = SHT_HOLE; zt = SHT_SEAT + 1.6
    seat = Manifold.cylinder(SHT_SEAT-FL+0.01, 3.0, 3.0, 40).translate([hx, hy, FL-0.01])
    shaft = Manifold.cylinder(zt+0.3-SHT_SEAT+0.01, SHT_PIN_D/2, SHT_PIN_D/2, 40).translate([hx, hy, SHT_SEAT-0.01])
    head = Manifold.cylinder(0.3, SHT_PIN_D/2+0.3, SHT_PIN_D/2+0.3, 40).translate([hx, hy, zt+0.3]) + Manifold.cylinder(0.3, SHT_PIN_D/2+0.3, SHT_PIN_D/2, 40).translate([hx, hy, zt+0.6])
    head = head - mbox(hx-3, hx+3, hy-0.3, hy+0.3, zt, zt+2.0)                              # 0.6 mm slit so the head squeezes through the hole
    shaft = shaft - mbox(hx-3, hx+3, hy-0.3, hy+0.3, SHT_SEAT+0.3, zt+2.0)
    feet = mbox(22.0, 25.0, 200.4, 203.4, FL-0.01, SHT_SEAT) + mbox(12.0, 15.0, 200.4, 203.4, FL-0.01, SHT_SEAT)     # two plain feet under the front side so the board sits level on seat plus feet
    base = base + seat + shaft + head + feet
    for sx in (-1, 1): base = base + mbox(min(sx*10.0, sx*16.0), max(sx*10.0, sx*16.0), 152.0, 158.0, FL-0.01, STOP_TOP)   # overload stops, 1.0 mm under the sensing plate
    # HX711 mount: two printed pins through the board's two corner holes (photo of the real board, about 3.0 mm holes, 14.7 mm apart, 4.4 mm from the header edge), board lies on the floor
    for hxx in HX_HOLES:
        hz = FL + 1.6
        p = Manifold.cylinder(hz+0.3-FL+0.01, HX_PIN_D/2, HX_PIN_D/2, 40).translate([hxx, HX_HOLE_Y, FL-0.01])
        ph = Manifold.cylinder(0.3, HX_PIN_D/2+0.3, HX_PIN_D/2+0.3, 40).translate([hxx, HX_HOLE_Y, hz+0.3]) + Manifold.cylinder(0.3, HX_PIN_D/2+0.3, HX_PIN_D/2, 40).translate([hxx, HX_HOLE_Y, hz+0.6])
        ph = ph - mbox(hxx-3, hxx+3, HX_HOLE_Y-0.3, HX_HOLE_Y+0.3, hz, hz+2.0)
        p = p - mbox(hxx-3, hxx+3, HX_HOLE_Y-0.3, HX_HOLE_Y+0.3, FL+0.5, hz+2.0)
        base = base + p + ph
    # lane walls must not close the notches or the mouth: re-open the channel of each lane through any wall it crosses
    for (y, z, w) in BOSS:
        if w.startswith('base'):
            base = base - xcylz(INS_D, S-INS_L, S+0.01, y, z) - xcylz(INS_D, -S-0.01, -S+INS_L, y, z)
    return base, paths

def cap_profile(y0, y1, zs, boss, webs, top_clip=78.0):
    ys = np.linspace(y0, y1, 120)
    top = np.minimum(top_clip, arc_z(ys, R_SLOT))
    outer = sg.Polygon([(y0, zs)] + [(y, z) for y, z in zip(ys, top)] + [(y1, zs)])
    yv0, yv1 = y0+3.0, y1-3.0
    yv = np.linspace(yv0, yv1, 120)
    vt = np.minimum(top_clip-SKIN, arc_z(yv, R_SLOT+SKIN))
    void = sg.Polygon([(yv0, zs-0.5)] + [(y, z) for y, z in zip(yv, vt)] + [(yv1, zs-0.5)])
    keep = [sg.box(w-1.2, zs-1, w+1.2, 200) for w in webs]
    by, bz = boss
    keep.append(sg.Point(by, bz).buffer(4.5, 24))
    prof = outer.difference(void.difference(unary_union(keep)))
    return prof

def extrude_x(prof, x0, x1):
    geoms = list(prof.geoms) if hasattr(prof, 'geoms') else [prof]
    out = None
    for g in geoms:
        if g.area < 1e-6: continue
        e = tc.extrude_polygon(g, x1-x0)
        e.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
        m = to_man(e); out = m if out is None else out + m
    return out

def build_caps():
    capF = extrude_x(cap_profile(YB+0.3, YF, ZSF, (82.0, 50.0), [82.0, 100.0]), -S+CG, S-CG)
    capR = extrude_x(cap_profile(YR0, Y1, ZSR, (207.0, 38.0), [207.0, 199.0]), -S+CG, S-CG)
    capF = capF - xcylz(INS_D, S-CG-INS_L, S+0.01, 82.0, 50.0) - xcylz(INS_D, -S-0.01, -S+CG+INS_L, 82.0, 50.0)
    capR = capR - xcylz(INS_D, S-CG-INS_L, S+0.01, 207.0, 38.0) - xcylz(INS_D, -S-0.01, -S+CG+INS_L, 207.0, 38.0)
    return capF, capR

COVER_T, COVER_GAP = 1.0, 0.2     # NFC cover: 1.0 mm thick, flush with the plate inner face, 0.2 mm clearance per side in its seat (design 15)
def cover_box():
    """Seat rectangle of the NFC cover on the right plate inner face: y 119 to the card end plus 3, z around the card plus 3 (covers the pocket and the wire groove, leaves the wire exit open)."""
    y0, y1 = YC-NW/2-NPLAY, YC+NW/2+NPLAY; z0, z1 = NZ-NH/2-NPLAY, NZ+NH/2+NPLAY
    return 119.0, y1+3.0, z0-3.0, z1+3.0
LIP, BARB_H, ARM_W, SLOT_W = 0.4, 0.5, 1.2, 0.8   # snap hooks (design 15): seat lip 0.4 mm thick, barb 0.5 mm tall, arm 1.2 mm wide, 0.8 mm slot behind the arm
def barb_spans():
    cy0, cy1, cz0, cz1 = cover_box()
    return [(cy0+2.0, cy0+6.0), (cy1-6.0, cy1-2.0)]
from build_vb4 import prism_xz
def barb(y0, y1, e, up):
    """Barb on the cover edge z = e (up = +z side): x from S+LIP to S+COVER_T, ramp on the back face (the one that enters first)."""
    d = 1.0 if up else -1.0
    return prism_xz([(S+LIP, e-d*0.01), (S+LIP, e+d*BARB_H), (S+LIP+0.15, e+d*BARB_H), (S+COVER_T, e-d*0.01)], y0, y1)
def build_plate(side):
    """Solid 9 mm wall (the slicer's infill lightens it; the earlier open hollow showed on the inner face). The right wall holds the NFC card in a pocket that the cover closes."""
    nfc = side == 'R'
    PY0 = YB
    pl = mbox(S, S+T, PY0, Y1, 0, HT)
    y0, y1 = YC-NW/2-NPLAY, YC+NW/2+NPLAY; z0, z1 = NZ-NH/2-NPLAY, NZ+NH/2+NPLAY
    for (y, z, w) in BOSS:
        pl = pl - xcylz(SCREW_D, S-0.1, S+T+0.1, y, z) - xcylz(CB_D, S+T-CB_DEPTH, S+T+0.1, y, z)
    if nfc:
        pl = pl - mbox(S-0.1, S+NPOCK_D, y0, y1, z0, z1)                        # card pocket, open to the inner face until the cover goes on
        pl = pl - mbox(S-0.1, S+3.5, 113.0, y0+0.5, 33.5, 38.5)                 # wire groove, 5 mm wide, 3.5 mm deep (1.0 under the cover + 2.5 for the 1.8 mm bundle), from the card edge forward to y=113 (the cover closes it from y=119)
        cy0, cy1, cz0, cz1 = cover_box()
        pl = pl - mbox(S-0.1, S+COVER_T, cy0-COVER_GAP, cy1+COVER_GAP, cz0-COVER_GAP, cz1+COVER_GAP)   # 1 mm seat for the cover
        for (by0, by1) in barb_spans():
            for (zE, up) in ((cz1+COVER_GAP, True), (cz0-COVER_GAP, False)):
                zz = (zE, zE+BARB_H+0.1) if up else (zE-BARB_H-0.1, zE)
                pl = pl - mbox(S+LIP, S+COVER_T+0.1, by0-0.3, by1+0.3, zz[0]-(0.0 if up else 0.0), zz[1])   # notch behind the lip for each barb
        for yc in (204.1, 206.9, 209.7): pl = pl - mbox(S-0.1, S+T+0.1, yc-0.8, yc+0.8, 8.0, 18.0)     # three vent slots for the SHT31 pocket
    if side == 'L': pl = pl.mirror([1, 0, 0])
    return pl

def build_cover():
    """Flat cover for the card pocket: printed lying flat, outer face down. Four in-plane snap arms (two per z edge, each from the middle toward an end) with a barb at each free end catch the seat lip."""
    cy0, cy1, cz0, cz1 = cover_box()
    c = mbox(S, S+COVER_T, cy0, cy1, cz0, cz1)
    ym = (cy0+cy1)/2
    for (e, up) in ((cz1, True), (cz0, False)):
        d = 1.0 if up else -1.0
        za, zb = sorted((e-d*(ARM_W+SLOT_W), e-d*ARM_W))
        c = c - mbox(S-0.1, S+COVER_T+0.1, ym+1.0, cy1+0.1, za, zb) - mbox(S-0.1, S+COVER_T+0.1, cy0-0.1, ym-1.0, za, zb)   # slots behind the arms, open at the ends
        for (by0, by1) in barb_spans(): c = c + barb(by0, by1, e, up)
    return c


def build_sensing_plate():
    cyl = xcyl(100.0, -40, 40, YC, ZC)
    p = mbox(-35.5, 35.5, 120.0, 190.0, 26.2, 100.0) - cyl
    for yy in FREE_Y: p = p - Manifold.cylinder(7.0, INS_D/2, INS_D/2, 40).translate([0, yy, 26.2-0.01])      # M3 insert holes from the underside
    return p

def build_ring():
    return Manifold.cylinder(3.0, 4.0, 4.0, 60) - Manifold.cylinder(5.0, 1.7, 1.7, 40).translate([0, 0, -1.0])   # 3.0 mm tall, 8 mm OD, 3.4 mm ID, as printed (flat)

def build_all():
    base, paths = build_base()
    capF, capR = build_caps()
    return {'Base': base, 'Cap_Front': capF, 'Cap_Rear': capR, 'Side_Plate_R': build_plate('R'), 'Side_Plate_L': build_plate('L'), 'Sensing_Plate': build_sensing_plate(), 'Spacer_Ring': build_ring(), 'Plate_Cover': build_cover()}, paths

if __name__ == '__main__':
    od = sys.argv[1] if len(sys.argv) > 1 else 'out_vb5'; os.makedirs(od, exist_ok=True)
    P, paths = build_all(); tot = 0
    for k, m in P.items():
        t = to_tri(m); tot += m.volume()/1000
        print(f'{k:13s} volume {t.volume/1000:7.1f} cm3  watertight {t.is_watertight}  status {m.status()}  bounds {t.bounds.round(1).tolist()}')
        t.export(f'{od}/{k}.stl')
    print('total cm3', round(tot, 1))

#!/usr/bin/env python3
import math
"""Clean cover render of the assembled build (center position): z-buffer rasterizer, no callouts. Usage: render_cover.py OUT.png [az el]"""
import sys, numpy as np, trimesh
from PIL import Image, ImageFilter
import assembly_model as A
out = sys.argv[1]; az = float(sys.argv[2]) if len(sys.argv) > 2 else 35; el = float(sys.argv[3]) if len(sys.argv) > 3 else 24
W, H, SS = 1600, 1200, 2
COL = {'Case body': '#8d949e', 'Arm_Base': '#e8863a', 'Arm_Hook': '#d9741f', 'Arm_Plate': '#f0a05a', 'Cradle_Platform': '#3f7fd8', 'Reader_Lid': '#5f9be6', 'Reader_Lid2': '#5f9be6',
       'Cell_Pad': '#7fd1a8', 'Cell_Base_Plate': '#2f9e6b', 'Cell_Strap_Rear': '#2f9e6b', 'Cell_Strap_Front': '#2f9e6b', 'Load cell': '#cfd3d9', 'HX711': '#1f8a3c',
       'HX711_Cover': '#d8c24a', 'Rear bolts': '#444444', 'Front bolts': '#444444', 'Spool': '#f2c340'}
parts, _, _ = A.load('center')
import os, math
from manifold3d import Manifold
def man2tri(m):
    mm=m.to_mesh(); return trimesh.Trimesh(np.array(mm.vert_properties,dtype=float)[:,:3],np.array(mm.tri_verts),process=False)
def mbox(x0,x1,y0,y1,z0,z1): return Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def box(x0,x1,y0,y1,z0,z1):
    import trimesh.creation as tc; return tc.box(bounds=[[x0,y0,z0],[x1,y1,z1]])
def cylz(x,y,z0,z1,d):
    import trimesh.creation as tc
    m=tc.cylinder(radius=d/2,height=z1-z0,sections=32); m.apply_translation([x,y,(z0+z1)/2]); return m
def xcyl(R,x0,x1,yc,zc): return Manifold.cylinder(x1-x0,R,R,256).rotate([0,90,0]).translate([x0,yc,zc])
import build_model as B
PP,WP=B.build_all()
ZC=138.2
chassis=PP['Base']; sideL=PP['Side_Plate_L']; sideR=PP['Side_Plate_R']
plate=trimesh.load('print/stl/Sensing_Plate.stl')   # the designed plate, world frame
body=parts['Case body']   # stl/Body_Merged.stl: body, base and screen pegs fused
cell=parts['Load cell'].copy(); cell.apply_translation([0,-27.5,0])
hx=trimesh.creation.box(bounds=[[-35.5,76.6,5.0],[-14.9,110.6,8.0]])
bolts=[];spac=[]
for yy in (94.8,105.2): bolts.append(cylz(0,yy,7.0,10.5,5.5))
ring=trimesh.load('print/stl/Spacer_Ring.stl')
for yy in (149.8,160.2):
    r_=ring.copy(); r_.apply_translation([0,yy,23.2]); spac.append(r_); bolts.append(cylz(0,yy,7.0,10.5,5.5))
keep={'Case body':body,'Plate':plate,'Load cell':cell,'HX711':hx,
      'Rear bolts':trimesh.util.concatenate(bolts),'Spacer':trimesh.util.concatenate(spac),'Side plate L':man2tri(sideL)}
if not os.environ.get('NOR'): keep['Side plate R']=man2tri(sideR)
if os.environ.get('NOL'): del keep['Side plate L']
if os.environ.get('CUT'):
    for k in list(keep):
        try: keep[k]=trimesh.intersections.slice_mesh_plane(keep[k],plane_normal=[-1,0,0],plane_origin=[0,0,0],cap=True)
        except Exception as ex: keep[k]=trimesh.intersections.slice_mesh_plane(keep[k],plane_normal=[-1,0,0],plane_origin=[0,0,0],cap=False)
S_,YC_,NW_,NH_,NZ_=36.5,155.0,42.7,40.4,B.NZ
card=mbox(S_+1.2,S_+2.8,YC_-NW_/2,YC_+NW_/2,NZ_-NH_/2,NZ_+NH_/2)+mbox(S_+2.8,S_+5.2,YC_-NW_/2+2.2,YC_+NW_/2-2.2,NZ_-NH_/2+2.2,NZ_+NH_/2-2.2)+mbox(S_+2.8,S_+7.2,YC_-NW_/2+1.5,YC_-NW_/2+12,NZ_-NH_/2+1.5,NZ_-NH_/2+12.5)
keep['PN532']=man2tri(card)
import display_ref as R, build_display as BD
_M=R.C.L2W(); _T=np.eye(4); _T[:3,:3]=_M[:,:3]; _T[:3,3]=_M[:,3]+np.array([0,R.YSHIFT,0])
def _lbox(u0,u1,v0,v1,w0,w1):
    b=trimesh.creation.box(bounds=[[u0,v0,w0],[u1,v1,w1]]); b.apply_transform(_T); return b
_c=R.C; _w1=_c.PCB_BACK_W+_c.PCB_T
keep['Display']=trimesh.util.concatenate([_lbox(-_c.PCB_L/2,_c.PCB_L/2,_c.V0-_c.PCB_W/2,_c.V0+_c.PCB_W/2,_c.PCB_BACK_W,_w1),
    _lbox(-94.57/2,94.57/2,_c.V0-60.88/2,_c.V0+60.88/2,_w1,_c.LENS_W)])
keep['Faceplate']=BD.to_tri(BD.faceplate_world())
shb=mbox(B.SHT_B0[0],B.SHT_B0[0]+B.SHT_BD[0],B.SHT_B0[1],B.SHT_B0[1]+B.SHT_BD[1],B.SHT_SEAT,B.SHT_SEAT+1.6)+mbox(17.0,22.0,202.5,207.5,B.SHT_SEAT+1.6,B.SHT_SEAT+2.8)
keep['SHT31']=man2tri(shb)
if not os.environ.get('NOCAP'):
    keep['Cap F']=man2tri(PP['Cap_Front']); keep['Cap R']=man2tri(PP['Cap_Rear'])
import assembly_model as AA
WIRES=np.load('out/wire_paths.npy',allow_pickle=True).item()
for k,c in (('SHT','Wire SHT'),('NFC','Wire NFC'),('HX','Wire HX'),('CELL','Wire CELL')):
    keep[c]=AA.tube(WIRES[k],r=0.9,sections=10)
if os.environ.get('NOPLATE'): keep.pop('Plate',None); keep.pop('Spacer',None)
for h in [x for x in os.environ.get('HIDE','').split(',') if x]: keep.pop(h,None)
parts=keep
print('base',round(chassis.volume()/1000,0))
COL.update({'Display':'#20262d','Faceplate':'#aab2bd','Case body':'#e8863a','Plate':'#3f7fd8','Spacer':'#c8ccd2','Side plate L':'#9fb6d6','Side plate R':'#9fb6d6','PN532':'#d94a4a','Cap F':'#e8a23a','Cap R':'#e8a23a','Wire NFC':'#ffd400','Wire HX':'#9b30d9','Wire CELL':'#ffffff','Wire SHT':'#2dd4d4','SHT31':'#d94ad9'})
a, e = np.radians(az), np.radians(el)
c = np.array([np.sin(a)*np.cos(e), -np.cos(a)*np.cos(e), np.sin(e)])     # toward the camera
r = np.array([np.cos(a), np.sin(a), 0.0]); u = np.array([-np.sin(a)*np.sin(e), np.cos(a)*np.sin(e), np.cos(e)])
allv = np.concatenate([m.vertices for n, m in parts.items() if n != 'Spool'])
P0 = np.c_[allv @ r, allv @ u]; lo, hi = P0.min(0), P0.max(0); ctr = (lo + hi) / 2
scale = min(W*SS*0.80/(hi[0]-lo[0]), H*SS*0.80/(hi[1]-lo[1]))
L1 = np.array([-0.5, -0.6, 0.65]); L1 /= np.linalg.norm(L1); L2 = np.array([0.7, 0.3, 0.35]); L2 /= np.linalg.norm(L2)
def raster(meshes, zbuf=None, rgb=None):
    h, w = H*SS, W*SS
    Z = np.full((h, w), -1e9) if zbuf is None else zbuf; C = np.zeros((h, w, 3)) if rgb is None else rgb; M = np.zeros((h, w), bool)
    for name, m in meshes:
        base = np.array([int(COL[name][i:i+2], 16) for i in (1, 3, 5)]) / 255
        T = m.triangles; N = m.face_normals; keep = N @ c > -0.02; T = T[keep]; N = N[keep]
        sh = 0.30 + 0.62*np.clip(N @ L1, 0, 1) + 0.22*np.clip(N @ L2, 0, 1) + 0.18*np.clip(N @ c, 0, 1)
        sx = (T @ r - ctr[0]) * scale + w/2; sy = h/2 - (T @ u - ctr[1]) * scale - h*0.0; dz = T @ c
        for k in range(len(T)):
            x = sx[k]; y = sy[k]; z = dz[k]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), w-1)); y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), h-1))
            if x1 < x0 or y1 < y0: continue
            d = (y[1]-y[2])*(x[0]-x[2]) + (x[2]-x[1])*(y[0]-y[2])
            if abs(d) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1+1)+0.5, np.arange(y0, y1+1)+0.5)
            l0 = ((y[1]-y[2])*(gx-x[2]) + (x[2]-x[1])*(gy-y[2])) / d; l1 = ((y[2]-y[0])*(gx-x[2]) + (x[0]-x[2])*(gy-y[2])) / d; l2 = 1-l0-l1
            ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not ins.any(): continue
            zz = l0*z[0] + l1*z[1] + l2*z[2]; sub = Z[y0:y1+1, x0:x1+1]; win = ins & (zz > sub)
            sub[win] = zz[win]; C[y0:y1+1, x0:x1+1][win] = np.clip(base*sh[k], 0, 1); M[y0:y1+1, x0:x1+1] |= win
    return Z, C
solid = [(n, m) for n, m in parts.items() if n != 'Spool']
Z, C = raster(solid)
bg = np.zeros((H*SS, W*SS, 3)); yy = np.linspace(0, 1, H*SS)[:, None]; bg[:] = (np.array([0.96, 0.97, 0.99])*(1-yy) + np.array([0.80, 0.83, 0.88])*yy)[:, None, :].reshape(H*SS, 1, 3)
hit = Z > -1e8
# edge darkening from depth discontinuities
dz = np.abs(np.gradient(np.where(hit, Z, Z[hit].min()))[0]) + np.abs(np.gradient(np.where(hit, Z, Z[hit].min()))[1]); edge = (dz > 3.0) & hit
C[edge] *= 0.55
img = np.where(hit[..., None], C, bg)
# soft contact shadow under the build
sh = np.zeros((H*SS, W*SS)); ys, xs = np.nonzero(hit); lowy = ys.max()
img = np.clip(img, 0, 1)
from PIL import ImageDraw
big = Image.fromarray((img*255).astype(np.uint8)); dr = ImageDraw.Draw(big)
if os.environ.get('CIRCLE'):
    th=np.linspace(0,2*np.pi,400); pts=np.c_[np.zeros_like(th),155.0+100.0*np.cos(th),138.2+100.0*np.sin(th)]
    sx=((pts@r)-ctr[0])*scale+W*SS/2; sy=H*SS/2-((pts@u)-ctr[1])*scale
    dr.line([(float(a),float(b)) for a,b in zip(sx,sy)],fill=(220,50,50),width=6)
im = big.resize((W, H), Image.LANCZOS)
if os.environ.get('CAPTION'):
    d2=ImageDraw.Draw(im); d2.rectangle([0,0,W,70],fill=(255,255,255)); d2.text((24,24),os.environ['CAPTION'],fill=(20,20,20))
im.save(out); print('saved', out, im.size)

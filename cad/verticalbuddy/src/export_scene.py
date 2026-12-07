import sys, os, numpy as np, trimesh, math
sys.argv=['x','out/x.png']
src=open('render_steps.py').read().split("parts=keep")[0]
ns={'__name__':'rc'}; exec(compile(src,'render_steps.py','exec'),ns)
keep=ns['keep']; B=ns['B']
import display_ref as R, build_display as BD
C=R.C
O=os.environ.get('BV_SCENE','out/scene'); os.makedirs(O,exist_ok=True)
def put(name,m): m.export(f'{O}/{name}.stl'); print(name, len(m.faces))
S=lambda n: trimesh.load(f'print/stl/{n}.stl')
for n in ['Body_Merged','Cap_Front','Cap_Rear','Side_Plate_R','Side_Plate_L','Sensing_Plate']: put(n,S(n))
ring=S('Spacer_Ring'); rr=[]
for yy in (149.8,160.2):
    r=ring.copy(); r.apply_translation([0,yy,23.2]); rr.append(r)
put('Spacer_Ring',trimesh.util.concatenate(rr))
put('Faceplate',BD.to_tri(BD.faceplate_world()))
for k,fn in (('Load cell','LoadCell'),('HX711','HX711'),('Rear bolts','Bolts'),('PN532','PN532'),('SHT31','SHT31')): put(fn,keep[k])
w=[v for k,v in keep.items() if k.startswith('Wire') or k in ('Wire NFC','Wire HX','Wire SHT','Wire CELL')]
if w: put('Wires',trimesh.util.concatenate(w))
# display module in world frame
M=C.L2W(); T=np.eye(4); T[:3,:3]=M[:,:3]; T[:3,3]=M[:,3]+np.array([0,R.YSHIFT,0])
def lbox(u0,u1,v0,v1,w0,w1):
    b=trimesh.creation.box(bounds=[[u0,v0,w0],[u1,v1,w1]]); b.apply_transform(T); return b
V0=C.V0; pw,pl=C.PCB_W,C.PCB_L
w_pcb0=C.PCB_BACK_W; w_pcb1=w_pcb0+C.PCB_T
put('Display_PCB',lbox(-pl/2,pl/2,V0-pw/2,V0+pw/2,w_pcb0,w_pcb1))
lens_w,lens_h=94.57,60.88
put('Display_Frame',lbox(-lens_w/2,lens_w/2,V0-lens_h/2,V0+lens_h/2,w_pcb1,C.LENS_W-0.6))
put('Display_Glass',lbox(-lens_w/2,lens_w/2,V0-lens_h/2,V0+lens_h/2,C.LENS_W-0.6,C.LENS_W))
# screen quad corners (world), visible area centered at u=VA_U
vw,vh=C.VA_W,C.VA_H; wz=C.LENS_W-0.03
cs=[(C.VA_U-vw/2,V0-vh/2),(C.VA_U+vw/2,V0-vh/2),(C.VA_U+vw/2,V0+vh/2),(C.VA_U-vw/2,V0+vh/2)]
q=[ (T@np.array([u,v,wz,1]))[:3].tolist() for u,v in cs]
import json; json.dump({'quad':q,'rim_w':0,'lens_w':C.LENS_W},open(f'{O}/screen.json','w'))
print('screen quad',np.round(q,1).tolist())

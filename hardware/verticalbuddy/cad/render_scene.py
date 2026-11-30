"""Lifelike render of the assembled build in Blender (Cycles, CPU). Run with a Python that has bpy (pip install bpy, Python 3.11):
  python3 export_scene.py   # writes world-frame STLs and screen.json to out/scene
  python3 render_scene.py -- OUT.png WIDTH SAMPLES hero|screen   (needs out/scene/ui.png, the screen picture)"""
import bpy, json, math, sys, os
from mathutils import Vector
O=os.environ.get('BV_SCENE','out/scene'); OUT=sys.argv[sys.argv.index('--')+1]; RES=int(sys.argv[sys.argv.index('--')+2]); SAMP=int(sys.argv[sys.argv.index('--')+3]); VIEW=sys.argv[sys.argv.index('--')+4]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True
sc.render.resolution_x=RES; sc.render.resolution_y=int(RES*0.75); sc.render.film_transparent=False
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0.0
def mat(name,col,rough=0.5,metal=0.0,coat=0.0,emit=None,spec=0.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=coat
    return m
def hexc(h): h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
M={'pla':mat('PLA',hexc('#8d949c'),0.42),'cell':mat('Cell',hexc('#c9ced4'),0.32,1.0),'hx':mat('HX711',hexc('#1d4fa0'),0.4),'pn':mat('PN532',hexc('#b3201f'),0.4),
   'sht':mat('SHT31',hexc('#5b2f86'),0.4),'blk':mat('Black',hexc('#0c0c0d'),0.55),'steel':mat('Steel',hexc('#9a9ea3'),0.3,1.0),'glass':mat('Glass',hexc('#ffffff'),0.02),
   'fil':mat('Filament',hexc('#1f6fb5'),0.38),'fl':mat('Flange',hexc('#e9e6df'),0.5),'core':mat('Core',hexc('#b99a6b'),0.8),'desk':mat('Desk',hexc('#a9a49b'),0.65)}
g=M['glass']; g.node_tree.nodes.clear(); gb=g.node_tree.nodes.new('ShaderNodeBsdfGlass'); gb.inputs['Roughness'].default_value=0.02; gb.inputs['IOR'].default_value=1.45
go=g.node_tree.nodes.new('ShaderNodeOutputMaterial'); g.node_tree.links.new(gb.outputs['BSDF'],go.inputs['Surface'])
assign={'Body_Merged':'pla','Cap_Front':'pla','Cap_Rear':'pla','Side_Plate_R':'pla','Side_Plate_L':'pla','Sensing_Plate':'pla','Spacer_Ring':'pla','Faceplate':'pla',
        'LoadCell':'cell','HX711':'hx','Bolts':'steel','PN532':'pn','SHT31':'sht','Wires':'blk','Display_PCB':'blk','Display_Frame':'blk','Display_Glass':'glass'}
for n,k in assign.items():
    p=f'{O}/{n}.stl'
    if not os.path.exists(p): continue
    bpy.ops.wm.stl_import(filepath=p,global_scale=0.001); o=bpy.context.selected_objects[0]; o.name=n
    o.data.materials.append(M[k]); 
    if k in('pla',): 
        bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)) if hasattr(bpy.ops.object,'shade_smooth_by_angle') else None
# screen quad with UI texture
q=json.load(open(f'{O}/screen.json'))['quad']; vs=[Vector(p)*0.001 for p in q]
me=bpy.data.meshes.new('Screen'); me.from_pydata(vs,[],[(0,1,2,3)]); me.update()
uv=me.uv_layers.new(name='UV'); 
for li,(u,v) in zip(me.polygons[0].loop_indices,[(0,0),(1,0),(1,1),(0,1)]): uv.data[li].uv=(u,v)
so=bpy.data.objects.new('Screen',me); bpy.context.collection.objects.link(so)
sm=bpy.data.materials.new('Screen'); sm.use_nodes=True; nt=sm.node_tree; nt.nodes.clear()
tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(f'{O}/ui.png'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=1.6
out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(tex.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs['Emission'],out.inputs['Surface']); so.data.materials.append(sm)
# spool: axis along x, centre (0,155,138.2) mm
def cyl(name,r,h,x,mt):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=h,rotation=(0,math.pi/2,0),location=(x,0.155,0.1382)); o=bpy.context.active_object; o.name=name; o.data.materials.append(mt); bpy.ops.object.shade_smooth(); return o
cyl('FlangeL',0.100,0.003,-0.0335,M['fl']); cyl('FlangeR',0.100,0.003,0.0335,M['fl']); cyl('Filament',0.093,0.064,0,M['fil']); cyl('Core',0.028,0.068,0,M['core'])
# desk
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0.1,-0.0005)); d=bpy.context.active_object; d.data.materials.append(M['desk'])
# world + lights
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0.80,0.82,0.86,1); bg.inputs['Strength'].default_value=0.25
def area(name,loc,tgt,energy,size,col=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=col; o=bpy.data.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
    dirv=Vector(tgt)-Vector(loc); o.rotation_euler=dirv.to_track_quat('-Z','Y').to_euler()
area('Key',(-0.45,-0.55,0.65),(0,0.11,0.1),14,0.6); area('Fill',(0.6,-0.4,0.3),(0,0.11,0.1),4,0.8); area('Rim',(0.2,0.7,0.5),(0,0.11,0.1),8,0.5,(0.9,0.95,1))
cam=bpy.data.cameras.new('Cam'); cam.lens=55; co=bpy.data.objects.new('Cam',cam); bpy.context.collection.objects.link(co); sc.camera=co
views={'hero':((0.42,-0.50,0.34),(0,0.115,0.105)),'screen':((0.16,-0.17,0.17),(-0.003,0.021,0.040))}
loc,tgt=views[VIEW]; co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
if VIEW=='screen': cam.lens=50
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('rendered',OUT)

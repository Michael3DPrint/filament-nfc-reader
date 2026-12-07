# Builds the VerticalBuddy Bambu Studio 3MF (4 plates) from stl/, on the owner's saved X2D project settings (template/).
# Per-part process overrides are in PART_SETTINGS; plate names in PLATE_NAMES.
import sys, json, zipfile, numpy as np, trimesh
import os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)   # ROOT is cad/verticalbuddy
TPL=os.path.join(ROOT,'template'); STL=os.path.join(ROOT,'print','stl'); OUT=os.path.join(ROOT,'print','3mf','VerticalBuddy.3mf'); ATT=os.path.join(ROOT,'print','attach')
# Documents shown in Bambu Studio's Project tab (Auxiliaries folders)
AUX=[('Bill of Materials','BOM.pdf'),('Assembly Guide','Assembly.pdf'),('Others','Wiring.pdf')]
DOCS=os.environ.get('BV_DOCS',os.path.join(ROOT,'..','..','docs'))
RENDERS=['assembled.png','assembled_screen.png']   # cad/verticalbuddy/render/, lifelike renders of the finished build
PICTURES=['s1_base.png','s2_boards.png','s3_cell.png','s4_caps.png','s5_plates.png','s6_final.png']   # Auxiliaries/Model Pictures
from xml.sax.saxutils import escape
TODAY='2026-11-29'
PROFILE_DESC='Bambu Lab X2D, 0.4 nozzle, 0.20mm Standard, Textured PEI, Polymaker PLA Pro (select the preset after opening). Body, caps and side plates: 4 walls, 30% infill. Sensing plate: 4 walls, 40% infill, 0.12 mm layers with top ironing. Rings and top cap: 100% infill. No supports; caps have a 5 mm brim.'
import math
PLATE_PITCH=307.2   # Bambu Studio lays plates out 1.2 x bed width apart (matches the template)
def load(name,var,flip=False):
    m=trimesh.load(f'{STL}/{name}.stl')
    if flip: m.apply_transform(trimesh.transformations.rotation_matrix(flip*np.pi/2,[0,1,0]))
    lo,hi=m.bounds; m.apply_translation(-(lo+hi)/2)
    return np.array(m.vertices),np.array(m.faces),(hi[2]-lo[2])/2
_cols=math.ceil(math.sqrt(4))
PLATE_COL=[i%_cols for i in range(4)]; PLATE_ROW=[i//_cols for i in range(4)]
PLATE_NAMES=['Body','Caps','Side plates','Plate, rings, faceplate, cover']
# process overrides per part (Bambu Studio object keys). Load path and insert parts get 4 walls; no supports anywhere.
PART_SETTINGS={
 'Body_Merged':   {'wall_loops':4,'sparse_infill_density':'30%','top_shell_layers':5,'bottom_shell_layers':4,'enable_support':0},
 'Cap_Front':     {'wall_loops':4,'sparse_infill_density':'30%','enable_support':0,'brim_type':'outer_only','brim_width':5},
 'Cap_Rear':      {'wall_loops':4,'sparse_infill_density':'30%','enable_support':0,'brim_type':'outer_only','brim_width':5},
 'Side_Plate_R':  {'wall_loops':4,'sparse_infill_density':'30%','enable_support':0},
 'Side_Plate_L':  {'wall_loops':4,'sparse_infill_density':'30%','enable_support':0},
 'Sensing_Plate': {'wall_loops':4,'sparse_infill_density':'40%','top_shell_layers':6,'layer_height':0.12,'ironing_type':'top','enable_support':0},
 'Spacer_Ring':   {'wall_loops':3,'sparse_infill_density':'100%','enable_support':0},
 'Faceplate':     {'wall_loops':3,'sparse_infill_density':'100%','enable_support':0},
 'Plate_Cover':   {'wall_loops':3,'sparse_infill_density':'100%','enable_support':0}}
PLATES=[ # (part, rotation about y in quarter turns, x, y, support)
 [('Body_Merged',0,128,128,0)],
 [('Cap_Front',1,90,128,0),('Cap_Rear',1,170,128,0)],
 [('Side_Plate_R',1,80,128,0),('Side_Plate_L',-1,176,128,0)],
 [('Sensing_Plate',0,128,100,0),('Spacer_Ring',0,110,150,0),('Spacer_Ring',0,146,150,0),('Faceplate',0,128,205,0),('Plate_Cover',1,222,128,0)]]
def build(var,out):
    objs=[];res=[];build=[];cfg=[];plates=[];assem=[];k=0
    for pi,pl in enumerate(PLATES):
        inst=[]
        for name,flip,cx,cy,sup in pl:
            v,t,half=load(name,var,bool(flip)); k+=1; oc,oid=2*k-1,2*k
            X=cx+PLATE_COL[pi]*PLATE_PITCH; Y=cy-PLATE_ROW[pi]*PLATE_PITCH   # Bambu Studio grid: ceil(sqrt(n)) columns, rows go down (-y)
            vs="\n".join(f'     <vertex x="{a:.6f}" y="{b:.6f}" z="{c:.6f}"/>' for a,b,c in v)
            ts="\n".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in t)
            objs.append((f'3D/Objects/object_{k}.model',f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n  <object id="{oc}" p:UUID="{k:04d}0000-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n{vs}\n    </vertices>\n    <triangles>\n{ts}\n    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>'))
            res.append(f'  <object id="{oid}" p:UUID="{k:08d}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_{k}.model" objectid="{oc}" p:UUID="{k:04d}0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>')
            build.append(f'  <item objectid="{oid}" p:UUID="{k:08d}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {X:.5f} {Y:.5f} {half:.5f}" printable="1"/>')
            s=''.join(f'    <metadata key="{a}" value="{b}"/>\n' for a,b in PART_SETTINGS[name].items())
            cfg.append(f'  <object id="{oid}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="1"/>\n{s}    <metadata face_count="{len(t)}"/>\n    <part id="{oc}" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <mesh_stat face_count="{len(t)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>')
            inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100+k*22}"/>\n    </model_instance>')
            assem.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 {cx:.5f} {cy:.5f} {half:.5f}" offset="0 0 0" />\n   <assemble_item object_id="{oid}" volume_id="0" transform="1 0 0 0 1 0 0 0 1 0 0 0" />')
        plates.append(f'  <plate>\n    <metadata key="plater_id" value="{pi+1}"/>\n    <metadata key="plater_name" value="{PLATE_NAMES[pi]}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'+"\n".join(inst)+'\n  </plate>')
    meta=[('Application','BambuStudio-02.09.01.70'),('BambuStudio:3mfVersion','1'),('Copyright',''),('CreationDate',TODAY),
          ('Description',open(os.path.join(ATT,'description.html'),encoding='utf-8').read()),('Designer','Michael3DPrint'),('DesignerCover',''),('DesignerUserId',''),
          ('License',''),('ModificationDate',TODAY),('Origin',''),('ProfileCover',''),('ProfileDescription',PROFILE_DESC),('ProfileTitle','VerticalBuddy, Bambu X2D, PLA Pro'),
          ('Title','VerticalBuddy spool scale')]
    mx=''.join(f' <metadata name="{k}">{escape(v)}</metadata>\n' for k,v in meta)
    model=f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n{mx} <resources>\n'+"\n".join(res)+'\n </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'+"\n".join(build)+'\n </build>\n</model>'
    settings='<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'+"\n".join(cfg)+'\n'+"\n".join(plates)+'\n  <assemble>\n'+"\n".join(assem)+'\n  </assemble>\n</config>'
    d=json.load(open(f'{TPL}/Metadata/project_settings.config')); d['enable_support']='0'; d['filament_type']=['PLA']
    # Polymaker PLA Pro: 210-230 C nozzle, 30-60 C bed, 15 mm3/s max volumetric speed (Polymaker TDS and wiki). The owner's saved slot 1 had 200 C and 12 mm3/s.
    n=len(d['nozzle_temperature']); d['nozzle_temperature']=['220']*n; d['nozzle_temperature_initial_layer']=['220']*n; d['filament_max_volumetric_speed']=['15']*len(d['filament_max_volumetric_speed'])
    cut='<?xml version="1.0" encoding="utf-8"?>\n<objects>\n'+''.join(f' <object id="{2*i+1}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>\n' for i in range(k))+'</objects>'
    rels='<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'+''.join(f' <Relationship Target="/3D/Objects/object_{i+1}.model" Id="rel-{i+1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for i in range(k))+'</Relationships>'
    rr='<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        ct=open(f'{TPL}/[Content_Types].xml').read()
        if 'Extension="pdf"' not in ct: ct=ct.replace('</Types>',' <Default Extension="pdf" ContentType="application/pdf"/>\n</Types>')
        z.writestr('[Content_Types].xml',ct)
        z.writestr('_rels/.rels',rr)
        for folder,fn in AUX: z.write(os.path.join(ATT,fn),f'Auxiliaries/{folder}/{fn}')
        for fn in RENDERS: z.write(os.path.join(ROOT,'render',fn),f'Auxiliaries/Model Pictures/{fn}')
        for fn in PICTURES: z.write(os.path.join(DOCS,'images','verticalbuddy',fn),f'Auxiliaries/Model Pictures/{fn}')
        z.writestr('3D/3dmodel.model',model); z.writestr('3D/_rels/3dmodel.model.rels',rels)
        for p,c in objs: z.writestr(p,c)
        z.writestr('Metadata/model_settings.config',settings); z.writestr('Metadata/project_settings.config',json.dumps(d,indent=4))
        z.writestr('Metadata/slice_info.config',open(f'{TPL}/Metadata/slice_info.config').read())
        z.writestr('Metadata/cut_information.xml',cut); z.writestr('Metadata/filament_sequence.json',open(f'{TPL}/Metadata/filament_sequence.json').read())
os.makedirs(os.path.dirname(OUT),exist_ok=True); build('center',OUT); print('ok',OUT)

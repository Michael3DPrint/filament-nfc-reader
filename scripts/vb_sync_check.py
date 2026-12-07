#!/usr/bin/env python3
"""VerticalBuddy sync check (stdlib only). Usage, from the repository root: python3 scripts/vb_sync_check.py [write]
'write' records the manifest after a rebuild (docs, STLs, attachments, 3MF hashes). Without it, every check runs and the exit code is 1 on any failure.
A check that cannot run is reported as SKIP, never as a pass."""
import sys, os, re, json, hashlib, zipfile, glob
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIRING=os.path.join(REPO,'docs','reference','wiring-verticalbuddy.svg')
P=lambda *a: os.path.join(REPO,*a)
CAD=os.path.join(REPO,'cad','verticalbuddy')
C=lambda *a: os.path.join(CAD,*a)
H=lambda f: hashlib.sha256(open(f,'rb').read()).hexdigest()
MAN=C('sync_manifest.json')
DOCSRC=['docs/reference/bom-verticalbuddy.md','docs/builds/verticalbuddy-assembly.md','docs/builds/verticalbuddy-display-board.md','docs/reference/wiring-verticalbuddy.svg']
VBDOCS=[P(f) for f in DOCSRC if f.endswith('.md')]+[P('docs','builds','verticalbuddy.md')]+glob.glob(P('docs','design','verticalbuddy','*.md'))
ATT=['BOM.pdf','Assembly.pdf','Wiring.pdf']
def current():
    m={'docs':{f:H(P(f)) for f in DOCSRC if os.path.exists(P(f))}}
    m['stl']={os.path.basename(f):H(f) for f in sorted(glob.glob(C('print','stl','*.stl')))}
    m['attach']={a:H(C('print','attach',a)) for a in ATT if os.path.exists(C('print','attach',a))}
    m['3mf']=H(C('print','3mf','VerticalBuddy.3mf')) if os.path.exists(C('print','3mf','VerticalBuddy.3mf')) else None
    return m
if len(sys.argv)>1 and sys.argv[1]=='write':
    json.dump(current(),open(MAN,'w'),indent=1,sort_keys=True); print('manifest written'); sys.exit(0)
fails=[]; skips=[]
def ok(n): print('PASS',n)
def bad(n,d): fails.append(n); print('FAIL',n,'-',d)
def skip(n,d): skips.append(n); print('SKIP',n,'-',d)
texts=[f for f in VBDOCS+glob.glob(C('**','*'),recursive=True) if os.path.isfile(f) and f.endswith(('.md','.py','.sh','.txt')) and os.sep+'archive'+os.sep not in f and 'sync_check.py' not in f]
# 1 single version: no old version names outside the archive
hits=[(os.path.relpath(f,REPO),i+1) for f in texts for i,l in enumerate(open(f,errors='ignore')) if re.search(r'vb6|_v6\b|VerticalBuddy_v6|out_vb6',l)]
bad('1 one version only (no vb6/_v6 names outside cad/verticalbuddy/archive)',hits[:5]) if hits else ok('1 one version only')
# 2 no em dashes in documents (owner preference)
em=[os.path.relpath(f,REPO) for f in texts if '\u2014' in open(f,errors='ignore').read()]
bad('2 no em dashes',em) if em else ok('2 no em dashes')
# 3 no test counts or line numbers in docs except the ledger
docs=VBDOCS
cnt=[os.path.relpath(f,REPO) for f in docs if re.search(r'\b\d+ (pass|fail)\b|\bline \d+\b|\bcommit [0-9a-f]{7}',open(f).read())]
bad('3 no test counts, line numbers or hashes in docs',cnt) if cnt else ok('3 no test counts, line numbers or hashes in docs')
# 4 every VB id used elsewhere is in OPEN_ITEMS (open) or TASK_LEDGER (finished)
oi=open(os.path.join(REPO,'docs','OPEN_ITEMS.md')).read()+open(os.path.join(REPO,'docs','TASK_LEDGER.md')).read(); ids=set(re.findall(r'\bVB-\d+',oi))
used={m for f in docs+[os.path.join(REPO,'docs','TASK_LEDGER.md')] for m in re.findall(r'\bVB-\d+',open(f).read())}
miss=sorted(used-ids); bad('4 referenced VB ids exist in OPEN_ITEMS or TASK_LEDGER',miss) if miss else ok('4 referenced VB ids exist in OPEN_ITEMS or TASK_LEDGER')
# 5 3MF structure and names match the STL set
t=C('print','3mf','VerticalBuddy.3mf')
if not os.path.exists(t): bad('5 3MF exists','missing')
else:
    z=zipfile.ZipFile(t); n=z.namelist()
    probs=[]
    if z.testzip(): probs.append('corrupt zip')
    if len(n)!=len(set(n)): probs.append('duplicate entries')
    for a,fold in zip(ATT,['Bill of Materials','Assembly Guide','Others']):
        e=f'Auxiliaries/{fold}/{a}'
        if e not in n: probs.append('missing '+e)
        elif os.path.exists(C('print','attach',a)) and z.read(e)!=open(C('print','attach',a),'rb').read(): probs.append(e+' differs from cad/verticalbuddy/print/attach')
    ms=z.read('Metadata/model_settings.config').decode()
    names=set(re.findall(r'<metadata key="name" value="([^"]+)"/>\s*<metadata key="extruder"',ms))
    stl={os.path.basename(f)[:-4] for f in glob.glob(C('print','stl','*.stl'))}-{'Base'}
    stl2=stl
    if names!=stl2: probs.append(f'objects differ from stl/: {sorted(names^stl2)}')
    if len(re.findall(r'<plate>',ms))!=4: probs.append('plate count is not 4')
    mdl=z.read('3D/3dmodel.model').decode()
    for k in ('Title','Description','Designer','ProfileTitle','ProfileDescription'):
        mm=re.search(r'<metadata name="'+k+r'">(.*?)</metadata>',mdl,re.S)
        if not mm or not mm.group(1).strip(): probs.append('project metadata empty: '+k)
    for pic in ('assembled.png','assembled_screen.png','s1_base.png'):
        if 'Auxiliaries/Model Pictures/'+pic not in n: probs.append('missing picture '+pic)
    import math
    items=dict((a,(float(b),float(c))) for a,b,c in re.findall(r'<item objectid="(\d+)"[^>]*?transform="(?:\S+ ){9}(\S+) (\S+) \S+"',mdl))
    plates=re.findall(r'<plate>(.*?)</plate>',ms,re.S); cols=math.ceil(math.sqrt(len(plates)))
    for k,pl in enumerate(plates):
        ox,oy=(k%cols)*307.2,-(k//cols)*307.2
        for o in re.findall(r'object_id" value="(\d+)"',pl):
            x,y=items[o]
            if not (0<x-ox<256 and 0<y-oy<256): probs.append(f'object {o} is outside plate {k+1} (grid {cols} columns)')
    # parts on one plate must not overlap in plan (bounding boxes of the STL extents around each item centre)
    import struct
    def ext(path):
        d=open(path,'rb').read(); n=struct.unpack('<I',d[80:84])[0]; xs=[];ys=[]
        for i in range(n):
            v=struct.unpack('<12fH',d[84+50*i:134+50*i])
            for j in (3,6,9): xs.append(v[j]); ys.append(v[j+1])
        return max(xs)-min(xs), max(ys)-min(ys)
    names=dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"',ms))
    for k,pl in enumerate(plates):
        boxes=[]
        for o in re.findall(r'object_id" value="(\d+)"',pl):
            p=C('print','stl',names[o]+'.stl')
            if not os.path.exists(p): continue
            w,h=ext(p); x,y=items[o]; boxes.append((o,names[o],x-w/2,x+w/2,y-h/2,y+h/2))
        for i in range(len(boxes)):
            for j in range(i+1,len(boxes)):
                a,b=boxes[i],boxes[j]
                if a[2]<b[3] and b[2]<a[3] and a[4]<b[5] and b[4]<a[5]: probs.append(f'plate {k+1}: {a[1]} (object {a[0]}) overlaps {b[1]} (object {b[0]}) in plan')
    bad('5 3MF structure, attachments and object names',probs) if probs else ok('5 3MF structure, attachments and object names')
# 6 manifest: nothing changed since the last rebuild
if not os.path.exists(MAN): bad('6 manifest','missing; run: python3 scripts/vb_sync_check.py write after a rebuild')
else:
    old=json.load(open(MAN)); cur=current(); diff=[]
    for k in ('docs','stl','attach'):
        for f in set(old.get(k,{}))|set(cur[k]):
            if old.get(k,{}).get(f)!=cur[k].get(f): diff.append(f'{k}:{f}')
    for k in ('3mf',):
        if old.get(k)!=cur[k]: diff.append(k)
    bad('6 sources, STLs, attachments and 3MF match the last recorded rebuild (rebuild, then write the manifest)',diff) if diff else ok('6 sources, STLs, attachments and 3MF match the last recorded rebuild')
# 7 attachments are not older than the docs they come from (mtime, advisory)
try:
    att=min(os.path.getmtime(C('print','attach',a)) for a in ATT); src=max(os.path.getmtime(P(f)) for f in DOCSRC)
    bad('7 attachments newer than their source docs','a source doc is newer than the PDFs: rebuild attachments') if src>att+1 else ok('7 attachments newer than their source docs')
except Exception as e: skip('7 attachment age',e)
# 8 folder layout: every file is in its relative home
bad8=[]
docs_top={'PROJECT_OVERVIEW.md','OPEN_ITEMS.md','TASK_LEDGER.md','ENGINEERING_STANDARDS.md','DOCUMENTATION_GUIDE.md'}
docs_dirs={'guides','builds','reference','design','images'}
for e in os.listdir(P('docs')):
    if os.path.isdir(P('docs',e)):
        if e not in docs_dirs: bad8.append('docs/'+e)
    elif e not in docs_top and e!='.DS_Store': bad8.append('docs/'+e)
cadd={'src','print','template','render','logs','out','__pycache__'}   # out/ is git-ignored scratch for the check and render scripts
for e in os.listdir(CAD):
    full=C(e)
    if os.path.isdir(full):
        if e not in cadd: bad8.append('cad/'+e)
    elif not e.endswith(('.py','.sh')) and e!='sync_manifest.json' and e!='.DS_Store': bad8.append('cad/'+e)
for base,rel in ((P('docs'),lambda f: 'docs/'+os.path.relpath(f,P('docs'))),(CAD,lambda f: 'cad/verticalbuddy/'+os.path.relpath(f,CAD))):
    for f in glob.glob(os.path.join(base,'**','*'),recursive=True):
        r=rel(f)
        if r.startswith('cad/verticalbuddy/out/'): continue
        if os.path.isfile(f) and r.endswith(('.png','.jpg','.svg')) and not r.startswith(('docs/images/','docs/reference/','cad/verticalbuddy/render/','cad/verticalbuddy/archive/','cad/verticalbuddy/src/ref/','cad/verticalbuddy/template/')): bad8.append(r)
        if os.path.isfile(f) and r.endswith(('.stl','.3mf')) and not r.startswith(('cad/verticalbuddy/print/stl/','cad/verticalbuddy/print/3mf/','cad/verticalbuddy/archive/','cad/verticalbuddy/src/ref/')): bad8.append(r)
absp=[os.path.relpath(f,REPO) for f in texts if f.endswith(('.py','.sh')) and re.search(r'/home/claude|/Users/',open(f,errors='ignore').read())]
bad('8 folder layout: no loose files',bad8[:8]) if bad8 else ok('8 folder layout: no loose files')
bad('9 no absolute paths in scripts',absp) if absp else ok('9 no absolute paths in scripts')
print(f'\n{len(fails)} failed, {len(skips)} skipped')
sys.exit(1 if fails else 0)

#!/usr/bin/env python3
"""Builds the documents embedded in the 3MF from docs/: attach/BOM.pdf, Assembly.pdf, Wiring.pdf and attach/description.html
(the Project tab description). Needs pandoc and wkhtmltopdf. Set BV_DOCS to override the repository's docs/ folder, BV_WIRING for the wiring diagram (default: the repository's docs/reference/wiring-verticalbuddy.svg)."""
import os, re, subprocess, tempfile, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)   # ROOT is cad/verticalbuddy
DOCS=os.environ.get('BV_DOCS',os.path.join(ROOT,'..','..','docs')); WIRING=os.environ.get('BV_WIRING',os.path.join(DOCS,'reference','wiring-verticalbuddy.svg')); OUT=os.path.join(ROOT,'print','attach')
CSS="body{font-family:Helvetica,Arial,sans-serif;font-size:11pt;margin:0 10px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:3px 5px;font-size:9.5pt;vertical-align:top}img{max-width:100%}code{font-size:9pt}h1{font-size:20pt}h2{font-size:15pt;margin-top:18px}"
s=open(os.path.join(DOCS,'builds','verticalbuddy-assembly.md')).read()
i=s.index('## Part A'); j=s.index('## Part B')
wiring_body=s[i:j]; assembly=(s[:i]+s[j:])
w=tempfile.mkdtemp(); os.makedirs(f'{w}/docs/images'); os.makedirs(f'{w}/firmware')
for f in os.listdir(os.path.join(DOCS,'images','verticalbuddy')): shutil.copy(os.path.join(DOCS,'images','verticalbuddy',f),f'{w}/docs/images/')
shutil.copy(WIRING,f'{w}/firmware/wiring-diagram.svg')
open(f'{w}/style.css','w').write(CSS)
open(f'{w}/bom.md','w').write(open(os.path.join(DOCS,'reference','bom-verticalbuddy.md')).read())
open(f'{w}/assembly.md','w').write(assembly.replace('(../images/verticalbuddy/','(docs/images/'))
open(f'{w}/wiring.md','w').write("# VerticalBuddy wiring\n\n![Wiring diagram](firmware/wiring-diagram.svg)\n\nThe diagram shows the display board's I2C socket P4, the PN532, the optional HX711 and the SHT31. Wire colors are only for reading it.\n\n"+wiring_body+"\n\n---\n\n"+open(os.path.join(DOCS,'builds','verticalbuddy-display-board.md')).read())
os.makedirs(OUT,exist_ok=True)
for n,t in (('bom','BOM'),('assembly','Assembly'),('wiring','Wiring')):
    subprocess.run(['pandoc',f'{w}/{n}.md','-s','--metadata',f'pagetitle=VerticalBuddy {n}','--css',f'{w}/style.css','--embed-resources',f'--resource-path={w}','-o',f'{w}/{n}.html'],check=True,cwd=w,capture_output=True)
    subprocess.run(['wkhtmltopdf','--enable-local-file-access','-q','-s','Letter','-T','14mm','-B','14mm','-L','12mm','-R','12mm',f'{w}/{n}.html',f'{OUT}/{t}.pdf'],check=False,capture_output=True)
# Project-tab description: text only (no images), BOM, assembly summary and wiring summary
def frag(md): 
    md=re.sub(r'!\[[^\]]*\]\([^)]*\)','',md)
    return subprocess.run(['pandoc','-f','markdown','-t','html'],input=md,capture_output=True,text=True,check=True).stdout
body="<p>Spool scale and SHT31 add-on for the filament NFC reader. The full BOM, assembly guide and wiring guide are attached (Bill of Materials, Assembly Guide and Others).</p>"
body+="<h2>Bill of materials</h2>"+frag(open(os.path.join(DOCS,'reference','bom-verticalbuddy.md')).read().split('\n',1)[1])
body+="<h2>Wiring</h2>"+frag(wiring_body.split('\n',1)[1])
body+="<h2>Assembly</h2>"+frag(assembly.split('\n',1)[1])
open(f'{OUT}/description.html','w').write(body)
shutil.rmtree(w); print('attachments built')

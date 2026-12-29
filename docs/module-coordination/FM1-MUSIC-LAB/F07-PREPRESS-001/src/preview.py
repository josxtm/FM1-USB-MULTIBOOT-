"""Generate representative PNG proofs from the exact unscaled drawing. No PDF output.
Inkscape native SVG renderer; actual text boxes queried. No browser claim."""
import prepress as p
from reportlab.graphics import renderSVG
from pathlib import Path
import json,re,os,subprocess,xml.etree.ElementTree as ET,concurrent.futures
ROOT=p.R
selected={'C01','C07','G02-03','G05-01','G07-04','G09-02','G11-01','G13-06','G14-05'}
report={};selected_pages=[]
for mode in ['TABLET','PHONE']:
 for l in p.source_lessons():
  pages=p.make_pages(l,mode)
  report[mode+'-'+l['id']]=[{'style':q['style'],'items':q['items'],'audio_links':len(q['links'])} for q in pages]
  if l['id'] in selected:
   for j,q in enumerate(pages,1):
    if any(v['type']=='figure' for v in q['items']) or j==1:
     selected_pages.append((mode,l['id'],j,q))
out=ROOT/'previews';out.mkdir(exist_ok=True)
for old in out.glob('*.svg'):old.unlink()
for old in out.glob('*.png'):old.unlink()
tasks=[]
for mode,id,j,q in selected_pages:
 w,h=q['drawing'].width,q['drawing'].height
 svg=renderSVG.drawToString(q['drawing']);svg=svg[svg.index('<svg'):]
 svg=svg.replace('fill: None','fill: none').replace('font-family: Body','font-family: Noto Sans').replace('font-family: Bold','font-family: Noto Sans; font-weight: bold').replace('font-family: Title','font-family: Noto Serif; font-weight: bold')
 idx=[0]
 def ident(m):
  idx[0]+=1;return '<text id="tx'+str(idx[0])+'"'+m.group(1)
 svg=re.sub(r'<text(\s)',ident,svg)
 file=out/f'{mode}-{id}-{j}.svg';file.write_text(svg);tasks.append((file,w,h))
def render(task):
 file,w,h=task;png=file.with_suffix('.png');env={**os.environ,'XDG_CONFIG_HOME':str(ROOT/'evidence'/'ink-config')}
 subprocess.run(['inkscape',str(file),'--export-type=png','--export-filename='+str(png),'--export-area-page'],env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 raw=subprocess.check_output(['inkscape',str(file),'--query-all'],env=env,stderr=subprocess.DEVNULL,text=True)
 boxes=[];bad=[]
 for line in raw.splitlines():
  a=line.split(',')
  if len(a)!=5 or not a[0].startswith('tx'):continue
  name,x,y,wx,hy=a;x,y,wx,hy=map(float,[x,y,wx,hy]);boxes.append([name,x,y,wx,hy])
  if min(x,y)<-.5 or x+wx>w+.5 or y+hy>h+.5:bad.append([name,x,y,wx,hy])
 overlaps=[]
 for i,(id,x,y,wx,hy) in enumerate(boxes):
  for jd,u,v,wu,hv in boxes[i+1:]:
   ix=min(x+wx,u+wu)-max(x,u);iy=min(y+hy,v+hv)-max(y,v)
   if ix>2 and iy>2:overlaps.append([id,jd,round(ix,1),round(iy,1)])
 return {'file':png.name,'size':[w,h],'text_boxes':len(boxes),'outside':bad,'overlaps':overlaps}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:checks=list(ex.map(render,tasks))
(ROOT/'evidence'/'LAYOUT-PLAN.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(ROOT/'evidence'/'VECTOR-PROOFS.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
bad=[q for q in checks if q['outside'] or q['overlaps']]
print('planned lessons',len(report),'proofs',len(checks),'flagged',len(bad));print(json.dumps(bad[:10],ensure_ascii=False))

"""Render only representative changed resource cards; no PDF."""
import prepress as p, subprocess, json
from reportlab.graphics import renderSVG
from PIL import Image,ImageOps,ImageDraw
E=p.R/'evidence'/'preview';E.mkdir(exist_ok=True)
ls={l['id']:l for l in p.source_lessons()}
rows=[]
for mode in ['TABLET','PHONE']:
 for id in ['G02-05','G07-04','G04-04','G09-02','G15-05']:
  for j,q in enumerate(p.make_pages(ls[id],mode)):
   if j and not q['links'] and id not in ['G02-05','G15-05']:continue
   name=f'{mode}-{id}-{j+1}';svg=E/(name+'.svg');png=E/(name+'.png')
   renderSVG.drawToFile(q['drawing'],str(svg))
   # ReportLab SVG backend serializes PolyLine fill as capitalized Python None; invalid CSS can show black fill in Inkscape. Correct preview serialization only.
   svg.write_text(svg.read_text().replace('fill: None;', 'fill: none;'))
   subprocess.run(['inkscape',str(svg),'--export-filename='+str(png),'--export-width='+str(int(q['drawing'].width*1.5))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   rows.append({'mode':mode,'id':id,'page_fragment':j+1,'png':png.name,'links':len(q['links'])})
for mode in ['TABLET','PHONE']:
 r=[x for x in rows if x['mode']==mode];w,h=(400,250) if mode=='TABLET' else (230,499)
 sheet=Image.new('RGB',(w*3,(h+24)*((len(r)+2)//3)),(230,230,230));d=ImageDraw.Draw(sheet)
 for n,x in enumerate(r):
  im=Image.open(E/x['png']).convert('RGB');im.thumbnail((w,h));xx=n%3*w;yy=n//3*(h+24)
  sheet.paste(im,(xx+(w-im.width)//2,yy));d.text((xx+5,yy+h+2),x['png'],fill='black')
 sheet.save(E/f'CONTACT-{mode}.jpg',quality=90)
(E/'PREVIEW-RECEIPTS.json').write_text(json.dumps(rows,indent=2));print(len(rows),'native previews')

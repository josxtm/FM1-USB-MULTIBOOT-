"""Audit actual R2 PDFs; all pages rendered; original audio reused, never rendered."""
import fitz, json, os, re, hashlib, ctypes as ct, collections, math
from pathlib import Path
from PIL import Image,ImageDraw
import prepress as pp
import build_book as book
from pypdf import PdfReader
R=pp.R;QA=R/'future-qa';OUT=R/'future-out'
zbar=ct.CDLL('libzbar.so.0')
for name,args,ret in [('zbar_image_scanner_create',[],ct.c_void_p),('zbar_image_create',[],ct.c_void_p),('zbar_image_set_format',[ct.c_void_p,ct.c_ulong],None),('zbar_image_set_size',[ct.c_void_p,ct.c_uint,ct.c_uint],None),('zbar_image_set_data',[ct.c_void_p,ct.c_void_p,ct.c_ulong,ct.c_void_p],None),('zbar_scan_image',[ct.c_void_p,ct.c_void_p],ct.c_int),('zbar_image_first_symbol',[ct.c_void_p],ct.c_void_p),('zbar_symbol_get_data',[ct.c_void_p],ct.c_char_p),('zbar_image_destroy',[ct.c_void_p],None),('zbar_image_scanner_destroy',[ct.c_void_p],None)]:
 fn=getattr(zbar,name);fn.argtypes=args;fn.restype=ret
def decode(px):
 data=ct.create_string_buffer(px.samples);sc=zbar.zbar_image_scanner_create();mg=zbar.zbar_image_create()
 zbar.zbar_image_set_format(mg,int.from_bytes(b'Y800','little'));zbar.zbar_image_set_size(mg,px.width,px.height);zbar.zbar_image_set_data(mg,ct.cast(data,ct.c_void_p),len(px.samples),None)
 n=zbar.zbar_scan_image(sc,mg);sym=zbar.zbar_image_first_symbol(mg)
 v=zbar.zbar_symbol_get_data(sym).decode() if sym else None
 zbar.zbar_image_destroy(mg);zbar.zbar_image_scanner_destroy(sc)
 return n,v
def normalize(s):
 return re.sub(r'\s+','',s.replace('**','').replace('\u00ad',''))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=pp.registry_matrix();assert len(M)==86 and len(pp.A)==68
prev=json.load(open(R/'evidence/MATRIZ-CORRESPONDENCIA-R2.json'))
assert [(x['id'],x['kind'],x['key'],x['audio_state'],x['audio']) for x in M]==[(x['id'],x['kind'],x['key'],x['audio_state'],x['audio']) for x in prev]
# Pinned input data unchanged; permits targeted corrected typography, phrasing, layouts.
assert all(sha(R/'inputs'/n)==sha(R.parent/'f07r2/inputs'/n) for n in ['project.json','audio-manifest.json','AUDIO-DELTA-LESSONS.json','FUNDAMENTOS-COMUNES-V1.0.md'])
summary={};issues=[];maps={}
for mode in ('TABLET','PHONE'):
 ph=mode=='PHONE';W,H=(390,844) if ph else (800,500);minfont=12 if ph else 11
 m=json.load(open(QA/(mode+'-map.json')));d=fitz.open(OUT/m['pdf']);ids={p:k for k,p in m['pages'].items()};n=len(d)
 assert n==len(ids) and all(tuple(p.rect[2:])==(W,H) for p in d)
 models=book.model(mode);assert [x['id'] for x in models]==[ids[i+1] for i in range(n)]
 pagesmap=QA/'renders'/mode;pagesmap.mkdir(parents=True,exist_ok=True)
 reader=PdfReader(str(OUT/m['pdf']));refpages={p.indirect_reference.idnum:i+1 for i,p in enumerate(reader.pages)}
 glyph=[];overflow=[];small=[];overlap=[];missing=[];links=0;internal=0;external=0;audlinks=0
 rawtexts={};page_spans={}
 for i,(page,model) in enumerate(zip(d,models),1):
  rawtexts[i]=page.get_text(sort=False)
  spans=[s for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if s['text'].strip()]
  page_spans[i]=spans
  for s in spans:
   a=fitz.Rect(s['bbox']);t=s['text'];sz=s['size']
   if not page.rect.contains(a):overflow.append((i,t,tuple(a)))
   if '\ufffd' in t or '\x00' in t: glyph.append((i,repr(t)))
   if sz<minfont-.01:
    # small adornments only: page number, masthead, footer link, cover lettering.
    deco=(t.startswith(('FM1 MUSIC LAB','Índice','ÍNDICE','01 /','EDICIÓN','RITMO /')) or re.fullmatch(r'\d{3}\s*/\s*\d{3}',t))
    if not deco:small.append((i,model['id'],round(sz,2),t))
  # Actual text bbox collision (ignore separate adjacent font runs and same-line boundary).
  for j,s in enumerate(spans):
   a=fitz.Rect(s['bbox'])
   for t in spans[j+1:]:
    b=fitz.Rect(t['bbox']);r=a&b
    if r.width>2 and r.height>4 and r.get_area()/min(a.get_area(),b.get_area())>.14:
     overlap.append((i,model['id'],s['text'][:55],t['text'][:55],round(r.get_area()/min(a.get_area(),b.get_area()),3)))
  if model['kind']=='prepress':
   # Check every drawn selectable line/figure label including fallback symbols, against the actual PDF.
   def strings(o):
    from reportlab.graphics.shapes import String
    if isinstance(o,String):yield o.text
    for v in getattr(o,'contents',[]):yield from strings(v)
   actual=normalize(rawtexts[i])
   for t in strings(model['drawing']):
    if normalize(t) and normalize(t) not in actual:missing.append((i,model['id'],t))
  for l in page.get_links():
   links+=1
   r=l['from'];assert page.rect.contains(r),(mode,i,'link bounds',r)
   if l['kind']==fitz.LINK_GOTO:
    internal+=1;assert 0<=l['page']<n
   elif l['kind']==fitz.LINK_NAMED and str(l.get('page','')).isdigit() and l.get('view')=='Fit':
    internal+=1;assert 1<=int(l['page'])<=n
    # ReportLab /Dest array uses indirect page refs and /Fit; PyMuPDF represents it as LINK_NAMED.
    actual=[]
    for ann in reader.pages[i-1].get('/Annots',[]):
     a=ann.get_object();dest=a.get('/Dest');
     if dest and hasattr(dest[0],'idnum'):actual.append(refpages[dest[0].idnum])
    assert int(l['page']) in actual,(mode,i,l,actual)
   elif l['kind']==fitz.LINK_URI:
    external+=1;assert l['uri'].startswith('https://'),(mode,i,l)
    if l['uri'] in {a['drive']['url'] for a in pp.A.values()}:audlinks+=1
   else:issues.append((mode,i,'unexpected link kind',l))
  # render EVERY actual page (RGB, original full logical width, not source SVG)
  if not (pagesmap/f'{i:03}.png').exists() or (pagesmap/f'{i:03}.png').stat().st_mtime < (OUT/m['pdf']).stat().st_mtime:
   pix=page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False)
   pix.save(pagesmap/f'{i:03}.png')
 # whole-document logical content: line text checked above; exact requested body/exercise/diagnostic across fragments
 def subseq(src,t):
  a=normalize(src)
  return not a or a in normalize(t)
 # page headers/footers can interrupt paragraphs, so assemble actual lines by stripping known navigation strings.
 # For source parity, check each wrapped line from actual drawing already ensured; source completeness via exact model body and tokens.
 lesson_ids=[x['id'] for x in pp.source_lessons()];assert all(k in m['pages'] for k in lesson_ids)
 qrc=[];qr_fail=[]
 for q in m['qrs']:
  i=q['page'];page=d[i-1];x,y,x2,y2=q['qrbox'];rect=fitz.Rect(x,H-y2,x2,H-y)
  # render actual PDF crop, including entire 4-module quiet zone.
  pix=page.get_pixmap(matrix=fitz.Matrix(4,4),clip=rect,colorspace=fitz.csGRAY,alpha=False)
  n0,v=decode(pix)
  if n0!=1 or v!=q['url']:
   pix=page.get_pixmap(matrix=fitz.Matrix(7,7),clip=rect,colorspace=fitz.csGRAY,alpha=False)
   n0,v=decode(pix)
  target=[l for l in page.get_links() if l['kind']==fitz.LINK_URI and l['uri']==q['url'] and (l['from'] & rect).get_area()>0]
  assert q['url']==pp.A[q['id']]['drive']['url']
  if n0!=1 or v!=q['url'] or not target or q['id'] not in rawtexts[i]:qr_fail.append((i,q['id'],n0, bool(v==q['url']),bool(target),q['id'] in rawtexts[i]))
  qrc.append({'page':i,'audio':q['id'],'section':q['section'],'target_sha256':hashlib.sha256(q['url'].encode()).hexdigest(),'mp3_sha256':pp.A[q['id']]['mp3']['sha256'],'decode':n0==1 and v==q['url'],'link':bool(target)})
 assert len({q['id'] for q in m['qrs'] if q['section']=='library'})==68
 lesson_links=collections.defaultdict(list)
 for q in m['qrs']:
  if q['section']=='lesson':
   l=ids[q['page']].split('-F07-')[0];lesson_links[l].append(q['id'])
 for l in pp.source_lessons():
  assert collections.Counter(lesson_links[l['id']])==collections.Counter(pp.RULES[l['id']]['audio']),(mode,l['id'],lesson_links[l['id']])
 # all 17 chapter outline destinations, four distinct routes, glossary and sources.
 toc=d.get_toc();assert all(chname in [q[1] for q in toc] for chname in book.CHAPTERS.values())
 assert len([l for l in d[m['pages']['ROUTES']-1].get_links() if l['kind'] in (fitz.LINK_GOTO,fitz.LINK_NAMED)])>=5
 # actual contents in both editions, IDs & chapter mapping.
 maps[mode]={'lesson_ids':lesson_ids,'lesson_audio':dict(lesson_links),'audio_library':sorted({q['id'] for q in m['qrs'] if q['section']=='library'}),'chapters':list(book.CHAPTERS),'glossary':len(book.GLO),'sources':len(book.SOURCES)}
 # contact sheets: full-width logical visual check, separate high-res originals available.
 cols=4 if ph else 3;rows=4 if ph else 5;tw=195 if ph else 320;th=round(tw*H/W);per=cols*rows
 sheets=QA/'contacts';sheets.mkdir(exist_ok=True)
 for start in range(1,len(d)+1,per):
  end=min(len(d),start+per-1);sheet=Image.new('RGB',(cols*tw,math.ceil((end-start+1)/cols)*(th+22)),(222,224,220));draw=ImageDraw.Draw(sheet)
  for j,i in enumerate(range(start,end+1)):
   im=Image.open(pagesmap/f'{i:03}.png');im.thumbnail((tw,th));x=j%cols*tw;y=j//cols*(th+22);sheet.paste(im,(x,y));draw.text((x+4,y+th+3),f'{i:03} {ids[i]}',fill='black')
  sheet.save(sheets/f'{mode}-{start:03}-{end:03}.jpg',quality=90)
 data={'pages':len(d),'dimensions':[W,H],'bytes':(OUT/m['pdf']).stat().st_size,'sha256':sha(OUT/m['pdf']),'links':links,'internal_links':internal,'external_links':external,'audio_links':audlinks,'qr_total':len(qrc),'qr_actual_pass':sum(q['decode'] and q['link'] for q in qrc),'qr_unique_resources':len({q['audio'] for q in qrc}),'bookmarks':len(toc),'logical_lessons':len(lesson_ids),'rendered_pages':len(list(pagesmap.glob('*.png'))),'technical_font_min':minfont,'glyph_errors':glyph,'text_overflow':overflow,'small_content':small,'overlap_candidates':overlap,'missing_drawing_strings':missing,'qr_fail':qr_fail}
 (QA/(mode+'-FINAL-QR-PRIVATE.json')).write_text(json.dumps(qrc,ensure_ascii=False,indent=2))
 (QA/(mode+'-FINAL-QA.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2));summary[mode]=data
 print(mode,{k:v for k,v in data.items() if not isinstance(v,list)},'issues',{k:len(data[k]) for k in ['glyph_errors','text_overflow','small_content','overlap_candidates','missing_drawing_strings','qr_fail']},flush=True)
 for k in ['glyph_errors','text_overflow','small_content','overlap_candidates','missing_drawing_strings','qr_fail']:
  if data[k]: print(k,data[k][:15],flush=True)
assert maps['TABLET']==maps['PHONE'], 'parity mismatch'
(QA/'FINAL-PARITY.json').write_text(json.dumps(maps,ensure_ascii=False,indent=2))
(QA/'FINAL-QA-SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
assert not issues,issues

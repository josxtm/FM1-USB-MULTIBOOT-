"""Differential checks only, no audio rendering or PDF creation."""
import prepress as p,build_book as book
from pathlib import Path
import json,csv,hashlib,zipfile,collections,math
from reportlab.graphics.shapes import String,Group,Drawing
from reportlab.pdfbase import pdfmetrics
R=p.R;F06=R.parent/'f06';E=R/'evidence'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
M=p.registry_matrix()
assert len(M)==86 and len({q['id'] for q in M})==86
assert len([q for q in M if q['id'].startswith('C')])==10
assert len([q for q in M if q['id'].startswith('G')])==76
assert all(q['audio_note'] and q['exercise'] and q['diagnostic'] and q['key'] and q['graph_source'] for q in M)
assert {id for q in M for id in q['audio']}==set(p.A)
# Key differential assertions.
a,b=p.groups('leadAB');diff=[(i,k) for i,(x,y) in enumerate(zip(a['events'],b['events'])) for k in x if x[k]!=y[k]]
assert diff==[(1,'duration_ticks')]
assert [e['duration_ticks'] for e in a['events']]==[360,480] and [e['duration_ticks'] for e in b['events']]==[360,240]
assert [round(x*60000/(126*960),2) for x in [360,480,240]]==[178.57,238.10,119.05]
assert [q['events'][0]['note_midi'] for q in p.groups('bass5')]==[36,32,39,34]
a,b=p.groups('hatAB')
assert next(q for q in a['events'] if q['role']=='hat' and q['step']==7)['velocity']==70
assert next(q for q in b['events'] if q['role']=='hat' and q['step']==7)['velocity']==50
f=next(q for q in b['events'] if q['role']=='hat' and q['step']==16)
assert p.localize(f,15)==3629 and f['velocity']==42
a,b,c=p.groups('returnAB');assert [q for q in a['events'] if q['step']<13]==b['events'];assert all(q['step']>=13 for q in a['events'] if q not in b['events']);assert c['events']==p.ev(33,['kick'])
assert '450/600/900/450' in p.RULES['G09-02']['title']
assert p.RULES['G07-04']['audio_state']=='NEW_AUDIO'
assert p.A['AU-G-LEAD']['recipe']['notes']==[60,67]
assert p.A['AU-C01-A']['recipe']['signal_spec']['frequencies_hz']==[220,440]
# Full immutable R1 hash and original 39 fallback pages per profile. No PDF generation.
basepins=(E/'R1-PINS.txt').read_text().splitlines()
for line in basepins:
 h,n=line.split(maxsplit=1);assert sha(R.parent/n)==h
old=json.load(open(E/'R1-39-GRAPH-PAGES.json'));assert collections.Counter(q['mode'] for q in old)=={'TABLET':39,'PHONE':39}
for q in old:q['replacement']=p.RULES[q['lesson']]['kind']+':'+p.RULES[q['lesson']]['key'];q['status']='explicit replacement, not assumed every legacy schema inaccurate'
(E/'R1-39-GRAPH-PAGES.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
# Layout source—not PDF. Entire 86×2 + 2 measurement lessons per edition.
layouts={};minfont={};maxwhite={};sparse={};link_records=[]
def strings(o):
 if isinstance(o,String):yield o
 for c in getattr(o,'contents',[]):yield from strings(c)
for mode in ['TABLET','PHONE']:
 fs=11 if mode=='TABLET' else 12; n=0; style=collections.Counter();sparse[mode]=0
 for l in p.source_lessons()+p.measure_lessons():
  pages=p.make_pages(l,mode) if l['id'] not in ['MED-01','MED-02'] else p.make_measure_pages(l,mode)
  style[pages[0]['style']]+=1
  for i,q in enumerate(pages):
   d=q['drawing'];n+=1
   assert d.width==(800 if mode=='TABLET' else 390)
   b=d.getBounds();assert b[0]>=-.8 and b[1]>=-.8 and b[2]<=d.width+.8 and b[3]<=d.height+.8,(l['id'],mode,b)
   for box in q['items']:
    x,y,x2,y2=box['box'];assert x>=0 and y>=33.5 and x2<=d.width and y2<=d.height and box['min_font']>=fs,(l['id'],box)
   for t in strings(d):
    # fm1 masthead/footer not technical labels; all other text >= min.
    if t.text.startswith('FM1 MUSIC LAB') or t.text.startswith('Índice ·'):continue
    assert t.fontSize>=fs,(l['id'],mode,t.text,t.fontSize)
   assert q['items'],(l['id'],mode,i)
   frac=sum((x['box'][2]-x['box'][0])*(x['box'][3]-x['box'][1]) for x in q['items'])/(d.width*(d.height-100))
   if frac<.18:sparse[mode]+=1
   for link in q['links']:
    assert link['url']==p.A[link['id']]['drive']['url']
    link_records.append({'mode':mode,'lesson':l['id'],'page_fragment':i+1,'audio':link['id']})
 layouts[mode]={'lesson_pages_planned':n,'types':dict(style),'technical_font_min':fs,'body_font':13 if mode=='TABLET' else 14,'small_tail_pages_heuristic':sparse[mode]}
 model=book.model(mode);assert len({x['id'] for x in model})==len(model);layouts[mode]['total_model_pages_not_generated']=len(model)
# QR and original audio readback.
assert len(json.load(open(E/'DRIVE-MP3-READBACK.json')))==37
for f in json.load(open(E/'DRIVE-MP3-READBACK.json')):
 assert f['pass'] and f['sha256']==p.A[f['id']]['mp3']['sha256']
 a=p.A[f['id']];raw=(R/'readback'/a['mp3']['name']).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==a['mp3']['sha256']
 matches=[]
 for path in F06.joinpath('out').glob('*.zip'):
  with zipfile.ZipFile(path) as z:
   for name in z.namelist():
    if name.endswith('/'+a['mp3']['name']):matches.append(z.read(name))
 assert len(matches)==1 and matches[0]==raw,(f['id'],len(matches))
for mode in ['TABLET','PHONE']:
 assert len(json.load(open(E/(mode+'-QR-RECONCILIATION.json'))))==91
# Actual build gate (not even a partial PDF).
for func in [book.render,book._future_render_after_separate_authorization]:
 try:func('TABLET')
 except RuntimeError as err:assert 'F07' in str(err)
 else:raise AssertionError('build not gated')
assert not list(R.rglob('*.pdf'))
# Output matrix; public version excludes private source audio links and full original musical data.
(E/'MATRIZ-CORRESPONDENCIA.json').write_text(json.dumps(M,ensure_ascii=False,indent=2))
with (E/'MATRIZ-CORRESPONDENCIA.csv').open('w',newline='') as f:
 cols=['id','title','body','graph_id','graph_source','kind','key','audio','audio_state','audio_note','exercise','diagnostic','source_text_sha256','pending_audio_or_validation']
 w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
 for q in M:w.writerow({**q,'audio':';'.join(q['audio'])})
(E/'AU-G-LEAD-GATE-AB-PENDING.json').write_text(json.dumps(p.recipe_pending(),ensure_ascii=False,indent=2))
(E/'NEW-LINK-PLAN.json').write_text(json.dumps(link_records,indent=2))
states=collections.Counter(q['audio_state'] for q in M)
summary={'scope':'F07 sources/preflight only, no PDF or audio generation','lessons':86,'common':10,'genre':76,'legacy_fallback_reviewed':78,'audio_semantics':dict(states),'new_readback':37,'zip_mp3_byte_match':37,'old_qr_label_link_reconciled':182,'old_qr_decode':'F06 archived checks, not new decode','layouts':layouts,'new_link_plan_count':len(link_records),'human_listening':'NOT_EXECUTED','C04':'BLOCKED_TIMESTAMP','C05':'PARTIAL_SEMANTIC_AUDIO','build':'NO_GO_PDF_REBUILD','F08':'NOT_AUTHORIZED'}
(E/'QA-PREFLIGHT.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))

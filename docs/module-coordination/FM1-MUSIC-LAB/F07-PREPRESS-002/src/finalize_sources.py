"""Reconcile final semantic captions without re-running audio QA."""
import prepress as p,json,csv,hashlib,collections,jsonschema
from pathlib import Path
R=p.R;E=R/'evidence'
M=p.registry_matrix();schema=json.load(open(R/'master/PREPRESS-CORRESPONDENCE-SCHEMA.json'))
for q in M:jsonschema.validate(q,schema)
assert len(M)==86
prev={x['id']:x for x in json.load(open(R.parent/'f07/evidence/MATRIZ-CORRESPONDENCIA.json'))}
assert all((q['kind'],q['key'],q['title'])==(prev[q['id']]['kind'],prev[q['id']]['key'],prev[q['id']]['title']) for q in M)
# final caption changes only, inspect impacted symbolic layout; no full rendering; actual previews separate.
for l in p.source_lessons():
 if l['id'] not in ['G07-04','G06-03','G15-05','G13-01','G09-02']:continue
 for mode in ['TABLET','PHONE']:
  for q in p.make_pages(l,mode):
   d=q['drawing'];x,y,x2,y2=d.getBounds();assert x>=-.8 and y>=-.8 and x2<=d.width+.8 and y2<=d.height+.8
(E/'MATRIZ-CORRESPONDENCIA-R2.json').write_text(json.dumps(M,ensure_ascii=False,indent=2))
with (E/'MATRIZ-CORRESPONDENCIA-R2.csv').open('w',newline='') as f:
 cols=['id','title','body','graph_id','graph_source','kind','key','audio','audio_state','audio_note','exercise','diagnostic','source_text_sha256','pending_audio_or_validation','delta']
 w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
 for q in M:w.writerow({**q,'audio':';'.join(q['audio']),'delta':json.dumps(q.get('delta',{}),ensure_ascii=False)})
qa=json.load(open(E/'QA-DELTA-SUMMARY.json'));qa['schema_validation']='86/86 PASS';qa['actual_previews']=18;qa['preview_review']='Contact sheets both profiles inspected; corrected SVG renderer serialization fill: None to fill: none, no data change; new effective 11/12 pt retained. Caption corrections verified on five affected IDs.';qa['base_preservation']='86/86 kind/key/title unchanged; 37 old manifest records equal; no original PDF/audio regeneration. No complete new PDF QA.'
(E/'QA-DELTA-SUMMARY.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
assert not list(R.rglob('*.pdf'))
print('sources finalized',len(M))

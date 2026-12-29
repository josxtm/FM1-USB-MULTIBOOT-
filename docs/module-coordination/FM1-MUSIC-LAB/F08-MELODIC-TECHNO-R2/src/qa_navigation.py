"""Exact destination validation, not only link count."""
import fitz,json
import build_book as b
from pathlib import Path
R=b.R;QA=b.QA;OUT=b.OUT
result={}
for mode in ('TABLET','PHONE'):
 m=json.load(open(QA/(mode+'-map.json')));d=fitz.open(OUT/m['pdf']);pages=m['pages'];chap=m['chapters'];models=b.model(mode)
 def dest(l):
  if l['kind']==fitz.LINK_GOTO:return l['page']+1
  if l['kind']==fitz.LINK_NAMED and str(l.get('page','')).isdigit():return int(l['page'])
  raise ValueError(l)
 def ck(pg,expected):
  actual=[dest(x) for x in d[pg-1].get_links() if x['kind'] in (fitz.LINK_GOTO,fitz.LINK_NAMED)]
  assert actual==[pages[x] for x in expected],(mode,pg,actual,expected)
 for i,p in enumerate(models,1):
  typ=p['kind'];expected=[] if typ=='cover' else ['INDEX']
  if typ=='route':expected += [chap['00'],chap['13'],'TERMS',chap['14']]
  if typ=='toc':
   rows=list(b.CHAPTERS.items());rows=rows[p['part']*10:(p['part']+1)*10] if mode=='PHONE' else rows
   expected += [chap[ch] for ch,_ in rows] + ['ROUTES','GLOSARIO','FUENTES','AUDIOS','REPASO','TERMS']
  if typ=='review':expected += [chap[ch] for ch,*_ in p['rows']]
  if typ=='terms':expected += ['C01','C02','C03','C04','C05','C06','C07','C08','C09','C10',chap['04'],chap['05'],chap['06'],chap['07'],chap['08'],chap['12'],chap['13'],chap['14'],chap['15'],'MED-01']
  if typ=='end':expected += ['C01',chap['13'],chap['14'],'AUDIOS']
  ck(i,expected)
  if typ=='sources':
   assert [x['uri'] for x in d[i-1].get_links() if x['kind']==fitz.LINK_URI]==[q[3] for q in p['rows']]
  if typ=='audindex':
   assert [x['uri'] for x in d[i-1].get_links() if x['kind']==fitz.LINK_URI]==[q['drive']['url'] for q in p['rows']]
  if typ=='prepress':
   assert [x['uri'] for x in d[i-1].get_links() if x['kind']==fitz.LINK_URI]==[q['url'] for q in p['links']]
 toc={q[1]:q[2] for q in d.get_toc()}
 assert all(toc[name]==pages[chap[ch]] for ch,name in b.CHAPTERS.items())
 result[mode]={'all_page_internal_destinations_exact':True,'chapter_bookmarks':17,'four_route_destinations_exact':True,'all_source_and_audio_uris_exact':True,'glossary_entries':len(b.GLO),'sources':len(b.SOURCES),'chapters':len(b.CHAPTERS)}
(QA/'FINAL-NAVIGATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(result)

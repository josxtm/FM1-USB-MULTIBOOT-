"""Objective checks on differential resources; never writes PDF."""
from pathlib import Path
import json,csv,hashlib,collections,subprocess,math,ctypes as ct,os
import numpy as np
from scipy.io import wavfile
from PIL import Image
from reportlab.graphics.shapes import Drawing,Group,String
from reportlab.graphics.barcode import qr
from reportlab.graphics import renderSVG
import prepress as p
R=p.R;E=R/'evidence';old=R.parent/'f07';I=R/'inputs'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
M=p.registry_matrix();oldM=json.load(open(old/'evidence/MATRIZ-CORRESPONDENCIA.json'))
prev={x['id']:x for x in oldM};mx={x['id']:x for x in M}
assert set(mx)==set(prev) and len(M)==86
assert all((x['kind'],x['key'],x['title'])==(prev[x['id']]['kind'],prev[x['id']]['key'],prev[x['id']]['title']) for x in M)
delta=p.DELTA
assert set(delta)=={x['id'] for x in oldM if x['audio_state']!='EXACT'}
assert all(x['audio']==prev[x['id']]['audio'] for x in M if x['id'] not in delta)
assert not any(x['audio_state'] in ['PARTIAL','NEW_AUDIO','RELATED'] for x in M)
oldaudio=json.load(open(old/'inputs/audio-manifest.json'));assert all(x==p.A[x['id']] for x in oldaudio)
new={id:x for id,x in p.A.items() if id.startswith('AU-P2-')}
assert len(new)==31 and set(new)=={a for x in delta.values() for a in x['new']}
assert all(id in p.A for x in M for id in x['audio'])
receipts={x['id']:x for x in json.load(open(E/'DRIVE-DELTA-READBACK.json'))}
signals={};checks=[]
for id,m in new.items():
 w=R/'audio'/m['wav']['name'];f=R/'audio'/m['mp3']['name']
 assert sha(w)==m['wav']['sha256'] and sha(f)==m['mp3']['sha256'] and sha(R/'readback'/f.name)==sha(f)
 assert receipts[id]['private'] and receipts[id]['metadata'] and receipts[id]['readback']
 fs,pcm=wavfile.read(w);assert fs==44100 and pcm.dtype==np.int16 and pcm.shape==(m['frames'],2)
 assert not np.any(abs(pcm.astype(np.int32))>=32767)
 x=pcm.astype(float)/32768
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-acodec','pcm_f32le','-'])
 y=np.frombuffer(raw,'<f4').reshape(-1,2)
 assert abs(len(y)-len(x))<=1152 and np.isfinite(y).all()
 def db(v):return 20*np.log10(max(v,1e-15))
 def rms(v):return np.sqrt(np.mean(v**2))
 err=abs(db(rms(x))-db(rms(y)))
 assert err<.65,(id,err)
 rec=m['recipe'];last=0;sections=[]
 for i,s in enumerate(rec['segments']):
  a,b=s['start_frame'],s['end_frame']
  assert a==last+(rec['gap_frames'] if i else 0) and b>a and b<=len(x)
  if i:assert np.max(abs(pcm[last:a]))==0
  z=x[a:b];assert abs(rms(z)-s['unscaled_rms']*m['gain_scale'])<.00008,(id,i,rms(z),s['unscaled_rms'])
  parts=s['metadata']
  # For additive renders only, validate event bounds, not force artificial playback of external hardware.
  if 'events' in parts:
   assert parts['ppqn']==960 and parts['bpm'] in [120,126]
   assert all(0<=e['onset_ticks']<3840*parts['bars'] and e['duration_ticks']>0 and 0<=e['note_midi']<=127 and 1<=e['velocity']<=127 for e in parts['events'])
  sections.append({'label':s['label'],'start_frame':a,'end_frame':b,'rms_dbfs':float(db(rms(z))),'peak_dbfs':float(db(np.max(abs(z)))),'pcm_sha256':hashlib.sha256(pcm[a:b].tobytes()).hexdigest()})
  last=b
 assert last==len(x);signals[id]=pcm
 checks.append({'id':id,'wav_frames':len(x),'mp3_decoded_frames':len(y),'rms_delta_db':float(err),'wav_peak_dbfs':float(db(abs(x).max())),'mp3_peak_dbfs_decoded':float(db(abs(y).max())),'wav_clipped_samples':0,'mp3_decoded_over_full_scale':int((abs(y)>1).sum()),'segments':sections,'state':'PASS_OBJECTIVE','perceptual':'NOT_EXECUTED'})
 assert np.max(abs(y))<1.0,(id,'decoded MP3 overshoot')
# Verify specific controls independently of renderer invocation, by data and original PCM.
def seg(id,i):
 s=new[id]['recipe']['segments'][i];return signals[id][s['start_frame']:s['end_frame']],s['metadata']
def diffa(a,b):
 return [(i,k) for i,(x,y) in enumerate(zip(a,b)) for k in set(x)|set(y) if x.get(k)!=y.get(k)]
a,aM=seg('AU-P2-LEAD-GATE-AB',0);b,bM=seg('AU-P2-LEAD-GATE-AB',1)
assert diffa(aM['events'],bM['events'])==[(1,'duration_ticks')]
assert {k:v for k,v in aM.items() if k!='events'}=={k:v for k,v in bM.items() if k!='events'}
assert [(q['onset_ticks']+61440,q['duration_ticks'],q['note_midi'],q['velocity']) for q in aM['events']]==[(61920,360,75,87),(63600,480,72,76)]
off=round((2160+240)*60/(126*960)*44100); # until earlier note-off (frame rounding difference <=1)
assert np.array_equal(a[:off-2],b[:off-2]) and np.any(a[off+2:]!=b[off+2:]),('gate comparison',off)
# Percussion gate ignored: identical deterministic samples for C/E; D differs only hat7 gain.
c,cM=seg('AU-P2-PERCUSSION',2);d,dM=seg('AU-P2-PERCUSSION',3);e,eM=seg('AU-P2-PERCUSSION',4)
assert np.array_equal(c,e) and not np.array_equal(c,d)
assert len(diffa(cM['events'],eM['events']))==1 and diffa(cM['events'],eM['events'])[0][1]=='duration_ticks'
assert len(diffa(cM['events'],dM['events']))==1 and diffa(cM['events'],dM['events'])[0][1]=='velocity'
# RMS-matched wave and saturation.
def rr(id,indices):return [float(np.sqrt(np.mean((seg(id,i)[0].astype(float)/32768)**2))) for i in indices]
r=rr('AU-P2-C2-SPECTRUM',[0,1,2]);assert max(r)-min(r)<.00001
r2=rr('AU-P2-SAT',[0,1]);assert max(r2)-min(r2)<.00001
# Mono fold: tolerance 1 LSB after common scaling.
a,aM=seg('AU-P2-MONO',0);b,bM=seg('AU-P2-MONO',1)
assert np.array_equal(b[:,0],b[:,1]) and np.max(np.abs(b[:,0].astype(float)-a.astype(float).mean(1)))<=1
# Additional explicit checks: event invariants, cutoff list, layers, pitch transposition, sidechain control.
for id in ['AU-P2-AUTOMATION','AU-P2-PERFORMANCE','AU-P2-ACID-PROGRESS']:
 a,am=seg(id,0);b,bm=seg(id,1);assert am['events']==bm['events'] and not np.array_equal(a,b) and bm['automation']['role']=='bass'
assert seg('AU-P2-AUTOMATION',1)[1]['automation']['hz']==[450,600,900,450]
assert seg('AU-P2-PERFORMANCE',1)[1]['automation']['bars']==[0,4,8]
assert seg('AU-P2-ACID-PROGRESS',1)[1]['automation']['hz']==[450,600,750,900]
a,am=seg('AU-P2-TRANSPOSE',2);b,bm=seg('AU-P2-TRANSPOSE',3)
for x,y in zip(am['events'],bm['events']):
 assert all(x[k]==y[k] for k in x if k!='note_midi')
 assert y['note_midi']-x['note_midi']==(2 if x['role'] in ['bass','pad','lead','arp'] else 0)
assert abs(seg('AU-P2-SIDECHAIN',1)[1]['max_gain_reduction_db']-3)<.01
# G01-02 and G02-04 cumulative data retain preceding events
for i,j in [(0,1),(2,3),(3,4),(4,5)]:
 am=seg('AU-P2-LAYERS',i)[1]['events'];bm=seg('AU-P2-LAYERS',j)[1]['events'];assert all(x in bm for x in am)
# Register and pad attack exact.
a,am=seg('AU-P2-REGISTER',0);b,bm=seg('AU-P2-REGISTER',1)
assert all(y['note_midi']-x['note_midi']==(12 if x['role']=='pad' else 0) and all(x[k]==y[k] for k in x if k!='note_midi') for x,y in zip(am['events'],bm['events']))
a,am=seg('AU-P2-PAD-ATTACK',0);b,bm=seg('AU-P2-PAD-ATTACK',1)
assert am['events']==bm['events'] and am['patches']['pad']['a']==.18 and bm['patches']['pad']['a']==.02
assert {k:v for k,v in am['patches']['pad'].items() if k!='a'}=={k:v for k,v in bm['patches']['pad'].items() if k!='a'}
# verify exact graph data remain unchanged and changed lesson layout fits at native size, no PDF generation.
import build_book as book
for f in [book.render,book._future_render_after_separate_authorization]:
 try:f('TABLET')
 except RuntimeError as err:assert 'F07' in str(err)
 else:raise AssertionError('guard missing')
def strings(o):
 if isinstance(o,String):yield o
 for c in getattr(o,'contents',[]):yield from strings(c)
layout={};links=[]
affected=set(delta)|{'G02-05'}
for mode in ['TABLET','PHONE']:
 fs=11 if mode=='TABLET' else 12;n=0
 for l in p.source_lessons():
  if l['id'] not in affected:continue
  pages=p.make_pages(l,mode)
  for i,q in enumerate(pages):
   d=q['drawing'];n+=1
   b=d.getBounds();assert b[0]>=-.8 and b[1]>=-.8 and b[2]<=d.width+.8 and b[3]<=d.height+.8,(l['id'],mode,b)
   for box in q['items']:
    x,y,x2,y2=box['box'];assert x>=0 and y>=33.5 and x2<=d.width and y2<=d.height and box['min_font']>=fs,(l['id'],box)
   for t in strings(d):
    if t.text.startswith('FM1 MUSIC LAB') or t.text.startswith('Índice ·'):continue
    assert t.fontSize>=fs,(l['id'],mode,t.text,t.fontSize)
   for link in q['links']:
    assert link['url']==p.A[link['id']]['drive']['url']
    links.append({'mode':mode,'lesson':l['id'],'page_fragment':i+1,'audio':link['id']})
 layout[mode]={'lessons_affected':len(affected),'pages_planned':n,'min_technical_pt':fs}
# Cast a real raster of each new widget (not PDF) and decode using libzbar, independent of generator.
# Mark each code separately; cannot assert PDF QR before authorized PDF rebuild.
zbar=ct.CDLL('libzbar.so.0')
for name,args,ret in [('zbar_image_scanner_create',[],ct.c_void_p),('zbar_image_create',[],ct.c_void_p),('zbar_image_set_format',[ct.c_void_p,ct.c_ulong],None),('zbar_image_set_size',[ct.c_void_p,ct.c_uint,ct.c_uint],None),('zbar_image_set_data',[ct.c_void_p,ct.c_void_p,ct.c_ulong,ct.c_void_p],None),('zbar_scan_image',[ct.c_void_p,ct.c_void_p],ct.c_int),('zbar_image_first_symbol',[ct.c_void_p],ct.c_void_p),('zbar_symbol_get_data',[ct.c_void_p],ct.c_char_p),('zbar_image_destroy',[ct.c_void_p],None),('zbar_image_scanner_destroy',[ct.c_void_p],None)]:
 fn=getattr(zbar,name);fn.argtypes=args;fn.restype=ret
qrdir=E/'qr';qrdir.mkdir(exist_ok=True)
qrs=[]
for id,a in new.items():
 url=a['drive']['url'];q=qr.QrCodeWidget(url,barLevel='M',barBorder=4)
 b=q.getBounds();d=Drawing(60,60);g=Group();g.add(q);g.scale(60/(b[2]-b[0]),60/(b[3]-b[1]));d.add(g)
 svg=qrdir/(id+'.svg');png=qrdir/(id+'.png')
 renderSVG.drawToFile(d,str(svg));subprocess.run(['inkscape',str(svg),'--export-filename='+str(png),'--export-width=360'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 im=Image.open(png).convert('RGBA');bg=Image.new('RGBA',im.size,(255,255,255,255));bg.alpha_composite(im);im=bg.convert('L')
 data=ct.create_string_buffer(im.tobytes());sc=zbar.zbar_image_scanner_create();mg=zbar.zbar_image_create()
 zbar.zbar_image_set_format(mg,int.from_bytes(b'Y800','little'));zbar.zbar_image_set_size(mg,*im.size);zbar.zbar_image_set_data(mg,ct.cast(data,ct.c_void_p),len(im.tobytes()),None)
 n=zbar.zbar_scan_image(sc,mg);sym=zbar.zbar_image_first_symbol(mg)
 v=zbar.zbar_symbol_get_data(sym).decode() if sym else None
 zbar.zbar_image_destroy(mg);zbar.zbar_image_scanner_destroy(sc)
 assert n==1 and v==url,(id,n,v)
 qrs.append({'id':id,'decode':'PASS','target_sha256':hashlib.sha256(url.encode()).hexdigest(),'png_sha256':sha(png),'mp3_sha256':a['mp3']['sha256']})
# immutable input file checks and base ZIP, original data source hash.
assert sha(old/'FM1-MUSIC-LAB-01-F07-PREPRESS-001-FUENTES-R1.zip')=='69cf1e0c3e8243bf3608b6404e76dc096b8a02edde927041066bacf4eec248a8'
for name in ['project.json','FUNDAMENTOS-COMUNES-V1.0.md','AUDIO-COMMON-RECIPES.json','MEASURED-PEAKS.json']:
 assert sha(I/name)==sha(old/'inputs'/name)
assert not list(R.rglob('*.pdf'))
(E/'MATRIZ-CORRESPONDENCIA-R2.json').write_text(json.dumps(M,ensure_ascii=False,indent=2))
with (E/'MATRIZ-CORRESPONDENCIA-R2.csv').open('w',newline='') as f:
 cols=['id','title','body','graph_id','graph_source','kind','key','audio','audio_state','audio_note','exercise','diagnostic','source_text_sha256','pending_audio_or_validation','delta']
 w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader()
 for q in M:w.writerow({**q,'audio':';'.join(q['audio']),'delta':json.dumps(q.get('delta',{}),ensure_ascii=False)})
(E/'AUDIO-OBJECTIVE-QA.json').write_text(json.dumps(checks,indent=2))
(E/'QR-DELTA-PREFLIGHT.json').write_text(json.dumps(qrs,indent=2))
(E/'LINK-PLAN-DELTA.json').write_text(json.dumps(links,indent=2))
summary={'lessons':86,'prior_exact_preserved':37,'49_prior_gaps_dispositions':dict(collections.Counter(x['state'] for x in delta.values())),'overall_states':dict(collections.Counter(x['audio_state'] for x in M)),'new_audio_pairs':len(new),'original_audio_pairs_reused':37,'new_segment_count':sum(len(a['recipe']['segments']) for a in new.values()),'new_drive_mp3_readback':len(receipts),'new_qr_preflight':len(qrs),'new_link_plan_count':len(links),'layout_delta':layout,'lead_gate_frames_identical_until':off-2,'lead_gate_diff':'only second duration 480→240','one_shot_gate_PCM_identical':True,'C2_equal_RMS':r,'saturation_equal_RMS':r2,'sidechain_gain_reduction_db':seg('AU-P2-SIDECHAIN',1)[1]['max_gain_reduction_db'],'max_rms_mp3_delta_db':max(x['rms_delta_db'] for x in checks),'max_mp3_peak_dbfs':max(x['mp3_peak_dbfs_decoded'] for x in checks),'C04':'PARTIAL_PRIMARY_EVENT_EVIDENCE / BLOCKED_TIMESTAMP_NAMED_ARTISTS','C05':'PASS_OBJECTIVE_SCOPED / PERCEPTUAL_NOT_EXECUTED','NO_GO_PDF_REBUILD':True,'F08':'NOT_AUTHORIZED','human_listening':'NOT_EXECUTED'}
(E/'QA-DELTA-SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))

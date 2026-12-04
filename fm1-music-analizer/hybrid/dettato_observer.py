"""Opt-in Dettato 2.0.1 stage observer; never changes model outputs.

Uses temporary instance hooks in a single process; not thread-safe. Collected
note/candidate data may be sensitive. No inference-time selection or correction.
"""
import hashlib
from pathlib import Path

EXPECTED={'dettato.pipeline':'009f0ee0cc86cb9aad66c31fec3ca242534eac24844f6629053ab74ef1f84e0f',
 'dettato.evidence.repair':'f408c925945447c4dbab0decc63e93767a0d3c8c72f849ab9cad94f582c32ea8',
 'dettato.evidence.model':'f62b354678177de9f81f3941dd6960cd4c004fb072d1626dd74bd124f2e4ca0e',
 'dettato.grouper.core':'1518e130ec00b216a3bcfca8f205397985df4eedb674fb9c2e2d2bd7370e8dca'}


def verify_sources():
 import importlib
 for name,digest in EXPECTED.items():
  module=importlib.import_module(name)
  if hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()!=digest:raise ValueError('unsupported Dettato source: '+name)


def _rows(array):
 return [{name:(int(row[name]) if array.dtype[name].kind in 'iub' else float(row[name])) for name in array.dtype.names} for row in array]

def _repair_links(k,permutation,edits,insertion_ids,keep_th,insert_th,rep):
 """Reconstruct the exact upstream selection and verify it against returned arrays."""
 import numpy as np
 from dettato.evidence.repair import _safe_dedup_idx
 pk,on,off,insertions=edits
 if len(insertion_ids)!=len(insertions):raise ValueError('insertion identity count mismatch')
 rows=[];ids=[]
 for j,x in enumerate(k):
  if np.isnan(pk[j]):rows.append((float(x['on']),float(x['off']),int(x['pitch']),1.,0));ids.append({'raw_id':int(permutation[j]),'token_index':j,'candidate_id':None,'decision':'direct_pass'})
  elif pk[j]>=keep_th:rows.append((on[j],off[j],int(x['pitch']),pk[j],0));ids.append({'raw_id':int(permutation[j]),'token_index':j,'candidate_id':None,'decision':'kept'})
 for i,(a,b,p,s) in enumerate(insertions):
  if s>=insert_th:rows.append((a,b,p,s,1));ids.append({'raw_id':None,'token_index':None,'candidate_id':insertion_ids[i],'decision':'inserted'})
 dtype=[('inst','i2'),('pitch','i2'),('on','f8'),('off','f8'),('score','f4'),('kind','i1')];c=np.zeros(len(rows),dtype=dtype)
 for i,(a,b,p,s,kind) in enumerate(rows):c[i]=(0,p,a,b,s,kind)
 keep=_safe_dedup_idx(c);c=c[keep];ids=[ids[int(i)] for i in keep]
 expected_on=np.array([round(float(a),4) for a in c['on']]);expected_off=np.array([round(max(float(b),float(a)+.01),4) for a,b in zip(c['on'],c['off'])])
 if not (np.array_equal(expected_on,rep['onset']) and np.array_equal(expected_off,rep['offset']) and np.array_equal(c['pitch'],rep['pitch']) and np.array_equal(c['kind']==1,rep['inserted']) and np.array_equal(c['score'],rep['score'])):raise ValueError('reconstructed repair differs from stock')
 return ids

def _group_links(group_input,groups,ratio,stock_tracks):
 """Follow upstream sort and within-track dedup; reject inconsistent stage maps."""
 import numpy as np
 from dettato.grouper.core import DEDUP
 notes=np.asarray(group_input,dtype=np.float64).reshape(-1,3)
 order=np.lexsort((notes[:,2],notes[:,0]));ordered=notes[order]
 on=groups['on'];off=groups['off'];pitch=groups['pitch']
 expected_on=ordered[:,0].astype(np.float32).astype(np.float64)*ratio
 expected_off=np.maximum(ordered[:,1],ordered[:,0]+.02).astype(np.float32).astype(np.float64)*ratio
 if not (np.array_equal(on,expected_on) and np.array_equal(off,expected_off) and np.array_equal(pitch,ordered[:,2].astype(int))):raise ValueError('group feature ordering mismatch')
 result=[];records=[]
 sorted_groups=sorted(groups['groups'],key=lambda t:-len(t[1]))
 if len(sorted_groups)!=len(stock_tracks):raise ValueError('group track count mismatch')
 for (gid,ids),track in zip(sorted_groups,stock_tracks):
  o=ids[np.lexsort((on[ids],pitch[ids]))];keep=[];last=None;dropped=[]
  for i in o:
   if last is not None and pitch[i]==pitch[last] and on[i]-on[last]<=DEDUP:dropped.append(int(i));continue
   keep.append(int(i));last=i
  chosen=sorted(keep,key=lambda q:on[q])
  if len(chosen)!=len(track.notes):raise ValueError('group note count mismatch')
  for i,row in zip(chosen,track.notes):
   if int(row[2])!=pitch[i] or float(row[0])!=float(on[i]) or float(row[1])!=float(max(off[i],on[i]+.02)):raise ValueError('group output identity mismatch')
   result.append({'group_input_index':i,'repair_index':int(order[i]),'group_id':int(gid)})
  records.append({'group_id':int(gid),'members':[int(i) for i in ids],'deduplicated':[int(i) for i in dropped]})
 return result,records


def observe(model,source,rate=None):
 """Return stock Transcription and diagnostic trace; source hashes are pinned.

 Candidate and grouped IDs refer to their actual window/input indices. Links
 are reconstructed from upstream ordering and checked against stock arrays.
"""
 import numpy as np
 from dettato.evidence.repair import input_notes,L_WIN,MAX_WIN
 verify_sources();r=model.repairer;g=model.grouper
 trace={'status':'diagnostic_not_correction','windows':[],'raw':[],'repair':[],'grouped':[],
    'group_to_repair_identity':'unresolved','candidate_scores':'raw model activations, not calibrated confidence'}
 originals=[];calls=[];capture={}
 def hook(obj,name,wrapper):
  existed=name in vars(obj);old=vars(obj).get(name);bound=getattr(obj,name);originals.append((obj,name,existed,old));setattr(obj,name,wrapper(bound))
 def candidates_hook(original):
  def call(*args,**kwargs):
   result=original(*args,**kwargs);calls.append([x.copy() for x in result]);return result
  return call
 def edits_hook(original):
  def call(k,ev):
   result=original(k,ev);capture['tokens']=k.copy();capture['edits']=(result[0].copy(),result[1].copy(),result[2].copy(),list(result[3]));return result
  return call
 def run_hook(original):
  def call(res,ev):
   result=original(res,ev);capture['raw']={k:np.asarray(v).copy() for k,v in res.items()};capture['repair']={k:np.asarray(v).copy() for k,v in result[0].items()};return result
  return call
 def tracks_hook(original):
  def call(on,off,pitch,conf,groups):
   result=original(on,off,pitch,conf,groups)
   capture['groups']={'on':np.asarray(on).copy(),'off':np.asarray(off).copy(),'pitch':np.asarray(pitch).copy(),'groups':[(int(k),np.asarray(ids).copy()) for k,ids in groups]};return result
  return call
 def group_hook(original):
  def call(*args,**kwargs):
   if len(args)>1:capture['group_input']=np.asarray(args[1]).copy()
   result=original(*args,**kwargs);capture['group_info']=dict(result[1]);return result
  return call
 try:
  hook(r.model,'candidates',candidates_hook);hook(r,'edits',edits_hook);hook(r,'_run',run_hook);hook(g,'_tracks',tracks_hook);hook(g,'group',group_hook)
  result=model.transcribe(source,rate=rate)
 finally:
  for obj,name,existed,old in reversed(originals):
   if existed:setattr(obj,name,old)
   else:delattr(obj,name)
 if not {'raw','tokens','edits','repair','groups','group_info'}<=capture.keys():raise ValueError('incomplete stage observation')
 raw=capture['raw'];k,permutation=input_notes(raw)
 if not np.array_equal(k,capture['tokens']):raise ValueError('repair token identity mismatch')
 ratio=float(capture['group_info']['retune_ratio']);trace['retune_ratio']=ratio
 if isinstance(source,(str,Path)):
  from pipeline import check_wav
  meta=check_wav(source);duration=meta['frames']/meta['sample_rate']
 else:duration=len(source)/rate
 trace['audio_duration']=duration
 for i in range(len(raw['onset'])):
  trace['raw'].append({'raw_id':i,'pitch':int(raw['pitch'][i]),'onset_retuned':float(raw['onset'][i]),'end_retuned':float(raw['offset'][i]),'onset_original':float(raw['onset'][i])*ratio,'end_original':float(raw['offset'][i])*ratio,'raw_score':float(raw['conf'][i]),'outside_audio':not (0<=float(raw['onset'][i])*ratio<float(raw['offset'][i])*ratio<=duration)})
 pk,on,off,insertions=capture['edits'];observed=0;insertion_ids=[]
 if len(k):
  for t0 in np.arange(0,float(k['off'].max())+L_WIN,L_WIN):
   lo=int(np.searchsorted(k['on'],t0));hi=int(np.searchsorted(k['on'],t0+L_WIN));count=hi-lo
   if not count:continue
   if count>MAX_WIN:
    trace['windows'].append({'window_start_retuned':float(t0),'cohort':[lo,hi],'status':'direct_pass_over_capacity'});continue
   if observed>=len(calls) or len(calls[observed])!=1:raise ValueError('window observation mismatch')
   cand=calls[observed][0];observed+=1
   if len(cand)!=count*3:raise ValueError('unsupported candidate layout')
   window={'window_start_retuned':float(t0),'window_start_original':float(t0)*ratio,'cohort':[lo,hi],'status':'evaluated','candidates':[]}
   for j,item in enumerate(_rows(cand)):
    token=lo+j if j<count else lo+(j-count)//2;slot=None if j<count else (j-count)%2
    if item['kind']!=(0 if slot is None else 1):raise ValueError('unsupported candidate kind ordering')
    in_window=0<=item['on']<L_WIN
    item.update({'candidate_id':f'{observed-1}/{token}/{"note" if slot is None else slot}','token_index':token,'raw_id':int(permutation[token]),'slot':slot,
                 'onset_retuned':item['on']+float(t0),'end_retuned':item['off']+float(t0),
                 'onset_original':(item['on']+float(t0))*ratio,'end_original':(item['off']+float(t0))*ratio,
                 'score_before_veto':item['score'],'score_operational':item['score'] if in_window else (-1.0 if slot is None else None)})
    if slot is not None and in_window:insertion_ids.append(item['candidate_id'])
    window['candidates'].append(item)
   trace['windows'].append(window)
 if observed!=len(calls):raise ValueError('unmatched model candidate calls')
 for i,raw_id in enumerate(permutation):
  direct=bool(np.isnan(pk[i]));decision='direct_pass' if direct else ('kept' if pk[i]>=r.keep_th else 'discarded')
  trace.setdefault('tokens',[]).append({'token_index':i,'raw_id':int(raw_id),'pitch':int(k['pitch'][i]),'onset_retuned':float(k['on'][i]),'end_retuned':float(k['off'][i]),'proposed_onset_retuned':None if direct else float(on[i]),'proposed_end_retuned':None if direct else float(off[i]),'proposed_onset_original':None if direct else float(on[i])*ratio,'proposed_end_original':None if direct else float(off[i])*ratio,'score_operational':None if direct else float(pk[i]),'decision':decision,'discard_reason':('window_boundary' if pk[i]<0 else 'score_below_threshold') if decision=='discarded' else None})
 rep=capture['repair']
 try:
  links=_repair_links(k,permutation,capture['edits'],insertion_ids,r.keep_th,r.insert_th,rep)
  trace['repair_to_raw_identity']='reconstructed and verified against stock'
 except ValueError as exc:
  links=[{'raw_id':None,'token_index':None,'candidate_id':None,'decision':'unresolved'} for _ in rep['onset']]
  trace['repair_to_raw_identity']='unresolved: '+str(exc)
 retained_insertions={x['candidate_id'] for x in links if x['candidate_id'] is not None}
 for window in trace['windows']:
  for item in window.get('candidates',[]):
   if item['slot'] is None:item['outcome']=trace['tokens'][item['token_index']]['decision']
   elif item['score_operational'] is None:item['outcome']='discarded_window_boundary'
   elif item['score_before_veto']<r.insert_th:item['outcome']='discarded_score'
   elif item['candidate_id'] in retained_insertions:item['outcome']='inserted'
   elif trace['repair_to_raw_identity'].startswith('reconstructed'):item['outcome']='discarded_dedup'
   else:item['outcome']='unresolved'
 for i in range(len(rep['onset'])):
  trace['repair'].append({'repair_index':i,**links[i],'pitch':int(rep['pitch'][i]),'onset_retuned':float(rep['onset'][i]),'end_retuned':float(rep['offset'][i]),'onset_original':float(rep['onset'][i])*ratio,'end_original':float(rep['offset'][i])*ratio,'inserted':bool(rep['inserted'][i]),'score':float(rep['score'][i]),'outside_audio':not (0<=float(rep['onset'][i])*ratio<float(rep['offset'][i])*ratio<=duration)})
 for track in result.tracks:
  if not track.is_drum:
   for row in track.notes:trace['grouped'].append({'pitch':int(row[2]),'onset':float(row[0]),'end':float(row[1]),'program':int(track.program),'repair_index':None,'outside_audio':not (0<=float(row[0])<float(row[1])<=duration)})
 trace['group_membership']=[{'group':gid,'input_indices':[int(i) for i in ids]} for gid,ids in capture['groups']['groups']]
 if 'group_input' in capture:
  try:
   group_links,group_records=_group_links(capture['group_input'],capture['groups'],ratio,[t for t in result.tracks if not t.is_drum])
   if len(group_links)!=len(trace['grouped']):raise ValueError('grouped row count mismatch')
   for row,link in zip(trace['grouped'],group_links):row.update(link);row['raw_id']=links[link['repair_index']]['raw_id'];row['candidate_id']=links[link['repair_index']]['candidate_id']
   trace['group_membership']=group_records;trace['group_to_repair_identity']='reconstructed and verified against stock'
  except ValueError as exc:trace['group_to_repair_identity']='unresolved: '+str(exc)
 trace['stock_tracks']=[{'program':int(t.program),'name':str(t.name),'is_drum':bool(t.is_drum),'notes':[[float(v) for v in row] for row in t.notes]} for t in result.tracks]
 trace['stock_output']='returned unchanged by hooks'
 return result,trace

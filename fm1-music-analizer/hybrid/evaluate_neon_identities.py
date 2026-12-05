"""Retrospective Neon RAW/GROUPED identity audit; never selects corrections."""
import sys,json,argparse
import numpy as np,mir_eval
from pipeline import digest
from run_dettato_observer import compare_stock
from evaluate_neon import references
from identity_audit import compare_identities
p=argparse.ArgumentParser(description=__doc__);p.add_argument('project');p.add_argument('wav');p.add_argument('trace');p.add_argument('stock_archive');args=p.parse_args()
x=json.load(open(args.trace))
if digest(args.wav)!=x['wav_sha256'] or x['wav_sha256']!='4dfc27d04fa2556a7dec29ac2bd3fa635b3efa9b0bcaffcb1bd66cf4f3b40bf7':raise ValueError('frozen WAV mismatch')
if not compare_stock(x['stock_tracks'],args.stock_archive,x['wav_sha256'],x['manifest_sha256'],wav_path=args.wav)['exact_equal']:raise ValueError('stock trace mismatch')
ref=references(args.project);ri=np.array([[r['on'],r['off']] for r in ref]);rp=np.array([440*2**((r['p']-69)/12) for r in ref]);ids=['ref:'+str(i) for i in range(len(ref))]
def stage(name):
 rows=x[name];result={}
 for r in rows:
  if r.get('outside_audio'):continue
  rid='raw:'+str(r['raw_id']);on=r['onset_original'] if name=='raw' else r['onset'];end=r['end_original'] if name=='raw' else r['end']
  if rid in result:raise ValueError('duplicate raw ID')
  result[rid]={'pitch':r['pitch'],'onset':on,'end':end}
 return result
old=stage('raw');new=stage('grouped')
def matches(ev,offset):
 keys=list(ev);iv=np.array([[ev[k]['onset'],ev[k]['end']] for k in keys]);fr=np.array([440*2**((ev[k]['pitch']-69)/12) for k in keys]);m=mir_eval.transcription.match_notes(ri,rp,iv,fr,onset_tolerance=.05,pitch_tolerance=50,offset_ratio=offset,offset_min_tolerance=.05);return [[ids[i],keys[j]] for i,j in m]
result={}
for name,offset in [('onset',None),('complete',.2)]:
 a=matches(old,offset);b=matches(new,offset);r=compare_identities(ids,old,new,a,b);result[name]={'baseline_tp':len(a),'baseline_fp':len(old)-len(a),'baseline_fn':len(ref)-len(a),'candidate_tp':len(b),'candidate_fp':len(new)-len(b),'candidate_fn':len(ref)-len(b),'conserved':len(r['conserved_reference_ids']),'recovered':len(r['recovered_reference_ids']),'lost':len(r['lost_reference_ids']),'reassigned':len(r['reassigned_matches']),'changed_events':len(r['changed_events'])}
def anchored_complete(ev):
 outcome=set()
 for ref_id,event_id in matches(ev,None):
  idx=int(ref_id.split(':')[1]);r=ref[idx];e=ev[event_id]
  if abs(e['end']-r['off'])<=max(.05,.2*(r['off']-r['on'])):outcome.add(ref_id)
 return outcome
before=anchored_complete(old);after=anchored_complete(new)
result['attack_anchored_complete']={'baseline_correct':len(before),'candidate_correct':len(after),'conserved':len(before&after),'recovered':len(after-before),'lost':len(before-after),'method':'one-to-one onset assignment, evaluate end on the same pair'}
print(json.dumps({'scope':'tonal, non-quarantined; references are command gates, not acoustic ends; retrospective diagnostic only','raw_quarantined':len(x['raw'])-len(old),'trace_sha256':digest(args.trace),'wav_sha256':x['wav_sha256'],'stock_archive_sha256':digest(args.stock_archive),'metrics':result},indent=2))

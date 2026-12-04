"""Record isolated experimental recovery proposals; never mutate or promote stock."""
import copy,hashlib,json,re
from hybrid import event_from_dict
from pipeline import filter_audio_support

ACTIONS={'recover_identity','restore_end','reject_merge'}

def prepare_review(baseline,proposals,*,wav_sha256,frames,sample_rate,trace_sha256):
 """Validate candidates against audio support and detect target conflicts.

References never enter this function. Returned proposals are diagnostic only;
no decision here can approve, merge, or modify a transcription.
"""
 if not all(isinstance(s,str) and re.fullmatch(r'[0-9a-f]{64}',s) for s in (wav_sha256,trace_sha256)):raise ValueError('verified WAV and trace SHA-256 required')
 if not isinstance(baseline,list) or not isinstance(proposals,list):raise ValueError('lists required')
 originals={}
 for row in baseline:
  if not isinstance(row,dict) or not isinstance(row.get('id'),str) or not row['id'] or row['id'] in originals:raise ValueError('unique baseline IDs required')
  event=event_from_dict(row['event']);valid,bad=filter_audio_support([event],frames,sample_rate)
  if bad or not valid:raise ValueError('baseline outside audio support')
  originals[row['id']]=event.export()
 encoded=json.dumps(baseline,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
 output=[];seen=set()
 for p in proposals:
  if not isinstance(p,dict) or not isinstance(p.get('id'),str) or not p['id'] or p['id'] in seen:raise ValueError('unique proposal IDs required')
  seen.add(p['id']);action=p.get('action');targets=p.get('targets');source=p.get('source_stage');evidence=p.get('evidence');candidates=p.get('candidate_events')
  if action not in ACTIONS or source not in ('RAW','REPAIR','GROUPED') or not isinstance(targets,list) or len(set(targets))!=len(targets) or not isinstance(candidates,list):raise ValueError('invalid proposal contract')
  if not isinstance(evidence,dict) or evidence.get('wav_sha256')!=wav_sha256 or evidence.get('trace_sha256')!=trace_sha256 or not isinstance(evidence.get('method'),str) or not evidence['method']:raise ValueError('evidence provenance incomplete')
  if any(t not in originals for t in targets):raise ValueError('unknown target ID')
  if (action=='recover_identity' and (targets or len(candidates)!=1)) or (action=='restore_end' and (len(targets)!=1 or len(candidates)!=1)) or (action=='reject_merge' and (len(targets)!=1 or len(candidates)<2)):raise ValueError('invalid proposal cardinality')
  events=[event_from_dict(x) for x in candidates];valid,bad=filter_audio_support(events,frames,sample_rate)
  if bad or len(valid)!=len(events):raise ValueError('proposed event outside audio support')
  if action=='restore_end':
   before=originals[targets[0]];after=events[0].export()
   if {k:v for k,v in before.items() if k not in ('end','duration')}!={k:v for k,v in after.items() if k not in ('end','duration')}:raise ValueError('restore_end must preserve all other fields')
  if action=='reject_merge':
   before=originals[targets[0]]
   if not any(x.pitch==before['pitch'] and x.onset==before['onset'] for x in events):raise ValueError('split must retain the original onset and pitch')
  output.append({**copy.deepcopy(p),'status':'diagnostic_proposed','automatic_application':False})
 conflicts={}
 for p in output:
  for target in p['targets']:conflicts.setdefault(target,[]).append(p['id'])
 for p in output:
  shared=sorted({other for target in p['targets'] for other in conflicts[target] if other!=p['id']})
  if shared:p['status']='abstained_conflict';p['conflicts']=shared
 return {'status':'diagnostic_only_not_approved','wav_sha256':wav_sha256,'trace_sha256':trace_sha256,'baseline_sha256':hashlib.sha256(encoded).hexdigest(),'baseline':copy.deepcopy(baseline),'proposals':output}

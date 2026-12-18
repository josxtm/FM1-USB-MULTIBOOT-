"""Record isolated experimental recovery proposals; never mutate or promote stock."""
import copy,hashlib,json,re
from hybrid import event_from_dict
from pipeline import filter_audio_support

ACTIONS={'recover_identity','restore_end','reject_merge','atomic_related_edits'}

def witness_context(proposal,*,wav_sha256,trace_sha256,baseline_revision,baseline_sha256,realization_id,frames,sample_rate):
 """Canonical operation binding; digest alone does not authenticate evidence."""
 if not isinstance(realization_id,str) or not realization_id:raise ValueError('realization identity required')
 operations=proposal.get('operations')
 if not isinstance(operations,list) or not operations:raise ValueError('operations required')
 for op in operations:
  lineage=op.get('lineage')
  if not isinstance(lineage,dict) or set(lineage)!={'RAW','REPAIR','GROUPED'} or any(v is not None and (not isinstance(v,str) or not v) for v in lineage.values()):raise ValueError('complete stage lineage required')
 evidence=copy.deepcopy(proposal.get('evidence',{}));evidence.pop('binding_sha256',None)
 intervals=[]
 for op in operations:
  intervals.append({'target':op['target'],'before':None if op.get('previous') is None else [op['previous']['onset'],op['previous']['end']],'after':None if op.get('candidate') is None else [op['candidate']['onset'],op['candidate']['end']]})
 context={'affected_intervals':intervals,'contract':'FM1-ATOMIC-WITNESS/1','wav_sha256':wav_sha256,'trace_sha256':trace_sha256,'realization_id':realization_id,'baseline_revision':baseline_revision,'baseline_sha256':baseline_sha256,'audio_frames':frames,'sample_rate':sample_rate,'atomic_group':proposal['id'],'action':proposal['action'],'source_stage':proposal['source_stage'],'targets':proposal['targets'],'operations':operations,'candidate_events':proposal['candidate_events'],'acoustic_evidence':evidence}
 data=json.dumps(context,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
 return context,hashlib.sha256(data).hexdigest()

def prepare_review(baseline,proposals,*,wav_sha256,frames,sample_rate,trace_sha256,baseline_revision=None,realization_id=None,witness_verifier=None):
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
  if action!='atomic_related_edits' and any(t not in originals for t in targets):raise ValueError('unknown target ID')
  if action=='atomic_related_edits':
   operations=p.get('operations')
   if not isinstance(operations,list) or not operations:raise ValueError('atomic operations required')
   op_targets=[op.get('target') for op in operations if isinstance(op,dict)]
   if len(op_targets)!=len(operations) or len(set(op_targets))!=len(op_targets) or set(op_targets)!=set(targets):raise ValueError('atomic target identities must be unique and complete')
   if not isinstance(baseline_revision,str) or not baseline_revision or p.get('expected_revision')!=baseline_revision:raise ValueError('stale or absent baseline revision')
   if any(op.get('operation') not in ('replace','remove','insert') for op in operations):raise ValueError('invalid atomic operation')
   for op in operations:
    target=op['target'];kind=op['operation']
    if kind=='insert':
     if target in originals or op.get('previous') is not None:raise ValueError('insert identity already exists')
    else:
     if target not in originals or op.get('previous')!=originals[target]:raise ValueError('missing or stale previous event')
    if kind=='remove' and op.get('candidate') is not None:raise ValueError('remove cannot have candidate')
    if op.get('subtype')=='restore_end':
     if kind!='replace' or {k:v for k,v in op['previous'].items() if k not in ('end','duration')}!={k:v for k,v in op.get('candidate',{}).items() if k not in ('end','duration')}:raise ValueError('restore_end must preserve other fields')
   replacements=[op for op in operations if op['operation'] in ('replace','insert')]
   if len(candidates)!=len(replacements) or any(op.get('candidate')!=candidate for op,candidate in zip(replacements,candidates)):raise ValueError('atomic replacements must match candidates')
  if (action=='recover_identity' and (targets or len(candidates)!=1)) or (action=='restore_end' and (len(targets)!=1 or len(candidates)!=1)) or (action=='reject_merge' and (len(targets)!=1 or len(candidates)<2)):raise ValueError('invalid proposal cardinality')
  events=[event_from_dict(x) for x in candidates];valid,bad=filter_audio_support(events,frames,sample_rate)
  if bad or len(valid)!=len(events):raise ValueError('proposed event outside audio support')
  if action=='restore_end':
   before=originals[targets[0]];after=events[0].export()
   if {k:v for k,v in before.items() if k not in ('end','duration')}!={k:v for k,v in after.items() if k not in ('end','duration')}:raise ValueError('restore_end must preserve all other fields')
  if action=='reject_merge':
   before=originals[targets[0]]
   if not any(x.pitch==before['pitch'] and x.onset==before['onset'] for x in events):raise ValueError('split must retain the original onset and pitch')
  reason=None
  if action=='atomic_related_edits':
   try:
    context,binding=witness_context(p,wav_sha256=wav_sha256,trace_sha256=trace_sha256,baseline_revision=baseline_revision,baseline_sha256=hashlib.sha256(encoded).hexdigest(),realization_id=realization_id,frames=frames,sample_rate=sample_rate)
    if evidence.get('binding_sha256')!=binding or not callable(witness_verifier) or witness_verifier(copy.deepcopy(context),binding) is not True:reason='independent_witness_unverified'
   except (ValueError,TypeError,KeyError):reason='incomplete_witness_binding'
  exported=[x.export() for x in events]
  identities=[(x['pitch'],x['onset'],x['end'],x.get('track_id')) for x in exported]
  if len(identities)!=len(set(identities)):reason='duplicate_candidate_identity'
  for i,a in enumerate(exported):
   for b in exported[i+1:]:
    if a['pitch']==b['pitch'] and a.get('track_id')==b.get('track_id') and a['onset']<b['end'] and b['onset']<a['end']:reason='candidate_overlap'
  if action=='restore_end' and exported[0]==originals[targets[0]]:reason='redundant_restoration'
  remaining={k:v for k,v in originals.items() if k not in targets}
  for candidate in exported:
   for other in remaining.values():
    if candidate['pitch']==other['pitch'] and candidate.get('track_id')==other.get('track_id') and candidate['onset']<other['end'] and other['onset']<candidate['end']:
     reason='overlap_or_existing_identity'
  output.append({**copy.deepcopy(p),'status':'abstained_conflict' if reason else 'diagnostic_proposed','abstention_reason':reason,'automatic_application':False})
 conflicts={}
 for p in output:
  for target in p['targets']:conflicts.setdefault(target,[]).append(p['id'])
 signatures={}
 for p in output:
  signature=json.dumps({k:p[k] for k in ('action','targets','candidate_events')},sort_keys=True,separators=(',',':'),allow_nan=False)
  signatures.setdefault(signature,[]).append(p['id'])
 for p in output:
  signature=json.dumps({k:p[k] for k in ('action','targets','candidate_events')},sort_keys=True,separators=(',',':'),allow_nan=False)
  shared=sorted(set(signatures[signature])-{p['id']} | {other for target in p['targets'] for other in conflicts[target] if other!=p['id']})
  for other in output:
   if other['id']==p['id']:continue
   for a in p['candidate_events']:
    for b in other['candidate_events']:
     if a['pitch']==b['pitch'] and a.get('track_id')==b.get('track_id') and a['onset']<b['end'] and b['onset']<a['end']:
      shared=sorted(set(shared)|{other['id']})
  if shared:p['status']='abstained_conflict';p['conflicts']=shared;p['abstention_reason']='duplicate_shared_target_or_overlap'
 return {'status':'diagnostic_only_not_approved','wav_sha256':wav_sha256,'trace_sha256':trace_sha256,'baseline_sha256':hashlib.sha256(encoded).hexdigest(),'baseline':copy.deepcopy(baseline),'proposals':output}


"""Compare independently computed one-to-one reference/detection assignments.

This evaluation consumes reference matches after inference, never during it.
Stable detection IDs must be supplied by the trace, not inferred from list order.
"""
def compare_identities(reference_ids,baseline_events,candidate_events,baseline_matches,candidate_matches,*,abstentions=0):
 def unique(rows,name):
  if not isinstance(rows,list) or any(not isinstance(x,str) or not x for x in rows) or len(set(rows))!=len(rows):raise ValueError('invalid '+name)
  return set(rows)
 refs=unique(reference_ids,'reference IDs')
 if not refs:raise ValueError('empty reference set')
 def events(rows):
  if not isinstance(rows,dict) or not all(isinstance(k,str) and k and isinstance(v,dict) for k,v in rows.items()):raise ValueError('invalid events')
  return rows
 old=events(baseline_events);new=events(candidate_events)
 def pairs(rows,available):
  if not isinstance(rows,list):raise ValueError('matches must be a list')
  mapping={};used=set()
  for pair in rows:
   if not isinstance(pair,(list,tuple)) or len(pair)!=2:raise ValueError('invalid match')
   ref,event=pair
   if ref not in refs or event not in available or ref in mapping or event in used:raise ValueError('matches must be one-to-one and in scope')
   mapping[ref]=event;used.add(event)
  return mapping,used
 a,used_a=pairs(baseline_matches,old);b,used_b=pairs(candidate_matches,new)
 preserved=sorted(set(a)&set(b));lost=sorted(set(a)-set(b));recovered=sorted(set(b)-set(a))
 reassigned=[{'reference_id':k,'baseline_event_id':a[k],'candidate_event_id':b[k]} for k in preserved if a[k]!=b[k]]
 changed=[]
 for event in sorted(set(old)&set(new)):
  fields=[k for k in ('pitch','onset','end') if old[event].get(k)!=new[event].get(k)]
  if fields:changed.append({'event_id':event,'fields':fields})
 if type(abstentions) is not int or abstentions<0:raise ValueError('invalid abstention count')
 return {'conserved_reference_ids':preserved,'recovered_reference_ids':recovered,'lost_reference_ids':lost,'reassigned_matches':reassigned,'baseline_unmatched_detection_ids':sorted(set(old)-used_a),'candidate_unmatched_detection_ids':sorted(set(new)-used_b),'added_unmatched_detection_ids':sorted((set(new)-used_b)-(set(old)-used_a)),'removed_unmatched_detection_ids':sorted((set(old)-used_a)-(set(new)-used_b)),'changed_events':changed,'reference_coverage':len(b)/len(refs),'abstentions':abstentions,'automatic_approval':False}

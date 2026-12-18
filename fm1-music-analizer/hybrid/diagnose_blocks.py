"""Compare archived full vs block events; distances are diagnostic, not causation."""
import argparse, json
import numpy as np
import mir_eval

def compare(full,blocked,boundaries):
    if not full or not blocked: raise ValueError('both event lists must be nonempty')
    intervals=lambda events:np.array([[e['onset'],e['end']] for e in events])
    hz=lambda events:mir_eval.util.midi_to_hz(np.array([e['pitch'] for e in events]))
    result={}
    for name,offset in (('onset',None),('complete',.2)):
        pairs=mir_eval.transcription.match_notes(intervals(full),hz(full),intervals(blocked),hz(blocked),offset_ratio=offset)
        left={i for i,_ in pairs}; right={j for _,j in pairs}
        def unmatched(events,used):
            return [{'index':i,'pitch':e['pitch'],'onset':e['onset'],'end':e['end'],'nearest_core_boundary_s':min((abs(e['onset']-b) for b in boundaries),default=None)} for i,e in enumerate(events) if i not in used]
        result[name]={'matches':len(pairs),'full_only':unmatched(full,left),'block_only':unmatched(blocked,right)}
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('full');p.add_argument('blocks');a=p.parse_args()
    full=json.load(open(a.full)); block=json.load(open(a.blocks)); print(json.dumps(compare(full,block['events'],[x['core_end'] for x in block['log'][:-1]]),indent=2))

"""Reproducible read-back scoring; never called by the model."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

def scope(refs,es,duration,tectonic_guard):
    def in_audio(v):return 0<=v[1]<v[2]<=duration
    if not tectonic_guard:return refs,[v for v in es if in_audio(v)]
    selected=[r for r in refs if .5<=r[1]<duration-.5 and r[2]<=duration-.1]
    excluded=[r for r in refs if r not in selected]
    near=lambda e,r:e[0]==r[0] and abs(e[1]-r[1])<=.05
    return selected,[e for e in es if in_audio(e) and .5<=e[1]<duration-.5 and not (any(near(e,r) for r in excluded) and not any(near(e,r) for r in selected))]
def graph(refs,es,complete):
    R,E=[np.array([v[:3] for v in z],float).reshape(-1,3) for z in (refs,es)]
    g=(R[:,None,0]==E[None,:,0]) & (np.round(np.abs(R[:,None,1]-E[None,:,1]),4)<=.05)
    if complete:g &= np.round(np.abs(R[:,None,2]-E[None,:,2]),4)<=np.maximum(.05,(R[:,2]-R[:,1])*.2)[:,None]
    return g
def match(g):
    return int(np.count_nonzero(maximum_bipartite_matching(csr_matrix(g),perm_type='column')>=0)) if g.size else 0
def rowsets(g):
    n=match(g);pos=set()
    for i,j in zip(*np.where(g)):
        if i not in pos and match(np.delete(np.delete(g,i,axis=0),j,axis=1))+1==n:pos.add(int(i))
    always={i for i in pos if match(np.delete(g,i,axis=0))<n}
    return always,pos
def metrics(g):
    n,m=g.shape;tp=match(g)
    return dict(tp=tp,fp=m-tp,fn=n-tp,precision=tp/m if m else None,sensitivity=tp/n if n else None,f1=2*tp/(n+m) if n+m else None)
def compare(refs,es,duration,guard):
    assert set(es)=={'Transkun','Basic Pitch','Dettato RAW','Dettato GROUPED'}
    banks={k:scope(refs,v,duration,guard) for k,v in es.items()}
    result={}
    for m,c in [('attack',False),('complete',True)]:
        gs={k:graph(*v,c) for k,v in banks.items()}
        s={k:rowsets(g) for k,g in gs.items()}
        t0,t1=s['Transkun']; b0,b1=s['Basic Pitch']; d0,d1=s['Dettato GROUPED']; r0,r1=s['Dettato RAW']
        refs_all=set(range(gs['Transkun'].shape[0]))
        absent=refs_all-b1-d1
        exclusive=t0&absent
        result[m]={
            'by_engine':{k:metrics(g) for k,g in gs.items()},
            'no_identity_matched_by_bp_or_grouped':len(absent),
            'transkun_exclusive_confirmed':len(exclusive),
            'transkun_exclusive_also_in_raw_possible':len(exclusive&r1),
            'transkun_exclusive_absent_even_in_raw':len(exclusive-r1),
            'transkun_exclusive_possible_but_not_certain':len((t1-t0)&absent),
            'still_shared_omissions_after_transkun':len(absent-t1),
            'grouped_always_lost_if_replaced':len(d0-t1),
            'grouped_always_preserved_if_replaced':len(d0&t0),
            'bp_always_lost_if_replaced':len(b0-t1),
            'raw_always_lost_if_replaced':len(r0-t1),
            'lost_from_current_combined_certain_if_replaced':len((b0|d0)-t1),
        }
    return result

if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scoring_input',type=Path)
    a=p.parse_args()
    o=json.loads(a.scoring_input.read_bytes())
    print(json.dumps(compare(o['refs'],o['engines'],o['duration'],o['tectonic_guard']),indent=2,sort_keys=True,allow_nan=False))

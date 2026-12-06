"""One post-seal diagnostic. No candidate repair, inference or data export."""
from collections import Counter
import json
import math
from pathlib import Path
import sys

import numpy as np
from observe17e import WAV, STOCK, sha

REF='2bb7224d54d6795a5dfcc7b9487bdbd7bfc2686099986b7a1b964f5d5d19301d'
DURATION=600511/44100
TOL=.050+1e-12
EPS=1e-9
BANDS={'grave':(28,47),'melodico':(48,84)}

def read(p):
    return json.loads(Path(p).read_bytes())

def physical(x):
    return (type(x['p']) is int and 0<=x['p']<=127 and math.isfinite(x['on'])
            and math.isfinite(x['off']) and 0<=x['on']<x['off']<=DURATION)

def edges(ref,rows,full):
    out=[]
    for p,s,e in ref:
        ids=[j for j,x in enumerate(rows) if p==x['p'] and abs(s-x['on'])<=TOL and
             (not full or abs(e-x['off'])<=max(.050,.2*(e-s))+1e-12)]
        out.append(sorted(ids,key=lambda j:(abs(s-rows[j]['on']),abs(e-rows[j]['off']),j)))
    return out

def matching(graph,skip=None):
    matched={}
    def fit(i,seen):
        for j in graph[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matched or fit(matched[j],seen):
                matched[j]=i
                return True
        return False
    for i in range(len(graph)):
        if i!=skip:
            fit(i,set())
    return {i:j for j,i in matched.items()}

def analyze(ref,rows,complete):
    graph=edges(ref,rows,complete)
    chosen=matching(graph)
    total=len(chosen)
    mandatory={i for i in chosen if len(matching(graph,i))<total}
    absent={i for i,l in enumerate(graph) if not l}
    ambiguity=set(range(len(ref)))-mandatory-absent
    m={'tp':total,'fp':len(rows)-total,'fn':len(ref)-total,'precision':total/len(rows) if rows else None,
       'recall':total/len(ref) if ref else None,'identity_ambiguous':len(ambiguity)}
    return {'metrics':m,'mandatory':mandatory,'absent':absent,'ambiguity':ambiguity,'mapping':chosen,'edges':graph}

def delta(a,b):
    return dict(gained_certain=len(a['absent']&b['mandatory']),
                lost_certain=len(a['mandatory']&b['absent']),
                common_certain=len(a['mandatory']&b['mandatory']),
                ambiguous_either=len(a['ambiguity']|b['ambiguity']))

def peaks_one(m,threshold,nms,hop):
    # Stock plateau and NMS semantics (Dettato transcriber/decode.py, pinned revision).
    left=np.r_[-1.,m[:-1]]
    right=np.r_[m[1:],-1.]
    indices=np.flatnonzero((m>=threshold)&(m>left)&(m>=right))
    keep=np.ones(len(indices),bool)
    if nms>0 and len(indices)>1:
        for i in np.argsort(-m[indices]):
            if keep[i]:
                close=np.abs(indices-indices[i])<=nms
                close[i]=False
                keep &= ~close
    def times(ix):
        out=[]
        for t in ix:
            c=float(m[t])
            a=float(m[t-1]) if t>0 else c
            b=float(m[t+1]) if t+1<len(m) else c
            den=2*(c-min(a,b))
            d=0. if den<=1e-6 else max(-.5,min(.5,(b-a)/den))
            out.append((t+d)*hop)
        return out
    return times(indices),times(indices[keep])

def trace_peaks(maps,meta):
    hop=meta['hop_seconds_on_original_axis']; low=meta['p_lo']
    cfg=meta['thresholds']; result={}
    for v,key,th in [(1,'onset',cfg['on_th']),(2,'onset2',cfg['v2_th'])]:
        if th is None:
            continue
        a=maps[key]
        for c in range(a.shape[1]):
            result[(v,low+c)]=peaks_one(a[:,c],float(th),int(cfg['on_nms'] or 0),hop)
    expected={(v,p):sorted(t[1]) for (v,p),t in result.items()}
    for key,ts in expected.items():
        prev=sorted(x['on'] for x in meta['raw'] if (x['slot'],x['p'])==key)
        if len(prev)!=len(ts) or not np.allclose(prev,ts,rtol=0,atol=1e-7):
            raise ValueError('Observed retained peak geometry does not match RAW')
    return result

def local_peak_evidence(maps,meta,refs,ids):
    # Scaled by per-voice stock threshold; only aggregate after the exact seal.
    positive=[]; neighborhood_without_local_max=0
    hop=meta['hop_seconds_on_original_axis']; low=meta['p_lo']
    cfg=meta['thresholds']
    for i in sorted(ids):
        p,s,_=refs[i]; ratios=[]
        for key,th in [('onset',cfg['on_th']),('onset2',cfg['v2_th'])]:
            if th is None:
                continue
            x=maps[key][:,p-low]
            indices=np.flatnonzero((x>np.r_[-1.,x[:-1]]) & (x>=np.r_[x[1:],-1.]))
            # Raw frame center only; never used to revise stock decode.
            ix=indices[np.abs(indices*hop-s)<=TOL]
            if len(ix):
                ratios.append(float(x[ix].max())/th)
        if ratios:
            positive.append(max(ratios))
        else:
            neighborhood_without_local_max+=1
    return {'omissions':len(ids),'no_local_max_at_frame_centers':neighborhood_without_local_max,
            'nearest_window_score_over_stock_threshold_quantiles':
                dict(zip(('p25','median','p75'),map(float,np.quantile(positive,[.25,.5,.75]))))
                if positive else None}

def flags(ref,other,i):
    p,s,e=ref[i]
    prev=ref[i-1] if i>0 else None
    contiguous=bool(prev and abs(s-prev[2])<=.010+EPS)
    return {
     'gate_le_120ms':e-s<=.120+EPS,
     'same_pitch_contiguous_retrigger_le_120ms':bool(contiguous and prev[0]==p and s-prev[1]<=.120+EPS),
     'contiguous_pitch_change':bool(contiguous and prev[0]!=p),
     'same_role_other_pitch_overlap_gt_20ms':any(j!=i and p!=q and min(e,b)-max(s,a)>.020+EPS for j,(q,a,b) in enumerate(ref)),
     'cross_role_overlap_gt_20ms':any(min(e,b)-max(s,a)>.020+EPS for _,a,b in other),
    }

def continuation(ref,raw,rawmatch,i):
    if i==0:
        return False
    p,s,_=ref[i]; q,_,end=ref[i-1]
    prev=i-1
    return bool(prev in rawmatch['mandatory'] and p==q and abs(s-end)<=.010+EPS and
                len(rawmatch['edges'][prev])==1 and raw[rawmatch['edges'][prev][0]]['off']>=s+.020-EPS)

def classify(ref,rows,att,peaks,meta,i):
    p,s,_=ref[i]
    if i in att['grouped']['ambiguity']:
        return 'grouped_identity_ambiguous'
    if i not in att['grouped']['absent']:
        raise ValueError('Expected a grouped omission')
    if i in att['repair']['mandatory']:
        hits=[rows['repair'][j] for j in att['repair']['edges'][i]]
        match=[label for q,on,_,label in meta['group_trace']
               if any(q==x['p'] and abs(on-x['on'])<=2e-6 for x in hits)]
        if match and set(match)=={'deduplicated'}:
            return 'grouped_dedup_observed'
        return 'grouped_loss_without_unique_dedup_attribution'
    if i in att['repair']['ambiguity'] or i in att['raw']['ambiguity']:
        return 'raw_or_repair_identity_ambiguous'
    if i in att['raw']['mandatory']:
        ds=[rows['raw'][j]['repair'] for j in att['raw']['edges'][i]]
        states={d['status'] for d in ds}
        if states=={'dropped_score'}: return 'repair_dropped_score'
        if states=={'outside_repair_window'}: return 'repair_outside_window'
        if states=={'kept'} and all(abs(d['repair_on']-s)>TOL for d in ds): return 'repair_shift_beyond_window'
        if states=={'kept'} and all(d['repair_off']>DURATION for d in ds): return 'repair_end_outside_support'
        return 'repair_loss_mixed_or_unattributed'
    above,post=[],[]
    for (_,q),t in peaks.items():
        if q==p:
            above.extend(v for v in t[0] if abs(v-s)<=TOL)
            post.extend(v for v in t[1] if abs(v-s)<=TOL)
    if not above: return 'pre_raw_no_local_peak_above_stock_threshold'
    if not post: return 'pre_raw_peaks_suppressed_by_stock_nms'
    if any(x['p']==p and abs(x['on']-s)<=TOL and not physical(x) for x in meta['raw']):
        return 'raw_peak_without_physically_valid_note'
    return 'raw_peak_unattributed'

def evaluate(folder,path):
    folder=Path(folder)
    seals=read(folder/'seals.json')
    if set(seals)!={'stages.json','onsets.npz'} or any(sha(folder/f)!=h for f,h in seals.items()):
        raise ValueError('Capture seal invalid; reference not opened')
    meta=read(folder/'stages.json')
    if meta['wav_sha256']!=WAV or meta['grouped_stock_sha256']!=STOCK:
        raise ValueError('Stock identity mismatch; reference not opened')
    with np.load(folder/'onsets.npz',allow_pickle=False) as maps:
        peaks=trace_peaks(maps,meta)
    if sha(path)!=REF:
        raise ValueError('Reference hash changed')
    refs=read(path)['roles']
    stages={k:meta[k] for k in ('raw','repair')}
    stages['grouped']=[{'p':x['pitch'],'on':x['onset'],'off':x['end']} for x in meta['grouped']]
    a={'status':'DIAGNOSTIC_ONLY','confidence':None,'selection':'BLOCKED_FOR_SELECTION','roles':{},
       'trace_seals_sha256':seals,'reference_sha256':REF,'grouped_stock_sha256':STOCK,'wav_sha256':WAV,
       'source_thresholds':meta['thresholds'],'hop_seconds_on_original_axis':meta['hop_seconds_on_original_axis'],
       'capture_seconds':meta['capture_elapsed_sec'],'group_info':meta['group_info'],'repair_stats':meta['counts'],
       'kit_unscored':meta['kit'],'observed_total':{k:len(v) for k,v in stages.items()},
       'outside_support':{k:sum(not physical(x) for x in v) for k,v in stages.items()}}
    for role,(lo,hi) in BANDS.items():
        ref=refs[role]; other=refs['grave' if role=='melodico' else 'melodico']
        rows={k:[x for x in s if physical(x) and lo<=x['p']<=hi] for k,s in stages.items()}
        scores={typ:{k:analyze(ref,s,typ=='complete_command') for k,s in rows.items()} for typ in ('attack','complete_command')}
        att=scores['attack']; omissions={i for i in range(len(ref)) if i not in att['grouped']['mapping']}
        category={}
        for i in omissions:
            category[i]=classify(ref,rows,att,peaks,meta,i)
        if (len(omissions),scores['complete_command']['grouped']['metrics']['tp'])!=({'grave':(65,29),'melodico':(10,30)}[role]):
            raise ValueError('Grouped score does not reproduce cut 309')
        r=a['roles'][role]={'reference_commands':len(ref),'metrics':{},'identity_transitions':{},
                            'omission_causes':dict(Counter(category.values())),'factor_counts':{},
                            'factor_joint_profiles':{},
                            'compatible_with_previous_same_pitch_continuation':sum(continuation(ref,rows['raw'],att['raw'],i) for i in omissions)}
        r['omissions_with_other_pitch_raw_attack_same_band_50ms']=sum(
            any(x['p']!=ref[i][0] and abs(x['on']-ref[i][1])<=TOL for x in rows['raw']) for i in omissions)
        with np.load(folder/'onsets.npz',allow_pickle=False) as maps:
            r['no_admitted_peak_observed_evidence']=local_peak_evidence(maps,meta,ref,{
                i for i,v in category.items() if v=='pre_raw_no_local_peak_above_stock_threshold'})
        for typ,s in scores.items():
            r['metrics'][typ]={k:v['metrics'] for k,v in s.items()}
            r['identity_transitions'][typ]={f'{k}_to_{v}':delta(s[k],s[v]) for k,v in
                 [('raw','repair'),('repair','grouped'),('raw','grouped')]}
        all_flags=[flags(ref,other,i) for i in range(len(ref))]
        for f in all_flags[0]:
            total=sum(x[f] for x in all_flags); missed=sum(all_flags[i][f] for i in omissions)
            r['factor_counts'][f]={'present_total':total,'present_omitted':missed,
                                 'absent_total':len(ref)-total,'absent_omitted':len(omissions)-missed}
        profile=lambda x: '+'.join(k for k,v in sorted(x.items()) if v) or 'none'
        r['factor_joint_profiles']={'population':dict(Counter(map(profile,all_flags))),
            'omissions':dict(Counter(profile(all_flags[i]) for i in omissions))}
    return a

if __name__=='__main__':
    print(json.dumps(evaluate(*sys.argv[1:]),sort_keys=True,allow_nan=False))

"""Read-only Dettato 2.0.1 observer for one frozen waveform; no reference input."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

WAV='654072d29d8ddb13bae9d8d3cdef43ca1e7e25b1ff5a9273b72bfe8a513db94c'
STOCK='432e4adf89aaf4567bfe093fcb383c537c0f4a953868769aea17989dc5731d9b'

def sha(p):
    with open(p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def dump(data):
    return json.dumps(data,sort_keys=True,allow_nan=False)+'\n'

def guard(event,_):
    if event in ('socket.connect','socket.getaddrinfo'):
        raise RuntimeError('No network during inference')

def capture(wav,out):
    import numpy as np
    import torch
    import dettato
    from dettato.evidence.repair import input_notes
    from dettato.grouper.core import DEDUP
    from dettato.transcriber.frontend import PITCH_LO
    out=Path(out)
    if sha(wav)!=WAV or (torch.__version__,dettato.__version__)!=('2.7.1+cpu','2.0.1'):
        raise ValueError('Frozen WAV or pinned Dettato/Torch environment differs')
    wav=Path(wav).resolve()
    sys.addaudithook(guard)
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    model=dettato.Dettato.from_pretrained('cpu')
    obs={}
    def once(key,val):
        if key in obs:
            raise ValueError('Unexpected repeated stage: '+key)
        obs[key]=val
    get_maps=model.transcriber.run
    get_edits=model.repairer.edits
    get_rep=model.repairer._run
    get_pitched=model.pitched
    get_tracks=model.grouper._tracks
    def run(*a,**kw):
        r=get_maps(*a,**kw)
        once('onsets',{k:r[0][k].copy() for k in ('onset','onset2')})
        return r
    def edits(k,ev):
        r=get_edits(k,ev)
        once('edits',r)
        return r
    def repair(res,ev):
        r=get_rep(res,ev)
        once('raw_pre_retune',res)
        return r
    def pitched(*a,**kw):
        r=get_pitched(*a,**kw)
        once('pitched_return',r)
        return r
    def grouping(on,off,pitch,conf,groups):
        r=get_tracks(on,off,pitch,conf,groups)
        traced=[]
        seen=set()
        # Mirror only the final dedup criterion and verify against stock outputs.
        for _,ids in sorted(groups,key=lambda t:-len(t[1])):
            ids=np.asarray(ids,dtype=int)
            last=None
            for i in ids[np.lexsort((on[ids],pitch[ids]))]:
                if i in seen:
                    raise ValueError('Ambiguous group provenance')
                seen.add(i)
                case='kept'
                if last is not None and pitch[i]==pitch[last] and on[i]-on[last]<=DEDUP:
                    case='deduplicated'
                else:
                    last=i
                traced.append((int(pitch[i]),float(on[i]),float(max(off[i],on[i]+.02)),case))
        expected=Counter((p,s,e) for p,s,e,label in traced if label=='kept')
        actual=Counter((int(p),float(s),float(e)) for group in r for s,e,p,_ in group['notes'])
        if expected!=actual:
            raise ValueError('Cannot prove grouping decisions from observer')
        once('group',traced)
        return r
    model.transcriber.run=run
    model.repairer.edits=edits
    model.repairer._run=repair
    model.pitched=pitched
    model.grouper._tracks=grouping
    start=time.monotonic()
    t=model.transcribe(wav)
    elapsed=time.monotonic()-start
    stock=dict(wav_sha256=WAV,dettato='2.0.1',stage='GROUPED',grouped=[],drums_route=[])
    for tr in t.tracks:
        stock['drums_route' if tr.is_drum else 'grouped'].extend(dict(pitch=int(p),onset=float(s),end=float(e))
            for s,e,p,*_ in tr.notes)
    blob=dump(stock).encode()
    if hashlib.sha256(blob).hexdigest()!=STOCK:
        raise ValueError('Observed stock output fails byte parity with cut 309')
    rep,raw,rinfo,_,ginfo=obs['pitched_return']
    keep,edit_on,edit_off,_=obs['edits']
    _,order=input_notes(obs['raw_pre_retune'])
    if len(keep)!=len(raw['pitch']) or len(order)!=len(keep):
        raise ValueError('RAW/repair lineage size mismatch')
    r=float(ginfo['retune_ratio'])
    rawout=[]
    for i,(p,s,e,v) in enumerate(zip(raw['pitch'],raw['onset'],raw['offset'],raw['slot'])):
        rawout.append(dict(p=int(p),on=float(s),off=float(e),slot=int(v),repair=None))
    for j,i in enumerate(order):
        score=float(keep[j])
        if np.isnan(score):
            dec={'status':'pass_through'}
        elif score<0:
            dec={'status':'outside_repair_window'}
        elif score<model.repairer.keep_th:
            dec={'status':'dropped_score'}
        else:
            dec={'status':'kept','repair_on':round(float(edit_on[j]),4)*r,
                 'repair_off':round(max(float(edit_off[j]),float(edit_on[j])+.01),4)*r}
        rawout[i]['repair']=dec
    repout=[dict(p=int(p),on=float(s),off=float(e),inserted=bool(i))
            for p,s,e,i in zip(rep['pitch'],rep['onset'],rep['offset'],rep['inserted'])]
    if sum(x['repair']['status'] in {'dropped_score','outside_repair_window'} for x in rawout)!=rinfo['dropped']:
        raise ValueError('Repair classification does not reproduce stock dropped count')
    result={'raw':rawout,'repair':repout,'grouped':stock['grouped'],'group_trace':obs['group'],
            'counts':rinfo,'group_info':ginfo,'kit':len(stock['drums_route']),
            'hop_seconds_on_original_axis':model.transcriber.hop*r,'p_lo':PITCH_LO,
            'thresholds':{k:model.transcriber.th[k] for k in ('on_th','v2_th','on_nms')},
            'repair_keep_threshold':model.repairer.keep_th,'capture_elapsed_sec':elapsed,
            'wav_sha256':WAV,'grouped_stock_sha256':STOCK}
    out.mkdir(exist_ok=False)
    (out/'stages.json').write_text(dump(result))
    np.savez(out/'onsets.npz',**obs['onsets'])
    (out/'seals.json').write_text(dump({n:sha(out/n) for n in ('stages.json','onsets.npz')}))
if __name__=='__main__':
    capture(*sys.argv[1:])

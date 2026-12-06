"""Evalúa una extracción sellada; no altera ni reejecuta su inferencia."""
from collections import Counter
import json
from pathlib import Path
import sys

from patterns import BAND, LENGTHS, digest, patterns, repeats

FROZEN = {
    'neon':(124,'8073541b405c2f5da4fe80e07b78fb6b6e7f334df7f9b00b4bf57b65597bf019'),
    'tectonic':(140,'84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386'),
}

def counts(reference, inferred):
    exact=reference & inferred
    miss=reference-exact
    extra=inferred-exact
    # Atribuir solo mono a mono y recíproco. Prioridad: misma casilla / otra altura;
    # luego misma altura en casilla adyacente. El resto queda sin atribución.
    def pair(a,b,pred):
        left={x:[y for y in b if pred(x,y)] for x in a}
        right={y:[x for x in a if pred(x,y)] for y in b}
        return {(x,ys[0]) for x,ys in left.items() if len(ys)==1 and len(right[ys[0]])==1}
    pitch=pair(list(miss.elements()),list(extra.elements()),lambda a,b:a[0]==b[0])
    rhythm=pair([k for k in miss.elements() if k not in {p[0] for p in pitch}],
                [k for k in extra.elements() if k not in {p[1] for p in pitch}],
                lambda a,b:a[1]==b[1] and abs(a[0]-b[0])==1)
    return {'correct':sum(exact.values()),'omitted':sum(miss.values()),'added':sum(extra.values()),
            'pitch_substitution':len(pitch),'rhythmic_neighbor':len(rhythm)}

def assess(bank, run, ref_file):
    bpm,sha=FROZEN[bank]
    if digest(ref_file)!=sha:
        raise ValueError('Referencia no congelada')
    c=run.get('clock')
    base={'clock':c,'expected_bpm':bpm,'reference_sha256':sha,'band_midi':list(BAND),'scope':'4/4 anchor 0, tonal low band, full bars only'}
    if run['state']!='DIAGNOSTIC' or c['bpm']!=bpm:
        return dict(base, status='NO_COMPARABLE_CLOCK')
    refs=json.loads(Path(ref_file).read_bytes())
    rows=[tuple(x[:3]) if isinstance(x,list) else (x['p'],x['on'],x['off']) for x in refs]
    rows=[x for x in rows if x[1]>=0] # solo ataques en este WAV; se dejan los ends sin evaluar
    rate=run['rate']
    rb,bad,rstats=patterns(rows,bpm,run['frames']/rate,1/rate)
    pb=run['bars']
    assert len(rb)==len(pb)
    pr={ (v['bars'],v['start_bar_zero']):v['steps'] for v in run['patterns']}
    tr={ (v['bars'],v['start_bar_zero']):v['steps'] for v in repeats(rb,bad)}
    met={}
    for L in LENGTHS:
        ref={k:v for k,v in tr.items() if k[0]==L}
        pred={k:v for k,v in pr.items() if k[0]==L}
        common=set(ref)&set(pred)
        exact={k for k in common if ref[k]==pred[k]}
        local=Counter()
        for _,i in pred:
            rr=Counter((16*j+s,p) for j in range(2*L) for s,p in rb[i+j])
            pp=Counter((16*j+s,p) for j in range(2*L) for s,p in pb[i+j])
            local.update(counts(rr,pp))
        met[L]={'proposed_pair_steps_exposure':dict(local),'reference_pairs':len(ref),'proposed_pairs':len(pred),'exact_pairs':len(exact),
                'missed_reference_pairs':len(ref)-len(exact),'non_exact_proposed_pairs':len(pred)-len(exact),
                'same_repetition_wrong_steps':len(common)-len(exact),
                'max_polyphony_per_exact_step':max((max(Counter(x[0] for x in pred[k]).values()) for k in exact),default=0)}
    flatten=lambda bars:Counter((16*i+s,p) for i,bar in enumerate(bars) for s,p in bar)
    return dict(base,status='EVALUATED',complete_bars=len(rb),ref_abstained_bars=len(bad),extraction_abstained_bars=len(run['abstained_bars']),
                ref_steps= sum(map(len,rb)),inferred_steps=sum(map(len,pb)),ref_stats=rstats,inferred_stats=run['pattern_stats'],
                steps=counts(flatten(rb),flatten(pb)),repeat_pairs=met)

if __name__=='__main__':
    bank,inference,refs=sys.argv[1:]
    out=assess(bank,json.loads(Path(inference).read_bytes()),refs)
    out['sealed_inference_sha256']=digest(inference)
    print(json.dumps(out,allow_nan=False,sort_keys=True,indent=2))

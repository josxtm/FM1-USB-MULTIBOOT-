"""Post-seal evaluator; no change to music events or any clock settings."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import math

REF={'neon':124,'tectonic':140,'first-light':126,'acid':141}
PCM={
 'neon':'88f3271a590de0bd18673e361df8f9fa0dd5a8aa312fee5faf5d8fb040464e6a',
 'tectonic':'63d197a8f2e6b09ffc6bcb32dcf0e927447e40ca2dbd613843db5a0d70739bd1',
 'first-light':'4bd2bea475c031044225f958ff4170a257fc6c7735bd84d80930b0b639c80f2e',
 'acid':'68de8713478364357c824055b84474e7271f5e25d0233c36f3cdb273e7a52470'}
HIST_FIRST='b92b387f58ba0310d2e6d26e47f8b6b5bf714b0d31ac72644ef26268606d1d3d'
HIST_ACID_REFERENCE='2bb7224d54d6795a5dfcc7b9487bdbd7bfc2686099986b7a1b964f5d5d19301d'
HIST_ACID_STOCK={'bp':'2d8e1d4cc3a3c10daee4733836c7b8e84fe36cdcb3b3d4dda4b2fb0901d62d24',
                'det':'432e4adf89aaf4567bfe093fcb383c537c0f4a953868769aea17989dc5731d9b'}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load(p):
    return json.loads(Path(p).read_bytes())

def classify(bpm,ref):
    if bpm is None:
        return {'state':'ABSTAIN','error_bpm':None,'abs_error_bpm':None}
    delta=bpm-ref
    if delta==0:
        state='EXACT'
    elif abs(delta)<=2:
        state='WITHIN_2'
    elif abs(bpm-ref/2)<=2:
        state='HALF'
    elif abs(bpm-2*ref)<=2:
        state='DOUBLE'
    else:
        state='OTHER_ERROR'
    return {'state':state,'error_bpm':delta,'abs_error_bpm':abs(delta)}

def assess_clock(c,ref):
    return {**c,'reference_bpm':ref,'selected':classify(c['bpm'],ref),
            'unrestricted_diagnostic':classify(c.get('unrestricted_candidate_bpm'),ref)}

def project(expand,stock,refs,band,rate,n,bpm,ref_bpm):
    if bpm!=ref_bpm:
        return {'state':'ABSTAIN_OR_INEXACT_CLOCK'}
    duration=n/rate
    v=expand.v304.physical(stock,duration)
    bars,bad,stats=expand.project(v,band,bpm,duration,1/rate)
    r,rb,rs=expand.project(refs,band,ref_bpm,duration,1/rate)
    assert len(bars)==len(r)
    old=expand.signatures(r,len(r),0); obs=expand.signatures(bars,len(bars),0)
    out={'state':'EVALUATED','full_bars':len(bars),'steps':{
        'matched':sum((old&obs).values()),'omitted':sum((old-obs).values()),'added':sum((obs-old).values()),
        'outside_grid':stats.get('offgrid',0),'ambiguous_bars':len(bad),'tail':stats.get('tail',0)},
        'pairs':{}}
    found=expand.inspect(bars,bad)
    for L in (1,2,4):
        ref=exact=0
        for i in range(0,len(r)-2*L+1,L):
            ix=set(range(i,i+2*L)); a=expand.signatures(r,L,i)
            if ix&rb or sum(a.values())<2 or a!=expand.signatures(r,L,i+L):
                continue
            ref+=1
            if not (ix&bad) and a==expand.signatures(bars,L,i)==expand.signatures(bars,L,i+L):
                exact+=1
        shapes=Counter(x['shape'] for x in found if x['length']==L)
        out['pairs'][str(16*L)]={'reference':ref,'exact':exact,'repeated_unconfirmed':shapes['REPEATED']-exact,
                               'partial':shapes['PARTIAL'],'ambiguous':shapes['AMBIGUOUS']}
    return out

def stock_rows(path):
    d=load(path)
    return d['wav_sha256'],[(r['pitch'],r['onset'],r['end']) for r in d.get('notes',d.get('grouped'))]

def run(clocks,docs,cases):
    clocks,docs,cases=map(Path,(clocks,docs,cases))
    seals={}
    for line in (clocks/'seals.sha256').read_text().splitlines():
        h,f=line.split(maxsplit=1);name=Path(f).name
        if name not in {f'{x}.json' for x in REF} or name in seals or sha(clocks/name)!=h:
            raise ValueError('Invalid clock seal')
        seals[name]=h
    banks={}
    a={'status':'DIAGNOSTIC_NO_INTEGRATION','confidence':None,'selection':'BLOCKED_FOR_SELECTION',
       'clock_seals_sha256':seals,'banks':banks,'projection':{}}
    for k,bpm in REF.items():
        name=f'{k}.json'
        if name not in seals:
            banks[k]={'scope':'BLOCKED_NO_PCM','reference_bpm':bpm}
            continue
        c=load(clocks/name);same=c['pcm_sha256']==PCM[k]
        if k!='tectonic' and not same:
            raise ValueError(f'Unexpected PCM for {k}')
        scope='EXACT_HISTORICAL_PCM' if same else 'NATIVE_CONTROL_ONLY_HISTORICAL_BLOCKED'
        banks[k]={**assess_clock(c,bpm),'scope':scope}
    for named,selected in [('exact_pcm_only',[v for v in banks.values() if v['scope']=='EXACT_HISTORICAL_PCM']),
          ('with_native_control',[v for v in banks.values() if 'selected' in v])]:
        v=[x['selected'] for x in selected];accepted=[x for x in v if x['abs_error_bpm'] is not None]
        a[named]={'tested':len(v),'accepted':len(accepted),'selected_counts':dict(Counter(x['state'] for x in v)),
          'accepted_mean_abs_error_bpm':sum(x['abs_error_bpm'] for x in accepted)/len(accepted) if accepted else None,
          'unrestricted_counts':dict(Counter(x['unrestricted_diagnostic']['state'] for x in selected))}
    if banks['neon'].get('scope')=='EXACT_HISTORICAL_PCM' and banks['neon'].get('bpm')==124:
        a['projection']['neon']={'state':'SAME_CLOCK_GEOMETRY_ONLY','historical_pattern_304':'not validated; repeated omissions'}
    else:
        a['projection']['neon']={'state':'NO_EXACT_FRESH_REPROJECTION'}
    a['projection']['tectonic']={'state':'HISTORICAL_NOT_REEVALUATED','historical_exact_bass_pairs_16':1}
    sys.path[:0]=[str(docs/'phase16m'),str(docs/'phase17b-dotjav')]
    import expand
    from assess import reference,MIDI_SHA
    if 'selected' in banks['acid']:
        path=cases/'acid-reference.json'
        if sha(path)!=HIST_ACID_REFERENCE:
            raise ValueError('Acid reference identity')
        truth=load(path)
        c=banks['acid']
        for m in ('bp','det'):
            p=cases/f'acid-{m}.json'
            if sha(p)!=HIST_ACID_STOCK[m]:
                raise ValueError('Acid capture differs from 309')
            whash,x=stock_rows(p)
            if whash!=c['wav_sha256']:
                raise ValueError('Acid capture lineage')
            for band,limits in expand.BANDS.items():
                a['projection'][f'acid-{m}-{band}']=project(expand,x,truth['roles'][band],limits,c['sample_rate'],c['frames'],c['bpm'],truth['bpm'])
    if 'selected' in banks['first-light']:
        c=banks['first-light']
        wf=cases/'first-midi.mid'
        if sha(wf)!=MIDI_SHA or sha(cases/'first-306.json')!=HIST_FIRST:
            raise ValueError('First Light reference/306 identity')
        hist=load(cases/'first-306.json')['arms']
        for band,limits in expand.BANDS.items():
            refs=[x for x in reference(wf,band) if limits[0]<=x[0]<=limits[1]]
            for arm in ('mix',band):
                p=cases/f'first-{arm}.json'
                key=f'det-{arm}-{band}'
                if not p.exists():
                    a['projection'][f'first-{arm}-{band}']={'state':'CAPTURE_UNAVAILABLE'}
                    continue
                actual=sha(p); expected=hist[key]['stock_sha256']
                if actual!=expected:
                    a['projection'][f'first-{arm}-{band}']={'state':'GROUPED_EXACT_PARITY_NOT_REPRODUCED',
                              'observed_sha256':actual,'expected_sha256':expected}
                    continue
                _,x=stock_rows(p)
                z=project(expand,x,refs,limits,c['sample_rate'],c['frames'],c['bpm'],126)
                z['stock_sha_matches_306']=True
                a['projection'][f'first-{arm}-{band}']=z
    return a
if __name__=='__main__':
    print(json.dumps(run(*sys.argv[1:]),sort_keys=True,allow_nan=False))

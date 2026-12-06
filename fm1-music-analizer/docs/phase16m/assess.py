"""Evalúa un sello privado con MIDI de referencia; nunca modifica la extracción."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import mido
import expand

MIDI_SHA='45c042d5ff3b51f728b369c93107041260a41749569349b10eada9a96a1b72f8'
WAV_SHA={
 'grave':'bfd645f3a1168b32e53b728c2adeda42a6a5353af8534cc7fc491d79b5d571d0',
 'melodico':'7c6b88ba0197527d8c29e4c9d27f26414cd125833b9b49511b67d051d7d7a0c7',
}
MIX='c49fae35ce6dfdb80deccbed353e0c3603e1344229efb9ecc190cb183bd585a2'
TRACK={'grave':(6,'Bass',72),'melodico':(8,'Lead',32)}

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def reference(path,scope):
    if digest(path)!=MIDI_SHA:
        raise ValueError('MIDI no congelado')
    mid=mido.MidiFile(path)
    tempo=[(m.time,m.tempo) for tr in mid.tracks for m in tr if m.type=='set_tempo']
    if mid.ticks_per_beat!=96 or tempo!=[(0,476190)]:
        raise ValueError('Reloj MIDI inesperado')
    index,label,count=TRACK[scope]
    tr=mid.tracks[index]
    if tr.name!=label:
        raise ValueError('No corresponde a la pista admitida')
    active={}
    tick=0
    events=[]
    to_sec=lambda t:t*476190e-6/96
    for m in tr:
        tick+=m.time
        if m.type not in ('note_on','note_off'):
            continue
        key=(m.channel,m.note)
        if m.type=='note_on' and m.velocity:
            if key in active:
                raise ValueError('Solapamiento ambiguo')
            active[key]=tick
        else:
            events.append((m.note,to_sec(active.pop(key)),to_sec(tick)))
    if active or len(events)!=count:
        raise ValueError('Comandos abiertos o incompletos')
    return sorted(events,key=lambda x:(x[1],x[0],x[2]))

def compare_notes(ref, stock, full):
    edges=[[j for j,(q,u,v) in enumerate(stock) if p==q and abs(a-u)<=.05+1e-12
            and (not full or abs(b-v)<=max(.05,.2*(b-a))+1e-12)]
           for p,a,b in ref]
    matched={}
    def try_match(i,seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matched or try_match(matched[j],seen):
                matched[j]=i
                return True
        return False
    n=sum(try_match(i,set()) for i in range(len(ref)))
    return {'correct':n,'unmatched_emissions':len(stock)-n,'omitted_commands':len(ref)-n,
            'reference_commands':len(ref),'emissions':len(stock)}

def evaluate(seal,mid):
    band=seal['band']
    if seal['target_wave_sha256']!=WAV_SHA[band] or seal['clock_wave_sha256']!=MIX:
        raise ValueError('No aplicar las referencias de solo a otra señal')
    out={'clock':seal['clock'],'expected_bpm':126,'scope':band,'state':'NO_COMPARABLE_CLOCK',
         'target_sha256':seal['target_wave_sha256'],'emissions_sha256':seal['target_emissions_sha256'],
         'reference_midi_sha256':MIDI_SHA,'confidence':None,'selection':'BLOCKED_FOR_SELECTION'}
    if seal['state']!='DIAGNOSTIC' or seal['clock']['bpm']!=126:
        return out
    fs=seal['sample_rate']
    seconds=seal['frames']/fs
    r=reference(mid,band)
    r_in=[x for x in r if expand.BANDS[band][0]<=x[0]<=expand.BANDS[band][1]]
    rb,rbad,rstats=expand.project(r_in,expand.BANDS[band],126,seconds,1/fs)
    pb=seal['bars']
    if len(rb)!=len(pb):
        raise ValueError('Geometría distinta')
    classified=[]
    metrics={}
    for L in expand.v304.LENGTHS:
        E={v['bar0']:v for v in seal['candidates'] if v['length']==L}
        rc=Counter()
        for i in range(0,len(rb)-2*L+1,L):
            a=expand.signatures(rb,L,i)
            b=expand.signatures(rb,L,i+L)
            if any(j in rbad for j in range(i,i+2*L)):
                if i in E: rc['ambiguous']+=1
                continue
            target=a==b and sum(a.values())>=2
            rc['reference_repetitions']+=target
            if i not in E:
                rc['missed_reference_repetitions']+=target
                continue
            x=expand.signatures(pb,L,i)
            y=expand.signatures(pb,L,i+L)
            shape=E[i]['shape']
            if shape=='AMBIGUOUS':
                status='AMBIGUOUS'
            elif target and x==y==a:
                status='EXACT'
            elif target and sum((x&a).values()) and sum((y&b).values()):
                status='PARTIAL'
            else:
                status='NOT_CORROBORATED'
            rc[status.lower()]+=1
            rc['missed_reference_repetitions']+=target and status!='EXACT'
            rc['proposed_or_flagged']+=1
            if status=='EXACT':
                classified.append({'bar0':i,'length':L,'example_eligible':True,'steps_per_occurrence':sum(x.values())})
        metrics[L]=dict(rc)
    R=expand.signatures(rb,len(rb),0)
    P=expand.signatures(pb,len(pb),0)
    out.update(state='EVALUATED',stock_rows_valid=seal['stock_rows_valid'],bars=len(rb),bad_bars=len(seal['bad_bars']),
        ref_bad_bars=len(rbad),reference_in_band=len(r_in),reference_out_of_band=len(r)-len(r_in),ref_stats=rstats,
        inferred_stats=seal['stats'],steps={'matched':sum((R&P).values()),'omitted':sum((R-P).values()),
        'unmatched_emitted':sum((P-R).values())},attack=compare_notes(r_in,seal['stock'],False),
        complete_command=compare_notes(r_in,seal['stock'],True),repetitions=metrics,eligible_private_examples=classified)
    return out

if __name__=='__main__':
    raw,mid=sys.argv[1:]
    seal=json.loads(Path(raw).read_bytes())
    d=evaluate(seal,mid)
    d['sealed_sha256']=digest(raw)
    print(json.dumps(d,indent=2,sort_keys=True,allow_nan=False))

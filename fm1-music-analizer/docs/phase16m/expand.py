"""Ampliación de 304. Esta etapa nunca lee MIDI ni referencias."""
from collections import Counter
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase16k'))
import patterns as v304

BANDS={'grave':(28,47),'melodico':(48,84)}

def read_wave(path):
    rate,raw=wavfile.read(path)
    if rate<=0 or raw.ndim!=2 or raw.shape[1]!=2:
        raise ValueError('Solo WAV estéreo')
    if raw.dtype.kind=='i' and raw.dtype.itemsize==2:
        return rate,raw.astype(np.float64)/32768.0,'PCM16'
    if raw.dtype.kind=='f' and np.isfinite(raw).all():
        return rate,raw,'FLOAT'
    raise ValueError('Solo PCM16 firmado o FLOAT finito')

def rows_for(wav, path, seconds):
    rows=json.loads(Path(path).read_bytes())
    if rows['wav_sha256'] != v304.digest(wav):
        raise ValueError('WAV y emisiones no vinculados')
    a=rows['notes'] if 'notes' in rows else rows['grouped']
    return v304.physical([(x['pitch'],x['onset'],x['end']) for x in a],seconds)

def project(rows, band, bpm, duration, frame_tolerance):
    step=60/bpm/4
    bars=[[] for _ in range(math.floor((duration+frame_tolerance)/(16*step)))]
    bad=set()
    stats=Counter()
    for idx,(p,a,b) in enumerate(rows):
        if not band[0]<=p<=band[1]:
            continue
        if a>=16*len(bars)*step:
            stats['tail']+=1
            continue
        j=math.floor(a/step+.5)
        rawbar=int(a/(16*step))
        bar,pos=divmod(j,16)
        if bar>=len(bars) or abs(a/step-j)>v304.STEP_GATE+1e-10:
            bad.add(rawbar)
            if bar<len(bars):
                bad.add(bar)
            stats['offgrid']+=1
            continue
        if any((pos,p)==(x[0],x[1]) for x in bars[bar]):
            bad.add(bar)
            stats['duplicate']+=1
        stats['assigned']+=1
        bars[bar].append((pos,p,idx,a))
    return bars,bad,dict(stats)

def signatures(bars, length, start):
    return Counter((16*j+s,p) for j in range(length) for s,p,*_ in bars[start+j])

def inspect(bars,bad):
    pairs=[]
    for L in v304.LENGTHS:
        for i in range(0,len(bars)-2*L+1,L):
            a=signatures(bars,L,i)
            b=signatures(bars,L,i+L)
            if sum((a|b).values())<2:
                continue
            share=sum((a&b).values())
            total=sum((a|b).values())
            if any(j in bad for j in range(i,i+2*L)):
                verdict='AMBIGUOUS'
            elif a==b and share>=2:
                verdict='REPEATED'
            elif share>=2 and 4*share>=3*total:
                verdict='PARTIAL'
            else:
                continue
            pairs.append({'bar0':i,'length':L,'shape':verdict,'common_count':share,'union_count':total})
    return pairs

def extract(mix,mix_notes,target,target_notes,band):
    fs,x,fmt=read_wave(mix)
    if Path(mix).resolve()==Path(target).resolve():
        ft,z,ft_fmt=fs,x,fmt
    else:
        ft,z,ft_fmt=read_wave(target)
    if ft!=fs or len(x)!=len(z):
        raise ValueError('La entrada explícita de reloj requiere misma geometría; alinear externamente')
    duration=len(x)/fs
    mixrows=rows_for(mix,mix_notes,duration)
    rows=rows_for(target,target_notes,duration)
    c=v304.clock(x,fs,[r[1] for r in mixrows])
    out={'clock':c,'meter_hypothesis':[4,4],'sequence_origin_sample':0,
         'state':'ABSTAIN_CLOCK','sample_rate':fs,'frames':len(z),'format':ft_fmt,
         'clock_wave_sha256':v304.digest(mix),'clock_emissions_sha256':v304.digest(mix_notes),
         'target_wave_sha256':v304.digest(target),'target_emissions_sha256':v304.digest(target_notes),
         'band':band,'confidence':None,'selection':'BLOCKED_FOR_SELECTION','stock_rows_valid':len(rows)}
    if c and c['accepted']:
        b,bad,stats=project(rows,BANDS[band],c['bpm'],duration,1/fs)
        out.update(state='DIAGNOSTIC',bars=b,bad_bars=sorted(bad),stats=stats,candidates=inspect(b,bad),
                   stock=[r for r in rows if BANDS[band][0]<=r[0]<=BANDS[band][1]])
    return out

if __name__=='__main__':
    print(json.dumps(extract(*sys.argv[1:]),sort_keys=True,allow_nan=False))

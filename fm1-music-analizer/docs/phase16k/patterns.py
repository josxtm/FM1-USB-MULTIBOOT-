"""Extractor experimental. WAV + emisiones stock; no lee referencias."""
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile

BPM = range(100, 161)
BAND = (28, 47)
LENGTHS = (1, 2, 4)
GRID = 4                           # 1/16, bajo hipótesis 4/4
STEP_GATE = .35                    # fracción, fuera se conserva como abstención
CONFIDENCE = None

def stock(wav, path):
    d = json.loads(path.read_bytes())
    if d['wav_sha256'] != wav:
        raise ValueError('Emisiones sin vínculo con este WAV')
    return [(v['pitch'], v['onset'], v['end']) for v in d['grouped']]

def physical(rows, duration):
    return [r for r in rows if isinstance(r[0],int) and 0<=r[0]<=127
            and all(math.isfinite(z) for z in r[1:]) and 0<=r[1]<r[2]<=duration]

def clock(x, rate, attacks):
    # Envolvente de diferencia (10 ms); flujo positivo sin mezclar canales.
    hop=max(1,round(.01*rate))
    z=np.diff(x,axis=0,prepend=x[:1])
    n=len(z)//hop
    if n<800 or len(attacks)<8:
        return None
    h=np.sqrt(np.mean(z[:n*hop].reshape(n,hop,-1)**2,axis=(1,2)))
    f=np.maximum(0,np.diff(np.log(np.maximum(h,1e-8)),prepend=np.log(max(h[0],1e-8))))
    f=np.minimum(f,np.percentile(f,95))
    if f.sum()<=1e-9:
        return None
    t=np.arange(n)*hop/rate
    A=np.asarray(attacks)
    rows=[]
    for bpm in BPM:
        hz=bpm/60
        flux=sum(abs(np.dot(f,np.exp(-2j*np.pi*k*hz*t))) for k in (1,2,4))/f.sum()/3
        attack=float(np.cos(2*np.pi*GRID*hz*A).mean())
        rows.append((.70*attack+.30*flux,bpm,attack,float(flux)))
    first,second=sorted(rows,reverse=True)[:2]
    score,bpm,a,f=first
    return dict(bpm=bpm,score=score,margin=first[0]-second[0],attack=a,flux=f,
                accepted=bool(a>=.55 and f>=.025 and first[0]-second[0]>=.025))

def patterns(rows, bpm, duration, frame_tolerance):
    step=60/bpm/GRID
    nbar=math.floor((duration+frame_tolerance)/(16*step))
    bars=[[] for _ in range(nbar)]
    bad=set()
    stats={'in_bar_rows':0,'off_grid':0,'duplicate':0,'edge_unassigned':0,'tail_rows':0}
    for p,a,b in rows:
        if not BAND[0]<=p<=BAND[1]:
            continue
        if a>=16*nbar*step:
            stats['tail_rows']+=1
            continue
        stats['in_bar_rows']+=1
        rawbar=int(a/(16*step))
        j=math.floor(a/step+.5)
        if not 0<=j<16*nbar:
            bad.add(rawbar); stats['edge_unassigned']+=1; continue
        i,jj=divmod(j,16)
        if abs(a/step-j)>STEP_GATE+1e-10:
            stats['off_grid']+=1
            bad.update((rawbar,i))
            continue
        token=(jj,p)
        if token in bars[i]:
            bad.add(i); stats['duplicate']+=1
        bars[i].append(token)
    return bars,bad,stats

def repeats(bars,bad):
    out=[]
    for L in LENGTHS:
        blocks=[]
        for i in range(0,len(bars)-L+1,L):
            sig=tuple(sorted((16*j+s,p) for j in range(L) for s,p in bars[i+j]))
            blocks.append(None if len(sig)<2 or any(i+j in bad for j in range(L)) else sig)
        for k,(a,b) in enumerate(zip(blocks,blocks[1:])):
            if a is not None and a==b:
                out.append({'start_bar_zero':k*L,'bars':L,'steps':[list(x) for x in a]})
    return out

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def extract(wav, emissions):
    w=Path(wav); j=Path(emissions)
    dw=digest(w)
    rate,x=wavfile.read(w)
    if x.dtype.kind!='f' or x.ndim!=2 or not np.isfinite(x).all():
        raise ValueError('Requiere WAV float multicanal finito sin recorte')
    duration=len(x)/rate
    r=physical(stock(dw,j),duration)
    c=clock(x,rate,[v[1] for v in r])
    out={'wav_sha256':dw,'stock_sha256':digest(j),'rate':int(rate),'frames':len(x),'stock_physical':len(r),
         'clock':c,'meter_hypothesis':[4,4],'sequence_origin_sample':0,'confidence':CONFIDENCE,
         'state':'ABSTAIN_CLOCK','patterns':[]}
    if c and c['accepted']:
        bars,bad,stats=patterns(r,c['bpm'],duration,1/rate)
        out.update(state='DIAGNOSTIC', pattern_stats=stats, abstained_bars=sorted(bad), bars=bars,
                   patterns=repeats(bars,bad))
    return out

if __name__=='__main__':
    print(json.dumps(extract(*sys.argv[1:]),sort_keys=True,allow_nan=False))

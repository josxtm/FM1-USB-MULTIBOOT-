"""One fixed PCM-only tempo estimator; no reference, transcriber or beat-origin input."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy import signal
from scipy.fft import rfft, irfft, next_fast_len
from scipy.io import wavfile

PRIOR=(100,160)
AUDIT=(50,320)
BANDS=(35,180,450,1250,3500,8001)
MIN_S=5.0
MIN_HOP_COUNT=12
SCORE_MIN=.18
GAP_MIN=.035
ALIAS_EXCESS_MAX=.18
STABILITY_MAX=2

def novelty(x,rate):
    x=np.asarray(x,dtype=np.float64)
    if rate<16000 or x.ndim!=2 or len(x)<rate*MIN_S or not np.isfinite(x).all():
        raise ValueError('Need finite multichannel PCM >=5 s at >=16 kHz')
    if x.shape[1] not in (1,2):
        raise ValueError('Channel count')
    n=2*round(.032*rate/2)
    hop=round(.01*rate)
    hz,_,spec=signal.stft(x.T,fs=rate,window='hann',nperseg=n,noverlap=n-hop,
        boundary=None,padded=False,axis=-1)
    power=np.mean(np.abs(spec)**2,axis=0)
    cols=[]
    energies=[]
    for lo,hi in zip(BANDS,BANDS[1:]):
        p=power[(hz>=lo)&(hz<hi)].sum(axis=0)
        energies.append(np.sqrt(p))
    scale=max((float(np.max(p)) for p in energies),default=0.)
    if scale<1e-8:
        return np.zeros(power.shape[-1]),hop/rate,0
    for p in energies:
        if np.max(p)<scale*.003:
            continue
        floor=max(scale*.003,np.percentile(p,60)*.15)
        log=np.log1p(p/floor)
        pos=np.maximum(np.diff(log,prepend=log[:1]),0.)
        cap=np.percentile(pos,95)
        if cap>1e-6:
            cols.append(np.minimum(pos,cap)/cap)
    if not cols:
        return np.zeros(power.shape[-1]),hop/rate,0
    return np.mean(cols,axis=0),hop/rate,len(cols)

def correlate(y,dt):
    if len(y)*dt<MIN_S or np.count_nonzero(y>.05)<MIN_HOP_COUNT:
        return None
    y=y-y.mean()
    square=np.concatenate(([0.],np.cumsum(y*y)))
    total=square[-1]
    if total<1e-9:
        return None
    n=len(y); length=next_fast_len(2*n-1)
    freqs=rfft(y,length)
    corr=irfft(freqs*np.conj(freqs),length)
    lc=int(np.ceil(2*60/(AUDIT[0]*dt)))+2
    if n<=lc:
        return None
    j=np.arange(lc)
    d=np.sqrt(np.maximum(square[n-j]*(total-square[j]),1e-24))
    r=np.clip(corr[:lc]/d,-1.,1.)
    def q(t):
        return np.interp(t/dt,j,r)
    bpm=np.arange(AUDIT[0],AUDIT[1]+1)
    period=60/bpm
    s=.55*q(period)+.35*q(2*period)+.10*q(period/2)
    return dict(zip(map(int,bpm),map(float,s)))

def best(scores, candidates):
    return min(candidates,key=lambda b:(-scores[b],b))

def clock_from_novelty(y,dt):
    out={'bpm':None,'accepted':False,'confidence':None,'selection':'BLOCKED_FOR_SELECTION',
         'prior_bpm':list(PRIOR),'audit_bpm':list(AUDIT)}
    halves=(y[:len(y)//2],y[len(y)//2:])
    f=correlate(y,dt)
    l,r=(correlate(h,dt) for h in halves)
    if f is None or l is None or r is None:
        return {**out,'reason':'INSUFFICIENT_ACTIVITY_OR_DURATION'}
    c=range(PRIOR[0],PRIOR[1]+1)
    b=best(f,c)
    non_neighbor=best(f,[i for i in c if abs(i-b)>3])
    windows=[best(s,c) for s in (l,r)]
    aliases={}
    for label,t in [('half',b/2),('double',b*2)]:
        region=[i for i in range(AUDIT[0],AUDIT[1]+1) if abs(i-t)<=2]
        if region:
            p=best(f,region)
            aliases[label]={'bpm':p,'score':f[p],'delta_vs_selected':f[p]-f[b]}
    result={**out,'candidate_bpm':b,'score':f[b],'gap':f[b]-f[non_neighbor],
            'next_non_neighbor_bpm':non_neighbor,'halves_bpm':windows,
            'half_spread_bpm':abs(windows[0]-windows[1]),'alias_peaks':aliases,
            'unrestricted_candidate_bpm':best(f,f)}
    if f[b]<SCORE_MIN or result['gap']<GAP_MIN:
        return {**result,'reason':'LOW_SUPPORT_OR_AMBIGUOUS_PRIOR'}
    if any(v['delta_vs_selected']>ALIAS_EXCESS_MAX for v in aliases.values()):
        return {**result,'reason':'HALF_OR_DOUBLE_DOMINATES'}
    if any(abs(v-b)>STABILITY_MAX for v in windows) or result['half_spread_bpm']>STABILITY_MAX:
        return {**result,'reason':'UNSTABLE_HALVES'}
    return {**result,'accepted':True,'bpm':b,'reason':'ACCEPTED_PRIOR_SCOPED'}

def estimate(rate,x):
    y,dt,n=novelty(x,rate)
    return {**clock_from_novelty(y,dt),'flux_bands_used':n}

def run(wav):
    fs,raw=wavfile.read(wav)
    if raw.dtype.kind=='f':
        x=raw
        pcm=raw.astype('<f4',copy=False).tobytes() if raw.dtype.itemsize==4 else raw.astype('<f8',copy=False).tobytes()
    elif raw.dtype.kind=='i' and raw.dtype.itemsize==2:
        x=raw.astype(np.float64)/32768
        pcm=raw.astype('<i2',copy=False).tobytes()
    else:
        raise ValueError('Unsupported native PCM format')
    if x.ndim==1:
        x=x[:,None]
    return {**estimate(fs,x),
            'pcm_sha256':hashlib.sha256(pcm).hexdigest(),
            'wav_sha256':hashlib.sha256(Path(wav).read_bytes()).hexdigest(),
            'frames':len(x),'sample_rate':fs}
if __name__=='__main__':
    print(json.dumps(run(sys.argv[1]),sort_keys=True,allow_nan=False))

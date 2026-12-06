"""307: asignación armónica competitiva, sin leer stems ni MIDI."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import wavfile
from scipy import signal

N, H, K = 4096, 1024, 20
BANDS = {"grave": (28,47), "melodico": (48,84)}
PAD, RATIO, FLOOR = .025, 1.3, .12

def select(tracks, bands=BANDS):
    """Una pista por registro, sin GM ni nombres del render; diagnóstico, no fuente confirmada."""
    out={}
    for role,(lo,hi) in bands.items():
        rank=[]
        for i,rs in enumerate(tracks):
            notes=[r for r in rs if lo<=r[0]<=hi]
            if len(notes)<8 or 4*len(notes)<3*len(rs):
                continue
            edges=sorted([(a,1) for _,a,b in rs]+[(b,-1) for _,a,b in rs])
            n=0
            prev=edges[0][0]
            occupied=overlap=0.
            for t,delta in edges:
                occupied+=(t-prev)*(n>0)
                overlap+=(t-prev)*(n>1)
                n+=delta
                prev=t
            if not occupied or overlap/occupied>.20:
                continue
            lengths=[b-a for _,a,b in notes]
            rank.append(((sum(lengths),len(notes),0) if role=="grave"
                       else (float(np.median(lengths)),len(notes),0),i))
        rank.sort(reverse=True)
        if rank and (len(rank)==1 or rank[0][0]!=rank[1][0]):
            out[role]=rank[0][1]
    return out

def groupmap(rows, fs, times):
    g=np.zeros((N//2+1,len(times)),np.float32)
    df=fs/N
    kernels={}
    for p,a,b in rows:
        l,r=times.searchsorted([a-PAD,b+PAD])
        if l==r:
            continue
        if p not in kernels:
            f=440*2**((p-69)/12)
            h=np.zeros(g.shape[0],np.float32)
            for k in range(1,K+1):
                center=f*k/df
                if center>=len(h):
                    break
                width=max(1.,.006*center)
                idx=np.arange(max(0,int(center-3*width)),min(len(h),int(center+3*width)+1))
                val=np.exp(-.5*((idx-center)/width)**2)/np.sqrt(k)
                h[idx]=np.maximum(h[idx],val)
            kernels[p]=h
        q=kernels[p][:,None]
        np.maximum(g[:,l:r],q,out=g[:,l:r])
    return g

def joint_masks(maps):
    if not maps:
        raise ValueError("No hay grupos")
    den=np.full_like(maps[0],FLOOR**2)
    for m in maps:
        den+=m*m
    maxs=np.maximum.reduce(maps)
    count=sum(m==maxs for m in maps)
    second=np.maximum.reduce([np.where(m<maxs,m,0) for m in maps])
    return [np.where((m==maxs)&(count==1)&(m>RATIO*second), m*m/den,0) for m in maps]

def split(audio, fs, tracks, selection):
    frequencies,t,s=signal.stft(audio.T,fs=fs,window="hann",nperseg=N,noverlap=N-H)
    maps=[groupmap(r,fs,t) for r in tracks]
    masks=joint_masks(maps)
    estimates={}
    for role,i in selection.items():
        _,x=signal.istft(s*masks[i][None,:,:],fs=fs,window="hann",nperseg=N,noverlap=N-H)
        estimates[role]=x.T[:len(audio)].astype(np.float32)
    residual=audio-sum(estimates.values())
    if not all(np.isfinite(v).all() for v in [residual,*estimates.values()]):
        raise ValueError("Separación no finita")
    return estimates,residual

def main(wav, groups, out):
    from runner import digest, MIX_SHA, load_stock
    if digest(wav)!=MIX_SHA:
        raise ValueError("No es la mezcla original")
    fs,x=wavfile.read(wav)
    if fs!=44100 or x.shape!=(1344000,2) or x.dtype!=np.int16:
        raise ValueError("Geometría distinta")
    x=x.astype(np.float32)/32768
    tracks,counts=load_stock(groups,len(x)/fs)
    roles=select(tracks)
    est,res=split(x,fs,tracks,roles)
    d=Path(out)
    d.mkdir(exist_ok=False)
    for name,y in {**est,"residual":res}.items():
        wavfile.write(d/f"{name}.wav",fs,y)
    return {"mix_sha256":MIX_SHA,"group_sha256":digest(groups),"roles":roles,"counts":counts,
            "sums_error_max":float(np.max(np.abs(x-(res+sum(est.values()))))),
            "outputs":{name:digest(d/f"{name}.wav") for name in [*est,"residual"]},
            "confidence":None,"selection":"BLOCKED_FOR_SELECTION"}

if __name__=="__main__":
    print(json.dumps(main(*sys.argv[1:]),sort_keys=True,allow_nan=False))

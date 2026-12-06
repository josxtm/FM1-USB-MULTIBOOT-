"""One experimental detector: RAW-backed held-out envelope break. No references."""
import numpy as np
from scipy.signal import resample_poly
from math import gcd

SR=22050
X=np.arange(-12,13,dtype=float)/12
FLOOR=1e-5
MIN_PEAK=.001
MIN_GAIN=.25
MIN_VALLEY=2.
MIN_HARMONICS=3
CUBIC=np.column_stack([X**k for k in range(4)])
BEFORE=X<0
PIECE=np.column_stack((BEFORE,BEFORE*X,~BEFORE,(~BEFORE)*X))
FOLDS=[np.arange(len(X))%2==i for i in range(2)]
W=2*round(.014*SR)
HANN=np.hanning(W)
WINNORM=2/HANN.sum()
OFF=np.round(X*.120*SR).astype(int)

def wave_model(x):
    y=np.asarray(x,float)
    if y.ndim!=2 or y.shape[1]!=len(X):raise ValueError('forma harmónica inesperada')
    log=20*np.log10(np.maximum(y,FLOOR))
    results=[]
    for ampl,z in zip(y,log):
        err=[]
        for A in [CUBIC,PIECE]:
            el=[]
            for train in FOLDS:
                fit=np.linalg.lstsq(A[train],z[train],rcond=None)[0]
                el.extend((z[~train]-A[~train]@fit)**2)
            err.append(float(np.mean(el)))
        gain=1-err[1]/max(err[0],1e-8)
        depth=min(np.median(z[:6]),np.median(z[-6:]))-np.median(z[11:14])
        results.append(bool((np.max(ampl)>=MIN_PEAK) and np.isfinite(gain) and gain>=MIN_GAIN and depth>=MIN_VALLEY))
    return sum(results)

def compress_ranges(es):
    return [tuple(map(float,e[:3])) for e in es if len(e)>=3 and np.isfinite(e[:3]).all() and e[2]>e[1]]

def locate(raw,stock,duration):
    st=compress_ranges(stock)
    ra=compress_ranges(raw)
    if len(st)!=len(stock) or len(ra)!=len(raw):
        raise ValueError('eventos no finitos o inválidos')
    test=[]; audit={'outside_or_no_owner':0,'owner_ambiguity':0,'raw_predecessor_ambiguous':0,'bad_interval':0}
    for (p,a,b) in ra:
        if not .5<=a<=duration-.5:
            audit['outside_or_no_owner']+=1; continue
        overlap=[(i,x) for i,x in enumerate(st) if x[0]==p and x[1]<a+.03 and x[2]>a-.02]
        owner=[(i,x) for i,x in overlap if a-x[1]>=.09 and x[2]-a>=.04]
        if not owner:
            audit['outside_or_no_owner']+=1
            continue
        if len(overlap)!=1:
            audit['owner_ambiguity']+=1
            continue
        ix,(_,s,t)=owner[0]
        prev=[r for r in ra if r[0]==p and abs(s-r[1])<=.05 and -.120<=r[2]-a<=.025]
        if len(prev)!=1:
            audit['raw_predecessor_ambiguous']+=1
            continue
        left_end=min(a,prev[0][2]); right_end=min(t,b)
        assert s<a
        if left_end-s<.055 or right_end-a<.055:
            audit['bad_interval']+=1
            continue
        test.append((ix,(int(p),s,left_end),(int(p),a,right_end)))
    return test,audit

def propose(pcm,rate,raw,stock):
    a=np.asarray(pcm)
    if a.dtype.kind=='i':a=a.astype(np.float32)/(-np.iinfo(a.dtype).min)
    else:a=a.astype(np.float32)
    if a.ndim==2:a=a.mean(axis=1)
    if a.ndim!=1 or not np.isfinite(a).all() or rate<=0:raise ValueError('PCM inválido')
    d=gcd(SR,int(rate))
    x=resample_poly(a,SR//d,int(rate)//d)
    candidates,audit=locate(raw,stock,len(a)/rate)
    audit.update({'evaluated':0,'wave_abstention':0,'multiple_proposals_same_owner':0,'accepted':0})
    accepted=[]
    for ix,left,right in candidates:
        p,on,_=right
        centers=round(on*SR)+OFF
        idx=centers[:,None]+np.arange(W)[None,:]-W//2
        if idx.min()<0 or idx.max()>=len(x):
            audit['wave_abstention']+=1
            continue
        rows=x[idx].astype(float)
        rows=(rows-np.sum(rows*HANN,axis=1,keepdims=True)/HANN.sum())*HANN
        hz=440*2**((p-69)/12)*np.arange(1,7)
        basis=np.exp(-2j*np.pi*hz[:,None]*np.arange(W)[None,:]/SR)
        z=np.abs(basis@rows.T)*WINNORM
        audit['evaluated']+=1
        winners=wave_model(z)
        if winners<MIN_HARMONICS:
            audit['wave_abstention']+=1
            continue
        accepted.append((ix,left,right,winners))
    out=[(ix,a,b,w) for ix,a,b,w in accepted if sum(q[0]==ix for q in accepted)==1]
    audit['multiple_proposals_same_owner']=len(accepted)-len(out)
    audit['accepted']=len(out)
    return out,audit

def apply(stock,ops):
    accepted={ix:(a,b) for ix,a,b,_ in ops}
    if len(accepted)!=len(ops) or any(ix<0 or ix>=len(stock) for ix in accepted):
        raise ValueError('operación ambigua')
    out=[]
    for i,st in enumerate(stock):
        if i not in accepted:
            out.append(st);continue
        l,r=accepted[i]
        p,a,b=st[:3]
        if not (l[0]==r[0]==p and l[1]==a and a<l[2]<=r[1]<r[2]<=b):
            raise ValueError('operación no preserva identidad de ataque del propietario')
        out.extend([list(l),list(r)])
    return out

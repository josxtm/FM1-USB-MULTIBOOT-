"""Experimental, additive-only. No refs or labels accepted by the proposer."""
import numpy as np

def conflicts(x,y):
    p,a,b=x[:3]; q,c,d=y[:3]
    return p==q and (abs(a-c)<=.100 or min(b,d)-max(a,c)>.020)

def propose(stock,left,right,original_onset,original_note,times,duration,lo,hi):
    def window_bound(n):
        p,a,b=n[:3]
        return lo<=p<=hi and .5<=a<b<=duration-.5
    L=[n for n in left if window_bound(n)]
    R=[n for n in right if window_bound(n)]
    lp=[[j for j,y in enumerate(R) if x[0]==y[0] and abs(x[1]-y[1])<=.035 and abs(x[2]-y[2])<=.075] for x in L]
    count=np.bincount([j for js in lp for j in js],minlength=len(R))
    reject={k:0 for k in ('no_unique_pair','original_support','baseline_conflict','proposal_conflict')}
    out=[]
    for i,js in enumerate(lp):
        if len(js)!=1 or count[js[0]]!=1:
            reject['no_unique_pair']+=1
            continue
        p,a,b=L[i][:3]; _,c,d=R[js[0]][:3]
        x=(p,(a+c)/2,(b+d)/2)
        _,a,b=x
        onset=(times>=a-.045)&(times<=a+.045)
        frame=(times>=a)&(times<=min(a+.1,b))
        if (p-21>=original_note.shape[1] or not onset.any() or frame.sum()<4
            or np.nanmax(original_onset[onset,p-21])<.20
            or np.nanmedian(original_note[frame,p-21])<.20
            or not np.isfinite(original_onset[onset,p-21]).all()
            or not np.isfinite(original_note[frame,p-21]).all()):
            reject['original_support']+=1
            continue
        if any(conflicts(x,y) for y in stock):
            reject['baseline_conflict']+=1
            continue
        out.append(x)
    accept=[]
    for i,x in enumerate(out):
        if any(conflicts(x,y) for j,y in enumerate(out) if i!=j):
            reject['proposal_conflict']+=1
        else: accept.append(x)
    return accept,reject,len(L),len(R)

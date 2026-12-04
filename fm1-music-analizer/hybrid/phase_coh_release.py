"""Opt-in periodicity-loss end proposals; never modifies stock detections."""
import math


def propose_release(audio, notes, sample_rate=16000, *, source_verified=False):
 import numpy as np
 audio=np.asarray(audio,dtype=float)
 if sample_rate!=16000 or audio.ndim!=1 or not np.isfinite(audio).all():raise ValueError('finite mono 16 kHz audio required')
 duration=len(audio)/sample_rate;out=[]
 for index,note in enumerate(notes):
  p=note['pitch'];start=note['onset'];end=note['end'];candidate=None;reason='insufficient evidence'
  if source_verified is not True:
   out.append({'index':index,'proposed_end':None,'reason':'source not corroborated'});continue
  if not (isinstance(p,int) and 0<=p<=127 and math.isfinite(start) and math.isfinite(end) and 0<=start<end<=duration):
   out.append({'index':index,'proposed_end':None,'reason':'invalid or unsupported stock interval'});continue
  length=end-start
  if length<.26:
   out.append({'index':index,'proposed_end':None,'reason':'note too short'});continue
  f=440*2**((p-69)/12); center=start+min(.19,length/2);half=round(.065*sample_rate);mid=round(center*sample_rate)
  if mid-half<0 or mid+half>len(audio) or 2*half<1600:
   out.append({'index':index,'proposed_end':None,'reason':'pitch window outside audio'});continue
  samples=audio[mid-half:mid+half];w=np.hanning(len(samples));coords=np.arange(len(samples))/sample_rate
  frequencies=f*2**(np.arange(-25,26,5)/1200)
  projections=np.abs(np.exp(-2j*np.pi*frequencies[:,None]*coords)@(samples*w))
  best=int(np.argmax(projections))
  if best in (0,10) or projections[best]<.006:
   out.append({'index':index,'proposed_end':None,'reason':'pitch evidence insufficient or edge maximum'});continue
  f_est=frequencies[best];half=round(max(.06,4/f)/2*sample_rate)
  if half>1000:
   out.append({'index':index,'proposed_end':None,'reason':'window too long'});continue
  startgrid=max(start+.12,end-.46);endgrid=end-.06
  centers=np.rint(np.arange(startgrid-.11,endgrid+.125+1e-8,.01)*sample_rate)/sample_rate;offsets=np.arange(-half,half);window=np.hanning(2*half)
  E=[];C=[];H=[];valid=[]
  for t in centers:
   mid=round(t*sample_rate);ix=mid+offsets; shifted=ix+sample_rate/f_est
   if ix[0]<0 or shifted[-1]>=len(audio)-1 or ix[-1]>=len(audio):
    E.append(0);C.append(0);H.append([0]*4);valid.append(False);continue
   v=audio[ix];lower=np.floor(shifted).astype(int);weight=shifted-lower;z=audio[lower]*(1-weight)+audio[lower+1]*weight;D=float(np.sum(window*(v*v+z*z)));c=float(np.clip(2*np.sum(window*v*z)/max(D,1e-14),-1,1))
   C.append(c);E.append(max(0,D)*max(0,c));valid.append(True)
   H.append([float(abs(np.sum(window*v*np.exp(-2j*np.pi*f_est*h*ix/sample_rate)))*2/np.sum(window)) for h in range(1,5)])
  E=np.array(E);C=np.array(C);H=np.array(H);valid=np.array(valid);choices=[]
  if valid.sum()<24:
   out.append({'index':index,'proposed_end':None,'reason':'insufficient valid centers'});continue
  for j,t in enumerate(centers):
   if j<9 or j+12>=len(centers) or t<max(startgrid,start+.18)-1e-8 or t>endgrid+1e-8 or not valid[j-9:j+13].all():continue
   conflict=False
   for other_idx,other in enumerate(notes):
    if index==other_idx or other['onset']>=t+.12 or other['end']<=t-.08:continue
    fo=440*2**((other['pitch']-69)/12)
    if any(abs(h*f_est-k*fo)<14 for h in range(1,5) for k in range(1,5)):
     conflict=True;break
   if conflict:continue
   left=E[j-9:j-3];right=E[j+4:j+13];m=float(np.median(left))
   hmed=np.median(H[j-9:j-3],axis=0);hmax=float(np.max(H[j-9:j-3]))
   if m<.00025 or max(right)>m*10**(-18/10) or np.count_nonzero(C[j-9:j-3]>=.86)<5 or np.median(C[j+4:j+13])>.42:continue
   if hmax<=0 or np.count_nonzero(hmed>=.08*hmax)<2:continue
   if E[j-1]>=.22*m and E[j]<.22*m:choices.append(round(float(t),5))
  if len(choices)==1:candidate=choices[0];reason='periodicity loss proposal'
  elif len(choices)>1:reason='ambiguous transitions'
  out.append({'index':index,'proposed_end':candidate,'reason':reason})
 return out

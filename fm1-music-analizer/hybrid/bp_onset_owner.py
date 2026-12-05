"""Experimental BP-ONSET-OWNER policy on supplied provenance; never enabled by default.

This policy does not infer a decoder trace. Caller must independently supply and
validate Dot's trace contract and use mono float PCM normalized to 16 kHz.
"""
import math

def propose(notes,candidates,audio,sample_rate=16000):
 import numpy as np
 if sample_rate!=16000: raise ValueError('16 kHz PCM required')
 audio=np.asarray(audio,dtype=float)
 if audio.ndim!=1 or not np.isfinite(audio).all():raise ValueError('finite mono PCM required')
 results=[]; corrected=[dict(n) for n in notes]
 for idx,n in enumerate(notes):
  p=n['pitch']; late=n['onset']; end=n['end']; decisions=[]
  for c in candidates:
   if c.get('pitch')!=p:continue
   early=c['onset']; reason=None; evidence=None
   if not (31<=p<=84 and .059-1e-12<=late-early<=.148+1e-12):reason='outside pitch or time range'
   elif c.get('reason')!='mask' or c.get('unmasked_frames',0)<12:reason='insufficient unmasked provenance'
   elif c.get('owner_pitch')!=p or abs(c.get('owner_onset',-100)-late)>1e-8:reason='owner mismatch'
   elif c.get('owner_tie',False):reason='ambiguous owner'
   elif any(j!=idx and other['pitch']==p and other['onset']<late and other['end']>early for j,other in enumerate(notes)):reason='another same-pitch note overlaps interval'
   else:
    f=440*2**((p-69)/12); half=math.floor(max(.018,1.05/f)*sample_rate); win=np.hanning(2*half)
    def projection(center,harmonic=1):
     mid=round(center*sample_rate);lo=mid-half;hi=mid+half
     if lo<0 or hi>len(audio):return None
     ix=np.arange(lo,hi);return 2*np.sum(audio[lo:hi]*win*np.exp(-2j*np.pi*f*harmonic*ix/sample_rate))/np.sum(win)
    def observations(t,late_group=False,harmonic=1):
     offsets=(-.068,-.052,-.038,.023,.039,.052)
     return [projection(t+off+(.012 if late_group and j<3 else 0),harmonic) for j,off in enumerate(offsets)]
    z1=observations(early);z2=observations(late,True)
    if any(z is None for z in z1+z2):reason='insufficient audio at boundary'
    else:
     B,E,P,L=(float(np.median(np.abs(group))) for group in (z1[:3],z1[3:],z2[:3],z2[3:]))
     def coherence(z):return abs(sum(z))/max(1e-8,sum(abs(x) for x in z))
     phase=abs(float(np.angle(sum(z2[:3])*np.conj(sum(z2[3:])))))
     extra=[observations(late,True,h) for h in (2,3)]
     evidence={'B':B,'E':E,'P':P,'L':L,'phase_delta':phase,'coherence_before':coherence(z2[:3]),'coherence_after':coherence(z2[3:]),'late_harmonic_magnitudes':[[float(abs(z)) for z in group] for group in extra]}
     if not (E>=.0016 and E>=3.5*max(.00025,B) and E>=.37*max(.00025,L) and P>=.60*max(.00025,E) and L<=1.65*max(.00025,P) and phase<=.70 and coherence(z2[:3])>=.76 and coherence(z2[3:])>=.76):reason='acoustic evidence insufficient'
   decisions.append({'candidate_onset':early,'status':'rejected' if reason else 'eligible','reason':reason,'evidence':evidence})
  eligible=[d for d in decisions if d['status']=='eligible']
  if len(eligible)==1:
   corrected[idx]['onset']=eligible[0]['candidate_onset']; status='proposed_change'
  else:status='abstain_ambiguous' if len(eligible)>1 else 'unchanged'
  results.append({'note_index':idx,'status':status,'candidates':decisions})
 return corrected,results

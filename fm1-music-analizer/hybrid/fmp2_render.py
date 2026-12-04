"""Experimental software-only FMP2 additive renderer (zero synthetic phase)."""
import math

def render_pcm16(matrices,pitch,gate):
 import numpy as np
 if not isinstance(pitch,int) or not 40<=pitch<=68 or not .19<=gate<=.91:raise ValueError('outside validated interface range')
 if len(matrices)!=6:raise ValueError('six decoded matrices required')
 mats=[np.asarray(m,dtype=np.float64) for m in matrices]
 if [x.shape for x in mats]!=[(200,16),(82,16),(82,16),(200,16),(82,16),(82,16)] or any(not np.isfinite(x).all() or np.any(x<0) for x in mats):raise ValueError('invalid decoded matrices')
 sr=16000;t=np.arange(32000)/sr;u=t-.1;anchors=np.arange(200)*.01;grid_u=anchors-.1;signal=np.zeros_like(t);height=np.clip((pitch-48)/12,0,1); gate_mix=np.clip((gate-.19)/.53,0,1);frequency=440*2**((pitch-69)/12)
 def interp(mat,seconds,col):return np.interp(np.clip(seconds*100,0,len(mat)-1),np.arange(len(mat)),mat[:,col])
 for h in range(1,17):
  if h*frequency>.43*sr:continue
  terms=[]
  for offset in (0,3):
   sustain=interp(mats[offset],.1+np.minimum(grid_u,.695),h-1)
   hold=interp(mats[offset],.1+min(gate-.025,.695),h-1)
   release=(1-gate_mix)*interp(mats[offset+1],np.maximum(0,grid_u-gate),h-1)+gate_mix*interp(mats[offset+2],np.maximum(0,grid_u-gate),h-1)
   terms.append(np.where(grid_u<0,0,np.where(grid_u<=gate,sustain,hold*release)))
  grid_amp=(1-height)*terms[0]+height*terms[1]
  amp=np.interp(np.minimum(199,t*100),np.arange(200),grid_amp)
  signal += amp*np.sin(2*np.pi*h*frequency*u)*np.clip(u/.009,0,1)
 peak=float(np.max(np.abs(signal)));gain=min(1.,.985/peak) if peak else 1.
 pcm=np.floor(signal*gain*32767+.5).astype('<i2').tobytes()
 return pcm,{'peak':peak,'gain':gain,'note':'approximate acoustic synthesis; zero phase, not preset recovery'}

def fvs_stage(supplement,base,pitch,velocity,stage,*,chain_verified=False,calibration_norm=None,max_cosine_change=None):
 """Apply FVS1 only to one 12-harmonic stage, never to an entire FMP2 note."""
 import numpy as np
 base=np.asarray(base,dtype=np.float64)
 if base.shape!=(12,) or not np.isfinite(base).all() or np.any(base<0):raise ValueError('invalid base magnitudes')
 if stage not in (0,1):raise ValueError('stage must be 0 or 1')
 if chain_verified is not True or velocity is None or not math.isfinite(pitch) or not math.isfinite(velocity) or not 48<=pitch<=60 or not 25<=velocity<=124 or calibration_norm is None or not math.isfinite(calibration_norm) or calibration_norm<.0002 or max_cosine_change is None or not math.isfinite(max_cosine_change) or max_cosine_change<.004:
  return base.copy(),'abstained'
 shape=np.asarray(supplement['shape_log'],dtype=float).reshape(2,5,2,12);level=np.asarray(supplement['level_log'],dtype=float).reshape(2,5,2)
 speeds=[25,50,80,104,124]; height=(pitch-48)/12
 def blend(table):
  lo,hi=table[0,:,stage],table[1,:,stage]
  if lo.ndim==1:return (1-height)*np.interp(velocity,speeds,lo)+height*np.interp(velocity,speeds,hi)
  return np.array([(1-height)*np.interp(velocity,speeds,lo[:,j])+height*np.interp(velocity,speeds,hi[:,j]) for j in range(lo.shape[1])])
 ln_level=float(blend(level));norm=float(np.linalg.norm(base))
 if norm==0:return base.copy(),'abstained'
 if not supplement['enabled']:return base*np.exp(ln_level),'scalar_only'
 adjusted=np.maximum(0,(base/norm+.0005)*np.exp(blend(shape))-.0005);adjusted_norm=np.linalg.norm(adjusted)
 if adjusted_norm==0:return base.copy(),'abstained'
 return adjusted/adjusted_norm*norm*np.exp(ln_level),'shape_and_level'

def render_fvs_stage_pcm(magnitudes,pitch,stage):
 import numpy as np
 a=np.asarray(magnitudes,dtype=float)
 if a.shape!=(12,) or not np.isfinite(a).all() or np.any(a<0) or not 0<=pitch<=127 or stage not in (0,1):raise ValueError('invalid stage')
 start,end=((896,1856),(2752,4032))[stage];k=np.arange(start,end);signal=np.zeros(len(k));frequency=440*2**((pitch-69)/12)
 for h,amplitude in enumerate(a,1):signal+=amplitude*np.sin(2*np.pi*frequency*h*k/16000)
 peak=float(np.max(np.abs(signal)));gain=min(1.,.985/peak) if peak else 1.
 return np.floor(signal*gain*32767+.5).astype('<i2').tobytes()

def apply_fvs1_safe(data,profile_bytes,profile_sha256,supplement_sha256,base,pitch,velocity,stage,*,chain_verified=False,base_velocity=None,calibration_norm=None,max_cosine_change=None):
 """Abstain on invalid provenance; the caller must verify voice and chain identity."""
 import numpy as np
 from fmp2 import decode_fvs1
 if base_velocity!=80:
  return np.asarray(base,dtype=float).copy(),'abstained'
 try:
  supplement=decode_fvs1(data,profile_bytes=profile_bytes,profile_sha256=profile_sha256,supplement_sha256=supplement_sha256)
 except (ValueError,TypeError):
  return np.asarray(base,dtype=float).copy(),'abstained'
 return fvs_stage(supplement,base,pitch,velocity,stage,chain_verified=chain_verified,calibration_norm=calibration_norm,max_cosine_change=max_cosine_change)

def pcm16_wav(pcm):
 """Wrap one FMP2 mono rendering in a standard 16 kHz PCM WAV."""
 import io,wave
 if not isinstance(pcm,bytes) or len(pcm)!=64000:raise ValueError('expected 32000 PCM16 samples')
 output=io.BytesIO()
 with wave.open(output,'wb') as wav:
  wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(16000);wav.writeframes(pcm)
 return output.getvalue()

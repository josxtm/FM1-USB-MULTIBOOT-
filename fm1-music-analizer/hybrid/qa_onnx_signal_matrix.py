"""Opt-in ONNX session comparison; pass model, WAV, start seconds, WAV SHA-256."""
import json,sys,hashlib,importlib.metadata as md
import numpy as np,onnxruntime as ort,soundfile as sf
from scipy.signal import resample_poly
from math import gcd
from basic_pitch import inference as I,note_creation as nc
from mir_eval.transcription import match_notes
m=sys.argv[1];wav=sys.argv[2];sr=22050;n=21830
if hashlib.sha256(open(wav,'rb').read()).hexdigest()!=sys.argv[4]:raise ValueError('frozen WAV SHA mismatch')
if hashlib.sha256(open(m,'rb').read()).hexdigest()!='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec':raise ValueError('model SHA mismatch')
source,rate=sf.read(wav,dtype='float32',always_2d=True);mono=source.mean(axis=1)
if rate!=sr:
 g=gcd(rate,sr);mono=resample_poly(mono,sr//g,rate//g).astype(np.float32)
assert len(mono)>=n+sr
start=int(sys.argv[3])*sr;assert len(mono)>=start+n
segment=np.ascontiguousarray(mono[start:start+n]);t=np.arange(n)/sr
signals={'zero':np.zeros(n,np.float32),'partial':(0.1*np.sin(2*np.pi*440*t)*(t>=.5)).astype(np.float32),'quiet':(1e-8*np.sin(2*np.pi*440*t)).astype(np.float32),'music_excerpt':segment}
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def arrays(events):
 return np.array([[x[0],x[1]] for x in events],float).reshape(-1,2),np.array([440*2**((x[2]-69)/12) for x in events],float)
res={};overlap=30*I.FFT_HOP
for mode in ('default','threads2x1','threads1x1'):
 opt=ort.SessionOptions()
 if mode!='default':opt.intra_op_num_threads=int(mode[7]);opt.inter_op_num_threads=1
 session=ort.InferenceSession(m,sess_options=opt,providers=['CPUExecutionProvider'])
 for name,x in signals.items():
  win=np.asarray([u for u,_ in I.window_audio_file(np.pad(x,(overlap//2,0)),I.AUDIO_N_SAMPLES-overlap)],np.float32);assert len(win)==1
  for batch in (1,2,3):
   z=np.repeat(win,batch,axis=0);raw=session.run(tuple('StatefulPartitionedCall:'+str(i) for i in (1,2,0)),{'serving_default_input_2:0':z});a={k:I.unwrap_output(v[:1],len(x),30) for k,v in zip(('note','onset','contour'),raw)}
   with np.errstate(divide='ignore',invalid='ignore'):
    inf=nc.get_infered_onsets(a['onset'].copy(),a['note'].copy());ev=nc.model_output_to_notes({k:v.copy() for k,v in a.items()},onset_thresh=.5,frame_thresh=.3,min_note_len=11,include_pitch_bends=False)[1]
   ev=[(float(v[0]),float(v[1]),int(v[2])) for v in ev];key=name+'/'+mode+'/'+str(batch)
   res[key]={'signal_sha256':digest(x),'raw_sha256':{k:digest(v) for k,v in zip(('note','onset','contour'),raw)},'inferred_sha256':digest(inf),'nonfinite':int((~np.isfinite(inf)).sum()),'events':ev}
for name in signals:
 base=res[name+'/default/1']['events'];ri,rp=arrays(base)
 for mode in ('default','threads2x1','threads1x1'):
  for batch in (1,2,3):
   row=res[name+'/'+mode+'/'+str(batch)];ei,ep=arrays(row['events']);matches=match_notes(ri,rp,ei,ep,onset_tolerance=.05,pitch_tolerance=50,offset_ratio=.2,offset_min_tolerance=.05) if len(ri) and len(ei) else []
   row['baseline_event_matches']=len(matches);row['baseline_events_unmatched']=len(ri)-len(matches);row['new_events_unmatched']=len(ei)-len(matches)
print(json.dumps({'model_sha256':hashlib.sha256(open(m,'rb').read()).hexdigest(),'source_wav_sha256':hashlib.sha256(open(wav,'rb').read()).hexdigest(),'source_rate':rate,'selected_audio':f'source seconds {sys.argv[3]} to {sys.argv[3]} + 21830/22050 after mono polyphase resampling','runtime':ort.__version__,'numpy':np.__version__,'basic_pitch':md.version('basic-pitch'),'scope':'diagnostic comparison to default batch 1; unmatched events are not accuracy errors','results':res},indent=2,allow_nan=False))

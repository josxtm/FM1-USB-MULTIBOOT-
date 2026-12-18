"""Opt-in Basic Pitch ONNX numerical audit; does not decode or alter notes."""
import argparse,hashlib,json
from pathlib import Path
from pipeline import check_wav,digest
from realization import pcm_sha256
from activation_inference import iter_native_wav

def diagnose(wav,model_path,model_sha,batch_size):
 import numpy as np,onnxruntime as ort,soundfile as sf
 from basic_pitch.inference import Model
 from basic_pitch import note_creation
 from basic_pitch.constants import AUDIO_SAMPLE_RATE,AUDIO_N_SAMPLES,FFT_HOP,ANNOTATIONS_FPS
 import importlib.metadata
 if digest(model_path)!=model_sha:raise ValueError('model SHA-256 mismatch')
 if not isinstance(batch_size,int) or batch_size<1 or batch_size>32:raise ValueError('explicit batch size must be 1..32')
 meta=check_wav(wav)
 if meta['sample_rate']!=AUDIO_SAMPLE_RATE:raise ValueError('native model-rate WAV required; no resampling in diagnostic')
 model=Model(str(model_path));overlap=30*FFT_HOP;hop=AUDIO_N_SAMPLES-overlap
 windows=iter_native_wav(wav,sample_rate=AUDIO_SAMPLE_RATE,window_samples=AUDIO_N_SAMPLES,hop=hop,prefix=overlap//2)
 records=[];pending=[];trimmed_note=[];trimmed_onset=[]
 with sf.SoundFile(str(wav)) as f:
  exact_silence=True
  for block in f.blocks(blocksize=65536,dtype="float64",always_2d=True):
   if np.any(block!=0):exact_silence=False
 def stats(array):
  a=np.ascontiguousarray(array)
  return {'shape':list(a.shape),'dtype':str(a.dtype),'sha256':hashlib.sha256(a.tobytes()).hexdigest(),'nan':int(np.isnan(a).sum()),'positive_inf':int(np.isposinf(a).sum()),'negative_inf':int(np.isneginf(a).sum())}
 def process(items):
  batch=np.stack(items);out=model.predict(batch)
  if set(out)!={'note','onset','contour'}:raise ValueError('unexpected model output')
  trimmed_note.extend(x[15:-15,:] for x in out['note']);trimmed_onset.extend(x[15:-15,:] for x in out['onset'])
  # Upstream helper is diagnostic only; no thresholds, replacement or note creation.
  inferred=[]
  with np.errstate(divide='ignore',invalid='ignore'):
   for onset,note in zip(out['onset'],out['note']):inferred.append(note_creation.get_infered_onsets(onset,note))
  records.append({'input':stats(batch),'outputs':{k:stats(v) for k,v in out.items()},'inferred_onsets':stats(np.stack(inferred))})
 for window,_ in windows:
  pending.append(window)
  if len(pending)==batch_size:process(pending);pending=[]
 if pending:process(pending)
 frame_count=int(np.floor(meta['frames']*ANNOTATIONS_FPS/AUDIO_SAMPLE_RATE))
 if frame_count<1:raise ValueError('WAV too short for diagnostic activation grid')
 notes=np.concatenate(trimmed_note)[:frame_count];onsets=np.concatenate(trimmed_onset)[:frame_count]
 if len(notes)!=frame_count:raise ValueError('incomplete activation grid')
 with np.errstate(divide='ignore',invalid='ignore'):
  inferred_global=note_creation.get_infered_onsets(onsets,notes)
 return {'diagnostic_only':True,'wav_sha256':digest(wav),'pcm_sha256':pcm_sha256(wav),'wav':meta,'exact_silence':exact_silence,'global_inferred_onsets':stats(inferred_global),'model_sha256':model_sha,'onnxruntime':ort.__version__,'basic_pitch':importlib.metadata.version('basic-pitch'),'providers':model.model.get_providers(),'requested_batch_size':batch_size,'preprocessing':{'conversion':'native-rate float32; stereo arithmetic mean','prefix_samples':overlap//2,'hop_samples':hop,'window_samples':AUDIO_N_SAMPLES,'resampling':'none'},'batches':records}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('model');p.add_argument('--model-sha',required=True);p.add_argument('--batch-size',type=int,required=True);p.add_argument('--out',required=True);a=p.parse_args()
 report=diagnose(a.wav,a.model,a.model_sha,a.batch_size)
 with Path(a.out).open('x',encoding='utf8') as f:json.dump(report,f,indent=2,allow_nan=False)
if __name__=='__main__':main()

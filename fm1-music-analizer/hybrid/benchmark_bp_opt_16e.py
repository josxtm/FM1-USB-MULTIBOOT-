"""Compara rutas Basic Pitch en procesos separados; no las activa en producción."""
import argparse,hashlib,json,resource,time
from pathlib import Path
from pipeline import digest

def run(wav,model,sha,mode):
 if digest(model)!=sha:raise ValueError('hash del modelo incorrecto')
 started=time.perf_counter();cpu=time.process_time()
 if mode=='stock':
  from adapters import BasicPitchONNX
  rows=BasicPitchONNX(model,sha).transcribe_raw(wav)
  notes=[(x['pitch'],x['onset'],x['end'],x['raw_score']) for x in rows];temp_bytes=0
 elif mode=='global-memmap':
  from activation_inference import transcribe_global
  events,details=transcribe_global(wav,model,sha,audio_mode='whole')
  notes=[(x.pitch,x.onset,x.end,x.raw_score) for x in events];temp_bytes=details['activation_frames']*440*4
 else:raise ValueError('modo no admitido')
 return {'wav_sha256':digest(wav),'model_sha256':sha,'mode':mode,'events':len(notes),'events_sha256':hashlib.sha256(json.dumps(notes,separators=(',',':'),allow_nan=False).encode()).hexdigest(),'wall_seconds':time.perf_counter()-started,'cpu_seconds':time.process_time()-cpu,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'temp_activation_bytes_estimated':temp_bytes,'note':'sin exportación MIDI/CSV; sin evaluación de precisión; memoria de proceso, no cgroup'}

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('--model',required=True);p.add_argument('--sha256',required=True);p.add_argument('--mode',choices=('stock','global-memmap'),required=True);p.add_argument('--out',required=True);a=p.parse_args();output=Path(a.out)
 if output.exists() or output.is_symlink():raise FileExistsError(output)
 result=run(a.wav,a.model,a.sha256,a.mode)
 with output.open('x') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
 print(json.dumps(result,indent=2))

import sys,json,time,zipfile,resource,argparse,contextlib,io
from pathlib import Path
import numpy as np,soundfile as sf
from pipeline import run,check_wav,digest
from evaluate_neon import validate_archive
parser=argparse.ArgumentParser(description='Real ONNX inference on original synthetic signals, diagnostic only')
parser.add_argument('--model',required=True);parser.add_argument('--sha256',required=True);parser.add_argument('--out-dir',required=True);args=parser.parse_args()
root=Path(args.out_dir);root.mkdir(exist_ok=False);model=Path(args.model);sha=args.sha256
sr=22050;n=sr*3;t=np.arange(n)/sr
sine=lambda f: np.sin(2*np.pi*f*t)
gate=lambda a,b: ((t>=a)&(t<b)).astype(float)
env=np.exp(-np.maximum(t-.5,0)*22)*gate(.5,.8)
cases={'silence':np.zeros(n),'single_note':.15*sine(440)*gate(.4,1.4),'short_reattacks':.15*sine(330)*(gate(.3,.35)+gate(.5,.55)+gate(.7,.75)+gate(.9,1.05)),'chord':.08*(sine(261.6256)+sine(329.6276)+sine(391.9954))*gate(.3,1.7),'bass_and_kick':.14*sine(65.4064)*gate(.2,2.4)+.3*np.sin(2*np.pi*(65*t+18*np.exp(-25*np.maximum(t-.5,0))))*env,'arp_poly':sum(.07*sine(f)*gate(.3+i*.3,.58+i*.3) for i,f in enumerate((220,277.18,329.63,440,329.63,277.18)))+.05*sine(110)*gate(.2,2.3)}
results={}
for name,signal in cases.items():
 wav=root/(name+'.wav');out=root/(name+'.zip');sf.write(wav,signal,sr,subtype='FLOAT' if name=='chord' else 'PCM_16');start=time.perf_counter()
 with contextlib.redirect_stdout(io.StringIO()):run(wav,model,sha,out,engine='basic-pitch')
 elapsed=time.perf_counter()-start
 with zipfile.ZipFile(out) as z:
  report,events,rejected=validate_archive(z,digest(wav),check_wav(wav));midi=json.loads(z.read('midi-provenance.json'))
 results[name]={'status':'PASS','wav_sha256':digest(wav),'wav_format':check_wav(wav),'events':len(events),'quarantine':rejected,'midi_abstentions':sum(x['midi_status']=='abstained' for x in midi),'seconds':round(elapsed,4),'zip_sha256':digest(out)}
print(json.dumps({'scope':'synthetic original signals; real Basic Pitch ONNX 0.4.0 CPU; no musical accuracy assertions','model_sha256':sha,'results':results,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},indent=2))

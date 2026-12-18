"""Opt-in 48 kHz stereo → 22.05 kHz mono polyphase diagnostic, not default."""
import argparse,hashlib,importlib.metadata,json,os,tempfile
from pathlib import Path

def run(source,output):
 import numpy as np,soundfile as sf
 from scipy.signal import resample_poly
 from pipeline import check_wav,digest
 source,output=Path(source),Path(output)
 if output.exists():raise FileExistsError(output)
 meta=check_wav(source)
 if meta['sample_rate']!=48000 or meta['channels']!=2:raise ValueError('diagnostic expects 48 kHz stereo')
 audio,rate=sf.read(source,dtype='float32',always_2d=True)
 if len(audio)!=meta['frames'] or rate!=48000:raise ValueError('source decode mismatch')
 mono=audio.mean(axis=1,dtype=np.float32)
 converted=resample_poly(mono,147,320,window=('kaiser',5.0),padtype='constant',cval=None).astype('<f4')
 output.parent.mkdir(parents=True,exist_ok=True);fd,temp=tempfile.mkstemp(prefix='.fm1-resample-',suffix='.wav',dir=output.parent);os.close(fd)
 try:
  sf.write(temp,converted,22050,format='WAV',subtype='FLOAT')
  os.link(temp,output)
 finally:os.unlink(temp)
 return {'status':'diagnostic_not_default','source_wav_sha256':digest(source),'source_rate':48000,'source_channels':2,'source_frames':meta['frames'],
  'mono':'arithmetic mean float32','library':'scipy.signal.resample_poly','scipy_version':importlib.metadata.version('scipy'),
  'numpy_version':importlib.metadata.version('numpy'),'soundfile_version':importlib.metadata.version('soundfile'),
  'parameters':{'up':147,'down':320,'window':['kaiser',5.0],'padtype':'constant','cval':None},'target_rate':22050,
  'output_frames':len(converted),'model_pcm_sha256':hashlib.sha256(converted.tobytes()).hexdigest(),'output_wav_sha256':digest(output)}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('output');a=p.parse_args();print(json.dumps(run(a.source,a.output),indent=2))
if __name__=='__main__':main()

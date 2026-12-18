"""Entradas sintéticas congeladas y comparación estricta x86-64/ARM64 para Basic Pitch."""
import argparse,hashlib,json,math,platform,sys,zipfile
from pathlib import Path

MODEL_SHA='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
def generate(root):
 import numpy as np,soundfile as sf
 root=Path(root);root.mkdir(parents=True,exist_ok=False)
 for name,sr,channels,subtype in [('silencio-mono',44100,1,'PCM_16'),('reataques-mono',44100,1,'PCM_16'),('bajo-bombo-estereo',48000,2,'FLOAT'),('polifonia-estereo',48000,2,'PCM_16')]:
  t=np.arange(sr*4,dtype=np.float64)/sr
  if name=='silencio-mono':x=np.zeros_like(t)
  elif name=='reataques-mono':x=.17*np.sin(2*np.pi*220*t)*sum(((t>=i)&(t<i+.10)).astype(float) for i in (.3,.6,.9,1.2,1.5,1.8))
  elif name=='bajo-bombo-estereo':x=.12*np.sin(2*np.pi*65.406*t)*((t>.25)&(t<3.6))+.17*np.sin(2*np.pi*55*t)*np.exp(-22*np.maximum(0,t-.8))*((t>.8)&(t<1.1))
  else:x=sum(.07*np.sin(2*np.pi*f*t)*((t>.3)&(t<3.1)) for f in (220,277.18,329.63,440))
  if channels==2:x=np.column_stack((x,x*.7))
  sf.write(root/(name+'.wav'),x,sr,subtype=subtype)
 entries={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.wav'))}
 (root/'SHA256SUMS.json').write_text(json.dumps(entries,indent=2)+'\n')


def infer(root,model,out):
 from pipeline import check_wav,digest,run
 from evaluate_neon import validate_archive
 root=Path(root);out=Path(out);out.mkdir(parents=True,exist_ok=False);expected=json.loads((root/'SHA256SUMS.json').read_text());result={}
 for name,sha in expected.items():
  wav=root/name
  if digest(wav)!=sha:raise ValueError('WAV alterado')
  path=out/(wav.stem+'.zip');run(wav,model,MODEL_SHA,path,engine='basic-pitch')
  with zipfile.ZipFile(path) as z:
   if z.testzip() is not None:raise ValueError('ZIP inválido')
   report,events,_=validate_archive(z,sha,check_wav(wav));rejected=json.loads(z.read('rejected-events.json'))
  if report['wav_sha256']!=sha or report['wav']!=check_wav(wav):raise ValueError('procedencia incompatible')
  result[name]={'wav_sha256':sha,'events':events,'quarantine':rejected,'model_pcm_sha256':report.get('audio_preprocessing',{}).get('model_pcm_sha256')}
 (out/'results.json').write_text(json.dumps({'platform':platform.machine(),'model_sha256':MODEL_SHA,'tracks':result},allow_nan=False))


def compare(a,b):
 a=json.loads(Path(a).read_text());b=json.loads(Path(b).read_text());out={}
 if a['model_sha256']!=b['model_sha256'] or set(a['tracks'])!=set(b['tracks']):raise ValueError('conjunto o modelo diferente')
 for name,x in a['tracks'].items():
  y=b['tracks'][name]
  if x['wav_sha256']!=y['wav_sha256']:raise ValueError('WAV diferente: '+name)
  left=x['events'];right=y['events'];same=left==right and x['quarantine']==y['quarantine']
  def no_score(rows):return [{k:v for k,v in row.items() if k!='raw_score'} for row in rows]
  music=no_score(left)==no_score(right) and x['quarantine']==y['quarantine']
  diffs=[abs(u['raw_score']-v['raw_score']) for u,v in zip(left,right) if isinstance(u.get('raw_score'),(int,float)) and isinstance(v.get('raw_score'),(int,float))]
  out[name]={'category':'A_EXACTA' if same else 'B_NUMERICA' if music else 'C_EVENTOS_DIFERENTES','wav_sha256':x['wav_sha256'],'model_pcm_sha_equal':x['model_pcm_sha256']==y['model_pcm_sha256'],'counts':[len(left),len(right)],'max_raw_score_delta':max(diffs,default=None)}
 return {'scope':'entradas sintéticas idénticas; no mide precisión musical ni certifica Raspberry física','platforms':[a['platform'],b['platform']],'tracks':out}

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True);g=sub.add_parser('generate');g.add_argument('out');i=sub.add_parser('infer');i.add_argument('input');i.add_argument('model');i.add_argument('out');c=sub.add_parser('compare');c.add_argument('left');c.add_argument('right');a=p.parse_args()
 if a.command=='generate':generate(a.out)
 elif a.command=='infer':infer(a.input,a.model,a.out)
 else:print(json.dumps(compare(a.left,a.right),indent=2,allow_nan=False))

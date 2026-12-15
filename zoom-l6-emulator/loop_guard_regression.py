import hashlib,json
from pathlib import Path
import numpy as np
from l6_session import run
p=Path.cwd();fw=Path('/mnt/data/L6_v1.20_E.zip');root=p/'squashfs-root'
def need(ok,msg):
 if not ok: raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def spec(ch,rate,n,tones,label):
 x=np.column_stack([.0005*np.sin(2*np.pi*f*np.arange(n)/rate) for f in tones]).astype('<f4');path=p/(label+'.f32');raw=x.tobytes();path.write_bytes(raw)
 return dict(channel=ch,path=str(path),sha256=sha(raw),container='raw',format='f32le',rate=rate,lanes=len(tones),frames=n,map=list(range(len(tones))),gain=1,offset_frames=0)
a=spec(1,48000,48000,[300],'mono');b=spec(3,44100,44160,[700,800],'wrong');c=spec(3,44100,44100,[700,800],'correct')
try:run(root,fw,[a,b],p/'reject',1000)
except ValueError as e:need('incompatible loop lengths' in str(e),str(e))
else:raise RuntimeError('invalid loop accepted')
rej=json.loads((p/'reject/receipt.json').read_text());need(rej['status']=='ERROR' and sorted(x.name for x in (p/'reject').iterdir())==['receipt.json'],'unexpected execution evidence');print('PREFLIGHT_REJECT_PASS',flush=True)
(p/'manifest.json').write_text(json.dumps([a,c],indent=2)+'\n')
r=run(root,fw,[a,c],p/'positive',1000);raw=(p/'positive/master.s32').read_bytes();need(r['status']=='CAPTURE_VERIFIED' and r['acknowledged_commands']==5 and r['guest_exits']==[0,0],'run failed');need(sha(raw)==r['capture']['sha256'] and len(raw)==8*r['capture']['frames'],'capture mismatch')
x=np.frombuffer(raw,'<i4').reshape(-1,2).astype(float)/2147483648;need(len(x)>=24000,'short');x=x[-24000:];w=np.hanning(len(x));t=np.arange(len(x))/48000;tones={str(f):[float(20*np.log10(max(1e-12,2*abs(np.dot(w*np.exp(-2j*np.pi*f*t),x[:,i]))/w.sum()))) for i in range(2)] for f in [300,700,800]};need(min(tones['300'])>-65 and tones['700'][0]>-65 and tones['800'][1]>-65 and tones['700'][1]<-70 and tones['800'][0]<-70,'spectral failure');need(abs(x).max()<.95,'peak');need(all(sha(Path(s['path']).read_bytes())==s['sha256'] for s in (a,b,c)),'source changed');result={'status':'LOOP_GUARD_REGRESSION_PASS','source_kind':'synthetic','negative_receipt_sha256':sha((p/'reject/receipt.json').read_bytes()),'positive_receipt_sha256':sha((p/'positive/receipt.json').read_bytes()),'capture':r['capture'],'acknowledged_commands':r['acknowledged_commands'],'guest_exits':r['guest_exits'],'tones_dbfs':tones,'peak':float(abs(x).max())};(p/'regression.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)

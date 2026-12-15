"""Bounded compressor and EFX response diagnostic, stock L6, no parameter certification."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import l6_session
p=argparse.ArgumentParser();p.add_argument('engine');p.add_argument('firmware');p.add_argument('output');a=p.parse_args()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
base=Path(l6_session.__file__).read_text();need(hashlib.sha256(base.encode()).hexdigest()=='195b9a59b0283cd6a20c651fe4c3736ab359bc78d055269259e14ca0cc1361bf','runner pin')
def repl(old,new):
 global base
 need(base.count(old)==1,'runner context');base=base.replace(old,new)
repl('def send(i,kind,target,value):','def send(i,kind,target,value,duration=0):')
repl('seq,target,value&0xffffffff,0))','seq,target,value&0xffffffff,duration))')
point='                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]'
repl(point,'''                def take(label):
                    st=capture.stat().st_size//8*8;guest_wait(4200);en=capture.stat().st_size//8*8
                    data=capture.read_bytes()[st:en];need(len(data)==en-st,'capture truncated');(out/(label+'.s32')).write_bytes(data)
                take('dry')
                send(1,3,12,1,100);guest_wait(600);take('comp')
                send(1,3,12,1,100);guest_wait(600);take('comp_off')
                send(0,6,6,700);send(1,3,26,1,100);guest_wait(500);send(1,4,0,-30);guest_wait(700);take('wet')
'''+point)
repl('deadline=time.monotonic()+65','deadline=time.monotonic()+90')
out=Path(a.output).resolve();src=out.with_suffix('.f32');t=np.arange(96000)/48000;amps=np.zeros(96000);amps[:48000]=np.repeat([.00005,.0002,.001,.004],12000);raw=(amps*np.sin(2*np.pi*1000*t)).astype('<f4').tobytes();src.write_bytes(raw);s=dict(channel=1,path=str(src),sha256=hashlib.sha256(raw).hexdigest(),container='raw',format='f32le',rate=48000,lanes=1,frames=96000,map=[0],gain=1,offset_frames=0)
env={'__name__':'candidate'};exec(compile(base,'candidate','exec'),env);r=env['run'](a.engine,a.firmware,[s],out,1000)
# Estimate phase of each capture from its dry 2-second amplitude envelope.
reference=np.sqrt(np.mean(np.frombuffer(raw,'<f4').reshape(-1,480).astype(float)**2,axis=1));result={}
for label in ['dry','comp','comp_off','wet']:
 data=(out/(label+'.s32')).read_bytes();x=np.frombuffer(data,'<i4').reshape(-1,2).astype(float)/2147483648;need(len(x)>=192000,'short capture');k=len(x)//96000;power=np.mean(x[:k*96000].reshape(k,200,480,2)**2,axis=(0,2,3));v=np.sqrt(power);lag=int(np.argmax([np.dot(np.roll(v,i),reference) for i in range(200)]));v=np.roll(v,lag);levels=[float(np.median(v[i+5:i+20])) for i in [0,25,50,75]];tail=float(np.sqrt(np.mean(v[115:175]**2)));result[label]={'levels_rms':levels,'tail_rms':tail,'tail_relative_db':20*np.log10(max(tail,1e-12)/max(levels)),'span_db':20*np.log10(levels[-1]/max(levels[0],1e-12)),'peak':float(abs(x).max()),'sha256':hashlib.sha256(data).hexdigest(),'alignment_bins':lag}
need(r['guest_exits']==[0,0] and r['acknowledged_commands']==8,'guest result');need(all(z['peak']<.95 for z in result.values()),'clip');report={'status':'DIAGNOSTIC_MEASURED','source_kind':'synthetic','measurements':result,'guest_exits':r['guest_exits'],'acknowledged_commands':r['acknowledged_commands'],'full_effect_acceptance':False};(out/'effects.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

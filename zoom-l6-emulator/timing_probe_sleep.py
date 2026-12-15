"""Private timing regression; no changes to the pinned runner or engine."""
import argparse,hashlib,json,time,re
from pathlib import Path
import numpy as np
import l6_session
p=argparse.ArgumentParser();p.add_argument('engine');p.add_argument('firmware');p.add_argument('manifest');p.add_argument('output');p.add_argument('--shift',type=int,choices=[2,3,4],required=True);a=p.parse_args()
base=Path(l6_session.__file__).read_text();pin='195b9a59b0283cd6a20c651fe4c3736ab359bc78d055269259e14ca0cc1361bf'
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
need(hashlib.sha256(base.encode()).hexdigest()==pin,'runner hash')
old='shift=2,align=on,sleep=on';need(base.count(old)==1,'runner context');base=base.replace(old,f'shift={a.shift},align=off,sleep=off')
point='                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]'
need(base.count(point)==1,'measurement point');base=base.replace(point,'                wall_begin=time.monotonic(); panel_begin=clocks[1]\n'+point+'\n                timing.update(wall_capture_s=time.monotonic()-wall_begin,panel_elapsed_ms=clocks[1]-panel_begin)')
base=base.replace('deadline=time.monotonic()+65','deadline=time.monotonic()+24')
old_wait='                while not pred():\n';need(base.count(old_wait)==1,'wait context');base=base.replace(old_wait, '                last_report=0\n                while not pred():\n                    now=time.monotonic()\n                    if now-last_report>2:\n                        print("WAIT", clocks, "LEVEL", bool(rows[4]&256), "ACKS",len(ack),flush=True);last_report=now\n')
timing={};env={'__name__':'timing_candidate','timing':timing};exec(compile(base,'pinned_runner_timing_candidate','exec'),env)
sources=json.loads(Path(a.manifest).read_text());t=time.monotonic();r=env['run'](a.engine,a.firmware,sources,a.output,2000);wall=time.monotonic()-t;out=Path(a.output);raw=(out/'master.s32').read_bytes();c=r['capture'];need(hashlib.sha256(raw).hexdigest()==c['sha256'] and len(raw)==8*c['frames'],'capture integrity');need(r['guest_exits']==[0,0] and r['acknowledged_commands']==5,'guest result');x=np.frombuffer(raw,'<i4').reshape(-1,2).astype(float)/2147483648;need(len(x)>=24000,'short capture');peak=float(np.max(np.abs(x)));x=x[-24000:];w=np.hanning(len(x));t=np.arange(len(x))/48000;tones={str(f):[float(20*np.log10(max(1e-12,2*abs(np.dot(w*np.exp(-2j*np.pi*f*t),x[:,i]))/w.sum()))) for i in range(2)] for f in (300,700,800)};need(min(tones['300'])>-65 and tones['700'][0]>-65 and tones['800'][1]>-65 and tones['700'][1]<-70 and tones['800'][0]<-70 and peak<.95,'audio regression');need(abs(c['frames']-(c['guest_end_ms']-c['guest_start_ms'])*48)<=4800,'capture length');log=(out/'guest-0.log').read_text();late=[float(v) for v in re.findall(r'late by [\d.]+ to ([\d.]+) seconds',log)];result={'status':'OFFLINE_AUDIO_PASS','shift':a.shift,'wall_total_s':wall,**timing,'main_elapsed_ms':c['guest_end_ms']-c['guest_start_ms'],'frames':c['frames'],'late_warning_upper_s':max(late,default=None),'tones_dbfs':tones,'peak':peak,'receipt_sha256':hashlib.sha256((out/'receipt.json').read_bytes()).hexdigest(),'capture_sha256':c['sha256'],'real_time_verified':False};(out/'timing.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)

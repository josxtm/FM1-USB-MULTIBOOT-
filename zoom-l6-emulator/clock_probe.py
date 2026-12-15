"""Experimental panel pacing using QMP; original executable and runner unchanged."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import l6_session
p=argparse.ArgumentParser();p.add_argument('engine');p.add_argument('firmware');p.add_argument('manifest');p.add_argument('output');p.add_argument('--paced',action='store_true');a=p.parse_args()
def need(ok,msg):
 if not ok: raise RuntimeError(msg)
base=Path(l6_session.__file__).read_text();need(hashlib.sha256(base.encode()).hexdigest()=='195b9a59b0283cd6a20c651fe4c3736ab359bc78d055269259e14ca0cc1361bf','runner pin')
def repl(old,new):
 global base
 need(base.count(old)==1,'runner context');base=base.replace(old,new)
repl('seq=0;deadline=time.monotonic()+65','seq=0;deadline=time.monotonic()+45;pace=False;panel_paused=False;anchor=0;pauses=0;max_lead=0')
repl('            def wait(pred):\n                while not pred():','''            def wait(pred):
                nonlocal panel_paused,pauses,max_lead
                while True:
                    if pace:
                        lead=clocks[1]-clocks[0]-anchor
                        max_lead=max(max_lead,lead)
                        if lead>200 and not panel_paused:qmp(1,'stop');panel_paused=True;pauses+=1
                        elif lead<80 and panel_paused:qmp(1,'cont');panel_paused=False
                    if pred():break''')
repl('                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]','''                anchor=clocks[1]-clocks[0];pace=PACED;wall=time.monotonic();panel_begin=clocks[1]
                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]
                timing.update(wall_s=time.monotonic()-wall,panel_ms=clocks[1]-panel_begin,main_ms=finish-begin,pauses=pauses,max_observed_relative_lead_ms=max_lead)
                pace=False
                if panel_paused:qmp(1,'cont');panel_paused=False''')
timing={};env={'__name__':'candidate','PACED':a.paced,'timing':timing};exec(compile(base,'candidate','exec'),env)
r=env['run'](a.engine,a.firmware,json.loads(Path(a.manifest).read_text()),a.output,3000)
raw=(Path(a.output)/'master.s32').read_bytes();need(hashlib.sha256(raw).hexdigest()==r['capture']['sha256'],'capture hash');x=np.frombuffer(raw,'<i4').reshape(-1,2).astype(float)/2147483648;need(abs(x).max()<.95,'clip');x=x[-24000:];w=np.hanning(len(x));t=np.arange(len(x))/48000;tones={str(f):[float(20*np.log10(max(1e-12,2*abs(np.dot(w*np.exp(-2j*np.pi*f*t),x[:,i]))/w.sum()))) for i in range(2)] for f in (300,700,800)};need(min(tones['300'])>-65 and tones['700'][0]>-65 and tones['800'][1]>-65 and tones['700'][1]<-70 and tones['800'][0]<-70,'audio regression');result={'status':'OFFLINE_AUDIO_PASS','paced':a.paced,**timing,'tones_dbfs':tones,'capture':r['capture'],'guest_exits':r['guest_exits'],'acknowledged_commands':r['acknowledged_commands'],'real_time_verified':False};(Path(a.output)/'timing.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)

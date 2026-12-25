"""One fixed, owner-admitted Melodee public LCD campaign. No free-form request or script."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
ENGINE='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
FW='8555dc54670a9e39b352e228cf5fb5ecc877fc2b702f19631f155dd85e58ba66'
HEADER=b'P6\n240 240\n255\n'; FRAME=172815
# Each route begins with a fresh virtual boot. Only navigation buttons/encoders; no note, play, recording or confirmation.
# Label is intent only; observed LCD semantics are assessed independently.
ROUTES={'AZ': (9600, [(2800, 'p5_lfo', 'LFO', 80), (3200, 'wheel', 'LFO', 80), (3600, 'wheel2', 'LFO', 80), (4000, 'lfo', 'LFO', 80), (4400, 'lfo2', 'LFO', 80), (4800, 'sync_opt1', 'e2', 1), (5200, 'sync_opt2', 'e2', 1), (5600, 'sync_opt3', 'e2', 1), (6000, 'sync_opt4', 'e2', 1), (6400, 'sync_opt5', 'e2', 1), (6800, 'confirm_sync', 'OCTUP', 80), (7200, 'trigger', 'e3', 1), (7600, 'trigger_confirm', 'OCTUP', 80), (8000, 'dest', 'LFO', 80), (8400, 'filter_amount', 'e3', 15), (8800, 'mod', 'LFO', 80)]), 'BA': (9600, [(2800, 'arp', 'ARP', 80), (3200, 'up', 'e2', 1), (3600, 'oct2', 'e4', 1), (4000, 'arp2', 'e0', 1), (4400, 'probability', 'e3', -5), (4800, 'hold_off', 'e4', -1)]), 'BB': (9600, [(2800, 'track2', 'e1', 1), (3200, 'notes', 'SEQ', 80), (3600, 'pattern', 'e0', 1), (4000, 'gate_minus', 'e5', -2), (4400, 'gate_fine1', 'e5', -1), (4800, 'gate_fine2', 'e5', -1), (5200, 'tempo', 'e0', 1)])}
BUTTONS={'SEQ', 'OCTUP', 'LFO', 'ARP'}
ENCODERS={'e1', 'e4', 'e5', 'e3', 'e0', 'e2'}
FIXED={'AZ': (9600, [(2800, 'p5_lfo', 'LFO', 80), (3200, 'wheel', 'LFO', 80), (3600, 'wheel2', 'LFO', 80), (4000, 'lfo', 'LFO', 80), (4400, 'lfo2', 'LFO', 80), (4800, 'sync_opt1', 'e2', 1), (5200, 'sync_opt2', 'e2', 1), (5600, 'sync_opt3', 'e2', 1), (6000, 'sync_opt4', 'e2', 1), (6400, 'sync_opt5', 'e2', 1), (6800, 'confirm_sync', 'OCTUP', 80), (7200, 'trigger', 'e3', 1), (7600, 'trigger_confirm', 'OCTUP', 80), (8000, 'dest', 'LFO', 80), (8400, 'filter_amount', 'e3', 15), (8800, 'mod', 'LFO', 80)]), 'BA': (9600, [(2800, 'arp', 'ARP', 80), (3200, 'up', 'e2', 1), (3600, 'oct2', 'e4', 1), (4000, 'arp2', 'e0', 1), (4400, 'probability', 'e3', -5), (4800, 'hold_off', 'e4', -1)]), 'BB': (9600, [(2800, 'track2', 'e1', 1), (3200, 'notes', 'SEQ', 80), (3600, 'pattern', 'e0', 1), (4000, 'gate_minus', 'e5', -2), (4400, 'gate_fine1', 'e5', -1), (4800, 'gate_fine2', 'e5', -1), (5200, 'tempo', 'e0', 1)])}
def require(c,label):
 if not c:raise RuntimeError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def plan(route):
 require(route in ROUTES,'unknown route')
 duration,items=ROUTES[route];require((duration,items)==FIXED[route],'fixed route drift');require(type(duration) is int and 2800<=duration<=10000 and duration%16==0,'duration')
 require(1<=len(items)<=16,'mark quota');events=[];marks=[];last=-1;names=set()
 for at,label,key,amount in items:
  require(type(at) is int and at>=2600 and at>last and at<duration and label not in names and label.isascii() and all(c.isalnum() or c=='_' for c in label),'marker')
  names.add(label);last=at
  if key=='none':require(not events and amount==0,'initial mark');end=at
  elif key in BUTTONS:
   require(type(amount) is int and amount in (80,700),'button duration/scope');events.extend([(at,key),(at+amount,key+'^')]);end=at+amount
  elif key in ENCODERS:
   require(type(amount) is int and (amount in (-1,1) or (route,label,key,amount) in (('AN','template_scroll','e2',32),('AO','bend_bottom','e3',15),('AQ','cursor3','e2',2),('AQ','cursor10','e2',6),('AQ','cursor14','e2',3),('AT','cursor6','e2',3),('AT','cursor12','e2',5),('AT','cursor15','e2',2),('AX','template_scroll','e2',32),('AZ','filter_amount','e3',15),('BB','gate_minus','e5',-2),('BA','probability','e3',-5))),'encoder delta/scope');events.append((at,key+':'+str(amount)));end=at
  else:raise RuntimeError('unapproved control')
  frame=(end+140+15)//16;require(frame<duration//16,'mark outside duration');marks.append({'label':label,'action':key,'amount':amount,'event_at_ms':at,'frame':frame,'frame_nominal_ms':frame*16})
 require(len(events)<=64 and all(events[i][0]<events[i+1][0] for i in range(len(events)-1)),'event quota/order')
 require(all(marks[i]['frame']<marks[i+1]['frame'] for i in range(len(marks)-1)),'mark order')
 return {'schema':'fm1.studio.melodee.fixed-atlas-018/v1','route':route,'engine_sha256':ENGINE,'subject_sha256':FW,'duration_ms':duration,'events':events,'marks':marks,'expected_frames':duration//16}
def stream_collect(stream,q,out):
 seen=[];aggregate=hashlib.sha256(); byframe={m['frame']:m for m in q['marks']};n=0
 while True:
  frame=stream.read(FRAME)
  if not frame:break
  require(len(frame)==FRAME and frame.startswith(HEADER),'malformed/truncated PPM')
  require(n<q['expected_frames'],'frame limit');aggregate.update(frame)
  if n in byframe:
   m=byframe[n];name=m['label']+'.ppm';target=out/name
   with target.open('xb') as f:f.write(frame)
   seen.append(dict(m,file=name,bytes=FRAME,sha256=sha(frame)))
  n+=1
 require(n==q['expected_frames'] and len(seen)==len(q['marks']),'missing frames or marks')
 return {'frames':n,'stream_sha256':aggregate.hexdigest(),'captures':seen}
def worker(route,parent):
 from netguard import worker_probe
 q=plan(route);root=Path('/work');engine=Path('/inputs/fm1-live');fw=Path('/inputs/input.fwsc')
 require(os.geteuid()!=0,'nonroot');require(not Path('/dev/snd').exists() and not Path('/dev/bus/usb').exists(),'no physical devices')
 for path in (engine,fw,Path(__file__),Path('/code/netguard.py'),Path('/usr')):require(os.statvfs(path).f_flag & os.ST_RDONLY,'readonly inputs')
 require(digest(engine)==ENGINE and digest(fw)==FW,'pinned inputs')
 probe=worker_probe(parent); require(probe['interfaces']==['lo'] and probe['main_routes']==0 and not probe['external_route'] and probe['loopback'],'network')
 captures=root/'captures';captures.mkdir();(root/'work').mkdir()
 env={'PATH':'/usr/bin:/bin','LANG':'C','HOME':'/nonexistent','FM1_BENCH_KEYS':','.join(f'{at}:{token}' for at,token in q['events'])}
 cmd=['/usr/bin/timeout','-k','3','30','/usr/bin/prlimit','--as=1073741824','--cpu=40','--fsize=67108864','--nofile=128','--core=0','--',str(engine),'--fwsc',str(fw),'--shot',str(q['duration_ms']),'--lcd-only','--midi','none','--record','-']
 with (root/'engine.log').open('xb') as log:
  proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=log,cwd=root,env=env)
  try:
   result=stream_collect(proc.stdout,q,captures);require(proc.wait(timeout=3)==0,'engine exit')
  finally:
   if proc.poll() is None:proc.kill();proc.wait()
 require(digest(engine)==ENGINE and digest(fw)==FW,'post-run input pins')
 # Stock recorder may generate temporary virtual audio. It is not read, packaged, or retained.
 audio=root/'work'/'audio.raw'
 if audio.exists():require(audio.is_file() and not audio.is_symlink(),'audio scratch type');audio.unlink()
 receipt={'route':route,'schema':q['schema'],'request_sha256':sha(canon(q)),'request':q,'result':result,'engine_exit':0,'isolation':{'readonly_inputs':True,'network_changed':probe['worker']!=parent,'loopback':probe['loopback'],'interfaces':probe['interfaces'],'main_routes':probe['main_routes'],'external_route':probe['external_route']},'audio_exported':False}
 (root/'receipt.json').write_bytes(canon(receipt));print('ATLAS_ROUTE_CAPTURED',route,result['frames'],len(result['captures']),receipt['request_sha256'],flush=True)
if __name__=='__main__':
 require(len(sys.argv)==3 and sys.argv[1] in ROUTES,'worker invocation');worker(sys.argv[1],sys.argv[2])

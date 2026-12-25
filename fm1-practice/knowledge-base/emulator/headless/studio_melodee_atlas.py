"""One fixed, owner-admitted Melodee public LCD campaign. No free-form request or script."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
ENGINE='dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
FW='8555dc54670a9e39b352e228cf5fb5ecc877fc2b702f19631f155dd85e58ba66'
HEADER=b'P6\n240 240\n255\n'; FRAME=172815
# Each route begins with a fresh virtual boot. Only navigation buttons/encoders; no note, play, recording or confirmation.
# Label is intent only; observed LCD semantics are assessed independently.
ROUTES={'P': (9600, [(2800, '_skip_tempo1', 'e0', 1), (3050, '_skip_tempo2', 'e0', 1), (3300, '_skip_tempo3', 'e0', 1), (3550, '_skip_tempo4', 'e0', 1), (3800, '_skip_tempo5', 'e0', 1), (4050, 'tempo_126', 'e0', 1), (4350, '_skip_track2', 'e1', 1), (4650, '_skip_track3', 'e1', 1), (4950, 'drum_track', 'e1', 1), (5250, 'grid_empty', 'SEQ', 80), (5550, '_skip_kick1', 'F3', 80), (5800, '_skip_kick5', 'C4', 80), (6050, '_skip_kick9', 'G4', 80), (6300, 'four_kicks', 'D5', 80), (6550, 'clap_lane', 'A#3', 80), (6800, '_skip_clap5', 'C4', 80), (7050, 'two_claps', 'D5', 80), (7300, 'hat_lane', 'C#4', 80), (7550, '_skip_hat3', 'A3', 80), (7800, '_skip_hat7', 'E4', 80), (8050, '_skip_hat11', 'B4', 80), (8300, 'four_hats', 'F5', 80), (8750, 'drum_stage', 'HOME', 80)]), 'Q': (9600, [(2800, '_skip_tempo1', 'e0', 1), (3050, '_skip_tempo2', 'e0', 1), (3300, '_skip_tempo3', 'e0', 1), (3550, '_skip_tempo4', 'e0', 1), (3800, '_skip_tempo5', 'e0', 1), (4050, 'tempo_126', 'e0', 1), (4350, 'fm6_track', 'e1', 1), (4650, 'octave_down', 'OCTDN', 80), (4950, 'notes_empty', 'SEQ', 80), (5250, 'step3', 'e2', 2), (5550, 'note3', 'A3', 80), (5850, 'step7', 'e2', 3), (6150, 'note7', 'A3', 80), (6450, 'step11', 'e2', 3), (6750, 'note11', 'C4', 80), (7050, 'step15', 'e2', 3), (7350, 'note15', 'G3', 80), (7750, 'pattern', 'e0', 1), (8100, 'gate', 'e5', -5), (8500, 'bass_stage', 'HOME', 80)]), 'R': (9600, [(2800, '_skip_tempo1', 'e0', 1), (3050, '_skip_tempo2', 'e0', 1), (3300, '_skip_tempo3', 'e0', 1), (3550, '_skip_tempo4', 'e0', 1), (3800, '_skip_tempo5', 'e0', 1), (4050, 'tempo_126', 'e0', 1), (4350, 'arp_initial', 'ARP', 80), (4850, 'arp_up', 'e2', 1), (5350, 'arp_oct2', 'e4', 1), (5850, 'arp2', 'e0', 1), (6350, 'arp_probability', 'e3', -15), (6850, 'arp_hold_toggle', 'e4', 1), (7350, 'arp_hold_off', 'e4', -1), (7850, 'arp_back', 'e0', -1), (8350, 'stage', 'HOME', 80)])}
BUTTONS={'HOME','ARP','SEQ','OCTDN'}
NOTE_KEYS={'F3','C4','G4','D5','A#3','C#4','A3','E4','B4','F5','G3'}
ENCODERS={'e0','e1','e2','e3','e4','e5'}
def require(c,label):
 if not c:raise RuntimeError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def plan(route):
 require(route in ROUTES,'unknown route')
 duration,items=ROUTES[route];require(type(duration) is int and 2800<=duration<=10000 and duration%16==0,'duration')
 require(1<=len(items)<=40 and 1<=sum(not item[1].startswith('_skip_') for item in items)<=16,'mark quota');events=[];marks=[];last=-1;names=set()
 for at,label,key,amount in items:
  require(type(at) is int and at>=2600 and at>last and at<duration and label not in names and label.isascii() and all(c.isalnum() or c=='_' for c in label),'marker')
  names.add(label);last=at
  if key=='none':require(not events and amount==0,'initial mark');end=at
  elif key in BUTTONS or key in NOTE_KEYS:
   require(type(amount) is int and amount==80,'button duration/scope');require(key not in NOTE_KEYS or route in ('P','Q'),'note key scope');events.extend([(at,key),(at+amount,key+'^')]);end=at+amount
  elif key in ENCODERS:
   require(type(amount) is int and 1<=abs(amount)<=15 and (amount==1 or (route,label,amount) in {('Q','step3',2),('Q','step7',3),('Q','step11',3),('Q','step15',3),('Q','gate',-5),('R','arp_probability',-15),('R','arp_hold_off',-1),('R','arp_back',-1)}),'encoder delta/scope');events.append((at,key+':'+str(amount)));end=at
  else:raise RuntimeError('unapproved control')
  frame=(end+140+15)//16;require(frame<duration//16,'mark outside duration')
  if label.startswith('_skip_'):continue
  marks.append({'label':label,'action':key,'amount':amount,'event_at_ms':at,'frame':frame,'frame_nominal_ms':frame*16})
 require(len(events)<=64 and all(events[i][0]<events[i+1][0] for i in range(len(events)-1)),'event quota/order')
 require(all(marks[i]['frame']<marks[i+1]['frame'] for i in range(len(marks)-1)),'mark order')
 return {'schema':'fm1.studio.melodee.fixed-workshops-006/v1','route':route,'engine_sha256':ENGINE,'subject_sha256':FW,'duration_ms':duration,'events':events,'marks':marks,'expected_frames':duration//16}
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

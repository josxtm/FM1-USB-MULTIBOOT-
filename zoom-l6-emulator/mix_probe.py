"""Offline diagnostic for two SCREEN host-WASM captures on stock L6."""
import collections, hashlib, json, os, pathlib, socket, struct, subprocess, tempfile, threading, time, zipfile
import numpy as np
from scipy.signal import resample_poly
P=pathlib.Path
root=P('/tmp/l6-init019/squashfs-root'); base=P('/tmp/l6-init020'); out=base/'mix'; out.mkdir(mode=0o700)
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok: raise RuntimeError(msg)
q=root/'usr/share/l6max-emulator/libexec/qemu-system-arm'; fw=P('/mnt/data/L6_v1.20_E.zip')
need(sha(q.read_bytes())=='ca707edfc3b6c4a47eb241530561a3023241cc53cb94a1b5c83dd64978c1ce0f','engine')
with zipfile.ZipFile(fw) as z:b=z.read('L6_v1.20_E/L6.BIN')
need(sha(b)=='0517813eca54f29f6bb70d2010d9b34642c16613bea3e7c8c9e6d73bf1c5ba60','firmware')
report=json.loads((base/'captures/report.json').read_text()); pins={}; measurements={}
with tempfile.TemporaryDirectory(prefix='l6wasm-') as tmp:
 p=P(tmp); audio=p/'audio';audio.mkdir(); cap=p/'master.s32'
 for name,data in {'main_firmware':b[0x200:0x200+int.from_bytes(b[0x2851f8:0x2851fc],'little')],'secondary_firmware':b[0x285200:0x288680],'resource_region':b[0x295200:-0x40],'main_trailer':b[0x2851f8:0x285200],'secondary_trailer':b[0x2951f8:0x295200],'main_header':b[0x100:0x200],'system_header':b[:0x100],'package_footer':b[-0x40:]}.items(): (p/(name+'.bin')).write_bytes(data)
 for ch,name in [(3,'note48'),(4,'note67')]:
  src=base/'captures'/f'{name}.f32';raw=src.read_bytes();need(sha(raw)==report['captures'][name]['sha256'],'source hash');pins[str(src)]=sha(raw)
  x=np.frombuffer(raw,'<f4').reshape(-1,2).astype(float);y=resample_poly(x,160,147,axis=0)*.01;need(np.isfinite(y).all() and abs(y).max()<1,'range');(audio/f'channel-{ch}.f32').write_bytes(y.astype('<f4').tobytes())
 link=socket.socketpair();control=socket.socketpair();inputs=[socket.socketpair(),socket.socketpair()]; procs=[]; mons=[];clocks=[0,0];rows=[0]*8;acks=set();errors=[];seq=0;deadline=time.monotonic()+70
 def drain(i,s):
  buf=b''
  try:
   while True:
    part=s.recv(65536)
    if not part:return
    buf+=part
    while len(buf)>=24:
     magic,k,n,t,v,ms=struct.unpack('<6I',buf[:24]);buf=buf[24:];need(magic==0x4c364950,'magic')
     if k==0x80000008:clocks[i]=ms
     elif k==0x80000001:acks.add((i,n))
     elif k==0x80000003:errors.append((i,n,t,v))
     elif i==1 and k==0x80000005 and t<8:rows[t]=v
     elif i==1 and k==0x8000000a and t<64:
      r,g=divmod(t,8)
      for j in range(3):
       mask=1<<(3*g+j);rows[r]=(rows[r]|mask) if (v>>(8*j))&255 else (rows[r]&~mask)
  except OSError:pass
 def wait(pred):
  while not pred():
   need(not errors and all(z.poll() is None for z in procs) and time.monotonic()<deadline,'guest failure or timeout');time.sleep(.02)
 def gw(ms):
  t=clocks[0]+ms;wait(lambda:clocks[0]>=t)
 def cmd(i,c):
  f=mons[i];f.write(json.dumps({'execute':c})+'\n');f.flush()
  while True:
   line=f.readline();need(bool(line),'qmp eof');r=json.loads(line);need('error' not in r,'qmp error')
   if 'return' in r:return r['return']
 def send(i,k,t,v,d=0):
  global seq
  seq+=1;inputs[i][0].sendall(struct.pack('<6I',0x4c364950,k,seq,t,v&0xffffffff,d));wait(lambda:(i,seq) in acks)
 def measure(label):
  # two loop periods; analyze RMS and 130 Hz band unique to note48
  raw=cap.read_bytes();x=np.frombuffer(raw[:len(raw)//8*8],'<i4').reshape(-1,2).astype(float)/2147483648
  need(len(x)>=96000,'short output');x=x[-96000:];w=np.hanning(len(x));f=np.fft.rfftfreq(len(x),1/48000);a=np.abs(np.fft.rfft(x*w[:,None],axis=0))
  r=dict(rms=np.sqrt(np.mean(x*x,axis=0)).tolist(),peak=np.max(np.abs(x),axis=0).tolist(),band130=np.sqrt(np.sum(a[(f>120)&(f<142)]**2,axis=0)).tolist(),band392=np.sqrt(np.sum(a[(f>378)&(f<406)]**2,axis=0)).tolist());measurements[label]=r
  (out/(label+'.s32')).write_bytes(np.round(x*2147483648).astype('<i4').tobytes());print(label,r,flush=True)
 try:
  for i in range(2):
   threading.Thread(target=drain,args=(i,inputs[i][0]),daemon=True).start();env={'PATH':'/usr/bin:/bin','HOME':str(p),'LD_LIBRARY_PATH':str(root/'usr/lib'),'L6_INPUT_FD':str(inputs[i][1].fileno()),'L6_PANEL_CONTROL_FD':str(control[i].fileno())}
   if i==0:env.update(L6_PANEL_FIRMWARE=str(p/'secondary_firmware.bin'),L6_AUDIO_INPUT_DIR=str(audio),L6_AUDIO_RAW_CAPTURE=str(cap))
   else:env.update(L6_MODEL='l6',L6_PANEL_REALTIME='1')
   address=str(p/f'{i}.qmp');args=[str(q),'-M',['l6max-main','l6max-panel'][i],'-accel','tcg','-icount',['shift=2,align=on,sleep=on','shift=6,sleep=off'][i],'-kernel',str(p/['main_firmware.bin','secondary_firmware.bin'][i]),'-S','-display','none','-monitor','none','-serial','chardev:panel-link','-chardev',f'socket,id=panel-link,fd={link[i].fileno()},server=off','-qmp',f'unix:{address},server=on,wait=off','-no-shutdown']
   with (out/f'guest-{i}.log').open('wb') as log:procs.append(subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=log,stderr=log,env=env,cwd=p,pass_fds=(link[i].fileno(),control[i].fileno(),inputs[i][1].fileno())))
   s=socket.socket(socket.AF_UNIX);s.settimeout(8);wait(lambda:P(address).exists());s.connect(address);f=s.makefile('rw');mons.append(f);need('QMP' in json.loads(f.readline()),'qmp greeting');cmd(i,'qmp_capabilities');need(cmd(i,'query-status')['status']=='prelaunch','initial state')
  for i in (1,0):cmd(i,'cont')
  wait(lambda:clocks[0]>=4000 and bool(rows[4]&256));gw(1000);send(0,6,4,700);send(1,4,2,-30);gw(300);send(1,4,3,-30);gw(300);send(0,8,1,0);gw(2500);measure('both')
  send(1,3,16,1,100);gw(2500);measure('only67');send(1,3,16,1,100);gw(500);send(1,3,19,1,100);gw(2500);measure('only48');send(0,8,0,0);gw(2500);measure('stopped')
  for i in (0,1):cmd(i,'stop')
  for i in (0,1):cmd(i,'quit')
  exits=[z.wait(timeout=5) for z in procs];need(exits==[0,0] and not errors,'guest exit')
  need(all(sha(P(k).read_bytes())==v for k,v in pins.items()),'source altered')
  m=measurements
  need(all(max(m[k]['peak'])<.95 for k in m),'clip');need(min(m['only48']['rms'])>.0001 and min(m['only67']['rms'])>.0001,'missing input');need(max(m['only67']['band130'])<min(m['only48']['band130'])*.1,'note48 not muted');need(max(m['stopped']['rms'])<1e-6,'stop not silent');need(min(m['both']['rms'])>0.0001,'no mix')
  res={'status':'SCREEN_HOST_WASM_TO_L6_OFFLINE_PASS','measurements':m,'acknowledged_commands':seq,'guest_exits':exits,'source_sha256':list(pins.values()),'capture_sha256':{k:sha((out/(k+'.s32')).read_bytes()) for k in m},'native_fwsc':False,'real_time':False};(out/'result.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res),flush=True)
 finally:
  for z in procs:
   if z.poll() is None:
    z.terminate()
    try:z.wait(timeout=2)
    except subprocess.TimeoutExpired:z.kill();z.wait()

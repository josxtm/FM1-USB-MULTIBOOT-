import os, socket, subprocess, tempfile, pathlib, hashlib, zipfile, json, time, threading, struct, collections
import numpy as np
import sys
if len(sys.argv)!=3: raise SystemExit("usage: python audio_probe.py APPIMAGE_EXTRACTED_ROOT PRIVATE_FIRMWARE_ZIP")
def require(ok,message):
 if not ok: raise RuntimeError(message)
root=pathlib.Path(sys.argv[1]).resolve(strict=True); q=root/'usr/share/l6max-emulator/libexec/qemu-system-arm'; lib=root/'usr/lib'
h=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(sys.argv[2]) as z: b=z.read('L6_v1.20_E/L6.BIN')
require(h(b)=='0517813eca54f29f6bb70d2010d9b34642c16613bea3e7c8c9e6d73bf1c5ba60','firmware hash')
require(h(q.read_bytes())=='ca707edfc3b6c4a47eb241530561a3023241cc53cb94a1b5c83dd64978c1ce0f','QEMU hash')
with tempfile.TemporaryDirectory(prefix='l6-private-') as tmp:
 p=pathlib.Path(tmp); main=b[0x200:0x200+int.from_bytes(b[0x2851f8:0x2851fc],'little')]; panel=b[0x285200:0x288680]; require(h(main)=='23a81cc8b0a6bcf4497b50c95c6fcaa9fc9b4d4411b2faf08771029e7aada07d','MAIN hash'); print('main',h(main),'panel',h(panel),flush=True)
 (p/'main_firmware.bin').write_bytes(main); (p/'secondary_firmware.bin').write_bytes(panel); (p/'resource_region.bin').write_bytes(b[0x295200:-0x40]);
 (p/"main_trailer.bin").write_bytes(b[0x2851f8:0x285200]); (p/"secondary_trailer.bin").write_bytes(b[0x2951f8:0x295200]); (p/"main_header.bin").write_bytes(b[0x100:0x200]); (p/"system_header.bin").write_bytes(b[:0x100]); (p/"package_footer.bin").write_bytes(b[-0x40:]);
 from pcm_adapter import prepare
 audio=p/'audio'
 source=pathlib.Path(__file__).with_name('td3_excerpt.s16le')
 expected='5e2816a9b95ef9612ec817a2b1ea0e9a9f92480052131b1c962d8be650ea59e2'
 spec=dict(channel=1,path=str(source),sha256=expected,container='raw',format='s16le',rate=48000,lanes=1,frames=2400,map=[0],gain=.01,offset_frames=0)
 print('TD3_ADAPTER',json.dumps(prepare([spec],audio),sort_keys=True),flush=True)
 reference=np.frombuffer(source.read_bytes(),dtype='<i2').astype(float)/32768
 reference-=reference.mean();reference_norm=np.linalg.norm(reference)
 capture=p/'output.s32'; link=socket.socketpair(); control=socket.socketpair(); procs=[]; streams=[]
 inputs=[socket.socketpair(),socket.socketpair()]; stats=[collections.Counter(),collections.Counter()]; rows=[0]*8; seen=[0]*8; clocks=[0,0]; mode_seen=set()
 def drain(i,sock):
  buf=b''
  while True:
   data=sock.recv(65536)
   if not data:return
   buf+=data
   while len(buf)>=24:
    magic,kind,seq,target,value,ms=struct.unpack('<6I',buf[:24]);buf=buf[24:]
    if magic!=0x4c364950: raise RuntimeError('bad magic')
    stats[i][hex(kind)]+=1
    if kind==0x80000008:clocks[i]=ms
    if i==1 and kind==0x8000000a and target<64:
     row,group=divmod(target,8)
     for k in range(3):
      mask=1<<(group*3+k)
      if (value>>(8*k))&255: rows[row]|=mask;seen[row]|=mask
      else: rows[row]&=~mask
     mode_seen.update(n for n,(r,bit) in enumerate([(0,9),(0,8),(1,9),(1,8),(2,9),(2,8),(3,9),(3,8),(4,8)]) if rows[r]&(1<<bit))
    if i==1 and kind==0x80000005 and target<8:
     rows[target]=value;seen[target]|=value
     mode_seen.update(n for n,(r,bit) in enumerate([(0,9),(0,8),(1,9),(1,8),(2,9),(2,8),(3,9),(3,8),(4,8)]) if rows[r]&(1<<bit))
 for i,(parent,guest) in enumerate(inputs):threading.Thread(target=drain,args=(i,parent),daemon=True).start()
 try:
  for i,model in enumerate(['l6max-main','l6max-panel']):
   env=dict(os.environ,LD_LIBRARY_PATH=str(lib),L6_PANEL_CONTROL_FD=str(control[i].fileno())); env.pop('L6_MODEL',None);env['L6_INPUT_FD']=str(inputs[i][1].fileno())
   if i==0:env.update(L6_PANEL_FIRMWARE=str(p/'secondary_firmware.bin'),L6_AUDIO_INPUT_DIR=str(audio),L6_AUDIO_RAW_CAPTURE=str(capture))
   else:env['L6_MODEL']='l6';env['L6_PANEL_REALTIME']='1'
   args=[str(q),'-M',model,'-accel','tcg','-icount','shift=2,align=on,sleep=on' if i==0 else 'shift=6,sleep=off','-kernel',str(p/('main_firmware.bin' if i==0 else 'secondary_firmware.bin')),'-S','-display','none','-monitor','none','-serial','chardev:panel-link','-chardev',f'socket,id=panel-link,fd={link[i].fileno()},server=off','-qmp',f'unix:{p}/{i}.qmp,server=on,wait=off','-no-shutdown']
   err=open(p/f'{i}.err','w+'); proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,env=env,cwd=p,pass_fds=(link[i].fileno(),control[i].fileno(),inputs[i][1].fileno()),text=True); procs.append((proc,err)); sock=socket.socket(socket.AF_UNIX); sock.settimeout(8)
   for _ in range(100):
    try:sock.connect(str(p/f'{i}.qmp'));break
    except (FileNotFoundError,ConnectionRefusedError):time.sleep(.02)
   stream=sock.makefile('rw'); streams.append((sock,stream)); print(model,stream.readline().strip(),flush=True)
  def cmd(proc,execute,arguments=None):
   obj={'execute':execute};
   if arguments is not None:obj['arguments']=arguments
   stream=streams[[x[0] for x in procs].index(proc)][1];stream.write(json.dumps(obj)+'\n');stream.flush()
   while True:
    line=stream.readline()
    if not line:raise RuntimeError('EOF')
    if not line.strip():continue
    obj=json.loads(line)
    if 'return' in obj or 'error' in obj:return obj
  for proc,_ in procs: print('cap',cmd(proc,'qmp_capabilities'),flush=True)
  for proc,_ in procs: print('initial',cmd(proc,'query-status'),cmd(proc,'human-monitor-command',{'command-line':'info registers'}),flush=True)
  for proc,_ in reversed(procs):print('cont',cmd(proc,'cont'),flush=True)
  def send(i,kind,seq,target,value,duration=0):
   inputs[i][0].sendall(struct.pack('<6I',0x4c364950,kind,seq,target,value&0xffffffff,duration))
  def wait(t):
   time.sleep(t);print('telemetry',clocks,[dict(x) for x in stats], 'rows',[hex(x) for x in rows], 'bytes',capture.stat().st_size if capture.exists() else 0,flush=True)
  measured={}
  def sample(label):
   raw=capture.read_bytes();x=np.frombuffer(raw[:len(raw)//8*8],dtype='<i4').reshape(-1,2).astype(float)/2147483648
   require(len(x)>=24000,'insufficient capture')
   x=x[-24000:];center=x-x.mean(axis=0)
   mean=center.reshape(10,2400,2).mean(axis=0)
   corr=[float(np.max(np.abs(np.fft.ifft(np.fft.fft(mean[:,c])*np.conj(np.fft.fft(reference))))) / max(1e-20,np.linalg.norm(mean[:,c])*reference_norm)) for c in range(2)]
   rms=np.sqrt(np.mean(center**2,axis=0)).tolist();peak=np.max(np.abs(x),axis=0).tolist()
   measured[label]={'rms':rms,'peak':peak,'periodic_corr':corr,'stereo_diff':float(np.max(np.abs(x[:,0]-x[:,1])))}
   print('TD3_AUDIO',label,json.dumps(measured[label]),flush=True)
  wait(8);send(0,6,100,4,700);send(1,4,110,0,-30);wait(1);send(0,8,103,1,0);wait(4);sample('active')
  send(1,3,104,10,1,100);wait(3);sample('muted')
  send(1,3,105,10,1,100);wait(3);sample('restored')
  send(0,8,106,0,0);wait(2);sample('stopped')
  for c in range(2):
   active=measured['active']['rms'][c]; restored=measured['restored']['rms'][c]
   require(active>1e-4 and measured['active']['peak'][c]<.95,'signal missing or clips')
   require(measured['active']['periodic_corr'][c]>.9 and measured['restored']['periodic_corr'][c]>.9,'source fingerprint not recovered')
   require(measured['muted']['rms'][c]<active*.01 and measured['stopped']['rms'][c]<active*.01,'mute/stop suppression')
   require(abs(20*np.log10(restored/active))<2,'restored gain')
  require(h(source.read_bytes())==expected,'source changed')
  print('TD3_HISTORICAL_EXCERPT_TO_L6_PASS',flush=True)
  for proc,_ in procs: print('stop',cmd(proc,'stop'),flush=True); print('after',cmd(proc,'query-status'),cmd(proc,'human-monitor-command',{'command-line':'info registers'}),flush=True)
  for proc,_ in procs:print('quit',cmd(proc,'quit'),flush=True)
 finally:
  for proc,err in procs:
   if proc.poll() is None:proc.terminate()
   try:proc.wait(timeout=2)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
   err.seek(0); print('exit',proc.returncode,'stderr',err.read()[-2000:],flush=True);err.close()

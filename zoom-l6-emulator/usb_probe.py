"""Direct diagnostic USB multichannel burst, not an OS USB driver or live qualification."""
import argparse,hashlib,json,socket,struct,time
from pathlib import Path
import numpy as np
import l6_session
p=argparse.ArgumentParser();p.add_argument('engine');p.add_argument('firmware');p.add_argument('output');a=p.parse_args()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
base=Path(l6_session.__file__).read_text();need(hashlib.sha256(base.encode()).hexdigest()=='195b9a59b0283cd6a20c651fe4c3736ab359bc78d055269259e14ca0cc1361bf','runner pin')
def repl(old,new):
 global base
 need(base.count(old)==1,'runner context '+old);base=base.replace(old,new)
repl('pairs=[socket.socketpair() for _ in range(4)];link,control=pairs[:2];inputs=pairs[2:]','pairs=[socket.socketpair() for _ in range(5)];link,control=pairs[:2];inputs=pairs[2:4];usb=pairs[4]')
repl('L6_AUDIO_RAW_CAPTURE=str(capture))','L6_AUDIO_RAW_CAPTURE=str(capture),L6_USB_FD=str(usb[1].fileno()))')
repl('pass_fds=(link[i].fileno(),control[i].fileno(),inputs[i][1].fileno())','pass_fds=(link[i].fileno(),control[i].fileno(),inputs[i][1].fileno())+((usb[1].fileno(),) if i==0 else ())')
repl('def send(i,kind,target,value):','def send(i,kind,target,value,duration=0):')
repl('seq,target,value&0xffffffff,0))','seq,target,value&0xffffffff,duration))')
repl('deadline=time.monotonic()+65','deadline=time.monotonic()+75')
point='                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]'
repl(point,'''                send(1,3,6,1,100);guest_wait(400);send(1,3,47,1,100);guest_wait(400)
                report.update(usb_test(usb[0],out));guest_wait(300)
'''+point)
def usb_test(sock,out):
 sock.settimeout(8);seq=0;limit=time.monotonic()+45
 def read(n):
  b=bytearray()
  while len(b)<n:
   part=sock.recv(n-len(b));need(part,'USB EOF');b.extend(part)
  return bytes(b)
 def req(kind,ep,size,data=b''):
  nonlocal seq
  need(time.monotonic()<limit,'USB deadline');seq+=1;sock.sendall(struct.pack('<5I',0x4c365553,kind,seq,ep,size)+data);magic,k,n,status,count=struct.unpack('<IIIiI',read(20));need((magic,k,n)==(0x4c365553,0x80000000,seq) and count<=524288,'USB response');return status,read(count)
 def token(kind,ep,size,data=b''):
  while True:
   status,b=req(kind,ep,size,data)
   if status!=-11:return status,b
   time.sleep(.002)
 def ctl(bm,r,v,idx,n,expected=None):
  for attempt in range(100):
   status,_=req(2,0,8,struct.pack('<BBHHH',bm,r,v,idx,n))
   if status in (-11,-19,-104):time.sleep(.025);continue
   need(status==0,'SETUP '+str(status));status,data=token(3,0x80,16384)
   if status in (-19,-104):time.sleep(.025);continue
   need(status==0,'IN '+str(status));need(len(data)<=n,'wLength')
   if bm&0x80:
    status,_=token(4,0,0)
    if status in (-19,-104):continue
    need(status==0,'status stage')
   if expected is None or len(data)==expected:return data
  raise RuntimeError('control retry exhausted')
 need(req(1,1,0)[0]==0,'attach');dev=ctl(0x80,6,0x100,0,18,18);cfg=ctl(0x80,6,0x200,0,0x3fff);need(struct.unpack_from('<HH',dev,8)==(0x1686,0x089f) and len(cfg)==598,'USB identity');ctl(0,9,cfg[5],0,0);ctl(1,11,2,1,0);ctl(1,11,2,2,0);print('ENUMERATED',flush=True)
 (out/'device.bin').write_bytes(dev);(out/'config.bin').write_bytes(cfg);bursts=[]
 for b in range(4):
  frames=1200;idx=np.arange(frames*6)+b*frames*6;t=idx/48000;tones=[300,700,1100,1500];pcm=(np.round(.002*(2**23)*np.column_stack([np.sin(2*np.pi*f*t) for f in tones])).astype('<i4')<<8).astype('<i4');payload=struct.pack('<HH',frames,336)+b''.join(struct.pack('<H',96)+pcm[i*6:(i+1)*6].tobytes() for i in range(frames));status,data=req(6,0x281,len(payload),payload);need(status==0,'iso transaction status');pos=0;parts=[];out_errors=[];in_errors=[];lengths={}
  for i in range(frames):
   need(pos+8<=len(data),'iso header');o,n=struct.unpack_from('<ii',data,pos);pos+=8;need(o<=0 and n<=336,'iso status range');out_errors.append(o) if o else None
   if n<0:in_errors.append(n)
   else:
    need(pos+n<=len(data) and n%48==0,'iso payload');parts.append(data[pos:pos+n]);lengths[n]=lengths.get(n,0)+1;pos+=n
  need(pos==len(data),'iso trailing data');raw=b''.join(parts);(out/f'usb-{b}.s32').write_bytes(raw);x=np.frombuffer(raw,'<i4').reshape(-1,12).astype(float)/2147483648;need(len(x)>0,'empty burst');w=np.hanning(len(x));t=np.arange(len(x))/48000;db=[[float(20*np.log10(max(1e-12,2*abs(np.dot(w*np.exp(-2j*np.pi*f*t),x[:,c]))/w.sum()))) for c in range(12)] for f in tones];r={'burst':b,'microframes':frames,'out_errors':out_errors,'in_errors':in_errors,'packet_sizes':lengths,'sample_frames':len(x),'tone_dbfs_by_lane':db,'peak':float(abs(x).max()),'sha256':hashlib.sha256(raw).hexdigest()};bursts.append(r);print('BURST',b,len(out_errors),len(in_errors),len(x),flush=True)
 need(req(1,0,0)[0]==0,'detach');return {'vid':'1686','pid':'089f','configuration_bytes':len(cfg),'alternate':2,'bursts':bursts}
out=Path(a.output).resolve();src=out.with_suffix('.f32');raw=bytes(48000*8);src.write_bytes(raw);sources=[dict(channel=ch,path=str(src),sha256=hashlib.sha256(raw).hexdigest(),container='raw',format='f32le',rate=48000,lanes=2,frames=48000,map=[0,1],gain=1,offset_frames=0) for ch in [5,6]];report={};env={'__name__':'candidate','usb_test':usb_test,'report':report};exec(compile(base,'candidate','exec'),env);r=env['run'](a.engine,a.firmware,sources,out,1000);report.update(status='USB_MULTICHANNEL_DIAGNOSTIC',guest_exits=r['guest_exits'],acknowledged_commands=r['acknowledged_commands'],real_time_verified=False);(out/'usb.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

"""Bounded private offline mixer session. Not a public service or sandbox."""
import argparse, hashlib, json, os, socket, struct, subprocess, tempfile, time, threading, zipfile
from pathlib import Path
from pcm_adapter import prepare
ENGINE='ca707edfc3b6c4a47eb241530561a3023241cc53cb94a1b5c83dd64978c1ce0f'
FIRMWARE='0517813eca54f29f6bb70d2010d9b34642c16613bea3e7c8c9e6d73bf1c5ba60'
MAIN='23a81cc8b0a6bcf4497b50c95c6fcaa9fc9b4d4411b2faf08771029e7aada07d'
PANEL='6298a44cb2dd5f57b6e2ea7b5e816b5625ec81355e548a7130eede7ac89c5a88'
def sha(data): return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok: raise RuntimeError(msg)

def run(root,archive,sources,output,duration):
    need(type(duration) is int and 500<=duration<=5000,'duration outside 500..5000 guest ms')
    root=Path(root).resolve(strict=True); archive=Path(archive).resolve(strict=True)
    q=root/'usr/share/l6max-emulator/libexec/qemu-system-arm'; need(sha(q.read_bytes())==ENGINE,'wrong QEMU')
    archive_sha=sha(archive.read_bytes())
    with zipfile.ZipFile(archive) as z:
        info=z.getinfo('L6_v1.20_E/L6.BIN');need(info.file_size==0x395200,'wrong package size');b=z.read(info)
    need(sha(b)==FIRMWARE,'wrong firmware')
    main=b[0x200:0x200+int.from_bytes(b[0x2851f8:0x2851fc],'little')];panel=b[0x285200:0x288680]
    need(sha(main)==MAIN and sha(panel)==PANEL,'wrong segments')
    out=Path(output).resolve();out.mkdir(mode=0o700,exist_ok=False)
    receipt={'schema':'zoom.l6.session/v1','status':'ERROR','engine_sha256':ENGINE,'firmware_sha256':FIRMWARE,'duration_guest_ms':duration,'hardware_access_requested':False}
    try:
        with tempfile.TemporaryDirectory(prefix='l6-run-') as td:
            p=Path(td);audio=p/'audio';receipt['preparation']=prepare(sources,audio)
            for name,data in {'main_firmware':main,'secondary_firmware':panel,'resource_region':b[0x295200:-0x40],'main_trailer':b[0x2851f8:0x285200],'secondary_trailer':b[0x2951f8:0x295200],'main_header':b[0x100:0x200],'system_header':b[:0x100],'package_footer':b[-0x40:]}.items():
                (p/(name+'.bin')).write_bytes(data)
            capture=p/'master.s32';pairs=[socket.socketpair() for _ in range(4)];link,control=pairs[:2];inputs=pairs[2:];procs=[];mon=[];readers=[];errors=[];rows=[0]*8;clocks=[0,0];ack=set();seq=0;deadline=time.monotonic()+65
            def drain(i,s):
                buf=b''
                try:
                    while True:
                        part=s.recv(65536)
                        if not part:return
                        buf+=part
                        while len(buf)>=24:
                            magic,kind,n,target,value,ms=struct.unpack('<6I',buf[:24]);buf=buf[24:]
                            need(magic==0x4c364950,'input protocol magic')
                            if kind==0x80000008:clocks[i]=ms
                            elif kind==0x80000001:ack.add((i,n))
                            elif kind==0x80000003:errors.append('guest rejected command')
                            elif i==1 and kind==0x80000005 and target<8:rows[target]=value
                            elif i==1 and kind==0x8000000a and target<64:
                                r,g=divmod(target,8)
                                for k in range(3):
                                    mask=1<<(3*g+k);rows[r]=(rows[r]|mask) if (value>>(8*k))&255 else (rows[r]&~mask)
                except Exception as e:errors.append(str(e))
            def wait(pred):
                while not pred():
                    need(not errors and all(x.poll() is None for x in procs),'guest or input failure')
                    need(time.monotonic()<deadline,'session deadline');time.sleep(.02)
            def qmp(i,command):
                s,f=mon[i];f.write(json.dumps({'execute':command})+'\n');f.flush()
                while True:
                    need(time.monotonic()<deadline,'QMP deadline');line=f.readline();need(bool(line),'QMP EOF');r=json.loads(line);need('error' not in r,'QMP error: '+str(r.get('error')))
                    if 'return' in r:return r['return']
            def send(i,kind,target,value):
                nonlocal seq
                seq+=1;inputs[i][0].sendall(struct.pack('<6I',0x4c364950,kind,seq,target,value&0xffffffff,0));wait(lambda:(i,seq) in ack)
            def guest_wait(ms):
                target=clocks[0]+ms;wait(lambda:clocks[0]>=target)
            try:
                for i in range(2):
                    t=threading.Thread(target=drain,args=(i,inputs[i][0]),daemon=True);t.start();readers.append(t)
                    env={'PATH':'/usr/bin:/bin','HOME':str(p),'LD_LIBRARY_PATH':str(root/'usr/lib'),'L6_INPUT_FD':str(inputs[i][1].fileno()),'L6_PANEL_CONTROL_FD':str(control[i].fileno())}
                    if i==0:env.update(L6_PANEL_FIRMWARE=str(p/'secondary_firmware.bin'),L6_AUDIO_INPUT_DIR=str(audio),L6_AUDIO_RAW_CAPTURE=str(capture))
                    else:env.update(L6_MODEL='l6',L6_PANEL_REALTIME='1')
                    address=str(p/f'{i}.qmp');args=[str(q),'-M',['l6max-main','l6max-panel'][i],'-accel','tcg','-icount',['shift=2,align=on,sleep=on','shift=6,sleep=off'][i],'-kernel',str(p/['main_firmware.bin','secondary_firmware.bin'][i]),'-S','-display','none','-monitor','none','-serial','chardev:panel-link','-chardev',f'socket,id=panel-link,fd={link[i].fileno()},server=off','-qmp',f'unix:{address},server=on,wait=off','-no-shutdown']
                    with (out/f'guest-{i}.log').open('wb') as log:
                        procs.append(subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=log,stderr=log,env=env,cwd=p,pass_fds=(link[i].fileno(),control[i].fileno(),inputs[i][1].fileno())))
                    s=socket.socket(socket.AF_UNIX);s.settimeout(4);wait(lambda:Path(address).exists());s.connect(address);f=s.makefile('rw');mon.append((s,f));need('QMP' in json.loads(f.readline()),'no QMP greeting');qmp(i,'qmp_capabilities');need(qmp(i,'query-status')['status']=='prelaunch','wrong initial state')
                for i in (1,0):qmp(i,'cont')
                wait(lambda:clocks[0]>=4000 and bool(rows[4]&256));guest_wait(1000)
                send(0,6,4,700)
                for src in sources:send(1,4,src['channel']-1,-30);guest_wait(300)
                send(0,8,1,0);guest_wait(1000)
                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]
                need(end>start and end-start<=48000*8*(duration/1000+1),'capture length invalid')
                send(0,8,0,0)
                for i in (0,1):qmp(i,'stop')
                for i in (0,1):qmp(i,'quit')
                for proc in procs:need(proc.wait(timeout=5)==0,'unclean QEMU exit')
                need(not errors,'input error')
                data=capture.read_bytes()[start:end];need(len(data)==end-start,'truncated capture')
                for src in sources:need(sha(Path(src['path']).read_bytes())==src['sha256'],'source changed')
                need(sha(archive.read_bytes())==archive_sha and sha(q.read_bytes())==ENGINE,'engine or firmware changed')
                (out/'master.s32').write_bytes(data);need(sha((out/'master.s32').read_bytes())==sha(data),'capture readback')
                receipt.update(status='CAPTURE_VERIFIED',capture={'format':'s32le','rate':48000,'lanes':2,'frames':len(data)//8,'sha256':sha(data),'guest_start_ms':begin,'guest_end_ms':finish},acknowledged_commands=seq,guest_exits=[x.returncode for x in procs])
            finally:
                for proc in procs:
                    if proc.poll() is None:
                        proc.terminate()
                        try:proc.wait(timeout=2)
                        except subprocess.TimeoutExpired:proc.kill();proc.wait()
                for s,f in mon:f.close();s.close()
                for pair in pairs:
                    for s in pair:
                        try:s.shutdown(socket.SHUT_RDWR)
                        except OSError:pass
                        s.close()
                for t in readers:t.join(timeout=1)
    except Exception as e:
        receipt.update(status='ERROR',error=str(e));raise
    finally:
        (out/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    return receipt

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('root');a.add_argument('archive');a.add_argument('manifest',type=Path);a.add_argument('output');a.add_argument('--duration',type=int,default=2000);v=a.parse_args()
    print(json.dumps(run(v.root,v.archive,json.loads(v.manifest.read_text()),v.output,v.duration),sort_keys=True))

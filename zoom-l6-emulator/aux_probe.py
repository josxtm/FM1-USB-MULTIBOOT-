"""Read-only SAI3 DMA ring diagnostic for the pinned stock L6. Not continuous capture."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np

BASE_SHA = '195b9a59b0283cd6a20c651fe4c3736ab359bc78d055269259e14ca0cc1361bf'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def derive(base):
    require(digest(base.encode()) == BASE_SHA, 'unexpected common runner')
    def replace(old, new):
        nonlocal base
        require(base.count(old) == 1, 'unexpected runner layout')
        base = base.replace(old, new)
    replace('def qmp(i,command):', 'def qmp(i,command,arguments=None):')
    replace("json.dumps({'execute':command})", "json.dumps({'execute':command, **({'arguments':arguments} if arguments else {})})")
    replace('def send(i,kind,target,value):', 'def send(i,kind,target,value,duration=0):')
    replace('seq,target,value&0xffffffff,0))', 'seq,target,value&0xffffffff,duration))')
    replace('deadline=time.monotonic()+65', 'deadline=time.monotonic()+100')
    point = '                start=capture.stat().st_size//8*8;begin=clocks[0];guest_wait(duration);end=capture.stat().st_size//8*8;finish=clocks[0]'
    injection = '''                def snapshot(label):
                    import re
                    qmp(0,'stop');qmp(1,'stop')
                    def words(addr,count):
                        text=qmp(0,'human-monitor-command',{'command-line':f'xp /{count}wx {addr:#x}'})
                        vals=[int(v,16) for v in re.findall(r'0x[0-9a-fA-F]{8}',text)]
                        need(len(vals)==count,'unexpected monitor reply')
                        return vals
                    need(words(0x400ec030,1)==[0x80000054],'SAI3 DMA route mismatch')
                    descriptor=words(0x2000f540,8)
                    need(descriptor==[0x2000d8e0,0x02020004,8,0,0x4038c020,0x00800000,0x2000f540,0x00800010],'SAI3 descriptor mismatch')
                    tcd=words(0x400e9180,8)
                    need(0x2000d8e0<=tcd[0]<0x2000dce0 and tcd[2]==8 and tcd[4]==0x4038c020 and tcd[6]==0x2000f540,'active DMA mismatch')
                    qmp(0,'pmemsave',{'val':descriptor[0],'size':1024,'filename':str(out/(label+'.s32'))})
                    qmp(1,'cont');qmp(0,'cont')
                snapshot('baseline')
                send(1,3,20,1,100);guest_wait(500);send(1,4,0,-30);guest_wait(1000);snapshot('aux1')
                send(1,3,23,1,100);guest_wait(500);send(1,4,2,-30);guest_wait(1000);snapshot('both')
                send(1,3,20,1,100);guest_wait(500);send(1,4,0,60);guest_wait(1000);snapshot('aux2')
                send(1,3,23,1,100);guest_wait(500);send(1,4,2,60);guest_wait(1000);snapshot('closed')
'''
    replace(point, injection + point)
    return base


def analyze(path):
    raw = path.read_bytes()
    require(len(raw) == 1024, 'ring snapshot size')
    x = np.frombuffer(raw, '<i4').reshape(128, 2).astype(float) / 2147483648
    # The DMA ring contains two 64-frame halves; fit each separately, because
    # the wrap may join nonconsecutive time windows.
    t = np.arange(64) / 48000
    a = np.column_stack([np.ones(64)] + [g(2*np.pi*f*t) for f in (300,700,800) for g in (np.sin,np.cos)])
    amplitudes = []
    for block in (x[:64], x[64:]):
        c = np.linalg.lstsq(a, block, rcond=None)[0]
        amplitudes.append(np.hypot(c[1::2], c[2::2]))
    amps = np.asarray(amplitudes)
    return dict(sha256=digest(raw), rms=np.sqrt(np.mean(x*x,axis=0)).tolist(), min_amplitude=amps.min(axis=0).tolist(), max_amplitude=amps.max(axis=0).tolist())


def probe(root, firmware, output):
    base = Path(__file__).with_name('l6_session.py')
    code = derive(base.read_text())
    out = Path(output).absolute()
    out.mkdir(mode=0o700,exist_ok=False)
    t = np.arange(48000)/48000
    sources=[]
    for ch, tones in [(1,[300]),(3,[700,800])]:
        data=np.column_stack([.0005*np.sin(2*np.pi*f*t) for f in tones]).astype('<f4').tobytes()
        p=out/f'fixture{ch}.f32';p.write_bytes(data)
        sources.append(dict(channel=ch,path=str(p),sha256=digest(data),container='raw',format='f32le',rate=48000,lanes=len(tones),frames=48000,map=list(range(len(tones))),gain=1,offset_frames=0))
    manifest=out/'manifest.json';manifest.write_text(json.dumps(sources))
    run=out/'run'
    with tempfile.TemporaryDirectory(prefix='l6-aux-code-') as td:
        script=Path(td)/'probe.py';script.write_text(code)
        # The derived runner imports the existing pinned PCM adapter.
        import os
        env=dict(os.environ,PYTHONPATH=str(base.parent))
        with (out/'probe.log').open('wb') as log:
            subprocess.run([sys.executable,'-O',str(script),str(Path(root).resolve()),str(Path(firmware).resolve()),str(manifest),str(run),'--duration','1000'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=115,check=True)
    r=json.loads((run/'receipt.json').read_text())
    require(r['status']=='CAPTURE_VERIFIED' and r['guest_exits']==[0,0] and r['acknowledged_commands']==13,'guest session failed')
    m={label:analyze(run/(label+'.s32')) for label in ('baseline','aux1','both','aux2','closed')}
    for label in ('baseline','closed'):
        require(max(m[label]['rms'])<1e-8,'both sends not silent: '+label)
    for label in ('aux1','both'):
        require(m[label]['min_amplitude'][0][0]>.01 and max(m[label]['max_amplitude'][i][0] for i in (1,2))<.001,'AUX1 tone isolation')
    for label in ('both','aux2'):
        require(min(m[label]['min_amplitude'][i][1] for i in (1,2))>.005 and m[label]['max_amplitude'][0][1]<.001,'AUX2 tone isolation')
    require(m['aux1']['rms'][1]<1e-8 and m['aux2']['rms'][0]<1e-8,'selective send silence')
    result=dict(schema='zoom.l6.aux.ring/v1',status='AUX_DMA_SNAPSHOT_PASS',measurements=m,receipt_sha256=digest((run/'receipt.json').read_bytes()),capture_continuous=False,physical_ports_verified=False)
    (out/'aux.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root');p.add_argument('firmware');p.add_argument('output');a=p.parse_args()
    print(json.dumps(probe(a.root,a.firmware,a.output),sort_keys=True))

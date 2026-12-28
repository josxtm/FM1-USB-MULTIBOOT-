# SPDX-License-Identifier: GPL-3.0-only
"""F03.05. Adapt OPTIONS and note script from tests/emu_test.py to the official empty FWSC."""
import json,os,sys,struct,hashlib,subprocess,re,wave,tempfile,concurrent.futures,traceback
from pathlib import Path
import numpy as np
from PIL import Image
src=Path(os.environ['DOCK']).resolve()
sys.path.insert(0,str(src/'tools'))
import tryit,hbmod,dock
out=Path('evidence/emu').resolve()
pkg=Path(os.environ['FW']).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(pkg.read_bytes())=='650d176c541985b2bdddd1247aeac0c2aaa3634784622926e84bfe5df826a615'
mods=src/'docs/modules'
catalog=json.loads((mods/'modules.json').read_text())
def rms(a):return float(np.sqrt(np.mean(a*a)))
def run(d,fl,keys,ms):
    d.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp);(t/'work').mkdir()
        env=dict(os.environ,FM1_BENCH_KEYS=keys,FM1_ADC_QUIET='1',FM1_USB_WAV=str(t/'raw'),FM1_DUMPRAM=str(t/'ram'))
        cmd=[str(dock.live()),'--fwsc',str(pkg),'--flash',str(fl),'--shot',str(ms),'--usb']
        r=subprocess.run(cmd,cwd=t,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
        (d/'console.log').write_bytes(r.stdout);r.check_returncode()
        ram=(t/'ram').read_bytes();log=dock.read_log(ram)
        (d/'dock.log').write_text(log)
        Image.open(t/'work/panel.ppm').save(d/'panel.png')
        raw=(t/'raw').read_bytes()
        with wave.open(str(d/'audio.wav'),'wb') as w:
            w.setparams((2,2,44100,0,'NONE','NONE'));w.writeframes(raw)
        rec=[struct.unpack_from('<II4h',ram,m.end()) for m in re.finditer(b'HFX1',ram)]
        meta=dict(keys=keys,ms=ms,hfx=rec,overruns=int(re.search(r'(\d+) overruns',log)[1]),worst=float(re.search(r'worst \d+ \(([\d.]+) %',log)[1]),frames=len(raw)//4,usb_clean=b'0 of them underruns' in r.stdout,sha256_pcm=sha(raw))
        (d/'session.json').write_text(json.dumps(meta,indent=2))
        return meta,log,np.frombuffer(raw,'<i2').reshape(-1,2).astype(float)
def align(x,t):
    # USB packet anchor varies slightly. Match first audible crossing within 100 ms of known onset.
    k=int((t-.43)*44100); idx=k+np.flatnonzero(abs(x[k:k+8820,0])>100)[0]
    return x[idx:idx+35280]
def diff(x,y):
    # minimize normalized error over +/- 48 samples to avoid scoring a USB start offset as FX
    return min(rms(x[48:-48]-y[48+i:len(y)-48+i]) for i in range(-48,49))/rms(y)
note='1900:21,2250:21^'
second='3900:21,4250:21^'
page='700:8,750:8^,900:e6:8,1000:3,1050:3^,1100:3,1150:3^'
back='1450:8,1500:8^,1650:8,1700:8^'
def case(pair):
    fid,mode=pair
    tag=fid+(str(mode) if fid=='fxtrio' else '')
    d=out/tag;d.mkdir(exist_ok=True)
    data={'id':tag,'status':'FAIL'}
    try:
        blob=(mods/catalog[fid]['file']).read_bytes()
        h=hbmod.parse(blob)[0];data.update(header=h,sha256=sha(blob))
        flash=bytearray(base)
        for at,sector in tryit.sectors_for(blob,[],tryit.package_room(pkg)).items():flash[at:at+4096]=sector
        with tempfile.TemporaryDirectory() as tmp:
            fl=Path(tmp)/'flash';fl.write_bytes(flash)
            change='1200:e2:'+str(mode)+',1300:e3:8' if fid=='fxtrio' else '1250:e2:'+('-3' if fid=='fxcrush' else '6')
            wet=run(d/'wet',fl,','.join([page,change,back,note,'2850:8,2900:8^,3050:e6:8,3150:3,3200:3^']),3450)
            restart=run(d/'restart-off',fl,','.join([note,'2750:8,2800:8^,2950:e6:8,3050:3,3100:3^,3200:3,3250:3^,3400:8,3450:8^,3550:8,3600:8^',second]),5150)
        a,b=align(wet[2],1.9),align(restart[2],1.9);off=align(restart[2],3.9)
        vals=[q for q in wet[0]['hfx'] if q[0]==q[1]!=0]
        goal={'fxtrio':[mode,38],'fxdelay':[215],'fxchorus':[36],'fxflanger':[26],'fxdrive':[46],'fxcrush':[5],'fxtremolo':[46],'fxphaser':[31],'freeverb':[56]}[fid]
        data.update(wet_delta=diff(a,dry),reboot_delta=diff(b,dry),off_delta=diff(off,dry2),tail_rms=rms(a[21000:]),lr_rms=rms(a[:,0]-a[:,1]),target=goal)
        ok=dict(installed=all('effect ok' in s[1] and h['name'] in s[1] for s in [wet,restart]),
            active=all('effect on' in s[1] for s in [wet,restart]),
            parameter=any(list(v[2:2+len(goal)])==goal for v in vals),
            persisted=any(v in restart[0]['hfx'] for v in vals),
            off=any(q[0]==0 and q[1]!=0 for q in restart[0]['hfx']),
            audio=min(data['wet_delta'],data['reboot_delta'])>.01 and min(rms(a),rms(b))>100,
            recovered=data['off_delta']<.03,stable=all(s[0]['overruns']==0 and s[0]['usb_clean'] and 'strikes: none' in s[1] for s in [wet,restart]))
        data['checks']=ok
        if all(ok.values()):data['status']='PASS'
    except Exception:data['error']=traceback.format_exc()
    (d/'result.json').write_text(json.dumps(data,indent=2))
    print(tag,data['status'],data.get('checks'),data.get('error',''),flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        fl=Path(tmp)/'base';ref=run(out/'dry',fl,note+','+second,5150);base=fl.read_bytes()
        dry=align(ref[2],1.9);dry2=align(ref[2],3.9)
        assert rms(dry)>1000 and rms(dry2)>1000 and 'effect on' not in ref[1] and not ref[0]['overruns']
    jobs=[(k,i) for k,m in catalog.items() if m['kind']=='effect' for i in range(3 if k=='fxtrio' else 1)]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(case,jobs))

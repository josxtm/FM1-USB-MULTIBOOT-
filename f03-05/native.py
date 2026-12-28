# SPDX-License-Identifier: GPL-3.0-only
import os,json,sys,tempfile,re,subprocess,wave,hashlib,traceback
from pathlib import Path
import numpy as np
src=Path(os.environ['DOCK']).resolve()
out=Path('evidence/native').resolve();out.mkdir(parents=True,exist_ok=True)
os.environ.update(ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='print_stacktrace=1:halt_on_error=1')
tmp=tempfile.TemporaryDirectory();os.chdir(tmp.name)
fs=44100
def rms(x):return float(np.sqrt(np.mean(x.astype(float)**2)))
def save(path,x):
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,fs,0,'NONE','NONE'));w.writeframes(x.clip(-32768,32767).astype('<i2').tobytes())
def call(cmd):
    global violation
    print(' '.join(cmd),flush=True)
    r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    print(r.stdout,end='',flush=True)
    if 'runtime error:' in r.stdout:violation=True
    if r.returncode:
        # exact replay before any diagnosis
        q=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        print('REPLAY',q.returncode,q.stdout,flush=True)
        raise RuntimeError(r.stdout[:500])
names='trio chorus flanger delay phaser tremolo drive crush freeverb'.split()
t=np.arange(fs*2)/fs
tone=np.stack([sum(3500*np.sin(2*np.pi*f*t) for f in (110,440,2310,8820)),9000*np.sin(2*np.pi*330*t)],1).astype('<i2')
save(out/'dry.wav',tone)
imp=np.zeros_like(tone);imp[256]=[24000,-6000]
stress=np.zeros((fs*10,2),dtype='<i2')
stress[:fs*3]=np.random.default_rng(42).integers(-32768,32768,(fs*3,2),dtype=np.int16)
stress[0]=[-32768,32767]
resume='--resume' in sys.argv
for name in names:
    if resume and name not in ['crush','phaser','tremolo']: continue
    if name=='crush':os.environ['UBSAN_OPTIONS']='print_stacktrace=1:halt_on_error=0'
    folder='fx'+name if name!='freeverb' else name
    f=src/'modules'/folder/(name+'.c')
    params=re.findall(r'\{"(\w+)",\s*"([^"]*)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\}',f.read_text())
    assert len(params) in (2,3,4),name
    lo,hi,default=[[int(a[i]) for a in params] for i in (2,3,4)]
    mid=[(a+b)//2 for a,b in zip(lo,hi)]
    exe='./h_'+name
    call(['gcc','-std=c11','-O1','-g','-no-pie','-fno-omit-frame-pointer','-fsanitize=address,undefined','-fno-sanitize-recover=all',*(['-fsanitize-recover=shift'] if name=='crush' else []),f'-DFXSRC="{f}"',f'-I{src}/firmware/dock',f'-I{src}/modules/lib',str(src/'tests/fx_host.c'),'-lm','-o',exe])
    if resume and name!='crush':continue
    for m in range(3 if name=='trio' else 1):
        tag=folder+(str(m) if name=='trio' else '')
        meta=dict(status='FAIL',params=params,source=str(f.relative_to(src)),cases={},checks={})
        def run(key,x,p):
            p=list(p)
            if name=='trio':p[0]=m
            x.tofile('input');print(tag,key)
            call([exe,'input','output',*map(str,p)])
            y=np.fromfile('output','<i4').reshape(x.shape).astype(float)
            meta['cases'][key]=dict(values=p,rms=rms(y),peak=float(abs(y).max()),dc=y.mean(0).tolist(),past16=float(np.mean(abs(y)>32767)),lr=rms(y[:,0]-y[:,1]),sha256=hashlib.sha256(Path('output').read_bytes()).hexdigest())
            return y
        violation=False
        try:
            checks=meta['checks']
            y=run('factory',tone,default);save(out/(tag+'.wav'),y)
            checks['active']=rms(y-tone)>1
            checks['stereo']=rms(y[:,0]-y[:,1])>1
            checks['dc']=bool(max(abs(y.mean(0)))<200)
            meta['gain_dB_L']={str(f):float(20*np.log10(max(1e-10,abs(np.fft.rfft(y[:,0])[2*f])/abs(np.fft.rfft(tone[:,0])[2*f])))) for f in (110,440,2310,8820)}
            checks['bypass']=np.array_equal(run('mix0_or_depth0',tone,default[:-1]+[0]),tone)
            checks['silence']=not run('silence',np.zeros_like(tone),hi).any()
            ir=run('impulse',imp,default)
            checks['impulse']=bool(ir.any())
            meta['impulse_tail']=rms(ir[1000:])
            if name in ['delay','freeverb'] or name=='trio' and m==2:checks['tail']=meta['impulse_tail']>0
            for key,vals in [('min',lo),('mid',mid),('max',hi)]:run(key,tone,vals)
            for i,param in enumerate(params):
                if name=='trio' and i==0:continue
                for v in (lo[i],mid[i],hi[i]):
                    p=default.copy();p[i]=v;run(param[0]+str(v),tone,p)
            p=hi.copy()
            if name=='freeverb':p[0]=100;p[1]=0
            y=run('stress',stress,p)
            meta['last_second_rms']=rms(y[-fs:])
            checks['bounded']=bool(abs(y).max()<=2**20 and rms(y[-fs:])<max(10,rms(y[:fs])*.25))
            checks['ubsan']=not violation
            if all(checks.values()):meta['status']='PASS'
        except Exception:meta['error']=traceback.format_exc()
        (out/(tag+'.json')).write_text(json.dumps(meta,indent=2))
        print(tag,meta['status'],meta['checks'])
# Reuse original assertions and the same four binaries, without compiling them twice.
original=(src/'tests/fx_dsp_test.py').read_text()
if resume:original=original[:original.index('print("DRIVE")')]+original[original.index('print("CRUSH")'):]
exec('import numpy as np,subprocess,sys\n'+original[original.index('FS=44100;'):],{})

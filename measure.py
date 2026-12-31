"""Numerical checks. Never emits the source export or a playable recording."""
import base64, ctypes as C, gzip, hashlib, json, sys, time
from pathlib import Path
import numpy as np

def sha(data):
    return hashlib.sha256(data).hexdigest()

raw=Path(sys.argv[1]).read_bytes()
if sha(raw)!="b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb":
    raise ValueError("Expected the original export")
doc=json.loads(raw)
wasm=gzip.decompress(base64.b64decode(doc["wasm"]))
params=json.loads(doc["metadata"])["params"]
assert len(params)==30 and all(p["automatable"] and p["id"]==i for i,p in enumerate(params))
print("JSON",len(raw),sha(raw),"DSP",len(wasm),sha(wasm),"numpy",np.__version__)
lib=C.CDLL("target/release/libfm1_flow_lab.so")
ptr=C.c_void_p
lib.flow_open.argtypes=[C.c_char_p,C.c_size_t]
lib.flow_open.restype=ptr
lib.flow_event.argtypes=[ptr,C.c_int,C.c_int,C.c_float]
lib.flow_render.argtypes=[ptr,ptr,C.c_size_t]
lib.flow_close.argtypes=[ptr]
lib.flow_close.restype=None
class Synth:
    def __init__(self,patch):
        self.h=lib.flow_open(raw,len(raw))
        if not self.h: raise ValueError("ABI")
        for i,v in patch.items(): self.event(0,i,v)
    def __enter__(self):return self
    def __exit__(self,*args):lib.flow_close(self.h)
    def event(self,status,k,v=0):
        if lib.flow_event(self.h,status,k,v):raise ValueError((status,k,v))
    def render(self,n):
        buf=np.empty((n,2),np.float32)
        for i in range(0,n,256):
            frames=min(n-i,256)
            if lib.flow_render(self.h,buf.ctypes.data+8*i,frames)!=frames:raise ValueError("trap")
        if not np.isfinite(buf).all():raise ValueError("invalid output")
        return buf

def rms(buf):
    return np.mean(np.square(buf,dtype=np.float64))**.5
dry={0:-12,1:0,2:90,6:0,7:0,8:0,9:0,10:15000,11:.71,12:0,13:2,14:10,15:100,16:10,24:0,27:0,29:0}
def voices():
    keys=list(range(60,76))
    freqs=440*2**((np.array(keys)-69)/12)
    n=19200
    t=np.arange(n)/48000
    bank=np.exp(-2j*np.pi*freqs[:,None]*t)*np.hanning(n)*4/n
    def levels(s):
        s.render(7200)
        return np.max(np.abs(bank@s.render(n)),axis=1)
    with Synth(dry) as s:
        for k in keys:s.event(144,k,90)
        base=levels(s)
        print("base",base)
        count=0
        for i,k in enumerate(keys):
            s.event(128 if i%2 else 144,k,0)
            a=levels(s)
            ratio=a/np.maximum(base,1e-10)
            other=np.delete(ratio,i)
            s.event(144,k,90)
            b=levels(s)
            ok=bool(base[i]>1e-4 and ratio[i]<.1 and min(other)>.5 and b[i]>.5*base[i])
            print("key=%d Hz=%.3f amplitude=%.7f off_ratio=%.6f other_min_ratio=%.4f restored=%.7f ok=%s"%(k,freqs[i],base[i],ratio[i],min(other),b[i],ok))
            count+=int(ok)
        print("independent",count,"/16")
        for k in keys:s.event(128,k)
        s.render(12000)
        print("dry released rms",rms(s.render(4800)))
        assert all(lib.flow_event(s.h,*e)!=0 for e in [(144,128,100),(144,-1,90),(144,60,128),(144,60,-1),(128,128,0),(0,30,1)])
    for vel in [1,32,64,96,127]:
        with Synth(dry) as s:
            s.event(144,69,vel)
            s.render(6000)
            print("velocity",vel,"rms",rms(s.render(9600)))
def automate():
    def case(i,p,move):
        with Synth({}) as s:
            s.event(144,48,93)
            blocks=[]
            for j in range(144):
                if j==28:s.event(144,64,110)
                if j==49:s.event(128,48)
                if j==67:s.event(128,64)
                if j==96:s.event(144,57,80)
                if j==124:s.event(128,57)
                if move:
                    q=j%72
                    x=np.interp(q,[0,8,27,42,60,71],[p["default"],p["min"],p["min"],p["max"],p["max"],p["default"]])
                    s.event(0,i,round(x) if p["stepped"] else x)
                blocks.append(s.render(256))
            return np.concatenate(blocks)
    ref=case(0,params[0],False)
    print("repeat rms delta",rms(ref-case(0,params[0],False)))
    count=0
    for i,p in enumerate(params):
        buf=case(i,p,True)
        delta=rms(buf-ref)
        count+=int(delta>1e-6)
        print(i,p["name"],"range",p["min"],p["default"],p["max"],"rms_delta",round(delta,9),"peak",round(float(abs(buf).max()),6))
    print("audible_delta_above_1e-6",count,"/30")
def fx():
    for name,patch in [("dry",{}),("delay120",{25:120,26:0,27:65}),("delay240",{25:240,26:0,27:65}),("feedback",{25:120,26:65,27:65}),("room20",{28:20,29:70}),("room90",{28:90,29:70})]:
        with Synth({**dry,**patch}) as s:
            s.render(12000)
            s.event(144,69,115)
            s.render(1440)
            s.event(128,69)
            a=s.render(48000)
            print(name,"rms windows after off +100/220/340/700ms",*[round(rms(a[t*48:(t+60)*48]),9) for t in (100,220,340,700)])
def soak():
    with Synth({}) as s:
        start=time.monotonic()
        peak=clips=0
        h=hashlib.sha256()
        for i in range(120):
            for k in range(48,64):
                s.event(144,k,32+(k*11+i)%95)
            s.event(0,10,200+(i*751)%15500)
            a=s.render(19200)
            for k in range(48,64):s.event(128,k)
            a=np.concatenate((a,s.render(4800)))
            peak=max(peak,float(abs(a).max()))
            clips+=int(np.sum(abs(a)>1))
            h.update(a.tobytes())
        print("seconds_rendered=60 notes=1920 peak",peak,"samples_over_1",clips,"output_sha256",h.hexdigest(),"wall_sec",time.monotonic()-start)
        s.render(240000)
        print("tail_5s_rms",rms(s.render(4800)))
for name in sys.argv[2:]:
    {"voices":voices,"automate":automate,"fx":fx,"soak":soak}[name]()

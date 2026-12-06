"""16H: inference with the official Transkun 2.0.1 bundle. No ref inputs."""
import argparse,hashlib,importlib.metadata as md,json,math,platform,resource,sys,time
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read

WEIGHT='50a80010effc2a59ffcd068a95cd2b29bd7f23a27a3515bc3ccd209c89a3d44c'
CONF='d3d989214eb148230ee5df476d994dcde6af595904d3f968f1221d2e3bea5ac6'
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def offline(ev,args):
    if ev in ('socket.connect','subprocess.Popen','os.system'):
        raise RuntimeError('No network connections or subprocesses allowed during inference')
def valid_note(p,a,b,seconds):
    return 0<p<=127 and math.isfinite(a) and math.isfinite(b) and 0<=a<b<=seconds
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav',type=Path);parser.add_argument('sha256');parser.add_argument('output',type=Path)
    a=parser.parse_args()
    sys.addaudithook(offline)
    import torch,soxr,moduleconf
    import transkun
    w=Path(transkun.__file__).parent/'pretrained/2.0.pt'
    c=w.with_name('2.0.conf')
    assert sha(w)==WEIGHT and sha(c)==CONF and sha(a.wav)==a.sha256
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    sr,x=read(a.wav)
    assert x.dtype==np.float32 and x.ndim==2 and x.shape[1]==2 and np.isfinite(x).all()
    seconds=len(x)/sr
    assert sr in (44100,48000)
    t0=time.monotonic()
    cm=moduleconf.parseFromFile(str(c))['Model']
    model=cm.module.TransKun(conf=cm.config).eval()
    ck=torch.load(w,map_location='cpu',weights_only=True)
    state=ck['best_state_dict'] if 'best_state_dict' in ck else ck['state_dict']
    model.load_state_dict(state,strict=True)
    del ck,state
    model_load=time.monotonic()-t0
    assert model.fs==44100 and model.segmentHopSizeInSecond==8 and model.segmentSizeInSecond==16
    tick=time.monotonic()
    if sr!=model.fs:
        x=soxr.resample(x,sr,model.fs,quality='HQ')
    x=np.ascontiguousarray(x,dtype=np.float32)
    input_sha=hashlib.sha256(x.astype('<f4',copy=False).tobytes()).hexdigest()
    with torch.inference_mode():
        est=model.transcribe(torch.from_numpy(x),discardSecondHalf=False)
    elapsed=time.monotonic()-tick
    good=[];bad=[]
    ctrl=0
    for note in est:
        p,st,en=int(note.pitch),float(note.start),float(note.end)
        if p<=0:
            ctrl+=1; continue
        if not valid_note(p,st,en,seconds):
            bad.append([p,st if math.isfinite(st) else None,en if math.isfinite(en) else None]);continue
        good.append([p,st,en])
    packages={n:md.version(n) for n in ('transkun','numpy','scipy','soxr','torch','moduleconf','pretty-midi','mir_eval','ncls','torch-optimizer')}
    evidence=dict(wav_sha256=a.sha256,checkpoint_sha256=WEIGHT,configuration_sha256=CONF,
                  input_pcm_sha256=input_sha,input_frames=len(x),duration_seconds=seconds,
                  input_rate_source=sr,model_rate=model.fs,config_segments_seconds=[16,8],weights_bytes=w.stat().st_size,
                  parameter_count=sum(p.numel() for p in model.parameters()),load_seconds=model_load,inference_seconds=elapsed,
                  max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  output=good,quarantined=bad,control_events=ctrl,separate_pedal=True,packages=packages,
                  arch=platform.machine(),python=platform.python_version(),runner_sha256=sha(__file__))
    tmp=a.output.with_suffix('.tmp');tmp.write_text(json.dumps(evidence,sort_keys=True,allow_nan=False,indent=2)+'\n');tmp.replace(a.output)
    print(a.sha256,len(good),len(bad),ctrl,round(elapsed,3),evidence['max_rss_kib'],sha(a.output),flush=True)
if __name__=='__main__':main()

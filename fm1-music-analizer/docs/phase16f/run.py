import argparse,json,time,hashlib,resource,sys,math,platform
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import resample_poly,butter,sosfiltfilt
from basic_pitch import inference as I,note_creation as nc
import basic_pitch as bp
import onnxruntime as rt
from prototype import propose
cli=argparse.ArgumentParser(description='16F: experiment only, not a production transcriber')
cli.add_argument('inputs',type=Path,help='JSON mapping bank names to {wav, sha}; no references')
cli.add_argument('output',type=Path,help='local file; contains notewise emissions; do not publish on shared surfaces')
args=cli.parse_args()
P=Path(__file__).parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(path,v):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(v,allow_nan=False,indent=2,sort_keys=True)+'\n');tmp.replace(path)
def offline(ev,args):
    if ev=='socket.connect':raise RuntimeError('No socket connects')
sys.addaudithook(offline)
w=next(Path(bp.__file__).parent.rglob('*.onnx'))
assert sha(w)=='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'
opt=rt.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
ses=rt.InferenceSession(str(w),sess_options=opt,providers=['CPUExecutionProvider'])
def infer(x,dt=0):
    frames=30;overlap=frames*I.FFT_HOP
    windows=[v for v,_ in I.window_audio_file(np.pad(x,(overlap//2,0)),I.AUDIO_N_SAMPLES-overlap)]
    raw=ses.run(tuple('StatefulPartitionedCall:'+str(i) for i in (1,2,0)),{'serving_default_input_2:0':np.asarray(windows,np.float32)})
    mats={k:I.unwrap_output(r,len(x),frames) for k,r in zip(('note','onset','contour'),raw,strict=True)}
    assert all(np.isfinite(v).all() for v in mats.values())
    _,rows=nc.model_output_to_notes(mats,onset_thresh=.5,frame_thresh=.3,min_note_len=11,include_pitch_bends=False)
    return [(int(p),float(a-dt),float(b-dt),float(s)) for a,b,p,s,_ in rows],mats
r={'model_sha':sha(w),'bp':'0.4.0','onnxruntime':rt.__version__,'arch':platform.machine(),'banks':{},'code_sha256':{'runner':sha(__file__),'prototype':sha(P/'prototype.py'),'inputs':sha(args.inputs)}}
for k,m in json.loads(args.inputs.read_text()).items():
    assert sha(m['wav'])==m['sha']
    fs,data=read(m['wav']); div=np.iinfo(data.dtype).max+1 if data.dtype.kind=='i' else 1
    x=data.astype(np.float32).mean(axis=1)/div if data.ndim==2 else data.astype(np.float32)/div
    d=math.gcd(fs,22050)
    x=resample_poly(x,22050//d,fs//d).astype(np.float32); dur=len(data)/fs
    t=time.monotonic();stock,mat=infer(x)
    bsec=time.monotonic()-t
    times=nc.model_frames_to_time(len(mat['note']))
    z={'wav_sha':m['sha'],'input_pcm_mono_sha':hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest(),'duration':dur,'baseline':stock,'baseline_seconds':bsec,'branches':{}}
    for mode,pars,lo,hi in [('A',[.247,.613],28,84),('B',[320,520],28,48)]:
        begun=time.monotonic(); shifted=[];hashes=[]
        for p in pars:
            if mode=='A':
                n=round(p*22050); view=np.pad(x,(n,0))
                y,_=infer(view,n/22050)
            else:
                view=sosfiltfilt(butter(4,p,fs=22050,output='sos'),x).astype(np.float32)
                y,_=infer(view)
            hashes.append(hashlib.sha256(np.asarray(view,dtype='<f4').tobytes()).hexdigest());shifted.append(y)
        ideas,abst,l,rn=propose(stock,*shifted,mat['onset'],mat['note'],times,dur,lo,hi)
        z['branches'][mode]={'new':ideas,'parameters':pars,'view_emissions':list(map(len,shifted)),'in_scope_for_pairing':[l,rn],'abstentions':abst,'seconds':round(time.monotonic()-begun,5),'view_pcm_sha':hashes,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    r['banks'][k]=z
    print(k,len(stock),{j:len(v['new']) for j,v in z['branches'].items()},flush=True)
save(args.output,r)
print(sha(args.output),flush=True)

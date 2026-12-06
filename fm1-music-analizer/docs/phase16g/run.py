"""Entradas públicas de contrato: propone y aplica solo en archivo local experimental."""
from pathlib import Path
import argparse,hashlib,json,resource,time
from scipy.io.wavfile import read
from prototype import propose,apply
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(path,h,raw,stock):
    if sha(path)!=h:raise ValueError('WAV no corresponde al SHA-256 declarado')
    fs,x=read(path);t=time.monotonic()
    edits,stats=propose(x,fs,raw,stock)
    changed=apply(stock,edits)
    return {'wav_sha256':h,'duration':len(x)/fs,'stats':stats,'baseline':stock,'raw_count':len(raw),'ops':edits,'result':changed,
            'seconds':time.monotonic()-t,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'confidence':None,'selection':'BLOCKED_FOR_SELECTION'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav',type=Path);p.add_argument('sha256');p.add_argument('raw',type=Path);p.add_argument('grouped',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    o=run(a.wav,a.sha256,json.loads(a.raw.read_bytes()),json.loads(a.grouped.read_bytes()))
    a.output.write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')

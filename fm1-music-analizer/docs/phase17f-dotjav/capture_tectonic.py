"""Capture only the documented *native* alternate Tectonic render, not the historic PCM."""
import sys
import torch
import dettato
from phase17f import sha, write

NATIVE='9e61a18cac650604daab489f20dba6dbfed586dd2de050a36ba39e3fca4747ad'


def main(wav, path):
    if sha(wav)!=NATIVE or torch.__version__!='2.7.1+cpu' or dettato.__version__!='2.0.1':
        raise ValueError('Native fixture or version mismatch')
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    def audit(event, _):
        if event=='socket.connect':
            raise RuntimeError('No network during Dettato capture')
    sys.addaudithook(audit)
    d=dettato.Dettato.from_pretrained('cpu').transcribe(wav)
    grouped=[{'pitch':int(p),'onset':float(a),'end':float(b)}
             for t in d.tracks if not t.is_drum for a,b,p,*_ in t.notes]
    write(path,{'wav_sha256':NATIVE,'stage':'GROUPED','dettato':'2.0.1','grouped':grouped})


if __name__=='__main__':
    main(*sys.argv[1:])

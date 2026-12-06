"""Capturas stock de Dettato. El analizador no recibe referencias."""
from pathlib import Path
import hashlib
import json
import math
import sys

MIX_SHA="c49fae35ce6dfdb80deccbed353e0c3603e1344229efb9ecc190cb183bd585a2"

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load_stock(path, duration):
    s=json.loads(Path(path).read_bytes())
    if s["wav_sha256"]!=MIX_SHA:
        raise ValueError("Grupos sin vínculo con mezcla original")
    def valid(r):
        p,a,b=r
        return type(p) is int and 0<=p<=127 and math.isfinite(a) and math.isfinite(b) and 0<=a<b<=duration
    groups=[[r for r in g if valid(r)] for g in s["tracks"]]
    return groups,{"tonal":sum(map(len,s["tracks"])),"kit":s["kit"],
                   "outside":sum(map(len,s["tracks"]))-sum(map(len,groups))}

def capture(wav, expected):
    sha=digest(wav)
    if sha!=expected:
        raise ValueError("WAV no corresponde al hash esperado")
    import torch
    import dettato
    if (torch.__version__,dettato.__version__)!=("2.7.1+cpu","2.0.1"):
        raise ValueError("Versiones distintas de 306")
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    def guard(event,args):
        if event=="socket.connect":
            raise RuntimeError("Sin red durante la inferencia")
    sys.addaudithook(guard)
    tr=dettato.Dettato.from_pretrained("cpu").transcribe(wav)
    tracks=[[(int(p),float(a),float(b)) for a,b,p,*_ in t.notes] for t in tr.tracks if not t.is_drum]
    drums=[[ (int(p),float(a),float(b)) for a,b,p,*_ in t.notes] for t in tr.tracks if t.is_drum]
    flat={"wav_sha256":sha,"dettato":"2.0.1","stage":"GROUPED"}
    for key,rs in (("grouped",tracks),("drums_route",drums)):
        flat[key]=[{"pitch":p,"onset":a,"end":b} for g in rs for p,a,b in g]
    return {"wav_sha256":sha,"tracks":tracks,"kit":sum(map(len,drums)),
            "flat_sha256":hashlib.sha256((json.dumps(flat,sort_keys=True,allow_nan=False)+"\n").encode()).hexdigest()}

if __name__=="__main__":
    wav=sys.argv[1]
    expected=MIX_SHA
    if len(sys.argv)>2:
        manifest=json.loads(Path(sys.argv[2]).read_bytes())
        expected=manifest["outputs"][Path(wav).stem]
    print(json.dumps(capture(wav,expected),sort_keys=True,allow_nan=False))

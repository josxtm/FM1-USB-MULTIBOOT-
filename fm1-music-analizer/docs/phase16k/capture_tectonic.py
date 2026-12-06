"""Reproduce las emisiones tonales GROUPED stock. No usa referencias."""
import hashlib
import json
from pathlib import Path
import sys
import torch
from dettato import Dettato

wav, target = map(Path, sys.argv[1:])
sha = hashlib.sha256(wav.read_bytes()).hexdigest()
if sha != '61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8':
    raise ValueError('WAV distinto del corte 223')
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
def guard(event, args):
    if event=='socket.connect':
        raise RuntimeError('No se permiten conexiones')
sys.addaudithook(guard)
tr=Dettato.from_pretrained('cpu').transcribe(wav)
grouped=[{'pitch':int(p),'onset':float(a),'end':float(b)} for t in tr.tracks if not t.is_drum for a,b,p,*_ in t.notes]
with target.open('x') as out:
    print(json.dumps({'wav_sha256':sha,'grouped':grouped},allow_nan=False,sort_keys=True),file=out)

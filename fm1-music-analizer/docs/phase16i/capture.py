"""Captura pasiva: ejecutar con Dettato 2.0.1 y el observador fijado."""
import hashlib
import json
from pathlib import Path
import resource
import sys
import time

import torch
from dettato import Dettato
from dettato_observer import observe

wav, target = map(Path, sys.argv[1:])
assert hashlib.sha256(wav.read_bytes()).hexdigest() == '61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8'
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
def network_guard(event, args):
    if event == 'socket.connect':
        raise RuntimeError('No se permiten conexiones')
sys.addaudithook(network_guard)
start = time.monotonic()
model = Dettato.from_pretrained('cpu')
stock, trace = observe(model, wav)
trace['wav_sha256'] = hashlib.sha256(wav.read_bytes()).hexdigest()
trace['capture_resources'] = {'seconds':time.monotonic()-start,'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
with target.open('x') as out:
    json.dump(trace, out, sort_keys=True, allow_nan=False)
    out.write('\n')
trace['wav_sha256'] = hashlib.sha256(wav.read_bytes()).hexdigest()
print(trace['capture_resources'])

"""Paired CPU-only QA, synthetic fixture from CJOS-004. No implicit downloads."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fp32_variant import prepare, sha
from msi_probe import fixture, PIN
from pipeline import digest, run

WAV = 'ec2d5c4bf81b07c683e099a7de69b3422c0c667746d6f80462e450b605877143'


def operators(wav):
    import numpy as np
    import torch
    from dettato.audio import load
    from dettato.transcriber import core
    from dettato.transcriber.model import LaneGRU
    from dettato.transcriber.decode import decode
    from dettato.evidence.model import Attention
    from dettato.grouper import core as group
    from dettato.grouper.model import Block
    from dettato.drums.model import GRUBlock, SongAttention
    from dettato.drums.infer import DrumTranscriber
    from dettato.drums.features import features

    torch.manual_seed(505)
    audio = load(wav)
    x = torch.from_numpy(audio.at(16000)[:2048]).reshape(1,128,16)
    d = torch.from_numpy(features(audio.at(44100)).astype(np.float32)[:128,:16]).unsqueeze(0)
    drums = DrumTranscriber.__new__(DrumTranscriber)
    drums.device = torch.device('cpu')
    blocks = [LaneGRU(16, 8), Attention(16, 2), Block(16,2,32), GRUBlock(16), SongAttention(16)]
    params = {}
    for i, block in enumerate(blocks):
        block.eval()
        for name, value in block.state_dict().items():
            params[f'{i}.{name}'] = sha(value.numpy().tobytes())
    with torch.inference_mode():
        with core._autocast('cpu'):
            lane = blocks[0](x.transpose(1,2).unsqueeze(-1))
        evidence = blocks[1](x)
        with group._autocast('cpu'):
            grouped = blocks[2](x, torch.arange(128)[None].float(), torch.ones(1,128,dtype=torch.bool))
        with drums._autocast():
            drum = blocks[3](d)
            attn = blocks[4](drum)
    hashes = {}
    for name, tensor in zip(('lane','evidence','group','drum','attention'), (lane,evidence,grouped,drum,attn)):
        if tensor.dtype != torch.float32 or not torch.isfinite(tensor).all():
            raise ValueError(name)
        hashes[name] = sha(tensor.contiguous().numpy().tobytes())
    # Independent decoder control, not a prediction by these untrained layers.
    on, frame, off = np.zeros((3,100,88), np.float32)
    for a,b,key in [(4,14,30),(4,24,43),(30,40,30)]:
        on[a,key] = off[b,key] = 1
        frame[a:b,key] = 1
    notes = decode(on,frame,off,0.02)
    if len(notes) != 3:
        raise ValueError('decoder')
    return dict(parameters=sha(json.dumps(params,sort_keys=True).encode()), operators=hashes,
                synthetic_map_notes=notes)


def verify(model):
    if digest(model) != PIN:
        raise ValueError('manifest')
    for name, expected in json.loads(model.read_text()).items():
        if digest(model.parent/name) != expected:
            raise ValueError(name)


def worker(args):
    import resource
    if args.overlay:
        sys.path.insert(0, str(args.overlay))
    import dettato
    import torch
    if bool(args.overlay) != Path(dettato.__file__).resolve().is_relative_to(args.root.resolve()):
        raise RuntimeError('wrong provider')
    if torch.__version__ != '2.6.0+cpu':
        raise RuntimeError('requires CPU wheel from CJOS-004')
    wav = args.root/'fixture.wav'
    if digest(wav) != WAV:
        raise ValueError('fixture')
    t = time.perf_counter()
    if args.model:
        verify(args.model)
        out = args.root/('variant.zip' if args.overlay else 'stock.zip')
        run(wav, args.model, PIN, out, engine='dettato', device='cpu')
        with zipfile.ZipFile(out) as z:
            events = json.loads(z.read('events.json'))
            quarantine = json.loads(z.read('rejected-events.json'))
            if not events or any(r['confidence'] is not None for r in events):
                raise ValueError('empty or scored')
            rows = {name:sha(z.read(name)) for name in ('events.json','rejected-events.json','midi-provenance.json')}
            result = dict(accepted=len(events), quarantined=len(quarantine), hashes=rows,
                          identities_times=[[e.get(k) for k in ('track_id','role','instrument','gm_program',
                                              'pitch','onset','end','duration')] for e in events])
        verify(args.model)
    else:
        result = operators(wav)
    print(json.dumps(dict(result=result, seconds=time.perf_counter()-t,
                          peak_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))


def main(args):
    if args.model:
        verify(args.model)
    args.root.mkdir()
    fixture(args.root/'fixture.wav')
    with tempfile.TemporaryDirectory(dir=args.root) as tmp:
        audit = prepare(tmp)
        (args.root/'audit.json').write_text(json.dumps(audit, indent=2)+'\n')
        results = {}
        for profile in ('stock','variant'):
            cmd = [sys.executable,'-I','-B',str(Path(__file__).resolve()),str(args.root),'--worker']
            if profile == 'variant':
                cmd.extend(['--overlay', tmp])
            if args.model:
                cmd.extend(['--model',str(args.model)])
            env = dict(os.environ, HF_HUB_OFFLINE='1', CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='2',
                       OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='2')
            results[profile] = json.loads(subprocess.check_output(cmd, env=env, text=True))
    equal = results['stock']['result'] == results['variant']['result']
    report = dict(equal=equal, wav=WAV, manifest=PIN if args.model else None,
                  scope='full CPU' if args.model else 'seeded operators and artificial maps only', runs=results)
    (args.root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    if not equal:
        raise RuntimeError('paired results differ')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--model',type=Path)
    parser.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--overlay',type=Path,help=argparse.SUPPRESS)
    args = parser.parse_args()
    (worker if args.worker else main)(args)

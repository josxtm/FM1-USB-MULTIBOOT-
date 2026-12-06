"""One fixed UMX-HQ arm. Never place the private work directory under version control."""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

MIX = 'c49fae35ce6dfdb80deccbed353e0c3603e1344229efb9ecc190cb183bd585a2'
PCM = '4bd2bea475c031044225f958ff4170a257fc6c7735bd84d80930b0b639c80f2e'
TRACKS = {'bass': (6, 'Bass', 72, 28, 47), 'other': (8, 'Lead', 32, 48, 84)}
MIDI = '45c042d5ff3b51f728b369c93107041260a41749569349b10eada9a96a1b72f8'
BASELINE = '6bfabda963dde04c7c251566e0ae03fdc0c86d3c10abb22fde57500d02d5254a'
CHECKPOINTS = {
 'bass': ('bass-8d85a5bd.pth','8cc37d31903fe48306468ee968f4b1b6'),
 'drums': ('drums-9619578f.pth','cebf76e196e73e85d247f462c31e36fc'),
 'other': ('other-b52fbbf7.pth','8637606623ed7c74986789c3b1f94bc6'),
 'vocals': ('vocals-b62c91ce.pth','d918985fad0fedf6d9ce89e279aa7218'),
}
def digest(path, kind='sha256'):
    with Path(path).open('rb') as fp:
        return hashlib.file_digest(fp, kind).hexdigest()

def dump(data):
    return json.dumps(data, sort_keys=True, allow_nan=False) + '\n'

def write(path, data):
    with Path(path).open('x') as f:
        f.write(dump(data))

def no_network(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo'):
        raise RuntimeError('No network during inference')

def setup_torch():
    import torch
    if torch.__version__ != '2.7.1+cpu':
        raise ValueError('CPU PyTorch version mismatch')
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    sys.addaudithook(no_network)
    return torch

def separate(mix, models, out):
    import numpy as np
    from scipy.io import wavfile
    import importlib.metadata as md
    import openunmix
    if md.version('openunmix') != '1.3.0':
        raise ValueError('Open-Unmix version mismatch')
    if digest(mix) != MIX:
        raise ValueError('Expected the exact 306/307 mixture WAV')
    fs, pcm = wavfile.read(mix)
    if fs != 44100 or pcm.shape != (1344000, 2) or pcm.dtype != np.int16:
        raise ValueError('Unexpected mix geometry')
    if hashlib.sha256(pcm.astype('<i2', copy=False).tobytes()).hexdigest() != PCM:
        raise ValueError('Unexpected mix PCM')
    checkpoints = {name: models / spec[0] for name, spec in CHECKPOINTS.items()}
    for name,p in checkpoints.items():
        if digest(p, 'md5') != CHECKPOINTS[name][1]:
            raise ValueError(f'Checkpoint checksum mismatch: {name}')
    torch = setup_torch()
    model = openunmix.umxhq(targets=['vocals','drums','bass','other'], pretrained=False,
                            device='cpu', niter=1, residual=False, wiener_win_len=300,
                            filterbank='torch').eval()
    for name, p in checkpoints.items():
        state = torch.load(p, map_location='cpu', weights_only=True)
        # Legacy checkpoints include signal-transform buffers rebuilt by v1.3.0.
        # Verify them before removing exactly these three keys, then load strictly.
        if int(state.pop('sample_rate')) != 44100:
            raise ValueError('Checkpoint sample rate mismatch')
        for key in ('stft.window', 'transform.0.window'):
            window = state.pop(key)
            if window.shape != (4096,) or not torch.allclose(window, torch.hann_window(4096)):
                raise ValueError('Checkpoint transform mismatch')
        model.target_models[name].load_state_dict(state, strict=True)
    t = time.monotonic()
    with torch.inference_mode():
        negative = model(torch.zeros((1,2,8192)))
        if not torch.isfinite(negative).all() or float(negative.abs().max()) > 1e-8:
            raise ValueError('Silence control failed')
        y = model.to_dict(model(torch.tensor(pcm.T.copy(),dtype=torch.float32)[None]/32768))
    out.mkdir(exist_ok=True)
    results = {}
    for arm in TRACKS:
        stem = y[arm][0].numpy().T
        if stem.shape != pcm.shape or not np.isfinite(stem).all():
            raise ValueError('Unexpected estimate geometry or non-finite content')
        sf = out/f'{arm}.wav'
        if sf.exists():
            raise FileExistsError(sf)
        wavfile.write(sf, fs, stem.astype(np.float32))
        results[arm] = digest(sf)
    write(out/'separation.json', {'inputs':{'wav':MIX,'pcm':PCM},
         'checkpoints':{k:digest(v) for k,v in checkpoints.items()}, 'outputs':results,
         'silence_pass':True, 'seconds_separation_and_silence':time.monotonic()-t})

def transcribe(wav, expected, target):
    import dettato
    if digest(wav) != expected or dettato.__version__ != '2.0.1':
        raise ValueError('Input or Dettato differs from pinned arm')
    setup_torch()
    res = dettato.Dettato.from_pretrained('cpu').transcribe(wav)
    grouped, kit = [], []
    for track in res.tracks:
        a = kit if track.is_drum else grouped
        a.extend({'pitch':int(p),'onset':float(s),'end':float(e)} for s,e,p,*_ in track.notes)
    write(target,{'wav_sha256':expected,'dettato':'2.0.1','stage':'GROUPED','grouped':grouped,'drums_route':kit})

def scores(reference, notes, full):
    # Same deterministic matching order and tolerances as the cut 307 evaluator.
    choices = []
    for p,s,e in reference:
        edges = [i for i,(q,u,v) in enumerate(notes) if p==q and abs(u-s)<=.05+1e-12
            and (not full or abs(v-e)<=max(.05,.2*(e-s))+1e-12)]
        choices.append(sorted(edges,key=lambda i:(abs(notes[i][1]-s),abs(notes[i][2]-e),i)))
    found = {}
    def place(i, seen):
        for j in choices[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in found or place(found[j],seen):
                found[j]=i
                return True
        return False
    for i in range(len(reference)):
        place(i,set())
    return set(found.values()),sum(len(e)>1 for e in choices)

def read_reference(midi, arm):
    import mido
    index,name,count,low,high = TRACKS[arm]
    mid = mido.MidiFile(midi)
    tempo = [(m.time,m.tempo) for tr in mid.tracks for m in tr if m.type=='set_tempo']
    track = mid.tracks[index]
    if mid.ticks_per_beat != 96 or tempo != [(0,476190)] or track.name != name:
        raise ValueError('Reference geometry mismatch')
    active, notes, tick = {}, [], 0
    seconds = lambda t: t*476190e-6/96
    for m in track:
        tick+=m.time
        if m.type not in ('note_on','note_off'):
            continue
        key = (m.channel,m.note)
        if m.type=='note_on' and m.velocity:
            if key in active:
                raise ValueError('Reference unison not identifiable')
            active[key]=tick
        else:
            notes.append((m.note,seconds(active.pop(key)),seconds(tick)))
    if active or len(notes)!=count or not all(low<=p<=high for p,_,_ in notes):
        raise ValueError('Unexpected reference events')
    return sorted(notes,key=lambda x:(x[1],x[0],x[2]))

def load_json(p):
    return json.loads(Path(p).read_bytes())

def evaluate(calc, midi):
    names=('separation.json','mix.json','bass.json','other.json','bass.wav','other.wav')
    seals=load_json(calc/'seals.json')
    if set(seals)!=set(names) or any(digest(calc/f)!=seals[f] for f in names):
        raise ValueError('Inference was not sealed, or changed')
    if digest(midi)!=MIDI:
        raise ValueError('MIDI reference SHA mismatch')
    sep=load_json(calc/'separation.json')
    if digest(calc/'mix.json')!=BASELINE or load_json(calc/'mix.json')['wav_sha256']!=MIX:
        raise ValueError('Exact stock emissions of 306 not reproduced')
    out={'confidence':None,'selection':'BLOCKED_FOR_SELECTION','roles':{},
         'seals':seals,'mix_sha256':MIX,'midi_sha256':MIDI,'separator':sep,
         'environment':'Linux x86_64 CPU; MSI Windows/CUDA not tested'}
    for arm,(_,_,n,lo,hi) in TRACKS.items():
        ref=read_reference(midi,arm)
        record=load_json(calc/f'{arm}.json')
        if record['wav_sha256']!=seals[f'{arm}.wav'] or record['wav_sha256']!=sep['outputs'][arm]:
            raise ValueError('Estimate lineage lost')
        def pool(p):
            valid=[(r['pitch'],r['onset'],r['end']) for r in p['grouped']
                if type(r['pitch']) is int and 0<=r['pitch']<=127
                and math.isfinite(r['onset']) and math.isfinite(r['end'])
                and 0<=r['onset']<r['end']<=1344000/44100]
            return [x for x in valid if lo<=x[0]<=hi],{
                'tonal':len(p['grouped']),'kit':len(p['drums_route']),
                'outside_support':len(p['grouped'])-len(valid),'outside_band':sum(not lo<=p<=hi for p,_,_ in valid)}
        stock,sa=pool(load_json(calc/'mix.json')); cand,ca=pool(record)
        dst=out['roles'][arm]={'reference':n,'stock_census':sa,'estimate_census':ca}
        for label,full in [('attack',False),('complete_command',True)]:
            a,ma=scores(ref,stock,full); b,mb=scores(ref,cand,full)
            dst[label]={'stock':len(a),'estimate':len(b),'gained':len(b-a),'lost':len(a-b),
                'unmatched_stock':len(stock)-len(a),'unmatched_estimate':len(cand)-len(b),
                'multi_candidate_rows_stock':ma,'multi_candidate_rows_estimate':mb}
        expected=(72,72) if arm=='bass' else (32,21)
        if (dst['attack']['stock'],dst['complete_command']['stock'])!=expected:
            raise ValueError('306 baseline does not reproduce')
    bass=out['roles']['bass']; lead=out['roles']['other']
    out['gate']= 'MET_DIAGNOSTIC_ONLY' if (
        lead['complete_command']['gained']>=10 and not lead['complete_command']['lost']
        and not lead['attack']['lost'] and not bass['complete_command']['lost']
        and not bass['attack']['lost']) else 'FAIL_MUSICAL_GATE'
    return out

if __name__=='__main__':
    args=sys.argv[1:]
    mode=args.pop(0)
    if mode=='separate':
        separate(*map(Path,args))
    elif mode=='transcribe':
        transcribe(*args)
    elif mode=='seal':
        calc=Path(args[0])
        write(calc/'seals.json',{f:digest(calc/f) for f in
            ('separation.json','mix.json','bass.json','other.json','bass.wav','other.wav')})
    elif mode=='evaluate':
        print(dump(evaluate(*map(Path,args))),end='')
    else:
        raise ValueError('Unknown phase')

"""WAV -> Basic Pitch ONNX -> original events + experimental consensus -> ZIP.

Usage: python pipeline.py input.wav --model model.onnx --sha256 HASH --out result.zip
The output ZIP is published only after all stages succeed; never overwrites.
"""
import argparse, csv, hashlib, io, json, os, tempfile, time, wave, zipfile
from pathlib import Path
from adapters import BasicPitchONNX, Dettato
from hybrid import consensus, evaluate, load_json


def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def check_wav(path):
    with wave.open(str(path),'rb') as w:
        if w.getnchannels() not in (1,2) or w.getsampwidth() not in (1,2,3,4) or w.getframerate() <= 0 or w.getnframes() == 0:
            raise ValueError('unsupported or empty PCM WAV')
        expected = w.getnframes()*w.getnchannels()*w.getsampwidth()
        if len(w.readframes(w.getnframes())) != expected:
            raise ValueError('truncated WAV')
        return {'channels':w.getnchannels(),'sample_rate':w.getframerate(),'frames':w.getnframes()}

def run(wav, model, expected_sha, output, reference=None, engine="basic-pitch"):
    import pretty_midi
    wav,model,output=map(Path,(wav,model,output))
    if output.exists(): raise FileExistsError(output)
    metadata=check_wav(wav)
    sha=digest(model)
    if sha.lower()!=expected_sha.lower(): raise ValueError('model or manifest SHA-256 mismatch')
    started=time.perf_counter()
    if engine == 'basic-pitch':
        events=BasicPitchONNX(model,sha).transcribe(wav)
    elif engine == 'dettato':
        # The manifest is trusted only after its own hash is verified above.
        expected=json.loads(model.read_text())
        stages=('dettato','dettato-evidence','dettato-grouper','dettato-drums')
        needed={f'{stage}/{name}' for stage in stages for name in ('config.json','model.safetensors')}
        if set(expected) != needed: raise ValueError('incomplete Dettato manifest')
        for name in sorted(needed):
            if digest(model.parent/name) != expected[name]: raise ValueError('Dettato weights hash mismatch: '+name)
        os.environ['DETTATO_WEIGHTS']=str(model.parent.resolve())
        from dettato import Dettato as DettatoModel
        events=Dettato(DettatoModel.from_pretrained('cpu'),sha).transcribe(wav)
    else:
        raise ValueError('unknown engine')
    elapsed=time.perf_counter()-started
    proposal=consensus(events)
    rows=[e.export() for e in events]
    csv_io=io.StringIO(newline='')
    columns=['pitch','onset','end','note_off','audible_end','velocity','instrument','family','role','engine','model_family','model_id','model_revision','raw_score']
    writer=csv.DictWriter(csv_io,fieldnames=columns,extrasaction='ignore'); writer.writeheader(); writer.writerows(rows)
    midi=pretty_midi.PrettyMIDI()
    tracks={}
    for e in events:
        key=(e.track_id,e.role == 'percussion',e.instrument)
        if key not in tracks:
            tracks[key]=pretty_midi.Instrument(program=0,is_drum=key[1],name=e.instrument or 'unknown instrument')
        tracks[key].notes.append(pretty_midi.Note(velocity=e.velocity if e.velocity is not None else 100,pitch=e.pitch,start=e.onset,end=e.end))
    midi.instruments.extend(tracks.values())
    midi_io=io.BytesIO(); midi.write(midi_io)
    report={'wav_sha256':digest(wav),'wav':metadata,'model_sha256':sha,'engine':engine,'events':len(rows),'inference_seconds':elapsed,'consensus':'experimental; original output preserved','midi_note_ends':'detected end, not verified MIDI Note Off','midi_velocity':'100 where unknown, playback placeholder','audio_preprocessing':'native engine loader and resampling'}
    if reference is not None:
        refs=load_json(reference)
        report['reference_sha256']=digest(reference)
        report['metrics']={'onset':evaluate(refs,[e for e in events if e.role != 'percussion']),'complete_detected_end':evaluate(refs,[e for e in events if e.role != 'percussion'],offset_mode='mirex')}
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-',suffix='.tmp',delete=False) as f:
            temp=Path(f.name)
            with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
                z.writestr('events.json',json.dumps(rows,indent=2,allow_nan=False))
                z.writestr('events.csv',csv_io.getvalue())
                z.writestr('events.mid',midi_io.getvalue())
                z.writestr('consensus.json',json.dumps(proposal,indent=2,allow_nan=False))
                z.writestr('report.json',json.dumps(report,indent=2,allow_nan=False))
            f.flush(); os.fsync(f.fileno())
        os.link(temp,output)  # exclusive and atomic; unsupported filesystems fail closed
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav'); p.add_argument('--engine',choices=('basic-pitch','dettato'),default='basic-pitch'); p.add_argument('--model',required=True); p.add_argument('--sha256',required=True); p.add_argument('--out',required=True); p.add_argument('--reference')
    a=p.parse_args(); print(json.dumps(run(a.wav,a.model,a.sha256,a.out,a.reference,a.engine),indent=2))
if __name__=='__main__': main()

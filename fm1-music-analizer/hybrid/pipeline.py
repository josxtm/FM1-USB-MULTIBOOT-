"""WAV -> Basic Pitch ONNX -> original events + experimental consensus -> ZIP.

Usage: python pipeline.py input.wav --model model.onnx --sha256 HASH --out result.zip
The output ZIP is published only after all stages succeed; never overwrites.
"""
import argparse, csv, hashlib, io, json, math, os, struct, tempfile, time, wave, zipfile
from pathlib import Path
from adapters import BasicPitchONNX, Dettato
from hybrid import Event, consensus, evaluate, load_json
from midi_export import export_midi


def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def inspect_riff(path):
    """Validate ordinary single-data RIFF/WAVE boundaries before decoding."""
    with open(path,'rb') as f:
        header=f.read(12);size=os.fstat(f.fileno()).st_size
        if len(header)!=12 or header[:4]!=b'RIFF' or header[8:]!=b'WAVE':raise ValueError('unsupported RIFF/WAVE container')
        limit=8+struct.unpack('<I',header[4:8])[0]
        if limit<12 or limit>size:raise ValueError('truncated RIFF container')
        fmt=None;data_size=None
        while f.tell()<limit:
            if limit-f.tell()<8:raise ValueError('incomplete RIFF chunk header')
            chunk=f.read(8);name=chunk[:4];length=struct.unpack('<I',chunk[4:])[0];start=f.tell();end=start+length;next_chunk=end+(length&1)
            if next_chunk>limit:raise ValueError('chunk or padding exceeds RIFF container')
            if name==b'fmt ':
                if fmt is not None or length<16:raise ValueError('duplicate or invalid fmt chunk')
                fmt=f.read(min(length,40))
            elif name==b'data':
                if data_size is not None:raise ValueError('duplicate data chunk')
                data_size=length
            f.seek(next_chunk)
        if fmt is None or data_size is None:raise ValueError('missing fmt or data chunk')
        tag,channels,rate,byte_rate,align,bits=struct.unpack('<HHIIHH',fmt[:16])
        if tag==0xfffe:
            if len(fmt)<40 or struct.unpack('<H',fmt[16:18])[0]<22:raise ValueError('invalid extensible fmt')
            valid_bits=struct.unpack('<H',fmt[18:20])[0]
            if valid_bits==0 or valid_bits>bits:raise ValueError('invalid valid-bit count')
            subtype=fmt[24:40]
            suffix=bytes.fromhex('00001000800000aa00389b71')
            if subtype[4:]!=suffix:raise ValueError('unsupported extensible subtype')
            tag=struct.unpack('<I',subtype[:4])[0]
        if channels not in (1,2) or rate<=0 or (tag==1 and bits not in (8,16,24,32)) or (tag==3 and bits not in (32,64)) or tag not in (1,3):raise ValueError('unsupported WAV format')
        expected_align=channels*(bits//8)
        if align!=expected_align or byte_rate!=rate*align or data_size==0 or data_size%align:raise ValueError('inconsistent WAV frame sizes')
        return {'channels':channels,'sample_rate':rate,'frames':data_size//align,'format_tag':tag}

def check_wav(path):
    declared=inspect_riff(path)
    try:
        with wave.open(str(path),'rb') as w:
            if w.getnchannels() not in (1,2) or w.getsampwidth() not in (1,2,3,4) or w.getframerate() <= 0 or w.getnframes() == 0:
                raise ValueError('unsupported or empty PCM WAV')
            remaining = w.getnframes()
            frame_bytes = w.getnchannels()*w.getsampwidth()
            while remaining:
                count = min(65536, remaining)
                if len(w.readframes(count)) != count * frame_bytes:
                    raise ValueError('truncated WAV')
                remaining -= count
            result={'channels':w.getnchannels(),'sample_rate':w.getframerate(),'frames':w.getnframes()}
            if any(result[k]!=declared[k] for k in result):raise ValueError('decoded WAV differs from RIFF declarations')
            return result
    except wave.Error as exc:
        # Float WAV is used by Dot's native renderer; do not normalize or clip it.
        import soundfile as sf
        import numpy as np
        with open(path,'rb') as raw:
            riff=raw.read(12)
            if len(riff)!=12 or riff[:4]!=b'RIFF' or riff[8:]!=b'WAVE':raise exc
            if struct.unpack('<I',riff[4:8])[0]+8>os.fstat(raw.fileno()).st_size:
                raise ValueError('truncated WAV container')
        try:
            with sf.SoundFile(str(path)) as f:
                if f.format not in ('WAV','WAVEX') or f.subtype not in ('FLOAT','DOUBLE') or f.channels not in (1,2) or f.samplerate<=0 or f.frames<=0:
                    raise exc
                metadata={'channels':f.channels,'sample_rate':f.samplerate,'frames':f.frames}
                if any(metadata[k]!=declared[k] for k in metadata):raise ValueError('decoded WAV differs from RIFF declarations')
                remaining=f.frames
                while remaining:
                    count=min(65536,remaining);block=f.read(count,dtype='float64',always_2d=True)
                    if len(block)!=count or not np.isfinite(block).all():raise ValueError('truncated or nonfinite float WAV')
                    remaining-=count
                return metadata
        except (RuntimeError, OSError):
            raise exc

def filter_audio_support(raw_events, frames, sample_rate):
    """Keep raw invalid observations for diagnosis; never repair or clip them."""
    if frames <= 0 or sample_rate <= 0: raise ValueError('invalid audio support')
    duration=frames/sample_rate; accepted=[]; rejected=[]
    def safe(value):
        if isinstance(value,float) and not math.isfinite(value): return repr(value)
        if isinstance(value,dict): return {k:safe(v) for k,v in value.items()}
        if isinstance(value,(tuple,list)): return [safe(v) for v in value]
        return value
    for index, value in enumerate(raw_events):
        row=value.export() if isinstance(value,Event) else dict(value)
        row.pop('duration',None)
        try:
            start,end=row['onset'],row['end']
            if not all(isinstance(t,(int,float)) and not isinstance(t,bool) and math.isfinite(t) for t in (start,end)):
                raise ValueError('nonfinite or missing onset/end')
            if start<0 or start>=duration: raise ValueError('onset outside audio support')
            if end<=start: raise ValueError('nonpositive duration')
            if end>duration: raise ValueError('detected end outside audio support')
            for name in ('note_off','audible_end'):
                t=row.get(name)
                if t is not None and (not isinstance(t,(int,float)) or not math.isfinite(t) or t<=start or t>duration):
                    raise ValueError(name+' outside audio support or invalid')
            accepted.append(Event(**row))
        except (ValueError,TypeError,KeyError) as exc:
            rejected.append({'event_index':index,'reason':str(exc),'raw':safe(row),'raw_end':safe(row.get('end')),'status':'abstained_out_of_support_or_invalid'})
    return accepted,rejected

def run(wav, model, expected_sha, output, reference=None, engine="basic-pitch", device="cpu"):
    import pretty_midi
    wav,model,output=map(Path,(wav,model,output))
    if output.exists(): raise FileExistsError(output)
    metadata=check_wav(wav)
    wav_sha=digest(wav)
    sha=digest(model)
    if sha.lower()!=expected_sha.lower(): raise ValueError('model or manifest SHA-256 mismatch')
    started=time.perf_counter()
    preprocessing=None
    if engine == 'basic-pitch' and device != 'cpu': raise ValueError('Basic Pitch CUDA no está validado')
    from cuda_device import configure
    device_info=configure(device)
    if engine == 'basic-pitch':
        adapter=BasicPitchONNX(model,sha);events=adapter.transcribe_raw(wav);preprocessing=getattr(adapter,'preprocessing',None)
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
        events=Dettato(DettatoModel.from_pretrained(device_info['device']),sha).transcribe_raw(wav)
    else:
        raise ValueError('unknown engine')
    elapsed=time.perf_counter()-started
    if digest(wav)!=wav_sha:raise ValueError('WAV changed during inference')
    events,rejected=filter_audio_support(events,metadata['frames'],metadata['sample_rate'])
    proposal=consensus(events)
    rows=[e.export() for e in events]
    csv_io=io.StringIO(newline='')
    columns=['pitch','onset','end','note_off','audible_end','velocity','instrument','family','role','engine','model_family','model_id','model_revision','raw_score','gm_program','program_source','velocity_source']
    writer=csv.DictWriter(csv_io,fieldnames=columns,extrasaction='ignore'); writer.writeheader(); writer.writerows(rows)
    midi_bytes, midi_provenance=export_midi(events,metadata['frames']/metadata['sample_rate'])
    report={'wav_sha256':wav_sha,'wav':metadata,'model_sha256':sha,'engine':engine,'events':len(rows),'rejected_temporal_events':len(rejected),'audio_support_gate':'RAW-END-OUTSIDE-AUDIO-72/v1','inference_seconds':elapsed,'consensus':'experimental; only in-support output eligible','midi_note_ends':'note_off when known, otherwise detected end playback fallback; quantized within audio','midi_velocity':'100 where unknown, playback placeholder','audio_preprocessing':preprocessing if preprocessing is not None else 'native engine loader; exact model input not captured'}
    report['execution_device']=device_info
    report['midi_exported']=sum(x['midi_status']=='exported' for x in midi_provenance)
    report['midi_abstained']=sum(x['midi_status']=='abstained' for x in midi_provenance)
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
                z.writestr('rejected-events.json',json.dumps(rejected,indent=2,allow_nan=False))
                z.writestr('events.csv',csv_io.getvalue())
                z.writestr('events.mid',midi_bytes)
                z.writestr('midi-provenance.json',json.dumps(midi_provenance,indent=2,allow_nan=False))
                z.writestr('consensus.json',json.dumps(proposal,indent=2,allow_nan=False))
                z.writestr('report.json',json.dumps(report,indent=2,allow_nan=False))
            f.flush(); os.fsync(f.fileno())
        os.link(temp,output)  # exclusive and atomic; unsupported filesystems fail closed
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav'); p.add_argument('--device',choices=('cpu','cuda'),default='cpu'); p.add_argument('--engine',choices=('basic-pitch','dettato'),default='basic-pitch'); p.add_argument('--model',required=True); p.add_argument('--sha256',required=True); p.add_argument('--out',required=True); p.add_argument('--reference')
    a=p.parse_args(); print(json.dumps(run(a.wav,a.model,a.sha256,a.out,a.reference,a.engine,a.device),indent=2))
if __name__=='__main__': main()

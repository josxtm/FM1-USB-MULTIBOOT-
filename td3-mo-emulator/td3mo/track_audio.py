"""Offline rendering of experimental track traces using the existing DSP adapters."""
import hashlib
import io
import json
import math
import struct
import wave
from pathlib import Path
from . import native, reference
from .virtual import midi_trace


def digest(data):
    return hashlib.sha256(data).hexdigest()


def render_trace(trace, sample_rate, backend, controls=None, executable=None):
    if backend not in ('reference','native') or (backend=='native') != (executable is not None):
        raise ValueError('explicit backend and executable must agree')
    if type(sample_rate) is not int or not 8000 <= sample_rate <= 192000:
        raise ValueError('invalid sample rate')
    if trace.get('schema') != 'td3mo.track.trace.experimental.v1' or trace.get('hardware_access') is not False:
        raise ValueError('unsupported trace scope')
    if type(trace.get('sample_rate')) is not int or trace['sample_rate'] != sample_rate:
        raise ValueError('trace sample rate mismatch')
    rows=trace['segments']; total=0
    if not isinstance(rows,list) or not 1<=len(rows)<=8192:
        raise ValueError('invalid segment count')
    for row in rows:
        if set(row)!={'sample','samples','note','gate','accent','slide','trigger'}:
            raise ValueError('invalid segment fields')
        t,n,length=(row[k] for k in ('sample','note','samples'))
        flags=[row[k] for k in ('gate','accent','slide','trigger')]
        if any(type(x) is not int for x in (t,n,length)) or t!=total or not 0<=n<=127 or length<1:
            raise ValueError('invalid segment geometry')
        if any(type(x) is not bool for x in flags) or (not flags[0] and any(flags[1:])) or (flags[2] and flags[3]):
            raise ValueError('invalid segment flags')
        total+=length
    if total>sample_rate*120 or trace['midi']!=midi_trace(rows):
        raise ValueError('duration or MIDI trace mismatch')
    controls={} if controls is None else controls
    if not isinstance(controls,dict): raise ValueError('invalid controls')
    clips=0
    if backend=='reference':
        if set(controls)-{'cutoff','resonance','sub','square'} or ('square' in controls and type(controls['square']) is not bool):
            raise ValueError('invalid reference controls')
        for k,v in controls.items():
            if k!='square' and (type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1):
                raise ValueError('invalid reference control')
        pcm=reference.render(rows,sample_rate,**controls)
        identity=dict(kind='reference_approximation',calibrated=False,controls=dict(cutoff=.5,resonance=.4,sub=0.,square=False)|controls)
    else:
        native.request_text(rows,sample_rate,controls)
        exe=Path(executable).resolve(strict=True)
        pin=digest(exe.read_bytes())
        f32=native.render_native(exe,rows,sample_rate,controls)
        if digest(exe.read_bytes())!=pin: raise ValueError('native executable changed')
        values=bytearray(); peak=0.
        for (x,) in struct.iter_unpack('<f',f32):
            if not math.isfinite(x): raise ValueError('nonfinite native sample')
            peak=max(peak,abs(x)); clips+=abs(x)>1
            values.extend(struct.pack('<h',round(max(-1.,min(1.,x))*32767)))
        pcm=bytes(values)
        identity=dict(kind='external_native_unverified',calibrated=False,executable_sha256=pin,f32le_sha256=digest(f32),peak_f32=peak,controls=native.CONTROL_DEFAULTS|controls)
    if len(pcm)!=2*total: raise ValueError('audio duration mismatch')
    buf=io.BytesIO()
    with wave.open(buf,'wb') as w:
        w.setparams((1,2,sample_rate,0,'NONE','not compressed')); w.writeframes(pcm)
    wav=buf.getvalue()
    raw=json.dumps(trace,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
    report=dict(schema='td3mo.track.audio.experimental.v1',hardware_access=False,backend=identity,sample_rate=sample_rate,samples=total,
                trace_sha256=digest(raw),wav_sha256=digest(wav),clipped_samples=clips,peak_pcm16=max(abs(x[0]) for x in struct.iter_unpack('<h',pcm)),
                limits=['experimental track','uncalibrated audio','not FM1 v1 receipt'])
    return wav,report

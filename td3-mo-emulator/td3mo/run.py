"""One offline diagnostic session: synchronized audio and virtual port traces."""
import argparse
import array
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from . import native, reference
from .commander_adapter import normalize
from .vendor.commander_protocol import pattern_from_message, unhex
from .virtual import HEADER
from .sync import clock_trace, control_trace, midi_clock
from .virtual import midi_trace, schedule


def digest(data):
    return hashlib.sha256(data).hexdigest()


def execute(request, output, backend='reference', executable=None):
    request, output = Path(request), Path(output)
    if output.exists() or output.is_symlink():
        raise FileExistsError('output directory already exists')
    if backend not in ('reference', 'native') or (backend == 'native') != (executable is not None):
        raise ValueError('explicit backend and native executable must agree')
    raw = request.read_bytes()
    req = json.loads(raw)
    if not isinstance(req, dict) or set(req) - {'steps','pattern_message_hex','sample_rate','bpm','triplet','bars','gate_ratio','controls','channel','accent_velocity','sync_ppq'}:
        raise ValueError('invalid request fields')
    sr, bpm = req.get('sample_rate', 48000), req.get('bpm', 120)
    if ('steps' in req) == ('pattern_message_hex' in req):
        raise ValueError('supply exactly one pattern source')
    if 'pattern_message_hex' in req:
        msg = bytes(unhex(req['pattern_message_hex']))
        if len(msg) != 123 or not msg.startswith(HEADER) or msg[-1] != 247 or any(x >= 128 for x in msg[7:-1]):
            raise ValueError('invalid pattern message')
        group, slot, payload = pattern_from_message(msg)
        if not (0 <= group <= 3 and 0 <= slot <= 15) or 'triplet' in req:
            raise ValueError('invalid address or conflicting triplet setting')
        pattern = normalize(payload)
        steps, triplet = pattern['steps'], pattern['triplet']
        source = dict(kind='sysex_pattern_message',group=group,slot=slot,message_sha256=digest(msg))
    else:
        steps, triplet = req['steps'], req.get('triplet', False)
        source = dict(kind='normalized_steps')
    if type(triplet) is not bool:
        raise ValueError('triplet must be boolean')
    if not isinstance(steps, list) or any(not isinstance(s, dict) or set(s) - {'time','note','accent','slide'} or any(type(s[k]) is not bool for k in ('accent','slide') if k in s) for s in steps):
        raise ValueError('invalid normalized steps')
    controls = req.get('controls', {})
    if not isinstance(controls, dict):
        raise ValueError('controls must be an object')
    if backend == 'reference' and (set(controls)-{'cutoff','resonance','sub','square'} or ('square' in controls and type(controls['square']) is not bool)):
        raise ValueError('invalid reference controls')
    seg = schedule(steps, bpm, sr, triplet, req.get('bars', 1), req.get('gate_ratio', .55))
    count = sum(s['samples'] for s in seg)
    if count > sr * 120:
        raise ValueError('duration exceeds 120 seconds')
    ppq = req.get('sync_ppq', 24)
    midi = midi_trace(seg, req.get('channel', 0), req.get('accent_velocity', 110))
    trace = dict(schema='td3mo.trace.v1', sample_rate=sr, samples=count,
                 segments=seg, midi_notes=midi, midi_transport=midi_clock(count, sr, bpm),
                 sync_ppq=ppq, sync_pulse_samples=clock_trace(count, sr, bpm, ppq),
                 logical_controls=control_trace(seg), electrical_levels_verified=False)
    if backend == 'reference':
        pcm = reference.render(seg, sr, **controls)
        identity = dict(kind='reference_approximation', calibrated=False)
        clipped = 0
    else:
        exe = Path(executable).resolve(strict=True)
        before = digest(exe.read_bytes())
        f32 = native.render_native(exe, seg, sr, controls)
        if digest(exe.read_bytes()) != before:
            raise ValueError('native executable changed during render')
        pcm_array = array.array('h')
        clipped = 0
        peak_f32 = 0.0
        for (x,) in struct.iter_unpack('<f', f32):
            peak_f32 = max(peak_f32, abs(x))
            clipped += abs(x) > 1
            pcm_array.append(round(max(-1., min(1., x))*32767))
        if sys.byteorder != 'little': pcm_array.byteswap()
        pcm = pcm_array.tobytes()
        identity = dict(kind='external_native_unverified', executable_sha256=before,
                        calibrated=False, controls=native.CONTROL_DEFAULTS | controls,
                        f32le_sha256=digest(f32), peak_f32=peak_f32)
    if len(pcm) != 2 * count:
        raise ValueError('audio duration mismatch')
    peak = max((abs(x[0]) for x in struct.iter_unpack('<h', pcm)), default=0)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.td3mo-', dir=output.parent) as temp:
        stage = Path(temp)/'result'
        stage.mkdir()
        with wave.open(str(stage/'audio.wav'), 'wb') as w:
            w.setparams((1,2,sr,0,'NONE','not compressed')); w.writeframes(pcm)
        (stage/'trace.json').write_text(json.dumps(trace, indent=2, allow_nan=False)+'\n')
        report = dict(schema='td3mo.session.v1', hardware_access=False, backend=identity,
                      request_sha256=digest(raw), pattern_source=source, sample_rate=sr, samples=count,
                      duration_seconds=count/sr, peak_pcm16=peak, clipped_samples=clipped,
                      artifacts={n:digest((stage/n).read_bytes()) for n in ('audio.wav','trace.json')},
                      limits=['no physical calibration','provisional gate and triplet timing','CV target in octaves, not volts','not USB device emulation'])
        (stage/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
        if output.exists() or output.is_symlink():
            raise FileExistsError('output appeared during render')
        stage.rename(output)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('request'); p.add_argument('output')
    p.add_argument('--backend', choices=['reference','native'], required=True)
    p.add_argument('--executable')
    args = p.parse_args()
    try:
        print(json.dumps(execute(args.request,args.output,args.backend,args.executable),allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        p.exit(2, f'error: {exc}\n')

if __name__ == '__main__': main()

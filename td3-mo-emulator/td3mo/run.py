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
from .session_json import decode
from .commander_adapter import normalize
from .vendor.commander_protocol import pattern_from_message, unhex
from .virtual import HEADER
from .sync import clock_trace, control_trace, midi_clock
from .virtual import midi_trace, schedule


def digest(data):
    return hashlib.sha256(data).hexdigest()


def native_pcm(raw, prevent_clipping):
    # render_native guarantees finite float32 on a little-endian host.
    samples = memoryview(raw).cast('f')
    peak = max(map(abs, samples))
    clipped = 0
    export = None
    scale = 32767.
    if peak > 1:
        excess = sum(abs(x) > 1 for x in samples)
        if prevent_clipping:
            gain = .98 / peak
            export = dict(gain=gain, over_full_scale=excess)
            scale *= gain
        else:
            clipped = excess
    if clipped:
        values = (32767 if x > 1 else -32767 if x < -1 else round(x*scale) for x in samples)
    else:
        values = (round(x*scale) for x in samples)
    return array.array('h', values).tobytes(), peak, clipped, export


def execute(request, output, backend='reference', executable=None, *, prevent_clipping=False):
    request, output = Path(request), Path(output)
    if output.exists() or output.is_symlink():
        raise FileExistsError('output directory already exists')
    if backend not in ('reference', 'native') or (backend == 'native') != (executable is not None):
        raise ValueError('explicit backend and native executable must agree')
    if prevent_clipping and backend != 'native':
        raise ValueError('clipping protection requires native audio')
    export = None
    with request.open('rb') as f:
        raw = f.read(65537)
    if len(raw) > 65536:
        raise ValueError('request exceeds interop limit')
    req = decode(raw)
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
        pcm, peak_f32, clipped, export = native_pcm(f32, prevent_clipping)
        identity = dict(kind='external_native_unverified', executable_sha256=before,
                        calibrated=False, controls=native.CONTROL_DEFAULTS | controls,
                        f32le_sha256=digest(f32), peak_f32=peak_f32)
    if len(pcm) != 2 * count:
        raise ValueError('audio duration mismatch')
    if backend == 'native':
        peak = max(map(abs, memoryview(pcm).cast('h')))
    else:
        peak = max(abs(x[0]) for x in struct.iter_unpack('<h', pcm))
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
        if export is not None:
            report['pcm_export'] = export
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
    p.add_argument('--prevent-clipping', action='store_true',
                   help='attenuate an over-range native take to 98%% peak before PCM16 export')
    args = p.parse_args()
    try:
        report = execute(args.request, args.output, args.backend, args.executable,
                         prevent_clipping=args.prevent_clipping)
        if report['clipped_samples']:
            print(f"warning: {report['clipped_samples']} samples clipped, try --prevent-clipping",
                  file=sys.stderr)
        print(json.dumps(report, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        p.exit(2, f'error: {exc}\n')

if __name__ == '__main__': main()

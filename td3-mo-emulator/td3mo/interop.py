"""Read-only, offline TD-3-MO diagnostic evidence. No transport/device APIs."""
import argparse
import hashlib
import io
import json
import math
import re
import struct
import wave
from pathlib import Path
from .native_evidence import check_native
from .session_json import decode

SCHEMA = 'td3mo.interop.v1'
LIMIT = 48 * 1024 * 1024
HEX = re.compile(r'[0-9a-f]{64}')


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, limit=LIMIT):
    p = Path(path)
    need(not p.is_symlink() and p.is_file(), 'regular non-link file required')
    with p.open('rb') as f:
        data = f.read(limit + 1)
    need(0 < len(data) <= limit, 'invalid file size')
    return data


def timed(rows, samples):
    need(isinstance(rows, list) and 0 < len(rows) <= 50000, 'bad event count')
    prev = 0
    for row in rows:
        need(isinstance(row, list) and len(row) >= 2, 'bad event')
        t = row[0]
        need(type(t) is int and prev <= t <= samples, 'bad event time or order')
        prev = t
        yield row


def midi(notes, transport, count):
    need(isinstance(notes, list), 'bad note array')
    active = set()
    rows = []
    for row in timed(notes, count) if notes else ():
        t, *data = row
        need(len(data) == 3 and all(type(b) is int for b in data), 'bad note message')
        status, note, velocity = data
        need(0x80 <= status <= 0x9f and 0 <= note < 128 and 0 <= velocity < 128, 'non-note MIDI rejected')
        key = (status & 15, note)
        on = bool(status & 0x10 and velocity)
        if on:
            need(key not in active and t < count, 'duplicate or terminal note-on')
            active.add(key)
        else:
            need(key in active, 'unpaired note-off')
            active.remove(key)
        rows.append(dict(sample=t, bytes=data))
    need(not active, 'unterminated note')
    clock = list(timed(transport, count))
    need(all(len(row) == 2 and type(row[1]) is int for row in clock), 'invalid transport byte')
    need(clock[0] == [0, 0xfa] and clock[-1] == [count, 0xfc], 'invalid transport framing')
    for row in clock[1:-1]:
        need(row[1] == 0xf8 and row[0] < count, 'non-clock transport rejected')
    need(all(a[0] < b[0] for a,b in zip(clock[1:-1],clock[2:-1])), 'duplicate clock tick')
    return sorted([dict(sample=t, bytes=[s]) for t,s in clock] + rows, key=lambda x:x['sample'])


def controls(trace, count):
    ppq = trace['sync_ppq']
    need(type(ppq) is int and ppq in (2,24,48), 'unsupported logical sync rate')
    pulses = trace['sync_pulse_samples']
    need(isinstance(pulses,list) and 0 < len(pulses) <= 50000 and pulses[0] == 0
         and all(type(t) is int and 0 <= t < count for t in pulses)
         and all(a < b for a,b in zip(pulses,pulses[1:])), 'invalid logical pulses')
    fields = ('gate','accent','slide','trigger')
    items = trace['logical_controls']
    need(isinstance(items,list) and 0 < len(items) <= 50000, 'invalid logical states')
    prev = -1
    for i, x in enumerate(items):
        need(isinstance(x,dict) and set(x) == {'sample','pitch_target_octaves',*fields}, 'unknown logical state field')
        t, pitch = x['sample'], x['pitch_target_octaves']
        need(type(t) is int and prev < t <= count and (i != 0 or t == 0), 'invalid control time')
        need(type(pitch) in (float,int) and math.isfinite(pitch) and -3 <= pitch <= 91/12, 'invalid pitch target')
        need(all(type(x[k]) is bool for k in fields) and (x['gate'] or not any(x[k] for k in fields[1:])), 'invalid gate state')
        prev = t
    need(not items[-1]['gate'], 'unterminated gate')
    return dict(pitch_reference_midi=36,pitch_unit='octaves_relative',states=items,
                sync_ppq=ppq,pulse_samples=pulses,electrical_levels_verified=False,
                unsupported=['filter_in','filter_fm_in','filter_cv_in','physical_io','usb_descriptors'])


def inspect(root, request, report_sha256, executable_pin=None):
    root = Path(root)
    need(not root.is_symlink() and root.is_dir(), 'regular session directory required')
    need(isinstance(report_sha256,str) and HEX.fullmatch(report_sha256), 'external report pin required')
    raw = read(root/'report.json', 65536)
    need(sha(raw) == report_sha256, 'report pin mismatch')
    r = decode(raw)
    need(r['schema'] == 'td3mo.session.v1' and r['hardware_access'] is False, 'unsupported session scope')
    request_raw = read(request,65536)
    need(sha(request_raw) == r['request_sha256'], 'request hash mismatch')
    req = decode(request_raw)
    need(isinstance(req, dict), 'invalid request')
    rate = req.get('sample_rate', 48000)
    need(type(rate) is int and rate == r['sample_rate'], 'request sample rate mismatch')
    native = None
    if r['backend'] == {'kind':'reference_approximation','calibrated':False}:
        need('pcm_export' not in r, 'unexpected native export metadata')
        need(executable_pin is None, 'native pin supplied for reference')
    else:
        native = check_native(r, req, executable_pin)
    blobs = {n: read(root/n) for n in ('audio.wav','trace.json')}
    need(r['artifacts'] == {n:sha(b) for n,b in blobs.items()}, 'artifact hash mismatch')
    t = decode(blobs['trace.json'])
    sr, count = r['sample_rate'], r['samples']
    need(type(sr) is int and 8000 <= sr <= 192000 and type(count) is int
         and 0 < count <= sr*120, 'invalid sample geometry')
    need(t['schema'] == 'td3mo.trace.v1' and t['electrical_levels_verified'] is False
         and type(t['sample_rate']) is int and type(t['samples']) is int and
         (t['sample_rate'],t['samples']) == (sr,count), 'trace identity mismatch')
    with wave.open(io.BytesIO(blobs['audio.wav'])) as wav:
        need((wav.getnchannels(),wav.getsampwidth(),wav.getframerate(),wav.getnframes()) ==
             (1,2,sr,count), 'WAV geometry mismatch')
        pcm = wav.readframes(count)
        need(len(pcm) == 2*count, 'WAV geometry mismatch')
    if native is not None:
        peak = max(abs(v[0]) for v in struct.iter_unpack('<h', pcm))
        need(type(r['peak_pcm16']) is int and peak == r['peak_pcm16'], 'PCM peak mismatch')
        gain = r.get('pcm_export', {}).get('gain', 1.)
        need(peak == round(min(1., r['backend']['peak_f32'] * gain)*32767), 'F32/PCM peak mismatch')
        if r['clipped_samples']:
            rails = sum(abs(x) == 32767 for (x,) in struct.iter_unpack('<h', pcm))
            need(r['clipped_samples'] <= rails, 'too few full-scale PCM samples')
    result = dict(schema=SCHEMA,status='OFFLINE_FIXTURE_VERIFIED',sample_rate=sr,samples=count,
                hardware_access=False,transport_tx_attempts=0,report_sha256=report_sha256,
                request_sha256=r['request_sha256'],artifacts=r['artifacts'],
                link=dict(time_unit='sample_index',route='SIMULATED_ONLY',events=midi(t['midi_notes'],t['midi_transport'],count)),
                connection=controls(t,count),
                emulator_lab=dict(native_v1_eligible=False,status='UNSUPPORTED_PROFILE',
                                  reason='TD-3-MO is not a registered FM1 FWSC or WASM subject'))
    if native is not None:
        result['native_evidence'] = native
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('session')
    p.add_argument('request')
    p.add_argument('--expected-report-sha256',required=True)
    p.add_argument('--expected-executable-sha256')
    a = p.parse_args()
    try:
        print(json.dumps(inspect(a.session,a.request,a.expected_report_sha256,a.expected_executable_sha256),allow_nan=False,sort_keys=True))
    except (ValueError,TypeError,KeyError,AttributeError,OSError,EOFError,wave.Error,OverflowError) as e:
        p.exit(2, f'error: {e}\n')


if __name__ == '__main__':
    main()

"""Offline L6 receipt readback. A verified capture is not real-time certification."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from pcm_adapter import convert

ENGINE = 'ca707edfc3b6c4a47eb241530561a3023241cc53cb94a1b5c83dd64978c1ce0f'
FIRMWARE = '0517813eca54f29f6bb70d2010d9b34642c16613bea3e7c8c9e6d73bf1c5ba60'
FIELDS = {'schema', 'status', 'engine_sha256', 'firmware_sha256', 'duration_guest_ms', 'hardware_access_requested', 'preparation', 'capture', 'acknowledged_commands', 'guest_exits'}
CAP_FIELDS = {'format', 'rate', 'lanes', 'frames', 'sha256', 'guest_start_ms', 'guest_end_ms'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate JSON key')
        obj[key] = value
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=unique)


def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def read(path, limit):
    require(path.is_file() and not path.is_symlink(), 'missing or symlinked artifact')
    with path.open('rb') as f:
        data = f.read(limit + 1)
    require(len(data) <= limit, 'artifact quota')
    return data


def verify(root, receipt_pin, manifest):
    root = Path(root)
    raw = read(root / 'receipt.json', 65536)
    require(digest(raw) == receipt_pin, 'receipt SHA mismatch')
    r = parse(raw)
    require(type(r) is dict and set(r) == FIELDS, 'receipt fields')
    require(r['schema'] == 'zoom.l6.session/v1' and r['status'] == 'CAPTURE_VERIFIED', 'not an executed capture')
    require(r['engine_sha256'] == ENGINE and r['firmware_sha256'] == FIRMWARE, 'engine or firmware identity')
    require(r['hardware_access_requested'] is False, 'hardware access flag')
    require(type(r['guest_exits']) is list and len(r['guest_exits']) == 2 and all(type(x) is int and x == 0 for x in r['guest_exits']), 'unclean guest exit')
    duration = r['duration_guest_ms']
    require(integer(duration, 500, 5000), 'duration')
    sources = parse(read(Path(manifest), 65536))
    require(type(sources) is list and 1 <= len(sources) <= 6, 'source count')
    # Independently re-read source bytes and recompute preparation with the pinned adapter.
    derived = [convert(s)[2] for s in sources]
    require(len({x['channel'] for x in derived}) == len(derived), 'duplicate channels')
    expected = {'schema': 'zoom.l6.pcm.prepare/v1', 'status': 'PREPARED_NOT_EXECUTED', 'rate': 48000, 'format': 'f32le', 'lanes': 2, 'sources': derived}
    require(r['preparation'] == expected, 'preparation mismatch')
    require(type(r['acknowledged_commands']) is int and r['acknowledged_commands'] == len(derived) + 3, 'acknowledgment count')
    c = r['capture']
    require(type(c) is dict and set(c) == CAP_FIELDS, 'capture fields')
    require(c['format'] == 's32le' and type(c['rate']) is int and c['rate'] == 48000 and type(c['lanes']) is int and c['lanes'] == 2, 'capture format')
    require(integer(c['guest_start_ms'], 0, 120000) and integer(c['guest_end_ms'], 0, 120000), 'clock fields')
    elapsed = c['guest_end_ms'] - c['guest_start_ms']
    require(duration <= elapsed <= duration + 200, 'guest clock window')
    frames = c['frames']
    require(integer(frames, 1, 288000), 'frame count')
    require(abs(frames - elapsed * 48) <= 4800, 'capture length vs guest clock')
    audio = read(root / 'master.s32', frames * 8)
    require(len(audio) == frames * 8 and digest(audio) == c['sha256'], 'capture bytes or SHA mismatch')
    x = np.frombuffer(audio, dtype='<i4').reshape(-1, 2).astype(np.float64) / 2147483648
    peak = np.max(np.abs(x), axis=0).tolist()
    rms = np.sqrt(np.mean(x ** 2, axis=0)).tolist()
    return {'schema': 'zoom.l6.capture.readback/v1', 'status': 'READBACK_VERIFIED', 'receipt_sha256': receipt_pin, 'capture_sha256': digest(audio), 'frames': frames, 'guest_elapsed_ms': elapsed, 'frame_delta': frames - elapsed * 48, 'peak': peak, 'rms': rms, 'source_count': len(derived), 'real_time_verified': False, 'execution_authenticity_proven_by_readback': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('run_directory')
    cli.add_argument('--receipt-sha256', required=True)
    cli.add_argument('--manifest', required=True)
    args = cli.parse_args()
    print(json.dumps(verify(args.run_directory, args.receipt_sha256, args.manifest), sort_keys=True))

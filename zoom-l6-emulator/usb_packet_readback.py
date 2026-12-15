"""Read back INIT-025 USB packets against their original periodic PCM24 fixtures."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

REPORT_PIN = 'd35e21e05a15914b7eb622d1f70d5a380f32edda456e1386c898d712026ccaef'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def analyze(root):
    root = Path(root)
    raw_report = (root / 'usb.json').read_bytes()
    require(hashlib.sha256(raw_report).hexdigest() == REPORT_PIN, 'unexpected report')
    report = json.loads(raw_report)
    require(len(report['bursts']) == 4, 'burst count')
    t = np.arange(480) / 48000
    ref = (np.round(.002 * 2**23 * np.column_stack([np.sin(2*np.pi*f*t) for f in (300,700,1100,1500)])).astype('<i4') << 8).astype('<i4')
    windows = ref[(np.arange(480)[:, None] + np.arange(6)) % 480]
    phases = {w.tobytes(): i for i, w in enumerate(windows)}
    require(len(phases) == 480, 'ambiguous reference windows')
    result = []
    for i, b in enumerate(report['bursts']):
        require(b['burst'] == i and b['microframes'] == 1200 and b['packet_sizes'] == {'288':1200} and not b['out_errors'] and not b['in_errors'], 'transport shape')
        raw = (root / f'usb-{i}.s32').read_bytes()
        require(len(raw) == 1200*288 and hashlib.sha256(raw).hexdigest() == b['sha256'], 'capture integrity')
        packets = np.frombuffer(raw, '<i4').reshape(1200,6,12)[:,:,8:12]
        phase = np.array([phases.get(w.tobytes(), -1) for w in packets])
        good = phase >= 0
        silent = np.all(packets == 0, axis=(1,2))
        require(not np.any(good & silent), 'classification overlap')
        pairs = good[:-1] & good[1:]
        jumps = (np.diff(phase)[pairs] - 6 + 240) % 480 - 240
        vals, counts = np.unique(jumps, return_counts=True)
        result.append(dict(burst=i, packets=1200, exact_reference_windows=int(good.sum()), all_zero_packets=int(silent.sum()), other_packets=int((~good & ~silent).sum()), adjacent_exact_window_phase_deltas={str(int(k)):int(v) for k,v in zip(vals,counts)}))
    return dict(schema='zoom.l6.usb.packet.readback/v1', status='AUDIO_CONTINUITY_NOT_VERIFIED', source='INIT-025 captured USB IN lanes 8-11', report_sha256=REPORT_PIN, bursts=result, limitation='Periodic reference matches cannot identify absolute sample position or prove continuity; no new guest execution.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('capture_directory')
    a = p.parse_args()
    print(json.dumps(analyze(a.capture_directory), sort_keys=True, indent=2))

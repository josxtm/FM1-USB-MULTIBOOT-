"""Reproducible cold-start mixer smoke using synthetic input (not FM1 captures)."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from recover_engine import recover
from l6_session import run

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def smoke(engine_zip, firmware_zip, output):
    out = Path(output).absolute()
    out.mkdir(mode=0o700, exist_ok=False)
    recover(engine_zip, out / 'engine')
    sources = []
    t = np.arange(48000) / 48000
    for ch, tones in [(1, [300]), (3, [700, 800])]:
        data = np.column_stack([.0005 * np.sin(2 * np.pi * f * t) for f in tones]).astype('<f4').tobytes()
        p = out / f'fixture{ch}.f32'
        p.write_bytes(data)
        sources.append(dict(channel=ch, path=str(p), sha256=sha(data), container='raw', format='f32le', rate=48000, lanes=len(tones), frames=48000, map=list(range(len(tones))), gain=1, offset_frames=0))
    (out / 'manifest.json').write_text(json.dumps(sources, sort_keys=True, indent=2) + '\n')
    run_dir = out / 'run'
    r = run(out / 'engine/squashfs-root', firmware_zip, sources, run_dir, 1000)
    data = (run_dir / 'master.s32').read_bytes()
    need(r['status'] == 'CAPTURE_VERIFIED' and r['guest_exits'] == [0, 0] and r['acknowledged_commands'] == 5, 'session failure')
    need(len(data) == r['capture']['frames'] * 8 and sha(data) == r['capture']['sha256'], 'capture integrity')
    need(abs(r['capture']['frames'] - 48000) <= 4800, 'capture window')
    x = np.frombuffer(data, dtype='<i4').reshape(-1, 2).astype(float) / 2147483648
    peak = np.max(np.abs(x), axis=0).tolist()
    need(max(peak) < .95 and len(x) >= 24000, 'peak/window')
    x = x[-24000:]
    t = np.arange(len(x)) / 48000
    w = np.hanning(len(x))
    tones = {}
    for f in (300, 700, 800):
        tones[str(f)] = [float(20 * np.log10(max(1e-12, 2 * abs(np.dot(w * np.exp(-2j * np.pi * f * t), x[:, c])) / w.sum()))) for c in range(2)]
    need(min(tones['300']) > -65 and tones['700'][0] > -65 and tones['800'][1] > -65, 'missing tone')
    need(tones['700'][1] < -70 and tones['800'][0] < -70, 'stereo isolation')
    result = dict(schema='zoom.l6.coldstart.smoke/v1', status='COLDSTART_AUDIO_PASS', source_kind='synthetic', frames=r['capture']['frames'], capture_sha256=sha(data), receipt_sha256=sha((run_dir / 'receipt.json').read_bytes()), tone_dbfs=tones, peak=peak, real_time_verified=False)
    (out / 'smoke.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('engine_zip')
    p.add_argument('firmware_zip')
    p.add_argument('output')
    a = p.parse_args()
    print(json.dumps(smoke(a.engine_zip, a.firmware_zip, a.output), sort_keys=True))

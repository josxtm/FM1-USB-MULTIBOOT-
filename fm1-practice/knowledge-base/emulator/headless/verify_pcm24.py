"""Run pinned PCM24 candidate and official PCM16 control in a private net namespace.
No firmware modification, physical devices, or online acquisition. Candidate SHA
must be provided separately after review of the build receipt.
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
from pathlib import Path

from pcm_capture import write_capture

OFFICIAL_SHA = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
V15_SHA = 'db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a'
FELUCCA_SHA = 'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe'


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verified_copy(source, destination, expected):
    if not re.fullmatch(r'[0-9a-f]{64}', expected) or digest(source) != expected:
        raise ValueError('input digest mismatch')
    shutil.copyfile(source, destination)
    if digest(destination) != expected:
        raise ValueError('copied input digest mismatch')
    return destination


def assess(v15, felucca, raw24, legacy16, official16, candidate16):
    for meta, width, raw in ((v15, 3, raw24), (felucca, 2, candidate16)):
        if (meta['rate_hz'], meta['channels'], meta['sample_bytes'], meta['valid_bits']) != (44100, 2, width, width * 8):
            raise ValueError('unexpected negotiated format')
        if not raw or len(raw) != meta['bytes'] or len(raw) != meta['frames'] * 2 * width:
            raise ValueError('missing or inconsistent PCM evidence')
        if hashlib.sha256(raw).hexdigest() != meta['sha256']:
            raise ValueError('PCM digest mismatch')
    if not official16 or not (official16 == legacy16 == candidate16):
        raise ValueError('PCM16 regression: official, legacy and trace differ')
    peak = max(abs(int.from_bytes(raw24[i:i+3], 'little', signed=True)) for i in range(0, len(raw24), 3))
    if peak == 0:
        raise ValueError('V15 capture is silent')
    return {'status': 'PASS_CAPTURE_AND_PCM16_PARITY', 'v15_peak': peak,
            'v15_frames': v15['frames'], 'felucca_frames': felucca['frames'],
            'limitation': 'not physical fidelity, full USB continuity, or semantic audio validation'}


def signal_stats(raw):
    if not raw or len(raw) % 6:
        raise ValueError('invalid stereo PCM24 signal')
    samples = [int.from_bytes(raw[i:i+3], 'little', signed=True) for i in range(0, len(raw), 3)]
    return {'samples': len(samples), 'peak': max(map(abs, samples)),
            'rms': math.sqrt(sum(v*v for v in samples) / len(samples)),
            'nonzero_low_byte_samples': sum(bool(v & 255) for v in samples)}


def assess_signal(active_meta, active, quiet_meta, quiet):
    for meta, raw in ((active_meta, active), (quiet_meta, quiet)):
        if (meta['rate_hz'], meta['channels'], meta['sample_bytes'], meta['valid_bits']) != (44100, 2, 3, 24):
            raise ValueError('unexpected V15 control format')
        if len(raw) != meta['bytes'] or len(raw) != meta['frames'] * 6 or digest_bytes(raw) != meta['sha256']:
            raise ValueError('inconsistent V15 control evidence')
    played, baseline = signal_stats(active), signal_stats(quiet)
    if played['rms'] <= baseline['rms'] or played['peak'] <= baseline['peak']:
        raise ValueError('V15 note scenario not above quiet control')
    return {'active': played, 'quiet': baseline,
            'quiet_sha256': quiet_meta['sha256'],
            'resolution_note': 'low-byte activity is diagnostic, not effective bit depth or fidelity'}


def digest_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


USB_SAVE = re.compile(
    r'^usb audio: (\d+) ch at (\d+) Hz, (\d+) samples in (\d+) packets '
    r'\((\d+) empty, (\d+) of them underruns\) -> '
)


def check_snapshot(log, meta):
    """Match the entire trace to fm1-live v0.6.0's save, before run_tail."""
    with Path(log).open(encoding='utf-8') as lines:
        saves = [m.groups() for line in lines if (m := USB_SAVE.match(line))]
    if len(saves) != 1:
        raise ValueError('expected one USB audio save')
    channels, rate, samples, packets, empty, underruns = map(int, saves[0])
    # The upstream summary counts decoded s16 samples only, even for s24.
    decoded = meta['frames'] * meta['channels'] if meta['sample_bytes'] == 2 else 0
    expected = (meta['channels'], meta['rate_hz'], decoded, meta['packets'], meta['empty_packets'])
    if (channels, rate, samples, packets, empty) != expected or underruns > empty:
        raise ValueError('USB trace does not match save boundary')
    return {'packets': packets, 'empty': empty, 'underruns': underruns, 's16_samples': samples}


def shot(engine, firmware, directory, trace, notes=True):
    directory.mkdir(mode=0o700)
    (directory / 'work').mkdir()
    raw = directory / 'legacy.raw'
    env = {'PATH': '/usr/bin:/bin', 'LANG': 'C', 'HOME': '/nonexistent',
           'FM1_BENCH_KEYS': '1000:m903c64,1600:m803c00' if notes else '',
           'FM1_USB_SEND': '2000:903c64;2400:803c00' if notes else '',
           'FM1_USB_WAV': str(raw), 'FM1_USB_RATE': '44100', 'FM1_USB_TRACE': '1'}
    if trace:
        env['FM1_USB_PCM_TRACE'] = '1'
    cmd = ['/usr/bin/prlimit', '--as=1073741824', '--cpu=40', '--fsize=67108864',
           '--nofile=128', '--core=0', '--', str(engine), '--fwsc', str(firmware),
           '--shot', '2800', '--lcd-only', '--usb', '--midi', 'none']
    with (directory / 'engine.log').open('wb') as log:
        subprocess.run(cmd, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                       stdout=log, stderr=subprocess.STDOUT, timeout=30, check=True)
    return raw


def worker(a):
    from netguard import worker_probe
    report = worker_probe(a.worker)
    if Path('/dev/snd').exists() or Path('/dev/bus/usb').exists():
        raise RuntimeError('physical device paths visible')
    if a.candidate_sha == OFFICIAL_SHA:
        raise ValueError('candidate must be distinct from official engine')
    root = Path(a.root).resolve()
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    (root / 'status').write_text('INCOMPLETE\n')
    try:
        candidate = verified_copy(a.candidate, root / 'candidate', a.candidate_sha)
        official = verified_copy(a.official, root / 'official', OFFICIAL_SHA)
        v15 = verified_copy(a.v15, root / 'v15.fwsc', V15_SHA)
        felucca = verified_copy(a.felucca, root / 'felucca.fwsc', FELUCCA_SHA)
        for p in (candidate, official): p.chmod(0o500)
        for p in (v15, felucca): p.chmod(0o400)
        official16 = shot(official, felucca, root / 'official16', False).read_bytes()
        legacy16 = shot(candidate, felucca, root / 'candidate16', True).read_bytes()
        shot(candidate, v15, root / 'candidate24', True)
        shot(candidate, v15, root / 'quiet24', True, notes=False)
        meta16 = write_capture(root / 'candidate16/engine.log', root / 'pcm16')
        meta24 = write_capture(root / 'candidate24/engine.log', root / 'pcm24')
        result = assess(meta24, meta16, (root / 'pcm24/usb.pcm').read_bytes(),
                        legacy16, official16, (root / 'pcm16/usb.pcm').read_bytes())
        quiet_meta = write_capture(root / 'quiet24/engine.log', root / 'pcm24-quiet')
        result['pcm24_quiet'] = quiet_meta
        result['pcm16_sha256'] = {'official': digest_bytes(official16),
                                  'legacy': digest_bytes(legacy16), 'trace': meta16['sha256']}
        result['usb_saves'] = {
            name: check_snapshot(root / name / 'engine.log', meta)
            for name, meta in (('official16', meta16), ('candidate16', meta16),
                               ('candidate24', meta24), ('quiet24', quiet_meta))
        }
        result['v15_signal_control'] = assess_signal(meta24, (root / 'pcm24/usb.pcm').read_bytes(),
                                                    quiet_meta, (root / 'pcm24-quiet/usb.pcm').read_bytes())
        for p, expected in ((candidate, a.candidate_sha), (official, OFFICIAL_SHA),
                            (v15, V15_SHA), (felucca, FELUCCA_SHA)):
            if digest(p) != expected: raise RuntimeError('input changed during test')
        result.update({'network_probe': report, 'candidate_sha256': a.candidate_sha,
                       'official_sha256': OFFICIAL_SHA, 'v15_sha256': V15_SHA,
                       'felucca_sha256': FELUCCA_SHA, 'pcm24': meta24, 'pcm16': meta16})
        (root / 'acceptance.json').write_text(json.dumps(result, indent=2) + '\n')
        (root / 'status').write_text(result['status'] + '\n')
        print(json.dumps(result, indent=2))
    except BaseException:
        (root / 'status').write_text('FAILED\n')
        raise
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'candidate', 'official', 'v15', 'felucca'):
        p.add_argument('--' + name, required=True, type=Path)
    p.add_argument('--candidate-sha', required=True)
    p.add_argument('--worker', help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.worker is not None:
        return worker(a)
    from netguard import namespace
    command = ['/usr/bin/unshare', '--user', '--map-root-user', '--net', '--',
               sys.executable, str(Path(__file__).resolve()), '--worker', namespace()]
    for name in ('root', 'candidate', 'official', 'v15', 'felucca'):
        command.extend(['--' + name, str(getattr(a, name).resolve())])
    command.extend(['--candidate-sha', a.candidate_sha])
    process = subprocess.Popen(command, start_new_session=True, close_fds=True, stdin=subprocess.DEVNULL)
    try:
        return process.wait(timeout=150)
    except BaseException:
        try: os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError: pass
        process.wait()
        raise


if __name__ == '__main__':
    raise SystemExit(main())

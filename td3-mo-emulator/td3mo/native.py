"""Validated text protocol for a local Acid-303 subprocess. No hardware I/O."""
import math
import os
import sys
import subprocess
from pathlib import Path


CONTROL_DEFAULTS = dict(cutoff=.5, resonance=.5, envMod=.5, decay=.5, accent=.5,
                        volume=.7, square=0, devilFish=1, overdrive=0, slideTime=0,
                        softAttack=.2, normalDecay=.2, accentDecay=.27, filterTracking=0,
                        filterFM=0, accentSweep=2, sweepSpeed=1, muffler=0, waveOff=0, subOsc=0)


def request_text(segments, sample_rate=48000, controls=None):
    if type(sample_rate) is not int or sample_rate not in (44100, 48000, 96000):
        raise ValueError('unsupported native sample rate')
    supplied = {} if controls is None else controls
    if not isinstance(supplied, dict) or set(supplied) - CONTROL_DEFAULTS.keys():
        raise ValueError('unknown native control')
    c = CONTROL_DEFAULTS | supplied
    for k, v in c.items():
        if type(v) not in (int, float, bool) or not math.isfinite(v):
            raise ValueError('invalid native control')
        if k in ('square', 'devilFish', 'waveOff'):
            ok = v in (0, 1)
        elif k in ('accentSweep', 'sweepSpeed', 'muffler'):
            ok = v in (0, 1, 2)
        else:
            ok = 0 <= v <= 1
        if not ok:
            raise ValueError('native control out of range')
    rows = [f'TD3MO1 {sample_rate} {len(segments)}', ' '.join(str(float(v)) for v in c.values())]
    total = 0
    for s in segments:
        t, n, length = s['sample'], s['note'], s['samples']
        if type(t) is not int or t != total or type(n) is not int or not 0 <= n <= 127 or type(length) is not int or length <= 0:
            raise ValueError('invalid native segment')
        flags = [s[k] for k in ('gate', 'accent', 'slide', 'trigger')]
        if any(type(x) is not bool for x in flags) or (not flags[0] and any(flags[1:])):
            raise ValueError('inconsistent native flags')
        rows.append(' '.join(map(str, [length, n, *map(int, flags)])))
        total += length
    if not segments or len(segments) > 4096 or total > sample_rate*120:
        raise ValueError('native request outside limits')
    return ('\n'.join(rows)+'\n').encode('ascii'), total


def render_native(executable, segments, sample_rate=48000, controls=None, timeout=180):
    """Return little-endian float32 from explicit local executable; reject partial output."""
    payload, count = request_text(segments, sample_rate, controls)
    exe = Path(executable).resolve(strict=True)
    # Upstream reads experimental solver and oversampling settings on startup.
    env = {k: v for k, v in os.environ.items() if not k.startswith('TB_')}
    p = subprocess.run([str(exe)], input=payload, capture_output=True, timeout=timeout,
                       check=True, env=env)
    if len(p.stdout) != count * 4 or sys.byteorder != 'little':
        raise ValueError('invalid native audio output')
    if not all(map(math.isfinite, memoryview(p.stdout).cast('f'))):
        raise ValueError('invalid native audio output')
    return p.stdout

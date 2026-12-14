"""Measure an explicit TD3MO1 binary. No external audio or audio devices."""
import argparse
import json
import math
from pathlib import Path

from td3mo.native import CONTROL_DEFAULTS, render_native
from td3mo.run import digest
from td3mo.virtual import schedule

FIXTURE = Path(__file__).resolve().parents[1] / 'fixtures/native.json'
# Include a fresh non-accented attack and a higher pitch for tracking.
STEPS = json.loads(FIXTURE.read_text())['steps'] + [
    dict(time='note', note=48), dict(time='note', note=36, accent=True),
    dict(time='note', note=55), dict(time='rest'),
]
STRESS = dict(volume=1, overdrive=1, filterFM=1, resonance=1, accentSweep=1, accent=1, subOsc=1)


def metrics(raw):
    samples = memoryview(raw).cast('f')  # adapter requires a little-endian host
    return dict(samples=len(samples), sha256=digest(raw), peak=max(map(abs, samples)),
                rms=math.sqrt(sum(x*x for x in samples) / len(samples)),
                over_full_scale=sum(abs(x) > 1 for x in samples))


def sweep(exe):
    segments = schedule(STEPS)
    result = {}
    for key in CONTROL_DEFAULTS:
        positions = (0, 1, 2) if key in ('accentSweep', 'sweepSpeed', 'muffler') else (0, 1)
        signals = [render_native(exe, segments, controls={key: x}) for x in positions]
        a, b = (memoryview(raw).cast('f') for raw in (signals[0], signals[-1]))
        delta = math.sqrt(sum((x-y)**2 for x, y in zip(a, b, strict=True)) / len(a))
        result[key] = dict(delta_rms=delta, sha256=[digest(raw) for raw in signals])
    return result


def pitch(exe, note, sub):
    # Positive zero crossings are unambiguous for these sustained, open-filter notes.
    steps = [dict(time='note', note=note)] + [dict(time='tie')] * 7
    controls = dict(cutoff=1, resonance=0, envMod=0, decay=1, waveOff=sub, subOsc=sub)
    raw = render_native(exe, schedule(steps, gate_ratio=1), controls=controls)
    x = memoryview(raw).cast('f')[12000:]  # omit attack
    crossings = [i for i in range(1, len(x)) if x[i-1] < 0 <= x[i]]
    if len(crossings) < 2:
        raise ValueError('missing sustained tone')
    return 48000 * (len(crossings)-1) / (crossings[-1]-crossings[0])


def stress(exe, rate, muffler, bars=1, bpm=120):
    segments = schedule(STEPS, sample_rate=rate, bars=bars, bpm=bpm)
    return metrics(render_native(exe, segments, rate, STRESS | dict(muffler=muffler)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    exe = parser.parse_args().executable.resolve(strict=True)
    before = digest(exe.read_bytes())
    report = dict(executable_sha256=before, steps=STEPS, defaults=CONTROL_DEFAULTS,
                  controls=sweep(exe),
                  pitch_hz=dict(c2=pitch(exe, 36, 0), c3=pitch(exe, 48, 0),
                                c3_sub=pitch(exe, 48, 1)),
                  stress_controls=STRESS,
                  stress_by_rate={rate: [stress(exe, rate, mode) for mode in range(3)]
                                  for rate in (44100, 48000, 96000)},
                  stress_120s=stress(exe, 48000, 0, bars=60, bpm=60))
    if digest(exe.read_bytes()) != before:
        raise ValueError('native executable changed during QA')
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

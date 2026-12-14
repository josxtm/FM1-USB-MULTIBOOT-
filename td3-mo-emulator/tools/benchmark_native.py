"""Measure complete offline sessions, including process startup and file I/O."""
import argparse
import json
import statistics
import tempfile
import time
from pathlib import Path

from td3mo.run import execute
from tools.qa_acid303 import FIXTURE, STEPS, STRESS


def measure(exe, request, repeats, **options):
    durations = []
    first = None
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'request.json'
        path.write_text(json.dumps(request))
        for i in range(repeats):
            start = time.perf_counter()
            report = execute(path, Path(tmp) / str(i), 'native', exe, **options)
            durations.append(time.perf_counter() - start)
            if first is not None and report != first:
                raise ValueError('inconsistent renders')
            first = report
    return dict(seconds=durations, median_seconds=statistics.median(durations),
                audio_seconds=report['duration_seconds'], samples=report['samples'],
                peak_f32=report['backend']['peak_f32'], peak_pcm16=report['peak_pcm16'],
                clipped_samples=report['clipped_samples'], pcm_export=report.get('pcm_export'),
                f32le_sha256=report['backend']['f32le_sha256'],
                wav_sha256=report['artifacts']['audio.wav'],
                executable_sha256=report['backend']['executable_sha256'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable')
    parser.add_argument('--compare-export', action='store_true')
    args = parser.parse_args()
    stress = dict(steps=STEPS, bpm=60, bars=60, controls=STRESS)
    result = dict(diagnostic=measure(args.executable, json.loads(FIXTURE.read_bytes()), 5),
                  stress=measure(args.executable, stress, 1))
    if args.compare_export:
        safe = measure(args.executable, stress, 1, prevent_clipping=True)
        if safe['f32le_sha256'] != result['stress']['f32le_sha256'] or safe['clipped_samples']:
            raise ValueError('unexpected protected export')
        result['protected'] = safe
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

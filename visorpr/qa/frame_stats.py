"""Summarize Android gfxinfo frame durations; never infer displayed FPS."""
import csv
import math

MAX_TIMESTAMP = 2**63 - 1


def percentile(values, p):
    ordered = sorted(values)
    return round(ordered[max(0, math.ceil(len(ordered) * p / 100) - 1)] / 1e6, 3)


def summarize_frames(raw):
    required = {'Flags', 'IntendedVsync', 'FrameCompleted'}
    inside = False
    header = None
    seen = set()
    durations = []
    flagged = invalid = duplicate = 0
    for line in raw.splitlines():
        line = line.strip()
        if line == '---PROFILEDATA---':
            inside = not inside
            header = None
            continue
        if not inside or not line:
            continue
        row = next(csv.reader([line]))
        if row[0] == 'Flags':
            if not required.issubset(row):
                raise ValueError('Unsupported framestats schema')
            header = row
            continue
        if header is None:
            raise ValueError('Missing framestats header')
        if len(row) != len(header):
            invalid += 1
            continue
        fields = dict(zip(header, row))
        try:
            flags, start, end = (int(fields[name]) for name in ('Flags', 'IntendedVsync', 'FrameCompleted'))
        except ValueError:
            invalid += 1
            continue
        if flags != 0:
            flagged += 1
            continue
        if not 0 < start < end < MAX_TIMESTAMP:
            invalid += 1
            continue
        identity = (start, end)
        if identity in seen:
            duplicate += 1
            continue
        seen.add(identity)
        durations.append(end - start)
    if inside:
        raise ValueError('Unterminated PROFILEDATA block')
    if not durations:
        raise ValueError('No valid frame samples')
    n = len(durations)
    over = sum(d > 1e9 / 60 for d in durations)
    return {'samples': n, 'flagged_excluded': flagged, 'invalid_excluded': invalid,
            'duplicates_excluded': duplicate, 'p50_ms': percentile(durations, 50),
            'p90_ms': percentile(durations, 90), 'p95_ms': percentile(durations, 95),
            'p99_ms': percentile(durations, 99), 'max_ms': percentile(durations, 100),
            'over_60hz_budget': over, 'over_60hz_budget_pct': round(over * 100 / n, 2)}

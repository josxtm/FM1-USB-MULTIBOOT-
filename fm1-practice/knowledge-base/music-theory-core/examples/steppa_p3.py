"""Offline educational checks for the STEPPA S09 P3 two-bass exercise only."""
import hashlib
import json
from pathlib import Path
import sys

# The committed location is music-theory-core/examples/.
CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE))
from engine import transpose

SHA = 'd9e08c1ff738dbce5a01c3ca750c952b1ad718483b292dd8dd468b33b669f424'
ATTACKS = {'bass1': [1, 5, 9, 13], 'bass2': [4, 8, 12, 16]}
TICKS_PER_STEP = 4  # Abstract exercise units, NOT a STEPPA/SMF timing contract.
LOOP = 16 * TICKS_PER_STEP


def check(events, scale_id, root):
    if type(root) is not int or not 0 <= root < 12:
        raise ValueError('root must be an integer 0..11')
    if not isinstance(events, (list, tuple)) or len(events) > 32:
        raise ValueError('exercise accepts at most 32 events')
    raw = (CORE / 'catalog.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('catalogue hash mismatch')
    scale = next((e for e in json.loads(raw)['scales'] if e['id'] == scale_id), None)
    if scale is None:
        raise ValueError('explicit canonical scale required')
    allowed = set(transpose(scale, root))
    rows, intervals = [], []
    attacks = {k: [] for k in ATTACKS}
    for i, e in enumerate(events):
        if not isinstance(e, dict) or set(e) != {'track', 'midi', 'step', 'duration_ticks'}:
            raise ValueError('invalid own exercise event')
        track, midi, step, duration = (e[k] for k in ('track', 'midi', 'step', 'duration_ticks'))
        if (not isinstance(track, str) or track not in ATTACKS or type(midi) is not int or not 0 <= midi <= 127 or
                type(step) is not int or not 1 <= step <= 16 or
                type(duration) is not int or not 1 <= duration <= LOOP):
            raise ValueError('invalid track, note, step or duration')
        start = (step - 1) * TICKS_PER_STEP
        end = start + duration
        if end > LOOP:
            raise ValueError('notes crossing loop boundary unsupported in P3 exercise')
        attacks[track].append(step)
        rows.append({'index': i, 'in_scale': midi % 12 in allowed})
        intervals.append((i, track, start, end))
    conflicts = []
    for n, (i, track, a, b) in enumerate(intervals):
        for j, other, c, d in intervals[n+1:]:
            for shift in (-LOOP, 0, LOOP):
                gap = max(a, c+shift) - min(b, d+shift)
                if gap < 0 or (gap == 0 and track != other):
                    conflicts.append({'indices': [i, j], 'kind': 'OVERLAP' if gap < 0 else 'NO_GAP',
                                      'wrap': shift != 0})
    correct_attacks = all(sorted(attacks[k]) == v for k, v in ATTACKS.items())
    return {'scope': 'OWN_OFFLINE_EDUCATIONAL_P3_ONLY', 'catalog_sha256': SHA,
            'scale_id': scale_id, 'root': root, 'allowed_pitch_classes': sorted(allowed),
            'annotations': rows, 'attacks_match': correct_attacks, 'conflicts': conflicts,
            'exercise_checks_passed': correct_attacks and all(r['in_scale'] for r in rows) and not conflicts,
            'selected_key': None, 'confidence': None}


def example(root=0):
    """Original exercise in natural minor; root=0 means C. Not an extracted pattern."""
    return [{'track': track, 'midi': base+root+offset, 'step': step, 'duration_ticks': 2}
            for track, base, offsets in [('bass1', 36, [0, 0, 7, 0]), ('bass2', 48, [3, 5, 10, 7])]
            for step, offset in zip(ATTACKS[track], offsets)]


if __name__ == '__main__':
    print(json.dumps(check(example(), 'scale-006', 0), indent=2, ensure_ascii=False))

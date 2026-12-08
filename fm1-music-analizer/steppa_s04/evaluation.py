"""Score a verified case and its separately sealed Dettato result."""

import csv
from fractions import Fraction
from hashlib import sha256
import shutil

from admission import approvals
from corpus import verify_corpus
from engine_bridge import validate_result, validate_summary, verify_receipt
from manifest import asset_path, json_bytes
from matching import score_view
from references import TONAL, csv_bytes, half_up


def command_clock(timing):
    ppq = timing['ppq']
    segments = timing['tempos']

    def time_at(tick):
        total = Fraction(0)
        for left, right in zip(segments, [*segments[1:], {'tick': tick}], strict=True):
            if tick <= left['tick']:
                break
            total += Fraction((min(tick, right['tick']) - left['tick']) * left['us_per_quarter'], ppq)
        return total

    return time_at


def commands(root, shift, timing):
    clock = command_clock(timing)
    with asset_path(root, 'notes.csv').open(encoding='utf-8', newline='') as stream:
        return [{'note_id': row['note_id'], 'role': row['role'], 'pitch': int(row['pitch']),
                 'start_us': half_up(clock(int(row['start_tick'])) + shift),
                 'end_us': half_up(clock(int(row['end_tick'])) + shift) if row['end_tick'] else None}
                for row in csv.DictReader(stream)]


def score_corpus(root, seal_sha, results, receipt_sha, registry_path, registry_sha, hybrid, output):
    if output.resolve().is_relative_to(root.resolve()) or output.resolve().is_relative_to(results.resolve()):
        raise ValueError('scores need a new directory outside the case and inference artifacts')
    document = verify_corpus(root, seal_sha, approvals(registry_path, registry_sha), real=True)
    by_role = document['evaluation']['coverage_by_role']
    tonal = TONAL.intersection(by_role)
    if not tonal or any(by_role[role] != 'exhaustive' for role in tonal) or any(
        route['role'] == 'unresolved' for route in document['routes']
    ):
        raise ValueError('unlabelled Dettato mix requires exhaustive aggregate tonal reference')
    mix = next(entry for entry in document['assets'] if entry['asset_id'] == 'repeat1-mix')
    receipt = verify_receipt(results, receipt_sha, wav_sha=mix['sha256'], corpus_sha=seal_sha,
                             registry_sha=registry_sha, hybrid=hybrid)
    report, predictions, quarantine = validate_result(results / 'result.zip', asset_path(root, mix['relpath']), hybrid)
    validate_summary(results / 'summary.json', report, predictions, quarantine)
    origin = document['timing']['audio_origin_samples']
    first = Fraction(origin * 1_000_000, mix['sample_rate_hz'])
    last = Fraction((mix['frames'] - mix['tail_frames']) * 1_000_000, mix['sample_rate_hz'])
    expected = commands(root, first, document['timing'])
    pitched = []
    unscored = {'percussion': 0, 'outside_musical_window': 0}
    for index, row in enumerate(predictions):
        if row.get('role') == 'percussion':
            unscored['percussion'] += 1
            continue
        onset = Fraction(str(row['onset'])) * 1_000_000
        if not first <= onset < last:
            unscored['outside_musical_window'] += 1
            continue
        off = row.get('note_off')
        pitched.append({'prediction_id': f'p:{index}', 'role': None, 'pitch': row['pitch'], 'start_us': half_up(onset),
                        'end_us': half_up(Fraction(str(off)) * 1_000_000) if off is not None else None})
    policy = document['evaluation']['policy_id']
    missing_off = sum(row['end_us'] is None for row in pitched)
    unscored['predictions_without_note_off'] = missing_off
    # No tonal prediction is a scored miss, not missing end-time evidence.
    # A nonempty output with unknown Note Off retains the abstention policy.
    views = [score_view(document['case_id'], policy, expected, pitched, role='aggregate',
                        coverage=('none' if view == 'complete' and missing_off
                                  else 'exhaustive'),
                        view=view, device_role_labels=False, abstained=quarantine)
             for view in ('attack', 'attack20', 'complete')]
    metrics = csv_bytes('metrics', [row['metrics'] for row in views])
    score = {'schema': 'FM1-STEPPA-SCORE/1', 'case_id': document['case_id'],
             'corpus_sha256': seal_sha, 'receipt_sha256': receipt_sha, 'zip_sha256': receipt['result_sha256'],
             'policy_id': policy, 'metrics_csv_sha256': sha256(metrics).hexdigest(),
             'unscored': unscored, 'views': views, 'confidence': None, 'selection_status': 'BLOCKED_FOR_SELECTION'}
    output.mkdir()
    try:
        (output / 'metrics.csv').write_bytes(metrics)
        (output / 'evaluation.json').write_bytes(json_bytes(score))
    except OSError:
        shutil.rmtree(output)
        raise
    return score

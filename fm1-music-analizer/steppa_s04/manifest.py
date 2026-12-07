"""Seal and verify a single external render package without rewriting sources."""

from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from smf import read_smf
from wave_qa import compare_wav, file_sha, measure_markers

SCHEMA = 'FM1-STEPPA-S04-RENDER/1'
TOKEN = re.compile(r'[a-z][a-z0-9_-]{0,47}', re.ASCII)
SHA = re.compile(r'[a-f0-9]{64}', re.ASCII)
RECIPE_FIELDS = ('id', 'midi_sha256', 'provenance', 'renderer', 'buses', 'routing',
                 'preroll_frames', 'tail_frames', 'calibration')


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def read_json(path):
    def unique_object(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError('duplicate JSON key')
        return result

    def reject_constant(value):
        raise ValueError(f'nonfinite JSON value: {value}')

    return json.loads(path.read_bytes(), object_pairs_hook=unique_object, parse_constant=reject_constant)


def uint(value):
    return type(value) is int and value >= 0


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_recipe(recipe, midi):
    if not isinstance(recipe, dict) or set(recipe) != set(RECIPE_FIELDS):
        raise ValueError('recipe fields do not match S04 technical schema')
    if not isinstance(recipe['id'], str) or not TOKEN.fullmatch(recipe['id']):
        raise ValueError('invalid case id')
    if recipe['midi_sha256'] != midi['sha256']:
        raise ValueError('source SMF SHA-256 differs from recipe')
    provenance = recipe['provenance']
    if (not isinstance(provenance, dict) or provenance.get('source_kind') != 'own_smf'
            or not all(text(provenance.get(key)) for key in ('source', 'rights'))):
        raise ValueError('own_smf provenance, source and rights are required')
    renderer = recipe['renderer']
    if not isinstance(renderer, dict) or not all(
        text(renderer.get(key)) for key in ('name', 'version', 'environment', 'settings')
    ):
        raise ValueError('renderer identity and settings are required')
    artifacts = renderer.get('artifacts')
    if not isinstance(artifacts, dict) or not artifacts or any(
        not text(name) or not isinstance(digest, str) or not SHA.fullmatch(digest)
        for name, digest in artifacts.items()
    ):
        raise ValueError('renderer requires named artifacts with SHA-256')

    buses = recipe['buses']
    if (not isinstance(buses, dict) or buses.get('mix') != 'mix' or len(buses) < 2
            or any(not TOKEN.fullmatch(bus) or (bus != 'mix' and not text(role))
                   for bus, role in buses.items())):
        raise ValueError('declare mix and at least one named stem with a role')
    assignments = set()
    routes = recipe['routing']
    if not isinstance(routes, list):
        raise ValueError('routing must be a list')
    for route in routes:
        if not isinstance(route, dict) or set(route) != {'track', 'channel', 'bus', 'instrument'}:
            raise ValueError('routing requires track, channel, bus and instrument')
        track, channel, bus = route['track'], route['channel'], route['bus']
        if (not uint(track) or track >= len(midi['tracks']) or not uint(channel)
                or channel - 1 not in midi['tracks'][track]['channels_zero_based']
                or not isinstance(bus, str) or bus == 'mix' or bus not in buses
                or not text(route['instrument']) or (track, channel) in assignments):
            raise ValueError('invalid or duplicate track/channel route')
        assignments.add((track, channel))
    observed = {(row['track'], channel + 1) for row in midi['tracks'] for channel in row['channels_zero_based']}
    if assignments != observed:
        raise ValueError('routing must account for every observed track/channel')

    for field in ('preroll_frames', 'tail_frames'):
        if not uint(recipe[field]):
            raise ValueError(f'invalid {field}')
    cal = recipe['calibration']
    if not isinstance(cal, dict) or set(cal) != {
        'method', 'marker_frames', 'radius_frames', 'min_peak_fs', 'alignment_tolerance_frames'
    } or not text(cal['method']):
        raise ValueError('invalid calibration contract')
    radius, markers, peak = cal['radius_frames'], cal['marker_frames'], cal['min_peak_fs']
    if (not uint(radius) or not radius or not isinstance(markers, list) or len(markers) != 2
            or not all(uint(frame) for frame in markers) or markers[0] < radius
            or markers[1] - markers[0] <= 2 * radius or not uint(cal['alignment_tolerance_frames'])
            or type(peak) not in (int, float) or not math.isfinite(peak) or not 0 < peak <= 1):
        raise ValueError('invalid calibration windows or tolerance')


def measure_package(root):
    recipe_path = root / 'recipe.json'
    recipe = read_json(recipe_path)
    midi = read_smf(root / 'source.mid')
    validate_recipe(recipe, midi)
    cal = recipe['calibration']
    buses = {}
    geometry = None
    review = set()
    mix_offsets = None
    for bus in ['mix', *sorted(set(recipe['buses']) - {'mix'})]:
        repeats = [root / f'repeat{number}' for number in (1, 2)]
        wavs = compare_wav(*(folder / f'{bus}.wav' for folder in repeats))
        timing = wavs['sample_rate'], wavs['frames']
        if geometry is None:
            geometry = timing
        if timing != geometry:
            raise ValueError('mix and stems must share frame count and sample rate')
        if cal['alignment_tolerance_frames'] * 1000 > 2 * timing[0]:
            raise ValueError('alignment tolerance exceeds the S04 handoff ceiling of 2 ms')
        if recipe['preroll_frames'] + recipe['tail_frames'] >= timing[1]:
            raise ValueError('preroll and tail exhaust the rendered window')
        if not wavs['same_pcm']:
            review.add('nondeterministic_pcm')
        if any(repeat['rail_samples'] for repeat in wavs['repeats']):
            review.add('rail_samples')
        alignment = [measure_markers(folder / f'{bus}.sync.wav', timing[0], cal['marker_frames'],
                                     cal['radius_frames'], cal['min_peak_fs']) for folder in repeats]
        if all(row['status'] == 'measured' for row in alignment):
            offsets = [row['offset_frames'] for row in alignment]
            if bus == 'mix':
                mix_offsets = offsets
            tolerance = cal['alignment_tolerance_frames']
            repeat_deltas = [b - a for a, b in zip(*offsets, strict=True)]
            relative_to_mix = ([[a - b for a, b in zip(bus_row, mix_row, strict=True)]
                                for bus_row, mix_row in zip(offsets, mix_offsets, strict=True)]
                               if mix_offsets is not None else None)
            if (max(abs(delta) for delta in repeat_deltas) > tolerance
                    or any(abs(row['drift_frames']) > tolerance for row in alignment)
                    or (relative_to_mix and any(abs(value) > tolerance
                                               for row in relative_to_mix for value in row))):
                review.add('alignment_outside_tolerance')
        else:
            review.add('unresolved_alignment')
            repeat_deltas = relative_to_mix = None
        buses[bus] = {'role': recipe['buses'][bus], 'audio': wavs, 'calibration': alignment,
                      'repeat_delta_frames': repeat_deltas, 'relative_to_mix_frames': relative_to_mix}

    return {'schema': SCHEMA, 'recipe': recipe, 'recipe_sha256': file_sha(recipe_path), 'smf': midi,
            'buses': buses, 'technical_status': 'review_required' if review else 'checks_passed',
            'review_reasons': sorted(review)}


def seal(root):
    destination = root / 'manifest.json'
    data = json_bytes(measure_package(root))
    staged = None
    try:
        with NamedTemporaryFile(dir=root, delete=False) as stream:
            staged = Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(staged, destination)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
    return sha256(data).hexdigest()


def verify(root, expected_sha):
    data = (root / 'manifest.json').read_bytes()
    if sha256(data).hexdigest() != expected_sha:
        raise ValueError('manifest SHA-256 mismatch')
    measured = measure_package(root)
    if json_bytes(measured) != data:
        raise ValueError('package no longer matches sealed manifest')
    return measured

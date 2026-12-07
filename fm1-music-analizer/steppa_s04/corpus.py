"""Scientific contract fm1-steppa-corpus/1.0.0, independent of the inference service."""

from hashlib import sha256
import re

from admission import permissions, require_purpose, session_attested, verify_trace
from manifest import SHA, asset_path, json_bytes, parse_json, read_json, text, verify
from references import CSV_FIELDS, ROLES, TONAL, command_tables, csv_bytes
from wave_qa import file_sha, pcm_file_facts

SCHEMA_VERSION = '1.0.0'
POLICY = 'steppa-s04-v1'
IDENTIFIER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', re.ASCII)
SPEC_FIELDS = {'case_id', 'split', 'source_kind', 'group_id', 'source_revision', 'profile_id',
               'evidence_ids', 'routes', 'acoustic', 'split_seal_ref', 'prior_bank_refs'}
ROUTE_FIELDS = {'route_id', 'track_index', 'channel', 'role', 'bus', 'patch_ref', 'ref_scope'}
ACOUSTIC_LABELS = {'realized_attack', 'release', 'echo', 'modulation', 'internal_retrigger',
                   'voice_stolen', 'ambiguous'}


def identifier(value):
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def read_spec(root):
    spec = read_json(asset_path(root, 'case.json'))
    if not isinstance(spec, dict) or set(spec) != SPEC_FIELDS:
        raise ValueError('invalid scientific case specification')
    if spec['split'] == 'holdout':
        raise ValueError('holdout is outside S04 engineering')
    if spec['split'] not in ('development', 'validation') or spec['source_kind'] not in (
        'own_smf', 'maker_aux', 'stems_aux'
    ):
        raise ValueError('invalid split or source kind')
    if any(not identifier(spec[key]) for key in ('case_id', 'group_id', 'profile_id')):
        raise ValueError('invalid scientific case, group or profile identity')
    if not text(spec['source_revision']) or (spec['split_seal_ref'] is not None and not text(spec['split_seal_ref'])):
        raise ValueError('invalid source or split evidence reference')
    for field in ('evidence_ids', 'prior_bank_refs'):
        if (not isinstance(spec[field], list) or not all(text(item) for item in spec[field])
                or len(set(spec[field])) != len(spec[field])):
            raise ValueError('invalid or duplicate evidence references')
    if not isinstance(spec['routes'], list) or not isinstance(spec['acoustic'], list):
        raise ValueError('scientific routes and acoustic rows must be arrays')
    return spec


def route_key(route):
    return route['track_index'], route['channel'], route['role']


def routes_for(spec, recipe):
    routes, ids = spec['routes'], set()
    technical = {(row['track'], row['channel'], row['bus']): row for row in recipe['routing']}
    found, assignments = set(), {}
    for route in routes:
        if not isinstance(route, dict) or set(route) != ROUTE_FIELDS:
            raise ValueError('invalid scientific route')
        track, channel, role = route_key(route)
        bus = route['bus']
        if (type(track) is not int or type(channel) is not int or not identifier(route['route_id'])
                or route['route_id'] in ids or not isinstance(role, str) or role not in ROLES
                or route['ref_scope'] not in ('exhaustive', 'partial', 'none')
                or not isinstance(bus, str)):
            raise ValueError('BLOCKED_ROUTING: invalid scientific route fields')
        key = (track, channel, bus)
        if key in found or key not in technical or route['patch_ref'] != technical[key]['instrument']:
            raise ValueError('BLOCKED_ROUTING: scientific and technical route differ')
        identity = role, route['ref_scope'], route['patch_ref']
        if assignments.setdefault((track, channel), identity) != identity:
            raise ValueError('BLOCKED_ROUTING: a duplicated track/channel must retain one role and reference')
        ids.add(route['route_id'])
        found.add(key)
    if found != set(technical):
        raise ValueError('BLOCKED_ROUTING: missing scientific routes')
    return routes


def coverage_for(routes):
    coverage = {}
    for route in routes:
        role, scope = route['role'], route['ref_scope']
        if role in coverage and coverage[role] != scope:
            scope = 'partial'
        coverage[role] = scope
    return dict(sorted(coverage.items()))


def asset(root, asset_id, kind, relpath, origin_ref):
    path = asset_path(root, relpath)
    return {'asset_id': asset_id, 'kind': kind, 'relpath': relpath, 'bytes': path.stat().st_size,
            'sha256': file_sha(path), 'origin_ref': origin_ref}


def file_inventory(root, technical, include_trace):
    items = [asset(root, 'spec', 'case_spec', 'case.json', 'case author'),
             asset(root, 'technical', 'technical_manifest', 'manifest.json', 'S04 technical seal'),
             asset(root, 'recipe', 'render_recipe', 'recipe.json', 'render recipe'),
             asset(root, 'smf', 'smf_original', 'source.mid', 'source revision')]
    if include_trace:
        items.append(asset(root, 'trace', 'host_trace', 'host-trace.json', 'renderer session trace'))
    items.extend(asset(root, f'component-{index}', 'renderer_component', relative, 'renderer recipe')
                 for index, relative in enumerate(sorted(technical['renderer_evidence']['components']))
                 if technical['renderer_evidence']['components'][relative]['observed_sha256'] is not None)
    for bus, measured in sorted(technical['buses'].items()):
        audio = measured['audio']
        for index, repeat in enumerate(audio['repeats']):
            render_id = f'repeat{index + 1}'
            kind = 'mix' if bus == 'mix' else 'wet' if measured['role'].endswith('_wet') else 'dry'
            latency = measured['calibration'][index].get('offset_frames', [None])[0]
            clip = repeat['rail_samples']
            item = asset(root, f'{render_id}-{bus}', kind, f'{render_id}/{bus}.wav', 'renderer output')
            if item['sha256'] != repeat['wav_sha256']:
                raise ValueError('WAV changed after technical verification')
            item.update(render_id=render_id, role=measured['role'], sample_rate_hz=audio['sample_rate'],
                        channels=audio['channels'], bits=audio['bits'], encoding='signed_pcm_le',
                        frames=audio['frames'], pcm_sha256=repeat['pcm_sha256'], latency_samples=latency,
                        tail_frames=technical['recipe']['tail_frames'], clip_samples=clip)
            items.append(item)
            sync = asset(root, f'{render_id}-{bus}-sync', 'calibration',
                         f'{render_id}/{bus}.sync.wav', 'reference calibration')
            if sync['sha256'] != measured['calibration'][index]['wav_sha256']:
                raise ValueError('calibration changed after technical verification')
            sync.update(render_id=render_id, role=measured['role'], latency_samples=latency,
                        tail_frames=0, **pcm_file_facts(asset_path(root, sync['relpath'])))
            items.append(sync)
    return items


def acoustic_table(spec, notes, assets, routes):
    route_ids = {row['route_id']: route_key(row) for row in routes}
    note_routes = {row['note_id']: row['route_id'] for row in notes}
    inventory = {row['asset_id'] for row in assets}
    audio = {row['render_id']: row['frames'] for row in assets if row['kind'] == 'mix'}
    seen = set()
    expected = set(CSV_FIELDS['acoustic'].split(','))
    for row in spec['acoustic']:
        if not isinstance(row, dict) or set(row) != expected:
            raise ValueError('invalid acoustic CSV row')
        parent, start, end = row['parent_note_id'], row['onset_frame'], row['end_frame']
        render = row['render_id']
        if (row['case_id'] != spec['case_id'] or not identifier(row['acoustic_id'])
                or row['acoustic_id'] in seen or row['route_id'] not in route_ids or render not in audio
                or (parent is not None and route_ids.get(note_routes.get(parent)) != route_ids[row['route_id']])
                or row['label'] not in ACOUSTIC_LABELS or row['evidence_id'] not in inventory
                or row['certainty'] not in ('verified', 'ambiguous', 'unobservable')
                or any(frame is not None and (type(frame) is not int or not 0 <= frame <= audio[render])
                       for frame in (start, end))
                or (start is not None and end is not None and end < start)
                or (row['certainty'] == 'verified' and start is None)):
            raise ValueError('invalid acoustic reference, interval or foreign key')
        seen.add(row['acoustic_id'])
    return spec['acoustic']


def timing_for(technical, accredited, trace):
    midi = technical['smf']
    mix = technical['buses']['mix']['calibration'][0]
    offset = (trace['runs'][0]['captures']['mix']['latency_frames']
              if accredited else mix.get('offset_frames', [None])[0])
    tempos = [{k: row[k] for k in ('tick', 'us_per_quarter')} for row in midi['tempo_map']]
    meters = [{'tick': event['tick'], 'numerator': event['message']['numerator'],
               'denominator': event['message']['denominator']}
              for track in midi['tracks'] for event in track['events']
              if event['message']['type'] == 'time_signature']
    return {'smf_type': midi['format'], 'ppq': midi['ppq'], 'time_zero_asset_id': 'repeat1-mix',
            'tempo_source': midi['tempo_source'], 'tempos': tempos, 'meters': meters, 'filename_bpm': None,
            'host_tempos': tempos if accredited else [],
            'audio_origin_samples': None if offset is None else technical['recipe']['preroll_frames'] + offset,
            'calibration_asset_id': 'repeat1-mix-sync'}


def render_rows(technical, trace, accredited):
    recipe = technical['recipe']
    renderer = recipe['renderer']
    platform = trace['platform'] if accredited else renderer['environment']
    engine_sha = trace['components'][trace['roles']['host']] if accredited else None
    return [{'render_id': name, 'repeat_group': recipe['id'], 'engine': renderer['name'],
             'engine_version': renderer['version'], 'engine_sha256': engine_sha, 'host': renderer['name'],
             'host_version': renderer['version'], 'platform': platform,
             'render_mode': 'offline_attested' if accredited else 'diagnostic_unattested',
             'options_ref': 'recipe', 'preroll_frames': recipe['preroll_frames'],
             'source_reset_id': trace['runs'][index]['reset_id'] if accredited else None,
             'route_trace_ref': 'trace' if accredited else None}
            for index, name in enumerate(('repeat1', 'repeat2'))]


def make_document(spec, assets, decisions, reasons, timing, routes, renders, *, synthetic):
    source_kind = spec['source_kind']
    status = 'blocked' if reasons else 'ready'
    if synthetic and not any(reason.startswith('technical:') for reason in reasons):
        status = 'diagnostic'
    return {'schema_version': SCHEMA_VERSION, 'case_id': spec['case_id'], 'split': spec['split'],
            'source_kind': source_kind, 'admission': status, 'reasons': sorted(reasons),
            'group_id': spec['group_id'], 'source_revision': spec['source_revision'],
            'profile_id': spec['profile_id'], 'evidence_ids': spec['evidence_ids'],
            'permissions': decisions, 'assets': assets, 'timing': timing, 'routes': routes, 'renders': renders,
            'metadata_mask': {'profile_id': spec['profile_id'],
                              'status': 'blocked' if source_kind == 'maker_aux' else 'not_applicable',
                              'event_ids': [], 'evidence_refs': []},
            'evaluation': {'policy_id': POLICY, 'scoring_version': '1.0.0',
                           'tolerances_ref': 'HANDOFF #144 section 3',
                           'prior_bank_refs': spec['prior_bank_refs'], 'split_seal_ref': spec['split_seal_ref'],
                           'coverage_by_role': coverage_for(routes),
                           'confidence': None, 'selection_status': 'BLOCKED_FOR_SELECTION'}}


def project(root, technical_sha, registry=None):
    spec = read_spec(root)
    if spec['source_kind'] in ('maker_aux', 'stems_aux'):
        # No plugin or proprietary asset is opened in an unqualified profile.
        code = 'BLOCKED_METADATA' if spec['source_kind'] == 'maker_aux' else 'BLOCKED_STEMS_SAMPLE'
        if spec['routes'] or spec['acoustic']:
            raise ValueError('blocked profiles cannot declare scored routes or acoustic rows')
        timing = dict.fromkeys(('smf_type', 'ppq', 'time_zero_asset_id', 'filename_bpm',
                                'audio_origin_samples', 'calibration_asset_id'))
        timing.update(tempo_source='unavailable', tempos=[], meters=[], host_tempos=[])
        doc = make_document(spec, [], [], {code}, timing, [], [], synthetic=False)
        return doc, {kind: csv_bytes(kind, []) for kind in CSV_FIELDS}
    if not isinstance(technical_sha, str) or not SHA.fullmatch(technical_sha):
        raise ValueError('SHA-256 of the technical seal is required for own_smf')
    tech = verify(root, technical_sha)
    if spec['case_id'] != tech['recipe']['id']:
        raise ValueError('scientific case ID differs from technical seal')
    routes = routes_for(spec, tech['recipe'])
    events, notes = command_tables(spec['case_id'], tech['smf'], routes)
    trace_path = asset_path(root, 'host-trace.json')
    assets = file_inventory(root, tech, trace_path.is_file())
    acoustic = acoustic_table(spec, notes, assets, routes)
    rows = {'events': events, 'notes': notes, 'acoustic': acoustic, 'mask': [], 'metrics': []}
    tables = {kind: csv_bytes(kind, values) for kind, values in rows.items()}
    for kind, data in tables.items():
        assets.append({'asset_id': kind, 'kind': kind, 'relpath': f'{kind}.csv', 'bytes': len(data),
                       'sha256': sha256(data).hexdigest(), 'origin_ref': 'scientific projection'})
    unique_inventory(assets)

    synthetic = spec['profile_id'] == 's04-synthetic-control'
    decisions = permissions(spec['case_id'], assets, registry)
    reasons = {'technical:' + issue for issue in tech['review_reasons']}
    try:
        require_purpose(assets, decisions, 'internal_eval')
    except ValueError:
        reasons.add('BLOCKED_RIGHTS')
    accredited = False
    trace = None
    trace_row = next((row for row in assets if row['asset_id'] == 'trace'), None)
    spec_sha = next(row['sha256'] for row in assets if row['asset_id'] == 'spec')
    if (trace_row and not synthetic and technical_sha
            and session_attested(registry, spec['case_id'], technical_sha, spec_sha, trace_row['sha256'])
            and 'BLOCKED_RIGHTS' not in reasons):
        trace = read_json(trace_path)
        try:
            verify_trace(root, tech, routes, trace)
            accredited = True
        except ValueError as error:
            reasons.add(str(error).split(':', 1)[0])
    else:
        reasons.add('BLOCKED_HOST')
    if not accredited and tech['smf']['tempo_source'] != 'smf_explicit':
        reasons.add('BLOCKED_TIMING')
    if not spec['split_seal_ref']:
        reasons.add('BLOCKED_SPLIT')
    coverage = coverage_for(routes)
    if (not any(coverage.get(role) in ('partial', 'exhaustive') for role in TONAL | {'drums'})
            or coverage.get('unresolved') not in (None, 'none')):
        reasons.add('BLOCKED_ROUTING')
    paired_off_ids = {note['off_event_id'] for note in notes}
    if any(row['class'] == 'musical' and row['kind'] in ('note_off', 'note_on0')
           and row['event_id'] not in paired_off_ids for row in events):
        # The CSVs retain the precise events for diagnosis. A disputed same-
        # channel ordering needs an independently resolved delivery profile.
        reasons.add('BLOCKED_NOTE_PAIRING')
    if any(row['pair_status'] != 'paired' and row['role'] in TONAL | {'drums'} for row in notes):
        reasons.add('BLOCKED_NOTE_PAIRING')
    doc = make_document(spec, assets, decisions, reasons, timing_for(tech, accredited, trace), routes,
                        render_rows(tech, trace, accredited), synthetic=synthetic)
    return doc, tables


def unique_inventory(assets):
    if (not isinstance(assets, list) or any(
        not isinstance(row, dict) or not identifier(row.get('asset_id'))
        or not isinstance(row.get('relpath'), str) or not isinstance(row.get('sha256'), str)
        or not SHA.fullmatch(row['sha256']) or type(row.get('bytes')) is not int or row['bytes'] < 0
        for row in assets
    )):
        raise ValueError('invalid asset inventory')
    if (len({row['asset_id'] for row in assets}) != len(assets)
            or len({row['relpath'].casefold() for row in assets}) != len(assets)):
        raise ValueError('duplicate asset identity or portable path')


def seal_corpus(root, technical_sha, registry=None):
    doc, tables = project(root, technical_sha, registry)
    files = {f'{kind}.csv': data for kind, data in tables.items()}
    data = json_bytes(doc)
    files['corpus.json'] = data
    created = []
    try:
        for name, value in files.items():
            destination = root / name
            with destination.open('xb') as stream:
                created.append(destination)
                stream.write(value)
    except OSError:
        for path in created:
            path.unlink()
        raise
    return sha256(data).hexdigest()


def verify_corpus(root, expected_sha, registry=None, *, real=False):
    data = asset_path(root, 'corpus.json').read_bytes()
    if sha256(data).hexdigest() != expected_sha:
        raise ValueError('scientific manifest SHA-256 mismatch')
    document = parse_json(data)
    if not isinstance(document, dict) or document.get('schema_version') != SCHEMA_VERSION:
        raise ValueError('invalid scientific manifest version')
    if document.get('split') == 'holdout':
        raise ValueError('holdout is outside S04 engineering')
    assets = document.get('assets')
    unique_inventory(assets)
    if real:
        require_purpose(assets, permissions(document.get('case_id'), assets, registry), 'internal_eval')
        if document.get('admission') != 'ready' or document.get('source_kind') != 'own_smf':
            raise ValueError('scientific admission is not ready')
    for item in assets:
        path = asset_path(root, item['relpath'])
        if path.stat().st_size != item['bytes'] or file_sha(path) != item['sha256']:
            raise ValueError(f'asset SHA-256 or size mismatch: {item["asset_id"]}')
    paths = {row['relpath'] for row in assets} | {'corpus.json', *(f'{name}.csv' for name in CSV_FIELDS)}
    if not assets:
        paths.add('case.json')
    actual = {file.relative_to(root).as_posix() for file in root.rglob('*') if file.is_file()}
    if paths != actual:
        raise ValueError('unreferenced or missing scientific package files')
    seal = next((row['sha256'] for row in assets if row['asset_id'] == 'technical'), None)
    measured, tables = project(root, seal, registry)
    if data != json_bytes(measured) or any(
        asset_path(root, f'{name}.csv').read_bytes() != content for name, content in tables.items()
    ):
        raise ValueError('scientific manifest or CSV projection differs')
    if real and measured['admission'] != 'ready':
        raise ValueError('scientific admission is not ready')
    return measured

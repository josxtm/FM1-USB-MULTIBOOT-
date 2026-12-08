"""Approval data must come from an independently trusted registry digest."""

from datetime import datetime
from hashlib import sha256

from manifest import SHA, asset_path, in_render_window, parse_json, routed_events, text
from wave_qa import pcm_anchor

REGISTRY_SCHEMA = 'FM1-STEPPA-APPROVALS/1'
PURPOSES = {'local_diagnostic', 'internal_eval', 'training', 'distribution', 'commercial'}
GRANT_FIELDS = {'case_id', 'asset_id', 'sha256', 'purpose', 'decision', 'authority_ref', 'evidence_ref', 'checked_utc'}


def approvals(path, expected_sha):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected_sha:
        raise ValueError('BLOCKED_RIGHTS: trusted registry SHA-256 mismatch')
    registry = parse_json(raw)
    if (not isinstance(registry, dict) or set(registry) != {'schema', 'grants', 'sessions'}
            or registry['schema'] != REGISTRY_SCHEMA
            or not isinstance(registry['grants'], list) or not isinstance(registry['sessions'], list)):
        raise ValueError('invalid approval registry')
    for grant in registry['grants']:
        if (not isinstance(grant, dict) or set(grant) != GRANT_FIELDS
                or not isinstance(grant['sha256'], str) or not SHA.fullmatch(grant['sha256'])
                or grant['purpose'] not in PURPOSES or grant['decision'] not in ('allowed', 'denied', 'unknown')
                or not all(text(grant[key]) for key in ('case_id', 'asset_id', 'authority_ref', 'evidence_ref', 'checked_utc'))):
            raise ValueError('invalid approval entry')
        date = datetime.fromisoformat(grant['checked_utc'])
        if not grant['checked_utc'].endswith('Z') or date.utcoffset().total_seconds() != 0:
            raise ValueError('approval date must be UTC')
    for session in registry['sessions']:
        if (not isinstance(session, dict)
                or set(session) != {'case_id', 'technical_sha256', 'spec_sha256', 'trace_sha256', 'evidence_ref'}
                or not all(text(session[field]) for field in ('case_id', 'evidence_ref'))
                or not all(isinstance(session[field], str) and SHA.fullmatch(session[field])
                           for field in ('technical_sha256', 'spec_sha256', 'trace_sha256'))):
            raise ValueError('invalid session attestation')
    return registry


def permissions(case_id, assets, registry):
    """Project decisions per concrete asset and purpose. A conflict fails closed."""
    result = []
    grants = {}
    for entry in registry['grants'] if registry else ():
        key = entry['case_id'], entry['asset_id'], entry['sha256'], entry['purpose']
        grants.setdefault(key, []).append(entry)
    for asset in assets:
        for purpose in sorted(PURPOSES):
            candidates = grants.get((case_id, asset['asset_id'], asset['sha256'], purpose), [])
            if candidates:
                # A denial wins over unknown and allowance, including in overlapping grants.
                row = min(candidates, key=lambda x: ('denied', 'unknown', 'allowed').index(x['decision']))
                result.append({k: row[k] for k in GRANT_FIELDS - {'sha256', 'case_id'}} | {'asset_id': asset['asset_id']})
            else:
                result.append({'asset_id': asset['asset_id'], 'purpose': purpose,
                               'decision': 'unknown', 'authority_ref': None,
                               'evidence_ref': None, 'checked_utc': None})
    return result


def require_purpose(assets, decisions, purpose):
    approved = {row['asset_id'] for row in decisions
                if row['purpose'] == purpose and row['decision'] == 'allowed'}
    if approved != {asset['asset_id'] for asset in assets}:
        raise ValueError(f'BLOCKED_RIGHTS: {purpose} must be positively approved for each asset')


def session_attested(registry, case_id, technical_sha, spec_sha, trace_sha):
    if not registry:
        return False
    return any((row['case_id'], row['technical_sha256'], row['spec_sha256'], row['trace_sha256'])
               == (case_id, technical_sha, spec_sha, trace_sha) for row in registry['sessions'])


def expected_trace_events(midi):
    return [dict(event_id=event['event_id'], tick=event['tick'], status_hex=event['status_hex'],
                 data_hex=event['data_hex'])
            for track in midi['tracks'] for event in track['events'] if 'channel' in event['message']]


def check_audio_trace(root, tech, index, captures, by_bus):
    if not isinstance(captures, dict) or set(captures) != set(tech['buses']):
        raise ValueError('BLOCKED_ROUTING: capture buses differ')
    quiet = set(tech['recipe'].get('activity', {}).get('quiet_buses', {}))
    for bus, capture in captures.items():
        audio = tech['buses'][bus]
        qa = audio['audio']
        wav = qa['repeats'][index]
        sync = audio['calibration'][index]
        frames = qa['frames']
        required = {'wav_sha256', 'pcm_sha256', 'calibration_sha256', 'pdc_frames', 'latency_frames', 'anchors'}
        if not isinstance(capture, dict) or set(capture) != required:
            raise ValueError('BLOCKED_ALIGNMENT: incomplete capture')
        latency = capture['latency_frames']
        if (capture['wav_sha256'] != wav['wav_sha256'] or capture['pcm_sha256'] != wav['pcm_sha256']
                or capture['calibration_sha256'] != sync['wav_sha256']
                or type(latency) is not int or type(capture['pdc_frames']) is not int
                or sync['status'] != 'measured'
                or any(abs(offset - latency) * 1000 > 2 * qa['sample_rate'] for offset in sync['offset_frames'])):
            raise ValueError('BLOCKED_ALIGNMENT: capture or calibration disagrees with host trace')
        origin = tech['recipe']['preroll_frames'] + latency
        tail = frames - tech['recipe']['tail_frames']
        if not 0 <= origin < tail or any(
            not in_render_window(event, origin, tail, qa['sample_rate']) for event in by_bus[bus]
        ):
            raise ValueError('BLOCKED_ALIGNMENT: reference exceeds the attested musical window')
        anchors = capture['anchors']
        if bus in quiet:
            if anchors != [] or wav['first_active_frame'] is not None:
                raise ValueError('BLOCKED_ALIGNMENT: invalid silent capture')
            continue
        if not isinstance(anchors, list) or len(anchors) != 2:
            raise ValueError('BLOCKED_ALIGNMENT: need independent start/end audio anchors')
        previous = -1
        first_active, last_active = wav['first_active_frame'], wav['last_active_frame']
        if first_active is None or last_active is None:
            raise ValueError('BLOCKED_ALIGNMENT: no active audio for anchors')
        midpoint = (first_active + last_active) // 2
        for ordinal, anchor in enumerate(anchors):
            if not isinstance(anchor, dict) or set(anchor) != {'frame', 'frames', 'pcm_sha256'}:
                raise ValueError('BLOCKED_ALIGNMENT: invalid audio anchor')
            first, count = anchor['frame'], anchor['frames']
            if (type(first) is not int or type(count) is not int or first <= previous
                    or first + count > frames
                    or (ordinal == 0 and not first_active <= first < midpoint)
                    or (ordinal == 1 and not midpoint <= first <= last_active)
                    or pcm_anchor(asset_path(root, f'repeat{index + 1}/{bus}.wav'), first, count)
                    != anchor['pcm_sha256']):
                raise ValueError('BLOCKED_ALIGNMENT: independent audio anchor differs')
            previous = first + count - 1


def verify_trace(root, tech, routes, trace):
    recipe = tech['recipe']
    boot = {'schema', 'platform', 'offline', 'host', 'host_version', 'source_sha256',
            'recipe_sha256', 'components', 'roles', 'runs'}
    if (not isinstance(trace, dict) or set(trace) != boot
            or trace['schema'] != 'FM1-STEPPA-HOST-TRACE/1' or trace['platform'] != 'Windows x86-64'
            or trace['offline'] is not True or trace['host'] != recipe['renderer']['name']
            or trace['host_version'] != recipe['renderer']['version']
            or trace['source_sha256'] != tech['smf']['sha256']
            or trace['recipe_sha256'] != tech['recipe_sha256']):
        raise ValueError('BLOCKED_HOST: trace identity does not match the declared session')
    observed = tech['renderer_evidence']['components']
    if (not observed or any(not row['match'] for row in observed.values())
            or trace['components'] != {path: row['observed_sha256'] for path, row in observed.items()}):
        raise ValueError('BLOCKED_HOST: renderer component bytes do not match trace')
    roles = trace['roles']
    if (not isinstance(roles, dict) or not {'host', 'plugin', 'state'} <= roles.keys()
            or any(not isinstance(path, str) or path not in observed for path in roles.values())
            or len(set(roles.values())) != len(roles)):
        raise ValueError('BLOCKED_HOST: host, plugin and state need distinct verified assets')

    tempos = [{k: row[k] for k in ('tick', 'us_per_quarter')} for row in tech['smf']['tempo_map']]
    expected = expected_trace_events(tech['smf'])
    by_bus = routed_events(tech['smf'], recipe)
    runs = trace['runs']
    if not isinstance(runs, list) or len(runs) != 2:
        raise ValueError('BLOCKED_HOST: two reset runs are required')
    fields = {'render_id', 'reset_id', 'tempo_map', 'routes', 'events', 'preroll_frames',
              'tail_frames', 'captures'}
    seen_resets = set()
    for index, run in enumerate(runs):
        if (not isinstance(run, dict) or set(run) != fields or run['render_id'] != f'repeat{index + 1}'
                or not text(run['reset_id']) or run['reset_id'] in seen_resets
                or run['preroll_frames'] != recipe['preroll_frames'] or run['tail_frames'] != recipe['tail_frames']):
            raise ValueError('BLOCKED_HOST: reset, pre-roll or tail differs')
        seen_resets.add(run['reset_id'])
        if run['tempo_map'] != tempos:
            raise ValueError('BLOCKED_TIMING: trace tempo map differs from SMF')
        if run['routes'] != routes:
            raise ValueError('BLOCKED_ROUTING: traced route differs from the scientific routes')
        # Require an exact delivery trace for this supported PPQ profile. Array
        # order at each tick uses track/ordinal as a frozen delivery declaration.
        ordered = sorted(expected, key=lambda e: e['tick'])
        if run['events'] != ordered:
            raise ValueError('BLOCKED_TIMING: delivered event bytes or order differ')
        check_audio_trace(root, tech, index, run['captures'], by_bus)

    # Each run may be inside the local sync tolerance but on opposite sides
    # of the mark; enforce the inter-run ceiling independently, per bus.
    for bus, first in runs[0]['captures'].items():
        second = runs[1]['captures'][bus]
        rate = tech['buses'][bus]['audio']['sample_rate']
        if abs(second['latency_frames'] - first['latency_frames']) * 1000 > 2 * rate:
            raise ValueError(f'BLOCKED_ALIGNMENT: attested latency differs between runs ({bus})')
        if second['pdc_frames'] != first['pdc_frames']:
            raise ValueError(f'BLOCKED_ALIGNMENT: PDC differs between runs ({bus})')

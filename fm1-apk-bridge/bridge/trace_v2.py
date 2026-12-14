"""Offline structural validation; does not authenticate capture or authorize I/O."""
import json
from contract import ContractError, TRACE_FIELDS, validate_trace

SOURCES = {'SYNTHETIC': 'fixture', 'REAL_APK_QA': 'qa_capture',
           'REAL_APK_VIRTUAL': 'android_virtual', 'REAL_USB': 'usb'}
FIELDS = TRACE_FIELDS | {'transport', 'clock_id'}

def validate_v2(event):
    if not isinstance(event, dict) or set(event) != FIELDS:
        raise ContractError('fields')
    if event['schema'] != 'FAB_TRACE_V2':
        raise ContractError('schema')
    source = event['source']
    if not isinstance(source, str) or source not in SOURCES or event['transport'] != SOURCES[source]:
        raise ContractError('provenance_transport')
    clock = event['clock_id']
    if not isinstance(clock, str) or not clock.strip() or len(clock) > 128:
        raise ContractError('clock_id')
    # Reuse V1 field constraints without modifying original event or claiming USB.
    legacy = {key: event[key] for key in TRACE_FIELDS}
    legacy.update(schema='FAB_TRACE_V1', source='SYNTHETIC')
    validate_trace(legacy)
    return dict(event)

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError('duplicate_json_key')
        result[key] = value
    return result

def read_session(lines, *, run_id, session_id, routes, max_events=64):
    """One session, explicit allowed (device_id, port) routes; no dispatch."""
    if type(max_events) is not int or not 1 <= max_events <= 100000:
        raise ContractError('quota')
    result, clocks = [], {}
    previous = -1
    source = None
    for line in lines:
        if len(result) >= max_events:
            raise ContractError('quota_exceeded')
        if not isinstance(line, str) or len(line) > 16384:
            raise ContractError('line_limit')
        try:
            event = validate_v2(json.loads(line, object_pairs_hook=_unique_pairs))
        except (ValueError, TypeError, RecursionError) as exc:
            raise ContractError('invalid_trace') from exc
        if (event['run_id'], event['session_id']) != (run_id, session_id):
            raise ContractError('session_mismatch')
        if (event['device_id'], event['port']) not in routes:
            raise ContractError('route_not_allowed')
        if event['seq'] <= previous:
            raise ContractError('sequence')
        if source is not None and event['source'] != source:
            raise ContractError('mixed_provenance')
        clock = event['clock_id']
        if event['mono_ns'] < clocks.get(clock, 0):
            raise ContractError('clock_regression')
        previous, source = event['seq'], event['source']
        clocks[clock] = event['mono_ns']
        result.append(event)
    return result

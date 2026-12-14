"""FM1 internal test contract v1. Planning only: never launches an engine."""
import argparse
import hashlib
import json
import re
from pathlib import Path

SCHEMA = 'fm1.emulator.test/v1'
NATIVE = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
V15 = 'db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a'
FELUCCA = 'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe'
TETHER = '3fbd019be5619e9498a149a38137df98323ea4e66143acdff24cde44e4d274f7'


def profile(mode, engine, subject, kind, adapter, caps, evidence):
    return dict(mode=mode, engine_sha256=engine, subject_sha256=subject,
                subject_kind=kind, adapter=adapter, capabilities=tuple(caps.split()),
                prior_evidence=evidence)


KIT_SHA256 = '73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1'
WASM_CAPS = 'lcd.rgb565.native audio.tap.f32le panel.input midi.virtual.input flash.roundtrip boot.observed'
WASM_MODES = {'HOST_WASM','FULL_SYSTEM_WASM'}

PROFILES = {
    'native-felucca-184': profile('FULL_SYSTEM', NATIVE, FELUCCA, 'FWSC', 'native-shot',
        'lcd.ppm usb.audio.in.s16le usb.midi.host_to_device usb.sysex.read', '#226'),
    'native-v15': profile('FULL_SYSTEM', NATIVE, V15, 'FWSC', 'native-shot-pending',
        'lcd.rgb565.derived audio.tap.s16le usb.midi.bidirectional', '#225'),
    'native-tether-12': profile('FULL_SYSTEM', NATIVE, TETHER, 'FWSC', 'native-shot-pending',
        'lcd.ppm usb.audio.in.s16le usb.sysex.hello', '#225'),
}
for name, sha in (
    ('workbench-v14', 'a62ea3c162750815e8b18b5760ba24c4b5e12fdcd690ce69c038c3c76f3c9b80'),
    ('sloop-wasm', '51e59fe254602733d2fce4b78a3464351997026db0a4004a27bcbde7e2f7373f'),
    ('felucca-wasm', 'b6918fca8fa30bb70bb2038f6aeed3f586f74e169f0a8b49c4dd0467a8d2a5c2'),
):
    PROFILES[name] = profile('HOST_WASM', sha, sha, 'APP_WASM', 'wasm-kit-v1',
        WASM_CAPS, '#225')
PROFILES['pocket-v15'] = profile('FULL_SYSTEM_WASM',
    '2c98fd12edb681eaae08924107b7a844b3b2c7e70916ebc25e8f407ec54bfd87', V15,
    'FWSC', 'pocket-interpreter-v1', WASM_CAPS + ' lcd.frame', '#225')

FIELDS = {'schema', 'profile', 'mode', 'engine_sha256', 'subject_sha256', 'subject_kind',
          'duration_ms', 'capabilities', 'events'}


def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def plan(request):
    if not isinstance(request, dict) or set(request) != FIELDS or request['schema'] != SCHEMA:
        raise ValueError('invalid request fields or schema')
    name = request['profile']
    if not isinstance(name, str) or name not in PROFILES:
        raise ValueError('unknown profile; no automatic fallback')
    p = PROFILES[name]
    for key in ('mode', 'engine_sha256', 'subject_sha256', 'subject_kind'):
        if request[key] != p[key]:
            raise ValueError('identity or mode mismatch: ' + key)
    duration = request['duration_ms']
    if not integer(duration, 100, 10000):
        raise ValueError('duration outside supported limits')
    caps = request['capabilities']
    if not isinstance(caps, list) or not caps or any(not isinstance(c, str) or c not in p['capabilities'] for c in caps) or len(set(caps)) != len(caps):
        raise ValueError('unsupported or duplicate capability')
    events = request['events']
    if not isinstance(events, list) or len(events) > 64:
        raise ValueError('event quota exceeded')
    last = -1
    for e in events:
        if not isinstance(e, dict):
            raise ValueError('invalid event fields')
        t, kind = e.get('at_ms'), e.get('type')
        if not integer(t, 0, duration - 1) or t < last:
            raise ValueError('invalid event time or ordering')
        if kind in ('note_on', 'note_off'):
            if set(e) != {'at_ms', 'type', 'channel', 'note', 'velocity'}:
                raise ValueError('invalid MIDI event fields')
            if not integer(e['channel'], 1, 16) or not integer(e['note'], 0, 127):
                raise ValueError('invalid MIDI event')
            if not integer(e['velocity'], 1 if kind == 'note_on' else 0, 127):
                raise ValueError('invalid velocity')
        elif p['mode'] in WASM_MODES and kind in ('button', 'key', 'encoder'):
            value_key = 'delta' if kind == 'encoder' else 'down'
            if set(e) != {'at_ms', 'type', 'index', value_key} or not integer(e['index'], 0, {'button':13,'key':26,'encoder':6}[kind]):
                raise ValueError('invalid panel event fields')
            if kind == 'encoder':
                if not integer(e['delta'], -32, 32) or e['delta'] == 0:
                    raise ValueError('invalid encoder delta')
            elif type(e['down']) is not bool:
                raise ValueError('expected boolean key state')
        else:
            raise ValueError('unsupported event type')
        last = t
    return {'schema': SCHEMA, 'status': 'PLANNED_NOT_EXECUTED', 'request_sha256': hashlib.sha256(canonical(request)).hexdigest(),
            'profile': name, 'adapter': p['adapter'], 'mode': p['mode'], 'prior_evidence': p['prior_evidence'],
            'capabilities': {c: 'NOT_EXECUTED' for c in caps},
            'request': json.loads(canonical(request))}


def example(name):
    p = PROFILES[name]
    return dict(schema=SCHEMA, profile=name, mode=p['mode'], engine_sha256=p['engine_sha256'],
                subject_sha256=p['subject_sha256'], subject_kind=p['subject_kind'], duration_ms=2800,
                capabilities=[p['capabilities'][0]], events=[])


def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError('duplicate JSON key')
        out[k] = v
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest='command', required=True)
    sub.add_parser('profiles')
    sub.add_parser('example').add_argument('profile', choices=PROFILES)
    sub.add_parser('plan').add_argument('request', type=Path)
    a = cli.parse_args()
    if a.command == 'profiles':
        result = PROFILES
    elif a.command == 'example':
        result = example(a.profile)
    else:
        with a.request.open('rb') as f:
            raw = f.read(65537)
        if len(raw) > 65536:
            raise ValueError('request exceeds 64 KiB')
        result = plan(json.loads(raw, object_pairs_hook=unique_pairs))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()

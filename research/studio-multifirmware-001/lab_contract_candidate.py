"""FM1 internal test contract v1. Planning only: never launches an engine."""
import argparse
import hashlib
import json
import re
from pathlib import Path

SCHEMA = 'fm1.emulator.test/v1'
NATIVE = 'dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6'
PCM24 = '2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283'
V15 = 'db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a'
FELUCCA = 'fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe'
TETHER = '3fbd019be5619e9498a149a38137df98323ea4e66143acdff24cde44e4d274f7'


def profile(mode, engine, subject, kind, adapter, caps, evidence):
    return dict(mode=mode, engine_sha256=engine, subject_sha256=subject,
                subject_kind=kind, adapter=adapter, capabilities=tuple(caps.split()),
                prior_evidence=evidence)


PANEL = 'panel.input'
MIDI = 'usb.midi.host_to_device'
DUPLEX = 'usb.midi.bidirectional'
S16 = 'usb.audio.in.s16le'
S24 = 'usb.audio.in.s24le'
TAP = 'audio.tap.s16le'
DESCRIPTOR = 'usb.sysex.read'
HELLO = 'usb.sysex.hello'
FELUCCA_CAPS = f'lcd.ppm {S16} {MIDI} {DUPLEX} {DESCRIPTOR} {PANEL}'
V15_CAPS = f'lcd.rgb565.derived lcd.ppm {TAP} {MIDI} {DUPLEX} {PANEL}'

KIT_SHA256 = '73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1'
WASM_CAPS = 'lcd.rgb565.native audio.tap.f32le panel.input midi.virtual.input flash.roundtrip boot.observed'
WASM_MODES = {'HOST_WASM', 'FULL_SYSTEM_WASM'}

PROFILES = {
    'native-frasil-35-boot': profile('FULL_SYSTEM', NATIVE,
        '957e9ee83e6293a7b2f85809350ab625db9e69e7602c0eb921c5436a18f05703', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-loom-025-boot': profile('FULL_SYSTEM', NATIVE,
        'f3afe1ba732997dd9d913c01c626a4bcbc33898ad52ce0801f107413961ab7a2', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-niagara-04-boot': profile('FULL_SYSTEM', NATIVE,
        'f57524c683e9e0f18e64ac838713bbb796485c0abe83be8f52e1617ec5ce0c2a', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-dub-161-boot': profile('FULL_SYSTEM', NATIVE,
        '30901147a03969e1fed26473d3690b367210ee236c430418bb56eeb463ca0ac9', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-nachtfahrt-102-boot': profile('FULL_SYSTEM', NATIVE,
        '0815ac61d3bcc639caefda7a25b7162201c4e3d10baa72ce929ca4930d5b460d', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-hyp1-1583-boot': profile('FULL_SYSTEM', NATIVE,
        '554af37a017c55a01f0acf94b0b18b8c5a804075ac03a96100b8f21f3dc6dc1e', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-perf1-110-boot': profile('FULL_SYSTEM', NATIVE,
        '3e15407ffdbc12b323cb9a81d77672aa57e0622f4f88157c795231e63c38ba47', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-dark1-107-boot': profile('FULL_SYSTEM', NATIVE,
        '8c036b8b27802e6cbc90e8dfbdafa1bbf64ac0308c73031029ee6324b8d154a7', 'FWSC', 'native-shot', 'lcd.ppm', 'MULTIFIRMWARE-001: PENDING_ADMISSION / NOT_EXECUTED'),
    'native-felucca-184': profile('FULL_SYSTEM', NATIVE, FELUCCA, 'FWSC', 'native-shot',
        FELUCCA_CAPS, '#226'),
    'native-v15': profile('FULL_SYSTEM', NATIVE, V15, 'FWSC', 'native-shot',
        V15_CAPS, '#225'),
    'native-tether-12': profile('FULL_SYSTEM', NATIVE, TETHER, 'FWSC', 'native-shot',
        f'lcd.ppm {S16} {HELLO} {MIDI} {DUPLEX} {PANEL}', '#225'),
    'native-pcm24-v15': profile('FULL_SYSTEM', PCM24, V15, 'FWSC', 'native-trace',
        f'{S24} {V15_CAPS}', '#227'),
    'native-pcm24-felucca-184': profile('FULL_SYSTEM', PCM24, FELUCCA, 'FWSC', 'native-trace',
        FELUCCA_CAPS, '#227'),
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


def validate_wasm_panel(event, kind):
    limit = {'button': 13, 'key': 26, 'encoder': 6}[kind]
    value = 'delta' if kind == 'encoder' else 'down'
    if set(event) != {'at_ms', 'type', 'index', value} or not integer(event['index'], 0, limit):
        raise ValueError('invalid panel event fields')
    if kind == 'encoder':
        if not integer(event['delta'], -32, 32) or event['delta'] == 0:
            raise ValueError('invalid encoder delta')
    elif type(event['down']) is not bool:
        raise ValueError('expected boolean key state')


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
    if name in {'native-nachtfahrt-102-boot', 'native-loom-025-boot', 'native-hyp1-1583-boot', 'native-perf1-110-boot', 'native-niagara-04-boot', 'native-frasil-35-boot', 'native-dark1-107-boot', 'native-dub-161-boot'} and (duration != 2800 or caps != ['lcd.ppm'] or events != []):
        raise ValueError('specific event-free boot request required')
    fields = {'at_ms', 'type', 'channel', 'note', 'velocity'}
    wasm = p['mode'] in WASM_MODES
    note_fields = (fields,) if wasm else (fields, fields | {'transport'})
    last = -1
    for e in events:
        if not isinstance(e, dict):
            raise ValueError('invalid event fields')
        t, kind = e.get('at_ms'), e.get('type')
        if not integer(t, 0, duration - 1) or t < last:
            raise ValueError('invalid event time or ordering')
        last = t
        if wasm and kind in ('button', 'key', 'encoder'):
            validate_wasm_panel(e, kind)
            continue
        if set(e) not in note_fields:
            raise ValueError('invalid MIDI event fields')
        if kind not in ('note_on', 'note_off') or not integer(e['channel'], 1, 16) or not integer(e['note'], 0, 127):
            raise ValueError('invalid MIDI event')
        if not integer(e['velocity'], 1 if kind == 'note_on' else 0, 127):
            raise ValueError('invalid velocity')
        if 'transport' in e:
            if e['transport'] != 'usb' or not {MIDI, DUPLEX}.intersection(caps):
                raise ValueError('USB notes require USB MIDI capability')
            if t >= duration - 40:
                raise ValueError('USB event outside saved window')
    if {MIDI, DUPLEX}.intersection(caps) and not any(e.get('transport') == 'usb' for e in events):
        raise ValueError('USB MIDI requires explicit USB note events')
    if DUPLEX in caps and PANEL not in caps:
        raise ValueError('bidirectional MIDI requires a virtual panel stimulus')
    if p['mode'] == 'FULL_SYSTEM':
        if PANEL in caps and duration < 2100:
            raise ValueError('panel probe requires at least 2100 ms')
        if {DESCRIPTOR, HELLO}.intersection(caps) and duration < 1400:
            raise ValueError('SysEx probe requires at least 1400 ms')
        if len(events) + int(bool({DESCRIPTOR, HELLO}.intersection(caps))) + 5 * (PANEL in caps) > 64:
            raise ValueError('event quota including probes exceeded')
    return {'schema': SCHEMA, 'status': 'PLANNED_NOT_EXECUTED', 'request_sha256': hashlib.sha256(canonical(request)).hexdigest(),
            'profile': name, 'adapter': p['adapter'], 'mode': p['mode'], 'prior_evidence': p['prior_evidence'],
            'capabilities': {c: 'NOT_EXECUTED' for c in caps},
            'request': json.loads(canonical(request))}


def example(name):
    p = PROFILES[name]
    return dict(schema=SCHEMA, profile=name, mode=p['mode'], engine_sha256=p['engine_sha256'],
                subject_sha256=p['subject_sha256'], subject_kind=p['subject_kind'], duration_ms=2800,
                capabilities=[p['capabilities'][0]], events=[])


def full_example(name):
    p = PROFILES[name]
    if p['mode'] != 'FULL_SYSTEM':
        raise ValueError('full example requires a native profile')
    notes = [dict(at_ms=t, type=kind, channel=1, note=60, velocity=v, transport='usb')
             for t, kind, v in [(2000, 'note_on', 100), (2400, 'note_off', 0)]]
    return dict(example(name), capabilities=list(p['capabilities']), events=notes)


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
    sample = sub.add_parser('example')
    sample.add_argument('profile', choices=PROFILES)
    sample.add_argument('--full', action='store_true', help='all supported native probes')
    sub.add_parser('plan').add_argument('request', type=Path)
    a = cli.parse_args()
    if a.command == 'profiles':
        result = PROFILES
    elif a.command == 'example':
        result = full_example(a.profile) if a.full else example(a.profile)
    else:
        with a.request.open('rb') as f:
            raw = f.read(65537)
        if len(raw) > 65536:
            raise ValueError('request exceeds 64 KiB')
        result = plan(json.loads(raw, object_pairs_hook=unique_pairs))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()

"""TD3-DJ-002 experimental contract. Offline planning and evidence only."""
import argparse
import json
import types
from pathlib import Path
from . import interop, sync
from .device import DEFAULT_CONFIG
from .midi_input import MidiInput

SCHEMA = 'mwfm1.emulator.scenario/v1-proposal'
PROFILE = 'td3-mo-reference-offline/1'
FM1_SCHEMA = 'fm1.emulator.test/v1'
PINS = {
    'fm1': 'c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15',
    'link': '1d9ffcc1799e01f9438464e9918197338e665fec509135d557d54386262e8ced',
}
TD3_CAPS = ['audio.wav.mono.s16le', 'midi.logical.notes', 'midi.logical.clock24',
            'sync.logical.pulses', 'cv.pitch.relative', 'gate.logical',
            'accent.logical', 'slide.logical', 'pattern.diagnostic']


def exact_source(path, role):
    """Import only the pinned bytes that we just verified, never an arbitrary module."""
    raw = interop.read(path, 256 * 1024)
    interop.need(interop.sha(raw) == PINS[role], role + ' source pin mismatch')
    import sys
    name = '_td3dj002_' + role
    module = types.ModuleType(name)
    previous = sys.modules.get(name)
    sys.modules[name] = module
    try:
        exec(compile(raw, name, 'exec'), module.__dict__)
    finally:
        if previous is None:
            del sys.modules[name]
        else:
            sys.modules[name] = previous
    return module


def shape(obj, *fields):
    interop.need(isinstance(obj, dict) and set(obj) == set(fields), 'unexpected fields')


def equal(left, right):
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def evaluate(scenario, session, request, report_pin, fm1_path, link_path):
    """Verify one archived TD3 reference session and exercise only virtual routes."""
    shape(scenario, 'schema', 'purpose', 'clock', 'subjects')
    interop.need(scenario['schema'] == SCHEMA and scenario['purpose'] == 'OFFLINE_ONLY',
                 'unsupported scenario type')
    clock = scenario['clock']
    shape(clock, 'master', 'bpm', 'ppqn')
    interop.need(clock['master'] == 'internal' and type(clock['ppqn']) is int
                 and clock['ppqn'] == 24 and type(clock['bpm']) in (int, float)
                 and 40 <= clock['bpm'] <= 240, 'one internal MIDI clock at 24 PPQN required')
    bpm = clock['bpm']
    subjects = scenario['subjects']
    shape(subjects, 'fm1_a', 'fm1_b', 'td3')
    td3 = subjects['td3']
    shape(td3, 'profile', 'request_sha256', 'capabilities')
    interop.need(td3['profile'] == PROFILE and td3['capabilities'] == TD3_CAPS,
                 'unsupported TD3 profile or capabilities')
    raw = interop.read(request, 65536)
    interop.need(interop.sha(raw) == td3['request_sha256'], 'TD3 request pin mismatch')
    req = interop.decode(raw)
    interop.need(type(req.get('bpm', 120)) in (int, float) and req.get('bpm', 120) == bpm,
                 'request tempo differs from scenario')
    # This profile intentionally uses only normalized steps, never SysEx or device writes.
    interop.need('pattern_message_hex' not in req and isinstance(req.get('steps'), list),
                 'only normalized pattern steps supported')
    receipt = interop.inspect(session, request, report_pin)
    interop.need(receipt['request_sha256'] == td3['request_sha256']
                 and not receipt['emulator_lab']['native_v1_eligible'],
                 'receipt scope mismatch')
    sr, samples = receipt['sample_rate'], receipt['samples']
    # FM1 v1 caps the request window at 10 s; a common exact-duration fixture is required.
    interop.need(sr * 100 <= samples * 1000 <= sr * 10000 and samples * 1000 % sr == 0,
                 'scenario requires a shared integer-millisecond window')
    from .virtual import schedule, midi_trace
    seg = schedule(req['steps'], bpm, req.get('sample_rate', 48000),
                   req.get('triplet', False), req.get('bars', 1), req.get('gate_ratio', .55))
    ppq = req.get('sync_ppq', 24)
    transport = sync.midi_clock(samples, sr, bpm)
    note_rows = midi_trace(seg, req.get('channel', 0), req.get('accent_velocity', 110))
    c = receipt['connection']
    interop.need(sr == req.get('sample_rate', 48000) and samples == sum(s['samples'] for s in seg)
                 and equal(receipt['link']['events'], interop.midi(note_rows, transport, samples))
                 and equal(c['states'], sync.control_trace(seg)) and c['sync_ppq'] == ppq
                 and c['pulse_samples'] == sync.clock_trace(samples, sr, bpm, ppq),
                 'trace differs from frozen logical schedule')

    fm1 = exact_source(fm1_path, 'fm1')
    engine = exact_source(link_path, 'link')
    plans = {}
    role_names = ('fm1_a', 'fm1_b')
    for role in role_names:
        payload = subjects[role]
        interop.need(isinstance(payload, dict) and payload.get('schema') == FM1_SCHEMA,
                     'FM1 subjects require unmodified v1 request')
        plans[role] = fm1.plan(payload)
        interop.need(payload['duration_ms'] == samples * 1000 // sr, 'FM1 window differs')
    router = engine.Engine(master='internal')
    # The exact LINK core exposes only two existing FM1 destinations. The lab harness
    # supplies a separate virtual transport copy to the TD3 model, not a LINK route.
    reference_clock = engine.Clock(bpm)
    reference_clock.start(0)
    max_clock_error_samples = 0
    config = bytearray(DEFAULT_CONFIG)
    config[8] = 1  # synthetic DIN transport selected
    model = MidiInput(config)
    traces = {r: [] for r in role_names}
    observed = []
    for sample, status in transport:
        if status == 0xf8:
            deadline = reference_clock.deadline()
            expected_sample = round(deadline * sr / 1_000_000_000)
            max_clock_error_samples = max(max_clock_error_samples, abs(sample - expected_sample))
            interop.need(reference_clock.poll(deadline) == (0xf8,), 'LINK clock tick missing')
        for role, message in router.receive('internal', [status]):
            traces[role].append([sample, *message])
        for role in role_names:
            interop.need(not router.receive(role, [status]), 'LINK echoed a sink')
        before = model.state()
        model.receive([status], 'midi_usb')
        interop.need(model.state() == before, 'non-master transport altered state')
        state = model.receive([status], 'midi_din')
        observed.append([sample, status, state['running'], state['ticks']])
    interop.need(all(t == transport for t in traces.values()) and not router.running
                 and max_clock_error_samples <= 1 and not model.running and model.ticks == len(transport) - 2,
                 'clock fan-out mismatch')
    return {
        'schema': SCHEMA, 'status': 'VERIFIED_OFFLINE_PROPOSAL', 'hardware_access': False,
        'physical_tx_attempts': 0, 'cho_registered': False, 'sample_rate': sr, 'samples': samples,
        'scenario_sha256': interop.sha(fm1.canonical(scenario)), 'upstream_sha256': dict(PINS),
        'emulator_lab': {'fm1': plans, 'td3': {'profile': PROFILE, 'fm1_v1_eligible': False,
                         'report_sha256': report_pin, 'request_sha256': td3['request_sha256'],
                         'artifacts': receipt['artifacts'], 'backend': 'reference_approximation'}},
        'link': {'scope': 'IN_MEMORY_ONLY', 'master': 'internal', 'ppqn': 24,
                 'link_clock_max_error_samples': max_clock_error_samples,
                 'fm1_sinks': traces, 'td3_lab_transport': observed,
                 'td3_pattern_midi': receipt['link']['events']},
        'connection': c,
        'practice': {'schema': 'td3mo.practice.diagnostic/1', 'status': 'NOT_AN_IMPORT_FORMAT',
                     'bpm': bpm, 'steps': req['steps'], 'triplet': req.get('triplet', False),
                     'repetitions': req.get('bars', 1), 'source': 'NORMALIZED_SYNTHETIC_RECIPE',
                     'electrical_or_hardware_claim': False},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('scenario', 'session', 'request'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--expected-report-sha256', required=True)
    parser.add_argument('--fm1-contract', type=Path, required=True)
    parser.add_argument('--link-source', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = evaluate(interop.decode(interop.read(args.scenario, 65536)),
                          args.session, args.request, args.expected_report_sha256,
                          args.fm1_contract, args.link_source)
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, EOFError) as exc:
        parser.exit(2, f'error: {exc}\n')


if __name__ == '__main__':
    main()

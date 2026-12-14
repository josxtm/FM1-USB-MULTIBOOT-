"""RC1 acceptance: bank read, panel, external clock and explicit offline track DSP."""
import argparse
import io
import json
import wave
from pathlib import Path
from td3mo.panel import Panel
from td3mo.track import SCHEMA, clocked_track, compile_track, compile_bank
from td3mo.track_audio import digest, render_trace

RATE = 48000
SAMPLES = 22000
TRACK = dict(schema=SCHEMA, entries=[dict(group=0, slot=0, repeats=1),
                                    dict(group=0, slot=1, repeats=1)])
PATTERNS = {(0, 0): dict(steps=[dict(time='note', note=36, slide=True)], triplet=False),
            (0, 1): dict(steps=[dict(time='note', note=43, accent=True),
                                dict(time='rest')], triplet=True)}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def bank_fixture():
    from td3mo.device import VirtualDevice
    from td3mo.virtual import ACK
    from td3mo.commander_adapter import normalize
    from td3mo.vendor.commander_protocol import Pattern, Step, Time, encode_pattern, msg_pattern
    device = VirtualDevice()
    patterns = [Pattern(steps=[Step(note=0, slide=True)] + [Step(time=Time.REST)]*15, length=1),
                Pattern(steps=[Step(note=7, accent=True)] + [Step(time=Time.REST)]*15, length=2, triplet=True)]
    for slot, pattern in enumerate(patterns):
        need(device.exchange(msg_pattern(0, slot, encode_pattern(pattern))) == ACK, 'bank write rejected')
    snapshot = device.snapshot()
    restored = VirtualDevice.from_snapshot(snapshot)
    need(restored.export_bank() == device.export_bank(), 'snapshot bank changed')
    normalized = {address: normalize(list(restored.slots[address])) for address in PATTERNS}
    need(compile_bank(TRACK, restored) == compile_track(TRACK, normalized), 'bank compiler mismatch')
    return normalized, digest(snapshot)


def run(output, backend, executable=None, executable_pin=None, with_bank=False):
    output = Path(output)
    need(not output.exists() and not output.is_symlink(), 'new output directory required')
    need(backend in ('reference', 'native'), 'explicit backend required')
    if backend == 'native':
        need(executable is not None and executable_pin is not None, 'native executable and independent pin required')
        need(digest(Path(executable).read_bytes()) == executable_pin, 'native executable pin mismatch')
    else:
        need(executable is None and executable_pin is None, 'unexpected native executable')
    patterns, bank_pin = bank_fixture() if with_bank else (PATTERNS, None)
    panel = Panel(patterns)
    panel.select_mode('track_write')
    panel.write_track(TRACK)
    panel.select_mode('track_play')
    trace = panel.preview(sample_rate=RATE)
    expected_midi = [[0, 144, 36, 80], [6000, 144, 43, 110], [6000, 128, 36, 0], [10000, 128, 43, 0]]
    need(trace['completed'] and trace['midi'] == expected_midi, 'track MIDI mismatch')
    events = [[0, 0xfa, 'midi_usb']] + [[i*1000, 0xf8, 'midi_usb'] for i in range(22)] + [[SAMPLES, 0xfc, 'midi_usb']]
    external = clocked_track(TRACK, patterns, events, SAMPLES, source='midi_usb')
    external['sample_rate'] = RATE
    need(external == trace, 'internal and external track differ')
    controls = {'subOsc': .5} if backend == 'native' else {'sub': .5}
    wav, report = render_trace(trace, RATE, backend, controls=controls, executable=executable)
    need((wav, report) == render_trace(external, RATE, backend, controls=controls, executable=executable), 'nondeterministic track render')
    need(report['samples'] == SAMPLES and report['wav_sha256'] == digest(wav)
         and report['peak_pcm16'] > 0 and report['clipped_samples'] == 0, 'invalid or clipped track output')
    need(report['hardware_access'] is False and report['backend']['calibrated'] is False, 'invalid scope')
    if backend == 'native':
        need(report['backend']['executable_sha256'] == executable_pin, 'render executable pin mismatch')
    with wave.open(io.BytesIO(wav)) as reader:
        need((reader.getnchannels(), reader.getsampwidth(), reader.getframerate(), reader.getnframes()) == (1, 2, RATE, SAMPLES), 'bad WAV geometry')
    output.mkdir(parents=True, exist_ok=False)
    (output/'audio.wav').write_bytes(wav)
    (output/'trace.json').write_text(json.dumps(trace, sort_keys=True, separators=(',', ':'), allow_nan=False), encoding='ascii')
    (output/'report.json').write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+'\n', encoding='ascii')
    result = dict(schema='td3mo.rc1.track_check.v1', status='PASS', backend=backend,
                  bank_read_checked=with_bank, bank_snapshot_sha256=bank_pin,
                  internal_external_equal=True, deterministic=True, hardware_access=False,
                  report=report)
    (output/'acceptance.json').write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False)+'\n', encoding='ascii')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--backend', choices=['reference', 'native'], required=True)
    p.add_argument('--executable', type=Path)
    p.add_argument('--expected-executable-sha256')
    p.add_argument('--with-bank', action='store_true')
    a = p.parse_args()
    result = run(a.output, a.backend, a.executable, a.expected_executable_sha256, a.with_bank)
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()

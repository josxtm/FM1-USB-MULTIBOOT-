"""Cross-check producer, WAV and read-only interop in both Python modes."""
import itertools
import json
import os
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from td3mo import capabilities, interop, native, run
from td3mo.sync import midi_clock
from td3mo.virtual import midi_trace, schedule
from tools.qa_acid303 import FIXTURE, STEPS, STRESS

EXE = os.environ.get('TD3MO_NATIVE')


class ReleaseCandidateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.req = self.root / 'request.json'
        self.out = self.root / 'session'

    def test_candidate_version(self):
        self.assertEqual(capabilities()['version'], '0.1.0-RC1')

    def test_non_integer_midi_or_ppq(self):
        for bad in [dict(accent_velocity=110.5), dict(accent_velocity=True), dict(sync_ppq=24.0)]:
            self.req.write_text(json.dumps(dict(steps=STEPS, **bad)))
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run.execute(self.req, self.out)
            self.assertFalse(self.out.exists())

    def test_ambiguous_request(self):
        for raw in [b'{"steps":[],"steps":[{"time":"rest"}]}',
                    b'{"steps":[{"time":"rest"}],"controls":{"cutoff":1e999}}',
                    b'{"steps":[{"time":"rest"}]}' + b' '*65536]:
            self.req.write_bytes(raw)
            with self.assertRaises(ValueError):
                run.execute(self.req, self.out)
            self.assertFalse(self.out.exists())

    def test_negative_event_and_float_clock(self):
        transport = [[0, 250], [0, 248], [4, 252]]
        with self.assertRaisesRegex(ValueError, 'time'):
            interop.midi([[-1, 144, 36, 80], [2, 128, 36, 0]], transport, 4)
        transport[1][1] = 248.0
        with self.assertRaisesRegex(ValueError, 'byte'):
            interop.midi([], transport, 4)

    def test_four_step_midi_matrix(self):
        notes = [dict(time='note', note=n, slide=s) for n in (36, 48) for s in (False, True)]
        choices = notes + [dict(time=t) for t in ('tie', 'rest', 'tierest')]
        transport = midi_clock(24000)
        for steps in itertools.product(choices, repeat=4):
            for ratio in (1, .55):
                notes = midi_trace(schedule(steps, gate_ratio=ratio))
                events = interop.midi(notes, transport, 24000)
                self.assertEqual(len(events), len(transport) + len(notes))

    def test_request_rate_mismatch(self):
        self.req.write_text(json.dumps(dict(steps=STEPS)))
        report = run.execute(self.req, self.out)
        self.req.write_text(json.dumps(dict(steps=STEPS, sample_rate=44100)))
        report['request_sha256'] = interop.sha(self.req.read_bytes())
        raw = json.dumps(report).encode()
        (self.out / 'report.json').write_bytes(raw)
        with self.assertRaisesRegex(ValueError, 'request sample rate'):
            interop.inspect(self.out, self.req, interop.sha(raw))

    def test_reject_reference_protection(self):
        with self.assertRaisesRegex(ValueError, 'native audio'):
            run.execute(FIXTURE, self.out, prevent_clipping=True)

    @unittest.skipUnless(EXE, 'set TD3MO_NATIVE for native sessions')
    def test_native_interop(self):
        # Local test harness owns these bytes. Release checks use historical pins.
        pin = interop.sha(Path(EXE).read_bytes())
        report = run.execute(FIXTURE, self.out, 'native', EXE, prevent_clipping=True)
        self.assertNotIn('pcm_export', report)
        actual = interop.inspect(self.out, FIXTURE, interop.sha((self.out/'report.json').read_bytes()), pin)
        self.assertEqual(actual['samples'], 96000)
        self.assertEqual(len(actual['link']['events']), 114)
        self.assertEqual(actual['transport_tx_attempts'], 0)
        self.assertFalse(actual['emulator_lab']['native_v1_eligible'])

    @unittest.skipUnless(EXE, 'set TD3MO_NATIVE for native sessions')
    def test_protected_export_and_receipt(self):
        self.req.write_text(json.dumps(dict(steps=STEPS, controls=STRESS)))
        pin = interop.sha(Path(EXE).read_bytes())
        raw = native.render_native(EXE, schedule(STEPS), controls=STRESS)
        report = run.execute(self.req, self.out, 'native', EXE, prevent_clipping=True)
        self.assertEqual(report['backend']['f32le_sha256'], interop.sha(raw))
        self.assertEqual(report['clipped_samples'], 0)
        self.assertEqual(report['peak_pcm16'], round(.98 * 32767))
        export = report['pcm_export']
        samples = memoryview(raw).cast('f')
        self.assertEqual(export['over_full_scale'], sum(abs(x) > 1 for x in samples))
        self.assertGreater(export['over_full_scale'], 0)
        with wave.open(str(self.out / 'audio.wav')) as wav:
            pcm = wav.readframes(wav.getnframes())
        scale = 32767 * .98 / max(map(abs, samples))
        for x, (y,) in zip(samples, struct.iter_unpack('<h', pcm), strict=True):
            self.assertEqual(y, round(x * scale))
        path = self.out / 'report.json'
        verified = interop.inspect(self.out, self.req, interop.sha(path.read_bytes()), pin)
        self.assertEqual(verified['native_evidence']['pcm_export'], export)
        for edit in [dict(gain=1), dict(over_full_scale=0), dict(over_full_scale=len(samples)+1)]:
            report['pcm_export'] = export | edit
            path.write_text(json.dumps(report))
            with self.assertRaises(ValueError):
                interop.inspect(self.out, self.req, interop.sha(path.read_bytes()), pin)

    @unittest.skipUnless(EXE, 'set TD3MO_NATIVE for native sessions')
    def test_impossible_clipped_count(self):
        self.req.write_text(json.dumps(dict(steps=STEPS, controls=STRESS)))
        pin = interop.sha(Path(EXE).read_bytes())
        report = run.execute(self.req, self.out, 'native', EXE)
        path = self.out / 'report.json'
        interop.inspect(self.out, self.req, interop.sha(path.read_bytes()), pin)
        report['clipped_samples'] = report['samples']
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, 'full-scale PCM'):
            interop.inspect(self.out, self.req, interop.sha(path.read_bytes()), pin)

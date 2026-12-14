"""Set TD3MO_NATIVE to the built adapter to include the real DSP regressions."""
import json
import math
import os
import struct
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from td3mo import native
from td3mo.run import execute
from td3mo.vendor.commander_protocol import Pattern, Step, Time, encode_pattern, hexstr, msg_pattern
from td3mo.virtual import schedule
from tools import qa_acid303 as qa
from tools.verify_acid303 import verify

EXE = os.environ.get('TD3MO_NATIVE')


class InputTests(unittest.TestCase):
    def test_manifest_checks_disk_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                return subprocess.check_output(['git', '-C', tmp, *args], text=True).strip()

            git('init', '-q')
            source = Path(tmp, 'voice.cpp')
            source.write_bytes(b'original')
            git('add', 'voice.cpp')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                'commit', '-qm', 'fixture')
            manifest = dict(revision=git('rev-parse', 'HEAD'),
                            files={'voice.cpp': git('rev-parse', 'HEAD:voice.cpp')})
            verify(tmp, manifest)
            with self.assertRaisesRegex(ValueError, 'revision'):
                verify(tmp, manifest | dict(revision='0'*40))
            source.write_bytes(b'modified')
            with self.assertRaisesRegex(ValueError, 'not clean'):
                verify(tmp, manifest)
            git('update-index', '--assume-unchanged', 'voice.cpp')
            with self.assertRaisesRegex(ValueError, 'blob mismatch'):
                verify(tmp, manifest)

    def test_reject_invalid_wire_inputs(self):
        segments = schedule(qa.STEPS)
        for args in (dict(sample_rate=48000.0), dict(controls=[]),
                     dict(controls={'square': .5}), dict(controls={'accentSweep': 3})):
            with self.assertRaises(ValueError):
                native.request_text(segments, **args)
        with self.assertRaises(ValueError):
            native.request_text([segments[0] | dict(samples=48000*120+1)])

    def test_reject_short_or_nonfinite_audio(self):
        segment = schedule(qa.STEPS)[0] | dict(samples=1)
        for data in (b'', struct.pack('<f', math.nan), struct.pack('<f', math.inf)):
            with patch('td3mo.native.subprocess.run') as run:
                run.return_value.stdout = data
                with self.assertRaisesRegex(ValueError, 'invalid native audio'):
                    native.render_native(__file__, [segment])


@unittest.skipUnless(EXE, 'set TD3MO_NATIVE to the built native_voice')
class Acid303Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def session(self, request, name):
        path = self.root / (name + '.json')
        path.write_text(json.dumps(request))
        return execute(path, self.root / name, 'native', EXE)

    def test_repeat_and_sysex(self):
        original = json.loads(qa.FIXTURE.read_text())
        a = self.session(original, 'a')
        with patch.dict(os.environ, TB_MIN='88000'):
            self.assertEqual(a, self.session(original, 'b'))
        self.assertEqual((a['samples'], a['clipped_samples']), (96000, 0))
        self.assertGreater(a['peak_pcm16'], 1000)
        pattern = Pattern(steps=[Step(note=0, accent=True, slide=True), Step(note=7),
                                 Step(time=Time.TIE), Step(time=Time.REST)] +
                                [Step(time=Time.REST)]*12, length=4)
        del original['steps']
        original['pattern_message_hex'] = hexstr(msg_pattern(1, 2, encode_pattern(pattern)))
        b = self.session(original, 'sysex')
        self.assertEqual(a['artifacts'], b['artifacts'])
        self.assertEqual(a['backend'], b['backend'])

    def test_mapped_controls(self):
        baseline = qa.FIXTURE.parents[1] / 'evidence/TD3-CJ-001/qa.json'
        expected = json.loads(baseline.read_text())['controls']
        observed = qa.sweep(EXE)
        self.assertEqual(len(observed), 20)
        self.assertEqual(observed.keys(), expected.keys())
        for key, result in observed.items():
            with self.subTest(control=key):
                self.assertEqual(len(set(result['sha256'])), len(result['sha256']))
                self.assertGreater(result['delta_rms'], 1e-5)
                target = expected[key]['delta_rms']
                self.assertAlmostEqual(result['delta_rms'], target, delta=.01 * target)

    def test_devil_fish_bypass(self):
        segments = schedule(qa.STEPS)
        base = dict(devilFish=0)
        mods = dict(overdrive=1, slideTime=1, softAttack=1, normalDecay=1,
                    accentDecay=1, filterTracking=1, filterFM=1, accentSweep=0,
                    sweepSpeed=2, muffler=2, waveOff=1, subOsc=1)
        self.assertEqual(native.render_native(EXE, segments, controls=base),
                         native.render_native(EXE, segments, controls=base | mods))

    def test_pitch_and_sub(self):
        for note, sub, hz in ((36, 0, 65.406), (48, 0, 130.813), (48, 1, 65.406)):
            self.assertAlmostEqual(qa.pitch(EXE, note, sub), hz, delta=.1)

    def test_rest(self):
        raw = native.render_native(EXE, schedule([dict(time='rest')]))
        self.assertLess(qa.metrics(raw)['peak'], 1 / 32767)

    def test_muffler_and_stability(self):
        for rate in (44100, 48000, 96000):
            with self.subTest(rate=rate):
                results = [qa.stress(EXE, rate, mode) for mode in range(3)]
                for r in results:
                    self.assertEqual(r['samples'], rate)
                    self.assertTrue(0 < r['rms'] <= r['peak'] < 3)
                self.assertGreater(results[0]['peak'], results[1]['peak'])
                self.assertGreater(results[1]['peak'], results[2]['peak'])
                self.assertGreater(results[0]['over_full_scale'], results[2]['over_full_scale'])

    def test_pcm_clipping(self):
        r = self.session(dict(steps=qa.STEPS, controls=qa.STRESS), 'loud')
        raw = native.render_native(EXE, schedule(qa.STEPS), controls=qa.STRESS)
        stats = qa.metrics(raw)
        self.assertGreater(stats['over_full_scale'], 0)
        self.assertEqual(r['clipped_samples'], stats['over_full_scale'])
        self.assertEqual(r['backend']['peak_f32'], stats['peak'])
        self.assertEqual(r['backend']['f32le_sha256'], stats['sha256'])
        with wave.open(str(self.root / 'loud/audio.wav')) as w:
            pcm = w.readframes(w.getnframes())
        for (x,), (y,) in zip(struct.iter_unpack('<f', raw), struct.iter_unpack('<h', pcm), strict=True):
            self.assertEqual(y, max(-32767, min(32767, round(x*32767))))

    def test_adapter_rejects_trailing_data(self):
        payload, _ = native.request_text(schedule(qa.STEPS))
        p = subprocess.run([EXE], input=payload + b'extra', capture_output=True, timeout=5)
        self.assertEqual((p.returncode, p.stdout), (2, b''))

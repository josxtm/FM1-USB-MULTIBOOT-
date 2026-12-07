from io import BytesIO
from pathlib import Path
from struct import pack
import sys
from subprocess import CalledProcessError
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from mido import Message, MetaMessage, MidiFile, MidiTrack

STEPPADIR = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(STEPPADIR), str(STEPPADIR.parent / 'hybrid')]

from engine_bridge import DETTATO_SHA, HYBRID, launch_verified, run_engine, score_control
from fixture import COMMANDS, DELAY, FRAMES, MARKERS, PREROLL, RATE, generate, write_wav
from hybrid import Event
from manifest import json_bytes, measure_package, read_json, seal, verify
from rpi4.run_engine import analyze
from smf import inspect_smf
from wave_qa import compare_wav, file_sha


class PackageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / 'control'
        generate(self.root)
        self.source = self.root / 'source.mid'
        self.recipe = self.root / 'recipe.json'

    def test_smf_preserves_events_and_exact_time(self):
        view = inspect_smf(self.source.read_bytes())
        self.assertEqual(view['format'], 1)
        self.assertEqual(view['ppq'], 480)
        self.assertEqual(view['tempo_map'][1], {
            'tick': 480, 'us_per_quarter': 400000, 'time_us_fraction': [500000, 1],
        })
        bass = view['tracks'][1]['events']
        self.assertEqual([x['message']['velocity'] for x in bass if x['message']['type'] == 'note_on'],
                         [1, 0, 86])
        self.assertEqual([(x['ordinal'], x['message']['velocity']) for x in bass if x['tick'] == 240],
                         [(4, 0), (5, 86)])
        self.assertEqual(bass[2]['message']['control'], 74)
        self.assertEqual(bass[3]['message']['control'], 64)
        self.assertEqual(bass[4]['event_id'], 'e:1:4')
        lead = view['tracks'][2]
        self.assertEqual(lead['channels_zero_based'], [3])
        self.assertEqual(lead['events'][4]['message']['pitch'], -4096)
        self.assertEqual(lead['events'][4]['time_us_fraction'], [600000, 1])
        self.assertEqual(lead['events'][5]['time_us_fraction'], [700000, 1])

    def test_smf_checks_malformed_container_and_timing(self):
        valid = self.source.read_bytes()
        for invalid in (valid[:-1], valid + b'x', valid[:9] + b'\x02' + valid[10:],
                        valid[:12] + b'\xe7\x28' + valid[14:]):
            with self.subTest(length=len(invalid)), self.assertRaises(ValueError):
                inspect_smf(invalid)

    def test_type_zero_and_fractional_timing(self):
        smf = MidiFile(type=0, ticks_per_beat=3)
        smf.tracks.append(MidiTrack([Message('note_on', note=50, velocity=4, time=1)]))
        data = BytesIO()
        smf.save(file=data)
        self.assertEqual(inspect_smf(data.getvalue())['tracks'][0]['events'][0]['time_us_fraction'],
                         [500000, 3])

    def test_identical_tempo_at_same_tick_is_allowed_but_conflict_is_blocked(self):
        for tempo, should_pass in ((500000, True), (450000, False)):
            with self.subTest(tempo=tempo):
                data = BytesIO()
                smf = MidiFile(type=0)
                smf.tracks.append(MidiTrack([MetaMessage('set_tempo', tempo=500000),
                                            MetaMessage('set_tempo', tempo=tempo)]))
                smf.save(file=data)
                if should_pass:
                    view = inspect_smf(data.getvalue())
                    self.assertEqual(len(view['tempo_map']), 1)
                    self.assertEqual(len(view['tracks'][0]['events']), 3)
                else:
                    with self.assertRaisesRegex(ValueError, 'BLOCKED_TIMING'):
                        inspect_smf(data.getvalue())

    def test_type_one_tempo_outside_conductor_is_rejected(self):
        data = BytesIO()
        smf = MidiFile(type=1)
        smf.tracks.append(MidiTrack())
        smf.tracks.append(MidiTrack([MetaMessage('set_tempo', tempo=750000)]))
        smf.save(file=data)
        with self.assertRaisesRegex(ValueError, 'conductor'):
            inspect_smf(data.getvalue())

    def test_fixture_repeats_and_seals_equal_in_fresh_directories(self):
        original = self.source.read_bytes()
        first = seal(self.root)
        second = self.root.with_name('independent')
        generate(second)
        self.assertEqual(seal(second), first)
        result = verify(self.root, first)
        self.assertEqual(result['technical_status'], 'checks_passed')
        self.assertEqual(set(result['buses']), {'mix', 'bass', 'lead'})
        mix = result['buses']['mix']
        self.assertTrue(mix['audio']['same_pcm'])
        self.assertEqual(mix['audio']['bits'], 24)
        self.assertEqual(mix['calibration'][0]['offset_frames'], [DELAY, DELAY])
        self.assertEqual(self.source.read_bytes(), original)
        with self.assertRaises(FileExistsError):
            seal(self.root)
        self.assertEqual(file_sha(self.root / 'manifest.json'), first)

    def test_tampering_and_source_hash(self):
        digest = seal(self.root)
        with self.assertRaisesRegex(ValueError, 'manifest SHA'):
            verify(self.root, '0' * 64)
        wav = self.root / 'repeat2' / 'mix.wav'
        write_wav(wav, [0] * FRAMES)
        with self.assertRaisesRegex(ValueError, 'sealed manifest'):
            verify(self.root, digest)
        recipe = read_json(self.recipe)
        recipe['midi_sha256'] = '0' * 64
        self.recipe.write_bytes(json_bytes(recipe))
        with self.assertRaisesRegex(ValueError, 'source SMF SHA'):
            measure_package(self.root)

    def test_rejects_incomplete_routing_and_duplicate_json_keys(self):
        recipe = read_json(self.recipe)
        recipe['routing'].pop()
        self.recipe.write_bytes(json_bytes(recipe))
        with self.assertRaisesRegex(ValueError, 'every observed'):
            measure_package(self.root)
        self.recipe.write_bytes(b'{"id":"a","id":"b"}')
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
            measure_package(self.root)

    def test_drift_and_clipping_measurements_gate_runner(self):
        signal = [0] * FRAMES
        signal[1000] = (1 << 23) - 1
        write_wav(self.root / 'repeat2' / 'bass.wav', signal)
        signal = [0] * FRAMES
        signal[MARKERS[0] + DELAY] = 3000000
        signal[MARKERS[1] + DELAY + 1] = 3000000
        write_wav(self.root / 'repeat2' / 'lead.sync.wav', signal)
        digest = seal(self.root)
        result = verify(self.root, digest)
        self.assertTrue({'alignment_outside_tolerance', 'nondeterministic_pcm', 'rail_samples'}
                        <= set(result['review_reasons']))
        self.assertEqual(result['buses']['lead']['calibration'][1]['drift_frames'], 1)
        self.assertEqual(result['buses']['bass']['audio']['repeats'][1]['rail_samples'], 2)
        with patch('engine_bridge.subprocess.run') as launcher:
            with self.assertRaisesRegex(ValueError, 'BLOCKED_RIGHTS'):
                run_engine(self.root, digest, Path('model'), HYBRID, sys.executable,
                           self.root.with_name('results'))
            launcher.assert_not_called()

    def test_riff_chunk_changes_file_hash_but_preserves_native_pcm(self):
        original = self.root / 'repeat1' / 'mix.wav'
        alternate = self.root / 'repeat2' / 'mix.wav'
        data = original.read_bytes()
        chunk = b'JUNK' + pack('<I', 3) + b'abc\0'
        alternate.write_bytes(data[:4] + pack('<I', len(data) + len(chunk) - 8)
                              + data[8:12] + chunk + data[12:])
        measured = compare_wav(original, alternate)
        self.assertTrue(measured['same_pcm'])
        self.assertFalse(measured['same_wav'])

    def test_ambiguous_marker_and_truncated_pcm(self):
        signal = [0] * FRAMES
        signal[MARKERS[0]] = signal[MARKERS[0] + 1] = 3000000
        signal[MARKERS[1]] = 3000000
        write_wav(self.root / 'repeat2' / 'mix.sync.wav', signal)
        result = measure_package(self.root)
        self.assertIn('unresolved_alignment', result['review_reasons'])
        wav = self.root / 'repeat2' / 'mix.wav'
        wav.write_bytes(wav.read_bytes()[:-2])
        with self.assertRaisesRegex(ValueError, 'truncated PCM'):
            compare_wav(self.root / 'repeat1' / 'mix.wav', wav)

    def test_runner_receives_only_verified_mix(self):
        mix = self.root / 'repeat1' / 'mix.wav'
        model = HYBRID / 'DETTATO-MANIFEST.json'
        output = self.root.with_name('results')

        def launch(argv, *, cwd, check):
            self.assertTrue(check)
            self.assertEqual(argv[1:4], ['-I', '-B', str(HYBRID / 'rpi4' / 'run_engine.py')])
            self.assertEqual(argv[5:8], ['dettato', str(model), DETTATO_SHA])
            self.assertEqual(argv[9:], ['--device', 'cpu'])
            self.assertEqual([path.name for path in Path(cwd).iterdir()], ['mix.wav'])
            self.assertEqual(file_sha(Path(argv[4])), file_sha(mix))
            Path(argv[8]).write_bytes(b'invalid archive despite a successful exit')

        with (patch('engine_bridge.subprocess.run', side_effect=launch) as launcher,
              patch('engine_bridge.runtime_identity', return_value={'simulated': True})):
            with self.assertRaisesRegex(ValueError, 'invalid result ZIP'):
                launch_verified(mix, file_sha(mix), 'a' * 64, 'b' * 64,
                                model, HYBRID, sys.executable, output)
            launcher.assert_called_once()
        self.assertFalse(output.exists())

    def test_runner_cleans_up_failed_publication(self):
        mix = self.root / 'repeat1' / 'mix.wav'
        output = self.root.with_name('results')

        def launch(argv, **kwargs):
            Path(argv[8]).write_bytes(b'incomplete')
            raise CalledProcessError(1, argv)

        with (patch('engine_bridge.subprocess.run', side_effect=launch),
              patch('engine_bridge.runtime_identity', return_value={'simulated': True})):
            with self.assertRaises(CalledProcessError):
                launch_verified(mix, file_sha(mix), 'a' * 64, 'b' * 64,
                                HYBRID / 'DETTATO-MANIFEST.json', HYBRID, sys.executable, output)
        self.assertFalse(output.exists())

    def test_stock_worker_and_evaluator_with_stub_inference(self):
        digest = seal(self.root)
        mix = self.root / 'repeat1' / 'mix.wav'
        model = self.root.with_name('model.json')
        output = self.root.with_name('result.zip')
        files = {}
        for stage in ('dettato', 'dettato-evidence', 'dettato-grouper', 'dettato-drums'):
            stage_path = model.parent / stage
            stage_path.mkdir()
            for name in ('config.json', 'model.safetensors'):
                asset = stage_path / name
                asset.write_bytes(b'S04 synthetic test stub, not weights')
                files[f'{stage}/{name}'] = file_sha(asset)
        model.write_bytes(json_bytes(files))
        shift = (PREROLL + DELAY) / RATE
        fake = [Event(pitch, onset + shift, end + shift, 'dettato', model_family='dettato',
                      model_id='dettato-pipeline', model_revision=DETTATO_SHA)
                for pitch, onset, end in COMMANDS]
        args = SimpleNamespace(wav=mix, engine='dettato', model=model, sha=DETTATO_SHA,
                               output=output, device='cpu')
        # Load native QA dependencies before patch.dict restores sys.modules.
        __import__('jsonschema')
        __import__('pretty_midi')
        library = SimpleNamespace(Dettato=SimpleNamespace(from_pretrained=lambda _: None))
        with (patch.dict(sys.modules, {'dettato': library}),
              patch('pipeline.Dettato') as adapter,
              patch('pipeline.digest', side_effect=lambda p: DETTATO_SHA if p == model else file_sha(p))):
            adapter.return_value.transcribe_raw.return_value = fake
            analyze(args)
        result = score_control(self.root, digest, output)
        self.assertEqual(result['onset']['tp'], 3)
        self.assertEqual(result['complete_detected_end_vs_command']['f1'], 1)


if __name__ == '__main__':
    unittest.main()

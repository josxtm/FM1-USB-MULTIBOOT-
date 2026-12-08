"""S04 synthetic controls for independent admission, bundles and scoring."""

import csv
from fractions import Fraction
from hashlib import sha256
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import wave
import zipfile

from mido import Message, MidiFile, MidiTrack

STEPPADIR = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(STEPPADIR), str(STEPPADIR.parent / 'hybrid')]

from admission import REGISTRY_SCHEMA, approvals, expected_trace_events
from corpus import project, seal_corpus, verify_corpus
from engine_bridge import DETTATO_SHA, HYBRID, interpreter_candidate, resolve_python, run_engine, validate_result
from evaluation import command_clock, score_corpus
from fixture import COMMANDS, DELAY, FRAMES, PREROLL, RATE, generate, write_wav
from hybrid import Event
from manifest import json_bytes, measure_package, read_json, seal
from matching import match, score_view
from references import CSV_FIELDS, command_tables
from rpi4.run_engine import analyze
from smf import inspect_smf
from wave_qa import file_sha, pcm_anchor


def shift_audio(path, offset):
    with wave.open(str(path), 'rb') as stream:
        settings = stream.getparams()
        original = stream.readframes(settings.nframes)
    frame_size = settings.nchannels * settings.sampwidth
    with wave.open(str(path), 'wb') as stream:
        stream.setparams(settings)
        stream.writeframes(bytes(frame_size * offset) + original[:-frame_size * offset])


class ContractTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='STE PPA R1 ')
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name)
        self.root = self.workspace / 'case'
        generate(self.root)
        self.recipe_path = self.root / 'recipe.json'
        self.spec_path = self.root / 'case.json'
        self.registry_path = self.workspace / 'approval registry.json'

    def configure_simulated_session(self):
        """Test-only evidence provider. No VST, Windows runtime or model is executed."""
        recipe = read_json(self.recipe_path)
        spec = read_json(self.spec_path)
        spec['profile_id'] = 'own-smf-test'
        spec['split_seal_ref'] = 'test commitment'
        self.spec_path.write_bytes(json_bytes(spec))
        roles = {'host': 'host test.exe', 'plugin': 'plugin test.vst3', 'state': 'state test.bin'}
        for name in roles.values():
            path = self.root / name
            path.write_bytes(('simulation only ' + name).encode())
            recipe['renderer']['artifacts'][name] = file_sha(path)
        # For this test profile the attended evidence carries the anchors.
        del recipe['activity']
        self.recipe_path.write_bytes(json_bytes(recipe))
        return recipe, spec, roles

    def trace(self, recipe, spec, roles, tech, *, old_anchors=None):
        trace = {'schema': 'FM1-STEPPA-HOST-TRACE/1', 'platform': 'Windows x86-64', 'offline': True,
                 'host': recipe['renderer']['name'], 'host_version': recipe['renderer']['version'],
                 'source_sha256': tech['smf']['sha256'], 'recipe_sha256': tech['recipe_sha256'],
                 'roles': roles, 'components': recipe['renderer']['artifacts'], 'runs': []}
        tempos = [{k: row[k] for k in ('tick', 'us_per_quarter')} for row in tech['smf']['tempo_map']]
        for index in (0, 1):
            serial = f'repeat{index + 1}'
            outputs = {}
            for bus, qa in tech['buses'].items():
                wav = qa['audio']['repeats'][index]
                first, last = wav['first_active_frame'], wav['last_active_frame']
                anchors = [{'frame': f, 'frames': 16,
                            'pcm_sha256': pcm_anchor(self.root / serial / f'{bus}.wav', f, 16)}
                           for f in (first, last - 15)]
                if old_anchors:
                    anchors = old_anchors['runs'][index]['captures'][bus]['anchors']
                outputs[bus] = {'wav_sha256': wav['wav_sha256'], 'pcm_sha256': wav['pcm_sha256'],
                                'calibration_sha256': qa['calibration'][index]['wav_sha256'],
                                'pdc_frames': 0, 'latency_frames': DELAY, 'anchors': anchors}
            trace['runs'].append({'render_id': serial, 'reset_id': serial + '-test-reset',
                                  'tempo_map': tempos, 'routes': spec['routes'],
                                  'events': sorted(expected_trace_events(tech['smf']), key=lambda e: e['tick']),
                                  'preroll_frames': recipe['preroll_frames'], 'tail_frames': recipe['tail_frames'],
                                  'captures': outputs})
        return trace

    def trust(self, technical_sha, trace, *, override=None, remove=None):
        path = self.root / 'host-trace.json'
        path.write_bytes(json_bytes(trace))
        document, _ = project(self.root, technical_sha)
        grants = [{'case_id': document['case_id'], 'asset_id': row['asset_id'], 'sha256': row['sha256'], 'purpose': 'internal_eval', 'decision': 'allowed',
                   'authority_ref': 'synthetic review authority', 'evidence_ref': 'test grant',
                   'checked_utc': '2026-12-07T00:00:00Z'}
                  for row in document['assets'] if row['asset_id'] != remove]
        if override is not None:
            role, decision = override
            case_asset = next(x for x in document['assets'] if x['asset_id'] == role)
            source = next(x for x in grants if x['asset_id'] == case_asset['asset_id'])
            grants.append({**source, 'decision': decision})
        sessions = [{'case_id': document['case_id'], 'technical_sha256': technical_sha,
                     'spec_sha256': file_sha(self.spec_path), 'trace_sha256': file_sha(path),
                     'evidence_ref': 'independently simulated session validation'}]
        self.registry_path.write_bytes(json_bytes({'schema': REGISTRY_SCHEMA, 'grants': grants,
                                                   'sessions': sessions}))
        digest = file_sha(self.registry_path)
        return digest, approvals(self.registry_path, digest)

    def test_scientific_json_csv_and_tamper(self):
        technical = seal(self.root)
        digest = seal_corpus(self.root, technical)
        document = verify_corpus(self.root, digest)
        self.assertEqual(document['admission'], 'diagnostic')
        self.assertEqual(document['metadata_mask']['event_ids'], [])
        self.assertEqual(document['timing']['audio_origin_samples'], PREROLL + DELAY)
        self.assertEqual(document['timing']['host_tempos'], [])
        self.assertEqual(document['renders'][0]['render_mode'], 'diagnostic_unattested')
        for kind, columns in CSV_FIELDS.items():
            raw = (self.root / f'{kind}.csv').read_bytes()
            self.assertTrue(raw.startswith((columns + '\r\n').encode()))
            self.assertNotIn(b'\n', raw.replace(b'\r\n', b''))
        notes = list(csv.DictReader(io.StringIO((self.root / 'notes.csv').read_text())))
        self.assertEqual([row['velocity'] for row in notes], ['1', '86', '92'])
        self.assertEqual(notes[0]['release_velocity'], '0')
        with (self.root / 'notes.csv').open('ab') as stream:
            stream.write(b'drift')
        with self.assertRaisesRegex(ValueError, 'asset SHA'):
            verify_corpus(self.root, digest)

    def test_stale_calibration_shift_of_2757_detected_in_the_fixture(self):
        for wav in self.root.glob('repeat*/*.wav'):
            if not wav.name.endswith('.sync.wav'):
                shift_audio(wav, 2757)
        measured = measure_package(self.root)
        self.assertIn('audio_anchor_mismatch', measured['review_reasons'])
        self.assertEqual(measured['buses']['mix']['calibration'][0]['offset_frames'], [32, 32])

    def test_old_independent_anchor_rejects_resealed_wav_and_declared_sync(self):
        recipe, spec, roles = self.configure_simulated_session()
        older = self.trace(recipe, spec, roles, measure_package(self.root))
        for wav in self.root.glob('repeat*/*.wav'):
            if not wav.name.endswith('.sync.wav'):
                shift_audio(wav, 2757)
        technical = seal(self.root)
        measured = measure_package(self.root)
        self.assertEqual(measured['technical_status'], 'checks_passed')
        trace = self.trace(recipe, spec, roles, measured, old_anchors=older)
        _, registry = self.trust(technical, trace)
        doc, _ = project(self.root, technical, registry)
        self.assertIn('BLOCKED_ALIGNMENT', doc['reasons'])

    def test_declared_mute_keeps_legitimate_silence(self):
        recipe = read_json(self.recipe_path)
        recipe['activity']['quiet_buses'] = {'lead': 'intentional muted lead control'}
        del recipe['activity']['first_active_frames']['lead']
        self.recipe_path.write_bytes(json_bytes(recipe))
        for repeat in ('repeat1', 'repeat2'):
            write_wav(self.root / repeat / 'lead.wav', [0] * FRAMES)
        measured = measure_package(self.root)
        self.assertEqual(measured['technical_status'], 'checks_passed')
        self.assertIsNone(measured['buses']['lead']['audio']['repeats'][0]['first_active_frame'])

    def test_route_swap_and_tempo_default_without_host_evidence(self):
        recipe = read_json(self.recipe_path)
        a, b = recipe['routing']
        a['bus'], b['bus'] = b['bus'], a['bus']
        self.recipe_path.write_bytes(json_bytes(recipe))
        first = seal(self.root)
        with self.assertRaisesRegex(ValueError, 'BLOCKED_ROUTING'):
            project(self.root, first)
        (self.root / 'manifest.json').unlink()
        a['bus'], b['bus'] = b['bus'], a['bus']
        source = self.root / 'source.mid'
        smf = MidiFile(source)
        smf.tracks[0][:] = [msg for msg in smf.tracks[0] if msg.type != 'set_tempo']
        smf.save(source)
        recipe['midi_sha256'] = file_sha(source)
        self.recipe_path.write_bytes(json_bytes(recipe))
        technical = seal(self.root)
        blocked, _ = project(self.root, technical)
        self.assertIn('BLOCKED_TIMING', blocked['reasons'])
        self.assertEqual(blocked['timing']['tempo_source'], 'smf_default')

    def test_wet_echo_is_acoustics_and_multibus_has_one_command_role(self):
        recipe = read_json(self.recipe_path)
        spec = read_json(self.spec_path)
        recipe['buses']['lead_wet'] = 'lead_wet'
        recipe['routing'].append({**recipe['routing'][1], 'bus': 'lead_wet'})
        for repeat in ('repeat1', 'repeat2'):
            folder = self.root / repeat
            shutil.copyfile(folder / 'lead.wav', folder / 'lead_wet.wav')
            shutil.copyfile(folder / 'lead.sync.wav', folder / 'lead_wet.sync.wav')
        spec['routes'].append({**spec['routes'][1], 'route_id': 'lead-wet', 'bus': 'lead_wet'})
        spec['acoustic'] = [{'case_id': spec['case_id'], 'acoustic_id': 'echo-a', 'parent_note_id': 'n:e:2:3',
                             'render_id': 'repeat1', 'route_id': 'lead-wet', 'label': 'echo',
                             'onset_frame': 32000, 'end_frame': 34000,
                             'evidence_id': 'repeat1-lead_wet', 'certainty': 'verified'}]
        self.recipe_path.write_bytes(json_bytes(recipe))
        self.spec_path.write_bytes(json_bytes(spec))
        doc, tables = project(self.root, seal(self.root))
        self.assertEqual(len(doc['routes']), 3)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(tables['notes'].decode())))), 3)
        echoes = list(csv.DictReader(io.StringIO(tables['acoustic'].decode())))
        self.assertEqual(echoes[0]['label'], 'echo')

    def test_permission_on_identical_sync_bytes_does_not_authorize_another_asset_id(self):
        recipe, spec, roles = self.configure_simulated_session()
        technical = seal(self.root)
        trace = self.trace(recipe, spec, roles, measure_package(self.root))
        _, registry = self.trust(technical, trace, remove='repeat2-mix-sync')
        self.assertIn('BLOCKED_RIGHTS', project(self.root, technical, registry)[0]['reasons'])

    def test_dominant_echo_outside_attested_latency_is_not_a_valid_anchor(self):
        recipe, spec, roles = self.configure_simulated_session()
        recipe['calibration']['radius_frames'] = 256
        self.recipe_path.write_bytes(json_bytes(recipe))
        for repeat in ('repeat1', 'repeat2'):
            signal = [0] * FRAMES
            for marker in recipe['calibration']['marker_frames']:
                signal[marker + DELAY] = 900000
                signal[marker + DELAY + 130] = 3000000
            for filename in (self.root / repeat).glob('*.sync.wav'):
                write_wav(filename, signal)
        technical = seal(self.root)
        tech = measure_package(self.root)
        self.assertEqual(tech['buses']['mix']['calibration'][0]['offset_frames'], [162, 162])
        _, registry = self.trust(technical, self.trace(recipe, spec, roles, tech))
        self.assertIn('BLOCKED_ALIGNMENT', project(self.root, technical, registry)[0]['reasons'])

    def test_mutated_host_tempo_route_and_event_order_remain_blocked_with_grants(self):
        recipe, spec, roles = self.configure_simulated_session()
        technical = seal(self.root)
        tech = measure_package(self.root)
        for key, reason in [('tempo_map', 'BLOCKED_TIMING'),
                            ('routes', 'BLOCKED_ROUTING'), ('events', 'BLOCKED_TIMING')]:
            with self.subTest(key=key):
                trace = self.trace(recipe, spec, roles, tech)
                trace['runs'][1][key] = list(reversed(trace['runs'][1][key]))
                _, registry = self.trust(technical, trace)
                document, _ = project(self.root, technical, registry)
                self.assertEqual(document['admission'], 'blocked')
                self.assertIn(reason, document['reasons'])

    def test_host_component_bytes_and_trace_required(self):
        recipe, spec, roles = self.configure_simulated_session()
        technical = seal(self.root)
        doc, _ = project(self.root, technical)
        self.assertIn('BLOCKED_HOST', doc['reasons'])
        (self.root / 'state test.bin').write_bytes(b'different state')
        self.assertIn('renderer_artifact_mismatch', measure_package(self.root)['review_reasons'])
        with self.assertRaisesRegex(ValueError, 'sealed manifest'):
            project(self.root, technical)

    def test_derived_file_unknown_denied_and_wrong_purpose_block_real_use(self):
        recipe, spec, roles = self.configure_simulated_session()
        technical = seal(self.root)
        trace = self.trace(recipe, spec, roles, measure_package(self.root))
        for override in [('repeat1-mix', 'denied'), ('notes', 'unknown'), ('spec', 'denied')]:
            with self.subTest(override=override):
                _, registry = self.trust(technical, trace, override=override)
                document, _ = project(self.root, technical, registry)
                self.assertIn('BLOCKED_RIGHTS', document['reasons'])
        registry_sha, registry = self.trust(technical, trace, remove='events')
        self.assertIn('BLOCKED_RIGHTS', project(self.root, technical, registry)[0]['reasons'])
        with self.assertRaisesRegex(ValueError, 'trusted registry SHA'):
            approvals(self.registry_path, '0' * 64)
        raw = read_json(self.registry_path)
        mix = next(asset for asset in project(self.root, technical)[0]['assets']
                   if asset['asset_id'] == 'repeat1-mix')
        raw['grants'] = [{**entry, 'purpose': 'distribution'} if entry['sha256'] == mix['sha256']
                         else entry for entry in raw['grants']]
        self.registry_path.write_bytes(json_bytes(raw))
        registry_sha = file_sha(self.registry_path)
        registry = approvals(self.registry_path, registry_sha)
        sealed = seal_corpus(self.root, technical, registry)
        with patch('engine_bridge.subprocess.run') as child, self.assertRaisesRegex(ValueError, 'BLOCKED_RIGHTS'):
            run_engine(self.root, sealed, HYBRID / 'DETTATO-MANIFEST.json', HYBRID,
                       sys.executable, self.workspace / 'out', registry_path=self.registry_path, registry_sha=registry_sha)
        child.assert_not_called()

    def test_holdout_and_proprietary_profiles_have_no_open_route(self):
        spec = read_json(self.spec_path)
        spec['split'] = 'holdout'
        self.spec_path.write_bytes(json_bytes(spec))
        with patch('corpus.verify') as verify_technical, self.assertRaisesRegex(ValueError, 'holdout'):
            project(self.root, None)
        verify_technical.assert_not_called()
        for source, code in [('maker_aux', 'BLOCKED_METADATA'), ('stems_aux', 'BLOCKED_STEMS_SAMPLE')]:
            spec.update(split='development', source_kind=source, routes=[])
            self.spec_path.write_bytes(json_bytes(spec))
            with patch('corpus.verify') as verify_technical:
                document, _ = project(self.root, None)
            verify_technical.assert_not_called()
            self.assertEqual(document['reasons'], [code])
            self.assertEqual(document['metadata_mask']['event_ids'], [])

    def alignment_for_test(self, recipe, spec, roles, tech, technical, *, delta=0, pdc=(0, 0)):
        trace = self.trace(recipe, spec, roles, tech)
        # Vary just the MIX bus; stable and different PDC on other buses is allowed.
        trace['runs'][0]['captures']['mix'].update(latency_frames=DELAY - delta // 2, pdc_frames=pdc[0])
        trace['runs'][1]['captures']['mix'].update(latency_frames=DELAY + (delta + 1) // 2, pdc_frames=pdc[1])
        _, registry = self.trust(technical, trace)
        return project(self.root, technical, registry)[0]

    def test_trace_latency_near_2ms_at_fixture_rate(self):
        recipe, spec, roles = self.configure_simulated_session()
        tech = measure_package(self.root)
        technical = seal(self.root)
        self.assertEqual(RATE, 44100)
        for delta, admission in ((88, 'ready'), (89, 'blocked'), (160, 'blocked')):
            with self.subTest(delta=delta):
                doc = self.alignment_for_test(recipe, spec, roles, tech, technical, delta=delta)
                self.assertEqual(doc['admission'], admission)
                self.assertEqual(doc['reasons'], ['BLOCKED_ALIGNMENT'] if admission == 'blocked' else [])

    def test_trace_latency_exact_2ms_at_48khz_is_inclusive(self):
        recipe, spec, roles = self.configure_simulated_session()
        for path in self.root.glob('repeat*/*.wav'):
            with wave.open(str(path), 'rb') as stream:
                settings = stream.getparams()
                pcm = stream.readframes(settings.nframes)
            with wave.open(str(path), 'wb') as stream:
                stream.setparams(settings)
                stream.setframerate(48000)
                stream.writeframes(pcm)
        tech = measure_package(self.root)
        technical = seal(self.root)
        self.assertEqual(tech['review_reasons'], [])
        for delta, admission in ((96, 'ready'), (97, 'blocked')):
            with self.subTest(delta=delta):
                doc = self.alignment_for_test(recipe, spec, roles, tech, technical, delta=delta)
                self.assertEqual(doc['admission'], admission)
                self.assertEqual(doc['reasons'], ['BLOCKED_ALIGNMENT'] if admission == 'blocked' else [])

    def test_trace_requires_same_pdc_across_repeats_per_bus_only(self):
        recipe, spec, roles = self.configure_simulated_session()
        tech = measure_package(self.root)
        technical = seal(self.root)
        for pdc, admission in (((32, 32), 'ready'), ((0, 1024), 'blocked')):
            with self.subTest(pdc=pdc):
                doc = self.alignment_for_test(recipe, spec, roles, tech, technical, pdc=pdc)
                self.assertEqual(doc['admission'], admission)
                self.assertEqual(doc['reasons'], ['BLOCKED_ALIGNMENT'] if admission == 'blocked' else [])

    def run_stock_scoring_fixture(self, predictions, *, known_ends=True):
        recipe, spec, roles = self.configure_simulated_session()
        technical = seal(self.root)
        trace = self.trace(recipe, spec, roles, measure_package(self.root))
        registry_sha, registry = self.trust(technical, trace)
        scientific = seal_corpus(self.root, technical, registry)
        checked = verify_corpus(self.root, scientific, registry, real=True)
        self.assertEqual(checked['admission'], 'ready')  # Test attestation only.
        self.assertEqual(checked['renders'][0]['render_mode'], 'offline_attested')
        output = self.workspace / 'result folder with spaces'
        interpreter = self.workspace / 'Python with spaces' / 'Scripts' / 'python.exe'
        interpreter.parent.mkdir(parents=True)
        shutil.copyfile(sys.executable, interpreter)

        # The stock worker performs its actual ZIP/JSON/CSV/MIDI/summary checks.
        # The test supplies events and mock weights, so it measures the bridge only.
        test_model = self.workspace / 'mock manifest.json'
        weights = {}
        for stage in ('dettato', 'dettato-evidence', 'dettato-grouper', 'dettato-drums'):
            (self.workspace / stage).mkdir()
            for name in ('config.json', 'model.safetensors'):
                path = self.workspace / stage / name
                path.write_bytes(b'simulated test weight, no model')
                weights[f'{stage}/{name}'] = file_sha(path)
        test_model.write_bytes(json_bytes(weights))
        shift = (PREROLL + DELAY) / RATE
        fake = [Event(pitch, onset + shift, end + shift, 'dettato', note_off=end + shift if known_ends else None,
                      model_family='dettato', model_id='dettato-pipeline', model_revision=DETTATO_SHA)
                for pitch, onset, end in predictions]
        __import__('jsonschema')
        __import__('pretty_midi')
        library = SimpleNamespace(Dettato=SimpleNamespace(from_pretrained=lambda _: None))

        def fake_child(argv, *, cwd, check):
            self.assertEqual(Path(argv[0]), interpreter)
            self.assertEqual(argv[1:3], ['-I', '-B'])
            self.assertEqual([p.name for p in cwd.iterdir()], ['mix.wav'])
            self.assertIn(' ', str(cwd))
            self.assertIn(' ', str(Path(argv[8]).parent))
            self.assertTrue(check)
            args = SimpleNamespace(wav=Path(argv[4]), model=test_model, engine='dettato',
                                   sha=DETTATO_SHA, output=Path(argv[8]), device='cpu')
            with (patch.dict(sys.modules, {'dettato': library}),
                  patch('pipeline.Dettato') as adapter,
                  patch('pipeline.digest', side_effect=lambda p: DETTATO_SHA if p == test_model else file_sha(p))):
                adapter.return_value.transcribe_raw.return_value = fake
                analyze(args)

        with (patch('engine_bridge.subprocess.run', side_effect=fake_child),
              patch('engine_bridge.runtime_identity',
                    return_value={'packages': {'dettato': {'version': '2.0.1'}}, 'simulated': True})):
            receipt = run_engine(self.root, scientific, HYBRID / 'DETTATO-MANIFEST.json', HYBRID,
                                 interpreter, output, registry_path=self.registry_path, registry_sha=registry_sha)
        measurement = self.workspace / 'evaluation'
        result = score_corpus(self.root, scientific, output, receipt, self.registry_path, registry_sha,
                              HYBRID, measurement)
        self.assertEqual(result['metrics_csv_sha256'], file_sha(measurement / 'metrics.csv'))
        self.assertEqual(receipt, file_sha(output / 'receipt.json'))
        return result, output, receipt, scientific, registry_sha

    def test_case_launch_receipt_and_scoring_with_stock_and_simulated_inference(self):
        result, output, receipt, scientific, registry_sha = self.run_stock_scoring_fixture(COMMANDS)
        self.assertEqual([row['metrics']['tp'] for row in result['views']], [3, 3, 3])
        with (output / 'result.zip').open('ab') as stream:
            stream.write(b'tamper')
        with self.assertRaisesRegex(ValueError, 'output hash'):
            score_corpus(self.root, scientific, output, receipt, self.registry_path, registry_sha,
                         HYBRID, self.workspace / 'rejected')

    def test_empty_stock_zip_counts_all_exhaustive_reference_misses(self):
        result, *_ = self.run_stock_scoring_fixture([])
        self.assertEqual(result['unscored']['predictions_without_note_off'], 0)
        for row in result['views']:
            metrics = row['metrics']
            self.assertEqual((metrics['coverage'], metrics['tp'], metrics['fp'], metrics['fn']),
                             ('exhaustive', 0, 0, len(COMMANDS)))
            self.assertIsNone(metrics['precision'])
            self.assertEqual((metrics['recall'], metrics['f1']), (0, 0))

    def test_stock_predictions_with_unknown_note_off_still_mask_complete_view(self):
        result, *_ = self.run_stock_scoring_fixture(COMMANDS, known_ends=False)
        self.assertEqual(result['unscored']['predictions_without_note_off'], len(COMMANDS))
        for row in result['views'][:2]:
            self.assertEqual((row['metrics']['coverage'], row['metrics']['tp']), ('exhaustive', len(COMMANDS)))
        complete = result['views'][2]['metrics']
        self.assertEqual(complete['coverage'], 'none')
        self.assertTrue(all(complete[key] is None for key in ('tp', 'fp', 'fn', 'precision', 'recall', 'f1')))

    def test_rejects_zip_wrong_structure_and_provenance(self):
        root = self.workspace
        mix = self.root / 'repeat1' / 'mix.wav'
        bad = root / 'bad.zip'
        with zipfile.ZipFile(bad, 'w') as archive:
            archive.writestr('../events.json', b'[]')
        with self.assertRaisesRegex(ValueError, 'inventory'):
            validate_result(bad, mix, HYBRID)
        with zipfile.ZipFile(bad, 'w') as archive:
            for name in ('report.json', 'events.json', 'events.csv', 'events.mid',
                         'rejected-events.json', 'midi-provenance.json', 'consensus.json'):
                archive.writestr(name, b'{}')
        with self.assertRaisesRegex(ValueError, 'report or events'):
            validate_result(bad, mix, HYBRID)

    def test_windows_drive_and_unc_paths_with_spaces(self):
        cwd = r'C:\Work Space\Repo'
        relative = r'.venv CPU\Scripts\python.exe'
        self.assertEqual(interpreter_candidate(relative, cwd, windows=True),
                         (r'C:\Work Space\Repo\.venv CPU\Scripts\python.exe', True))
        unc = r'\\server\Share Name\venv\Scripts\python.exe'
        self.assertEqual(interpreter_candidate(unc, cwd, windows=True), (unc, True))
        self.assertEqual(interpreter_candidate('python.exe', cwd, windows=True),
                         (r'C:\Work Space\Repo\python.exe', False))
        with self.assertRaisesRegex(ValueError, 'drive-relative'):
            interpreter_candidate(r'D:Scripts\python.exe', cwd, windows=True)

    def test_native_interpreter_runs_from_other_cwd_and_resolves_relative_path(self):
        # Runs on Windows too when the suite is run there with this venv.
        python = Path(sys.executable)
        work = self.workspace / 'child temp with spaces'
        work.mkdir()
        relative = Path(python.name)
        executable = resolve_python(relative, cwd=python.parent)
        completed = subprocess.run([str(executable), '-I', '-c', 'import os; print(os.getcwd())'],
                                   cwd=work, capture_output=True, text=True, check=True)
        self.assertEqual(Path(completed.stdout.strip()).resolve(), work.resolve())


class ScientificMatcherTests(unittest.TestCase):
    def test_cardinality_primary_and_alternative_identity(self):
        refs = [('r0', 0, 100000), ('r1', 40000, 140000)]
        self.assertEqual(match(refs, [('p0', 25000, None), ('p1', 70000, None)],
                               tolerance=30000)['tp'], 2)
        report = match(refs, [('p0', 20000, None)])
        self.assertEqual(report['ambiguous_reference_ids'], ['r0', 'r1'])
        self.assertEqual(report['ambiguous_prediction_ids'], ['p0'])
        self.assertEqual(report['pairs'][0]['reference_id'], 'r0')

    def test_inclusive_50ms_and_20ms_onsets_and_fractional_end_boundaries(self):
        for tolerance in (50000, 20000):
            for delta in (tolerance - 1, tolerance, tolerance + 1):
                for sign in (-1, 1):
                    reference = [('r', 100000, 300000)]
                    predicted = [('p', 100000 + sign * delta, 300000)]
                    self.assertEqual(match(reference, predicted, tolerance=tolerance)['tp'],
                                     int(delta <= tolerance))
        for duration in (200000, 400003):
            limit = max(250000, duration) // 5
            for error in (limit - 1, limit, limit + 1):
                self.assertEqual(match([('r', 0, duration)], [('p', 0, duration + error)],
                                       full=True)['tp'], int(error <= limit))
        self.assertEqual(command_clock({'ppq': 3, 'tempos': [{'tick': 0, 'us_per_quarter': 500000}]})
                         (1) + Fraction(1, 10), Fraction(5_000_003, 30))

    def test_attack_and_complete_use_independent_optima(self):
        reference = [('r', 0, 200000)]
        predictions = [('p0', 1000, 290000), ('p1', 2000, 200000)]
        self.assertEqual(match(reference, predictions)['pairs'][0]['prediction_id'], 'p0')
        self.assertEqual(match(reference, predictions, full=True)['pairs'][0]['prediction_id'], 'p1')
        tied = match([('r', 0, 250000)], [('p0', 20000, 260000), ('p1', 20000, 250000)], full=True)
        self.assertEqual(tied['pairs'][0]['prediction_id'], 'p1')
        self.assertEqual(tied['ambiguous_reference_ids'], [])

    def test_per_role_and_partial_statistics(self):
        notes = [{'note_id': 'a', 'role': 'lead', 'pitch': 48, 'start_us': 0, 'end_us': 100000},
                 {'note_id': 'b', 'role': 'bass_1', 'pitch': 48, 'start_us': 0, 'end_us': 100000}]
        predicted = [{'prediction_id': 'p', 'role': 'bass_1', 'pitch': 48, 'start_us': 0, 'end_us': 100000}]
        lead = score_view('case', 'p', notes, predicted, role='lead', coverage='partial', view='attack')
        self.assertEqual(lead['metrics']['fn'], 1)
        for key in ('fp', 'precision', 'f1'):
            self.assertIsNone(lead['metrics'][key])
        total = score_view('case', 'p', notes, predicted, role='aggregate',
                           coverage='exhaustive', view='attack')
        self.assertEqual(total['metrics']['tp'], 1)
        self.assertEqual(total['ambiguous_reference_ids'], ['a', 'b'])

    def test_raw_running_status_same_tick_and_own_marker_lookalike(self):
        mid = MidiFile(type=0)
        track = MidiTrack()
        mid.tracks.append(track)
        for i in range(10):
            track.append(Message('note_on', channel=13 + i % 3, note=40 + i, velocity=100))
        for i in range(10):
            track.append(Message('note_off', channel=13 + i % 3, note=40 + i, time=60 if i == 0 else 0))
        file = io.BytesIO()
        mid.save(file=file)
        midi = inspect_smf(file.getvalue())
        routes = [{'track_index': 0, 'channel': channel, 'role': 'lead', 'route_id': f'c{channel}'}
                  for channel in (14, 15, 16)]
        events, notes = command_tables('case', midi, routes)
        self.assertEqual(len(notes), 10)
        self.assertTrue(all(row['class'] == 'musical' for row in events[:-1]))
        self.assertEqual((events[0]['status_hex'], events[0]['data_hex']), ('9d', '2864'))
        self.assertTrue(all(row['pair_status'] == 'paired' for row in notes))

    def test_overlapping_same_channel_does_not_invent_release_pair(self):
        mid = MidiFile(type=0)
        mid.tracks.append(MidiTrack([Message('note_on', note=48, velocity=60),
                                    Message('note_on', note=48, velocity=70, time=10),
                                    Message('note_off', note=48, time=10),
                                    Message('note_off', note=48, time=10)]))
        stream = io.BytesIO()
        mid.save(file=stream)
        midi = inspect_smf(stream.getvalue())
        events, notes = command_tables('case', midi,
                                       [{'track_index': 0, 'channel': 1, 'role': 'bass_1', 'route_id': 'b'}])
        self.assertEqual((events[1]['status_hex'], events[1]['data_hex']), ('90', '3046'))
        self.assertEqual([row['pair_status'] for row in notes], ['overlap_ambiguous'] * 2)
        self.assertTrue(all(row['off_event_id'] is None for row in notes))

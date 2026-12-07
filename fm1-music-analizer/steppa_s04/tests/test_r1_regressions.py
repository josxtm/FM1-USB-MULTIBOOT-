"""Audit controls exercised against the original PR before the R1 implementation."""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from mido import Message, MidiFile

S04 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(S04), str(S04.parent / 'hybrid')]

from engine_bridge import HYBRID, run_engine
from fixture import FRAMES, generate, write_wav
from manifest import json_bytes, measure_package, read_json, seal
from wave_qa import file_sha


class OriginalFindings(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='root with spaces ')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / 'case'
        generate(self.root)
        self.recipe_path = self.root / 'recipe.json'
        self.recipe = read_json(self.recipe_path)

    def update_recipe(self):
        self.recipe_path.write_bytes(json_bytes(self.recipe))

    def test_scientific_contract_and_matcher_entry_points(self):
        import corpus
        import matching

        self.assertEqual(corpus.SCHEMA_VERSION, '1.0.0')
        actual = matching.match(
            [('r', 0, 200000)], [('p', 50001, 250001)], full=True
        )
        self.assertEqual(actual['tp'], 0)

    def test_forbidden_rights_do_not_launch_worker(self):
        self.recipe['provenance']['rights'] = 'evaluation prohibited'
        self.update_recipe()
        digest = seal(self.root)
        with patch('engine_bridge.subprocess.run') as launcher:
            with self.assertRaises((ValueError, OSError)):
                run_engine(self.root, digest, Path('model'), HYBRID, sys.executable,
                           self.root.with_name('out'))
            launcher.assert_not_called()

    def test_musical_reference_exceeds_valid_wav(self):
        source = self.root / 'source.mid'
        smf = MidiFile(source)
        smf.tracks[1].insert(-1, Message('note_on', note=48, velocity=65, time=4200))
        smf.tracks[1].insert(-1, Message('note_off', note=48, time=120))
        smf.save(source)
        self.recipe['midi_sha256'] = file_sha(source)
        self.update_recipe()
        self.assertIn('midi_outside_audio', measure_package(self.root)['review_reasons'])

    def test_silent_mix_with_active_notes(self):
        for repeat in ('repeat1', 'repeat2'):
            write_wav(self.root / repeat / 'mix.wav', [0] * FRAMES)
        self.assertIn('unexpected_silence', measure_package(self.root)['review_reasons'])

    def test_fictitious_renderer_digest(self):
        self.recipe['renderer']['artifacts'] = {'missing-host.exe': '0' * 64}
        self.update_recipe()
        self.assertIn('renderer_artifact_mismatch', measure_package(self.root)['review_reasons'])

    def test_windows_interpreter_resolution_before_child_cwd(self):
        from engine_bridge import resolve_python

        directory = self.root.parent / 'installation with spaces' / 'Scripts'
        directory.mkdir(parents=True)
        executable = directory / 'python.exe'
        executable.touch()
        reference = executable.relative_to(self.root.parent)
        self.assertEqual(resolve_python(reference, cwd=self.root.parent), executable.resolve())

    def test_zero_exit_with_invalid_zip_cannot_publish(self):
        from engine_bridge import validate_result

        archive = self.root / 'invalid.zip'
        archive.write_bytes(b'zero exit is not proof of ZIP validity')
        with self.assertRaises(ValueError):
            validate_result(archive, self.root / 'repeat1' / 'mix.wav', HYBRID)

"""Integration of the opt-in export guard; stock archive validator is mocked here."""
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from export_candidates import export


class ExactExportTests(unittest.TestCase):
    def run_case(self, end, verify):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            wav = root/'in.wav'
            wav.write_bytes(b'synthetic test double')
            archive = root/'result.zip'
            source = '[{"pitch":60,"onset":19.9,"end":'+end+',"duration":0.1}]'
            with zipfile.ZipFile(archive,'w') as z:
                z.writestr('events.json',source)
                z.writestr('rejected-events.json','[]')
                for name in ('events.csv','events.mid','midi-provenance.json','consensus.json','report.json'):
                    z.writestr(name,'{}')
            with patch('export_candidates.check_wav',return_value={'sample_rate':44100,'frames':882000}), patch('export_candidates.validate_archive',return_value=({'engine':'basic-pitch','model_sha256':'m'},json.loads(source),0)) as validator:
                verify(root,wav,archive,validator)

    def test_normal_bytes(self):
        def verify(root,wav,archive,validator):
            export(wav,archive,root/'stock.json')
            export(wav,archive,root/'exact.json',exact_time=True)
            self.assertEqual((root/'stock.json').read_bytes(),(root/'exact.json').read_bytes())
            self.assertEqual(validator.call_count,2)
        self.run_case('20.0',verify)

    def test_pre_fin(self):
        def verify(root,wav,archive,validator):
            export(wav,archive,root/'exact.json',exact_time=True)
            self.assertIn(b'"end": 19.999999999999999999,',(root/'exact.json').read_bytes())
            validator.assert_called_once()
        self.run_case('19.999999999999999999',verify)

    def test_outside_and_rollback(self):
        def verify(root,wav,archive,validator):
            out = root/'existing.json';out.write_bytes(b'old')
            for path in (out,root/'new.json'):
                with self.assertRaisesRegex(ValueError,'INTERVAL'):
                    export(wav,archive,path,exact_time=True)
            validator.assert_not_called()
            self.assertEqual(out.read_bytes(),b'old')
            self.assertFalse((root/'new.json').exists())
            self.assertFalse(list(root.glob('.fm1-candidates-*')))
        self.run_case('20.000000000000000001',verify)

    def test_no_overwrite(self):
        def verify(root,wav,archive,validator):
            out=root/'exact.json'
            export(wav,archive,out,exact_time=True)
            before=out.read_bytes()
            with self.assertRaises(FileExistsError):
                export(wav,archive,out,exact_time=True)
            self.assertEqual(out.read_bytes(),before)
            self.assertFalse(list(root.glob('.fm1-candidates-*')))
        self.run_case('20.0',verify)

"""Cross-backend invariants for the v1 contract and unified CLI."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from lab_contract import MIDI, PANEL, PROFILES, SCHEMA, WASM_MODES, example, full_example, plan
import lab_dispatch as lab

NATIVE = ('native-felucca-184', 'native-v15', 'native-tether-12',
          'native-pcm24-v15', 'native-pcm24-felucca-184')
WASM = ('workbench-v14', 'sloop-wasm', 'felucca-wasm', 'pocket-v15')
NOTE = dict(at_ms=20, type='note_on', channel=1, note=60, velocity=100)
KEY = dict(at_ms=10, type='key', index=26, down=True)


class Convergence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'new'

    def cli(self, name, *args):
        path = self.root.with_suffix('.json')
        path.write_text(json.dumps(example(name)))
        argv = ['lab_dispatch.py', str(path), '--root', str(self.root), *args]
        with patch.object(sys, 'argv', argv), patch('sys.stdout', new_callable=io.StringIO) as out:
            code = lab.main()
        return code, json.loads(out.getvalue())

    def test_exact_profile_set_and_native_examples(self):
        self.assertEqual(SCHEMA, 'fm1.emulator.test/v1')
        self.assertEqual(set(PROFILES), set(NATIVE + WASM) | {'candidate-pcm24-v15', 'candidate-pcm24-felucca-184'})
        for name in NATIVE:
            result = plan(full_example(name))
            self.assertEqual(result['mode'], 'FULL_SYSTEM')
            self.assertEqual(set(result['capabilities']), set(PROFILES[name]['capabilities']))
            self.assertEqual(set(result['capabilities'].values()), {'NOT_EXECUTED'})
        for name in WASM:
            self.assertIn(plan(example(name))['mode'], WASM_MODES)
            with self.assertRaises(ValueError):
                full_example(name)

    def test_no_cross_backend_transport_or_capabilities(self):
        for name in WASM:
            r = example(name)
            for request in (dict(r, capabilities=[MIDI]), dict(r, mode='FULL_SYSTEM'),
                            dict(r, events=[dict(NOTE, transport='usb')]),
                            dict(r, events=[dict(KEY, transport='usb')]),
                            dict(r, events=[dict(NOTE, transport='virtual')])):
                with self.assertRaises(ValueError):
                    lab.dispatch(request, self.root, trusted_lab=True)
        for name in NATIVE:
            r = full_example(name)
            for request in (dict(r, events=[KEY, *r['events']]),
                            dict(r, capabilities=['midi.virtual.input']), dict(r, events=[NOTE])):
                with self.assertRaises(ValueError):
                    plan(request)
        self.assertFalse(self.root.exists())

    def test_virtual_panel_bounds_and_mixed_timeline(self):
        button = dict(KEY, type='button', index=13)
        encoder = dict(at_ms=12, type='encoder', index=6, delta=-32)
        for name in WASM:
            r = dict(example(name), duration_ms=100, capabilities=[PANEL])
            plan(dict(r, events=[button, KEY, encoder, NOTE]))
            plan(dict(r, events=[KEY] * 64))
            for events in ([NOTE, KEY], [KEY] * 65, [dict(KEY, index=27)], [dict(KEY, down=1)],
                           [dict(button, index=14)], [dict(encoder, index=7)], [dict(encoder, delta=0)],
                           [dict(encoder, delta=True)], [dict(encoder, delta=33)], [dict(KEY, at_ms=100)]):
                with self.assertRaises(ValueError):
                    plan(dict(r, events=events))

    def test_approval_is_strict_and_no_fallback(self):
        for name in NATIVE + WASM:
            result = lab.dispatch(example(name), self.root, 'engine', 'fw', trusted_lab=1)
            self.assertEqual(result['status'], 'NOT_EXECUTED')
            self.assertIn('approval', result['reason'])
            self.assertEqual(result['profile'], name)
        with self.assertRaises(ValueError):
            lab.dispatch(example('native-v15'), self.root, kit='kit')
        self.assertFalse(self.root.exists())

    def test_invalid_cli_combinations_never_execute(self):
        for name, args in [('native-v15', ['--kit', 'kit']),
                           ('native-v15', ['--verify-only', '--receipt-sha256', '0'*64]),
                           ('pocket-v15', ['--receipt-sha256', '0'*64]),
                           ('sloop-wasm', ['--verify-only', '--kit', 'kit'])]:
            code, result = self.cli(name, *args)
            self.assertEqual((code, result['status']), (2, 'ERROR'))
        self.assertFalse(self.root.exists())

    def test_missing_verifier_stops_before_execution(self):
        with patch.dict(sys.modules, lab_wasm_verify=None), patch.object(lab, 'dispatch') as launch:
            code, result = self.cli('pocket-v15', '--verify-only')
            self.assertEqual((code, result['status']), (2, 'NOT_EXECUTED'))
            self.assertIn('WASM receipt verification unavailable', result['reason'])
            launch.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_verification_status_and_external_pin(self):
        with patch('lab_wasm_verify.verify_wasm_receipt') as read, patch.object(lab, 'dispatch') as launch:
            read.return_value = {'status': 'RECEIPT_VERIFIED'}
            pin = '3'*64
            self.assertEqual(self.cli('sloop-wasm', '--verify-only', '--receipt-sha256', pin)[0], 0)
            read.assert_called_once_with(self.root, example('sloop-wasm'), expected_receipt_sha256=pin)
            read.return_value = {'status': lab.OK}
            self.assertEqual(self.cli('sloop-wasm', '--verify-only')[0], 2)
            launch.assert_not_called()
        with patch.object(lab, 'dispatch', return_value={'status': 'RECEIPT_VERIFIED'}):
            self.assertEqual(self.cli('sloop-wasm')[0], 2)


if __name__ == '__main__':
    unittest.main()

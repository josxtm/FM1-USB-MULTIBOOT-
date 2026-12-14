"""Contract, USB and receipt regressions. No binaries or hardware required."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab_contract import (DESCRIPTOR, DUPLEX, FELUCCA, HELLO, MIDI, NATIVE, PANEL,
                          PCM24, S16, S24, example, plan)
from lab_dispatch import (HEADER, ISOLATION, OK, digest, dispatch, midi_packets,
                          usb_events, verify_receipt)
from lab_native import QUERIES, scripts, settings
from verify_dispatch import scenarios


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.cases = dict(scenarios())

    def test_examples_are_pinned(self):
        for label, request in self.cases.items():
            with self.subTest(case=label):
                self.assertEqual(plan(request)['status'], 'PLANNED_NOT_EXECUTED')
                other = NATIVE if request['engine_sha256'] == PCM24 else PCM24
                with self.assertRaises(ValueError):
                    plan(dict(request, engine_sha256=other))

    def test_no_profile_substitution(self):
        for name, cap in [('native-v15', S24), ('native-pcm24-v15', S16),
                          ('native-pcm24-felucca-184', S24),
                          ('native-pcm24-v15', DESCRIPTOR), ('native-felucca-184', HELLO)]:
            with self.assertRaises(ValueError):
                plan(dict(example(name), capabilities=[cap]))
        with self.assertRaises(ValueError):
            plan(dict(example('native-pcm24-v15'), subject_sha256=FELUCCA))

    def test_note_routing_and_silence(self):
        active = settings(self.cases['candidate24'])
        self.assertEqual(active['keys'], '1000:m903c64,1600:m803c00')
        self.assertEqual(active['usb_events'], [[2000, '903c64'], [2400, '803c00']])
        quiet = settings(self.cases['quiet24'])
        self.assertEqual((quiet['keys'], quiet['usb_events']), ('', []))

    def test_physical_or_ambiguous_transport_rejected(self):
        request = self.cases['candidate24']
        for values in ({'transport': 'din'}, {'transport': 'usb', 'at_ms': 2760},
                       {'transport': 'usb', 'type': 'sysex'}, {'transport': 'usb', 'data': 'ff'}):
            with self.assertRaises(ValueError):
                plan(dict(request, events=[dict(request['events'][0], **values)]))
        with self.assertRaises(ValueError):
            plan(dict(request, capabilities=[S24]))
        with self.assertRaises(ValueError):
            plan(dict(request, capabilities=[DUPLEX]))

    def test_fixed_probes_count_toward_quota(self):
        r = self.cases['native-felucca-184']
        with self.assertRaises(ValueError):
            plan(dict(r, events=[r['events'][0]]*59))
        with self.assertRaises(ValueError):
            plan(dict(r, duration_ms=1900, capabilities=[PANEL], events=[]))

    def test_trust_is_explicit(self):
        with patch('lab_dispatch.native_shot') as shot:
            result = dispatch(self.cases['candidate24'], 'unused', 'x', 'y', trusted_lab='yes')
            self.assertEqual(result['status'], 'NOT_EXECUTED')
            shot.assert_not_called()


class UsbTests(unittest.TestCase):
    def test_ack_required_even_if_requested_message_logged(self):
        m = dict(usb_events=[[2000, '903c64']], duration_ms=2800)
        log = ('[  2001 ms] usb out: 90 3c 64\nusb   1853: OUT [09, 90, 3c, 64]\n'
               'usb: 12 SIE accesses, 1 packets out, 0 in\n')
        self.assertEqual(usb_events(log, m, [MIDI])[MIDI]['acknowledged_packets'], 1)
        for altered in (log.replace('3c, 64', '3c, 65'), log.replace('1 packets', '0 packets'),
                        log.replace('2001', '1999')):
            with self.assertRaises(ValueError):
                usb_events(altered, dict(m, duration_ms=2800), [MIDI])

    def test_sysex_packing(self):
        self.assertEqual(midi_packets([[0, QUERIES[DESCRIPTOR][0]]]).hex(), '04f07d46044c0500061df700')
        self.assertEqual(midi_packets([[0, QUERIES[HELLO][0]]]).hex(), '04f07d4604505401070102f7')

    def test_missing_descriptor_reply(self):
        m = dict(usb_events=scripts([], [DESCRIPTOR])[1], duration_ms=2200)
        log = ('[  1200 ms] usb out: f0 7d 46 4c 05 00 1d f7\n'
               'usb 1201: OUT [04, f0, 7d, 46, 04, 4c, 05, 00, 06, 1d, f7, 00]\n'
               'usb: 12 SIE accesses, 1 packets out, 0 in\n')
        with self.assertRaisesRegex(ValueError, 'SysEx'):
            usb_events(log, m, [DESCRIPTOR])


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/'job'
        self.request = example('native-felucca-184')
        with patch('lab_dispatch.check_inputs'), patch('lab_dispatch.native_shot', self.fixture):
            r = dispatch(self.request, self.root, 'engine', 'fw', trusted_lab=True)
        self.assertEqual(r['status'], OK)

    def fixture(self, r, engine, firmware, d):
        (d/'work').mkdir(parents=True)
        (d/'work/lcd.ppm').write_bytes(HEADER + bytes(240*240*3))
        (d/'engine.log').write_text('fixture')
        files = {str(f.relative_to(d)): dict(bytes=f.stat().st_size, sha256=digest(f))
                 for f in d.rglob('*') if f.is_file()}
        m = dict(settings(r), request_sha256=plan(r)['request_sha256'], isolation=ISOLATION, files=files)
        (d/'manifest.json').write_text(json.dumps(m))

    def test_replay_does_not_run(self):
        with patch('lab_dispatch.native_shot') as shot:
            self.assertEqual(verify_receipt(self.root, self.request)['status'], OK)
            shot.assert_not_called()

    def test_tamper(self):
        for rel in ('receipt.json', 'request.json', 'run/manifest.json', 'run/engine.log', 'run/work/lcd.ppm'):
            path = self.root/rel
            data = path.read_bytes()
            path.write_bytes(b'{}')
            with self.subTest(rel=rel), self.assertRaises(ValueError):
                verify_receipt(self.root, self.request)
            path.write_bytes(data)

    def test_foreign_request(self):
        with self.assertRaises(ValueError):
            verify_receipt(self.root, dict(self.request, duration_ms=2000))

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            dispatch(self.request, self.root, 'engine', 'firmware', trusted_lab=True)


if __name__ == '__main__':
    unittest.main()

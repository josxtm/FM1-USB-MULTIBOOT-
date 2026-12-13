import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lab_contract import example
from lab_dispatch import collect, digest, dispatch, note_script, HEADER


class DispatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.request = example('native-felucca-184')
        self.request['capabilities'] = ['lcd.ppm', 'usb.audio.in.s16le']

    def fixture(self):
        d = self.root/'run'; (d/'work').mkdir(parents=True)
        (d/'work/lcd.ppm').write_bytes(HEADER+bytes(240*240*3))
        (d/'usb.raw').write_bytes(bytes(8))
        (d/'engine.log').write_text('usb audio: 2 ch at 44100 Hz, 4 samples in 2 packets (0 empty, 0 of them underruns) -> usb.raw\n')
        m = dict(mode='FULL_SYSTEM', firmware_sha256=self.request['subject_sha256'], engine_sha256=self.request['engine_sha256'], exit=0, duration_ms=2800, usb=True, keys='', usb_events=[], interpreter=False)
        m['files'] = {p.relative_to(d).as_posix():dict(bytes=p.stat().st_size,sha256=digest(p)) for p in d.rglob('*') if p.is_file()}
        (d/'manifest.json').write_text(json.dumps(m))
        return d

    def test_capture_fixture(self):
        r = collect(self.fixture(), self.request, '')
        self.assertEqual(r['usb.audio.in.s16le']['frames'], 2)
        self.assertEqual(r['lcd.ppm']['status'], 'CAPTURE_VERIFIED')

    def test_tampered_capture(self):
        d = self.fixture(); (d/'usb.raw').write_bytes(b'x'*8)
        with self.assertRaises(ValueError): collect(d, self.request, '')

    def test_wrong_manifest(self):
        d = self.fixture(); m = json.loads((d/'manifest.json').read_text()); m['exit']=1
        (d/'manifest.json').write_text(json.dumps(m))
        with self.assertRaises(ValueError): collect(d, self.request, '')

    def test_wrong_format(self):
        d = self.fixture(); p=d/'engine.log'; p.write_text(p.read_text().replace('44100','48000'))
        m=json.loads((d/'manifest.json').read_text()); m['files']['engine.log']=dict(bytes=p.stat().st_size,sha256=digest(p)); (d/'manifest.json').write_text(json.dumps(m))
        with self.assertRaises(ValueError): collect(d, self.request, '')

    def test_no_automatic_execution(self):
        with patch('lab_dispatch.native_shot') as shot:
            self.assertEqual(dispatch(self.request,self.root/'new')['status'],'NOT_EXECUTED')
            self.assertEqual(dispatch(example('pocket-v15'),self.root/'new',trusted_lab=True)['status'],'NOT_EXECUTED')
            shot.assert_not_called()
        self.assertFalse((self.root/'new').exists())

    def test_no_unsupported_capability_fallback(self):
        self.request['capabilities']=['usb.sysex.read']
        self.assertEqual(dispatch(self.request,self.root/'new',trusted_lab=True)['status'],'NOT_EXECUTED')

    def test_wrong_input_never_launches(self):
        a=self.root/'engine'; a.write_bytes(b'wrong')
        with patch('lab_dispatch.native_shot') as shot:
            r=dispatch(self.request,self.root/'new',a,a,trusted_lab=True)
            self.assertEqual(r['status'],'ERROR'); shot.assert_not_called()
        self.assertTrue((self.root/'new/receipt.json').is_file())

    def test_notes(self):
        self.assertEqual(note_script([dict(at_ms=100,type='note_on',channel=16,note=60,velocity=100),dict(at_ms=200,type='note_off',channel=16,note=60,velocity=0)]),'100:m9f3c64,200:m8f3c00')


if __name__ == '__main__': unittest.main()

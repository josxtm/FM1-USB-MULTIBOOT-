import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from pcm_adapter import convert
from verify_session import ENGINE, FIRMWARE, verify


class ReadbackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        src = self.root / 'input.raw'
        src.write_bytes(b'\x00\x01' * 480)
        self.sources = [dict(channel=1, path=str(src), sha256=hashlib.sha256(src.read_bytes()).hexdigest(), container='raw', format='s16le', rate=48000, lanes=1, frames=480, map=[0], gain=0.1, offset_frames=0)]
        self.manifest = self.root / 'manifest.json'
        self.manifest.write_text(json.dumps(self.sources))
        self.audio = self.root / 'master.s32'
        self.audio.write_bytes(b'\x00\x00\x00\x01' * 48000)
        self.receipt = dict(schema='zoom.l6.session/v1', status='CAPTURE_VERIFIED', engine_sha256=ENGINE, firmware_sha256=FIRMWARE, duration_guest_ms=500, hardware_access_requested=False, guest_exits=[0, 0], acknowledged_commands=4, preparation=dict(schema='zoom.l6.pcm.prepare/v1', status='PREPARED_NOT_EXECUTED', rate=48000, format='f32le', lanes=2, sources=[convert(self.sources[0])[2]]), capture=dict(format='s32le', rate=48000, lanes=2, frames=24000, guest_start_ms=6000, guest_end_ms=6500, sha256=hashlib.sha256(self.audio.read_bytes()).hexdigest()))
        self.pin = self.write_receipt()

    def write_receipt(self):
        data = json.dumps(self.receipt).encode()
        (self.root / 'receipt.json').write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    def check(self, pin=None):
        return verify(self.root, self.pin if pin is None else pin, self.manifest)

    def reject_modified_receipt(self):
        with self.assertRaises(ValueError):
            self.check(self.write_receipt())

    def test_valid(self):
        r = self.check()
        self.assertEqual(r['status'], 'READBACK_VERIFIED')
        self.assertEqual(r['frames'], 24000)
        self.assertFalse(r['real_time_verified'])
        self.assertFalse(r['execution_authenticity_proven_by_readback'])

    def test_wrong_external_pin(self):
        with self.assertRaises(ValueError): self.check('0' * 64)

    def test_corrupt_audio(self):
        self.audio.write_bytes(b'\xff' + self.audio.read_bytes()[1:])
        with self.assertRaises(ValueError): self.check()

    def test_truncated_audio(self):
        self.audio.write_bytes(self.audio.read_bytes()[:-1])
        with self.assertRaises(ValueError): self.check()

    def test_wrong_firmware(self):
        self.receipt['firmware_sha256'] = '0' * 64
        self.reject_modified_receipt()

    def test_wrong_clock(self):
        self.receipt['capture']['guest_end_ms'] = 6499
        self.reject_modified_receipt()

    def test_unexecuted(self):
        self.receipt['status'] = 'PREPARED_NOT_EXECUTED'
        self.reject_modified_receipt()

    def test_bad_exit(self):
        self.receipt['guest_exits'] = [0, 1]
        self.reject_modified_receipt()

    def test_wrong_ack_count(self):
        self.receipt['acknowledged_commands'] = 3
        self.reject_modified_receipt()

    def test_wrong_preparation(self):
        self.receipt['preparation']['sources'][0]['gain'] = 0.9
        self.reject_modified_receipt()

    def test_source_altered(self):
        Path(self.sources[0]['path']).write_bytes(b'\x00\x02' * 480)
        with self.assertRaises(ValueError): self.check()

    def test_duplicate_json_key(self):
        data = (self.root / 'receipt.json').read_bytes().rstrip(b'}') + b', "status":"CAPTURE_VERIFIED"}'
        (self.root / 'receipt.json').write_bytes(data)
        with self.assertRaises(ValueError): self.check(hashlib.sha256(data).hexdigest())

    def test_wrong_frame_window(self):
        self.receipt['capture']['frames'] = 30000
        self.reject_modified_receipt()


if __name__ == '__main__':
    unittest.main()

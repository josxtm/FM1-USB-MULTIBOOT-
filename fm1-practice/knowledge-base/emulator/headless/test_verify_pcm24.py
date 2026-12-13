import hashlib
import tempfile
import unittest
from pathlib import Path
from verify_pcm24 import assess, verified_copy


def meta(raw, width):
    return {'rate_hz': 44100, 'channels': 2, 'sample_bytes': width,
            'valid_bits': width * 8, 'bytes': len(raw),
            'frames': len(raw) // (2 * width), 'sha256': hashlib.sha256(raw).hexdigest()}


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.raw24 = b'\x00\x00\x80\xff\xff\x7f'
        self.raw16 = b'\x00\x80\xff\x7f'
        self.m24, self.m16 = meta(self.raw24, 3), meta(self.raw16, 2)

    def check(self, **overrides):
        kwargs = dict(v15=self.m24, felucca=self.m16, raw24=self.raw24,
                      legacy16=self.raw16, official16=self.raw16, candidate16=self.raw16)
        kwargs.update(overrides)
        return assess(**kwargs)

    def test_exact_parity(self):
        self.assertEqual(self.check()['v15_peak'], 8388608)

    def test_bad_rate(self):
        with self.assertRaises(ValueError): self.check(v15=dict(self.m24, rate_hz=48000))

    def test_bad_hash(self):
        with self.assertRaises(ValueError): self.check(v15=dict(self.m24, sha256='0'*64))

    def test_silent_v15(self):
        with self.assertRaisesRegex(ValueError, 'silent'):
            self.check(v15=meta(bytes(6), 3), raw24=bytes(6))

    def test_legacy_difference(self):
        with self.assertRaisesRegex(ValueError, 'regression'): self.check(legacy16=bytes(4))

    def test_baseline_difference(self):
        with self.assertRaisesRegex(ValueError, 'regression'): self.check(official16=bytes(4))

    def test_empty(self):
        with self.assertRaises(ValueError): self.check(v15=meta(b'', 3), raw24=b'')

    def test_copy_and_reject_wrong_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); src = root/'src'; src.write_bytes(self.raw24)
            with self.assertRaises(ValueError): verified_copy(src, root/'bad', '0'*64)
            self.assertFalse((root/'bad').exists())
            dest = verified_copy(src, root/'ok', self.m24['sha256'])
            self.assertEqual(dest.read_bytes(), self.raw24)


if __name__ == '__main__': unittest.main()

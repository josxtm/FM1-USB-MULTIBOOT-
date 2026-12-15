import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
import numpy as np
from read_aux_capture import inspect


class CaptureTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.p = Path(td.name) / 'capture.l6a3'
        x = np.zeros((48000, 2), dtype='<i4')
        x[:, 0] = 2**29
        self.payload = x.tobytes()

    def write(self, magic=b'L6A3', rate=48000, lanes=2, encoding=1, payload=None):
        data = struct.pack('<4sIII', magic, rate, lanes, encoding) + (self.payload if payload is None else payload)
        self.p.write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    def test_valid(self):
        r = inspect(self.p, self.write(), 1)
        self.assertEqual(r['frames'], 48000)
        self.assertEqual(r['peak'], [0.25, 0.0])
        self.assertEqual(r['rms'], [0.25, 0.0])
        self.assertEqual(r['nonzero_words'], [48000, 0])
        self.assertFalse(r['continuous_timing_verified'])
        self.assertFalse(r['execution_authenticity_verified'])

    def test_master_not_aux(self):
        with self.assertRaises(ValueError): inspect(self.p, self.write(magic=b'L6TD'), 1)

    def test_wrong_rate(self):
        with self.assertRaises(ValueError): inspect(self.p, self.write(rate=44100), 1)

    def test_wrong_lanes(self):
        with self.assertRaises(ValueError): inspect(self.p, self.write(lanes=1), 1)

    def test_wrong_encoding(self):
        with self.assertRaises(ValueError): inspect(self.p, self.write(encoding=2), 1)

    def test_truncated(self):
        with self.assertRaises(ValueError): inspect(self.p, self.write(payload=self.payload[:-1]), 1)

    def test_oversized(self):
        with self.assertRaises(ValueError): inspect(self.p, self.write(payload=self.payload+b'\0'), 1)

    def test_bad_hash(self):
        self.write()
        with self.assertRaises(ValueError): inspect(self.p, '0'*64, 1)

    def test_duration(self):
        pin = self.write()
        for n in (0, 61, True, 1.0, 2):
            with self.subTest(n=n), self.assertRaises(ValueError): inspect(self.p, pin, n)

    def test_symlink(self):
        pin = self.write()
        link = self.p.with_name('link')
        link.symlink_to(self.p)
        with self.assertRaises(ValueError): inspect(link, pin, 1)


if __name__ == '__main__':
    unittest.main()

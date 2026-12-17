import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from journal import Journal, Invalid, SECTOR, H, M, LIMIT, sha

BASE = bytes((i*13+7)%256 for i in range(32*SECTOR))
DATA = b'X'*SECTOR+b'Y'*SECTOR


def child(path, stage):
    j = Journal(path, BASE)
    def crash(s):
        if s == stage: os._exit(73)
    j.write(j.token, 3, DATA, crash=crash)
    os._exit(74)


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/'store'
        self.j = Journal(self.path, BASE, create=True)

    def reopen(self, base=BASE):
        return Journal(self.path, base)

    def write(self):
        self.j.write(self.j.token, 3, DATA)

    def test_roundtrip(self):
        self.write(); r = self.reopen()
        self.assertEqual(r.read(r.token, 3, 2), DATA)
        self.assertEqual(r.base, BASE)
        self.assertEqual(r.image[:3*SECTOR], BASE[:3*SECTOR])
        self.assertEqual(r.image[5*SECTOR:], BASE[5*SECTOR:])

    def test_overlapping(self):
        self.write(); self.j.write(self.j.token, 4, b'Z'*SECTOR)
        r = self.reopen(); self.assertEqual(r.seq, 2)
        self.assertEqual(r.read(r.token, 3, 2), DATA[:SECTOR]+b'Z'*SECTOR)

    def test_partial_append(self):
        n = H.size+len(DATA)+32
        for i in (0, 1, 15, 16, 511, n-1, n):
            j = self.reopen()
            with self.assertRaises(Invalid): j.write(j.token, 3, DATA, prefix_cut=i)
            r = self.reopen(); self.assertEqual(r.seq, 0)
            self.assertEqual(r.image, BASE); self.assertEqual(r.log.stat().st_size, 0)

    def test_process_exit(self):
        for stage, committed in [('log_synced', False), ('marker_synced', False), ('marker_replaced', True), ('directory_synced', True)]:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as d:
                p = Path(d)/'store'; j = Journal(p, BASE, create=True)
                j.write(j.token, 1, b'P'*SECTOR)
                result = subprocess.run([sys.executable, __file__, 'child', str(p), stage], timeout=10)
                self.assertEqual(result.returncode, 73)
                r = Journal(p, BASE)
                self.assertEqual(r.read(r.token, 1, 1), b'P'*SECTOR)
                self.assertEqual(r.read(r.token, 3, 2), DATA if committed else BASE[1536:2560])
                self.assertEqual(r.seq, 2 if committed else 1)
                self.assertFalse(r.tmp.exists())

    def test_committed_truncation(self):
        self.write(); self.j.log.write_bytes(self.j.prefix[:-1])
        with self.assertRaises(Invalid): self.reopen()

    def test_valid_prefix_rollback(self):
        self.write(); old = self.j.prefix
        self.j.write(self.j.token, 5, DATA); self.j.log.write_bytes(old)
        with self.assertRaises(Invalid): self.reopen()

    def test_header_corruption(self):
        self.write(); b = bytearray(self.j.prefix); b[12] = 3; self.j.log.write_bytes(b)
        with self.assertRaises(Invalid): self.reopen()

    def test_data_corruption(self):
        self.write(); b = bytearray(self.j.prefix); b[H.size] ^= 1; self.j.log.write_bytes(b)
        with self.assertRaises(Invalid): self.reopen()

    def test_marker_corruption(self):
        b = bytearray(self.j.mark.read_bytes()); b[-1] ^= 1; self.j.mark.write_bytes(b)
        with self.assertRaises(Invalid): self.reopen()

    def test_marker_missing(self):
        self.j.mark.unlink()
        with self.assertRaises(FileNotFoundError): self.reopen()

    def test_wrong_base(self):
        with self.assertRaises(Invalid): self.reopen(b'Q'*len(BASE))

    def test_retry(self):
        with self.assertRaises(Invalid): self.j.write(self.j.token, 3, DATA, prefix_cut=9)
        r = self.reopen(); r.write(r.token, 3, DATA)
        self.assertEqual(self.reopen().image, r.image)
        with self.assertRaises(Invalid): r.write(self.j.token, 3, DATA)

    def test_limits(self):
        for lba, data in [(-1, DATA),(31, DATA),(0,b''),(0,b'X'),(0,b'X'*(17*SECTOR)),(True,DATA)]:
            with self.assertRaises(Invalid): self.j.write(self.j.token, lba, data)
        self.assertEqual(self.j.prefix, b'')
        data = b'X'*(16*SECTOR)
        for _ in range(LIMIT//(len(data)+H.size+32)): self.j.write(self.j.token, 16, data)
        with self.assertRaises(Invalid): self.j.write(self.j.token, 16, data)
        self.assertEqual(self.reopen().image, self.j.image)

    def test_refuse_existing(self):
        with self.assertRaises(FileExistsError): Journal(self.path, BASE, create=True)

    def test_oversize_log(self):
        with self.j.log.open('ab') as f: f.truncate(LIMIT+1)
        with self.assertRaises(Invalid): self.reopen()


if __name__ == '__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child': child(sys.argv[2], sys.argv[3])
    else: unittest.main()

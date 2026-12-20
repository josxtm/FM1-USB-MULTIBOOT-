import unittest, subprocess
from bounded_run import run
class Worker(unittest.TestCase):
    def test_limits(self):
        r=run(['-c','import resource as r; print(r.getrlimit(r.RLIMIT_AS)[0],r.getrlimit(r.RLIMIT_FSIZE)[0],r.getrlimit(r.RLIMIT_CPU)[0])'])
        self.assertEqual(r.returncode,0); self.assertEqual(r.stdout.strip(),'1073741824 1048576 20')
    def test_memory(self):
        r=run(['-c','x=bytearray(1536*1024**2)']); self.assertNotEqual(r.returncode,0); self.assertIn('MemoryError',r.stderr)
    def test_file(self):
        r=run(['-c','import tempfile; f=tempfile.TemporaryFile(); f.write(bytes(2*1024**2))']); self.assertNotEqual(r.returncode,0); self.assertIn('File too large',r.stderr)
    def test_timeout(self):
        with self.assertRaises(subprocess.TimeoutExpired): run(['-c','import time; time.sleep(10)'],timeout=.2)

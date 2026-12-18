import os, tempfile, unittest, subprocess, sys
from pathlib import Path
from group_journal import Journal, Invalid
from write_adapter import Writer, Rejected
from test_adapter import cdb
BASE=bytes(4096)
PAYLOAD=b'X'*1024

def write(j, **kw):
    w=Writer(j,enabled=True); g=w.attach(); w.begin(g,cdb(2,2),1024)
    for i in range(0,1024,64): w.feed(g,PAYLOAD[i:i+64])
    return w.finish(g,**kw)

class Persistent(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'journal'; self.j=Journal(self.p,BASE,create=True)
    def verify(self, committed):
        j=Journal(self.p,BASE); expected=BASE[:1024]+PAYLOAD+BASE[2048:] if committed else BASE
        self.assertEqual(bytes(j.image),expected); self.assertEqual(j.base,BASE)
        self.assertEqual(j.log.stat().st_size,len(j.prefix)); self.assertFalse(j.tmp.exists())
    def test_commit(self):
        self.assertEqual(write(self.j),1024); self.verify(True)
    def test_partial(self):
        for cut in (0,1,16,511,1024,1071,1072):
            with self.subTest(cut=cut):
                j=Journal(self.p,BASE)
                with self.assertRaises(Invalid): write(j,cut=cut)
                self.verify(False)
    def test_disconnect(self):
        w=Writer(self.j,enabled=True); g=w.attach(); w.begin(g,cdb(2,2),1024); w.feed(g,PAYLOAD[:64]); w.detach(); w.attach()
        with self.assertRaises(Rejected): w.finish(g)
        self.verify(False)
    def test_readonly(self):
        w=Writer(self.j); g=w.attach()
        with self.assertRaises(Rejected): w.begin(g,cdb(2,2),1024)
        self.verify(False)
    def test_crashes(self):
        for stage,committed in [('log_synced',False),('marker_synced',False),('marker_replaced',True),('directory_synced',True)]:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as d:
                self.p=Path(d)/'journal'; Journal(self.p,BASE,create=True)
                code='from test_persistent import *; write(Journal(sys.argv[1],BASE),crash=lambda s: os._exit(73) if s==sys.argv[2] else None)'
                r=subprocess.run([sys.executable,'-c',code,str(self.p),stage],timeout=10)
                self.assertEqual(r.returncode,73); self.verify(committed)
    def test_wrong_base(self):
        write(self.j)
        with self.assertRaises(Invalid): Journal(self.p,b'Z'*4096)
    def test_corruption(self):
        write(self.j); p=self.j.log; b=bytearray(p.read_bytes()); b[20]^=1; p.write_bytes(b)
        with self.assertRaises(Invalid): Journal(self.p,BASE)
if __name__=='__main__': unittest.main()

import json, tempfile, time, unittest
from pathlib import Path
from fm1_lab import Session, FELUCCA_SHA, sha
from managed_lab import prepare, export_snapshot, restore_snapshot

BASE=Path('/mnt/data')
class ManagedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name)
        cls.engine,cls.fw=prepare(BASE/'fm1-emu-0.6.0-linux-x86_64.tar.gz',BASE/'felucca-1.8.4.fwsc',cls.root/'inputs')
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_roundtrip(self):
        with Session(self.engine,self.fw,FELUCCA_SHA,self.root/'sessions') as a:
            time.sleep(1.5); self.assertFalse(a.call('getInfo')['halted'])
            a.call('pressButton',id=9,ms=100); time.sleep(.3)
        meta=export_snapshot(a.directory,self.root/'snapshot')
        with Session(self.engine,self.fw,FELUCCA_SHA,self.root/'sessions',snapshot=self.root/'snapshot') as b:
            time.sleep(1.5); self.assertFalse(b.call('getInfo')['halted'])
        self.assertEqual(sha(b.directory/'flash.bin'),meta['flash_sha256'])
        self.assertEqual(sha(self.root/'snapshot/flash.bin'),meta['flash_sha256'])
        self.assertEqual(sha(self.fw),FELUCCA_SHA)
        with self.assertRaises(ValueError): restore_snapshot(self.root/'snapshot',self.root/'wrong.bin','0'*64)
        bad=self.root/'snapshot/flash.bin'; bad.chmod(0o600)
        with bad.open('r+b') as f: f.write(bytes([f.read(1)[0]^255]))
        with self.assertRaises(ValueError): restore_snapshot(self.root/'snapshot',self.root/'bad.bin',FELUCCA_SHA)
    def test_ttl_and_limits(self):
        with Session(self.engine,self.fw,FELUCCA_SHA,self.root/'sessions',ttl=2) as a:
            limits=Path(f'/proc/{a.process.pid}/limits').read_text()
            self.assertIn('1073741824',limits); self.assertIn('67108864',limits)
            time.sleep(2.5); self.assertIsNotNone(a.process.poll())
        r=json.loads((a.directory/'rpc.json').read_text()); self.assertFalse(r['graceful']); self.assertNotEqual(r['exit'],0)
        with self.assertRaises(ValueError): export_snapshot(a.directory,self.root/'failed')
if __name__=='__main__': unittest.main(verbosity=2)

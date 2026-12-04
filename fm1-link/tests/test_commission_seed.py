import json
import os
import tempfile
import unittest
from pathlib import Path
from commission_seed import validate,read_seed,stage

def sample():
    return dict(schema=1,wifi_psk="0123456789abcdef"*3,
                web_token="fedcba9876543210"*4,channel=6)

class SeedTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def test_roundtrip(self):
        p=self.root/"seed.json";p.write_text(json.dumps(sample()))
        self.assertEqual(read_seed(p),sample())
    def test_reject_schema_and_unknown_fields(self):
        for d in ({**sample(),"schema":True},{**sample(),"extra":0}):
            with self.assertRaises(ValueError):validate(d)
    def test_reject_weak_and_shared_keys(self):
        for d in ({**sample(),"wifi_psk":"0"*48},
                  {**sample(),"web_token":sample()["wifi_psk"]+"a"*16}):
            with self.assertRaises(ValueError):validate(d)
    def test_reject_injection_and_invalid_channel(self):
        for d in ({**sample(),"wifi_psk":"x\n"+"a"*46},{**sample(),"channel":True},{**sample(),"channel":13}):
            with self.assertRaises(ValueError):validate(d)
    def test_bounded_and_duplicate(self):
        p=self.root/"seed.json"
        for raw in (' '*1025,'{"schema":1,"schema":1}'):
            p.write_text(raw)
            with self.assertRaises(ValueError):read_seed(p)
    def test_refuse_symlink_and_fifo(self):
        p=self.root/"seed.json";p.write_text(json.dumps(sample()))
        q=self.root/"alias";q.symlink_to(p)
        with self.assertRaises(OSError):read_seed(q)
        fifo=self.root/"fifo";os.mkfifo(fifo)
        with self.assertRaises(ValueError):read_seed(fifo)
    def test_private_stage_no_activation(self):
        path=self.root/"staged"
        result=stage(sample(),path)
        self.assertFalse(result["network_activated"])
        self.assertFalse(result["midi_activated"])
        self.assertNotIn("web_token",result)
        self.assertEqual(path.stat().st_mode&0o777,0o700)
        for f in path.iterdir():self.assertEqual(f.stat().st_mode&0o777,0o600)
        self.assertEqual((path/"web-token").read_text().strip(),sample()["web_token"])
        self.assertIn("autoconnect=false",(path/"FM1-LINK.nmconnection").read_text())
        self.assertIn("psk="+sample()["wifi_psk"],(path/"FM1-LINK.nmconnection").read_text())
    def test_refuse_overwrite(self):
        path=self.root/"staged";stage(sample(),path)
        with self.assertRaises(FileExistsError):stage(sample(),path)
    def test_refuse_untrusted_parent(self):
        parent=self.root/"shared";parent.mkdir();parent.chmod(0o777)
        with self.assertRaises(PermissionError):stage(sample(),parent/"staged")

if __name__=="__main__":unittest.main()

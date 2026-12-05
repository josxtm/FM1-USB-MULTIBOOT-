import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from setup_boot import import_seed,install_profile,load_state
from test_commission_seed import sample

class SetupBootTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.seed=self.root/"FM1-LINK-SETUP.json"
        self.state=self.root/"state"
        self.uid=os.getuid();self.gid=os.getgid()
    def write(self,data=None):
        self.seed.write_text(json.dumps(sample() if data is None else data))
    def run_import(self):
        return import_seed(self.seed,self.state,self.uid,self.gid,owner=lambda *args:None,root_uid=self.uid)
    def test_import_persists_before_removing_seed(self):
        self.write();profile,ident=self.run_import()
        self.assertFalse(self.seed.exists())
        self.assertTrue(self.state.is_dir())
        self.assertEqual(self.state.stat().st_mode&0o777,0o750)
        self.assertEqual(load_state(self.state,self.uid,self.uid)[:2],(profile,ident))
        self.assertIn(b"autoconnect=false",profile)
    def test_restart_without_seed(self):
        self.write();first=self.run_import()
        self.assertEqual(self.run_import(),first)
    def test_interrupted_import_same_seed(self):
        self.write();first=self.run_import()
        self.write()
        self.assertEqual(self.run_import(),first)
        self.assertFalse(self.seed.exists())
    def test_different_seed_refused(self):
        self.write();first=self.run_import()
        d=sample();d["channel"]=11;self.write(d)
        with self.assertRaises(ValueError):self.run_import()
        self.assertTrue(self.seed.exists())
        self.assertEqual(load_state(self.state,self.uid,self.uid)[:2],first)
    def test_invalid_seed_no_state(self):
        self.write({"schema":1})
        with self.assertRaises(ValueError):self.run_import()
        self.assertTrue(self.seed.exists())
        self.assertFalse(self.state.exists())
    def test_missing_seed_no_state(self):
        with self.assertRaises(FileNotFoundError):self.run_import()
        self.assertFalse(self.state.exists())
    def test_partial_or_unsafe_state_refused(self):
        self.state.mkdir(mode=0o700);self.write()
        with self.assertRaises(OSError):self.run_import()
        self.assertTrue(self.seed.exists())
    def test_symlink_state_refused(self):
        other=self.root/"other";other.mkdir()
        self.state.symlink_to(other);self.write()
        with self.assertRaises(PermissionError):self.run_import()
        self.assertTrue(self.seed.exists())
        self.assertEqual(list(other.iterdir()),[])
    def test_failed_stage_preserves_seed(self):
        self.write()
        with patch("setup_boot.stage",side_effect=OSError("simulated failure")):
            with self.assertRaises(OSError):self.run_import()
        self.assertTrue(self.seed.exists())
        self.assertFalse(self.state.exists())
    def test_profile_create_and_idempotent(self):
        self.write();profile,_=self.run_import()
        p=self.root/"profile.nmconnection"
        install_profile(p,profile,self.uid)
        self.assertEqual(p.stat().st_mode&0o777,0o600)
        install_profile(p,profile,self.uid)
        self.assertEqual(p.read_bytes(),profile)
        with self.assertRaises(ValueError):install_profile(p,b"other",self.uid)
        self.assertEqual(p.read_bytes(),profile)
    def test_profile_failed_publication_is_clean(self):
        self.write();profile,_=self.run_import()
        p=self.root/"profile.nmconnection"
        with patch("setup_boot.os.link",side_effect=OSError("simulated failure")):
            with self.assertRaises(OSError):install_profile(p,profile,self.uid)
        self.assertFalse(p.exists())
        self.assertFalse(list(self.root.glob(".fm1-link-profile-*")))
        install_profile(p,profile,self.uid)
        self.assertEqual(p.read_bytes(),profile)
    def test_profile_symlink_refused(self):
        target=self.root/"target";target.write_text("unchanged")
        link=self.root/"profile";link.symlink_to(target)
        with self.assertRaises(OSError):install_profile(link,b"new",self.uid)
        self.assertEqual(target.read_text(),"unchanged")

if __name__=="__main__":unittest.main()

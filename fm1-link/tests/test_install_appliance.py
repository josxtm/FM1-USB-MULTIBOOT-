import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
import zipfile
import io
from install_appliance import SOURCE, NM, verify_bundle, build_plan, preflight, apply
from package_source import FILES, archive

def bindings():
    return {role:dict(slot=slot,vid="1234",pid="5678",port="MIDI 1")
            for role,slot in zip(("minilab","fm1_a","fm1_b"),("1-1.1","1-1.2","1-1.3"))}
def profile():
    return {"master":"internal","bpm":125,"routes":[]}

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        for directory in ("opt","etc/systemd/system","etc/NetworkManager/system-connections","var/lib"):
            (self.root/directory).mkdir(parents=True)
        self.data={name:name.encode() for name in SOURCE}
        self.dirs,self.files=build_plan(self.data,bindings(),profile(),123,456)
    def test_package_alignment(self):
        self.assertEqual(set(FILES),SOURCE)
    def test_verified_bundle(self):
        with zipfile.ZipFile(io.BytesIO(archive("a"*40,self.data))) as z:
            z.extractall(self.root/"bundle")
        self.assertEqual(verify_bundle(self.root/"bundle/fm1-link"),("a"*40,self.data))
    def test_hash_mismatch(self):
        with zipfile.ZipFile(io.BytesIO(archive("a"*40,self.data))) as z:
            z.extractall(self.root/"bundle")
        root=self.root/"bundle/fm1-link"
        (root/"router.py").write_text("modified")
        with self.assertRaisesRegex(ValueError,"hash mismatch"):verify_bundle(root)
    def test_symlink_source(self):
        with zipfile.ZipFile(io.BytesIO(archive("a"*40,self.data))) as z:
            z.extractall(self.root/"bundle")
        root=self.root/"bundle/fm1-link"
        (root/"router.py").unlink()
        (root/"router.py").symlink_to(root/"README.md")
        with self.assertRaises(ValueError):verify_bundle(root)
    def test_dry_preflight(self):
        preflight(self.root,self.dirs,self.files)
        self.assertFalse((self.root/"opt/fm1-link").exists())
    def test_apply_and_permissions(self):
        owner=Mock()
        apply(self.root,self.dirs,self.files,owner)
        self.assertEqual((self.root/NM.lstrip("/")).stat().st_mode&0o777,0o600)
        self.assertEqual((self.root/"var/lib/fm1-link").stat().st_mode&0o777,0o700)
        owner.assert_any_call(self.root/"var/lib/fm1-link/web-token",123,456)
        owner.assert_any_call(self.root/"opt/fm1-link/router.py",0,0)
        self.assertFalse((self.root/"etc/systemd/system/multi-user.target.wants").exists())
    def test_private_directory_handover_last(self):
        owner=Mock()
        apply(self.root,self.dirs,self.files,owner)
        calls=[c.args for c in owner.call_args_list]
        token=(self.root/"var/lib/fm1-link/web-token",123,456)
        parent=(self.root/"var/lib/fm1-link",123,456)
        drafts=(self.root/"var/lib/fm1-link/drafts",123,456)
        self.assertLess(calls.index(token),calls.index(drafts))
        self.assertLess(calls.index(drafts),calls.index(parent))
    def test_no_overwrite(self):
        p=self.root/NM.lstrip("/");p.write_text("existing")
        with self.assertRaises(FileExistsError):apply(self.root,self.dirs,self.files,Mock())
        self.assertEqual(p.read_text(),"existing")
        self.assertFalse((self.root/"opt/fm1-link").exists())
    def test_rollback(self):
        def owner(path,uid,gid):
            if path.name=="web-token":raise OSError("simulated failure")
        with self.assertRaises(OSError):apply(self.root,self.dirs,self.files,owner)
        for name in (*self.dirs,*self.files):
            self.assertFalse((self.root/name.lstrip("/")).exists(),name)
    def test_external_master_rejected(self):
        p=profile();p["master"]="fm1_a"
        with self.assertRaises(ValueError):build_plan(self.data,bindings(),p,123,456)
    def test_placeholder_rejected(self):
        b=bindings();b["fm1_a"]["port"]="REPLACE"
        with self.assertRaises(ValueError):build_plan(self.data,b,profile(),123,456)
    def test_credentials_independent(self):
        _,other=build_plan(self.data,bindings(),profile(),123,456)
        self.assertNotEqual(self.files[NM][0],other[NM][0])
        self.assertNotEqual(self.files["/var/lib/fm1-link/web-token"][0],other["/var/lib/fm1-link/web-token"][0])

if __name__=="__main__":unittest.main()

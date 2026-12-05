import json
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from package_source import FILES
from image.prepare_pi_gen import PI_GEN_SHA, PACKAGES, CONFIG, prepare

class ImagePreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/"stage2").mkdir()
        (self.root/"stage2/EXPORT_IMAGE").touch()
        self.sources={name:name.encode() for name in FILES}
    def prep(self):
        return prepare(self.root,"a"*40,self.sources,lambda:PI_GEN_SHA)
    def test_pinned_revision_required(self):
        with self.assertRaises(ValueError):
            prepare(self.root,"a"*40,self.sources,lambda:"b"*40)
        self.assertFalse((self.root/"config").exists())
    def test_stage_and_manifest(self):
        info=self.prep()
        stage=self.root/"stage2/99-fm1-link"
        self.assertEqual(set((stage/"00-packages").read_text().split()),set(PACKAGES))
        self.assertEqual(json.loads((stage/"files/build-info.json").read_text()),info)
        self.assertEqual(info["pi_gen_commit"],PI_GEN_SHA)
        self.assertFalse(info["commissioned"])
        with zipfile.ZipFile(stage/"files/source.zip") as z:
            self.assertEqual(z.testzip(),None)
            self.assertIn("fm1-link/install_appliance.py",z.namelist())
            self.assertNotIn("fm1-link/web-token",z.namelist())
    def test_no_overwrite(self):
        self.prep()
        with self.assertRaises(FileExistsError):self.prep()
    def test_boot_is_not_commissioned(self):
        self.prep()
        self.assertIn("ENABLE_SSH=0",CONFIG)
        self.assertIn("DISABLE_FIRST_BOOT_USER_RENAME=0",CONFIG)
        self.assertNotIn("FIRST_USER_PASS=",CONFIG)
        script=self.root/"stage2/99-fm1-link/01-run.sh"
        self.assertNotIn("systemctl enable",script.read_text())
        self.assertIn("ln -s ../fm1-link-setup-http.service",script.read_text())
        self.assertNotIn("ln -s ../fm1-link-appliance.target",script.read_text())
        self.assertNotIn("ln -s ../fm1-link-midi.service",script.read_text())
        self.assertNotIn("nmcli connection up",script.read_text())
        subprocess.run(["bash","-n",str(script)],check=True)
    def test_manifest_and_runtime_gate(self):
        self.prep()
        script=(self.root/"stage2/99-fm1-link/01-run.sh").read_text()
        self.assertIn("verify_bundle(Path.cwd())",script)
        self.assertIn("assert commit==info['fm1_link_commit']",script)
        self.assertIn("import headless_session, recovery, setup_boot, enroll_usb",script)
        self.assertIn("test ! -e /var/lib/fm1-link-headless",script)
    def test_missing_lite_export(self):
        (self.root/"stage2/EXPORT_IMAGE").unlink()
        with self.assertRaises(ValueError):self.prep()

if __name__=="__main__":unittest.main()

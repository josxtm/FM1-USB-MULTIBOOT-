"""Portable checks of the Windows source bundle and its static dependency lock."""
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

WINDOWS = Path(__file__).resolve().parents[1] / 'windows'
sys.path.insert(0, str(WINDOWS))
from instalar import MANIFEST_SHA, HYBRID, sha, verify, wheel_list
from paquete import build, check


class InstallerTest(unittest.TestCase):
    def test_locked_profiles(self):
        cpu, cuda = wheel_list('cpu'), wheel_list('cu126')
        self.assertEqual(cpu[:-1], cuda[:-1])
        self.assertEqual(cpu[-1]['version'], '2.6.0+cpu')
        self.assertEqual(cuda[-1]['version'], '2.6.0+cu126')
        for row in cpu + cuda:
            self.assertRegex(row['sha256'], r'^[0-9a-f]{64}$')
            self.assertTrue(row['license'])
            self.assertTrue(row['url'].startswith('https://'))
        self.assertEqual(len(cpu), len({r['project'].lower().replace('_', '-') for r in cpu}))
        self.assertEqual(sha(HYBRID / 'DETTATO-MANIFEST.json'), MANIFEST_SHA)

    def test_build_verify_and_reject_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b = root / 'a.zip', root / 'b.zip'
            build(a)
            build(b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            bundle = root / 'bundle'
            with zipfile.ZipFile(a) as archive:
                archive.extractall(bundle)
            check(bundle)
            self.assertTrue((bundle / 'windows/INSTALAR.bat').read_bytes().endswith(b'\r\n'))
            target = bundle / 'DETTATO-MANIFEST.json'
            verify(target, MANIFEST_SHA)
            target.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                check(bundle)
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                verify(target, MANIFEST_SHA)

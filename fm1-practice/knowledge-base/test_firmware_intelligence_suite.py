"""Run FWI unit tests inside the existing KB Synchronizer; synthetic data only."""
import subprocess
import sys
import unittest
from pathlib import Path

class TestFirmwareIntelligenceSuite(unittest.TestCase):
    def test_synthetic_suite(self):
        directory = Path(__file__).resolve().parent / "firmware-intelligence"
        run = subprocess.run([sys.executable,"-m","unittest","discover","-s",str(directory),"-v"],
                             cwd=directory,capture_output=True,text=True,timeout=60)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertIn("Ran 8 tests",run.stderr)

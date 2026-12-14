import json
import subprocess
import sys
import unittest
from td3mo import capabilities

class ContractTests(unittest.TestCase):
    def test_no_false_capabilities(self):
        c = capabilities()
        self.assertEqual(c["schema"], "td3mo.capabilities.v1")
        self.assertEqual(c["device"], "td-3-mo")
        self.assertEqual(c["status"], "infrastructure_only")
        self.assertFalse(c["hardware_access"])
        self.assertTrue(c["capabilities"])
        self.assertEqual(set(c["capabilities"].values()), {"planned"})

    def test_cli_json(self):
        p = subprocess.run([sys.executable, "-m", "td3mo", "capabilities"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(p.stdout), capabilities())

    def test_render_rejected(self):
        p = subprocess.run([sys.executable, "-m", "td3mo", "render"], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(p.stdout, "")

if __name__ == "__main__":
    unittest.main()

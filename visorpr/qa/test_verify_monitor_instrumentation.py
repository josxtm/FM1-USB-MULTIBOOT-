import tempfile
import unittest
from pathlib import Path
from verify_monitor_instrumentation import verify, CLASS, NAME


class FullscreenEvidenceTest(unittest.TestCase):
    def test_exact_pass_required(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            path=root/"TEST-device.xml"
            with self.assertRaises(ValueError):
                verify(root)
            case=f'<testcase classname="{CLASS}" name="{NAME}"/>'
            path.write_text(f"<testsuite>{case}</testsuite>")
            self.assertEqual("passed",verify(root)["status"])
            path.write_text(f"<testsuite>{case}{case}</testsuite>")
            with self.assertRaises(ValueError):
                verify(root)
            path.write_text(f'<testsuite><testcase classname="{CLASS}" name="{NAME}"><skipped/></testcase></testsuite>')
            with self.assertRaises(ValueError):
                verify(root)

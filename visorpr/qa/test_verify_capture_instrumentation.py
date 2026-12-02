import tempfile
import unittest
from pathlib import Path
from verify_capture_instrumentation import verify, CLASS, METHOD


class CaptureInstrumentationEvidenceTest(unittest.TestCase):
    def write(self, directory, body='', name=METHOD, filename='TEST-device.xml'):
        path = Path(directory) / filename
        path.write_text(f'<testsuite><testcase classname="{CLASS}" name="{name}">{body}</testcase></testsuite>')
        return path

    def test_exact_passing_case(self):
        with tempfile.TemporaryDirectory() as d:
            self.write(d)
            self.assertEqual(verify(d)['status'], 'passed')

    def test_missing_or_unrelated_case(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): verify(d)
            self.write(d, name='unrelated')
            with self.assertRaises(ValueError): verify(d)

    def test_rejects_failure_error_and_skip(self):
        with tempfile.TemporaryDirectory() as d:
            for tag in ('failure','error','skipped'):
                self.write(d, body=f'<{tag}/>')
                with self.subTest(tag=tag), self.assertRaises(ValueError): verify(d)

    def test_duplicate_case_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            self.write(d)
            self.write(d, filename='TEST-second.xml')
            with self.assertRaises(ValueError): verify(d)

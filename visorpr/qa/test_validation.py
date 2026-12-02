import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from verify_validation import summarize
from alpha_package import APP_ID, VERSION, CODE, UNSIGNED, validate_candidate_metadata


class ValidationReportsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.lint = self.root / "lint.xml"
        self.lint.write_text('<issues><issue severity="Warning"/></issues>')

    def test_exact_counts(self):
        (self.root / "TEST-ok.xml").write_text(
            '<testsuite tests="2" failures="0" errors="0" skipped="0"><testcase/><testcase/></testsuite>')
        result = summarize(self.root, self.lint)
        self.assertEqual(result["unit"]["tests"], 2)
        self.assertEqual(result["lint"], {"warning": 1})

    def test_missing_and_empty_reports_fail(self):
        with self.assertRaises(ValueError):
            summarize(self.root, self.lint)
        (self.root / "TEST-empty.xml").write_text('<testsuite tests="0" failures="0" errors="0" skipped="0"/>')
        with self.assertRaises(ValueError):
            summarize(self.root, self.lint)

    def test_failure_skip_or_inconsistent_count_rejected(self):
        path = self.root / "TEST-bad.xml"
        for xml in (
            '<testsuite tests="1" failures="1" errors="0" skipped="0"><testcase><failure/></testcase></testsuite>',
            '<testsuite tests="1" failures="0" errors="0" skipped="1"><testcase><skipped/></testcase></testsuite>',
            '<testsuite tests="2" failures="0" errors="0" skipped="0"><testcase/></testsuite>',
        ):
            path.write_text(xml)
            with self.assertRaises(ValueError):
                summarize(self.root, self.lint)

    def test_lint_error_and_missing_report_rejected(self):
        (self.root / "TEST-ok.xml").write_text(
            '<testsuite tests="1" failures="0" errors="0" skipped="0"><testcase/></testsuite>')
        self.lint.write_text('<issues><issue severity="Error"/></issues>')
        with self.assertRaises(ValueError):
            summarize(self.root, self.lint)
        self.lint.unlink()
        with self.assertRaises(FileNotFoundError):
            summarize(self.root, self.lint)

    def test_real_android_lint_hint_severity(self):
        (self.root / "TEST-ok.xml").write_text(
            '<testsuite tests="1" failures="0" errors="0" skipped="0"><testcase/></testsuite>')
        self.lint.write_text('<issues><issue severity="Warning"/><issue severity="Hint"/></issues>')
        self.assertEqual(summarize(self.root, self.lint)["lint"], {"warning": 1, "hint": 1})
        for severity in ("Fatal", "Error", "unexpected"):
            with self.subTest(severity=severity), self.assertRaises(ValueError):
                self.lint.write_text(f'<issues><issue severity="{severity}"/></issues>')
                summarize(self.root, self.lint)

    def test_candidate_metadata_binding(self):
        metadata = dict(application_id=APP_ID, version_name=VERSION, version_code=CODE,
                        file=UNSIGNED, source_commit="a"*40, unsigned_sha256="b"*64)
        validate_candidate_metadata(metadata)
        for key, bad in (("application_id", "other"), ("version_code", 0), ("file", "../other.apk"),
                         ("source_commit", "unknown"), ("unsigned_sha256", "wrong")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_candidate_metadata(dict(metadata, **{key: bad}))


if __name__ == "__main__":
    unittest.main()

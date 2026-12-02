import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from verify_validation import summarize
from alpha_package import (APP_ID, VERSION, CODE, UNSIGNED, validate_candidate_metadata,
                           verify_owner_binding, owner_sign)


def check_identity(test, gradle, workflow):
    settings = [line.strip() for line in gradle.splitlines()]
    for key, expected in (("versionCode", str(CODE)), ("versionName", f'"{VERSION}"'),
                          ("applicationId", f'"{APP_ID}"')):
        values = [line.partition("=")[2].strip() for line in settings
                  if line.partition("=")[0].strip() == key]
        test.assertEqual(values, [expected])
    test.assertEqual(re.findall(r"app/build/alpha-emulator/(VisorPR-v[^']+\.apk)", workflow),
                     [f"VisorPR-v{VERSION}.apk"])
    names = [line.strip().split(":", 1)[1].strip() for line in workflow.splitlines()
             if line.strip().startswith("name: VisorPR-v")
             and line.strip().endswith("-for-signing")]
    test.assertEqual(names, [f"VisorPR-v{VERSION}-for-signing"])
    test.assertEqual(UNSIGNED, f"VisorPR-v{VERSION}-unsigned.apk")


class ReleaseIdentityTest(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.gradle = (root / "app/build.gradle.kts").read_text()
        self.workflow = (root.parent / ".github/workflows/visorpr-android.yml").read_text()

    def test_match(self):
        check_identity(self, self.gradle, self.workflow)

    def test_wrong_version(self):
        with self.assertRaises(AssertionError):
            check_identity(self, self.gradle.replace(f'"{VERSION}"', '"0.0.0-invalid"'), self.workflow)

    def test_duplicate_version(self):
        with self.assertRaises(AssertionError):
            check_identity(self, self.gradle + f'\nversionCode = {CODE}', self.workflow)

    def test_wrong_artifact(self):
        with self.assertRaises(AssertionError):
            check_identity(self, self.gradle, self.workflow.replace(f"VisorPR-v{VERSION}", "VisorPR-v0.0.0-invalid"))

    def test_wrong_signing_artifact_only(self):
        with self.assertRaises(AssertionError):
            check_identity(self, self.gradle, self.workflow.replace(
                f"VisorPR-v{VERSION}-for-signing", "VisorPR-v0.0.0-invalid-for-signing"))

    def test_missing_and_duplicate_signing_artifacts(self):
        name = f"VisorPR-v{VERSION}-for-signing"
        for workflow in (self.workflow.replace(name, "unrelated-report"),
                         self.workflow + f"\n          name: {name}\n"):
            with self.subTest(workflow=workflow[-100:]), self.assertRaises(AssertionError):
                check_identity(self, self.gradle, workflow)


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

    def test_owner_binding_requires_independent_evidence(self):
        metadata = dict(application_id=APP_ID, version_name=VERSION, version_code=CODE,
                        file=UNSIGNED, source_commit="a"*40, unsigned_sha256="b"*64,
                        run_id="123")
        verify_owner_binding(metadata, "a"*40, "b"*64, "123")
        for source, digest, run in (("c"*40, "b"*64, "123"),
                                    ("a"*40, "c"*64, "123"),
                                    ("a"*40, "b"*64, "124"),
                                    ("a"*40, "b"*64, "0")):
            with self.subTest(source=source, digest=digest, run=run), self.assertRaises(ValueError):
                verify_owner_binding(metadata, source, digest, run)
        with self.assertRaises(ValueError):
            verify_owner_binding(dict(metadata, run_id=None), "a"*40, "b"*64, "123")

    def test_owner_identity_gate_precedes_signing(self):
        args = (self.root, self.root / "key.p12", "owner", self.root / "out",
                "a"*40, "b"*64, "123")
        with patch("alpha_package.read_candidate") as read, patch("alpha_package.sign") as sign:
            for first, cert in ((False, None), (True, "c"*64)):
                with self.assertRaises(ValueError):
                    owner_sign(*args, first_install=first, expected_cert=cert)
            read.assert_not_called()
            sign.assert_not_called()
            read.return_value = dict(application_id=APP_ID, version_name=VERSION, version_code=CODE,
                                     file=UNSIGNED, source_commit="a"*40, unsigned_sha256="b"*64,
                                     run_id="123")
            owner_sign(*args, expected_cert="c"*64)
            sign.assert_called_once_with(*args[:4], "c"*64, trusted_metadata=read.return_value)


if __name__ == "__main__":
    unittest.main()

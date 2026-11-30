"""Local resilience regressions; no node dispatch or external side effects."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from build import publish_zip
from cho.reporter import write_text
from cho.delta import publish_delta
from test_cho_delta import handoff, row
from test_chocor_queue import queue, request, task


class LocalResolutionTests(unittest.TestCase):
    def test_bad_optional_baseline_preserves_full_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            report = publish_delta(Path(directory), handoff(row("a"), row("b")), {})
            self.assertEqual(report["baseline_status"], "rejected_fallback_full_inventory")
            self.assertEqual(report["counts"]["initial"], 2)
            self.assertEqual(report["counts"]["new"], 0)

    def test_bad_current_audit_is_never_hidden(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                publish_delta(Path(directory), handoff(row("a"), row("a")), {})

    def test_chocor_independent_candidate_when_urgent_blocked(self):
        report = queue([request("a", "urgent", deps=["missing"]), request("b", "normal")],
                       [task("a", "a"), task("b", "b")])
        self.assertEqual(report["next_review_by_project"], {"practice": "b"})
        self.assertEqual(report["tasks"][0]["state"], "waiting_dependencies")

    def test_chocor_no_candidate_for_wrong_owner_or_terminal(self):
        report = queue([request("r")], [task("a", project="analyzer"),
                                       task("b", status="done")])
        self.assertEqual(report["next_review_by_project"], {})

    def test_report_identical_content_is_noop(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            self.assertTrue(write_text(path, "old"))
            with patch("cho.reporter.os.replace") as replace:
                self.assertFalse(write_text(path, "old"))
                replace.assert_not_called()

    def test_failed_report_replace_preserves_previous(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            write_text(path, "old")
            with patch("cho.reporter.os.replace", side_effect=OSError("injected")):
                with self.assertRaises(OSError):
                    write_text(path, "new")
            self.assertEqual(path.read_text(), "old")
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_package_noop_and_verified_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "index.json"
            path.write_text("{}")
            archive = root / "package.zip"
            self.assertTrue(publish_zip(archive, [path]))
            with ZipFile(archive) as z:
                self.assertEqual(z.read(path.name), path.read_bytes())
            with patch("build.os.replace") as replace:
                self.assertFalse(publish_zip(archive, [path]))
                replace.assert_not_called()

    def test_package_failed_replace_preserves_previous(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "index.json"
            path.write_text("{}")
            archive = root / "package.zip"
            publish_zip(archive, [path])
            before = archive.read_bytes()
            path.write_text('{"new":true}')
            with patch("build.os.replace", side_effect=OSError("injected")):
                with self.assertRaises(OSError):
                    publish_zip(archive, [path])
            self.assertEqual(archive.read_bytes(), before)
            self.assertFalse(list(root.glob(".fm1-zip-*")))

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from integrate_unico import (
    BUNDLE, PAGE, already_integrated, enc, dec, integrate, main,
)


MANUAL = "FM1-PRACTICE-TUTORIALES-test.html"


def fixture():
    pages = {MANUAL: enc('<article data-fw="1"><div><h2>SKIFF</h2></div></article>'),
             "other.html": enc("<p>Preserve me</p>")}
    text = ('<script id="bundle" type="application/json">'
            + json.dumps({"pages": pages, "shared": {}, "files": {}})
            + '</script><script>const names = {'
            + json.dumps(MANUAL) + ':"Manual","other.html":"Other"};</script>')
    index = {"schema": 1, "app": "practice", "tutorials": [
        {"firmware": "SKIFF", "goal": "Test", "module": "firmware.tutorials",
         "ver": "1", "typ": "manual", "src": "https://example.com/manual",
         "steps": ["Step 1"], "warning": "Test only"}],
        "catalogue": [], "extra_leads": [], "conflicts": [], "batches": []}
    return text, index


class IncrementalUnicoTests(unittest.TestCase):
    def test_existing_index_and_active_links(self):
        text, index = fixture()
        self.assertIsNone(already_integrated(text, index))
        result, _ = integrate(text, index, "1.0")
        self.assertEqual(already_integrated(result, index)["version"], "1.0")

    def test_metadata_change_is_not_skipped(self):
        text, index = fixture()
        result, _ = integrate(text, index, "1.0")
        changed = copy.deepcopy(index)
        changed["catalogue"].append({"name": "new"})
        self.assertIsNone(already_integrated(result, changed))

    def test_modified_rendered_module_is_not_skipped(self):
        text, index = fixture()
        result, _ = integrate(text, index, "1.0")
        match = BUNDLE.search(result)
        data = json.loads(match.group(2))
        page = PAGE + "-v1.0.html"
        data["pages"][page] = enc(dec(data["pages"][page]).replace("Step 1", "changed"))
        altered = result[:match.start(2)] + json.dumps(data, separators=(",", ":")) + result[match.end(2):]
        self.assertIsNone(already_integrated(altered, index))

    def test_stale_manual_links_are_not_skipped(self):
        text, index = fixture()
        result, _ = integrate(text, index, "1.0")
        match = BUNDLE.search(result)
        data = json.loads(match.group(2))
        data["pages"][MANUAL] = enc(dec(data["pages"][MANUAL]).replace(PAGE+"-v1.0.html", "old.html"))
        altered = result[:match.start(2)] + json.dumps(data, separators=(",", ":")) + result[match.end(2):]
        self.assertIsNone(already_integrated(altered, index))

    def test_single_html_zip_and_external_report(self):
        text, index = fixture()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            master = root / "master.html"
            master.write_text(text)
            idx = root / "index.json"
            idx.write_text(json.dumps(index))
            out = root / "out"
            args = ["integrate_unico", "--master", str(master), "--index", str(idx),
                    "--out", str(out), "--version", "1.0", "--single-html"]
            with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()):
                main()
            html = out / "FM1-PRACTICE-UNICO-v1.0.html"
            with zipfile.ZipFile(out / "FM1-PRACTICE-UNICO-v1.0.zip") as archive:
                self.assertEqual(archive.namelist(), [html.name])
                self.assertEqual(archive.read(html.name), html.read_bytes())
            self.assertTrue((out / "INFORME-INTEGRACION-v1.0.json").exists())
            args = ["integrate_unico", "--master", str(html), "--index", str(idx),
                    "--out", str(out), "--version", "1.1", "--skip-unchanged", "--single-html"]
            stdout = io.StringIO()
            with patch.object(sys, "argv", args), contextlib.redirect_stdout(stdout):
                main()
            self.assertEqual(json.loads(stdout.getvalue())["status"], "unchanged")
            self.assertFalse((out / "FM1-PRACTICE-UNICO-v1.1.zip").exists())

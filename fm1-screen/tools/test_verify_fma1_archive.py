# SPDX-License-Identifier: GPL-3.0-only
import io
import json
import unittest
import warnings
import zipfile
from verify_fma1_archive import verify_archive, sha, RAW, META, SUMS


def fixture(*, raw=b'FMA1', meta=None, extra=(), manifest_edit=lambda s: s):
    files = [(RAW, raw), (META, json.dumps({'schema': 1, 'hasRaw': True} if meta is None else meta).encode()), *extra]
    manifest = manifest_edit(''.join(f'{sha(data)}  {name}\n' for name, data in files)).encode()
    target = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        with zipfile.ZipFile(target, 'w') as archive:
            for name, data in [*files, (SUMS, manifest)]:
                archive.writestr(name, data)
    return target.getvalue()


class ArchiveTest(unittest.TestCase):
    def test_valid(self):
        data = fixture(extra=(('LCD/t-1.png', b'not evaluated as image'),))
        report, raw = verify_archive(data, sha(data))
        self.assertEqual(raw, b'FMA1')
        self.assertTrue(report['manifestVerified'] and report['zipCrcRead'])
        self.assertTrue(report['externalDigestMatched'])
        self.assertFalse(report['captureOriginVerified'] or report['liveSynchronized'])

    def test_wrong_digest(self):
        with self.assertRaises(ValueError):
            verify_archive(fixture(), '0' * 64)

    def test_manifest(self):
        for edit in (lambda s: s.splitlines()[0] + '\n', lambda s: s + s.splitlines()[0] + '\n', lambda s: '0' + s[1:]):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                verify_archive(fixture(manifest_edit=edit))

    def test_bad_entries(self):
        for name in ('../outside', '/absolute', 'x\\y', 'x//y', RAW):
            with self.subTest(name=name), self.assertRaises(ValueError):
                verify_archive(fixture(extra=((name, b'x'),)))

    def test_reduced_or_invalid_raw(self):
        for data in (fixture(meta={'schema': 1, 'hasRaw': False}), fixture(raw=b'XXXX')):
            with self.assertRaises(ValueError):
                verify_archive(data)

    def test_crc(self):
        data = fixture(raw=b'FMA1unique_marker')
        with self.assertRaises(zipfile.BadZipFile):
            verify_archive(data.replace(b'FMA1unique_marker', b'FMA1wrong_marker!', 1))

    def test_limits(self):
        with self.assertRaises(ValueError):
            verify_archive(fixture(raw=b'FMA1' + bytes(16 * 1024 * 1024)))


if __name__ == '__main__':
    unittest.main()

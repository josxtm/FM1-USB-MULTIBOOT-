"""Offline acquisition regressions using synthetic bytes, never firmware execution."""
import hashlib
import io
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

import coldstart


class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cache = self.root / 'cache'
        self.data = (b'synthetic archive', b'synthetic firmware')
        self.assets = tuple(
            (name, len(data), hashlib.sha256(data).hexdigest(),
             'https://example.invalid/' + name)
            for name, data in zip(('engine.tar.gz', 'test.fwsc'), self.data)
        )
        self.sources = tuple(self.root / name for name, *_ in self.assets)
        for path, data in zip(self.sources, self.data):
            path.write_bytes(data)
        self.addCleanup(patch.stopall)
        patch.object(coldstart, 'ASSETS', self.assets).start()
        self.urlopen = patch.object(coldstart.urllib.request, 'urlopen').start()
        self.urlopen.side_effect = AssertionError('unexpected network request')

    def test_local_and_cache_reuse(self):
        paths = coldstart.acquire(self.cache, self.sources)
        self.assertEqual([p.read_bytes() for p in paths], list(self.data))
        self.assertTrue(all(p.stat().st_mode & 0o777 == 0o400 for p in paths))
        for path in self.sources:
            path.unlink()
        self.assertEqual(coldstart.acquire(self.cache, (None, None)), paths)
        self.urlopen.assert_not_called()

    def test_missing_offline(self):
        with self.assertRaises(FileNotFoundError):
            coldstart.acquire(self.cache, (None, None))
        self.assertEqual(list(self.cache.iterdir()), [])
        self.urlopen.assert_not_called()

    def test_equal_size_wrong_digest(self):
        self.sources[0].write_bytes(b'x' * len(self.data[0]))
        with self.assertRaisesRegex(ValueError, 'input identity mismatch'):
            coldstart.acquire(self.cache, self.sources)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_oversize(self):
        self.sources[0].write_bytes(self.data[0] + b'x')
        with self.assertRaises(ValueError):
            coldstart.acquire(self.cache, self.sources)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_corrupt_cache_not_overwritten(self):
        paths = coldstart.acquire(self.cache, self.sources)
        paths[0].chmod(0o600)
        paths[0].write_bytes(b'x' * len(self.data[0]))
        with self.assertRaisesRegex(ValueError, 'cache identity mismatch'):
            coldstart.acquire(self.cache, self.sources)
        self.assertEqual(paths[0].read_bytes(), b'x' * len(self.data[0]))
        self.urlopen.assert_not_called()

    def test_explicit_online_with_mock_transport(self):
        self.urlopen.side_effect = [io.BytesIO(data) for data in self.data]
        paths = coldstart.acquire(self.cache, (None, None), online=True)
        self.assertEqual([p.read_bytes() for p in paths], list(self.data))
        self.assertEqual([call.args[0] for call in self.urlopen.call_args_list],
                         [asset[3] for asset in self.assets])

    def test_network_failure_leaves_no_partial_file(self):
        self.urlopen.side_effect = urllib.error.URLError('synthetic DNS failure')
        with self.assertRaises(urllib.error.URLError):
            coldstart.acquire(self.cache, (None, None), online=True)
        self.assertEqual(list(self.cache.iterdir()), [])

    def test_second_input_failure_preserves_verified_first(self):
        self.sources[1].write_bytes(b'invalid')
        with self.assertRaises(ValueError):
            coldstart.acquire(self.cache, self.sources)
        self.assertEqual([p.name for p in self.cache.iterdir()], [self.assets[0][0]])
        self.assertEqual((self.cache / self.assets[0][0]).read_bytes(), self.data[0])
        self.sources[1].write_bytes(self.data[1])
        self.assertEqual([p.read_bytes() for p in coldstart.acquire(self.cache, self.sources)],
                         list(self.data))


if __name__ == '__main__':
    unittest.main(verbosity=2)

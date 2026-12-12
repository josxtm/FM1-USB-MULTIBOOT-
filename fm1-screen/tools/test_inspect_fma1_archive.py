# SPDX-License-Identifier: GPL-3.0-only
import json
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from inspect_fma1_archive import TOOLS, inspect_archive
from test_verify_fma1_archive import fixture, sha


def journal(*records):
    return b'FMA1' + b''.join(struct.pack('>BqH', direction, at, len(chunk)) + bytes(chunk)
                             for direction, at, chunk in records)


def frames():
    result = subprocess.run(['node', '--input-type=module', '-e', '''
import {info, track, dump} from './fixtures/felucca-184.mjs';
console.log(JSON.stringify([info, track(), dump()]));
'''], cwd=TOOLS, capture_output=True, timeout=10, check=True)
    return [bytes(frame) for frame in json.loads(result.stdout)]


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info, cls.track, cls.dump = frames()

    def test_fragmented_capture(self):
        raw = journal((0, 1000, self.info[:8]), (0, 2000, b'\xf8' + self.info[8:]),
                      (0, 3000, self.track + self.dump))
        archive = fixture(raw=raw)
        result = inspect_archive(archive, sha(archive))
        self.assertEqual(result['evidence']['sourceSha256'], sha(raw))
        self.assertTrue(result['integrity']['externalDigestMatched'])
        obs = result['evidence']['observations']
        self.assertEqual([x['kind'] for x in obs], ['info', 'track-selection-observed', 'ambiguous-dump'])
        self.assertIsNone(obs[-1]['track'])
        self.assertFalse(result['evidence']['liveSynchronized'])

    def test_gap_and_tx(self):
        raw = journal((0, 0, self.info), (0, 1, self.dump[:8]), (2, 2, b'x'),
                      (0, 3, self.dump[8:]), (0, 4, self.info),
                      (1, 5, b'\x90\x01\x01'), (0, 6, self.dump))
        result = inspect_archive(fixture(raw=raw))
        self.assertFalse(result['integrity']['externalDigestMatched'])
        ev = result['evidence']
        self.assertEqual(ev['gaps'], 1)
        self.assertEqual(ev['counts']['observedTx'], 1)
        self.assertFalse(any(x['kind'] == 'ambiguous-dump' for x in ev['observations']))
        self.assertFalse(ev['transportOpened'])

    def test_invalid_archive_never_calls_decoder(self):
        with patch('inspect_fma1_archive.subprocess.run') as mocked:
            with self.assertRaises(ValueError):
                inspect_archive(fixture(manifest_edit=lambda s: 'bad'))
            mocked.assert_not_called()

    def test_valid_zip_invalid_journal_rejected(self):
        with self.assertRaises(subprocess.CalledProcessError):
            inspect_archive(fixture(raw=b'FMA1x'))

    def test_cli_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'capture.zip'
            path.write_bytes(fixture(raw=b'FMA1x'))
            result = subprocess.run(['python3', str(TOOLS / 'inspect_fma1_archive.py'), str(path)],
                                    capture_output=True, timeout=40)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b'')
            self.assertIn(b'Session rejected', result.stderr)

    def test_decoder_digest_mismatch_rejected(self):
        fake = subprocess.CompletedProcess([], 0, stdout=b'{"sourceSha256":"wrong"}', stderr=b'')
        with patch('inspect_fma1_archive.subprocess.run', return_value=fake):
            with self.assertRaises(ValueError):
                inspect_archive(fixture())


if __name__ == '__main__':
    unittest.main()

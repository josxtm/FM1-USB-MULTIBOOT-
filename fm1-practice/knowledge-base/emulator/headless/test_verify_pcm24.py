import hashlib
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path
from verify_pcm24 import assess, verified_copy, assess_signal, signal_stats, shot, check_snapshot


def meta(raw, width):
    return {'rate_hz': 44100, 'channels': 2, 'sample_bytes': width,
            'valid_bits': width * 8, 'bytes': len(raw),
            'frames': len(raw) // (2 * width), 'sha256': hashlib.sha256(raw).hexdigest()}


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.raw24 = b'\x00\x00\x80\xff\xff\x7f'
        self.raw16 = b'\x00\x80\xff\x7f'
        self.m24, self.m16 = meta(self.raw24, 3), meta(self.raw16, 2)

    def check(self, **overrides):
        kwargs = dict(v15=self.m24, felucca=self.m16, raw24=self.raw24,
                      legacy16=self.raw16, official16=self.raw16, candidate16=self.raw16)
        kwargs.update(overrides)
        return assess(**kwargs)

    def test_exact_parity(self):
        self.assertEqual(self.check()['v15_peak'], 8388608)

    def test_bad_rate(self):
        with self.assertRaises(ValueError): self.check(v15=dict(self.m24, rate_hz=48000))

    def test_bad_hash(self):
        with self.assertRaises(ValueError): self.check(v15=dict(self.m24, sha256='0'*64))

    def test_silent_v15(self):
        with self.assertRaisesRegex(ValueError, 'silent'):
            self.check(v15=meta(bytes(6), 3), raw24=bytes(6))

    def test_legacy_difference(self):
        with self.assertRaisesRegex(ValueError, 'regression'): self.check(legacy16=bytes(4))

    def test_baseline_difference(self):
        with self.assertRaisesRegex(ValueError, 'regression'): self.check(official16=bytes(4))

    def test_empty(self):
        with self.assertRaises(ValueError): self.check(v15=meta(b'', 3), raw24=b'')

    def test_copy_and_reject_wrong_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); src = root/'src'; src.write_bytes(self.raw24)
            with self.assertRaises(ValueError): verified_copy(src, root/'bad', '0'*64)
            self.assertFalse((root/'bad').exists())
            dest = verified_copy(src, root/'ok', self.m24['sha256'])
            self.assertEqual(dest.read_bytes(), self.raw24)


class SnapshotTests(unittest.TestCase):
    def check_save(self, width=3, packets=1863, samples=0, copies=1):
        capture = dict(meta(bytes(2 * width * packets), width), packets=packets, empty_packets=0)
        line = (f'usb audio: 2 ch at 44100 Hz, {samples} samples in 1863 packets '
                '(0 empty, 0 of them underruns) -> legacy.raw\n')
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / 'engine.log'
            warning = 'usb audio: 3-byte samples are not decoded (16-bit only); nothing recorded\n'
            log.write_text((warning if width == 3 else '') + line * copies)
            return check_snapshot(log, capture)

    def test_s24_has_packets_but_no_legacy_samples(self):
        self.assertEqual(self.check_save()['packets'], 1863)

    def test_rejects_tail_and_missing_packets(self):
        for packets in (1903, 1862):
            with self.subTest(packets=packets), self.assertRaisesRegex(ValueError, 'boundary'):
                self.check_save(packets=packets)

    def test_requires_exactly_one_save(self):
        for copies in (0, 2):
            with self.subTest(copies=copies), self.assertRaisesRegex(ValueError, 'one USB'):
                self.check_save(copies=copies)

    def test_s16_checks_interleaved_sample_count(self):
        self.assertEqual(self.check_save(width=2, samples=3726)['s16_samples'], 3726)
        with self.assertRaisesRegex(ValueError, 'boundary'):
            self.check_save(width=2, samples=3725)


class SignalControlTests(unittest.TestCase):
    def setUp(self):
        self.played = b''.join(v.to_bytes(3, 'little', signed=True) for v in (1025, -1025, 2048, -2048))
        self.quiet = bytes(len(self.played))

    def compare(self, quiet=None):
        quiet = self.quiet if quiet is None else quiet
        return assess_signal(meta(self.played, 3), self.played, meta(quiet, 3), quiet)

    def test_active_above_control(self):
        r = self.compare()
        self.assertEqual(r['active']['peak'], 2048)
        self.assertEqual(r['active']['nonzero_low_byte_samples'], 2)
        self.assertEqual(r['quiet']['rms'], 0)

    def test_identical_control_rejected(self):
        with self.assertRaisesRegex(ValueError, 'not above'): self.compare(self.played)

    def test_louder_control_rejected(self):
        quiet = (4096).to_bytes(3, 'little', signed=True) * 4
        with self.assertRaisesRegex(ValueError, 'not above'): self.compare(quiet)

    def test_bad_control_hash(self):
        with self.assertRaisesRegex(ValueError, 'inconsistent'):
            assess_signal(meta(self.played, 3), self.played, dict(meta(self.quiet, 3), sha256='0'*64), self.quiet)

    def test_padded_samples_are_diagnostic_only(self):
        self.assertEqual(signal_stats(bytes.fromhex('00010000ffff'))['nonzero_low_byte_samples'], 0)

    def test_quiet_shot_disables_both_note_paths(self):
        with tempfile.TemporaryDirectory() as tmp, patch('verify_pcm24.subprocess.run') as run:
            root = Path(tmp)
            shot(root/'engine', root/'firmware', root/'quiet', True, notes=False)
            env = run.call_args.kwargs['env']
            self.assertEqual((env['FM1_BENCH_KEYS'], env['FM1_USB_SEND']), ('', ''))
            self.assertEqual(env['FM1_USB_PCM_TRACE'], '1')


if __name__ == '__main__': unittest.main()

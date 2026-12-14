import tempfile
import unittest
import wave
from pathlib import Path
from pcm_capture import decode, write_capture


def packet(seq, data, rate=44100, channels=2, width=3, bits=24, tag=1, ep=132):
    return f'FM1_PCM_V1 {seq} {rate} {channels} {width} {bits} {tag} {ep} {data.hex()}\n'


class CaptureTests(unittest.TestCase):
    def test_pcm24_signed_extremes_preserved(self):
        samples = [-8388608, 8388607, -1, 0, 1, 123456]
        data = b''.join(v.to_bytes(3, 'little', signed=True) for v in samples)
        raw, meta = decode([packet(1, data)])
        self.assertEqual(raw, data)
        self.assertEqual(meta['frames'], 3)
        self.assertEqual(meta['valid_bits'], 24)

    def test_pcm16_legacy_exact(self):
        data = b'\x00\x80\xff\x7f'
        self.assertEqual(decode([packet(1, data, width=2, bits=16)])[0], data)

    def test_variable_packet_sizes_and_empty(self):
        a, b = bytes(44*6), bytes([42])*(45*6)
        raw, meta = decode(['unrelated log\n', packet(1, a), packet(2, b''), packet(3, b)])
        self.assertEqual(raw, a+b)
        self.assertEqual((meta['frames'], meta['empty_packets']), (89, 1))

    def test_wave_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); log = root / 'engine.log'; data = bytes(range(12))
            log.write_text(packet(1, data)); write_capture(log, root / 'out')
            with wave.open(str(root/'out/usb.wav'), 'rb') as f:
                self.assertEqual((f.getnchannels(), f.getsampwidth(), f.getframerate()), (2, 3, 44100))
                self.assertEqual(f.readframes(2), data)

    def test_rejects_misaligned(self):
        with self.assertRaises(ValueError): decode([packet(1, bytes(5))])

    def test_rejects_non_pcm(self):
        with self.assertRaises(ValueError): decode([packet(1, bytes(6), tag=3)])

    def test_rejects_24_in_32(self):
        with self.assertRaises(ValueError): decode([packet(1, bytes(8), width=4)])

    def test_rejects_rate_change(self):
        with self.assertRaises(ValueError): decode([packet(1, bytes(6)), packet(2, bytes(6), rate=48000)])

    def test_rejects_sequence_gap_or_duplicate(self):
        for seq in (1, 3):
            with self.subTest(seq=seq), self.assertRaises(ValueError):
                decode([packet(1, bytes(6)), packet(seq, bytes(6))])

    def test_rejects_empty_and_malformed(self):
        for lines in ([], [packet(1, b'')], ['FM1_PCM_V1 bad\n']):
            with self.subTest(lines=lines), self.assertRaises(ValueError): decode(lines)

    def test_rejects_oversized_packet(self):
        with self.assertRaises(ValueError): decode([packet(1, bytes(1026))])


if __name__ == '__main__': unittest.main()

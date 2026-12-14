import unittest
from td3mo.virtual import VirtualBank, frame, empty_payload, ACK, NAK, schedule, midi_trace

class VirtualTests(unittest.TestCase):
    def test_64_slots(self):
        bank = VirtualBank()
        for g in range(4):
            for s in range(16):
                raw = bytearray(empty_payload()); raw[0] = g; raw[1] = s
                self.assertEqual(bank.exchange(frame(0x78, bytes([g,s])+raw)), ACK)
        for g in range(4):
            for s in range(16):
                self.assertEqual(bank.exchange(frame(0x77, bytes([g,s])))[10:12], bytes([g,s]))
    def test_invalid(self):
        bank = VirtualBank()
        self.assertEqual(bank.exchange(frame(0x77,b'\x04\x00')), NAK)
        for msg in (b'bad', frame(0x03,b'\x30'), frame(0x77), frame(0x78,b'\x00\x00'+bytes([16])*112)):
            with self.assertRaises(ValueError): bank.exchange(msg)
    def test_timing_and_overlap(self):
        steps = [{'time':'note','note':36,'slide':True}, {'time':'note','note':43,'accent':True}, {'time':'tie'}, {'time':'rest'}]
        seg = schedule(steps)
        self.assertEqual(sum(s['samples'] for s in seg), 24000)
        self.assertTrue(seg[1]['slide']); self.assertFalse(seg[1]['trigger'])
        self.assertTrue(seg[2]['gate'])
        trace = midi_trace(seg)
        self.assertEqual(trace[:3], [[0,144,36,80],[6000,144,43,110],[6000,128,36,0]])
        self.assertEqual(trace[-1][1:], [128,43,0])
    def test_fractional_clock_and_repeats(self):
        seg = schedule([{'time':'rest'}]*16,bpm=137,bars=10, sample_rate=44100)
        self.assertEqual(sum(s['samples'] for s in seg), round(60*44100*40/137))
        self.assertEqual(midi_trace(seg), [])
    def test_tie_after_rest(self):
        self.assertFalse(any(s['gate'] for s in schedule([{'time':'rest'},{'time':'tie'}])))
    def test_validation(self):
        for steps in ([], [{'time':'note','note':128}], [{'time':'x'}]):
            with self.assertRaises(ValueError): schedule(steps)

if __name__ == '__main__': unittest.main()

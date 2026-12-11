import copy
import unittest
from observer import Monitor, annotate_pattern

def note(n, role='pitched'):
    return {'role': role, 'midi': n, 'start_tick': 0, 'duration_tick': 120}

class PatternTests(unittest.TestCase):
    def test_scale_and_preserve(self):
        e = [note(60), note(61), note(61, 'control'), note(61, 'percussion'), note(61, 'unknown')]
        old = copy.deepcopy(e)
        a = annotate_pattern(e, 'scale-001', 0)
        self.assertEqual([x['in_scale'] for x in a['annotations']], [True, False, None, None, None])
        self.assertEqual(old, e)
    def test_all_roots(self):
        for r in range(12):
            a = annotate_pattern([note(60+r), note(61+r)], 'scale-001', r)
            self.assertEqual([x['in_scale'] for x in a['annotations']], [True, False])
    def test_bad_inputs(self):
        for events, id_, root in [([note(128)], 'scale-001', 0), ([note(60, 'maybe')], 'scale-001', 0), ([], 'wrong', 0), ([], 'scale-001', True)]:
            with self.assertRaises(ValueError): annotate_pattern(events, id_, root)

class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.m = Monitor('A', 1)
        self.m.begin(0)
    def triad(self):
        for i,n in enumerate([64,67,72],1): self.m.feed(i,'A',[0x90,n,100])
    def test_inversion(self):
        self.triad(); s=self.m.snapshot()
        self.assertIn({'id':'chord-001','root':0}, s['candidates']); self.assertEqual(s['bass_pc'],4)
        self.assertIsNone(s['selected']); self.assertIsNone(s['confidence'])
    def test_zero_velocity_off(self):
        self.triad(); self.m.feed(4,'A',[0x90,72,0]); self.assertFalse(self.m.snapshot()['candidates'])
    def test_other_channel_and_clock(self):
        self.m.feed(1,'A',[0x91,60,100]); self.m.feed(2,'A',[0xF8]); self.assertEqual(self.m.snapshot()['pitch_classes'],[])
    def test_gap(self):
        self.triad(); self.m.feed(5,'A',[0x80,64,0]); self.assertEqual(self.m.snapshot()['reason'],'SEQUENCE_GAP'); self.assertEqual(self.m.snapshot()['candidates'],[])
        self.m.feed(6,'A',[0x90,60,1]); self.assertFalse(self.m.snapshot()['valid'])
    def test_sustain_and_bend(self):
        for msg, reason in [([0xB0,64,127],'UNSUPPORTED_CC'),([0xE0,1,64],'PITCH_BEND')]:
            self.m.begin(0); self.triad(); self.m.feed(4,'A',msg); self.assertEqual(self.m.snapshot()['reason'],reason)
    def test_repeated_and_unmatched(self):
        self.triad(); self.m.feed(4,'A',[0x90,64,1]); self.assertEqual(self.m.snapshot()['reason'],'REPEATED_NOTE_ON')
        self.m.begin(0); self.m.feed(1,'A',[0x80,64,0]); self.assertEqual(self.m.snapshot()['reason'],'UNMATCHED_NOTE_OFF')
    def test_source_and_malformed(self):
        self.m.feed(1,'B',[0x90,60,1]); self.assertEqual(self.m.snapshot()['reason'],'SOURCE_MISMATCH')
        self.m.begin(0); self.m.feed(1,'A',[0x90,60]); self.assertEqual(self.m.snapshot()['reason'],'MALFORMED')
    def test_explicit_recovery(self):
        self.m.reset(); self.m.feed(1,'A',[0x90,60,1]); self.assertFalse(self.m.snapshot()['valid']); self.m.begin(0); self.triad(); self.assertTrue(self.m.snapshot()['candidates'])
    def test_all_roots(self):
        for r in range(12):
            self.m.begin(0)
            for i,n in enumerate([60+r,64+r,67+r],1): self.m.feed(i,'A',[0x90,n,100])
            self.assertIn({'id':'chord-001','root':r}, self.m.snapshot()['candidates'])

if __name__ == '__main__': unittest.main(verbosity=2)

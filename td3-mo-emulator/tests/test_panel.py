import unittest
from td3mo.panel import Panel
from td3mo.track import SCHEMA


class PanelTests(unittest.TestCase):
    def setUp(self):
        self.patterns={(0,0):dict(steps=[dict(time='note',note=36)],triplet=False),(0,1):dict(steps=[dict(time='note',note=43)],triplet=True)}
        self.p=Panel(self.patterns)
    def test_initial_state(self):
        s=self.p.state(); self.assertEqual(s['mode'],'pattern_play'); self.assertFalse(s['hardware_access']); self.assertFalse(s['gate_led'])
        self.assertEqual(self.p.preview()['midi'][0],[0,144,36,80])
    def test_selection_and_write(self):
        self.p.select_pattern(0,1)
        with self.assertRaises(ValueError): self.p.write_pattern(self.patterns[0,0])
        self.p.select_mode('pattern_write'); self.p.write_pattern(self.patterns[0,0]); self.p.select_mode('pattern_play')
        self.assertEqual(self.p.preview()['midi'][0],[0,144,36,80]); self.assertEqual(self.patterns[0,1]['steps'][0]['note'],43)
    def test_invalid_write_is_atomic(self):
        self.p.select_mode('pattern_write')
        with self.assertRaises(ValueError): self.p.write_pattern(dict(steps=[],triplet=False))
        self.p.select_mode('pattern_play'); self.assertEqual(self.p.preview()['midi'][0],[0,144,36,80])
    def test_track_write_and_play(self):
        t=dict(schema=SCHEMA,entries=[dict(group=0,slot=1,repeats=2)])
        self.p.select_mode('track_write'); self.p.write_track(t); t['entries'][0]['repeats']=1
        self.p.select_mode('track_play'); r=self.p.preview()
        self.assertEqual(sum(s['samples'] for s in r['segments']),16000)
    def test_clock_and_gate_led(self):
        self.p.select_clock('midi_usb')
        with self.assertRaises(ValueError): self.p.preview()
        self.p.receive(0,0xfa,'midi_din'); self.assertFalse(self.p.state()['running'])
        self.p.receive(0,0xfa,'midi_usb'); self.p.receive(0,0xf8,'midi_usb')
        self.assertTrue(self.p.state()['gate_led']); self.assertTrue(self.p.state()['running'])
        self.p.stop(10); self.assertFalse(self.p.state()['gate_led']); self.assertFalse(self.p.state()['running'])
    def test_running_interlock(self):
        self.p.select_clock('midi_din'); self.p.receive(0,0xfa,'midi_din')
        for f,args in [(self.p.select_mode,('pattern_write',)),(self.p.select_pattern,(0,1)),(self.p.select_clock,('internal',))]:
            with self.assertRaises(ValueError): f(*args)
        self.p.stop(1); self.p.select_mode('pattern_write')
    def test_invalid_selection(self):
        for f,args in [(self.p.select_pattern,(0,2)),(self.p.select_mode,('unknown',)),(self.p.select_clock,('trigger',)),(self.p.receive,(0,0xfa,'midi_din'))]:
            with self.assertRaises(ValueError): f(*args)

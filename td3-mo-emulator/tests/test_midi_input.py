import unittest
from td3mo.device import DEFAULT_CONFIG
from td3mo.midi_input import MidiInput


class InputTests(unittest.TestCase):
    def receiver(self, **kw):
        cfg=bytearray(DEFAULT_CONFIG)
        for k,v in kw.items(): cfg[int(k[1:])]=v
        return MidiInput(cfg)

    def test_legato_and_release(self):
        m=self.receiver()
        self.assertTrue(m.receive([0x90,36,80])['trigger'])
        s=m.receive([0x90,43,110]); self.assertTrue(s['slide']); self.assertTrue(s['accent'])
        self.assertEqual(m.receive([0x80,43,0])['note'],36)
        self.assertFalse(m.receive([0x90,36,0])['gate'])

    def test_priority(self):
        for priority,expected in [(0,36),(1,48),(2,40)]:
            m=self.receiver(i4=priority)
            for note in [48,36,40]: s=m.receive([0x90,note,100])
            self.assertEqual(s['note'],expected)

    def test_multitrigger_and_transpose(self):
        m=self.receiver(i5=1,i2=24)
        self.assertEqual(m.receive([0x90,36,80])['note'],48)
        s=m.receive([0x90,43,80]); self.assertTrue(s['trigger']); self.assertFalse(s['slide'])

    def test_channel_cc_bend_panic(self):
        m=self.receiver(i1=3)
        self.assertFalse(m.receive([0x90,36,100])['gate'])
        self.assertTrue(m.receive([0x93,36,100])['gate'])
        self.assertEqual(m.receive([0xb3,74,55])['cutoff_cc74'],55)
        self.assertEqual(m.receive([0xe3,0,0])['bend_semitones'],-2)
        self.assertFalse(m.receive([0xb3,123,0])['gate'])

    def test_clock_source_and_continue(self):
        m=self.receiver(i8=2)
        self.assertFalse(m.receive([0xfa])['running'])
        self.assertTrue(m.receive([0xfa],'midi_usb')['running'])
        for _ in range(24): s=m.receive([0xf8],'midi_usb')
        self.assertEqual(s['ticks'],24)
        self.assertFalse(m.receive([0xfc],'midi_usb')['running'])
        self.assertEqual(m.receive([0xf8],'midi_usb')['ticks'],24)
        self.assertTrue(m.receive([0xfb],'midi_usb')['running'])
        self.assertEqual(m.receive([0xf8],'midi_usb')['ticks'],25)
        self.assertEqual(m.receive([0xfa],'midi_usb')['ticks'],0)

    def test_invalid_no_mutation(self):
        m=self.receiver(); before=m.state()
        for msg in ([],[0x90,36],[0x90,128,100],[0xf0,0x01],[0xb0,1,1],[0xfa,1]):
            with self.assertRaises(ValueError): m.receive(msg)
            self.assertEqual(m.state(),before)

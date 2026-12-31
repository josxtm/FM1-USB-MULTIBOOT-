import unittest
from contract import ContractError
from midi_stream import MidiStream

class MidiStreamTests(unittest.TestCase):
    def setUp(self): self.p = MidiStream()
    def feed(self, s, t=1): return self.p.feed(bytes.fromhex(s), t)
    def test_fragment(self):
        self.assertEqual(self.feed('903c'), [])
        self.assertEqual(self.feed('64', 2), [(2, b'\x90\x3c\x64')])
    def test_running(self): self.assertEqual([x[1].hex() for x in self.feed('903c643d00')], ['903c64','903d00'])
    def test_realtime(self): self.assertEqual([x[1].hex() for x in self.feed('903cf864')], ['f8','903c64'])
    def test_sysex(self):
        self.assertEqual(self.feed('f07d'), [])
        self.assertEqual([x[1].hex() for x in self.feed('01f802f7',2)], ['f8','f07d0102f7'])
    def test_short_channel(self): self.assertEqual([x[1].hex() for x in self.feed('c00102d00304')], ['c001','c002','d003','d004'])
    def test_system(self): self.assertEqual([x[1].hex() for x in self.feed('f101f20102f303f6')], ['f101','f20102','f303','f6'])
    def test_system_cancels_running(self):
        with self.assertRaises(ContractError): self.feed('903c64f601')
    def test_undefined(self):
        for b in ['f4','f5','f9','fd','f7']:
            self.p.reset()
            with self.assertRaises(ContractError): self.feed(b)
    def test_interruption(self):
        with self.assertRaises(ContractError): self.feed('903c803c00')
    def test_orphan(self):
        with self.assertRaises(ContractError): self.feed('3c64')
    def test_limit(self):
        self.p=MidiStream(4)
        self.assertEqual(self.feed('f00102f7')[0][1].hex(),'f00102f7')
        with self.assertRaises(ContractError): self.feed('f0010203f7')
    def test_clock(self):
        self.feed('f8', 3)
        with self.assertRaises(ContractError): self.feed('f8',2)
    def test_reset(self):
        with self.assertRaises(ContractError): self.feed('01')
        with self.assertRaises(ContractError): self.feed('f8')
        self.p.reset()
        self.assertEqual(self.feed('f8'),[(1,b'\xf8')])
    def test_finish(self):
        self.feed('903c')
        with self.assertRaises(ContractError): self.p.finish()
    def test_complete(self):
        self.feed('903c64')
        self.p.finish()
    def test_isolation(self):
        self.feed('903c64')
        with self.assertRaises(ContractError): MidiStream().feed(b'\x3d\x64',1)
    def test_quota(self):
        with self.assertRaises(ContractError): self.p.feed(b'\xf8'*4097,1)
    def test_invalid_sysex_status(self):
        with self.assertRaises(ContractError): self.feed('f07d903c64f7')
    def test_all_channels(self):
        for ch in range(16):
            self.p.reset()
            msg=bytes([0x90|ch,60,100,61,0])
            self.assertEqual([v for _,v in self.p.feed(msg,1)],[msg[:3],bytes([msg[0],61,0])])

import hashlib
import json
import os
import unittest
from pathlib import Path
from contract import ContractError
from native_ump import NativeUMP
from midi_pipeline import convert_batch
from test_trace_v2 import E

@unittest.skipUnless(os.environ.get('FAB_NATIVE_LIB'), 'requires verified locally compiled NetUMP')
class NativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.codec=NativeUMP(os.environ['FAB_NATIVE_LIB'],expected_sha256=os.environ['FAB_NATIVE_SHA256'])
    def test_channel(self):
        for ch in range(16):
            for status in range(8,15):
                b=bytes([status*16+ch,60,127][:2 if status in (12,13) else 3])
                self.assertEqual(self.codec.decode(self.codec.encode(b)),b)
    def test_system(self):
        for h in ('f101','f20102','f303','f6','f8','fa','fb','fc','fe','ff'):
            b=bytes.fromhex(h);self.assertEqual(self.codec.decode(self.codec.encode(b)),b)
    def test_sysex_all_lengths(self):
        for length in range(1,767):
            b=b'\xf0'+bytes(i%128 for i in range(length))+b'\xf7'
            self.assertEqual(self.codec.decode(self.codec.encode(b)),b)
    def test_bad_library_pin(self):
        with self.assertRaises(ContractError): NativeUMP(os.environ['FAB_NATIVE_LIB'],expected_sha256='0'*64)
    def test_bad_midi(self):
        for h in ('','90','903c','903c80','903c64903d64','f001','f0f7','f9'):
            with self.subTest(h=h),self.assertRaises(ContractError): self.codec.encode(bytes.fromhex(h))
    def test_bad_ump(self):
        for p in ([],[(0x40903c00,0x80000000)],[(0x21903c64,)],[(0x20903c64,0)],[(0x20903cff,)],[(0x20c00102,)],[(0x30077d00,0)],[(0x30167d00,0)],[(0x30317d00,0)],[(0x30017d01,0)],[(0x3001ff00,0)],[(0x10f80001,)],[(True,)]):
            with self.subTest(p=p),self.assertRaises(ContractError): self.codec.decode(p)
    def test_pipeline_interleaving(self):
        a=dict(E,bytes_hex='903c',mono_ns=1)
        b=dict(E,device_id='B',seq=2,bytes_hex='b0017f',mono_ns=2)
        c=dict(E,seq=3,bytes_hex='f8643d00',mono_ns=3)
        result=convert_batch(map(json.dumps,[a,b,c]),run_id='r',session_id='s',routes={('A',0),('B',0)},codec=self.codec)
        self.assertEqual(result['original_trace'],[a,b,c])
        self.assertEqual([(x['device_id'],x['midi_hex']) for x in result['frames']],[('B','b0017f'),('A','f8'),('A','903c64'),('A','903d00')])
    def test_pipeline_incomplete(self):
        with self.assertRaises(ContractError): convert_batch([json.dumps(dict(E,bytes_hex='903c'))],run_id='r',session_id='s',routes={('A',0)},codec=self.codec)
    def test_pipeline_clock_change(self):
        with self.assertRaises(ContractError): convert_batch(map(json.dumps,[E,dict(E,seq=2,clock_id='other')]),run_id='r',session_id='s',routes={('A',0)},codec=self.codec)
    def test_pipeline_real_rejected(self):
        with self.assertRaises(ContractError): convert_batch([json.dumps(dict(E,source='REAL_APK_VIRTUAL',transport='android_virtual'))],run_id='r',session_id='s',routes={('A',0)},codec=self.codec)
    def test_pipeline_quota(self):
        with self.assertRaises(ContractError): convert_batch([json.dumps(dict(E,bytes_hex='f8'*257))],run_id='r',session_id='s',routes={('A',0)},codec=self.codec)

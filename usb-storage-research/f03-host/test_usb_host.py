import ctypes as C
import sys
import unittest
from pathlib import Path
from usb_host_fixture import Stick,Host,USBError,setup,DEVICE,CONFIG
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'f02-r2'))
import fat32_msc_test as f

class Tests(unittest.TestCase):
    def setUp(self):self.image,_=f.fixture();self.d=Stick(self.image)
    def host(self):return Host(self.d,LIB,f)
    def test_device_descriptor(self):self.assertEqual(self.d.control(0,setup(0x80,6,0x100,n=8)),DEVICE[:8])
    def test_configuration_descriptor(self):self.assertEqual(len(CONFIG),32);self.assertEqual(self.d.control(0,setup(0x80,6,0x200,n=9)),CONFIG[:9])
    def test_address(self):
        self.d.control(0,setup(0,5,7))
        with self.assertRaises(USBError):self.d.control(0,setup(0x80,6,0x100,n=8))
    def test_unconfigured(self):
        with self.assertRaises(USBError):self.d.bulk_out(0,1,b'')
    def test_config_before_address(self):
        with self.assertRaises(USBError):self.d.control(0,setup(0,9,1))
    def test_enumerate(self):h=self.host();self.assertEqual((self.d.address,self.d.config,h.m.blocks),(1,1,f.TOTAL))
    def test_extract(self):h=self.host();self.assertEqual(h.extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertGreater(self.d.packets,100)
    def test_mbr(self):
        image,_=f.fixture(True);self.d.attach(image);self.assertEqual(self.host().extract(f.NAME,f.DIGEST,0),f.PAYLOAD)
    def test_digest(self):
        with self.assertRaisesRegex(USBError,'digest'):self.host().extract(f.NAME,'0'*64)
    def test_stall_recovery(self):h=self.host();self.d.fault='stall';self.assertEqual(h.extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertEqual(h.resets,1);self.assertFalse(self.d.halted)
    def test_timeout_recovery(self):h=self.host();self.d.fault='timeout';self.assertEqual(h.extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertEqual(h.resets,1)
    def test_detach_mid_read(self):
        h=self.host();self.d.fault='detach'
        with self.assertRaises(USBError):h.extract(f.NAME,f.DIGEST)
    def test_same_capacity_replacement(self):
        h=self.host();self.d.detach();self.d.attach(self.image)
        with self.assertRaisesRegex(USBError,'stale'):h.extract(f.NAME,f.DIGEST)
        self.assertEqual(self.host().extract(f.NAME,f.DIGEST),f.PAYLOAD)
    def test_bus_reset_invalidates(self):
        h=self.host();self.d.bus_reset()
        with self.assertRaisesRegex(USBError,'stale'):h.extract(f.NAME,f.DIGEST)
    def test_bad_cbw(self):
        h=self.host()
        with self.assertRaises(USBError):self.d.bulk_out(1,1,b'x'*31)
        self.assertEqual(self.d.halted,{1,0x81});h.reset(None);self.assertFalse(self.d.halted)
    def test_wrong_endpoint(self):
        self.host()
        with self.assertRaises(USBError):self.d.bulk_in(1,0x82,64)
    def test_write_rejected(self):
        self.host();before=self.d.digest
        cbw=b'USBC'+b'\x01\0\0\0'+b'\0'*4+b'\0\0\x0a'+b'\x2a'+b'\0'*15
        self.d.bulk_out(1,1,cbw);self.assertEqual(self.d.bulk_in(1,0x81,13)[12],1);self.assertEqual(self.d.digest,before)
    def test_isolation(self):
        h=self.host();other=Stick(self.image);h2=Host(other,LIB,f);self.d.detach();self.assertEqual(h2.extract(f.NAME,f.DIGEST),f.PAYLOAD)
    def test_immutable_medium(self):
        before=self.d.digest;self.image[0]^=1;self.assertEqual(self.host().extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertEqual(self.d.digest,before)

if __name__=='__main__':
    LIB=C.CDLL(str(Path(sys.argv.pop(1)).resolve()))
    LIB.msc_probe.argtypes=[C.POINTER(f.MSC),C.POINTER(f.Xport),C.c_uint8]
    LIB.msc_read.argtypes=[C.POINTER(f.MSC),C.c_uint32,C.c_uint16,C.c_void_p]
    LIB.fm1_extract_root.argtypes=[C.POINTER(f.MSC),C.c_int,C.c_char_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_uint32)]
    unittest.main()

import ctypes as C
import sys
import unittest
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/p) for p in ('f03-host','f02-r2')]
import fat32_msc_test as f
from usb_host_fixture import Stick,USBError
from sie import SIE,RegisterHost,CON0,CON1,INDEX,CSR,RXCSR,COUNT,EP1_RADR
class Tests(unittest.TestCase):
    def setUp(self):self.image,_=f.fixture();self.d=Stick(self.image)
    def host(self):return RegisterHost(self.d,LIB,f)
    def test_extract(self):
        h=self.host();self.assertEqual(h.extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertGreater(len(h.sie.trace),100)
    def test_mbr(self):
        b,_=f.fixture(True);self.d.attach(b);self.assertEqual(self.host().extract(f.NAME,f.DIGEST,0),f.PAYLOAD)
    def test_mack_reset(self):
        q=SIE(self.d);q.write(CON1,0x4000);self.assertEqual(q.read(CON1),0);q.write(CON0,0x25);q.write(CON1,0x4000);self.assertEqual(q.read(CON1),0x8000)
    def test_device_role_rejected(self):
        with self.assertRaises(USBError):SIE(self.d).write(CON0,0x3c)
    def test_banked_registers(self):
        h=self.host();h.wr(INDEX,1);h.wr(CSR,0x48);h.wr(INDEX,0);self.assertEqual(h.rd(CSR),0)
    def test_invalid_index(self):
        h=self.host()
        with self.assertRaises(USBError):h.wr(INDEX,2)
    def test_dma_bounds(self):
        q=SIE(self.d)
        for a,n in ((500,64),(-1,1),(0,65)):
            with self.assertRaises(USBError):q.dma(a,n)
    def test_rx_dma_invalid(self):
        h=self.host();h.sie.write(EP1_RADR,500);h.wr(INDEX,1);h.wr(RXCSR,0x20);self.assertEqual(h.rd(RXCSR),8)
    def test_stall(self):
        h=self.host();self.d.fault='stall';self.assertEqual(h.extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertEqual(h.resets,1)
    def test_timeout(self):
        h=self.host();self.d.fault='timeout';self.assertEqual(h.extract(f.NAME,f.DIGEST),f.PAYLOAD);self.assertEqual(h.resets,1)
    def test_detach(self):
        h=self.host();self.d.fault='detach'
        with self.assertRaises(USBError):h.extract(f.NAME,f.DIGEST)
    def test_replacement(self):
        h=self.host();self.d.attach(self.image)
        with self.assertRaises(USBError):h.extract(f.NAME,f.DIGEST)
    def test_digest(self):
        with self.assertRaisesRegex(USBError,'digest'):self.host().extract(f.NAME,'0'*64)
    def test_unsupported_mmio(self):
        with self.assertRaises(USBError):SIE(self.d).write(0x11810,0)
if __name__=='__main__':
    LIB=C.CDLL(str(Path(sys.argv.pop(1)).resolve()));LIB.msc_probe.argtypes=[C.POINTER(f.MSC),C.POINTER(f.Xport),C.c_uint8];LIB.msc_read.argtypes=[C.POINTER(f.MSC),C.c_uint32,C.c_uint16,C.c_void_p];LIB.fm1_extract_root.argtypes=[C.POINTER(f.MSC),C.c_int,C.c_char_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_uint32)];unittest.main()

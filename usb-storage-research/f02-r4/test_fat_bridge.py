"""Original C FAT parser + geometry guard + actual compiled MSC, synthetic USB."""
import ctypes as C
import hashlib
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'f02-r2'))
import fat32_msc_test as f

class Tests(unittest.TestCase):
    def setUp(self): self.image,_=f.fixture();self.medium=f.Medium(self.image,LIB)
    def extract(self,medium=None,slot=-1,cap=700,name=f.NAME):
        m=medium or self.medium;out=C.create_string_buffer(cap);written=C.c_uint32(123)
        rc=LIB.fm1_extract_root(C.byref(m.m),slot,name,out,cap,C.byref(written))
        if rc: self.assertEqual(written.value,0);return None
        return out.raw[:written.value]
    def fat(self,c,n,mirror=True):
        for copy in range(2 if mirror else 1):f.p32(self.image,(f.RESERVED+copy*f.FAT_SIZE)*512+c*4,n)
    def test_fragmented(self): self.assertEqual(self.extract(),f.PAYLOAD)
    def test_mbr(self):
        image,_=f.fixture(True);self.assertEqual(self.extract(f.Medium(image,LIB),0),f.PAYLOAD)
    def test_undersized_buffer(self):self.assertIsNone(self.extract(cap=699))
    def test_cycle(self):self.fat(3,3);self.assertIsNone(self.extract())
    def test_mirror(self):self.fat(3,8,False);self.assertIsNone(self.extract())
    def test_early_eoc(self):self.fat(3,f.EOC);self.assertIsNone(self.extract())
    def test_long_chain(self):self.fat(7,8);self.assertIsNone(self.extract())
    def test_bad_cluster(self):self.fat(3,0x0ffffff7);self.assertIsNone(self.extract())
    def test_root_crosslink(self):self.fat(3,2);self.assertIsNone(self.extract())
    def test_duplicate(self):
        root=f.DATA*512;self.image[root+32:root+64]=self.image[root:root+32];self.assertIsNone(self.extract())
    def test_lfn_rejected(self):
        root=f.DATA*512;self.image[root+32:root+64]=self.image[root:root+32];self.image[root+11]=0x0f;self.assertIsNone(self.extract())
    def test_geometry(self):f.p32(self.image,32,f.TOTAL+1);self.assertIsNone(self.extract())
    def test_wrong_name(self):self.assertIsNone(self.extract(name=b'NOFILE  BIN'))
    def test_payload_digest(self):
        self.image[(f.DATA+1)*512]^=1;result=self.extract();self.assertIsNotNone(result);self.assertNotEqual(hashlib.sha256(result).hexdigest(),f.DIGEST)
    def test_unchanged(self):
        before=hashlib.sha256(self.image).digest();self.assertEqual(self.extract(),f.PAYLOAD);self.assertEqual(hashlib.sha256(self.image).digest(),before)
    def test_read_error(self):
        class Broken(f.Medium):
            def out(self,ctx,ptr,n):
                b=C.string_at(ptr,n)
                if n==31 and b[15]==0x28 and int.from_bytes(b[17:21],'big')==f.DATA+5:return -1
                return super().out(ctx,ptr,n)
        self.assertIsNone(self.extract(Broken(self.image,LIB)))

if __name__=='__main__':
    LIB=C.CDLL(str(Path(sys.argv.pop(1)).resolve()))
    LIB.msc_probe.argtypes=[C.POINTER(f.MSC),C.POINTER(f.Xport),C.c_uint8]
    LIB.msc_read.argtypes=[C.POINTER(f.MSC),C.c_uint32,C.c_uint16,C.c_void_p]
    LIB.fm1_extract_root.argtypes=[C.POINTER(f.MSC),C.c_int,C.c_char_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_uint32)]
    unittest.main()

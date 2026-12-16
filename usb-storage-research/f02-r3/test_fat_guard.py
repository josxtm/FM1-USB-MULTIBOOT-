"""Exercise C geometry gate over the same compiled MSC and synthetic BOT as F02-R2."""
import ctypes as C
import hashlib
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'f02-r2'))
import fat32_msc_test as f

class Geometry(C.Structure):
    _fields_=[(k,C.c_uint32) for k in ('base','total','fat_start','fat_size','data_start','clusters','root_cluster','media_blocks','spc','fat_type','fats')]

class Tests(unittest.TestCase):
    def setUp(self):
        self.image,_=f.fixture(); self.medium=f.Medium(self.image,LIB)
    def probe(self,slot=-1,medium=None):
        m=medium or self.medium; g=Geometry(); rc=LIB.fm1_fat_probe(C.byref(m.m),slot,C.byref(g)); return rc,g
    def reject(self,offset,value,expected=None,size=4):
        (f.p16 if size==2 else f.p32)(self.image,offset,value)
        rc,g=self.probe(); self.assertNotEqual(rc,0); self.assertEqual(bytes(g),bytes(Geometry()))
        if expected is not None:self.assertEqual(rc,expected)
    def test_superfloppy(self):
        rc,g=self.probe(); self.assertEqual(rc,0); self.assertEqual((g.base,g.total,g.clusters,g.fat_type),(0,f.TOTAL,f.CLUSTERS,32))
    def test_mbr(self):
        b,start=f.fixture(True); rc,g=self.probe(0,f.Medium(b,LIB)); self.assertEqual(rc,0); self.assertEqual(g.base,start)
    def test_partition_oversize(self):
        b,_=f.fixture(True); f.p32(b,458,f.TOTAL+1); self.assertEqual(self.probe(0,f.Medium(b,LIB))[0],-3)
    def test_partition_undersize(self):
        b,_=f.fixture(True); f.p32(b,458,f.TOTAL-1); self.assertEqual(self.probe(0,f.Medium(b,LIB))[0],-3)
    def test_gpt_rejected(self):
        b,_=f.fixture(True); b[450]=0xee; self.assertEqual(self.probe(0,f.Medium(b,LIB))[0],-4)
    def test_hybrid_rejected(self):
        b,_=f.fixture(True); b[466]=0xee; self.assertEqual(self.probe(0,f.Medium(b,LIB))[0],-4)
    def test_volume_oversize(self):self.reject(32,f.TOTAL+1,-3)
    def test_fat_arithmetic_overflow(self):self.reject(36,0x80000001,-3)
    def test_fat_capacity(self):self.reject(36,1,-3)
    def test_reserved_zero(self):self.reject(14,0,-2,2)
    def test_invalid_root(self):self.reject(44,0xffffffff,-2)
    def test_hidden_mismatch(self):self.reject(28,1,-3)
    def test_active_fat_only(self):self.reject(40,0x80,-2,2)
    def test_bad_signature(self):
        self.image[510]=0; self.assertEqual(self.probe()[0],-2)
    def test_spc_zero(self):
        self.image[13]=0; self.assertEqual(self.probe()[0],-2)
    def test_fat16(self):
        b=bytearray(4200*512); b[:3]=b'\xebX\x90'; b[510:512]=b'\x55\xaa'; f.p16(b,11,512); b[13]=1; f.p16(b,14,1); b[16]=2; f.p16(b,17,512); f.p16(b,19,4200); f.p16(b,22,17)
        rc,g=self.probe(-1,f.Medium(b,LIB)); self.assertEqual(rc,0); self.assertEqual((g.fat_type,g.clusters),(16,4133))
    def test_read(self):
        rc,g=self.probe(); self.assertEqual(rc,0); out=C.create_string_buffer(512); m=self.medium
        self.assertEqual(LIB.fm1_fat_read(C.byref(m.m),C.byref(g),f.DATA+1,1,out,512),0); self.assertEqual(out.raw,f.PAYLOAD[:512])
    def test_read_bounds(self):
        rc,g=self.probe(); self.assertEqual(rc,0); out=C.create_string_buffer(512); m=self.medium; before=m.transfers
        for lba,count,cap in [(g.total,1,512),(0xffffffff,1,512),(g.total-1,2,512),(0,1,511)]:
            self.assertEqual(LIB.fm1_fat_read(C.byref(m.m),C.byref(g),lba,count,out,cap),-3)
        self.assertEqual(m.transfers,before)
    def test_media_capacity_changed(self):
        rc,g=self.probe(); self.assertEqual(rc,0); self.medium.m.blocks-=1; out=C.create_string_buffer(512)
        self.assertEqual(LIB.fm1_fat_read(C.byref(self.medium.m),C.byref(g),0,1,out,512),-2)
    def test_unchanged(self):
        before=hashlib.sha256(self.image).digest(); self.assertEqual(self.probe()[0],0); self.assertEqual(hashlib.sha256(self.image).digest(),before)

if __name__=='__main__':
    LIB=C.CDLL(str(Path(sys.argv.pop(1)).resolve()))
    LIB.msc_probe.argtypes=[C.POINTER(f.MSC),C.POINTER(f.Xport),C.c_uint8]
    LIB.msc_read.argtypes=[C.POINTER(f.MSC),C.c_uint32,C.c_uint16,C.c_void_p]
    LIB.fm1_fat_probe.argtypes=[C.POINTER(f.MSC),C.c_int,C.POINTER(Geometry)]
    LIB.fm1_fat_read.argtypes=[C.POINTER(f.MSC),C.POINTER(Geometry),C.c_uint32,C.c_uint32,C.c_void_p,C.c_size_t]
    unittest.main()

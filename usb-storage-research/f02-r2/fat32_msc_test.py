"""Synthetic FAT32 over the compiled candidate MSC. No OS disk or USB access."""
import ctypes as C
import hashlib
import struct as S
import sys
import unittest
from pathlib import Path

SECTOR = 512
RESERVED, FATS, FAT_SIZE, CLUSTERS = 32, 2, 513, 65525
DATA = RESERVED + FATS * FAT_SIZE
TOTAL = DATA + CLUSTERS
EOC = 0x0FFFFFFF
PAYLOAD = bytes((i * 13 + 7) % 256 for i in range(700))
DIGEST = hashlib.sha256(PAYLOAD).hexdigest()
NAME = b'TEST    BIN'

def u16(b, i): return S.unpack_from('<H', b, i)[0]
def u32(b, i): return S.unpack_from('<I', b, i)[0]
def p16(b, i, v): S.pack_into('<H', b, i, v)
def p32(b, i, v): S.pack_into('<I', b, i, v)

def fixture(partition=False):
    start = 2048 if partition else 0
    b = bytearray((start + TOTAL) * SECTOR)
    boot = memoryview(b)[start*SECTOR:(start+1)*SECTOR]
    boot[:3] = b'\xebX\x90'; boot[3:11] = b'MSWIN4.1'
    p16(boot, 11, SECTOR); boot[13] = 1; p16(boot, 14, RESERVED)
    boot[16] = FATS; boot[21] = 0xf8
    p32(boot, 28, start); p32(boot, 32, TOTAL); p32(boot, 36, FAT_SIZE)
    p32(boot, 44, 2); p16(boot, 48, 1); p16(boot, 50, 6)
    boot[66] = 0x29; boot[71:82] = b'FM1 TEST   '; boot[82:90] = b'FAT32   '
    boot[510:512] = b'\x55\xaa'
    fs = memoryview(b)[(start+1)*SECTOR:(start+2)*SECTOR]
    p32(fs, 0, 0x41615252); p32(fs, 484, 0x61417272)
    p32(fs, 488, CLUSTERS-3); p32(fs, 492, 4); p32(fs, 508, 0xaa550000)
    b[(start+6)*SECTOR:(start+7)*SECTOR] = boot
    b[(start+7)*SECTOR:(start+8)*SECTOR] = fs
    for copy in range(FATS):
        fat = (start + RESERVED + copy*FAT_SIZE)*SECTOR
        for cluster, nxt in [(0, 0x0ffffff8), (1, EOC), (2, EOC), (3, 7), (7, EOC)]:
            p32(b, fat+cluster*4, nxt)
    root = (start+DATA)*SECTOR
    b[root:root+11] = NAME; b[root+11] = 0x20
    p16(b, root+26, 3); p32(b, root+28, len(PAYLOAD))
    b[root+SECTOR:root+2*SECTOR] = PAYLOAD[:SECTOR]
    b[root+5*SECTOR:root+5*SECTOR+len(PAYLOAD)-SECTOR] = PAYLOAD[SECTOR:]
    if partition:
        b[450] = 0x0c; p32(b, 454, start); p32(b, 458, TOTAL)
        b[510:512] = b'\x55\xaa'
    return b, start

OUT = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p, C.c_uint32)
IN = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p, C.c_uint32, C.POINTER(C.c_uint32))
RESET = C.CFUNCTYPE(None, C.c_void_p)
class Xport(C.Structure):
    _fields_ = [('ctx', C.c_void_p), ('out', OUT), ('inp', IN), ('clear', C.c_void_p), ('reset', RESET), ('lun', C.c_void_p)]
class MSC(C.Structure):
    _fields_ = [('x', C.POINTER(Xport)), ('tag', C.c_uint32), ('lun', C.c_uint8), *[(k, C.c_uint32) for k in ('block_size','blocks','ok','failed','recovered')]]

class Medium:
    def __init__(self, image, lib):
        self.image = image; self.lib = lib; self.queue = []; self.transfers = 0
        self.callbacks = OUT(self.out), IN(self.inp), RESET(self.reset)
        self.x = Xport(None, self.callbacks[0], self.callbacks[1], None, self.callbacks[2], None)
        self.m = MSC()
        if lib.msc_probe(C.byref(self.m), C.byref(self.x), 0) != 0 or self.m.block_size != SECTOR:
            raise ValueError('probe')
    def reset(self, _): self.queue.clear()
    def out(self, _, ptr, n):
        try:
            b = C.string_at(ptr, n)
            if n != 31 or b[:4] != b'USBC' or self.queue or b[13] != 0: return -1
            length = u32(b, 8); op = b[15]
            if op == 0 and length == 0: data = b''
            elif op == 0x25 and length == 8: data = S.pack('>II', len(self.image)//SECTOR-1, SECTOR)
            elif op == 0x28:
                lba = S.unpack_from('>I', b, 17)[0]; count = S.unpack_from('>H', b, 22)[0]
                if count != 1 or length != SECTOR or lba >= len(self.image)//SECTOR: return -1
                data = self.image[lba*SECTOR:(lba+1)*SECTOR]
            else: return -1
            if data: self.queue.append(bytes(data))
            self.queue.append(b'USBS'+b[4:8]+b'\0'*5); self.transfers += 1
            return 0
        except Exception: return -1
    def inp(self, _, ptr, n, got):
        if not self.queue or len(self.queue[0]) != n: return -1
        C.memmove(ptr, self.queue.pop(0), n); got[0] = n; return 0
    def read(self, lba):
        if not 0 <= lba < self.m.blocks: raise ValueError('LBA bounds')
        b = C.create_string_buffer(SECTOR)
        if self.lib.msc_read(C.byref(self.m), lba, 1, b) != 0: raise ValueError('MSC read')
        return b.raw

class FAT32:
    """Strict limited reader for mirrored FAT32, root 8.3 files, 512-byte sectors."""
    def __init__(self, medium, partition=False):
        self.m = medium; self.start = 0; limit = medium.m.blocks
        b = medium.read(0)
        if partition:
            if b[510:] != b'\x55\xaa' or b[450] not in (0x0b, 0x0c): raise ValueError('MBR')
            self.start, limit = u32(b,454), u32(b,458)
            if not self.start or not limit or self.start+limit > medium.m.blocks: raise ValueError('partition bounds')
            b = medium.read(self.start)
        if b[510:] != b'\x55\xaa' or u16(b,11) != SECTOR or b[13] != 1 or u16(b,17) or u16(b,19) or u16(b,22): raise ValueError('BPB')
        self.res, self.fats, self.fatsz, total = u16(b,14), b[16], u32(b,36), u32(b,32)
        self.data = self.res + self.fats*self.fatsz; self.count = total-self.data
        if self.res < 1 or self.fats != 2 or not self.fatsz or total > limit or not 65525 <= self.count <= 0x0fffffed or self.fatsz*128 < self.count+2 or u16(b,40) or u16(b,42): raise ValueError('geometry')
        self.root = u32(b,44); self.check(self.root)
    def check(self, c):
        if not 2 <= c < self.count+2: raise ValueError('cluster bounds')
    def nxt(self, c):
        self.check(c); off = c*4; vals = []
        for copy in range(self.fats):
            b = self.m.read(self.start+self.res+copy*self.fatsz+off//SECTOR)
            vals.append(u32(b,off%SECTOR)&0x0fffffff)
        if vals[0] != vals[1]: raise ValueError('FAT mirror')
        return vals[0]
    def cluster(self,c):
        self.check(c); return self.m.read(self.start+self.data+c-2)
    def extract(self,name,expected):
        if len(name)!=11: raise ValueError('8.3 name')
        root=self.cluster(self.root)
        if self.nxt(self.root)<0x0ffffff8: raise ValueError('root chain unsupported')
        entries=[]
        for i in range(0,SECTOR,32):
            e=root[i:i+32]
            if e[0]==0: break
            if e[0]!=0xe5 and e[11]&0x18==0 and e[:11]==name: entries.append(e)
        if len(entries)!=1: raise ValueError('file missing/ambiguous')
        e=entries[0]; c=(u16(e,20)<<16)|u16(e,26); size=u32(e,28)
        if not 0<size<=1024*1024: raise ValueError('size')
        seen=set(); result=bytearray()
        for _ in range((size+SECTOR-1)//SECTOR):
            if c in seen: raise ValueError('cycle')
            seen.add(c); result.extend(self.cluster(c)); c=self.nxt(c)
        if c<0x0ffffff8: raise ValueError('chain length')
        data=bytes(result[:size])
        if hashlib.sha256(data).hexdigest()!=expected: raise ValueError('SHA256 mismatch')
        return data

class Tests(unittest.TestCase):
    def setUp(self): self.image,self.start=fixture(); self.m=Medium(self.image,LIB)
    def extract(self): return FAT32(self.m).extract(NAME,DIGEST)
    def fat(self,c,v,mirror=True):
        for copy in range(2 if mirror else 1): p32(self.image,(RESERVED+copy*FAT_SIZE)*SECTOR+c*4,v)
    def test_fragmented(self): self.assertEqual(self.extract(),PAYLOAD); self.assertGreater(self.m.transfers,5)
    def test_mbr(self):
        b,_=fixture(True); self.assertEqual(FAT32(Medium(b,LIB),True).extract(NAME,DIGEST),PAYLOAD)
    def test_mbr_bounds(self):
        b,_=fixture(True); p32(b,458,TOTAL+1)
        with self.assertRaisesRegex(ValueError,'partition bounds'): FAT32(Medium(b,LIB),True)
    def test_corruption(self):
        self.image[(DATA+1)*SECTOR]^=1
        with self.assertRaisesRegex(ValueError,'SHA256'): self.extract()
    def test_mirror(self):
        self.fat(3,8,False)
        with self.assertRaisesRegex(ValueError,'mirror'): self.extract()
    def test_cycle(self):
        self.fat(3,3)
        with self.assertRaisesRegex(ValueError,'cycle'): self.extract()
    def test_early_eoc(self):
        self.fat(3,EOC)
        with self.assertRaisesRegex(ValueError,'cluster bounds'): self.extract()
    def test_long_chain(self):
        self.fat(7,8)
        with self.assertRaisesRegex(ValueError,'chain length'): self.extract()
    def test_bpb(self):
        p16(self.image,11,4096)
        with self.assertRaisesRegex(ValueError,'BPB'): self.extract()
    def test_geometry(self):
        p32(self.image,32,TOTAL+1)
        with self.assertRaisesRegex(ValueError,'geometry'): self.extract()
    def test_digest(self):
        with self.assertRaisesRegex(ValueError,'SHA256'): FAT32(self.m).extract(NAME,'0'*64)
    def test_unchanged(self):
        before=hashlib.sha256(self.image).digest(); self.extract()
        self.assertEqual(hashlib.sha256(self.image).digest(),before)

if __name__=='__main__':
    LIB=C.CDLL(str(Path(sys.argv.pop(1)).resolve()))
    LIB.msc_probe.argtypes=[C.POINTER(MSC),C.POINTER(Xport),C.c_uint8]
    LIB.msc_read.argtypes=[C.POINTER(MSC),C.c_uint32,C.c_uint16,C.c_void_p]
    unittest.main()

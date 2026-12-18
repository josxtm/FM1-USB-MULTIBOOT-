import unittest,struct
from write_adapter import Writer,Rejected
class JournalDouble:
    def __init__(self): self.base=bytes(4096); self.token=object(); self.image=bytearray(self.base); self.calls=0
    def check(self,t):
        if t is not self.token: raise ValueError()
    def commit(self,t,changes,**kw):
        self.check(t); self.calls+=1
        if kw.get('fail'): raise OSError('injected')
        for lba,b in changes: self.image[lba*512:lba*512+len(b)]=b

def cdb(lba=1,count=1): return struct.pack('>BBIBHB',42,0,lba,0,count,0)
class Tests(unittest.TestCase):
    def setUp(self): self.j=JournalDouble(); self.w=Writer(self.j,enabled=True); self.g=self.w.attach()
    def start(self): self.w.begin(self.g,cdb(),512)
    def test_write(self):
        self.start(); self.w.feed(self.g,b'a'*64); self.w.feed(self.g,b'a'*448); self.assertEqual(self.w.finish(self.g),512); self.assertEqual(self.j.image[512:1024],b'a'*512); self.assertEqual(self.j.base,bytes(4096))
    def test_readonly(self):
        w=Writer(self.j); g=w.attach()
        with self.assertRaises(Rejected): w.begin(g,cdb(),512)
    def test_range(self):
        for l,n in [(8,1),(7,2),(0,0),(0,17)]:
            with self.assertRaises(Rejected): self.w.begin(self.g,cdb(l,n),n*512)
    def test_length(self):
        with self.assertRaises(Rejected): self.w.begin(self.g,cdb(),511)
    def test_short(self):
        self.start(); self.w.feed(self.g,b'a')
        with self.assertRaises(Rejected): self.w.finish(self.g)
        self.assertEqual(self.j.calls,0)
    def test_overflow(self):
        self.start()
        with self.assertRaises(Rejected): self.w.feed(self.g,b'a'*513)
        self.assertEqual(self.j.calls,0)
    def test_detach(self):
        self.start(); self.w.feed(self.g,b'a'*512); self.w.detach(); self.w.attach()
        with self.assertRaises(Rejected): self.w.finish(self.g)
        self.assertEqual(self.j.calls,0)
    def test_failure(self):
        self.start(); self.w.feed(self.g,b'a'*512)
        with self.assertRaises(OSError): self.w.finish(self.g,fail=True)
        self.assertFalse(self.w.attached)
    def test_busy(self):
        self.start()
        with self.assertRaises(Rejected): self.start()
    def test_bad_opcode(self):
        with self.assertRaises(Rejected): self.w.begin(self.g,bytes(10),512)
if __name__=='__main__': unittest.main()

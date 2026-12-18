import unittest,tempfile,struct,io,wave
from pathlib import Path
from group_journal import Journal,Invalid
from staging import Transaction
from test_fat_bot import fixture,read,wav,B,R,F,D
from bot_write import CBW,CSW
from test_adapter import cdb

def validate(image):
    if image[D*B:D*B+11]!=b'TONE    WAV': raise Invalid('name')
    with wave.open(io.BytesIO(read(image))) as w:
        if w.getparams()[:4]!=(1,2,8000,600): raise Invalid('WAV')

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=Path(t.name)/'j'; self.base=fixture(); self.j=Journal(self.p,self.base,True); self.tx=Transaction(self.j,validate)
    def send(self,lba,data):
        b=self.tx.bot; g=b.g; b.cbw(g,CBW.pack(b'USBC',77,len(data),0,0,10,cdb(lba,len(data)//B).ljust(16,b'\0')))
        for i in range(0,len(data),64): b.out(g,data[i:i+64])
        self.assertEqual(CSW.unpack(b.csw(g)),(b'USBS',77,0,0))
    def reopen(self): return Journal(self.p,self.base)
    def relocate(self):
        fat=bytearray(self.base[R*B:(R+1)*B]); struct.pack_into('<IIIIII',fat,12,0,0,0,7,8,0xfffffff)
        root=bytearray(self.base[D*B:(D+1)*B]); struct.pack_into('<H',root,26,6)
        self.send(D+4,wav(-456).ljust(3*B,b'\0')); self.send(R,bytes(fat)); self.send(R+F,bytes(fat)); self.send(D,bytes(root))
        fs=bytearray(self.base[B:2*B]); struct.pack_into("<I",fs,492,3); self.send(1,bytes(fs)); self.send(7,bytes(fs))
    def test_relocate(self):
        self.relocate(); self.assertEqual(self.j.image,self.base); self.tx.publish(); self.assertEqual(read(self.reopen().image),wav(-456))
    def test_divergence(self):
        fat=bytearray(self.base[R*B:(R+1)*B]); fat[12]=9; self.send(R,bytes(fat))
        with self.assertRaises(ValueError): self.tx.publish()
        self.assertEqual(self.reopen().image,self.base)
    def test_abort(self):
        self.relocate(); self.tx.abort(); self.assertEqual(self.reopen().image,self.base)
    def test_cut(self):
        self.relocate()
        with self.assertRaises(Invalid): self.tx.publish(cut=700)
        self.assertEqual(self.reopen().image,self.base)
    def test_empty(self):
        with self.assertRaises(Invalid): self.tx.publish()
    def test_stale(self):
        self.relocate(); self.j.commit(self.j.token,[(0,self.base[:B])])
        with self.assertRaises(Invalid): self.tx.publish()

import io, wave, struct, tempfile, unittest, hashlib
from pathlib import Path
from group_journal import Journal
from bot_write import Bot, CBW, CSW
from test_adapter import cdb

# Independent synthetic FAT32 fixture, 65525 clusters, 512 bytes/cluster.
B=512; R=32; F=513; D=R+2*F; N=65525

def wav(value):
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setparams((1,2,8000,0,'NONE','not compressed')); w.writeframes(struct.pack('<h',value)*600)
    return out.getvalue()

def fixture():
    b=bytearray((D+N)*B)
    def p(off,fmt,*v): struct.pack_into('<'+fmt,b,off,*v)
    b[:3]=b'\xebX\x90'; b[3:11]=b'MSWIN4.1'; p(11,'H',B); b[13]=1; p(14,'H',R); b[16]=2; b[21]=248; p(32,'I',D+N); p(36,'I',F); p(44,'I',2); p(48,'HH',1,6); b[510:512]=b'\x55\xaa'; b[6*B:7*B]=b[:B]
    for f in (R,R+F):
        for c,v in enumerate((0xffffff8,0xfffffff,0xfffffff,4,5,0xfffffff)): p(f*B+4*c,'I',v)
    for f in (1,7):
        p(f*B,'I',0x41615252); p(f*B+484,'III',0x61417272,N-4,6); p(f*B+508,'I',0xaa550000)
    a=wav(123); off=D*B; b[off:off+11]=b'TONE    WAV'; b[off+11]=32; p(off+26,'H',3); p(off+28,'I',len(a)); b[off+B:off+4*B]=a.ljust(3*B,b'\0'); return bytes(b)

def read(image):
    u=lambda o:struct.unpack_from('<I',image,o)[0]
    if not (image[R*B:(R+F)*B]==image[(R+F)*B:D*B]): raise ValueError("FAT invariant")
    if not (image[B:2*B]==image[7*B:8*B]): raise ValueError("FAT invariant")
    if not (u(B+488)==N-4): raise ValueError("FAT invariant")
    off=D*B; assert image[off:off+11]==b'TONE    WAV'
    c=struct.unpack_from('<H',image,off+26)[0]; n=u(off+28); seen=set(); out=bytearray()
    while c<0xffffff8:
        if not (3<=c<N+2 and c not in seen): raise ValueError("chain")
        seen.add(c); out.extend(image[(D+c-2)*B:(D+c-1)*B]); c=u(R*B+4*c)&0xfffffff
    if not (len(seen)==(n+B-1)//B): raise ValueError("FAT invariant")
    return bytes(out[:n])

class FATBot(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=Path(t.name)/'j'; self.base=fixture(); self.j=Journal(self.p,self.base,True); self.bot=Bot(self.j,True)
    def send(self,lba,data,**kw):
        g=self.bot.g; self.bot.cbw(g,CBW.pack(b'USBC',77,len(data),0,0,10,cdb(lba,len(data)//B).ljust(16,b'\0')))
        for i in range(0,len(data),64): self.bot.out(g,data[i:i+64])
        return self.bot.csw(g,**kw)
    def reopen(self): return Journal(self.p,self.base)
    def test_wav_replace(self):
        new=wav(-456); self.assertEqual(CSW.unpack(self.send(D+1,new.ljust(3*B,b'\0'))),(b'USBS',77,0,0)); r=self.reopen(); self.assertEqual(read(r.image),new); self.assertEqual(read(r.base),wav(123)); self.assertEqual(r.image[:(D+1)*B],self.base[:(D+1)*B]);
        with wave.open(io.BytesIO(read(r.image))) as w: self.assertEqual(w.readframes(600),struct.pack('<h',-456)*600)
    def test_partial(self):
        from group_journal import Invalid
        with self.assertRaises(Invalid): self.send(D+1,wav(-456).ljust(3*B,b'\0'),cut=700)
        self.assertEqual(read(self.reopen().image),wav(123))
    def test_multicommand_not_atomic(self):
        # One FAT copy committed independently: recovery cannot repair mirror divergence.
        changed=bytearray(self.base[R*B:(R+1)*B]); struct.pack_into('<I',changed,12,0xfffffff)
        self.send(R,bytes(changed)); r=self.reopen(); self.assertNotEqual(r.image[R*B:(R+1)*B],r.image[(R+F)*B:(R+F+1)*B])
    def test_readonly(self):
        self.bot=Bot(self.j); g=self.bot.g; self.bot.cbw(g,CBW.pack(b'USBC',77,B,0,0,10,cdb(D+1,1).ljust(16,b'\0'))); self.assertEqual(CSW.unpack(self.bot.csw(g)),(b'USBS',77,B,1)); self.assertEqual(read(self.reopen().image),wav(123))
if __name__=='__main__': unittest.main()

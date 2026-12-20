import unittest,tempfile,struct,io,wave
from test_integrated import send
from test_read import fixture,call,B
from guarded import Store,PROFILE,sha,plan

def allocate(image,start,chain,payload,oldchain):
    out=bytearray(image); root=(start+1058)*B
    for f in (start+32,start+545):
        for c in oldchain: struct.pack_into('<I',out,f*B+4*c,0)
        for i,c in enumerate(chain): struct.pack_into('<I',out,f*B+4*c,chain[i+1] if i+1<len(chain) else 0xfffffff)
    struct.pack_into('<H',out,root+26,chain[0]);struct.pack_into('<I',out,root+28,len(payload))
    for i,c in enumerate(chain):
        off=root+(c-2)*B;out[off:off+B]=payload[i*B:(i+1)*B].ljust(B,b'\0')
    changes={i:bytes(out[i*B:(i+1)*B]) for i in [start+32,start+545,start+1058]+[start+1058+c-2 for c in chain] if out[i*B:(i+1)*B]!=image[i*B:(i+1)*B]}
    return bytes(out),changes

def wav(frames):
    b=io.BytesIO()
    with wave.open(b,'wb') as w: w.setparams((1,2,44100,0,'NONE',''));w.writeframes(b'\x11\x22'*frames)
    return b.getvalue()
class Reallocation(unittest.TestCase):
    def run_case(self,start):
        base,old=fixture(start);base=bytes(base);digest=sha(base)
        chain=[3,7];receipts=[]
        with tempfile.TemporaryDirectory() as d:
            with Store(d,base,profile=PROFILE,create=True): pass
            for i,(newchain,payload) in enumerate([([4],wav(100)),([5,9,12],wav(650))],1):
                tx=str(i)*64
                with Store(d,base,profile=PROFILE) as s:
                    expected,changes=allocate(s.image,start,newchain,payload,chain)
                    view,_,ph=plan(s.image,changes);self.assertEqual(view,expected)
                    t=s.begin(tx,sha(expected),ph);send(t,changes);receipts.append(t.publish())
                with Store(d,base,profile=PROFILE) as s:
                    self.assertEqual(call(bytearray(s.image),start),(0,len(payload),payload))
                    self.assertEqual(s.image,expected);self.assertEqual(sha(s.base),digest)
                    for j,r in enumerate(receipts,1):self.assertEqual(s.receipt(str(j)*64),r)
                    for f in (start+32,start+545):
                        for c in chain:self.assertEqual(struct.unpack_from('<I',s.image,f*B+4*c)[0],0)
                chain=newchain
    def test_superfloppy(self):self.run_case(0)
    def test_mbr(self):self.run_case(2048)

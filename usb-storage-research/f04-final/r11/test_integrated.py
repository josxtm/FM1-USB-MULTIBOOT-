import errno, hashlib, io, os, tempfile, unittest, wave
from pathlib import Path
from unittest.mock import patch
from guarded import Store, PROFILE, plan, sha, Invalid
from bot_write import CBW
from test_read import fixture, call, B

def prepare(start=0):
    base,old=fixture(start)
    stream=io.BytesIO()
    with wave.open(stream,'wb') as w:
        w.setparams((1,2,44100,0,'NONE','')); w.writeframes(b'\x11\x22'*384)
    new=stream.getvalue()
    changes={start+1059:new[:B],start+1063:new[B:].ljust(B,b'\0')}
    return bytes(base),old,new,changes

def send(t,changes):
    for lba,data in changes.items():
        cdb=b'\x2a\0'+lba.to_bytes(4,'big')+b'\0\0\x01\0'
        t.transfer('cbw',CBW.pack(b'USBC',1,B,0,0,10,cdb.ljust(16,b'\0')))
        for i in range(0,B,64): t.transfer('out',data[i:i+64])
        if t.transfer('csw')[-1]!=0: raise RuntimeError('CSW')

class Integration(unittest.TestCase):
    def run_case(self,start,fail=False):
        base,old,new,changes=prepare(start); original=sha(base)
        view,_,ph=plan(base,changes); tx='a'*64
        with tempfile.TemporaryDirectory() as d:
            with Store(d,base,profile=PROFILE,create=True) as s:
                t=s.begin(tx,sha(view),ph); send(t,changes)
                self.assertEqual(call(bytearray(s.image),start),(0,len(old),old))
                if fail:
                    real=Path.open
                    def opening(p,*a,**kw):
                        if p.name=='pending': return open('/dev/full','wb')
                        return real(p,*a,**kw)
                    with patch.object(Path,'open',opening):
                        with self.assertRaises(OSError) as e: t.publish()
                    self.assertEqual(e.exception.errno,errno.ENOSPC)
                else: self.assertEqual(t.publish()['view'],sha(view))
            with Store(d,base,profile=PROFILE) as s:
                if fail:
                    self.assertIsNone(s.receipt(tx)); self.assertEqual(s.image,base)
                    t=s.begin(tx,sha(view),ph);send(t,changes);t.publish()
                self.assertEqual(call(bytearray(s.image),start),(0,len(new),new))
                self.assertEqual(s.receipt(tx)['view'],sha(view))
                self.assertEqual(sha(s.base),original)
    def test_superfloppy(self): self.run_case(0)
    def test_mbr(self): self.run_case(2048)
    def test_enospc_exact_store(self): self.run_case(0,True)
if __name__=='__main__': unittest.main()

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from guarded import Store, Invalid, PROFILE, B, sha, plan
from bot_write import CBW

BASE=bytes(8*B)
CH={1:b'X'*B,4:b'Y'*B}
VIEW,_,PH=plan(BASE,CH)
TX='1'*64

def begin(s,tx=TX,view=sha(VIEW),ph=PH): return s.begin(tx,view,ph)
def send(t,lba,data):
    cdb=b'\x2a\0'+lba.to_bytes(4,'big')+b'\0'+(len(data)//B).to_bytes(2,'big')+b'\0'
    t.transfer('cbw',CBW.pack(b'USBC',1,len(data),0,0,10,cdb.ljust(16,b'\0')))
    for i in range(0,len(data),64): t.transfer('out',data[i:i+64])
    return t.transfer('csw')
def fill(t):
    for lba,data in CH.items():
        if send(t,lba,data)[-1]!=0: raise RuntimeError('CSW')

def child(path,mode):
    if mode=='lock':
        try: Store(path,BASE,profile=PROFILE)
        except BlockingIOError: os._exit(73)
        os._exit(74)
    with Store(path,BASE,profile=PROFILE) as s:
        if mode=='die': os._exit(73)
        t=begin(s); fill(t)
        if mode=='before':
            with patch('guarded.os.replace',side_effect=lambda *a:os._exit(73)): t.publish()
        if mode=='after':
            replace=os.replace
            def crash(*a): replace(*a); os._exit(73)
            with patch('guarded.os.replace',side_effect=crash): t.publish()
    os._exit(74)

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        with self.open(create=True): pass
    def open(self,**kw): return Store(self.path,BASE,profile=PROFILE,**kw)
    def child(self,mode):
        r=subprocess.run([sys.executable,__file__,'child',str(self.path),mode],timeout=10)
        self.assertEqual(r.returncode,73)
    def test_explicit_profile(self):
        with self.assertRaises(Invalid): Store(self.path,BASE)
    def test_commit_and_receipt(self):
        with self.open() as s:
            t=begin(s); fill(t); self.assertEqual(s.image,BASE); self.assertIsNone(s.receipt(TX))
            receipt=t.publish(); self.assertEqual(s.image,VIEW); self.assertEqual(s.base,BASE)
        with self.open() as s:
            self.assertEqual(s.image,VIEW); self.assertEqual(s.receipt(TX),receipt)
            with self.assertRaises(Invalid): begin(s)
    def test_wrong_approval(self):
        for v,p in [('0'*64,PH),(sha(VIEW),'0'*64)]:
            with self.open() as s:
                t=begin(s,view=v,ph=p); fill(t)
                with self.assertRaises(Invalid): t.publish()
                self.assertEqual(s.image,BASE); self.assertIsNone(s.receipt(TX))
    def test_incomplete(self):
        with self.open() as s:
            t=begin(s); send(t,1,CH[1])
            with self.assertRaises(Invalid): t.publish()
            self.assertEqual(s.image,BASE)
    def test_exclusive(self):
        with self.open(): self.child('lock')
        self.child('die')
        with self.open() as s: self.assertEqual(s.image,BASE)
    def test_before_replace(self):
        self.child('before')
        with self.open() as s:
            self.assertEqual(s.image,BASE); self.assertIsNone(s.receipt(TX)); self.assertFalse((self.path/'pending').exists())
    def test_after_replace(self):
        self.child('after')
        with self.open() as s:
            self.assertEqual(s.image,VIEW); self.assertEqual(s.receipt(TX)['view'],sha(VIEW))
            with self.assertRaises(Invalid): begin(s)
    def test_budget(self):
        with self.open() as s:
            t=begin(s)
            with self.assertRaises(Invalid):
                for _ in range(100): send(t,1,CH[1])
            self.assertIsNone(s.active); self.assertEqual(s.image,BASE)
    def test_timeout(self):
        with self.open() as s:
            t=begin(s); t.deadline=0
            with self.assertRaises(Invalid): send(t,1,CH[1])
    def test_stale(self):
        with self.open() as s:
            t=begin(s); t.abort(); begin(s)
            with self.assertRaises(Invalid): t.publish()
    def test_corruption(self):
        p=self.path/'state'; b=bytearray(p.read_bytes()); b[0]^=1; p.write_bytes(b)
        with self.assertRaises(Invalid): self.open()
    def test_wrong_base(self):
        with self.assertRaises(Invalid): Store(self.path,b'Q'*len(BASE),profile=PROFILE)
    def test_replace_failure(self):
        with self.open() as s:
            t=begin(s); fill(t)
            with patch('guarded.os.replace',side_effect=OSError('injected')):
                with self.assertRaises(OSError): t.publish()
            self.assertIsNone(s.fd)
        with self.open() as s: self.assertEqual(s.image,BASE)
    def test_history(self):
        with self.open() as s:
            t=begin(s); fill(t); first=t.publish()
            ch={1:b'Z'*B}; v,_,ph=plan(VIEW,ch)
            t=begin(s,'2'*64,sha(v),ph); send(t,1,ch[1]); second=t.publish()
        with self.open() as s:
            self.assertEqual(s.image,v); self.assertEqual(s.receipt(TX),first); self.assertEqual(s.receipt('2'*64),second)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child': child(sys.argv[2],sys.argv[3])
    else: unittest.main()

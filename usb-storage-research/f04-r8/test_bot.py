import unittest,tempfile
from pathlib import Path
from group_journal import Journal,Invalid
from write_adapter import Rejected
from bot_write import Bot,CBW,CSW
from test_adapter import cdb
class Tests(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=Path(t.name)/'j'; self.base=bytes(4096); self.j=Journal(self.p,self.base,create=True); self.b=Bot(self.j,True); self.g=self.b.g
 def cmd(self,n=1024,flags=0,tag=42): return CBW.pack(b'USBC',tag,n,flags,0,10,cdb(2,2).ljust(16,b'\0'))
 def send(self):
  self.b.cbw(self.g,self.cmd())
  for _ in range(16): self.b.out(self.g,b'X'*64)
 def unchanged(self): self.assertEqual(bytes(Journal(self.p,self.base).image),self.base)
 def test_success(self):
  self.send(); self.unchanged(); self.assertEqual(CSW.unpack(self.b.csw(self.g)),(b'USBS',42,0,0)); self.assertEqual(bytes(Journal(self.p,self.base).image)[1024:2048],b'X'*1024)
 def test_bad_cbw(self):
  for raw in (b'',self.cmd(flags=128),b'BAD!'+self.cmd()[4:]):
   with self.assertRaises(Rejected): self.b.cbw(self.g,raw)
   self.g=self.b.reset(); self.unchanged()
 def test_readonly(self):
  self.b=Bot(self.j); self.g=self.b.g; self.b.cbw(self.g,self.cmd()); self.assertEqual(CSW.unpack(self.b.csw(self.g)),(b'USBS',42,1024,1)); self.unchanged()
 def test_length(self):
  self.b.cbw(self.g,self.cmd(n=512)); self.assertEqual(CSW.unpack(self.b.csw(self.g)),(b'USBS',42,512,1)); self.unchanged()
 def test_short(self):
  self.b.cbw(self.g,self.cmd()); self.b.out(self.g,b'X'*64)
  with self.assertRaises(Rejected): self.b.csw(self.g)
  self.unchanged()
 def test_reset(self):
  self.send(); old=self.g; self.g=self.b.reset()
  with self.assertRaises(Rejected): self.b.csw(old)
  self.unchanged(); self.send(); self.b.csw(self.g)
 def test_overrun(self):
  self.send()
  with self.assertRaises(Rejected): self.b.out(self.g,b'X')
  self.unchanged()
 def test_partial_journal(self):
  self.send()
  with self.assertRaises(Invalid): self.b.csw(self.g,cut=100)
  self.unchanged()
 def test_busy(self):
  self.b.cbw(self.g,self.cmd())
  with self.assertRaises(Rejected): self.b.cbw(self.g,self.cmd())
  self.unchanged()
if __name__=='__main__': unittest.main()

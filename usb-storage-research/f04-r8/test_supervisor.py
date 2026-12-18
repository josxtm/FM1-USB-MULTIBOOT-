import tempfile,unittest
from pathlib import Path
from group_journal import Journal,Invalid
from supervisor import Supervisor
from bot_write import CBW
from test_adapter import cdb
from write_adapter import Rejected

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.base=bytes(4096); self.j=Journal(Path(t.name)/'j',self.base,True)
        self.s=Supervisor(self.j,lambda image:None,enabled=True)
    def send(self,g):
        self.s.transfer(g,'cbw',CBW.pack(b'USBC',1,512,0,0,10,cdb(1,1).ljust(16,b'\0')))
        for _ in range(8): self.s.transfer(g,'out',b'A'*64)
        self.s.transfer(g,'csw')
    def test_default_disabled(self):
        with self.assertRaises(Invalid): Supervisor(self.j,lambda i:None).begin()
    def test_reset_discards(self):
        g=self.s.begin(); self.send(g); self.s.reset()
        with self.assertRaises(Invalid): self.s.publish(g)
        self.assertEqual(self.j.image,self.base)
    def test_detach_discards(self):
        g=self.s.begin(); self.send(g); self.s.detach(); h=self.s.begin()
        with self.assertRaises(Invalid): self.s.publish(g)
        self.send(h); self.s.publish(h); self.assertEqual(self.j.image[512:1024],b'A'*512)
    def test_bad_packet_discards(self):
        g=self.s.begin(); self.send(g)
        with self.assertRaises(Rejected): self.s.transfer(g,'cbw',b'bad')
        with self.assertRaises(Invalid): self.s.publish(g)
        self.assertEqual(self.j.image,self.base)
    def test_busy(self):
        self.s.begin()
        with self.assertRaises(Invalid): self.s.begin()
    def test_failed_csw_discards(self):
        g=self.s.begin(); self.send(g)
        self.s.transfer(g,'cbw',CBW.pack(b'USBC',2,512,0,0,10,cdb(99,1).ljust(16,b'\0')))
        self.assertEqual(self.s.transfer(g,'csw')[-1],1)
        with self.assertRaises(Invalid): self.s.publish(g)
        self.assertEqual(self.j.image,self.base)

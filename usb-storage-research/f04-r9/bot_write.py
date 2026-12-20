"""Restricted synthetic BOT WRITE(10) transport, not USB compliance model."""
import struct
from write_adapter import Writer, Rejected
CBW=struct.Struct('<4sIIBBB16s')
CSW=struct.Struct('<4sIIB')
class Bot:
    def __init__(self,journal,enabled=False):
        self.writer=Writer(journal,enabled=enabled); self.g=self.writer.attach(); self.state='idle'
    def reset(self):
        self.g=self.writer.attach(); self.state='idle'; return self.g
    def check(self,g):
        self.writer.check(g)
    def fail(self):
        self.writer.detach(); self.state='reset'; raise Rejected('reset required')
    def cbw(self,g,raw):
        self.check(g)
        if self.state!='idle' or type(raw) is not bytes or len(raw)!=31: self.fail()
        sig,tag,n,flags,lun,k,cdb=CBW.unpack(raw)
        if sig!=b'USBC' or flags!=0 or lun!=0 or k!=10 or any(cdb[k:]): self.fail()
        self.tag,self.n,self.received=tag,n,0
        try: self.writer.begin(g,cdb[:k],n)
        except Rejected:
            self.state='failed'; return
        self.state='data'
    def out(self,g,data):
        self.check(g)
        if self.state!='data' or type(data) is not bytes or not 1<=len(data)<=64: self.fail()
        try: self.writer.feed(g,data)
        except Rejected: self.fail()
        self.received+=len(data)
        if self.received==self.n: self.state='ready'
    def csw(self,g,**kwargs):
        self.check(g)
        if self.state=='failed':
            self.state='reset'; self.writer.detach(); return CSW.pack(b'USBS',self.tag,self.n,1)
        if self.state!='ready': self.fail()
        try: self.writer.finish(g,**kwargs)
        except Exception:
            self.state='reset'; self.writer.detach(); raise
        self.state='idle'; return CSW.pack(b'USBS',self.tag,0,0)

"""Synthetic SCSI command/data adapter; not a full BOT implementation."""
import struct

class Rejected(Exception): pass

class Writer:
    def __init__(self, journal, *, enabled=False):
        self.journal = journal
        self.enabled = enabled is True
        self.generation = 0
        self.pending = None
        self.attached = False
    def attach(self):
        self.detach()
        self.attached = True
        return self.generation
    def detach(self):
        self.generation += 1
        self.pending = None
        self.attached = False
    def check(self, generation):
        if not self.attached or generation != self.generation:
            raise Rejected('stale session')
    def begin(self, generation, cdb, length):
        self.check(generation)
        if self.pending is not None: raise Rejected('busy')
        if not self.enabled: raise Rejected('read only')
        if type(cdb) is not bytes or len(cdb)!=10 or cdb[0]!=0x2a or cdb[1] or cdb[6] or cdb[9]:
            raise Rejected('unsupported CDB')
        lba = struct.unpack_from('>I',cdb,2)[0]
        count = struct.unpack_from('>H',cdb,7)[0]
        if not 1<=count<=16 or lba+count>len(self.journal.base)//512 or type(length) is not int or length!=count*512:
            raise Rejected('range or length')
        self.journal.check(self.journal.token)
        self.pending = (lba,length,bytearray())
    def feed(self,generation,data):
        self.check(generation)
        if self.pending is None: raise Rejected('no command')
        lba,n,buf=self.pending
        if type(data) is not bytes or not data or len(buf)+len(data)>n:
            self.pending=None
            raise Rejected('invalid data phase')
        buf.extend(data)
    def finish(self,generation,**kwargs):
        self.check(generation)
        if self.pending is None: raise Rejected('no command')
        lba,n,buf=self.pending
        self.pending=None
        if len(buf)!=n: raise Rejected('short data phase')
        try:
            self.journal.commit(self.journal.token,[(lba,bytes(buf))],**kwargs)
        except Exception:
            self.detach()
            raise
        return n

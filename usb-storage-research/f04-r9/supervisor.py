"""Fail-closed supervisor boundary; no native emulator integration."""
from staging import Transaction
from group_journal import Invalid

class Supervisor:
    def __init__(self,journal,validate,*,enabled=False):
        self.journal=journal; self.validate=validate; self.enabled=enabled is True
        self.tx=None; self.generation=0
    def abort(self):
        if self.tx is not None: self.tx.abort()
        self.tx=None; self.generation+=1
    reset=abort
    detach=abort
    def begin(self):
        if not self.enabled or self.tx is not None: raise Invalid('disabled or busy')
        self.tx=Transaction(self.journal,self.validate); self.generation+=1
        return self.generation
    def check(self,g):
        if type(g) is not int or g!=self.generation or self.tx is None: raise Invalid('stale supervisor session')
    def transfer(self,g,op,data=None):
        self.check(g)
        b=self.tx.bot
        try:
            if op=='cbw': return b.cbw(b.g,data)
            if op=='out': return b.out(b.g,data)
            if op=='csw' and data is None:
                result=b.csw(b.g)
                if result[-1]!=0: self.abort()
                return result
            raise Invalid('unsupported operation')
        except Exception:
            self.abort(); raise
    def publish(self,g):
        self.check(g)
        try: self.tx.publish()
        finally: self.abort()

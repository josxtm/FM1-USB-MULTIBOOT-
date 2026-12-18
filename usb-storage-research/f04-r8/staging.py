"""Explicit supervisor transaction; BOT CSW acknowledges staging, not durability."""
from group_journal import Invalid, SECTOR
from bot_write import Bot

class Stage:
    def __init__(self,journal,validate):
        journal.check(journal.token)
        self.j=journal; self.base=journal.base; self.token=object(); self.seq=journal.seq
        self.validate=validate; self.pending={}; self.active=True
    def check(self,token):
        if not self.active or token is not self.token or self.seq!=self.j.seq: raise Invalid('stale transaction')
        self.j.check(self.j.token)
    def commit(self,token,changes,**kwargs):
        self.check(token)
        if kwargs: raise Invalid('staging is not durable')
        candidate=dict(self.pending)
        for lba,data in changes:
            if type(data) is not bytes or len(data)%SECTOR: raise Invalid('payload')
            self.j.bounds(lba,len(data)//SECTOR)
            for i in range(len(data)//SECTOR): candidate[lba+i]=data[i*SECTOR:(i+1)*SECTOR]
        if len(candidate)>32: raise Invalid('stage capacity')
        self.pending=candidate
    def abort(self):
        self.active=False; self.pending.clear()
    def publish(self,**kwargs):
        self.check(self.token)
        try:
            if not self.pending: raise Invalid('empty')
            image=bytearray(self.j.image)
            changes=sorted(self.pending.items())
            for lba,data in changes: image[lba*SECTOR:(lba+1)*SECTOR]=data
            self.validate(image)
            self.j.commit(self.j.token,changes,**kwargs)
        finally: self.abort()

class Transaction:
    def __init__(self,journal,validate):
        self.stage=Stage(journal,validate); self.bot=Bot(self.stage,True)
    def abort(self):
        self.bot.writer.detach(); self.stage.abort()
    def publish(self,**kwargs):
        try:
            if self.bot.state!='idle': raise Invalid('incomplete BOT')
            self.stage.publish(**kwargs)
        finally: self.abort()

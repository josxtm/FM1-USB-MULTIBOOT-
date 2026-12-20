"""R9 coordinator delta: synthetic RW profile with pinned plans and receipts."""
import fcntl
import hashlib
import json
import os
import re
import time
from pathlib import Path
from bot_write import Bot

PROFILE = 'synthetic-rw-pinned-v1'
B = 512
CAP = 1024 * 1024
MAX_TX = 64

class Invalid(Exception): pass

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':')).encode('ascii')
def hexid(x): return type(x) is str and re.fullmatch('[0-9a-f]{64}', x) is not None

def rows_for(image, changes):
    pairs = sorted(changes.items())
    if not 1 <= len(pairs) <= 32: raise Invalid('sector count')
    for lba, data in pairs:
        if type(lba) is not int or not 0 <= lba < len(image)//B or type(data) is not bytes or len(data)!=B:
            raise Invalid('sector')
    rows = [[lba, data.hex()] for lba,data in pairs]
    return rows, sha(canon(rows))

def plan(image, changes):
    rows, ph = rows_for(image, changes)
    out = bytearray(image)
    for lba, data in changes.items(): out[lba*B:(lba+1)*B] = data
    return bytes(out), rows, ph

class Store:
    def __init__(self, path, base, *, profile=None, create=False):
        if profile != PROFILE: raise Invalid('explicit RW profile required')
        if type(base) is not bytes or not base or len(base)%B or len(base)>64*CAP: raise Invalid('base')
        self.base, self.identity, self.image = base, sha(base), base
        self.path = Path(path); self.fd = None; self.active = None
        self.records = []; self.receipts = {}
        # Trusted, existing private directory, not renamed/replaced by other actors.
        try:
            self.fd = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if create:
                if any((self.path/n).exists() for n in ('state','pending')): raise Invalid('already initialized')
                self._save([])
            self._load()
            if (self.path/'pending').exists(): (self.path/'pending').unlink()
            os.fsync(self.fd)
        except BaseException:
            self.close(); raise
    def __enter__(self): return self
    def __exit__(self,*args): self.close()
    def check(self):
        if self.fd is None: raise Invalid('closed')
    def close(self):
        if self.active is not None: self.active.abort()
        if self.fd is not None: os.close(self.fd); self.fd=None
    def _save(self, records):
        body=canon({'base':self.identity,'profile':PROFILE,'records':records})
        raw=body+b'\n'+sha(body).encode('ascii')
        if len(raw)>CAP: raise Invalid('journal capacity')
        with (self.path/'pending').open('xb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
        os.replace(self.path/'pending',self.path/'state')
        os.fsync(self.fd)
    def _load(self):
        p=self.path/'state'
        if p.stat().st_size>CAP: raise Invalid('journal capacity')
        body,sep,digest=p.read_bytes().rpartition(b'\n')
        if not sep or sha(body).encode()!=digest: raise Invalid('journal checksum')
        obj=json.loads(body)
        if obj['base']!=self.identity or obj['profile']!=PROFILE: raise Invalid('journal identity')
        records=obj['records']
        if type(records) is not list or len(records)>MAX_TX: raise Invalid('history capacity')
        work = bytearray(self.base)
        before = self.identity
        for seq,r in enumerate(records,1):
            changes={lba:bytes.fromhex(data) for lba,data in r['changes']}
            rows,ph=rows_for(work,changes)
            for lba,data in changes.items(): work[lba*B:(lba+1)*B]=data
            after=sha(work)
            expected={"tx":r["tx"],"seq":seq,"before":before,"changes":rows,"plan":ph,"after":after}
            if r!=expected or not hexid(r['tx']) or r['tx'] in self.receipts: raise Invalid('record identity')
            before=after; self.receipts[r['tx']]=self._receipt(r)
        self.image=bytes(work)
        self.records=records
    def _record(self,tx,seq,rows,ph,vh):
        return {'tx':tx,'seq':seq,'before':sha(self.image),'changes':rows,'plan':ph,'after':vh}
    def _receipt(self,r):
        return {'state':'COMMITTED','profile':PROFILE,'base':self.identity,'tx':r['tx'],
                'generation':r['seq'],'view':r['after'],'plan':r['plan'],'record':sha(canon(r))}
    def receipt(self,tx):
        self.check(); r=self.receipts.get(tx); return dict(r) if r else None
    def begin(self,tx,expected_view,expected_plan):
        self.check()
        if self.active is not None or not all(hexid(x) for x in (tx,expected_view,expected_plan)) or tx in self.receipts or len(self.records)>=MAX_TX:
            raise Invalid('transaction unavailable')
        self.active=Session(self,tx,expected_view,expected_plan); return self.active
    def _commit(self,s):
        self.check()
        if self.active is not s or s.seq!=len(self.records): raise Invalid('stale')
        view,rows,ph=plan(self.image,s.pending)
        if (sha(view),ph)!=(s.expected_view,s.expected_plan): raise Invalid('plan not approved')
        s.budget(0)
        r=self._record(s.tx,s.seq+1,rows,ph,sha(view)); records=self.records+[r]
        try: self._save(records)
        except BaseException:
            # Outcome uncertain; require exclusive reopen and receipt lookup.
            self.close(); raise
        self.records=records; self.image=view; self.receipts[s.tx]=self._receipt(r)
        return self.receipt(s.tx)

class Session:
    def __init__(self,store,tx,ev,ep):
        self.store=store; self.base=store.base; self.tx=tx; self.seq=len(store.records)
        self.expected_view=ev; self.expected_plan=ep; self.pending={}; self.token=object()
        self.ops=self.nbytes=0; self.deadline=time.monotonic()+10; self.bot=Bot(self,True)
    def check(self,token):
        self.store.check()
        if token is not self.token or self.store.active is not self or self.seq!=len(self.store.records): raise Invalid('stale')
    def budget(self,n):
        self.check(self.token); self.ops+=1; self.nbytes+=n
        if self.ops>512 or self.nbytes>32768 or time.monotonic()>self.deadline: raise Invalid('budget')
    def commit(self,token,changes,**kwargs):
        self.check(token)
        if kwargs: raise Invalid('staging only')
        try:
            self._stage(changes)
        except BaseException:
            self.abort(); raise
    def _stage(self,changes):
        p=dict(self.pending)
        for lba,data in changes:
            if type(data) is not bytes or not data or len(data)%B or len(data)>16*B: raise Invalid('payload')
            self.budget(len(data))
            for i in range(len(data)//B): p[lba+i]=data[i*B:(i+1)*B]
            rows_for(self.store.image,p)
        self.pending=p
    def transfer(self,op,data=None):
        try:
            self.budget(len(data) if type(data) is bytes else 0)
            b=self.bot
            if op=='cbw': return b.cbw(b.g,data)
            if op=='out': return b.out(b.g,data)
            if op=='csw' and data is None:
                result=b.csw(b.g)
                if result[-1]!=0: self.abort()
                return result
            raise Invalid('operation')
        except BaseException: self.abort(); raise
    def publish(self):
        try:
            self.check(self.token)
            if self.bot.state!='idle': raise Invalid('incomplete BOT')
            return self.store._commit(self)
        finally: self.abort()
    def abort(self):
        self.pending.clear(); self.bot.writer.detach()
        if self.store.active is self: self.store.active=None

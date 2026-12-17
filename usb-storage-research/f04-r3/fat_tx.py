"""Restricted synthetic FAT32 writer: single root cluster, mirrored FAT, 8.3."""
import re
import struct as S
from group_journal import SECTOR as B, Invalid

RES,FATSZ,COUNT=32,513,65525
DATA=RES+2*FATSZ
TOTAL=DATA+COUNT
EOC=0x0fffffff
NAME=b'TEST    BIN'
PAYLOAD=bytes((i*13+7)%256 for i in range(700))

def u16(b,i): return S.unpack_from('<H',b,i)[0]
def u32(b,i): return S.unpack_from('<I',b,i)[0]
def p16(b,i,v): S.pack_into('<H',b,i,v)
def p32(b,i,v): S.pack_into('<I',b,i,v)
def sec(b,n): return b[n*B:(n+1)*B]

def fixture(partition=False):
    start=2048 if partition else 0
    b=bytearray((start+TOTAL)*B)
    boot=memoryview(b)[start*B:(start+1)*B]
    boot[:3]=b'\xebX\x90'; boot[3:11]=b'MSWIN4.1'
    p16(boot,11,B); boot[13]=1; p16(boot,14,RES); boot[16]=2; boot[21]=0xf8
    p32(boot,28,start); p32(boot,32,TOTAL); p32(boot,36,FATSZ); p32(boot,44,2)
    p16(boot,48,1); p16(boot,50,6); boot[66]=0x29; boot[71:82]=b'FM1 TEST   '; boot[82:90]=b'FAT32   '; boot[510:]=b'\x55\xaa'
    fs=memoryview(b)[(start+1)*B:(start+2)*B]
    p32(fs,0,0x41615252); p32(fs,484,0x61417272); p32(fs,488,COUNT-3); p32(fs,492,4); p32(fs,508,0xaa550000)
    b[(start+6)*B:(start+7)*B]=boot; b[(start+7)*B:(start+8)*B]=fs
    for copy in range(2):
        off=(start+RES+copy*FATSZ)*B
        for c,n in [(0,0x0ffffff8),(1,EOC),(2,EOC),(3,7),(7,EOC)]: p32(b,off+4*c,n)
    off=(start+DATA)*B
    b[off:off+11]=NAME; b[off+11]=32; p16(b,off+26,3); p32(b,off+28,700)
    b[off+B:off+2*B]=PAYLOAD[:B]; b[off+5*B:off+5*B+188]=PAYLOAD[B:]
    if partition:
        b[450]=12; p32(b,454,start); p32(b,458,TOTAL); b[510:512]=b'\x55\xaa'
    return bytes(b)

def valid_name(n):
    return type(n) is bytes and len(n)==11 and all(re.fullmatch(rb'[A-Z0-9_]+ *',s) for s in (n[:8],n[8:]))

class Volume:
    def __init__(self,image,start=0):
        self.image=image; self.start=start
        if start not in (0,2048) or len(image)!=(start+TOTAL)*B: raise Invalid('geometry')
        if start and (sec(image,0)[510:]!=b'\x55\xaa' or image[450]!=12 or u32(image,454)!=start or u32(image,458)!=TOTAL): raise Invalid('MBR')
        boot=sec(image,start)
        if (boot[510:]!=b'\x55\xaa' or u16(boot,11)!=B or boot[13]!=1 or u16(boot,14)!=RES or boot[16]!=2 or boot[21]!=0xf8 or u16(boot,17) or u16(boot,19) or u16(boot,22) or u32(boot,28)!=start or u32(boot,32)!=TOTAL or u32(boot,36)!=FATSZ or u16(boot,40) or u16(boot,42) or u32(boot,44)!=2 or u16(boot,48)!=1 or u16(boot,50)!=6 or boot!=sec(image,start+6)): raise Invalid('BPB')
        f=(start+RES)*B; n=FATSZ*B
        self.fat=bytes(image[f:f+n])
        if self.fat!=image[f+n:f+2*n] or self.next(0)!=0x0ffffff8 or self.next(1)!=EOC or self.next(2)!=EOC: raise Invalid('FAT mirrors/root')
        self.root=bytes(sec(image,start+DATA)); self.entries={}; used={2}
        for i in range(0,B,32):
            e=self.root[i:i+32]
            if not e[0]: break
            if e[0]==0xe5: continue
            name=e[:11]; size=u32(e,28); c=(u16(e,20)<<16)|u16(e,26)
            if not valid_name(name) or name in self.entries or e[11]!=32 or not 0<size<=8*B: raise Invalid('unsupported root entry')
            chain=[]
            for _ in range((size+B-1)//B):
                if not 3<=c<COUNT+2 or c in used: raise Invalid('crosslink/cycle')
                used.add(c); chain.append(c); c=self.next(c)
            if c<EOC-7: raise Invalid('chain length')
            self.entries[name]=(i,size,chain)
        allocated={c for c in range(2,COUNT+2) if self.next(c)}
        if allocated!=used: raise Invalid('orphan/reserved cluster')
        self.free=[c for c in range(3,COUNT+2) if c not in used]
        fs=sec(image,start+1)
        if fs!=sec(image,start+7) or u32(fs,0)!=0x41615252 or u32(fs,484)!=0x61417272 or u32(fs,508)!=0xaa550000 or u32(fs,488)!=len(self.free) or u32(fs,492) not in self.free: raise Invalid('FSInfo')

    def next(self,c): return u32(self.fat,4*c)&0x0fffffff

    def read(self,name):
        if name not in self.entries: raise Invalid('missing')
        _,size,chain=self.entries[name]
        return b''.join(sec(self.image,self.start+DATA+c-2) for c in chain)[:size]

    def plan(self,name,payload,replace=False):
        if not valid_name(name) or type(payload) is not bytes or not 0<len(payload)<=8*B: raise Invalid('name/payload')
        old=self.entries.get(name)
        if bool(old)!=replace: raise Invalid('existence')
        if old: slot,_,oldchain=old
        else:
            slot=next((i for i in range(0,B,32) if self.root[i] in (0,0xe5)),None); oldchain=[]
            if slot is None: raise Invalid('root full')
        need=(len(payload)+B-1)//B
        if len(self.free)<need: raise Invalid('space')
        chain=self.free[:need]; fat=bytearray(self.fat); root=bytearray(self.root)
        for c in oldchain: p32(fat,4*c,0)
        for i,c in enumerate(chain): p32(fat,4*c,chain[i+1] if i+1<need else EOC)
        root[slot:slot+32]=bytes(32); root[slot:slot+11]=name; root[slot+11]=32
        p16(root,slot+20,chain[0]>>16); p16(root,slot+26,chain[0]&65535); p32(root,slot+28,len(payload))
        # Preserve a terminator after a formerly unused directory slot.
        if self.root[slot]==0 and slot+32<B: root[slot+32:slot+64]=bytes(32)
        fs=bytearray(sec(self.image,self.start+1)); p32(fs,488,len(self.free)-need+len(oldchain)); p32(fs,492,min(set(self.free[need:])|set(oldchain)))
        changes=[(self.start+DATA+c-2,payload[i*B:(i+1)*B].ljust(B,b'\0')) for i,c in enumerate(chain)]
        changed={4*c//B for c in chain+oldchain}
        for copy in range(2):
            for f in sorted(changed): changes.append((self.start+RES+copy*FATSZ+f,bytes(sec(fat,f))))
        changes.extend([(self.start+1,bytes(fs)),(self.start+7,bytes(fs)),(self.start+DATA,bytes(root))])
        return changes

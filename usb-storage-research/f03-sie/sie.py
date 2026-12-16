"""Polled USB0 host register subset, synchronous synthetic DMA. No physical I/O."""
import ctypes as C
import struct
from usb_host_fixture import Host, USBError, setup, DEVICE, CONFIG

CON0,CON1,EP0_CNT,EP1_CNT,EP0_ADR,EP1_TADR,EP1_RADR=0x11800,0x11804,0x11808,0x1180c,0x11818,0x1181c,0x11820
FADDR,POWER,INDEX,DEVCTL,CSR, RXCSR,COUNT,TXTYPE,RXTYPE=0,1,14,15,17,20,22,24,26

class SIE:
    def __init__(self,stick):
        self.d=stick; self.ram=bytearray(512); self.mm={a:0 for a in (CON0,CON1,EP0_CNT,EP1_CNT,EP0_ADR,EP1_TADR,EP1_RADR)}
        self.reg={}; self.index=0; self.pending=None; self.stage=None; self.trace=[]; self.token=None
    def dma(self,addr,n):
        if not 0<=n<=64 or not 0<=addr<=len(self.ram)-n:raise USBError('DMA bounds')
        return memoryview(self.ram)[addr:addr+n]
    def read(self,a):
        if a not in self.mm:raise USBError('MMIO unsupported')
        return self.mm[a] | (0x20000 if a==CON0 and self.d.online else 0)
    def write(self,a,v):
        if a not in self.mm or not 0<=v<=0xffffffff:raise USBError('MMIO unsupported')
        if a==CON0:
            if v not in (0,0x25):raise USBError('host role only')
            self.mm[a]=v
            if not v:self.reg.clear();self.index=0;self.pending=None;self.stage=None;self.token=None;self.mm[CON1]=0
        elif a==CON1:
            self.mm[a]=0
            if not self.mm[CON0]&4:return
            r=(v>>8)&0x3f
            if v&0x4000: val=self.sread(r)
            else: val=v&255;self.swrite(r,val)
            self.mm[a]=0x8000|val
        else:self.mm[a]=v
    def key(self,r):return (self.index if r>=16 else 0,r)
    def sread(self,r):return self.reg.get(self.key(r),0)
    def put(self,r,v):self.reg[self.key(r)]=v
    def swrite(self,r,v):
        self.trace.append((self.index,r,v))
        if r==INDEX:
            if v not in (0,1):raise USBError('endpoint index')
            self.index=v;return
        if r==DEVCTL:self.put(r,0x47 if v==3 and self.d.online else v&3);return
        if r==POWER:
            old=self.sread(r);self.put(r,v)
            if old&8 and not v&8:
                self.d.bus_reset();self.token=self.d.generation;self.pending=None;self.stage=None
                self.reg={k:x for k,x in self.reg.items() if k[1]<16};self.put(FADDR,0)
            return
        if r==CSR and self.index==0:self.ep0(v);return
        if r==CSR and self.index==1:self.tx(v);return
        if r==RXCSR and self.index==1:self.rx(v);return
        if r in (FADDR,7,8,9,10,11,16,18,19,21,TXTYPE,RXTYPE):self.put(r,v);return
        raise USBError('SIE unsupported')
    def active(self):
        if not self.d.online or self.token!=self.d.generation or self.sread(DEVCTL)&4==0 or self.sread(POWER)&8:raise USBError('inactive session')
    def ep0(self,v):
        try:
            self.active();addr=self.sread(FADDR);p=self.mm[EP0_ADR]
            if v==0x0a:
                if self.mm[EP0_CNT]!=8:raise USBError('setup count')
                self.pending=(addr,bytes(self.dma(p,8)));self.stage='setup';self.put(CSR,0)
            elif v==0x20 and self.stage=='setup':
                a,s=self.pending;self.data=self.d.control(a,s);self.stage='data';self.receive_control(p)
            elif v==0x20 and self.stage=='data':self.receive_control(p)
            elif v==0x42 and self.stage=='data' and not self.data and self.mm[EP0_CNT]==0:self.stage=None;self.put(CSR,0)
            elif v==0x60 and self.stage=='setup':
                a,s=self.pending
                if struct.unpack_from('<H',s,6)[0]:raise USBError('unsupported control OUT data')
                self.d.control(a,s);self.stage=None;self.put(COUNT,0);self.put(CSR,1)
            elif v==0:self.put(CSR,0)
            else:raise USBError('control sequence')
        except USBError:self.pending=None;self.stage=None;self.put(CSR,0x10)
    def receive_control(self,p):
        b,self.data=self.data[:64],self.data[64:];self.dma(p,len(b))[:]=b;self.put(COUNT,len(b));self.put(CSR,1)
    def tx(self,v):
        if v in (0,8,0x48):self.put(CSR,0);return
        try:
            self.active()
            if v!=1 or self.sread(TXTYPE)!=0x21:raise USBError('TX type')
            self.d.bulk_out(self.sread(FADDR),1,bytes(self.dma(self.mm[EP1_TADR],self.mm[EP1_CNT])));self.put(CSR,0)
        except USBError:self.put(CSR,0x20)
    def rx(self,v):
        if v in (0,0x10,0x90):self.put(RXCSR,0);self.put(COUNT,0);return
        try:
            self.active()
            if v!=0x20 or self.sread(RXTYPE)!=0x21 or self.sread(RXCSR)&1:raise USBError('RX state')
            dst=self.dma(self.mm[EP1_RADR],64);b=self.d.bulk_in(self.sread(FADDR),0x81,64);dst[:len(b)]=b;self.put(COUNT,len(b));self.put(RXCSR,1)
        except USBError as e:self.put(RXCSR,0x40 if str(e)=='stall' else 0x08)

class RegisterHost(Host):
    def wr(self,r,v):self.sie.write(CON1,(r<<8)|v);self.ack()
    def rd(self,r):self.sie.write(CON1,(r<<8)|0x4000);return self.ack()&255
    def ack(self):
        v=self.sie.read(CON1)
        if not v&0x8000:raise USBError('MACK absent')
        return v
    def control(self,addr,s):
        q=self.sie;self.wr(INDEX,0);self.wr(FADDR,addr);q.dma(0,8)[:]=s;q.write(EP0_CNT,8);self.wr(CSR,0x0a)
        if self.rd(CSR)!=0:raise USBError('setup')
        n=struct.unpack_from('<H',s,6)[0];out=bytearray()
        if n:
            while len(out)<n:
                self.wr(CSR,0x20)
                if self.rd(CSR)!=1:raise USBError('control IN')
                k=self.rd(COUNT);out.extend(q.dma(0,k))
                if k<64:break
            q.write(EP0_CNT,0);self.wr(CSR,0x42)
            if self.rd(CSR)!=0:raise USBError('status OUT')
        else:
            self.wr(CSR,0x60)
            if self.rd(CSR)!=1:raise USBError('status IN')
            self.wr(CSR,0)
        return bytes(out)
    def enumerate(self):
        self.sie=SIE(self.stick);q=self.sie;q.write(CON0,0x25);q.write(EP0_ADR,0);q.write(EP1_TADR,128);q.write(EP1_RADR,256)
        self.wr(DEVCTL,3);self.wr(POWER,0x68);self.wr(POWER,0x60)
        if self.control(0,setup(0x80,6,0x100,n=8))!=DEVICE[:8]:raise USBError('descriptor')
        self.control(0,setup(0,5,1));self.addr=1
        if self.control(1,setup(0x80,6,0x200,n=32))!=CONFIG:raise USBError('config')
        self.control(1,setup(0,9,1))
        if self.control(1,setup(0xa1,0xfe,n=1))!=b'\0':raise USBError('LUN')
        self.token=self.stick.generation;self.wr(INDEX,1);self.wr(TXTYPE,0x21);self.wr(RXTYPE,0x21)
    def out(self,ctx,ptr,n):
        try:
            self.check();q=self.sie;self.wr(INDEX,1);self.wr(FADDR,1);q.dma(128,n)[:]=C.string_at(ptr,n);q.write(EP1_CNT,n);self.wr(CSR,1);return 0 if self.rd(CSR)==0 else -1
        except USBError:return -1
    def inp(self,ctx,ptr,n,got):
        got[0]=0
        try:
            self.check();self.wr(INDEX,1);self.wr(FADDR,1);data=bytearray()
            while len(data)<n:
                self.wr(RXCSR,0x20)
                if self.rd(RXCSR)!=1:raise USBError('bulk IN')
                k=self.rd(COUNT)
                if k>n-len(data):raise USBError('oversize packet')
                data.extend(self.sie.dma(256,k));self.wr(RXCSR,0x10)
                if k<64:break
            C.memmove(ptr,bytes(data),len(data));got[0]=len(data);return 0
        except USBError:return -1
    def reset(self,ctx):
        try:
            self.check();self.control(1,setup(0x21,0xff));self.control(1,setup(2,1,idx=1));self.control(1,setup(2,1,idx=0x81));self.wr(INDEX,1);self.wr(CSR,0x48);self.wr(RXCSR,0x90);self.resets+=1
        except USBError:pass

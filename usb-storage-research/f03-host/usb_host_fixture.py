"""Synthetic full-speed MSC peripheral at transfer level; no MMIO or physical USB."""
import ctypes as C
import hashlib
import struct as S

DEVICE = bytes.fromhex('120100020000004000000000000101020001')
CONFIG = bytes.fromhex('0902200001010080320904000002080650000705010240000007058102400000')
# No string descriptors; synthetic IDs, no physical identity claimed.
DEVICE = DEVICE[:14] + b'\0\0\0' + DEVICE[17:]

class USBError(Exception): pass

class Stick:
    def __init__(self, image):
        self.generation = 0
        self.attach(image)
    def attach(self, image):
        if not image or len(image)%512: raise ValueError('geometry')
        self.image = bytes(image); self.digest = hashlib.sha256(self.image).hexdigest()
        self.generation += 1; self.online = True; self.bus_reset()
    def detach(self):
        self.online = False; self.generation += 1; self.address = self.config = 0; self.queue = []; self.halted = set()
    def bus_reset(self):
        if not self.online: raise USBError('disconnected')
        self.generation += 1; self.address = self.config = 0; self.queue = []; self.halted = set(); self.fault = None; self.packets = 0
    def check(self, address):
        if not self.online or address != self.address: raise USBError('address/offline')
    def control(self, address, setup):
        self.check(address)
        if len(setup)!=8: raise USBError('setup length')
        typ, req, val, idx, n = S.unpack('<BBHHH',setup)
        if (typ,req,idx)==(0x80,6,0) and val in (0x100,0x200):
            return (DEVICE if val==0x100 else CONFIG)[:n]
        if (typ,req,idx,n)==(0,5,0,0) and self.config==0 and 1<=val<=127:
            self.address=val; return b''
        if (typ,req,idx,n)==(0,9,0,0) and self.address and val in (0,1):
            self.config=val; self.queue=[];self.halted=set();return b''
        if not self.config: raise USBError('not configured')
        if (typ,req,val,idx,n)==(0xa1,0xfe,0,0,1):return b'\0'
        if (typ,req,val,idx,n)==(0x21,0xff,0,0,0):self.queue=[];return b''
        if (typ,req,val,n)==(2,1,0,0) and idx in (1,0x81):self.halted.discard(idx);return b''
        raise USBError('unsupported request')
    def endpoint(self,address,ep):
        self.check(address)
        if not self.config or ep not in (1,0x81) or ep in self.halted:raise USBError('endpoint unavailable')
    def bulk_out(self,address,ep,cbw):
        self.endpoint(address,ep)
        if ep!=1 or self.queue or len(cbw)!=31 or cbw[:4]!=b'USBC' or cbw[13]!=0 or not 1<=cbw[14]<=16:
            self.halted.update((1,0x81));raise USBError('invalid CBW')
        n=S.unpack_from('<I',cbw,8)[0];op=cbw[15];data=b'';status=0
        if n>8192 or (n and cbw[12]!=0x80):self.halted.update((1,0x81));raise USBError('transfer limit')
        if op==0 and n==0 and cbw[14]==6:pass
        elif op==0x25 and n==8 and cbw[14]==10:data=S.pack('>II',len(self.image)//512-1,512)
        elif op==0x12 and n==36 and cbw[14]==6:data=b'\0\x80\x04\x02\x1f\0\0\0'+b'FM1 TEST'+b'VIRTUAL DISK    '+b'0001'
        elif op==0x03 and n==18 and cbw[14]==6:data=b'\x70\0\0\0\0\0\0\x0a'+b'\0'*10
        elif op==0x28 and cbw[14]==10:
            lba=S.unpack_from('>I',cbw,17)[0];count=S.unpack_from('>H',cbw,22)[0]
            if not 1<=count<=16 or n!=count*512 or lba+count>len(self.image)//512:status=1
            else:data=self.image[lba*512:(lba+count)*512]
        else:status=1
        self.packets+=1
        if data:self.queue.append(data)
        self.queue.append(b'USBS'+cbw[4:8]+S.pack('<IB',n-len(data),status))
    def bulk_in(self,address,ep,n):
        self.endpoint(address,ep)
        if ep!=0x81 or not self.queue:raise USBError('no data')
        if self.fault=='stall':self.fault=None;self.halted.add(ep);raise USBError('stall')
        if self.fault=='timeout':self.fault=None;raise USBError('timeout')
        if self.fault=='detach':self.detach();raise USBError('detach')
        data=self.queue[0];part=data[:min(n,64)]
        self.queue[0]=data[len(part):]
        if not self.queue[0]:self.queue.pop(0)
        self.packets+=1;return part

def setup(typ,req,val=0,idx=0,n=0):return S.pack('<BBHHH',typ,req,val,idx,n)

class Host:
    def __init__(self, stick, lib, f):
        self.stick=stick; self.lib=lib; self.f=f; self.resets=0
        self.enumerate()
        self.callbacks=f.OUT(self.out),f.IN(self.inp),f.RESET(self.reset)
        self.x=f.Xport(None,self.callbacks[0],self.callbacks[1],None,self.callbacks[2],None);self.m=f.MSC()
        if lib.msc_probe(C.byref(self.m),C.byref(self.x),0):raise USBError('MSC probe')
    def enumerate(self):
        d=self.stick;d.bus_reset()
        if d.control(0,setup(0x80,6,0x100,n=8))!=DEVICE[:8]:raise USBError('device header')
        d.control(0,setup(0,5,1)); self.addr=1
        if d.control(1,setup(0x80,6,0x200,n=32))!=CONFIG:raise USBError('config')
        d.control(1,setup(0,9,1))
        if d.control(1,setup(0xa1,0xfe,n=1))!=b'\0':raise USBError('LUN')
        self.token=d.generation
    def check(self):
        if self.stick.generation!=self.token:raise USBError('stale medium')
    def out(self,ctx,ptr,n):
        try:self.check();self.stick.bulk_out(self.addr,1,C.string_at(ptr,n));return 0
        except USBError:return -1
    def inp(self,ctx,ptr,n,got):
        got[0]=0
        try:
            self.check();data=bytearray()
            while len(data)<n:
                part=self.stick.bulk_in(self.addr,0x81,n-len(data));data.extend(part)
                if len(part)<64:break
            C.memmove(ptr,bytes(data),len(data));got[0]=len(data);return 0
        except USBError:return -1
    def reset(self,ctx):
        try:
            self.check();d=self.stick;d.control(self.addr,setup(0x21,0xff));d.control(self.addr,setup(2,1,idx=1));d.control(self.addr,setup(2,1,idx=0x81));self.resets+=1
        except USBError:pass
    def extract(self,name,expected,slot=-1):
        self.check();out=C.create_string_buffer(1024*1024);written=C.c_uint32()
        rc=self.lib.fm1_extract_root(C.byref(self.m),slot,name,out,len(out),C.byref(written))
        self.check()
        if rc:raise USBError('extract')
        data=out.raw[:written.value]
        if hashlib.sha256(data).hexdigest()!=expected:raise USBError('digest')
        return data

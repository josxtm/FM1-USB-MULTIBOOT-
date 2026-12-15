"""Minimal private FAT32 test image and bounded read-only RIFF inspection."""
import struct
from pathlib import Path
import numpy as np
SECTOR=512; SPC=64; RESERVED=32; FAT=1024; TOTAL=8388608
DATA=(RESERVED+2*FAT)*SECTOR
CLUSTER=SPC*SECTOR

def create(path):
    with Path(path).open('xb') as f:
        f.truncate(TOTAL*SECTOR)
        b=bytearray(SECTOR); b[:11]=b'\xebX\x90MSDOS5.0'; struct.pack_into('<HBHBHHBHHHII',b,11,SECTOR,SPC,RESERVED,2,0,0,0xf8,0,63,255,0,TOTAL)
        struct.pack_into('<IHHIHH',b,36,FAT,0,0,2,1,6);b[64]=0x80;b[66]=0x29;struct.pack_into('<I',b,67,0x1234abcd);b[71:82]=b'ZOOM       ';b[82:90]=b'FAT32   ';b[510:]=b'\x55\xaa'
        f.write(b);f.seek(6*SECTOR);f.write(b)
        i=bytearray(SECTOR);struct.pack_into('<I',i,0,0x41615252);struct.pack_into('<III',i,484,0x61417272,0xffffffff,4);struct.pack_into('<I',i,508,0xaa550000)
        for s in (1,7):f.seek(s*SECTOR);f.write(i)
        entries=struct.pack('<4I',0x0ffffff8,0xffffffff,0x0fffffff,0x0fffffff)
        for n in (0,1):f.seek((RESERVED+n*FAT)*SECTOR);f.write(entries)
        sys=bytearray(2188);h=b'ZOOM SYSTEM FILE(c) 2024 ZOOM CORPORATION. All Rights Reserved.';sys[:len(h)]=h;sys[0x50:0x55]=b' 1.00';sys[0x60:0x80]=b'L6'.ljust(32,b' ')
        e=bytearray(32);e[:11]=b'ZOOM_L6 SYS';e[11]=0x20;struct.pack_into('<H',e,26,3);struct.pack_into('<I',e,28,len(sys));f.seek(DATA);f.write(e);f.seek(DATA+CLUSTER);f.write(sys)

def files(path):
    result={}
    with Path(path).open('rb') as f:
        def read(off,n):
            f.seek(off);b=f.read(n)
            if len(b)!=n:raise ValueError('truncated card')
            return b
        boot=read(0,512);bps,spc,res,nfat=struct.unpack_from('<HBHB',boot,11);fat=struct.unpack_from('<I',boot,36)[0];root=struct.unpack_from('<I',boot,44)[0];tot=struct.unpack_from('<I',boot,32)[0];cs=bps*spc;data=(res+nfat*fat)*bps;maxc=(tot-data//bps)//spc+1
        def chain(c,limit):
            seen=set();o=bytearray()
            while c<0xffffff8:
                if c<2 or c>maxc or c in seen or len(o)>=limit:raise ValueError('invalid chain')
                seen.add(c);o+=read(data+(c-2)*cs,cs);c=struct.unpack('<I',read(res*bps+c*4,4))[0]&0xfffffff
            return bytes(o)
        visited=set()
        def walk(c,prefix,depth):
            if c in visited or depth>6:raise ValueError('directory cycle')
            visited.add(c)
            d=chain(c,16*1024*1024);lfn=[]
            for i in range(0,len(d),32):
                e=d[i:i+32];a=e[11]
                if not e[0]:break
                if e[0]==0xe5:lfn=[];continue
                if a==0xf:
                    lfn.insert(0,e[1:11]+e[14:26]+e[28:32]);continue
                name=(b''.join(lfn).decode('utf-16le',errors='strict').split('\0')[0].rstrip('\uffff') if lfn else e[:8].decode('ascii',errors='replace').rstrip()+('.'+e[8:11].decode('ascii',errors='replace').rstrip() if e[8:11].strip() else ''));lfn=[]
                if a&8 or name in ('.','..'):continue
                cl=(struct.unpack_from('<H',e,20)[0]<<16)|struct.unpack_from('<H',e,26)[0];size=struct.unpack_from('<I',e,28)[0];name=prefix+'/'+name
                if a&16:walk(cl,name,depth+1)
                elif name.upper().endswith('.WAV') and '/RECORDER/' in name.upper():
                    if not 0<size<=64*1024*1024:raise ValueError('WAV quota')
                    result[name]=chain(cl,size+cs)[:size]
        walk(root,'',0)
    return result

def wav(raw):
    if raw[:4]!=b'RIFF' or raw[8:12]!=b'WAVE':raise ValueError('not RIFF')
    p=12;fmt=data=None
    while p+8<=len(raw):
        tag=raw[p:p+4];n=struct.unpack_from('<I',raw,p+4)[0];q=p+8
        if q+n>len(raw):raise ValueError('truncated chunk')
        if tag==b'fmt ':fmt=struct.unpack_from('<HHIIHH',raw,q)
        if tag==b'data':data=raw[q:q+n]
        p=q+n+(n&1)
    if fmt is None or data is None:raise ValueError('missing chunks')
    tag,ch,rate,br,align,bits=fmt
    if (tag,rate,bits)!=(3,48000,32) or ch not in (1,2) or align!=4*ch or len(data)%align:raise ValueError(str(fmt))
    x=np.frombuffer(data,'<f4').reshape(-1,ch).astype(float)
    if not np.isfinite(x).all():raise ValueError('nonfinite')
    return x

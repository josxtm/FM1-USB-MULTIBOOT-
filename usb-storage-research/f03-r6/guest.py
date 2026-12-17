"""pi32v2 synthetic guest. Assembly and EP0 helpers adapted from R5."""
import struct
import sys
from pathlib import Path
if sys.argv[1:] not in (['irq'], ['poll']):
    raise SystemExit('expected irq or poll')

USB, RAM = 0x11800, 0x1c00000
code = bytearray()
def imm(r, value):
    code.extend(struct.pack('<BBI', 0xc0 | r, 255, value))

def store(addr, src):
    if src >= 8:
        code.extend(struct.pack("<H", 0x1603 | src<<4))
        src = 3
    imm(4, addr)
    code.extend(struct.pack('<H', 0x60c0 | src))

def write(addr, value):
    imm(3, value)
    store(addr, 3)

def load(addr):
    imm(1, addr + 544)
    code.extend(bytes.fromhex('d5ec102e'))  # r2 = [r1 - 544]

def put(addr, data):
    for i in range(0, len(data), 4):
        write(addr+i, int.from_bytes(data[i:i+4], 'little'))

def sie(reg, value):
    write(USB+4, reg*256 + value)
    load(USB+4)

def status(reg):
    sie(reg+64, 0)

def control(address, setup):
    sie(14, 0)
    sie(0, address)
    put(RAM, bytes.fromhex(setup))
    write(USB+8, 8)
    sie(17, 10)
    status(17)
    if setup.startswith('80') or setup.startswith('a1'):
        sie(17, 32)
        status(17)
        status(22)
        write(USB+8, 0)
        sie(17, 66)
    else:
        sie(17, 96)
        status(17)
        sie(17, 0)
    status(17)

# R4 assembler helpers above. IRQ is gated at instruction boundaries where
# registers 1..4 are dead. The synthetic ISR may therefore clobber them.
irq = sys.argv[1] == 'irq'
# r1..4 scratch (including ISR), r5 temporary, r6 LBA, r7 DMA,
# r8 tag, r9 cluster, r10 remaining, r11 data-2, r12 FAT, r13 epoch, r14 handle.
BPB, ROOT, FAT, OUT, META = [RAM+i for i in (0x400,0x600,0x800,0x1000,0x3000)]
labels, refs = {}, []

def label(name):
    assert name not in labels
    labels[name] = len(code)

def branch(a, op, b, target):
    refs.append((len(code), target))
    fam = {'==':0, '!=':1, '>=':2, '<':3, '>':8, '<=':9}[op]
    code.extend(bytes([0x40+fam, 255, 0, a*16+b, 0, 0]))

def jump(target):
    branch(0, '==', 0, target)

def alu(d, a, op, b):
    base = {'+':0xe0b4, '-':0x2e0b4, '&':0x2e190, '|':0xe190,
            '<<':0xe1c0, '>>':0x800e1c0}[op]
    part = ((b&15)<<16 | (b>>4)<<24) if op in ('<<','>>') else b<<24
    code.extend(struct.pack('<I',base | d<<28 | a<<20 | part))

def const(d, a, op, n):
    imm(3,n)
    alu(d,a,op,3)

def check(a, op, n, target='fail'):
    imm(3,n)
    branch(a,op,3,target)

def indirect(reg, offset=0):
    const(1,reg,'+',544+offset)
    code.extend(bytes.fromhex('d5ec102e'))

def sector(dest=None):
    if dest is not None:
        imm(7,dest)
    refs.append((len(code),'read'))
    code.extend(bytes.fromhex('80ff00000000'))

def require_ok(reg, n):
    status(reg)
    check(2,'!=',0x8000+n)

write(META+32,0xc0ffee)
# Device path, unplugged. Release controller and signal synthetic port selection.
write(USB,5)
load(USB)
check(2,'!=',5)
write(USB,0)
load(USB)
check(2,'!=',0)
write(META+48,1)
imm(13,1)
imm(14,0)
label('mount')
imm(8,0)
ISR = 0x0200a000
write(0x1c7fe00+9*4, ISR)
write(0x1eef104, 0x10)
imm(1, 0x300)
code.extend(bytes.fromhex('64e0801b'))  # icfg = r1
write(USB, 37)
for offset, buf in [(24,0),(28,128),(32,384),(40,256)]:
    write(USB+offset, RAM+buf)
write(RAM+384, 0xdeadbeef)
sie(15, 3)
sie(1, 104)
sie(1, 96)
sie(11, 0x3f)
sie(7, 2)
sie(9, 4)
for _ in range(1024):
    imm(0, 0)

def service():
    if irq:
        write(USB, 0x825)
        write(USB, 0x25)
    else:
        for reg in (6,2,4):
            status(reg)

service()
sie(11, 0)  # isolate TX and RX after observing SOF
status(12)
control(0, '8006000100000800')
control(0, '0005010000000000')
control(1, '8006000200002000')
control(1, '0009010000000000')
control(1, 'a1fe000000000100')
for r,v in [(14,1),(16,255),(18,32),(17,72),(24,33),
            (14,2),(18,0),(21,0),(19,255),(20,144),(26,33)]:
    sie(r,v)
# Remount from the medium, with a stale-handle guard before admitting reads.
check(14,'==',0,'fresh')
# Reusing the previous file handle must fail before another CBW.
branch(14,'!=',13,'stale')
jump('fail')
label('stale')
store(META+28,14)
label('fresh')
store(META+20,14)
const(14,13,'+',0)
store(META,13)
imm(6,0)
sector(BPB)
load(BPB+508)
alu(2,2,'>>',16)
check(2,'!=',0xaa55)
load(BPB+8)
alu(2,2,'>>',24)
check(2,'!=',0)
load(BPB+12)
const(5,2,'&',65535)
check(5,'!=',0x0102)  # 512 B, 1 sector/cluster
alu(12,2,'>>',16)
load(BPB+16)
const(2,2,'&',255)
check(2,'!=',2)
load(BPB+36)
alu(11,2,'<<',1)
alu(11,11,'+',12)
const(11,11,'-',2)
load(BPB+32)
check(2,'!=',67584)
load(BPB+44)
alu(6,11,'+',2)
sector(ROOT)

for f, short in enumerate((b'TONEA   WAV', b'TONEB   WAV')):
    scan, skip, found, chain, done = [str(f)+s for s in ('scan','skip','found','chain','done')]
    label(str(f)+"open")
    imm(5,ROOT)
    label(scan)
    check(5,'>=',ROOT+512)
    for i in (0,4,8):
        indirect(5,i)
        if i==8:
            const(2,2,'&',0xffffff)
        check(2,'!=',int.from_bytes(short[i:i+4],'little'),skip)
    jump(found)
    label(skip)
    const(5,5,'+',32)
    jump(scan)
    label(found)
    indirect(5,20)
    const(9,2,'&',0xffff)
    alu(9,9,'<<',16)
    indirect(5,24)
    alu(2,2,'>>',16)
    alu(9,9,'|',2)
    indirect(5,28)
    const(10,2,'+',0)
    check(10,'==',0)
    check(10,'>',2048)
    store(META+4+4*f,10)
    imm(7,OUT+2048*f)
    label(chain)
    check(9,'<',2)
    check(9,'>=',66514)
    alu(6,11,'+',9)
    sector()
    # Read FAT sector for this cluster. Save next output pointer across DMA.
    store(META+12,7)
    alu(6,9,'>>',7)
    alu(6,6,'+',12)
    sector(FAT)
    const(5,9,'&',127)
    alu(5,5,'<<',2)
    const(5,5,'+',FAT)
    indirect(5)
    store(META+36,2)
    store(META+40,5)
    load(BPB+36)
    alu(6,6,'+',2)
    sector(FAT)
    load(META+40)
    const(5,2,'+',0)
    indirect(5)
    const(5,2,'+',0)
    load(META+36)
    branch(5,'!=',2,'fail')
    const(9,2,'&',0xfffffff)
    check(10,'<=',512,done)
    const(10,10,'-',512)
    load(META+12)
    const(7,2,'+',0)
    jump(chain)
    label(done)
    check(9,'<',0xffffff8)
check(8,'!=',17)
store(META+16,13)  # complete files, consumed by observer
check(13,'==',3,'success')
# Reopen the fragmented WAV and interrupt its second cluster.
write(META+16,0)
jump("1open")

label('timeout')
imm(5,16)
label('retry')
write(USB+4,0x5400)
load(USB+4)
check(2,'!=',0)
const(5,5,'-',1)
check(5,'!=',0,'retry')
write(META,0)
write(META+16,0)
const(13,13,'+',1)
branch(14,'==',13,'fail')
store(META+24,13)  # external reconnect only after invalidation
jump('mount')

label('read')
branch(13,'!=',14,'fail')
const(8,8,'+',1)
sie(14,1)
put(RAM+128,struct.pack('<4sIIBBB',b'USBC',0,512,128,0,10)
    +struct.pack('>BBIBHB6x',40,0,0,0,1,0))
store(RAM+132,8)
# Encode the dynamic READ(10) LBA in network order at CBW byte 17.
alu(5,6,'>>',24)
alu(5,5,'<<',8)
const(2,6,'&',0xff0000)
alu(5,5,'|',2)
const(2,6,'&',0xff00)
alu(2,2,'<<',16)
alu(5,5,'|',2)
store(RAM+144,5)
const(5,6,'&',255)
const(5,5,'|',0x01000000)
store(RAM+148,5)
write(USB+12,31)
sie(17,1)
service()
require_ok(17,0)
sie(14,2)
for i in range(9):
    if i<8:
        store(USB+40,7)
    else:
        write(USB+40,RAM+256)
    sie(20,32)
    check(2,'==',0,'timeout')
    service()
    require_ok(20,1)
    require_ok(22,64 if i<8 else 13)
    sie(20,16)
    if i<8:
        const(7,7,'+',64)
load(RAM+256)
check(2,'!=',0x53425355)
load(RAM+260)
branch(2,'!=',8,'fail')
load(RAM+264)
check(2,'!=',0)
load(RAM+268)
const(2,2,'&',255)
check(2,'!=',0)
code.extend(bytes.fromhex('8000'))
label('fail')
write(META+44,1)
jump('fail')
label('success')
for pos,name in refs:
    delta = labels[name]-pos-6
    if name=='read':
        struct.pack_into('<I',code,pos+2,delta)
    else:
        struct.pack_into('<h',code,pos+4,delta//2)
Path('main.len').write_text(str(len(code)))
assert len(code)<40960
code.extend(bytes(40960-len(code)))
for r in (6,2,4):
    status(r)
code.extend(bytes.fromhex('8100'))
Path('guest.bin').write_bytes(code)

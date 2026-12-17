"""Assemble a straight-line FM1 guest for the fixed AUD-005 sectors (external FAT verification)."""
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

def receive(dest, size, direct=False):
    sie(14, 2)
    write(USB+40, dest if direct else RAM+256)
    sie(20, 32)
    service()
    status(20)
    status(22)
    for i in range(0, 0 if direct else size, 4):
        load(RAM+256+i)
        store(dest+i, 2)
    sie(20, 16)

for tag, lba in enumerate([0,32,33,1072,1089,1090,1173,1117,1281,67584,1173,1173],1):
    out = tag == 11
    sie(14,1)
    cbw = struct.pack('<4sIIBBB', b'USBC',tag,512,0 if out else 128,0,10)
    cbw += struct.pack('>BBIBHB6x',42 if out else 40,0,lba,0,1,0)
    put(RAM+128,cbw)
    write(USB+12,len(cbw))
    sie(17,1)
    service()
    status(17)
    if not out:
        if tag != 10:  # out-of-range: failed CSW only
            for offset in range(0,512,64):
                receive(RAM+tag*512+offset,64,offset<448)
        receive(RAM+8192+tag*16,13)
    else:
        sie(14,2)
        sie(20,32)
        service()
        status(20)
        status(22)
        # BOT reset and clear both endpoint halts after the rejected OUT.
        control(1, '21ff000000000000')
        control(1, '0201000001000000')
        control(1, '0201000081000000')
assert len(code)<40960
Path('main.len').write_text(str(len(code)))
code.extend(bytes(40960-len(code)))
for r in (6,2,4):
    status(r)
code.extend(bytes.fromhex('8100'))  # rti
Path('guest.bin').write_bytes(code)

"""Assemble a straight-line FM1 guest for the fixed F02 fragmented fixture."""
import struct
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'f02-r2'))
import fat32_msc_test as fat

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

write(USB, 37)
load(USB)
for offset, buf in [(24,0),(28,128),(32,256)]:
    write(USB+offset, RAM+buf)
sie(15, 3)
sie(1, 104)
sie(1, 96)
control(0, '8006000100000800')
control(0, '0005010000000000')
control(1, '8006000200002000')
control(1, '0009010000000000')
control(1, 'a1fe000000000100')
sie(14, 1)
sie(24, 33)
sie(26, 33)

def receive(dest, size):
    sie(20, 32)
    status(20)
    status(22)
    for i in range(0, size, 4):
        load(RAM+256+i)
        store(dest+i, 2)
    sie(20, 0)

for tag, lba in enumerate([0,32,1058,1059,1063],1):
    cbw = struct.pack('<4sIIBBB', b'USBC',tag,512,128,0,10)
    cbw += struct.pack('>BBIBHB6x',40,0,lba,0,1,0)
    put(RAM+128,cbw)
    write(USB+12,len(cbw))
    sie(17,1)
    status(17)
    for offset in range(0,512,64):
        receive(RAM+tag*512+offset,64)
    receive(RAM+4096+tag*16,13)

Path('guest.bin').write_bytes(code)
Path('medium.img').write_bytes(fat.fixture()[0])

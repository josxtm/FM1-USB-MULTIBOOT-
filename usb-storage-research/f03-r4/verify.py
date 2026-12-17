"""Independent readback of guest RAM and correlation with USB events."""
import hashlib
from pathlib import Path
import struct
import sys
if not __debug__:
    raise RuntimeError('verification requires assertions')
def read(name):
    data = Path(name).read_bytes()
    print(name, len(data), hashlib.sha256(data).hexdigest())
    return data

guest = read('guest.bin')
disk = read('medium.img')
ram = read('result.bin')
csw = read('csw.bin')
lines = read(sys.argv[1]).decode().splitlines()
assert len(ram) == 2560 and len(csw) == 80
blocks = [0,32,1058,1059,1063]
pending = []
tag = 0
rx = []
counts = []
setups = []
for line in lines[:-1]:
    p, kind, addr, hexdata = line.split()
    pc = int(p,16)-0x2000000
    assert 0 <= pc < len(guest)
    if kind == 'W':
        assert guest[pc:pc+2] == bytes.fromhex('c360')
        assert int.from_bytes(guest[pc-4:pc],'little') == int(addr,16)
        assert int.from_bytes(guest[pc-10:pc-6],'little') == int(hexdata,16)
        if addr == '00011804':
            pending.append(int(hexdata,16))
    elif kind == 'R':
        assert guest[pc:pc+4] == bytes.fromhex('d5ec102e')
        if addr == '00011804':
            request = pending.pop()
            value = int(hexdata,16)
            assert value & 0x8000
            if request == 0x5600:
                counts.append(value & 255)
            if request == 0x5100 and tag:
                assert value == 0x8000
            if request == 0x5400:
                assert value == 0x8001
    elif kind == 'SETUP':
        setups.append(hexdata)
    elif kind == 'CBW':
        assert len(rx) == tag*9
        b = bytes.fromhex(hexdata)
        tag += 1
        assert b[:4] == b'USBC' and int.from_bytes(b[4:8],'little') == tag
        assert b[15] == 40 and int.from_bytes(b[17:21],'big') == blocks[tag-1]
    elif kind == 'RX':
        rx.append(bytes.fromhex(hexdata))
assert counts == [8,32,1] + ([64]*8 + [13])*5
assert setups == ['8006000100000800','0005010000000000','8006000200002000',
                  '0009010000000000','a1fe000000000100']
assert not pending and tag == 5 and len(rx) == 45
for i,lba in enumerate(blocks):
    sector = ram[512*i:512*i+512]
    assert sector == disk[512*lba:512*lba+512] == b''.join(rx[i*9:i*9+8])
    assert csw[i*16:i*16+13] == rx[i*9+8][:13] == struct.pack('<4sIIB',b'USBS',i+1,0,0)
    print('READ10',lba,'CSW',i+1,'OK')
root = ram[1024:1536]
assert root[:11] == b'TEST    BIN' and struct.unpack_from('<H',root,26)[0] == 3
assert struct.unpack_from('<I',ram,512+12)[0] == 7
assert struct.unpack_from('<I',ram,512+28)[0] >= 0xffffff8
size = struct.unpack_from('<I',root,28)[0]
payload = ram[1536:1536+size]
assert size == 700 and payload == bytes((i*13+7)%256 for i in range(700))
print(lines[-1], 'TEST.BIN', size, hashlib.sha256(payload).hexdigest())

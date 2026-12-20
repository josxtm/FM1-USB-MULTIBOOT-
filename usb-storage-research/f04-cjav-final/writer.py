"""Generate fixed pi32v2 programs with the pinned F03 assembler and IRQ handler."""
import hashlib
from pathlib import Path
import sys

base = Path('media/AUD005-A.img').read_bytes()
assert hashlib.sha256(base).hexdigest() == '830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707'
src = Path('guest.py').read_text()
prefix = src[:src.index('# Remount from')]
suffix = src[src.index("label('fail')"):]
body = """
read = kind == 'read'
lba = 1091 if kind == 'outside' else 1089
blocks = 1 if kind == 'bad' else 2
cmd = struct.pack('<4sIIBBB', b'USBC', 73, 1024, 128 if read else 0, 0, 10)
cmd += struct.pack('>BBIBHB6x', 40 if read else 42, 0, lba, 0, blocks, 0)
sie(14, 1)
put(RAM+128, cmd)
write(USB+12, 31)
sie(17, 1)
service()
if kind in ('bad','outside','denied'):
    require_ok(17, 32)
else:
    require_ok(17, 0)
    if not read:
        for i in range(7 if kind=='short' else 16):
            put(RAM+128, data[64*i:64*i+64])
            write(USB+12, 64)
            sie(17, 1)
            service()
            require_ok(17, 0)
    if kind=='short':
        write(USB,0)
    elif kind!='early':
        sie(14, 2)
        if read:
            for i in range(16):
                write(USB+40, OUT+64*i)
                sie(20,32)
                service()
                require_ok(20,1)
                require_ok(22,64)
                sie(20,16)
        write(USB+40,RAM+256)
        sie(20,32)
        service()
        require_ok(20,1)
        require_ok(22,13)
        sie(20,16)
        for offset,n in [(0,0x53425355),(4,73),(8,0),(12,0)]:
            load(RAM+256+offset)
            if offset==12:
                const(2,2,'&',255)
            check(2,'!=',n)
        write(META+20,73)
        if kind=='reset':
            write(USB,0)
write(META+16,1)
jump('success')
"""
ex = Path('crates/fm1-soc/examples')
table = []
for mode in ('poll','irq'):
    for kind in ('write','write2','read','denied','bad','outside','short','reset','early'):
        data = bytearray(base[1089*512:1091*512])
        for i in range(44,558):
            data[i] ^= 0x55 if kind == 'write2' else 0xff
        sys.argv[1:] = [mode]
        exec(prefix+body+suffix,dict(kind=kind,data=data))
        name = f'f04-{kind}-{mode}.bin'
        code = Path('guest.bin').read_bytes()
        (ex/name).write_bytes(code)
        print(name,hashlib.sha256(code).hexdigest())
        table.append(f'(include_bytes!("{name}") as &[u8], {Path("main.len").read_text()})')
(ex/'programs.inc').write_text('[' + ',\n'.join(table) + ']')

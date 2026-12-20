"""Supervisor oracle. Decode guest bus records independently of the R11 backend."""
import hashlib
import json
import struct
from pathlib import Path


def sha(b):
    return hashlib.sha256(b).hexdigest()


def oracle():
    base = Path('media/AUD005-A.img').read_bytes()
    assert sha(base) == '830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707'
    meta = json.loads(Path('media/fixtures.json').read_bytes())[0]['files'][0]
    assert meta['lbas'] == [1089,1090] and meta['wav_bytes'] == 558
    start = meta['lbas'][0]*512
    assert sha(base[start:start+558]) == meta['wav_sha256']
    result = []
    for mask in (0,255,85):
        view = bytearray(base)
        view[start+44:start+558] = base[start+44:start+558].translate(
            bytes(n ^ mask for n in range(256)))
        sectors = bytes(view[start:start+1024])
        result.append((sectors, sha(sectors), sha(sectors[:558]), sha(view)))
    return result


def decode(raw, profile, expected):
    transfers, reads, receipts = [], [], []
    for line in raw.decode().splitlines():
        p = line.split()
        if line.startswith('BOOT '):
            assert p[1] == ('OLD' if profile < 2 else 'NEW')
        if line.startswith('CPU '):
            assert int(p[1]) < 50000 and 0x02000120 <= int(p[2][3:],16) < 0x0200a000
            assert p[3:6] in (['MMIO','11804=1101','EP1'], ['MMIO','11804=1420','EP2'])
            transfers.append((p[5], int(p[-2],16), bytes.fromhex(p[-1])))
        if line.startswith('END '):
            assert (int(p[3][4:]) > 0) == bool(profile & 1)
            mode = int(p[1][5:])
            ep, ptr, cbw = transfers.pop(0)
            assert (ep,ptr) == ('EP1',0x1c00080)
            assert cbw == (struct.pack('<4sIIBBB', b'USBC',73,1024,128 if mode==3 else 0,0,10)
                           + struct.pack('>BBIBHB6x',40 if mode==3 else 42,0,
                                         1091 if mode==5 else 1089,0,1 if mode==4 else 2,0))
            if mode not in (0,2,4,5,11):
                assert transfers.pop() == ('EP2',0x1c00100,b'USBSI'+bytes(8))
            count = 0 if mode in (0,4,5) else 7 if mode==2 else 16
            assert len(transfers) == count
            for i,(ep,addr,data) in enumerate(transfers):
                assert (ep,addr) == (('EP2',0x1c01000+i*64) if mode==3 else ('EP1',0x1c00080))
                assert len(data)==64
            data = b''.join(t[2] for t in transfers)
            if mode==3:
                reads.append(data)
            else:
                assert data == expected[2 if mode in (13,14) else 1][0][:count*64]
            transfers.clear()
        if line.startswith('READ10 '):
            buf = reads.pop(0)
            assert (buf,p[1],p[3],p[5]) in expected
        if line.startswith('DURABLE '):
            r = json.loads(line.split(' ',2)[2])
            assert r['view'] == expected[r['generation']][3]
            receipts.append(r)
        if line.startswith('RECOVER '):
            rs = json.loads(line[line.index('{'):])
            assert len(rs) == int(p[1])
            for tx,r in rs.items():
                assert tx == r['tx'] and r['view'] == expected[r['generation']][3]
    assert not transfers and not reads
    return receipts

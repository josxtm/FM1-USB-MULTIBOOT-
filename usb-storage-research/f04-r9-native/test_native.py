"""Cross-check native frames against exact AUD-008 vectors and the Python store."""
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

hardened = Path(os.environ['F04_HARDENING_DIR']).resolve()
sys.path[:0] = [str(hardened), str(hardened.parent/'f04-r8')]
from test_hardening import BASE, C, CHANGES, TX, VECTORS, begin, open_store, read_view

NATIVE = os.environ['F04_NATIVE_BIN']


def frame(op, data=b''):
    return struct.pack('<BH',op,len(data))+data


def cbw(lba, length, *, opcode=42, flags=0, count=None):
    if count is None:
        count = length//512
    cdb = struct.pack('>BBIBHB',opcode,0,lba,0,count,0).ljust(16,b'\0')
    return frame(1,struct.pack('<4sIIBBB16s',b'USBC',17,length,flags,0,10,cdb))


def command(lba, data):
    return cbw(lba,len(data)) + b''.join(frame(2,data[i:i+64])
        for i in range(0,len(data),64)) + frame(3)


def run(wire):
    return subprocess.run([NATIVE], input=wire, capture_output=True, timeout=5)


def results(raw):
    while raw:
        signature, tag, residue, status, lba, length = struct.unpack_from('<4sIIBIH',raw)
        if len(raw)<19+length:
            raise ValueError('truncated response')
        yield (signature,tag,residue,status), lba, raw[19:19+length]
        raw = raw[19+length:]


class Native(unittest.TestCase):
    def test_exact_native_data_into_hardened_durable_store(self):
        wire = b''.join(command(lba,data) for lba,data in CHANGES.items())
        response = run(wire)
        self.assertEqual(response.returncode,0,response.stderr)
        decoded = list(results(response.stdout))
        self.assertEqual(len(decoded),14)
        staged = {}
        with tempfile.TemporaryDirectory() as temp:
            with open_store(temp,create=True) as store:
                session = begin(store)
                for csw,lba,data in decoded:
                    self.assertEqual(csw,(b'USBS',17,0,0))
                    staged[lba] = data
                    session.commit(session.token,[(lba,data)])
                self.assertEqual(staged,CHANGES)
                self.assertIsNone(store.receipt(TX))
                self.assertEqual(store.image,BASE)
                receipt = session.publish()
                self.assertEqual(receipt['view'],C)
                read_view(store.image,VECTORS)
            with open_store(temp) as store:
                self.assertEqual(store.receipt(TX),receipt)
        print(json.dumps({'native_csw_count':14,'view':C,'receipt':receipt},sort_keys=True))

    def test_opcode_range_count_and_length_fail_csw(self):
        for wire,size in [(cbw(0,512,opcode=0x28),512),(cbw(67584,512),512),
                          (cbw(0,8704),8704),(cbw(0,511,count=1),511),
                          (cbw(0,512,count=0),512)]:
            with self.subTest(wire=wire.hex()):
                result = run(wire+frame(3))
                self.assertEqual(result.returncode,0)
                self.assertEqual(list(results(result.stdout)),[((b'USBS',17,size,1),0,b'')])

    def test_short_extra_bad_direction_and_truncated_frame(self):
        for wire in (cbw(0,512)+frame(3), cbw(0,512)+frame(2,b'X'*65),
                     cbw(0,512,flags=128), b'\x01\x1f\0bad',
                     cbw(0,512)+frame(2,b'X'*64),
                     cbw(0,512)+frame(2,b'X'*64)*8+frame(2,b'X')):
            with self.subTest(size=len(wire)):
                result = run(wire)
                self.assertNotEqual(result.returncode,0)
                self.assertEqual(result.stdout,b'')

    def test_reset_discards_partial_data_and_tag_can_repeat(self):
        data = b'Q'*512
        result = run(cbw(1,512)+frame(2,b'X'*64)+frame(4)+command(2,data))
        self.assertEqual(result.returncode,0)
        self.assertEqual(list(results(result.stdout)),[((b'USBS',17,0,0),2,data)])

    def test_native_wire_budgets(self):
        for wire in (frame(4)*513, command(0,b'X'*8192)*4):
            result = run(wire)
            self.assertNotEqual(result.returncode,0)
            self.assertRegex(result.stderr,b'budget')


if __name__ == '__main__':
    unittest.main()

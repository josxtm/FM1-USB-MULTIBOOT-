"""Synthetic, in-memory block journal. Not a real USB or disk writer."""
import hashlib
import struct
import unittest

SECTOR = 512
MAX_BLOCKS = 16
HEADER = struct.Struct('<4sIII')
MAGIC = b'F04J'


def digest(data):
    return hashlib.sha256(data).digest()


class Invalid(Exception):
    pass


class PowerCut(Exception):
    pass


class Overlay:
    def __init__(self, base, journal=b''):
        if type(base) is not bytes or not base or len(base) % SECTOR or len(base) // SECTOR > 0xffffffff:
            raise Invalid('base geometry/type')
        self.base = base
        self.identity = digest(base)
        self.blocks = len(base) // SECTOR
        self.durable = bytes(journal)
        self.image = bytearray(base)
        self.seq = 0
        self.token = object()
        self.online = True
        self.replay()

    def bounds(self, lba, count):
        if type(lba) is not int or type(count) is not int or not 1 <= count <= MAX_BLOCKS or not 0 <= lba <= self.blocks - count:
            raise Invalid('range')
        return lba * SECTOR, count * SECTOR

    def replay(self):
        pos = 0
        while pos < len(self.durable):
            if len(self.durable) - pos < HEADER.size:
                break
            magic, seq, lba, count = HEADER.unpack_from(self.durable, pos)
            if magic != MAGIC or seq != self.seq + 1:
                raise Invalid('journal header')
            start, size = self.bounds(lba, count)
            end = pos + HEADER.size + size + 32
            if end > len(self.durable):
                break
            body = self.durable[pos:end-32]
            if digest(self.identity + body) != self.durable[end-32:end]:
                raise Invalid('journal integrity/base identity')
            self.image[start:start+size] = body[HEADER.size:]
            self.seq = seq
            pos = end
        self.durable = self.durable[:pos]

    def check(self, token):
        if not self.online or token is not self.token:
            raise Invalid('stale or offline session')

    def read(self, token, lba, count):
        self.check(token)
        start, size = self.bounds(lba, count)
        return bytes(self.image[start:start+size])

    def write(self, token, lba, data, cut=None):
        self.check(token)
        if type(data) is not bytes or len(data) % SECTOR:
            raise Invalid('payload')
        start, size = self.bounds(lba, len(data)//SECTOR)
        if self.seq == 0xffffffff:
            raise Invalid('sequence exhausted')
        body = HEADER.pack(MAGIC, self.seq+1, lba, size//SECTOR) + data
        record = body + digest(self.identity + body)
        if cut is not None:
            if type(cut) is not int or not 0 <= cut <= len(record):
                raise Invalid('cut offset')
            self.durable += record[:cut]
            self.online = False
            raise PowerCut('simulated interruption before acknowledgement')
        self.durable += record
        self.image[start:start+size] = data
        self.seq += 1

    def disconnect(self):
        self.online = False


class Tests(unittest.TestCase):
    def setUp(self):
        self.base = bytes((i*13+7)%256 for i in range(32*SECTOR))
        self.m = Overlay(self.base)
        self.data = b'X'*SECTOR + b'Y'*SECTOR

    def test_write_and_read(self):
        self.m.write(self.m.token, 3, self.data)
        self.assertEqual(self.m.read(self.m.token, 3, 2), self.data)
        self.assertEqual(self.m.read(self.m.token, 2, 1), self.base[1024:1536])

    def test_original_unchanged(self):
        before = digest(self.base)
        self.m.write(self.m.token, 0, self.data)
        self.assertEqual(digest(self.m.base), before)
        self.assertNotEqual(digest(self.m.image), before)

    def test_replay_multiple_overlapping(self):
        self.m.write(self.m.token, 3, self.data)
        self.m.write(self.m.token, 4, b'Z'*SECTOR)
        r = Overlay(self.base, self.m.durable)
        self.assertEqual(r.image, self.m.image)
        self.assertEqual(r.seq, 2)

    def test_every_cut_offset(self):
        self.m.write(self.m.token, 1, b'P'*SECTOR)
        prior = bytes(self.m.image)
        n = HEADER.size + len(self.data) + 32
        for cut in range(n+1):
            with self.subTest(cut=cut):
                m = Overlay(self.base, self.m.durable)
                with self.assertRaises(PowerCut):
                    m.write(m.token, 3, self.data, cut=cut)
                r = Overlay(self.base, m.durable)
                expected = bytearray(prior)
                if cut == n:
                    expected[3*SECTOR:5*SECTOR] = self.data
                self.assertEqual(r.image, expected)
                self.assertEqual(r.seq, 2 if cut == n else 1)

    def test_retry_after_recovery(self):
        with self.assertRaises(PowerCut):
            self.m.write(self.m.token, 3, self.data, cut=100)
        r = Overlay(self.base, self.m.durable)
        r.write(r.token, 3, self.data)
        self.assertEqual(Overlay(self.base, r.durable).image, r.image)

    def test_stale_session(self):
        self.m.disconnect()
        with self.assertRaises(Invalid): self.m.write(self.m.token, 0, self.data)
        r = Overlay(self.base)
        with self.assertRaises(Invalid): r.write(self.m.token, 0, self.data)

    def test_out_of_bounds(self):
        for lba in (-1, 31, 32, 0xffffffff, True):
            with self.assertRaises(Invalid): self.m.write(self.m.token, lba, self.data)
        self.assertEqual(self.m.durable, b'')

    def test_payload_limits(self):
        for data in (b'', b'x', b'x'*(17*SECTOR), bytearray(SECTOR)):
            with self.assertRaises(Invalid): self.m.write(self.m.token, 0, data)
        self.assertEqual(self.m.durable, b'')

    def test_maximum_transfer(self):
        data = b'Q'*(16*SECTOR)
        self.m.write(self.m.token, 16, data)
        self.assertEqual(self.m.read(self.m.token, 16, 16), data)

    def test_corruption(self):
        self.m.write(self.m.token, 3, self.data)
        for pos in (0, HEADER.size, len(self.m.durable)-1):
            j = bytearray(self.m.durable); j[pos] ^= 1
            with self.assertRaises(Invalid): Overlay(self.base, j)

    def test_wrong_base_same_size(self):
        self.m.write(self.m.token, 3, self.data)
        with self.assertRaises(Invalid): Overlay(b'B'*len(self.base), self.m.durable)

    def test_duplicate_record(self):
        self.m.write(self.m.token, 3, self.data)
        with self.assertRaises(Invalid): Overlay(self.base, self.m.durable*2)

    def test_invalid_cut(self):
        for cut in (-1, 2000, True):
            with self.assertRaises(Invalid): self.m.write(self.m.token, 3, self.data, cut=cut)
        self.assertEqual(self.m.durable, b'')

    def test_bad_geometry(self):
        for base in (b'', b'x', bytearray(SECTOR)):
            with self.assertRaises(Invalid): Overlay(base)


if __name__ == '__main__':
    unittest.main()

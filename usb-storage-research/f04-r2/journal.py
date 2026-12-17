"""F04-R2: private temporary directory, single writer, synthetic block medium."""
import hashlib
import os
import struct
from pathlib import Path

SECTOR = 512
LIMIT = 1024 * 1024
H = struct.Struct('<4sIII')
M = struct.Struct('<4s32sII32s')


def sha(b):
    return hashlib.sha256(b).digest()


class Invalid(Exception): pass


def syncdir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class Journal:
    def __init__(self, path, base, create=False):
        if type(base) is not bytes or not base or len(base) % SECTOR or len(base) > 16*LIMIT:
            raise Invalid('base')
        self.path = Path(path)
        self.base, self.identity = base, sha(base)
        self.log = self.path / 'blocks.log'
        self.mark = self.path / 'committed'
        self.tmp = self.path / 'committed.tmp'
        self.online = False
        self.token = object()
        if create:
            self.path.mkdir(mode=0o700)  # refuses existing directories
            with self.log.open('xb') as f:
                f.flush(); os.fsync(f.fileno())
            self.publish(b'', 0)
        if self.mark.stat().st_size != M.size + 32 or self.log.stat().st_size > LIMIT:
            raise Invalid('file size')
        raw = self.mark.read_bytes()
        body = raw[:-32]
        if sha(body) != raw[-32:]:
            raise Invalid('watermark checksum')
        magic, identity, n, seq, expected = M.unpack(body)
        if magic != b'F04M' or identity != self.identity or n > LIMIT:
            raise Invalid('watermark identity')
        journal = self.log.read_bytes()
        if n > len(journal) or sha(journal[:n]) != expected:
            raise Invalid('committed prefix lost or corrupt')
        self.prefix = journal[:n]
        self.image = bytearray(base)
        pos = self.seq = 0
        while pos < n:
            if n-pos < H.size:
                raise Invalid('header truncated')
            magic, index, lba, count = H.unpack_from(self.prefix, pos)
            start, size = self.bounds(lba, count)
            end = pos + H.size + size + 32
            if magic != b'F04J' or index != self.seq+1 or end > n:
                raise Invalid('record')
            body = self.prefix[pos:end-32]
            if sha(self.identity+body) != self.prefix[end-32:end]:
                raise Invalid('record checksum')
            self.image[start:start+size] = body[H.size:]
            self.seq = index
            pos = end
        if self.seq != seq:
            raise Invalid('sequence')
        if len(journal) != n:
            with self.log.open('r+b') as f:
                f.truncate(n); f.flush(); os.fsync(f.fileno())
        if self.tmp.exists():
            self.tmp.unlink(); syncdir(self.path)
        self.online = True

    def bounds(self, lba, count):
        if type(lba) is not int or type(count) is not int or not 1 <= count <= 16 or not 0 <= lba <= len(self.base)//SECTOR-count:
            raise Invalid('range')
        return lba*SECTOR, count*SECTOR

    def publish(self, prefix, seq, crash=lambda stage: None):
        body = M.pack(b'F04M', self.identity, len(prefix), seq, sha(prefix))
        with self.tmp.open('xb') as f:
            f.write(body+sha(body)); f.flush(); os.fsync(f.fileno())
        crash('marker_synced')
        os.replace(self.tmp, self.mark)
        crash('marker_replaced')
        syncdir(self.path)
        crash('directory_synced')

    def check(self, token):
        if not self.online or token is not self.token:
            raise Invalid('session')

    def read(self, token, lba, count):
        self.check(token)
        start, size = self.bounds(lba, count)
        return bytes(self.image[start:start+size])

    def write(self, token, lba, data, crash=lambda stage: None, prefix_cut=None):
        self.check(token)
        if type(data) is not bytes or len(data)%SECTOR:
            raise Invalid('payload')
        start, size = self.bounds(lba, len(data)//SECTOR)
        body = H.pack(b'F04J', self.seq+1, lba, size//SECTOR)+data
        record = body+sha(self.identity+body)
        if len(self.prefix)+len(record) > LIMIT:
            raise Invalid('journal full')
        if prefix_cut is not None and (type(prefix_cut) is not int or not 0 <= prefix_cut <= len(record)):
            raise Invalid('cut')
        self.online = False  # any error after this point requires reopen
        with self.log.open('ab') as f:
            f.write(record if prefix_cut is None else record[:prefix_cut]); f.flush(); os.fsync(f.fileno())
        crash('log_synced')
        if prefix_cut is not None:
            raise Invalid('injected partial append')
        prefix = self.prefix+record
        self.publish(prefix, self.seq+1, crash)
        self.prefix = prefix
        self.seq += 1
        self.image[start:start+size] = data
        self.online = True

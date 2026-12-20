"""One protected synthetic medium per provisioned directory, one writer lease."""
import fcntl
import hashlib
import json
import os
import re
import stat
import threading
import time

from bot_write import Bot
from fat32 import Approval, SECTOR, TOTAL, validate

PROFILE = 'f04-r9-synthetic-fat32-rw-v2'
B = SECTOR
CAP = 1024 * 1024
MAX_TX = 64
MAX_OPS = 512
MAX_BYTES = 24576
MAX_SECONDS = 10
BASE_PIN = '830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707'


class Invalid(ValueError):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def hexid(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}', value) is not None


def plan(image, changes):
    if not 1 <= len(changes) <= 32:
        raise Invalid('sector count')
    for lba, raw in changes.items():
        if type(lba) is not int or not 0 <= lba < TOTAL or type(raw) is not bytes or len(raw) != B:
            raise Invalid('sector')
    pairs = sorted(changes.items())
    # One full immutable bytes result. Gaps are memoryviews, not full copies.
    parts, rows, cursor = [], [], 0
    source = memoryview(image)
    for lba, raw in pairs:
        parts.extend((source[cursor:lba*B], raw))
        rows.append([lba, raw.hex()])
        cursor = (lba+1)*B
    parts.append(source[cursor:])
    return b''.join(parts), rows, sha(canon(rows))


class Store:
    def __init__(self, path, base, *, profile, create=False, expected_checkpoint=None):
        if profile != PROFILE:
            raise Invalid('explicit F04 RW profile required')
        if type(base) is not bytes or len(base) != TOTAL*B or sha(base) != BASE_PIN:
            raise Invalid('synthetic base pin')
        self.base = self.image = base
        self.view_sha = BASE_PIN
        self.fd = None
        self.active = None
        self.records, self.receipts = [], {}
        self.owner = (os.getpid(), threading.get_ident())
        try:
            self.fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            info = os.fstat(self.fd)
            if info.st_uid != os.geteuid() or info.st_mode & 0o077:
                raise Invalid('private state directory required')
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            entries = set(os.listdir(self.fd))
            if entries - {'state', 'pending'}:
                raise Invalid('unexpected directory entries')
            if create:
                if entries or expected_checkpoint is not None:
                    raise Invalid('fresh directory required')
                validate(base)
                self._save([])
            self._load()
            if expected_checkpoint is not None:
                if (type(expected_checkpoint) is not tuple or len(expected_checkpoint) != 2 or
                        type(expected_checkpoint[0]) is not int or
                        not 0 <= expected_checkpoint[0] <= len(self.records) or
                        self.prefix(expected_checkpoint[0]) != expected_checkpoint[1]):
                    raise Invalid('external checkpoint mismatch')
            if 'pending' in entries:
                os.unlink('pending', dir_fd=self.fd)
            os.fsync(self.fd)
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def check(self):
        if self.fd is None or self.owner != (os.getpid(), threading.get_ident()):
            raise Invalid('closed or foreign owner')

    def close(self):
        if self.fd is not None:
            self.check()
            if self.active is not None:
                self.active.abort()
            os.close(self.fd)
            self.fd = None

    def prefix(self, generation):
        return self.records[generation-1]['prefix'] if generation else BASE_PIN

    def _save(self, records):
        body = canon({'base': BASE_PIN, 'profile': PROFILE, 'records': records})
        raw = body + b'\n' + sha(body).encode('ascii')
        if len(raw) > CAP:
            raise Invalid('journal capacity')
        fd = os.open('pending', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=self.fd)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace('pending', 'state', src_dir_fd=self.fd, dst_dir_fd=self.fd)
        os.fsync(self.fd)

    def _load(self):
        fd = os.open('state', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
                    info.st_uid != os.geteuid() or info.st_mode & 0o077 or info.st_size > CAP):
                raise Invalid('journal file')
            body, sep, digest = stream.read(CAP+1).rpartition(b'\n')
        if not sep or sha(body).encode('ascii') != digest:
            raise Invalid('journal checksum')
        try:
            value = json.loads(body)
            if (set(value) != {'base','profile','records'} or canon(value) != body or
                    value['base'] != BASE_PIN or value['profile'] != PROFILE or
                    type(value['records']) is not list or len(value['records']) > MAX_TX):
                raise Invalid('journal identity')
            validate(self.base)
            for record in value['records']:
                tx = record['tx']
                if not hexid(tx) or tx in self.receipts:
                    raise Invalid('transaction history')
                changes = {lba: bytes.fromhex(raw) for lba, raw in record['changes']}
                view, rows, changes_sha = plan(self.image, changes)
                approval = validate(view)
                expected = self._record(tx, rows, changes_sha, approval.view_sha256)
                if canon(record) != canon(expected):
                    raise Invalid('record identity')
                self._accept(record, view)
        except (ValueError, KeyError, TypeError, RecursionError, OverflowError) as error:
            raise Invalid('journal history') from error

    def _record(self, tx, rows, changes_sha, view_sha):
        generation = len(self.records)
        record = dict(tx=tx, seq=generation+1, previous=self.prefix(generation),
                      before=self.view_sha, changes=rows, plan=changes_sha, after=view_sha)
        return dict(record, prefix=sha(canon(record)))

    def _accept(self, record, view):
        self.records.append(record)
        self.image, self.view_sha = view, record['after']
        self.receipts[record['tx']] = dict(
            state='COMMITTED', profile=PROFILE, base=BASE_PIN, tx=record['tx'],
            generation=record['seq'], sequence=record['seq'], view=record['after'],
            plan=record['plan'], prefix=record['prefix'])

    def receipt(self, tx):
        self.check()
        if not hexid(tx):
            raise Invalid('transaction identity')
        receipt = self.receipts.get(tx)
        return dict(receipt) if receipt else None

    def reset(self):
        self.check()
        if self.active is not None:
            self.active.abort()

    def disconnect(self):
        self.close()

    def begin(self, tx, expected_generation, expected_view, expected_plan):
        self.check()
        if (self.active is not None or len(self.records) >= MAX_TX or
                not all(hexid(p) for p in (tx, expected_view, expected_plan)) or
                tx in self.receipts or type(expected_generation) is not int or expected_generation != len(self.records)):
            raise Invalid('transaction unavailable or stale generation')
        self.active = Session(self, tx, expected_view, expected_plan)
        return self.active

    def _commit(self, session):
        session.check(session.token)
        view, rows, changes_sha = plan(self.image, session.pending)
        approval = validate(view)
        if (type(approval) is not Approval or
                (approval.view_sha256, changes_sha) != (session.expected_view, session.expected_plan)):
            raise Invalid('view and plan approval required')
        session.check(session.token)
        record = self._record(session.tx, rows, changes_sha, approval.view_sha256)
        try:
            self._save(self.records + [record])
        except BaseException:
            # Close the lease. Reopen and reconcile the transaction before retry.
            self.close()
            raise
        self._accept(record, view)
        return self.receipt(session.tx)


class Session:
    def __init__(self, store, tx, expected_view, expected_plan):
        self.store, self.base, self.tx = store, store.base, tx
        self.seq = len(store.records)
        self.expected_view, self.expected_plan = expected_view, expected_plan
        self.pending, self.token = {}, object()
        self.ops = self.nbytes = 0
        self.deadline = time.monotonic() + MAX_SECONDS
        self.bot = Bot(self, True)

    def check(self, token):
        self.store.check()
        if (token is not self.token or self.store.active is not self or
                self.seq != len(self.store.records)):
            raise Invalid('stale session')
        if time.monotonic() >= self.deadline:
            raise Invalid('time budget')

    def commit(self, token, changes, **kwargs):
        self.check(token)
        if kwargs:
            raise Invalid('staging only')
        updated = dict(self.pending)
        for lba, data in changes:
            if (type(lba) is not int or type(data) is not bytes or not 1 <= len(data) <= 16*B or
                    len(data) % B or not 0 <= lba <= TOTAL-len(data)//B):
                raise Invalid('payload')
            for index in range(len(data)//B):
                updated[lba+index] = data[index*B:(index+1)*B]
        if len(updated) > 32:
            raise Invalid('sector budget')
        self.pending = updated

    def transfer(self, operation, data=None):
        self.store.check()
        try:
            self.check(self.token)
            self.ops += 1
            self.nbytes += len(data) if type(data) is bytes else 0
            if self.ops > MAX_OPS or self.nbytes > MAX_BYTES:
                raise Invalid('operation or byte budget')
            bot = self.bot
            if operation == 'cbw':
                return bot.cbw(bot.g, data)
            if operation == 'out':
                return bot.out(bot.g, data)
            if operation == 'csw' and data is None:
                result = bot.csw(bot.g)
                if result[-1]:
                    self.abort()
                return result
            raise Invalid('operation')
        except BaseException:
            self.abort()
            raise

    def publish(self):
        self.store.check()
        try:
            self.check(self.token)
            if self.bot.state != 'idle':
                raise Invalid('incomplete BOT')
            return self.store._commit(self)
        finally:
            self.abort()

    def abort(self):
        if self.store.owner != (os.getpid(), threading.get_ident()):
            raise Invalid('foreign owner')
        self.pending.clear()
        self.bot.writer.detach()
        self.bot.writer.journal = None
        if self.store.active is self:
            self.store.active = None

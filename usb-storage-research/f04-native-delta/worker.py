"""One Linux synthetic attempt. No external path, CDB or profile input."""
import ctypes as C
import errno
import fcntl
import json
import os
import resource
import struct
import sys
import time
from pathlib import Path

from guarded import CAP, PROFILE, Invalid, Store, canon, plan, sha

PIN = '830a69797ca8929187e444267821e115ba38144e046a0a70321789c7759ce707'
TX = sha(b'F04-CJOS:A:TONEA:invert-samples:1')
HEAD = struct.Struct('<BI64s')
SLOT = CAP - 4096
HOOK = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p, C.c_size_t, C.c_void_p)


def require(ok, msg):
    if not ok:
        raise Invalid(msg)


class Slots(Store):
    """Reuse R9 replay, plan approvals, BOT, transaction and receipt semantics."""
    def __init__(self, base, *, profile, create=False, crash=None):
        require(profile == PROFILE and sha(base) == PIN, 'identity')
        self.base = self.image = base
        self.identity = PIN
        self.active = None
        self.records, self.receipts = [], {}
        self.crash = crash
        self.fd = os.open('/disk/state', os.O_RDWR | os.O_NOFOLLOW)
        try:
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            size = os.fstat(self.fd).st_size
            require(size <= 2 * CAP, 'oversize')
            if create:
                require(size == 0, 'not empty')
                self.slot = 1
                self._save([])
            self.slot, length, seal = HEAD.unpack(os.pread(self.fd, HEAD.size, 0))
            require(self.slot in (0, 1) and 0 < length <= SLOT, 'selector')
            data = os.pread(self.fd, length, 4096 + self.slot * CAP)
            require(len(data) == length and self.seal(self.slot, data) == seal, 'slot')
            self.replay(data)
        except BaseException:
            self.close()
            raise

    @staticmethod
    def seal(index, raw):
        return sha(bytes([index]) + raw).encode()

    def _save(self, records):
        body = canon(dict(base=self.identity, profile=PROFILE, records=records))
        raw = body + b'\n' + sha(body).encode()
        require(len(raw) <= SLOT, 'capacity')
        idx = 1 - self.slot
        head = HEAD.pack(idx, len(raw), self.seal(idx, raw))
        require(os.pwrite(self.fd, raw, 4096 + idx * CAP) == len(raw), 'short slot')
        os.fsync(self.fd)
        if self.crash == 'before':
            os._exit(71)
        require(os.pwrite(self.fd, head, 0) == len(head), 'short selector')
        os.fsync(self.fd)
        if self.crash == 'after':
            os._exit(72)
        self.slot = idx


def transport(lib, image, data, mode, tx=None):
    seen = []

    @HOOK
    def stage(c, p, n, result):
        try:
            cbw = C.string_at(c, 31)
            payload = C.string_at(p, n)
            tx.transfer('cbw', cbw)
            for i in range(0, n, 64):
                tx.transfer('out', payload[i:i+64])
            csw = tx.transfer('csw')
            C.memmove(result, csw, 13)
            seen.append((cbw.hex(), sha(payload), csw.hex()))
            return 0
        except BaseException:
            return -1

    rc = lib.exercise_f04(image, data, mode, stage)
    require(rc == (1, 0, 2, 0, 2, 1, 3, 3, 3)[mode], ('native', mode, rc))
    require(len(seen) == int(mode in (1, 6, 7, 8)), 'unexpected staging')
    return seen


def probes(name):
    if name == 'cpu':
        while True:
            pass
    if name == 'wall':
        time.sleep(60)
        raise Invalid('deadline')
    if name == 'limits':
        try:
            bytearray(2 * CAP * 1024)
        except MemoryError:
            pass
        else:
            raise Invalid('AS')
        fd = os.open('/disk/state', os.O_RDWR)
        require(os.pwrite(fd, b'x', 2 * CAP - 1) == 1, 'last byte')
        try:
            os.pwrite(fd, b'x', 2 * CAP)
        except OSError as e:
            require(e.errno == errno.EFBIG, e)
        else:
            raise Invalid('FSIZE')
        try:
            os.posix_fallocate(fd, 0, CAP)
        except PermissionError:
            pass
        else:
            raise Invalid('preallocation allowed')
        os.close(fd)
        try:
            os.open('/disk/extra', os.O_CREAT | os.O_WRONLY, 0o600)
        except OSError as e:
            require(e.errno in (errno.EROFS, errno.EPERM, errno.EACCES), e)
        else:
            raise Invalid('global')
        try:
            pid = os.fork()
        except PermissionError:
            pass
        else:
            if not pid:
                os._exit(99)
            raise Invalid('fork')
        print('AS MemoryError, FSIZE EFBIG, extra file denied, fork EPERM',
              [resource.getrlimit(x) for x in (resource.RLIMIT_AS, resource.RLIMIT_CPU,
               resource.RLIMIT_FSIZE, resource.RLIMIT_NOFILE, resource.RLIMIT_CORE)])
        return True
    return False


def harden():
    # Supplement the pinned F03 filter: no allocation beyond EOF via KEEP_SIZE,
    # extended attributes, anonymous writable files or alternate executable.
    lib = C.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype = C.c_void_p
    ctx = C.c_void_p(lib.seccomp_init(0x7fff0000))
    require(ctx.value, 'seccomp')
    try:
        for name in ('fallocate memfd_create setxattr lsetxattr fsetxattr ioctl '
                     'execve execveat shmget').split():
            nr = lib.seccomp_syscall_resolve_name(name.encode())
            require(nr >= 0 and lib.seccomp_rule_add(ctx, 0x50001, nr, 0) == 0, name)
        require(lib.seccomp_load(ctx) == 0, 'filter load')
    finally:
        lib.seccomp_release(ctx)


def main(name):
    harden()
    if probes(name):
        return
    lib = C.CDLL('/bridge.so')
    lib.exercise_f04.argtypes = [C.c_char_p, C.c_char_p, C.c_uint, HOOK]
    base = Path('/base').read_bytes()
    require(sha(base) == PIN, 'AUD-005 A')
    start = 1089 * 512
    data = bytearray(base[start:start+1024])
    # Invert only the PCM payload, keeping the WAV header and slack unchanged.
    for i in range(44, 558):
        data[i] ^= 255
    data = bytes(data)
    expected, _, ph = plan(base, {1089: data[:512], 1090: data[512:]})
    if name == 'enospc':
        Path('/disk/state').touch(exist_ok=False)
        with Slots(base, profile=PROFILE, create=True):
            pass
    with Slots(base, profile=PROFILE, create=name == 'init', crash=name) as s:
        if name in ('init', 'empty', 'recover'):
            r = s.receipt(TX)
            require(bool(r) == (name == 'recover'), 'unexpected receipt')
            require(s.image == (expected if r else base), 'view')
            transport(lib, s.image, data if r else base[start:start+1024], 3)
            if r:
                try:
                    s.begin(TX, sha(expected), ph)
                except Invalid:
                    pass
                else:
                    raise Invalid('duplicate')
            print('READ10', sha(s.image), json.dumps(r, sort_keys=True))
            return
        t = s.begin(TX, sha(expected), ph)
        mode = {'ro': 0, 'unplug': 2, 'reset': 4, 'invalid': 5, 'post-unplug': 6, 'post-reset': 7, 'post-abort': 8}.get(name, 1)
        packets = transport(lib, s.image, data, mode, t)
        if mode in (6, 7, 8):
            require(len(packets) == 1 and not s.receipt(TX), "staged only")
            t.abort()
            try:
                t.publish()
            except Invalid:
                pass
            else:
                raise Invalid("cancelled publication accepted")
            require(s.image == base and not s.receipt(TX), "cancelled state")
            print(name, "post-CSW abort")
            return
        if mode != 1:
            require(not t.pending and not s.receipt(TX), 'unwanted stage')
            t.abort()
            print(name, 'no stage')
            return
        require(not s.receipt(TX), 'CSW not durable')
        try:
            receipt = t.publish()
        except OSError as e:
            if name != 'enospc' or e.errno != errno.ENOSPC:
                raise
            with Slots(base, profile=PROFILE) as old:
                require(old.image == base and not old.receipt(TX), 'rollback')
            print('tmpfs ENOSPC, prior generation intact')
            return
        require(name == 'commit' and s.image == expected, 'publish')
        print(json.dumps(dict(receipt=receipt, packets=packets), sort_keys=True))


if __name__ == '__main__':
    main(sys.argv[1])

"""One Linux synthetic attempt. Only the trusted supervisor selects a case and a synthetic profile."""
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
TX = [sha(f'F04-CJAV:A:TONEA:{i}'.encode()) for i in (1, 2)]
PUBLISH = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_uint64)
STRIDE = CAP // 2
HEAD = struct.Struct('<BI64s')
SLOT = STRIDE - 4096
HOOK = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p, C.c_size_t, C.c_void_p)


def require(ok, msg):
    if not ok:
        raise Invalid(msg)


class Slots(Store):
    """Reuse R11 replay, plan approvals, BOT, transaction and receipt semantics."""
    def __init__(self, base, *, profile, create=False, crash=None):
        require(profile == PROFILE and sha(base) == PIN, 'identity')
        self.base = self.image = base
        self.identity = PIN
        self.active = None
        self.records, self.receipts = [], {}
        self.crash = crash
        self.grant = None
        self.fd = os.open('/disk/state', os.O_RDWR | os.O_NOFOLLOW)
        try:
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            size = os.fstat(self.fd).st_size
            require(size <= CAP, 'oversize')
            if create:
                require(size == 0, 'not empty')
                self.slot = 1
                self._save([])
            self.slot, length, seal = HEAD.unpack(os.pread(self.fd, HEAD.size, 0))
            require(self.slot in (0, 1) and 0 < length <= SLOT, 'selector')
            data = os.pread(self.fd, length, 4096 + self.slot * STRIDE)
            require(len(data) == length and self.seal(self.slot, data) == seal, 'slot')
            self.replay(data)
            # R11 verifies the chain. Restrict its more general replay to this lab too.
            require(len(self.records) <= len(TX), 'unapproved history')
            for j, r in enumerate(self.records, 1):
                view, ph = approved(self.base, j)
                require((r['tx'], r['after'], r['plan']) == (TX[j-1], sha(view), ph),
                        'unapproved history')
            require(self.slot == len(self.records) % 2, 'generation selector')
            if not self.records and size > 4096 + length:
                # A crash while preparing generation one left an unselected tail.
                # Only discard after validating the selected, sealed empty state.
                os.ftruncate(self.fd,4096+length)
                os.fsync(self.fd)
                print('ROLLBACK unselected tail discarded',size,4096+length)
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
        if self.crash == 'pre-save':
            os._exit(70)
        persist(self.fd, 4096 + idx * STRIDE, raw)
        if self.crash == 'before':
            os._exit(71)
        persist(self.fd, 0, head)
        if self.crash == 'after':
            os._exit(72)
        self.slot = idx

    def _commit(self, tx):
        # Even a direct R11 publish() cannot bypass native acceptance.
        grant, self.grant = self.grant, None
        require(grant == (tx.token, binding(tx)), 'missing or stale permit')
        i = len(self.records) + 1
        require(i <= len(TX) and tx.tx == TX[i-1], 'unauthorized transaction')
        view, ph = approved(self.base, i)
        require((sha(view), ph) == (tx.expected_view, tx.expected_plan), 'plan not approved')
        return super()._commit(tx)


def persist(fd, offset, data):
    err = lib.persist(fd, offset, data, len(data))
    if err:
        print('RUST persist offset', offset, 'len', len(data), 'errno', err, flush=True)
        raise OSError(err, os.strerror(err))


def binding(t):
    # Unique session, replay position, pinned medium, approved immutable plan.
    return bytes.fromhex(sha(canon([PROFILE, t.nonce, t.store.identity, t.seq,
                                    t.tx, t.expected_plan, t.expected_view])))


def fat(view, data):
    reader = C.CDLL('/backend/fat.so').read_root
    reader.argtypes = [C.c_void_p, C.c_size_t, C.c_uint, C.c_char_p, C.c_void_p,
                       C.c_size_t, C.POINTER(C.c_size_t)]
    buf, n = C.create_string_buffer(4096), C.c_size_t()
    rc = reader(view, len(view), 0, b'TONEA   WAV', buf, len(buf), C.byref(n))
    require((rc, n.value, buf.raw[:n.value]) == (0, 558, data[:558]), ('FAT', rc))


def transport(s, data, mode, profile, t=None):
    seen, committed, errors = [], [], []
    if t:
        t.nonce = os.urandom(16).hex()
    key = binding(t) if t else bytes(32)

    @HOOK
    def stage(c, p, n, result):
        try:
            require(t and not seen and n == 1024, 'range')
            cbw = C.string_at(c, 31)
            payload = C.string_at(p, n)
            require(payload == data, 'wrong guest bytes')
            t.transfer('cbw', cbw)
            for i in range(0, n, 64):
                t.transfer('out', payload[i:i+64])
            csw = t.transfer('csw')
            require(csw == struct.pack('<4sIIB', b'USBS', 73, 0, 0), 'CSW')
            require(t.pending == {1089:data[:512],1090:data[512:]}, 'stage')
            require(not s.receipt(t.tx) and s.grant is None, 'premature receipt')
            C.memmove(result, csw, 13)
            seen.append(sha(payload))
            print('STAGED', seen[0], 'receipt=none', flush=True)
            return 0
        except BaseException as e:
            errors.append(e)
            return -1

    @PUBLISH
    def publish(token, generation):
        try:
            require(seen and not committed and s.active is t and not s.receipt(t.tx), 'session')
            require(C.string_at(token, 32) == key == binding(t), 'stale approval')
            require(t.bot.state == 'idle' and t.bot.g == t.bot.writer.generation, 'BOT')
            s.grant = (t.token, key)
            committed.append(t.publish())
            print('DURABLE', generation, json.dumps(committed[0], sort_keys=True), flush=True)
            return 0
        except BaseException as e:
            errors.append(e)
            return -1

    buf = C.create_string_buffer(1024)
    rc = lib.exercise_f04(s.image, buf, mode, profile, key, stage, publish)
    if errors:
        raise errors[0]
    if mode == 3:
        require(rc == 0 and not seen and buf.raw == data, 'guest READ10')
        fat(s.image, buf.raw)
        print('READ10', sha(buf.raw), 'FAT', sha(buf.raw[:558]), 'VIEW', sha(s.image))
        return
    require(len(seen) == int(mode not in (0, 2, 4, 5)), 'staging count')
    if mode in (1, 13):
        require(rc == 0 and committed == [s.receipt(t.tx)], 'receipt')
        return
    require(rc == 1 and not committed and not s.receipt(t.tx), 'unauthorized')
    try:
        t.publish()
    except Invalid as exc:
        require(str(exc) == 'missing or stale permit', exc)
    else:
        raise Invalid('gate bypass')
    require(not t.pending and s.active is None, 'retained transaction')
    print('DENIED', mode, 'direct publish refused, receipt=none')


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
        require(os.pwrite(fd, b'x', CAP - 1) == 1, 'last byte')
        try:
            os.pwrite(fd, b'x', CAP)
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
        for path in ('/base','/bridge.so','/backend/guarded.py'):
            try:
                os.close(os.open(path, os.O_WRONLY))
            except OSError as e:
                require(e.errno in (errno.EROFS,errno.EACCES,errno.EPERM), e)
            else:
                raise Invalid('writable input')
        import socket
        try:
            socket.socket()
        except PermissionError:
            pass
        else:
            raise Invalid('network')
        require(not Path('/dev').exists(), 'devices')
        print('RO inputs, socket EPERM, AS MemoryError, FSIZE EFBIG, extra file denied, fork EPERM',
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


MODES = {'ro':0, 'commit':1, 'short':2, 'invalid':4, 'outside':5,
         'post-unplug':6, 'post-reset':7, 'post-abort':8, 'reconnect':9,
         'wrong-binding':10, 'before-csw':11, 'wrong-epoch':12, 'second':13,
         'pre-save':1, 'before':1, 'after':1, 'cancel-second':14, 'wrong-plan':1, 'wrong-view':1}
START = 1089*512


def payload(base, i):
    data = bytearray(base[START:START+1024])
    for j in range(44,558):
        data[j] ^= (0,255,85)[i]
    return bytes(data)


def approved(base, i):
    data = payload(base, i)
    view, _, ph = plan(base, {1089: data[:512], 1090: data[512:]})
    return view, ph


def verify(s, i, profile):
    require(len(s.records) == len(s.receipts) == i, 'record count')
    require(s.image == approved(s.base, i)[0], 'full image')
    for j, tx in enumerate(TX, 1):
        r = s.receipt(tx)
        if j > i:
            require(r is None, 'spurious receipt')
            continue
        view, ph = approved(s.base, j)
        require((r['view'], r['plan'], r['generation'], r['base'], r['tx']) ==
                (sha(view), ph, j, PIN, tx), 'receipt')
        try:
            s.begin(tx, r['view'], ph)
        except Invalid as e:
            require(str(e) == 'transaction unavailable', e)
        else:
            raise Invalid('duplicate')
    transport(s, payload(s.base,i), 3, profile)
    print('RECOVER', i, 'duplicates rejected', json.dumps(s.receipts, sort_keys=True))


def attempt(base, name, profile):
    with Slots(base, profile=PROFILE, create=name == 'init', crash=name) as s:
        if name in ('init', 'empty', 'recover', 'both'):
            verify(s, {'recover':1,'both':2}.get(name,0), profile)
            return
        i = 2 if name in ('second','cancel-second') else 1
        require(len(s.records) == i-1, 'starting generation')
        expected, ph = approved(base, i)
        t = s.begin(TX[i-1], PIN if name == 'wrong-view' else sha(expected),
                    PIN if name == 'wrong-plan' else ph)
        try:
            transport(s, payload(base,i), MODES[name], profile, t)
        except Invalid as e:
            if name not in ('wrong-plan','wrong-view') or str(e) != 'plan not approved':
                raise
            require(not s.receipts and s.image == base, 'approval bypass')
            print('DENIED', name, str(e))
            return
        if name == 'cancel-second':
            verify(s, 1, profile)
        elif name in ('commit','second'):
            require(s.image == expected, 'publish')
        else:
            require(s.image == base and not s.receipts, 'unexpected change')


def enospc(base, profile):
    # 4-page private tmpfs. Selector and two slots use three pages.
    # Pressure is one disposable tail page in the same file.
    state = Path('/disk/state')
    attempt(base, 'init', profile)
    attempt(base, 'commit', profile)
    attempt(base, 'recover', profile)
    size = state.stat().st_size
    with state.open('r+b') as f:
        require(os.pwrite(f.fileno(), b'x', CAP-1) == 1, 'pressure')
    original = state.read_bytes()
    require(os.statvfs(state).f_bavail == 0, 'expected full tmpfs')
    try:
        attempt(base, 'second', profile)
    except OSError as e:
        require(e.errno == errno.ENOSPC, e)
    else:
        raise Invalid('no ENOSPC')
    require(state.read_bytes() == original, 'ENOSPC mutation')
    print('ENOSPC native errno=28 full file unchanged', sha(original))
    attempt(base, 'recover', profile)
    os.truncate(state, size)
    attempt(base, 'second', profile)
    attempt(base, 'both', profile)
    print('RETRY generation=2, receipts=2')


def main(name, profile):
    global lib
    harden()
    if probes(name):
        return
    lib = C.CDLL('/bridge.so')
    lib.exercise_f04.argtypes = [C.c_char_p, C.c_void_p, C.c_uint, C.c_uint,
                                C.c_char_p, HOOK, PUBLISH]
    lib.persist.argtypes = [C.c_int, C.c_uint64, C.c_char_p, C.c_size_t]
    base = Path('/base').read_bytes()
    require(sha(base) == PIN and len(base) == 34603008, 'AUD-005 A')
    if name == 'enospc':
        Path('/disk/state').touch(exist_ok=False)
        enospc(base, profile)
    else:
        attempt(base, name, profile)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))

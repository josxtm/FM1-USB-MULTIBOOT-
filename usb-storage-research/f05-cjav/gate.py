"""F05 policy for the fixed, synthetic F04 transport. Run inside the lab."""
import ctypes as C
import fcntl
import json
import os
from pathlib import Path
import resource
import stat
import struct
import sys
from types import SimpleNamespace

import worker as native
from guarded import Store, canon, sha

PROFILE_PINS = {
    'OLD': ('856014', 0, '84030cd4d7d0a256a783b56b72ea8e11b0f5f01fa23423027c51442c29485c45'),
    'NEW': ('B36014', 3, 'b945f3fe385a3eed733732d487c33fc297b3c85100024e2f06aafcc1cee24aca'),
}
NOR_BYTES = 1 << 20
MEDIA_BYTES = 34603008
GEOMETRY = (512, 1, 32, 2, 67584, 520, 2, 1072)
MEDIA = dict(bytes=MEDIA_BYTES, sector_bytes=512, sectors=67584, root_lba=1072,
             format='FAT32_SUPERFLOPPY', sha256=native.PIN)
FRAME = struct.Struct('<8sI')
MAGIC = b'FM1F05B1'


class Denied(Exception):
    """The trusted supervisor refused this operation before opening its target."""


def need(ok, reason):
    if not ok:
        raise Denied(reason)


def read(path, maximum):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        need(stat.S_ISREG(info.st_mode) and info.st_size <= maximum, 'input-type-or-size')
        data = bytearray()
        while len(data) <= info.st_size:
            block = os.read(fd, min(1 << 20, info.st_size + 1 - len(data)))
            if not block:
                break
            data.extend(block)
    finally:
        os.close(fd)
    need(len(data) == info.st_size, 'input-length')
    return bytes(data)


def object_from(data, reason):
    try:
        value = json.loads(data)
        need(type(value) is dict and canon(value) == data, reason)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Denied(reason) from exc
    return value


def observation(part):
    jedec, _, pin = PROFILE_PINS[part]
    return dict(profile=part, jedec=jedec, nor_bytes=NOR_BYTES, scope='SYNTHETIC_ONLY',
                configuration_sha256=pin)


def identify(probe):
    for part in PROFILE_PINS:
        if canon(probe) == canon(observation(part)):
            return part
    return 'UNKNOWN'


def verify_media(data):
    need(len(data) == MEDIA_BYTES, 'media-capacity')
    get = lambda fmt, offset: struct.unpack_from(fmt, data, offset)[0]
    sector, cluster, reserved, fats = (get('<H', 11), data[13], get('<H', 14), data[16])
    total, fat, root = (get('<I', off) for off in (32, 36, 44))
    root_lba = reserved + fats * fat + (root - 2) * cluster
    need((sector, cluster, reserved, fats, total, fat, root, root_lba) == GEOMETRY
         and data[510:512] == b'\x55\xaa', 'media-geometry')
    need(sha(data) == native.PIN, 'media-sha256')


def request_for(part, action, input_sha, plan, view, target):
    return dict(schema='fm1.f05.request/v1', operation=action, identity=observation(part),
                media=MEDIA, generation=1, transaction=native.TX[0], plan_sha256=plan,
                view_sha256=view, input_sha256=input_sha, target=target)


def admit(probe_raw, request_raw, expected, base, action, input_raw, target):
    part = identify(object_from(probe_raw, 'probe-manifest'))
    need(part != 'UNKNOWN', 'identity-unknown')
    need(sha(request_raw) == expected, 'authorization-sha256')
    request = object_from(request_raw, 'request-manifest')
    need(canon(request.get('identity')) == canon(observation(part)), 'profile-mismatch')
    need(canon(request.get('target')) == canon(target), 'target-identity')
    verify_media(base)
    view, plan = native.approved(base, 1)
    expected_request = request_for(part, action, sha(input_raw), plan, sha(view), target)
    need(request_raw == canon(expected_request), 'request-incompatible')
    return part, request


def load_native():
    native.lib = C.CDLL('/bridge.so')
    native.lib.exercise_f04.argtypes = [C.c_char_p, C.c_void_p, C.c_uint, C.c_uint,
                                        C.c_char_p, native.HOOK, native.PUBLISH]
    native.lib.persist.argtypes = [C.c_int, C.c_uint64, C.c_char_p, C.c_size_t]


def replay(base, state, request):
    need(len(state) >= 4096 + native.STRIDE + native.HEAD.size, 'state-format')
    slot, size, seal = native.HEAD.unpack_from(state)
    offset = 4096 + native.STRIDE
    need(slot == 1 and 0 < size <= native.SLOT and len(state) == offset + size, 'state-selector')
    data = state[offset:]
    need(native.Slots.seal(slot, data) == seal, 'state-seal')
    empty_body = canon(dict(base=native.PIN, profile=native.PROFILE, records=[]))
    empty = empty_body + b'\n' + sha(empty_body).encode()
    need(state[native.HEAD.size:4096] == bytes(4096 - native.HEAD.size)
         and state[4096:4096 + len(empty)] == empty
         and not any(state[4096 + len(empty):offset]), 'state-inactive')
    store = Store.__new__(Store)
    store.base, store.identity, store.receipts = base, native.PIN, {}
    try:
        store.replay(data)
    except (native.Invalid, TypeError, ValueError, KeyError) as exc:
        raise Denied('state-replay') from exc
    need(len(store.records) == 1 and set(store.receipts) == {request['transaction']}, 'state-history')
    receipt = store.receipts[request['transaction']]
    need((receipt['plan'], receipt['view']) == (request['plan_sha256'], request['view_sha256']),
         'state-compatibility')
    return store.image


def backup_manifest(request, state):
    return dict(schema='fm1.f05.backup/v1', identity=request['identity'], media=request['media'],
                generation=1, transaction=request['transaction'], plan_sha256=request['plan_sha256'],
                view_sha256=request['view_sha256'], state_bytes=len(state), state_sha256=sha(state))


def unpack_backup(raw, request):
    need(len(raw) >= FRAME.size, 'backup-frame')
    magic, size = FRAME.unpack_from(raw)
    end = FRAME.size + size
    need(magic == MAGIC and 0 < size <= 8192 and end < len(raw), 'backup-frame')
    header, state = raw[FRAME.size:end], raw[end:]
    manifest = object_from(header, 'backup-manifest')
    need(canon(manifest.get('identity')) == canon(request['identity']), 'backup-profile')
    need(header == canon(backup_manifest(request, state)), 'backup-integrity')
    return state


def require_fresh_target():
    info = Path('/disk/state').lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size == 0, 'target-not-empty')


def persist_fresh(payload):
    need(0 < len(payload) <= native.CAP, 'target-capacity')
    fd = os.open('/disk/state', os.O_RDWR | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        need(os.fstat(fd).st_size == 0, 'target-not-empty')
        native.persist(fd, 0, payload)
    finally:
        os.close(fd)


def exercise(action, expected):
    probe, request = (read(path, 8192) for path in ('/probe', '/request'))
    base = read('/base', MEDIA_BYTES)
    payload = read('/input', native.CAP)
    target = Path('/disk/state').lstat()
    part, approval = admit(probe, request, expected, base, action, payload,
                           [target.st_dev, target.st_ino])
    if action == 'commit':
        need(not payload, 'unexpected-commit-input')
    state = unpack_backup(payload, approval) if action == 'restore' else payload
    if action != 'commit':
        replay(base, state, approval)
    require_fresh_target()
    load_native()
    _, lane, _ = PROFILE_PINS[part]
    # The unmodified F04 bridge checks the virtual RDID before all guest I/O.
    native.transport(SimpleNamespace(image=base), native.payload(base, 0), 3, lane)
    print('ADMITTED', part, action, approval['view_sha256'], flush=True)
    if action == 'commit':
        native.attempt(base, 'init', lane)
        native.attempt(base, 'commit', lane)
        replay(base, read('/disk/state', native.CAP), approval)
    elif action == 'backup':
        header = canon(backup_manifest(approval, state))
        persist_fresh(FRAME.pack(MAGIC, len(header)) + header + state)
    else:
        persist_fresh(state)
        native.attempt(base, 'recover', lane)
        need(read('/disk/state', native.CAP) == state, 'restore-readback')
    print('VERIFIED', part, action, flush=True)


def preflight():
    native.probes('limits')
    for path in ('/probe', '/request', '/input', '/f04/worker.py', '/f05/gate.py'):
        need(os.statvfs(path).f_flag & os.ST_RDONLY, 'input-mount-rw')
    for path in ('/workspace', '/home', '/proc', '/sys', '/dev'):
        need(not Path(path).exists(), 'unexpected-mount')
    limits = [resource.getrlimit(item) for item in (resource.RLIMIT_AS, resource.RLIMIT_CPU,
              resource.RLIMIT_FSIZE, resource.RLIMIT_NOFILE, resource.RLIMIT_CORE)]
    need(limits == [(1 << 30, 1 << 30), (20, 20), (1 << 20, 1 << 20), (64, 64), (0, 0)], 'rlimits')
    need(set(os.environ) <= {'PYTHONPATH', 'LC_CTYPE', 'PWD'}
         and os.environ.get('PWD', '/') == '/', 'unexpected-environment')
    print('ISOLATION verified', limits, flush=True)


def main(action, expected):
    native.harden()
    try:
        if action == 'preflight':
            preflight()
        elif action in ('cpu', 'wall'):
            native.probes(action)
        elif action in ('commit', 'backup', 'restore'):
            exercise(action, expected)
        else:
            raise Denied('unknown-operation')
    except Denied as exc:
        print('DENIED', str(exc), flush=True)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))

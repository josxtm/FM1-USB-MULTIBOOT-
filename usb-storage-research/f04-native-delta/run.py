"""Supervisor for the pinned, trusted workload only. Run from prepared emu."""
import ctypes as C
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, 'ref/f03-r9')
import check
import sandbox
from supervise import pinned

if not __debug__:
    raise RuntimeError('checks require assertions')

D = Path(__file__).resolve().parent
BASE = Path('media/AUD005-A.img').resolve()
M = 1 << 20


def ro():
    disk = pinned('A', BASE.read_bytes())
    meta = json.loads(pinned('fixtures', Path('media/fixtures.json').read_bytes()))[0]
    binary = Path('target/debug/examples/lab').read_bytes()
    print('rebuilt lab', hashlib.sha256(binary).hexdigest())
    for part in ('OLD', 'NEW'):
        profile = json.loads(pinned(part, Path(f'ref/f03-r8/{part}.json').read_bytes()))
        for mode in ('irq', 'poll'):
            pinned(mode, Path(f'crates/fm1-soc/examples/{mode}.bin').read_bytes())
            rc, raw = sandbox.run(binary, [part, mode, 'run'], disk)
            assert rc == 0, raw[-256:]
            result = check.verify(raw, profile, mode, disk, meta['files'])
            assert raw == gzip.decompress(Path(f'ref/f03-r9/logs/{part}-{mode}.trace.gz').read_bytes())
            print(part, mode, hashlib.sha256(raw).hexdigest(), result)


def run(state, case, expected=0):
    cpu = 20
    wall = 1 if case == 'wall' else 30

    def limits():
        for key, n in [(resource.RLIMIT_AS, 1024*M), (resource.RLIMIT_CPU, cpu),
                       (resource.RLIMIT_FSIZE, 2*M), (resource.RLIMIT_NOFILE, 64),
                       (resource.RLIMIT_CORE, 0)]:
            resource.setrlimit(key, (n, n))

    cmd = ['bwrap', '--unshare-all', '--as-pid-1', '--new-session', '--die-with-parent',
           '--clearenv', '--cap-drop', 'ALL', '--ro-bind', '/usr', '/usr',
           '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
           '--ro-bind', str(D/'worker.py'), '/test/worker.py',
           '--ro-bind', str(Path('backend').resolve()), '/backend',
           '--ro-bind', str(Path('target/bridge.so').resolve()), '/bridge.so',
           '--ro-bind', str(BASE), '/base', '--setenv', 'PYTHONPATH', '/backend']
    if case == 'enospc':
        cmd += ['--size', '8192', '--tmpfs', '/disk']
    else:
        cmd += ['--bind', str(state), '/disk/state']
    with tempfile.TemporaryFile() as filt:
        sandbox.filter_fd(filt)
        cmd += ['--remount-ro', '/', '--seccomp', str(filt.fileno()), '--',
                '/usr/bin/python3', '-B', '/test/worker.py', case]
        start = time.monotonic()
        with subprocess.Popen(cmd, preexec_fn=limits, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                              pass_fds=(filt.fileno(),)) as proc:
            try:
                raw, _ = proc.communicate(timeout=wall)
                rc = proc.returncode
            except subprocess.TimeoutExpired:
                proc.kill()
                raw, _ = proc.communicate(timeout=3)
                rc = 'wall'
        print(case, rc, round(time.monotonic()-start, 3), 's', raw.decode().strip(), flush=True)
        # No descendants should survive namespace teardown, including on timeout.
        deadline = time.monotonic() + 3
        reaped = []
        while True:
            try:
                pid, status = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                break
            if pid:
                reaped.append(os.waitstatus_to_exitcode(status))
            elif time.monotonic() >= deadline:
                raise RuntimeError('descendant still running')
            else:
                time.sleep(.01)
        if reaped:
            print('adopted exits', reaped, 'tree empty')
            assert rc == 'wall' and all(code == -signal.SIGKILL for code in reaped)
        assert rc == expected, (case, rc, expected)
        assert state.stat().st_size <= 2*M
        assert list(state.parent.iterdir()) == [state]
        assert pinned('A', BASE.read_bytes())
        return raw


def exercise():
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/'state'
        f.touch(mode=0o600)
        run(f, 'limits')
        assert f.stat().st_size == 2*M
        f.write_bytes(b'')
        run(f, 'cpu', 128+signal.SIGKILL)
        run(f, 'wall', 'wall')
        run(f, 'init')
        for case in ('ro', 'invalid', 'unplug', 'reset', 'post-unplug', 'post-reset', 'post-abort', 'enospc'):
            run(f, case)
            if case.startswith('post-'):
                run(f, 'empty')
        run(f, 'before', 71)
        run(f, 'empty')
        run(f, 'after', 72)
        a = run(f, 'recover')
        with f.open('r+b') as out:
            out.write(b'X')
        assert b'Invalid: selector' in run(f, 'recover', 1)
        f.unlink()
        f.touch(mode=0o600)
        run(f, 'init')
        run(f, 'commit')
        assert a == run(f, 'recover')
        with f.open('r+b') as out:
            out.seek(M+4096)
            out.write(b'!')
        assert b'Invalid: slot' in run(f, 'recover', 1)
        print('persistent bytes', f.stat().st_size, 'base', hashlib.sha256(BASE.read_bytes()).hexdigest())


if __name__ == '__main__':
    if C.CDLL(None).prctl(36, 1, 0, 0, 0):
        raise RuntimeError('subreaper')
    exercise()
    ro()

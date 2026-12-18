#!/usr/bin/env python3
"""F05 local diagnostic only; not host_probe, no emulation or firmware."""
import errno
import os
import platform
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import tempfile


def must(ok, label):
    if not ok:
        raise RuntimeError(label)


def child(code, *args):
    return subprocess.run([sys.executable, "-I", "-B", "-c", code, *args],
                          timeout=5, capture_output=True, text=True, check=True).stdout.strip()


def diagnose():
    print(platform.system(), platform.machine(), "non_root=" + str(os.geteuid() != 0))
    print("bwrap=" + ("AVAILABLE" if shutil.which("bwrap") else "ABSENT"))
    for rel in ("snd", "bus/usb", "kvm"):
        print("device", rel, "visible=" + str(Path("/dev", rel).exists()))
    cg = Path("/sys/fs/cgroup")
    own = next((x[3:] for x in Path("/proc/self/cgroup").read_text().splitlines() if x.startswith("0::")), "")
    visible = cg / own.lstrip("/")
    if not (visible / "cgroup.procs").is_file():
        visible = cg
    flags = os.statvfs(cg).f_flag if cg.is_dir() else 0
    print("cgroup_view_readonly=" + str(bool(flags & os.ST_RDONLY)))
    for name in ("cpu.max", "memory.max", "pids.max"):
        f = visible / name
        print(name, f.read_text().strip() if f.is_file() else "NOT_VISIBLE")
    print("task_cgroup_delegated=", os.access(visible / "cgroup.procs", os.W_OK))
    mem = child("""import resource
resource.setrlimit(resource.RLIMIT_AS,(64<<20,64<<20))
try: bytearray(80<<20)
except MemoryError: print('PASS RLIMIT_AS 64 MiB denies 80 MiB allocation')
else: raise SystemExit(2)
""")
    print(mem)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work) / "output"
        out = child("""import errno,os,resource,signal,sys
signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
resource.setrlimit(resource.RLIMIT_FSIZE,(4096,4096))
with open(sys.argv[1],'xb',buffering=0) as f:
    if f.write(b'x'*8192)!=4096: raise SystemExit(2)
    try: f.write(b'x')
    except OSError as e:
        if e.errno!=errno.EFBIG: raise
    else: raise SystemExit(3)
print('PASS RLIMIT_FSIZE rejects excess')
""", str(path))
        must(path.stat().st_size == 4096, "output cap")
        print(out + "; parent readback 4096 B")
    # Child/grandchild share a throwaway process group. The child reaps its child.
    # This proves a controlled case only; not an external cgroup supervisor.
    code = """import signal,subprocess,sys
signal.signal(signal.SIGTERM,lambda *_:None)
p=subprocess.Popen([sys.executable,'-I','-c','import time; time.sleep(20)'])
print('READY',flush=True)
rc=p.wait(timeout=12)
raise SystemExit(0 if rc==-signal.SIGTERM else 4)
"""
    with subprocess.Popen([sys.executable,"-I","-B","-c",code],start_new_session=True,
                          stdout=subprocess.PIPE,text=True) as proc:
        try:
            import select
            must(bool(select.select([proc.stdout], [], [], 4)[0]), "ready timeout")
            must(proc.stdout.readline().strip()=="READY","ready")
            try:
                proc.wait(timeout=.1)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid,signal.SIGTERM)
            else:
                raise RuntimeError("no deadline observed")
            must(proc.wait(timeout=4)==0,"descendant not reaped")
            try: os.killpg(proc.pid,0)
            except ProcessLookupError: print("PASS synthetic timeout; controlled group no longer exists")
            else: raise RuntimeError("group remains")
        finally:
            if proc.poll() is None:
                try: os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                proc.wait(timeout=4)
    print("NOT_RUN: qualified host isolation, per-job aggregate quotas, external supervisor")
    print("NOT_RUN: host_probe, emulator, original firmware")


if __name__=="__main__":
    diagnose()

"""Linux x86_64. Private executable, private PID/network/mount namespaces, bounded output."""
import ctypes as C
from contextlib import contextmanager
import os
from pathlib import Path
import resource
import subprocess
import tempfile
import time

LIBS = ("libc.so.6","libm.so.6","libgcc_s.so.1","ld-linux-x86-64.so.2")
MIB = 1 << 20
LIMITS = dict(cpu0=50000,cpu1=0,wall=15,cpu=8,as_bytes=512*MIB,
              output=2*MIB,processes=1,core_dump=0,open_files=64)


@contextmanager
def private_exe(binary):
    with tempfile.TemporaryDirectory() as root:
        path=Path(root,"runner")
        path.write_bytes(binary)
        path.chmod(0o500)
        with path.open("rb") as f:
            if f.read()!=binary:
                raise RuntimeError("executable copy")
            f.seek(0)
            yield f


def filter_fd(file):
    lib = C.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = C.c_void_p
    ctx = C.c_void_p(lib.seccomp_init(0x7fff0000))
    if not ctx:
        raise RuntimeError("seccomp required")
    try:
        # EPERM, including process/thread creation and namespace escape paths.
        for name in ("clone clone3 fork vfork unshare setns socket socketpair mount "
                     "umount2 ptrace bpf io_uring_setup open_by_handle_at").split():
            nr = lib.seccomp_syscall_resolve_name(name.encode())
            if nr < 0 or lib.seccomp_rule_add(ctx,0x50001,nr,0):
                raise RuntimeError(name)
        if lib.seccomp_export_bpf(ctx,file.fileno()):
            raise RuntimeError("BPF export failed")
        file.seek(0)
    finally:
        lib.seccomp_release(ctx)


def run(binary, args, data, *, wall=15, cpu=8, output=2*MIB):
    if not (0 < wall <= LIMITS["wall"] and 0 < cpu <= LIMITS["cpu"]
            and 0 < output <= LIMITS["output"]):
        raise ValueError("invalid limits")
    def limits():
        for key,n in [(resource.RLIMIT_AS,LIMITS["as_bytes"]), (resource.RLIMIT_CPU,cpu),
                      (resource.RLIMIT_CORE,0), (resource.RLIMIT_FSIZE,output),
                      (resource.RLIMIT_NOFILE,LIMITS["open_files"])]:
            resource.setrlimit(key,(n,n))

    # Dedicated single-threaded supervisor. Adopt and reap namespace descendants
    # even if bwrap itself is forcibly stopped. No concurrent children allowed.
    if C.CDLL(None).prctl(36,1,0,0,0):
        raise RuntimeError("PR_SET_CHILD_SUBREAPER")
    cmd = ["bwrap","--as-pid-1","--unshare-all","--die-with-parent","--new-session","--clearenv",
           "--cap-drop","ALL","--chdir","/"]
    for lib in LIBS:
        dest = "/lib64/" if lib.startswith("ld-") else "/lib/x86_64-linux-gnu/"
        cmd += ["--ro-bind","/usr/lib/x86_64-linux-gnu/"+lib,dest+lib]
    with tempfile.TemporaryFile() as filt, tempfile.TemporaryFile() as trace, private_exe(binary) as exe:
        filter_fd(filt)
        cmd += ["--ro-bind-fd",str(exe.fileno()),"/testbin",
                "--remount-ro","/","--seccomp",str(filt.fileno()),"--","/testbin",*args]
        with subprocess.Popen(cmd,preexec_fn=limits,stdin=subprocess.PIPE,stdout=trace,
                              stderr=subprocess.STDOUT,env={"PATH":"/usr/bin:/bin"},
                              pass_fds=(filt.fileno(),exe.fileno())) as proc:
            try:
                proc.communicate(data,timeout=wall)
                rc=proc.returncode
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)
                rc="WALL_STOP"
            deadline=time.monotonic()+3
            while True:
                try:
                    child,_=os.waitpid(-1,os.WNOHANG)
                except ChildProcessError:
                    break
                if time.monotonic()>deadline:
                    raise RuntimeError("tree not empty")
                if not child:
                    time.sleep(.01)
            trace.seek(0)
            return rc,trace.read()

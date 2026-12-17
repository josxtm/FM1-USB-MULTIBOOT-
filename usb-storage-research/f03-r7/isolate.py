"""Linux x86_64. Isolate synthetic runs and the separate, static-only parser."""
import hashlib
import os
from pathlib import Path
import resource
import stat
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit("assertions required")
HERE = Path(__file__).resolve().parent
MIB = 1 << 20


def run(program, args=(), data=b"", cap=2*MIB, wall=15, swap=None):
    assert program in ("probe", "map", "r6")
    assert program == "map" or not data
    assert 0 < cap <= 2*MIB and 0 < wall <= 15
    cmd = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session",
           "--clearenv", "--cap-drop", "ALL", "--chdir", "/"]
    for lib in ("libc.so.6", "libm.so.6", "libgcc_s.so.1", "ld-linux-x86-64.so.2"):
        dest = "/lib64/" if lib.startswith("ld-") else "/lib/x86_64-linux-gnu/"
        cmd += ["--ro-bind", "/usr/lib/x86_64-linux-gnu/"+lib, dest+lib]
    cmd += ["--ro-bind", str(Path("target/debug/examples",program).resolve()), "/testbin"]
    if program == "r6":
        if hashlib.sha256(Path("guest.bin").read_bytes()).hexdigest() not in {
            "cda6f02a1b0294d2a107b523b15b0f638d42c1f785837a9032579c5a8ae7751e",
            "7dacbc15d52741115c7dd59a6a4b53f8da60aa1b901eda716d7c12b4c7591a8e",
        }:
            raise SystemExit("unrecognized synthetic guest")
        for name in ("guest.bin", "main.len", "media/AUD005-A.img", "media/AUD005-B.img"):
            source = swap.get(name,name) if swap else name
            cmd += ["--ro-bind", str(Path(source).resolve()), "/"+name]
    cmd += ["--remount-ro", "/", "--", "/testbin", *args]

    def limits():
        for key, n in [(resource.RLIMIT_AS, 512*MIB), (resource.RLIMIT_CPU, 10),
                       (resource.RLIMIT_CORE, 0), (resource.RLIMIT_FSIZE, cap)]:
            resource.setrlimit(key, (n, n))

    with tempfile.TemporaryFile() as output:
        p = subprocess.run(cmd, input=data, preexec_fn=limits, stdout=output,
                           stderr=subprocess.STDOUT, timeout=wall, env={"PATH":"/usr/bin:/bin"})
        output.seek(0)
        return p.returncode, output.read()


def static(path):
    sys.path.insert(0,str(HERE.parent/"f03-r5"))
    from preflight import validate
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise SystemExit("regular file only")
    with os.fdopen(os.open(path, os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),"rb") as f:
        assert stat.S_ISREG(os.fstat(f.fileno()).st_mode)
        data = f.read(915845)
    validate(data)
    print("FWSC", len(data), hashlib.sha256(data).hexdigest())
    rc, out = run("map",data=data)
    assert rc == 0 and out.endswith(b"UNKNOWN BLOCKED_PROFILE NOT_EXECUTED\n"), out
    print(out.decode(),end="")


def controls():
    rc, out = run("probe")
    assert rc == 0, out
    print(out.decode(),end="")
    try:
        run("probe",["sleep"],wall=1)
    except subprocess.TimeoutExpired:
        print("wall timeout control OK")
    else:
        raise AssertionError("wall limit")
    rc, out = run("r6", ["0","short"])
    assert rc != 0 and b"STEP_LIMIT" in out, out[-400:]
    rc, out = run("r6", ["0"],cap=4096)
    assert rc != 0 and len(out)==4096, (rc,len(out))
    print("step=100 trace=4096 negative controls OK")


if __name__=="__main__":
    if len(sys.argv)==2:
        static(sys.argv[1])
    elif len(sys.argv)==1:
        controls()
    else:
        raise SystemExit("optional private path for static inspection only")

"""EMU-DJOS-002: Linux filesystem-only lab with the existing RPC controller.

Requires bubblewrap/user+mount/PID namespace support. Never falls back to a
plain process. Does not grant network/tenant isolation; do not use on a
shared host as a service. Engine and dependency sources must be trusted.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time

from fm1_lab import FELUCCA_SHA, Session, sha
from managed_lab import prepare


def command(code, deps, inputs, work, extra):
    return [
        "/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-ipc",
        "--unshare-uts", "--die-with-parent", "--clearenv", "--setenv", "LANG", "C",
        "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "--setenv", "PYTHONPATH", "/deps",
        "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin",
        "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
        "--ro-bind", str(code), "/code", "--ro-bind", str(deps), "/deps",
        "--ro-bind", str(inputs), "/input", "--bind", str(work), "/work",
        "--chdir", "/work", "--", "/usr/bin/python3", "/code/isolation_djos.py", *extra,
    ]


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def barrier(prefix, expectation, timeout=16):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if Path(prefix).exists():
            seen = json.loads(Path(prefix).read_text())
            require(seen == expectation, "incorrect barrier token")
            return
        time.sleep(0.03)
    raise TimeoutError("barrier expired")


def atomic_json(path, value):
    path = Path(path)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value))
    tmp.replace(path)


def worker(args):
    work = Path("/work")
    require((work / "marker").read_text() == args.token, "foreign working directory")
    for item in args.deny:
        try:
            with Path(item).open("rb") as f:
                f.read(1)
        except (FileNotFoundError, PermissionError):
            continue
        raise RuntimeError("foreign path readable")
    checks = [
        ("/input/input.fwsc", os.O_WRONLY),
        ("/code/isolation_djos.py", os.O_WRONLY),
    ]
    for name, mode in checks:
        try:
            fd = os.open(name, mode)
        except OSError as exc:
            if exc.errno not in (13, 30):
                raise
        else:
            os.close(fd)
            raise RuntimeError("read-only mount writable")
    require(not any(Path(p).exists() for p in ("/dev/snd", "/dev/bus/usb")), "physical devices visible")
    with Session("/input/fm1-live", "/input/input.fwsc", FELUCCA_SHA, work / "runs") as sess:
        start = time.monotonic_ns()
        time.sleep(2)
        require(not sess.call("getInfo")["halted"], "unexpected halt")
        initial = sess.call("lcdHash")["hash"]
        atomic_json(work / "ready.json", args.token)
        barrier(work / "go.json", args.token)
        if args.act:
            sess.call("pressButton", id=7, ms=100)
        time.sleep(0.7)
        end = sess.call("lcdHash")["hash"]
    final = time.monotonic_ns()
    rec = json.loads((sess.directory / "rpc.json").read_text())
    require(rec["exit"] == 0 and rec["graceful"], "unclean session exit")
    flash = sess.directory / "flash.bin"
    require(flash.stat().st_size == 1048576, "flash size")
    atomic_json(work / "result.json", {
        "initial": initial, "end": end, "acted": args.act, "start_ns": start,
        "end_ns": final, "flash_sha256": sha(flash), "denied_paths": len(args.deny),
        "readonly_paths": len(checks), "exit": rec["exit"],
    })


def run(root, archive, firmware, deps, act):
    root, archive, firmware, deps = (Path(p).resolve() for p in (root, archive, firmware, deps))
    require(platform.system() == "Linux" and platform.machine() == "x86_64", "Linux x86_64 required")
    require(Path("/usr/bin/bwrap").is_file(), "bubblewrap required")
    require((deps / "websocket").is_dir(), "standalone pinned dependencies required")
    require(not act or len(act) == 1, "exactly one treatment required")
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    code = root / "code"
    code.mkdir(mode=0o700)
    for name in ("isolation_djos.py", "fm1_lab.py", "managed_lab.py"):
        (code / name).write_bytes((Path(__file__).parent / name).read_bytes())
    original_hashes = {str(p): sha(p) for p in (archive, firmware)}
    prepare(archive, firmware, root / "inputs")
    workspaces = [root / f"worker-{i}" for i in range(4)]
    for i, d in enumerate(workspaces):
        d.mkdir(mode=0o700)
        (d / "marker").write_text(str(i))
    processes = []
    try:
        for i, work in enumerate(workspaces):
            deny = [str(d / "marker") for d in workspaces if d != work]
            deny.extend([str(archive), str(firmware)])
            params = ["--worker", "--token", str(i), *sum((["--deny", p] for p in deny), [])]
            if str(i) in act:
                params += ["--act"]
            with (work / "worker.log").open("xb") as log:
                p = subprocess.Popen(command(code, deps, root / "inputs", work, params),
                                     stdin=subprocess.DEVNULL, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            processes.append(p)
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda item: barrier(item[1] / "ready.json", str(item[0])),
                          enumerate(workspaces)))
        for i, d in enumerate(workspaces):
            atomic_json(d / "go.json", str(i))
        for p in processes:
            require(p.wait(timeout=12) == 0, "worker failed; inspect worker.log")
    finally:
        for p in processes:
            if p.poll() is None:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                p.wait(timeout=5)
    results = [json.loads((d / "result.json").read_text()) for d in workspaces]
    overlap = min(r["end_ns"] for r in results) - max(r["start_ns"] for r in results)
    require(overlap > 0, "no four-worker overlap")
    require(len({r["initial"] for r in results}) == 1, "different initial LCD")
    require([i for i, r in enumerate(results) if r["initial"] != r["end"]] ==
            [i for i in range(4) if str(i) in act], "unexpected LCD change")
    inodes = set()
    for d in workspaces:
        f, = list((d / "runs").glob("*/flash.bin"))
        st = f.stat()
        inodes.add((st.st_dev, st.st_ino))
    require(len(inodes) == 4, "shared flash inode")
    require(all(sha(p) == original_hashes[str(p)] for p in (archive, firmware)), "original modified")
    report = {"result": "PASS_FS_LAB", "instances": results, "overlap_ms": round(overlap / 1e6, 3),
              "unique_flash_inodes": len(inodes), "originals_intact": True,
              "network_isolation": "NOT_TESTED_BY_THIS_HARNESS", "tenant_isolation": False}
    atomic_json(root / "aggregate.json", report)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--token", help=argparse.SUPPRESS)
    p.add_argument("--deny", action="append", default=[], help=argparse.SUPPRESS)
    p.add_argument("--act", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--root")
    p.add_argument("--archive")
    p.add_argument("--firmware")
    p.add_argument("--deps")
    p.add_argument("--treatment", choices=("0", "1", "2", "3"), default="2")
    a = p.parse_args()
    if a.worker:
        worker(a)
    elif not all((a.root, a.archive, a.firmware, a.deps)):
        p.error("root, archive, firmware and deps required")
    else:
        print(json.dumps(run(a.root, a.archive, a.firmware, a.deps, a.treatment), indent=2))

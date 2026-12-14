"""EMU-DJOS-003: one Linux mount+network namespace per trusted lab worker.

No fallback. Parent acquires original artifacts before executing workers.
Uses the pinned managed_lab/fm1_lab/netguard APIs without changing them.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import platform
import resource
import signal
import socket
import subprocess
import sys
import time

from fm1_lab import FELUCCA_SHA, Session, sha
from managed_lab import prepare
from netguard import namespace

CAP = 16 * 1024**2
WALL = 20.0
LIMITS = {"cpu": (40, 40), "as": (1024**3, 1024**3),
          "fsize": (64*1024**2, 64*1024**2), "nofile": (128, 128),
          "core": (0, 0)}
CODES = {k: getattr(resource, "RLIMIT_" + k.upper()) for k in LIMITS}


def require(ok, label):
    if not ok:
        raise RuntimeError(label)


def jail(code, deps, assets):
    return ["/usr/bin/bwrap", "--unshare-user", "--unshare-net", "--unshare-pid",
            "--unshare-ipc", "--unshare-uts", "--die-with-parent", "--clearenv",
            "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--dev", "/dev", "--proc", "/proc", "--ro-bind", str(deps), "/deps",
            "--ro-bind", str(code), "/code", "--ro-bind", str(assets), "/input",
            "--size", str(CAP), "--tmpfs", "/work", "--remount-ro", "/dev",
            "--remount-ro", "/proc", "--remount-ro", "/", "--chdir", "/work",
            "--setenv", "PYTHONPATH", "/deps", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--setenv", "LANG", "C", "--", "/usr/bin/python3", "/code/isolation_combined.py"]


def announce(value):
    print(json.dumps(value), flush=True)


def network(parent):
    current = namespace()
    require(current != parent, "network namespace unchanged")
    require(sorted(n for _, n in socket.if_nameindex()) == ["lo"], "non-loopback interface")
    for flag in ("-4", "-6"):
        routes = subprocess.check_output(["/usr/sbin/ip", flag, "-j", "route", "show",
                                          "table", "main"], timeout=3)
        require(not json.loads(routes), "nonempty main routing table")
    return current


def bounded_resources(work):
    for k, lim in LIMITS.items():
        resource.setrlimit(CODES[k], lim)
    observed = {k: resource.getrlimit(code) for k, code in CODES.items()}
    require(observed == LIMITS, "effective resource limits differ")
    fs = os.statvfs(work)
    quota = fs.f_frsize * fs.f_blocks
    require(0 < quota <= CAP, "missing aggregate writable-volume cap")
    return observed, quota


def no_listener(port):
    try:
        connection = socket.create_connection(("127.0.0.1", port), timeout=.6)
    except ConnectionRefusedError:
        return
    connection.close()
    raise RuntimeError("foreign worker port reachable or local collision")


def worker(a):
    own_net = network(a.parent_net)
    own_mount = os.readlink("/proc/self/ns/mnt")
    require(own_mount != a.parent_mount, "mount namespace unchanged")
    work = Path("/work")
    limits, cap = bounded_resources(work)
    require(not any(Path(p).exists() for p in ("/dev/snd", "/dev/bus/usb")), "host devices visible")
    (work / f"tag-{a.index}").write_text(str(a.index))
    for path in ("/input/input.fwsc", "/code/isolation_combined.py"):
        try:
            fd = os.open(path, os.O_WRONLY)
        except OSError as exc:
            if exc.errno not in (13, 30):
                raise
        else:
            os.close(fd)
            raise RuntimeError("immutable mount allowed writes")
    with Session("/input/fm1-live", "/input/input.fwsc", FELUCCA_SHA, work/"run", ttl=15) as session:
        time.sleep(2)
        require(not session.call("getInfo")["halted"], "engine halted")
        initial = session.call("lcdHash")["hash"]
        rpc = session.ws.sock.getpeername()
        require(rpc[0] == "127.0.0.1", "unexpected RPC endpoint")
        announce({"state":"READY", "index":a.index, "port":rpc[1], "net":own_net,
                  "mount":own_mount, "initial":initial})
        gate = json.loads(sys.stdin.readline(2048))
        require(gate.get("index") == a.index, "invalid coordinator barrier")
        other = gate.get("peer_ports")
        require(isinstance(other, list) and len(other) == 3 and
                all(type(p) is int and 0 < p <= 65535 and p != rpc[1] for p in other),
                "inconclusive peer port fixture")
        for port in other:
            no_listener(port)
        for i in range(4):
            if i != a.index:
                require(not (work / f"tag-{i}").exists(), "foreign marker visible")
        if a.treat:
            session.call("pressButton", id=7, ms=100)
        time.sleep(.65)
        end = session.call("lcdHash")["hash"]
    log = json.loads((session.directory/"rpc.json").read_text())
    require(log["exit"] == 0 and log["graceful"], "engine did not exit cleanly")
    flash = session.directory/"flash.bin"
    st = flash.stat()
    require(st.st_size == 1024**2, "unexpected flash size")
    announce({"state":"PASS", "initial":initial, "end":end, "cross_rpc_refused":3,
              "foreign_markers_absent":3, "readonly_mounts":2, "limits":limits,
              "storage_bytes":cap, "flash_sha256":sha(flash),
              "flash_device_inode": [st.st_dev, st.st_ino]})


def cleanup(processes):
    for p in processes:
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    for p in processes:
        p.wait(timeout=4)


def receive(p):
    line = p.stdout.readline(4096)
    require(line.endswith("\n"), "no intact worker receipt")
    return json.loads(line)


def cohort(root, archive, firmware, deps, treatment):
    originals = [sha(p) for p in (archive, firmware)]
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    code = root/"code"
    code.mkdir(mode=0o700)
    for n in ("isolation_combined.py", "fm1_lab.py", "managed_lab.py", "netguard.py"):
        (code/n).write_bytes((Path(__file__).parent/n).read_bytes())
    prepare(archive, firmware, root/"assets")
    parent_net = namespace()
    parent_mount = os.readlink("/proc/self/ns/mnt")
    processes = []
    pool = concurrent.futures.ThreadPoolExecutor(4)
    start = time.monotonic()
    def left():
        duration = WALL - (time.monotonic() - start)
        require(duration > 0, "wall clock deadline")
        return duration
    failure = None
    try:
        for i in range(4):
            cmd = jail(code, deps, root/"assets")
            cmd += ["--worker", "--index", str(i), "--parent-net", parent_net,
                    "--parent-mount", parent_mount]
            if i == treatment:
                cmd += ["--treat"]
            with (root/f"worker-{i}.log").open("xb") as err:
                p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=err, start_new_session=True, text=True)
            processes.append(p)
        ready = [f.result(timeout=left()) for f in [pool.submit(receive, p) for p in processes]]
        require(all(r["state"] == "READY" and r["index"] == i for i,r in enumerate(ready)), "bad READY")
        for key in ("net", "mount", "port"):
            require(len({r[key] for r in ready}) == 4, "inconclusive: duplicate " + key)
        for r in ready:
            no_listener(r["port"])
        for i,p in enumerate(processes):
            p.stdin.write(json.dumps({"index":i, "peer_ports":[r["port"] for j,r in enumerate(ready) if i!=j]})+"\n")
            p.stdin.flush()
        result = [f.result(timeout=left()) for f in [pool.submit(receive, p) for p in processes]]
        require(all(p.wait(timeout=left()) == 0 for p in processes), "nonzero worker exit")
        require(all(r["state"]=="PASS" for r in result), "bad result")
        require(len({r["initial"] for r in ready}) == 1, "initial LCD differs")
        require([i for i,r in enumerate(result) if r["initial"] != r["end"]] == [treatment], "wrong LCD isolation")
        require(len({tuple(r.pop("flash_device_inode")) for r in result}) == 4, "flash storage alias")
        require([sha(p) for p in (archive, firmware)] == originals, "original modified")
        report = {"result":"PASS_COMBINED_LAB", "instances":result, "wall_s":time.monotonic()-start,
                  "parent_rpc_refused":4, "distinct_mount_network_flash":True}
        announce(report)
        (root/"aggregate.json").write_text(json.dumps(report,indent=2)+"\n")
    except BaseException as exc:
        failure = type(exc).__name__
        raise
    finally:
        try:
            cleanup(processes)
            if failure is not None:
                (root/"failure.json").write_text(json.dumps({
                    "result":"FAILED_CLOSED", "error_type":failure,
                    "worker_exit_codes":[p.returncode for p in processes],
                },indent=2)+"\n")
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
            for p in processes:
                p.stdin.close()
                p.stdout.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "archive", "firmware", "deps", "parent-net", "parent-mount"):
        parser.add_argument("--"+key)
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--treat", action="store_true")
    parser.add_argument("--index", type=int, choices=range(4), default=2)
    a = parser.parse_args()
    if a.worker:
        worker(a)
    else:
        if not all((a.root,a.archive,a.firmware,a.deps)):
            parser.error("root, archive, firmware and deps required")
        require(platform.system()=="Linux" and platform.machine()=="x86_64", "Linux x86_64 required")
        signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
        cohort(*(Path(v).resolve() for v in (a.root,a.archive,a.firmware,a.deps)),a.index)


if __name__ == "__main__":
    main()


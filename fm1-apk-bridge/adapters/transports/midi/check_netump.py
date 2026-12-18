"""Reproduce the FAB-DJ-003 Linux lab from two already fetched Git checkouts."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def logged(cmd, log, timeout):
    with log.open("wb") as stream:
        return subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT,
                              timeout=timeout, check=True)


def check(roots, out):
    lock_path = HERE / "netump-lock.json"
    lock = json.loads(lock_path.read_text())
    if lock["schema"] != "FAB_UPSTREAM_LOCK_V1" or len(lock["dependencies"]) != len(roots):
        raise ValueError("unexpected upstream lock")
    sources = {}
    for dep, root in zip(lock["dependencies"], roots):
        head = git(root, "rev-parse", "HEAD")
        if head != dep["commit"] or git(root, "status", "--porcelain", "--untracked-files=no"):
            raise ValueError(f"{dep['repo']}: expected clean tracked tree at {dep['commit']}")
        files = {}
        for file, pin in sorted(dep["files"].items()):
            blob = git(root, "rev-parse", f"HEAD:{file}")
            if blob != pin:
                raise ValueError(f"{dep['repo']}: object mismatch for {file}")
            files[file] = {"git_blob": blob, "sha256": sha(root / file)}
        sources[dep["repo"]] = {"commit": head, "files": files}
    out.mkdir(parents=True, mode=0o700, exist_ok=False)
    archives = []
    for name in ("build1", "build2"):
        path = out / name
        logged([sys.executable, str(HERE / "build_netump.py"), *map(str, roots), str(path)],
               out / (name + ".log"), 120)
        files_verified = sum(len(d["files"]) for d in sources.values())
        if json.loads((path / "build.json").read_text())["verified_source_count"] != files_verified:
            raise ValueError("build did not verify every locked source")
        archives.append(path / "libfab-netump.a")
    if archives[0].read_bytes() != archives[1].read_bytes():
        raise ValueError("static archives differ across clean builds")

    stage = archives[0].parent
    probe = out / "netump-loopback"
    logged(["g++", "-std=c++17", "-D__TARGET_LINUX__", "-O2", "-Wall", "-Wextra", "-Werror",
            "-I", str(stage / "NetUMP"), "-I", str(stage / "BEBSDK"),
            str(HERE / "loopback_netump.cpp"), str(archives[0]), "-pthread",
            "-Wl,--wrap=bind,--wrap=sendto,--wrap=recvfrom", "-o", str(probe)],
           out / "link.log", 60)
    logs = []
    for i in range(1, 4):
        log = out / f"loopback-{i}.log"
        logged([str(probe)], log, 15)
        logs.append({"name": log.name, "sha256": sha(log), "exit": 0})
    receipt = {
        "mission": "FAB-DJ-003", "status": "PASS_HOST_UDP_LOOPBACK_ONLY",
        "upstream": sources, "lock_sha256": sha(lock_path),
        "build_script_sha256": sha(HERE / "build_netump.py"),
        "check_script_sha256": sha(Path(__file__)),
        "harness_source_sha256": sha(HERE / "loopback_netump.cpp"),
        "platform": subprocess.check_output(["uname", "-sm"], text=True).strip(),
        "gcc": subprocess.check_output(["gcc", "--version"], text=True).splitlines()[0],
        "g++": subprocess.check_output(["g++", "--version"], text=True).splitlines()[0],
        "ar": subprocess.check_output(["ar", "--version"], text=True).splitlines()[0],
        "archive": {"name": archives[0].name, "sha256": sha(archives[0]),
                    "bytes": archives[0].stat().st_size, "clean_builds_byte_identical": 2},
        "probe_sha256": sha(probe), "runs": logs,
        "isolation": "127.0.0.1, two UDP sockets and peer ports enforced by test linker guards",
        "private_network_namespace": False, "physical_devices_used": False,
        "android_apk_executed": False, "central_emulator_executed": False,
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(receipt["status"], out / "receipt.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("netump", "bebsdk", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        check([args.netump.resolve(strict=True), args.bebsdk.resolve(strict=True)],
              args.output.resolve())
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"FAIL FAB-DJ-003: {exc}\n")


if __name__ == "__main__":
    main()

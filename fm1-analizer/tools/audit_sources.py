#!/usr/bin/env python3
"""Index evidence candidates in tracked public sources already checked out locally."""
import argparse
import datetime
import json
import subprocess
from pathlib import Path

PATTERNS = {
    "usb_midi": r"midi_(send|rx|tx)|usb.?midi|USB_MIDI|ota_wire_send",
    "ble": r"ble.?midi|BLE.?MIDI|blemidi|03B80E5A",
    "sysex": r"[sS]ys[Ee]x|SYSEX|sysex|screen_mirror",
    "lcd": r"RGB565|rgb565|framebuffer|mirror_rows|mirror_poll|[bB]ig[Ss]creen",
    "telemetry": r"held_(keys|buttons)|encoder|led_(set|state)|panel_state",
    "identity": r"firmware_version|ed_info|usb_(manufacturer|product)|[fF]elucca",
}


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], check=False,
                          capture_output=True, timeout=45, text=True, errors="replace")


def find(path, ceiling):
    origin = git(path, "remote", "get-url", "origin").stdout.strip()
    if origin.startswith("https://"):
        from urllib.parse import urlsplit, urlunsplit
        parsed = urlsplit(origin)
        origin = urlunsplit((parsed.scheme, parsed.netloc.rsplit("@", 1)[-1], parsed.path, "", ""))
    elif not origin.startswith("git@"):
        origin = ""
    rev = git(path, "rev-parse", "HEAD")
    rev.check_returncode()
    files = git(path, "ls-tree", "--name-only", "HEAD").stdout.splitlines()
    results = []
    for category, regex in PATTERNS.items():
        hits = git(path, "grep", "-n", "-p", "-I", "-E", "-e", regex, "HEAD", "--",
                   "*.c", "*.h", "*.cpp", "*.kt", "*.rs", "*.js", "*.ts", "*.md")
        if hits.returncode not in (0, 1):
            hits.check_returncode()
        function = {}
        rows = []
        for line in hits.stdout.splitlines():
            if len(rows) >= ceiling:
                break
            match = line.split(":", 3)
            if len(match) == 4 and match[2].isdigit():
                _, file, number, snippet = match
                rows.append(dict(category=category, file=file, line=int(number),
                                 functionHint=function.get(file), text=snippet.strip()[:200],
                                 confidence="candidato de búsqueda"))
            else:
                prefix, separator, candidate = line.partition("=")
                fields = prefix.removeprefix("HEAD:").split("=", 1)
                if separator and fields[0]:
                    function[fields[0]] = candidate[:160]
        results.extend(rows)
    return dict(schema=1, source=origin or None,
                commit=rev.stdout.strip(), branch=git(path, "branch", "--show-current").stdout.strip() or None,
                licenseFiles=[f for f in files if f.upper().startswith(("LICENSE", "COPYING"))],
                checkedUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(), candidates=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--per-category", type=int, default=25, choices=range(1, 101))
    params = parser.parse_args()
    print(json.dumps(find(params.checkout, params.per_category), indent=2, ensure_ascii=False))

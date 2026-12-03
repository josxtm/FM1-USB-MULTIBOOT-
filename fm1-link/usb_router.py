#!/usr/bin/env python3
"""USB slot binding and conservative fanout recovery (ALSA, no extra packages)."""
import argparse
import json
import os
import re
import subprocess
import time
from pathlib import Path
from router import parse_ports

ROLES = ("minilab", "fm1_a", "fm1_b")
HEX = re.compile(r"[0-9a-f]{4}")
SLOT = re.compile(r"[0-9]+-[0-9]+(?:\.[0-9]+)*")
CLIENT = re.compile(r"^client (\d+):")
CARD = re.compile(r"\bcard=(\d+)\b")
PORT = re.compile(r"^\s+(\d+)\s+'(.*)'\s*$")
EDGE = re.compile(r"^(\d+:\d+)(?:\[[^\]]*\])?$")

def run(*args):
    return subprocess.run(["aconnect", *args], check=True, capture_output=True,
                          text=True, timeout=5,
                          env={**os.environ, "LC_ALL": "C"}).stdout

def parse_listing(text):
    ports, edges = {}, set()
    client = card = current = None
    for line in text.splitlines():
        m = CLIENT.match(line)
        if m:
            client, current = int(m[1]), None
            c = CARD.search(line.rsplit("[", 1)[-1])
            card = int(c[1]) if c else None
            continue
        m = PORT.match(line)
        if m and client is not None:
            current = f"{client}:{int(m[1])}"
            ports[current] = (card, m[2].strip())
            continue
        line = line.strip()
        for prefix, outgoing in (("Connecting To:", True), ("Connected From:", False)):
            if line.startswith(prefix):
                if current is None:
                    raise ValueError("connection without port")
                for token in line[len(prefix):].split(","):
                    m = EDGE.fullmatch(token.strip())
                    if not m:
                        raise ValueError("unsupported ALSA connection format")
                    edges.add((current, m[1]) if outgoing else (m[1], current))
    return ports, edges

def usb_identity(card, root=Path("/sys/class/sound")):
    try:
        device = (root / f"card{card}" / "device").resolve(strict=True)
        for parent in (device, *device.parents):
            if SLOT.fullmatch(parent.name):
                values = [(parent / key).read_text().strip().lower()
                          for key in ("idVendor", "idProduct", "devnum")]
                return (parent.name, *values)
    except OSError:
        return None
    return None

def inventory(ports, identity=usb_identity):
    result, cache = {}, {}
    for endpoint, (card, name) in ports.items():
        if card is None:
            continue
        if card not in cache:
            cache[card] = identity(card)
        info = cache[card]
        if info:
            slot, vid, pid, generation = info
            result[endpoint] = dict(slot=slot, vid=vid, pid=pid,
                                    generation=generation, port=name)
    return result

def validate_config(config):
    if not isinstance(config, dict) or set(config) != set(ROLES):
        raise ValueError("configure exactly minilab, fm1_a, fm1_b")
    slots = set()
    for role in ROLES:
        row = config[role]
        if not isinstance(row, dict) or set(row) != {"slot", "vid", "pid", "port"}:
            raise ValueError("slot, vid, pid and exact port name required")
        if not all(isinstance(v, str) for v in row.values()):
            raise ValueError("identity fields must be strings")
        if not SLOT.fullmatch(row["slot"]) or not all(HEX.fullmatch(row[x]) for x in ("vid","pid")) or not row["port"].strip():
            raise ValueError("invalid USB binding")
        if row["slot"] in slots:
            raise ValueError("assign distinct physical USB slots")
        slots.add(row["slot"])
    return config

def resolve(config, devices):
    bindings = {}
    for role, expected in config.items():
        matches = [ep for ep, data in devices.items()
                   if all(data.get(k) == v for k, v in expected.items())]
        if len(matches) > 1:
            raise ValueError(f"ambiguous binding: {role}")
        if matches:
            bindings[role] = matches[0]
    return bindings

def snapshot(run_cmd=run, identity=usb_identity):
    ports, edges = parse_listing(run_cmd("-l"))
    devices = inventory(ports, identity)
    sources = parse_ports(run_cmd("-i"))
    sinks = parse_ports(run_cmd("-o"))
    return devices, edges, sources, sinks

def plan(config, snap):
    devices, edges, sources, sinks = snap
    bound = resolve(config, devices)
    src = bound.get("minilab")
    desired = {(src, bound[r]) for r in ("fm1_a","fm1_b") if src and r in bound}
    for a,b in desired:
        if a not in sources or b not in sinks:
            raise ValueError("configured port has wrong direction")
    # Refuse competing routes on ANY port of the three bound physical slots.
    slots = {row["slot"] for row in config.values()}
    managed = {ep for ep, d in devices.items() if d["slot"] in slots}
    if any((a in managed or b in managed) and (a,b) not in desired for a,b in edges):
        raise ValueError("unexpected existing route; inspect manually")
    return bound, desired - edges

def reconcile(config, get_snapshot=snapshot, connect=run):
    snap = get_snapshot()
    bound, missing = plan(config, snap)
    added = []
    for edge in sorted(missing):
        # Re-read identity (including USB devnum), topology and directions before each write.
        now = get_snapshot()
        current, pending = plan(config, now)
        if current != bound or any(now[0].get(ep) != snap[0].get(ep) for ep in bound.values()):
            raise ValueError("USB topology changed; retry next cycle")
        if edge in pending:
            connect(*edge)
            added.append(edge)
    return {"bound": bound, "added": added}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["scan", "plan", "apply", "watch"])
    parser.add_argument("config", nargs="?")
    args = parser.parse_args()
    if args.command == "scan":
        print(json.dumps(snapshot()[0], indent=2))
        return
    if not args.config:
        parser.error("config required")
    config = validate_config(json.loads(Path(args.config).read_text()))
    if args.command == "plan":
        bound, missing = plan(config, snapshot())
        print(json.dumps(dict(bound=bound, missing=sorted(missing))))
        return
    previous = None
    while True:
        try:
            state = reconcile(config)
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            if args.command != "watch":
                raise
            state = {"error": str(exc)}
        if state != previous:
            print(json.dumps(state), flush=True)
            previous = state
        if args.command != "watch":
            return
        time.sleep(2)

if __name__ == "__main__":
    main()

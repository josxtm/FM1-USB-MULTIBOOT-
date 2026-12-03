#!/usr/bin/env python3
"""FM1 LINK: explicit ALSA connection prototype; no automatic device binding."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ENDPOINT = re.compile(r"[0-9]+:[0-9]+", re.ASCII)

def validate_routes(routes):
    if not isinstance(routes, list):
        raise ValueError("routes must be a list")
    edges = set()
    for row in routes:
        if not isinstance(row, dict) or set(row) != {"source", "destination"}:
            raise ValueError("each route requires source and destination")
        a, b = row["source"], row["destination"]
        if not all(isinstance(v, str) and ENDPOINT.fullmatch(v) for v in (a, b)):
            raise ValueError("use numeric ALSA client:port")
        a, b = (":".join(str(int(v)) for v in x.split(":")) for x in (a, b))
        if a == b or (a, b) in edges:
            raise ValueError("self-route or duplicate")
        edges.add((a, b))
    graph = {}
    for a, b in edges:
        graph.setdefault(a, set()).add(b)
    def visit(node, path, done):
        if node in path:
            raise ValueError("MIDI routing cycle")
        if node in done:
            return
        for child in graph.get(node, ()):
            visit(child, path | {node}, done)
        done.add(node)
    done = set()
    for node in graph:
        visit(node, set(), done)
    return sorted(edges)

def parse_ports(output):
    client = None
    ports = set()
    for line in output.splitlines():
        m = re.match(r"^client (\d+):", line)
        if m:
            client = int(m.group(1))
        elif client is not None:
            m = re.match(r"^\s+(\d+)\s+['\"]", line)
            if m:
                ports.add(f"{client}:{int(m.group(1))}")
    return ports

def execute(*args):
    return subprocess.run(["aconnect", *args], check=True,
                          capture_output=True, text=True, timeout=5).stdout

def apply(edges, run=execute):
    sources = parse_ports(run("-i"))
    destinations = parse_ports(run("-o"))
    for source, destination in edges:
        if source not in sources or destination not in destinations:
            raise ValueError(f"unavailable or wrong direction: {source} -> {destination}")
    for source, destination in edges:
        run(source, destination)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["list", "check", "apply"])
    parser.add_argument("config", nargs="?")
    args = parser.parse_args()
    try:
        if args.command == "list":
            print("Sources:\n" + execute("-i"))
            print("Destinations:\n" + execute("-o"))
        else:
            if not args.config:
                parser.error("config required")
            edges = validate_routes(json.loads(Path(args.config).read_text()))
            if args.command == "apply":
                apply(edges)
            print(json.dumps({"routes": edges, "mode": args.command}))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"FM1 LINK: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())

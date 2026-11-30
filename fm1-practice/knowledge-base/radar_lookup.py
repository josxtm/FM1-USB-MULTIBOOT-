#!/usr/bin/env python3
"""Find previously documented sources without network requests."""
import argparse
import json
from pathlib import Path
from cho.source_inventory import lookup

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--url")
    parser.add_argument("--name")
    args = parser.parse_args()
    if args.url is None and args.name is None:
        parser.error("Specify --url or --name")
    report = json.loads(args.inventory.read_bytes())
    print(json.dumps(lookup(report, args.url, args.name), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

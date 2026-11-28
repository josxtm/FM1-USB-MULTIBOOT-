#!/usr/bin/env python3
"""Generate an explicitly synthetic, reproducible V1 MIDI test session."""
import argparse
import hashlib
import json
import struct
import zipfile
from pathlib import Path


def row(y, color):
    triple = [color & 127, (color >> 7) & 127, color >> 14]
    return bytes([0xF0, 0x7D, 0x46, 0x53, 1, y & 127, y >> 7, 0, 0,
                  120, *triple, 120, *triple, 0xF7])


def session(destination):
    raw = bytearray(b"FMA1")
    for y in range(240):
        color = (0x164C, 0x3D98, 0x977B, 0xEC27)[y // 60]
        prefix, rest = row(y, color)[:9], row(y, color)[9:]
        for index, chunk in enumerate((prefix + bytes([0xF8]), rest)):
            raw.extend(struct.pack(">BqH", 0, y * 4_000_000 + index * 50_000, len(chunk)))
            raw.extend(chunk)
    info = dict(schema=1, id="fixture-v1-rgb565", utc="2000-01-01T00:00:00Z",
                firmwareDeclared="Fixture V1 · sintético", transport="USB MIDI",
                descriptor="Sin instrumento", origin="fixture sintético", port=0)
    members = {"SESSION.json": json.dumps(info, ensure_ascii=False).encode(), "MIDI-RAW.bin": raw}
    sums = "".join(f"{hashlib.sha256(value).hexdigest()}  {name}\n" for name, value in members.items())
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in members.items():
            archive.writestr(name, content)
        archive.writestr("SHA256SUMS.txt", sums)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    session(parser.parse_args().output)

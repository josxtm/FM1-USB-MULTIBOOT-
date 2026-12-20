#!/usr/bin/env python3
"""AUD-005: deterministic FAT32 superfloppy pair; never open a block device."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SECTOR = 512
TOTAL = 67584
RESERVED = 32
FAT_SECTORS = 520
DATA = RESERVED + 2 * FAT_SECTORS
EOC = 0x0FFFFFFF
FILES = (
    (b"TONEA   WAV", "TONEA.WAV", 1, 257, (19, 20)),
    (b"TONEB   WAV", "TONEB.WAV", 2, 257, (103, 47, 211)),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(b, off, fmt, *values):
    struct.pack_into("<" + fmt, b, off, *values)


def wav(channels, frames, variant, ordinal):
    # Integer pattern, no platform-dependent floating point or real audio.
    pcm = b"".join(struct.pack("<h", ((i * 197 + c * 71 + variant * 1163 + ordinal * 509) % 4096) - 2048)
                   for i in range(frames) for c in range(channels))
    out = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(pcm), b"WAVE",
                      b"fmt ", 16, 1, channels, 44100, 44100 * channels * 2,
                      channels * 2, 16, b"data", len(pcm)) + pcm
    return out, pcm


def build(variant):
    if variant not in (0, 1):
        raise ValueError("variant")
    image = bytearray(TOTAL * SECTOR)
    boot = bytearray(SECTOR)
    boot[:11] = b"\xeb\x58\x90MSDOS5.0"
    put(boot, 11, "HBHBHHBHHHII", SECTOR, 1, RESERVED, 2, 0, 0, 0xf8,
        0, 63, 255, 0, TOTAL)
    put(boot, 36, "IHHIHH", FAT_SECTORS, 0, 0, 2, 1, 6)
    boot[64:67] = b"\x80\x00\x29"
    put(boot, 67, "I", 0x41554435 + variant)
    boot[71:82] = b"AUD005 WAV "
    boot[82:90] = b"FAT32   "
    boot[510:512] = b"\x55\xaa"
    info = bytearray(SECTOR)
    put(info, 0, "I", 0x41615252)
    put(info, 484, "III", 0x61417272, TOTAL - DATA - 6, 3)
    put(info, 508, "I", 0xaa550000)
    for lba, raw in [(0, boot), (1, info), (6, boot), (7, info)]:
        image[lba * SECTOR:(lba + 1) * SECTOR] = raw
    fat = bytearray(FAT_SECTORS * SECTOR)
    put(fat, 0, "III", 0x0ffffff8, EOC, EOC)
    source = {"variant": "AB"[variant], "media_bytes": len(image), "sector_bytes": SECTOR,
              "media_total_sectors": TOTAL, "root_lba": DATA,
              "format": "FAT32_SUPERFLOPPY", "volume_id": "%08x" % (0x41554435 + variant), "files": []}
    root = DATA * SECTOR
    image[root:root+12] = b"AUD005 WAV \x08"
    for j, (short, name, channels, frames, chain) in enumerate(FILES, 1):
        contents, pcm = wav(channels, frames, variant, j)
        base = root + 32*j
        image[base:base+12] = short + b"\x21"  # archive + read-only metadata, not transport protection
        put(image, base + 16, "HHHHHHI", 0x5e91, 0x5e91, 0, 0, 0x5e91, chain[0], len(contents))
        lbas = []
        for i, cluster in enumerate(chain):
            put(fat, cluster*4, "I", chain[i+1] if i+1<len(chain) else EOC)
            lba = DATA + cluster - 2
            lbas.append(lba)
            chunk = contents[i*SECTOR:(i+1)*SECTOR]
            image[lba*SECTOR:lba*SECTOR+len(chunk)] = chunk
        source["files"].append({"name":name,"channels":channels,"sample_rate":44100,"frames":frames,
            "bits":16,"wav_bytes":len(contents),"wav_sha256":sha(contents),"pcm_sha256":sha(pcm),
            "clusters":list(chain),"lbas":lbas})
    for start in (RESERVED, RESERVED+FAT_SECTORS):
        image[start*SECTOR:(start+FAT_SECTORS)*SECTOR] = fat
    source["media_sha256"] = sha(image)
    return image, source


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path, help="new directory, never a device or existing destination")
    args = cli.parse_args()
    args.out.mkdir(exist_ok=False)
    rows = []
    for i in (0, 1):
        raw, row = build(i)
        (args.out / ("AUD005-" + row["variant"] + ".img")).write_bytes(raw)
        rows.append(row)
    (args.out / "fixtures.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

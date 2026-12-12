#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Offline integrity gate for full ANALIZER schema-1 session exports."""
import argparse
import hashlib
import io
import json
import os
import re
import stat
import zipfile
from pathlib import Path

MIB = 1024 * 1024
RAW = 'MIDI-RAW.bin'
META = 'SESSION.json'
SUMS = 'SHA256SUMS.txt'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key')
        result[key] = value
    return result


def verify_archive(data, expected_sha=None):
    require(isinstance(data, bytes) and 0 < len(data) <= 41 * MIB, 'ZIP size limit')
    digest = sha(data)
    require(expected_sha is None or digest == expected_sha, 'ZIP SHA-256 mismatch')
    kept, hashes, seen = {}, {}, set()
    total = 0
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        require(0 < len(entries) <= 48, 'ZIP entry count')
        for entry in entries:
            name = entry.orig_filename
            require(0 < len(name) <= 180 and not entry.is_dir() and
                    not any(ord(c) < 32 or 127 <= ord(c) <= 159 or c in ':\\' for c in name) and
                    all(p not in ('', '.', '..') for p in name.split('/')) and
                    name == entry.filename and name not in seen, 'Unsafe or duplicate ZIP entry')
            require(not entry.flag_bits & 1 and entry.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) and
                    stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG), 'Unsupported ZIP entry')
            seen.add(name)
            limit = 16 * MIB if name == RAW else 262144 if name in (META, SUMS) else 16 * MIB + 32768
            require(entry.file_size <= limit and total + entry.file_size <= 40 * MIB, 'Expanded size limit')
            h, count, chunks = hashlib.sha256(), 0, []
            with archive.open(entry) as stream:
                while True:
                    chunk = stream.read(65536)
                    if not chunk:
                        break
                    count += len(chunk)
                    total += len(chunk)
                    require(count <= limit and total <= 40 * MIB, 'Expanded size limit')
                    h.update(chunk)
                    if name in (RAW, META, SUMS):
                        chunks.append(chunk)
            require(count == entry.file_size, 'ZIP entry size mismatch')
            if name in (RAW, META, SUMS):
                kept[name] = b''.join(chunks)
            if name != SUMS:
                hashes[name] = h.hexdigest()
    require(all(n in kept for n in (RAW, META, SUMS)), 'Full session required')
    manifest = {}
    for line in kept[SUMS].decode('utf-8').splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r'([a-f0-9]{64})  (.+)', line)
        require(match is not None, 'Invalid SHA256SUMS line')
        value, name = match.groups()
        require(name not in manifest, 'Duplicate manifest entry')
        manifest[name] = value
    require(manifest == hashes, 'Manifest coverage or SHA-256 mismatch')
    meta = json.loads(kept[META].decode('utf-8'), object_pairs_hook=unique_object)
    require(isinstance(meta, dict) and type(meta.get('schema')) is int and meta['schema'] == 1 and
            meta.get('hasRaw') is True, 'Unsupported or reduced session')
    raw = kept[RAW]
    require(raw.startswith(b'FMA1'), 'Invalid FMA1 magic')
    return {'archiveSha256': digest, 'rawSha256': sha(raw), 'rawBytes': len(raw),
            'entries': len(entries), 'zipCrcRead': True, 'manifestVerified': True,
            'externalDigestMatched': expected_sha is not None, 'captureOriginVerified': False,
            'liveSynchronized': False, 'physicalScreenKnown': False}, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--expected-sha256')
    parser.add_argument('--raw-out', type=Path, help='Optional new private raw file; never overwrite')
    args = parser.parse_args()
    try:
        with args.archive.open('rb') as source:
            data = source.read(41 * MIB + 1)
        report, raw = verify_archive(data, args.expected_sha256)
        if args.raw_out:
            with os.fdopen(os.open(args.raw_out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as output:
                output.write(raw)
        print(json.dumps(report, sort_keys=True))
    except (OSError, ValueError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as exc:
        parser.exit(1, f'Archive rejected: {type(exc).__name__}\n')


if __name__ == '__main__':
    main()

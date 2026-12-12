#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Inspect a full ANALIZER archive without extracting files or opening transport."""
import argparse
import json
import subprocess
import zipfile
from pathlib import Path
from verify_fma1_archive import MIB, require, verify_archive

TOOLS = Path(__file__).resolve().parent
NODE = """
import {readFileSync} from 'node:fs';
import {inspectFma1} from './felucca-fl-fma1.mjs';
console.log(JSON.stringify(inspectFma1(readFileSync(0))));
"""


def inspect_archive(data, expected_sha=None):
    integrity, raw = verify_archive(data, expected_sha)
    result = subprocess.run(
        ['node', '--input-type=module', '-e', NODE],
        cwd=TOOLS, input=raw, capture_output=True, timeout=30, check=True,
    )
    evidence = json.loads(result.stdout)
    require(isinstance(evidence, dict) and evidence.get('sourceSha256') == integrity['rawSha256']
            and evidence.get('sourceFormat') == 'ANALIZER-FMA1', 'Decoder identity mismatch')
    for key in ('captureOriginVerified', 'liveSynchronized', 'physicalScreenKnown',
                'parameterSnapshotKnown', 'rendererInvoked', 'transportOpened'):
        require(evidence.get(key) is False, 'Unexpected decoder authority')
    return {'schema': 1, 'integrity': integrity, 'evidence': evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--expected-sha256')
    args = parser.parse_args()
    try:
        with args.archive.open('rb') as source:
            data = source.read(41 * MIB + 1)
        report = inspect_archive(data, args.expected_sha256)
        print(json.dumps(report, sort_keys=True))
    except (OSError, ValueError, RuntimeError, NotImplementedError, zipfile.BadZipFile,
            subprocess.SubprocessError) as exc:
        parser.exit(1, f'Session rejected: {type(exc).__name__}\n')


if __name__ == '__main__':
    main()

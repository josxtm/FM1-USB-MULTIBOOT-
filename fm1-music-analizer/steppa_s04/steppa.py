"""S04 external render checks and synthetic control."""

import argparse
from pathlib import Path
import subprocess
import sys
import wave

from engine_bridge import HYBRID, run_engine, score_control
from fixture import generate
from manifest import json_bytes, seal, verify
from smf import read_smf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('inspect-smf').add_argument('source', type=Path)
    for name in ('fixture', 'seal', 'verify', 'run-engine', 'score-control'):
        command = commands.add_parser(name)
        command.add_argument('package', type=Path)
        if name in ('verify', 'run-engine', 'score-control'):
            command.add_argument('manifest_sha256')
        if name in ('run-engine', 'score-control'):
            command.add_argument('--hybrid', type=Path, default=HYBRID)
        if name == 'run-engine':
            command.add_argument('--model', type=Path, required=True)
            command.add_argument('--output', type=Path, required=True)
            command.add_argument('--engine-python', default=sys.executable)
        if name == 'score-control':
            command.add_argument('archive', type=Path)

    args = parser.parse_args()
    try:
        if args.command == 'inspect-smf':
            print(json_bytes(read_smf(args.source)).decode(), end='')
        elif args.command == 'fixture':
            generate(args.package)
        elif args.command == 'seal':
            print(seal(args.package))
        elif args.command == 'verify':
            manifest = verify(args.package, args.manifest_sha256)
            print(json_bytes({'status': manifest['technical_status'],
                              'review_reasons': manifest['review_reasons']}).decode(), end='')
        elif args.command == 'run-engine':
            run_engine(args.package, args.manifest_sha256, args.model, args.hybrid,
                       args.engine_python, args.output)
        else:
            sys.path.insert(0, str(args.hybrid.resolve()))
            print(json_bytes(score_control(args.package, args.manifest_sha256, args.archive)).decode(), end='')
    except (OSError, ValueError, wave.Error, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()

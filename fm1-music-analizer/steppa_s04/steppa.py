"""S04 external render checks, scientific contract and authorized analysis."""

import argparse
from pathlib import Path
import subprocess
import sys
import wave

from admission import approvals
from corpus import seal_corpus, verify_corpus
from engine_bridge import HYBRID, run_engine, score_control
from evaluation import score_corpus
from fixture import generate
from manifest import json_bytes, seal, verify
from smf import read_smf

SCIENTIFIC = {'seal-corpus', 'verify-corpus', 'run-engine', 'score-corpus'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('inspect-smf').add_argument('source', type=Path)
    for name in ('fixture', 'seal', 'verify', 'seal-corpus', 'verify-corpus',
                 'run-engine', 'score-control', 'score-corpus'):
        command = commands.add_parser(name)
        command.add_argument('package', type=Path)
        if name in ('verify', 'verify-corpus', 'run-engine', 'score-control', 'score-corpus'):
            command.add_argument('manifest_sha256')
        if name == 'seal-corpus':
            command.add_argument('--technical-sha256')
        if name in SCIENTIFIC:
            required = name in ('run-engine', 'score-corpus')
            command.add_argument('--registry', type=Path, required=required)
            command.add_argument('--registry-sha256', required=required)
        if name in ('run-engine', 'score-control', 'score-corpus'):
            command.add_argument('--hybrid', type=Path, default=HYBRID)
        if name in ('run-engine', 'score-corpus'):
            command.add_argument('--output', type=Path, required=True)
        if name == 'run-engine':
            command.add_argument('--model', type=Path, required=True)
            command.add_argument('--engine-python', default=sys.executable)
        if name == 'score-control':
            command.add_argument('archive', type=Path)
        if name == 'score-corpus':
            command.add_argument('--results', type=Path, required=True)
            command.add_argument('--receipt-sha256', required=True)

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
            print(json_bytes({'technical_status': manifest['technical_status'],
                              'review_reasons': manifest['review_reasons']}).decode(), end='')
        elif args.command in ('seal-corpus', 'verify-corpus'):
            if bool(args.registry) != bool(args.registry_sha256):
                raise ValueError('approval registry and independently obtained SHA-256 must be supplied together')
            registry = approvals(args.registry, args.registry_sha256) if args.registry else None
            if args.command == 'seal-corpus':
                print(seal_corpus(args.package, args.technical_sha256, registry))
            else:
                manifest = verify_corpus(args.package, args.manifest_sha256, registry)
                print(json_bytes({'admission': manifest['admission'],
                                  'reasons': manifest['reasons']}).decode(), end='')
        elif args.command == 'run-engine':
            print(run_engine(args.package, args.manifest_sha256, args.model, args.hybrid,
                             args.engine_python, args.output, registry_path=args.registry,
                             registry_sha=args.registry_sha256))
        elif args.command == 'score-corpus':
            result = score_corpus(args.package, args.manifest_sha256, args.results, args.receipt_sha256,
                                  args.registry, args.registry_sha256, args.hybrid, args.output)
            print(json_bytes({'views': [row['metrics'] for row in result['views']]}).decode(), end='')
        else:
            sys.path.insert(0, str(args.hybrid.resolve()))
            print(json_bytes(score_control(args.package, args.manifest_sha256, args.archive)).decode(), end='')
    except (OSError, ValueError, wave.Error, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()

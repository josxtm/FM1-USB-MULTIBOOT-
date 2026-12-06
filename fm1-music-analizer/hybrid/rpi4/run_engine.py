"""Run one engine and verify its ZIP before publishing a job summary."""

import argparse
from contextlib import redirect_stderr, redirect_stdout
import sys
import traceback
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import run, check_wav, digest
from evaluate_neon import validate_archive
from summarize_fulltrack import write_atomic


def analyze(args):
    wav, engine, model, sha, output = args.wav, args.engine, args.model, args.sha, args.output
    run(wav, model, sha, output, engine=engine, device=args.device)
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        allowed = {'events.json', 'rejected-events.json', 'events.csv', 'events.mid',
                   'midi-provenance.json', 'consensus.json', 'report.json'}
        if (len(names) != len(set(names)) or set(names) != allowed
                or any(info.file_size > 64 * 1024**2 for info in archive.infolist())
                or sum(info.file_size for info in archive.infolist()) > 128 * 1024**2):
            raise ValueError('invalid ZIP structure or size')
        report, events, rejected = validate_archive(archive, digest(wav), check_wav(wav))
    summary = {
        'duracion_segundos': report['wav']['frames'] / report['wav']['sample_rate'],
        'motor': engine,
        'dispositivo': report['execution_device']['device'],
        'notas': sum(event.get('role') != 'percussion' for event in events),
        'percusion': sum(event.get('role') == 'percussion' for event in events),
        'cuarentenas': rejected,
        'abstenciones_midi': report['midi_abstained'],
        'tiempo_inferencia_segundos': report['inference_seconds'],
        'wav_sha256': report['wav_sha256'],
        'modelo_sha256': report['model_sha256'],
        'estado_cientifico': 'Sin referencia: precisión no medida; selección automática bloqueada',
    }
    write_atomic(Path(output).with_name('summary.json'), summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('wav', 'engine', 'model', 'sha', 'output'):
        parser.add_argument(name)
    parser.add_argument('--device', choices=('cpu', 'cuda'), default='cpu')
    parser.add_argument('--log', type=Path)
    args = parser.parse_args()
    if args.log is None:
        analyze(args)
        return 0
    with args.log.open('x', encoding='utf-8', buffering=1) as log, redirect_stdout(log), redirect_stderr(log):
        try:
            analyze(args)
        except Exception:
            traceback.print_exc()
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

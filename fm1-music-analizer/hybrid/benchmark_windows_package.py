"""Diagnóstico Dettato stock con la misma mezcla completa en Windows y Linux."""

import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
import wave
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'windows'))
from instalar import isolated_env, sha, verify_models
from summarize_fulltrack import summarize

SONG = 'https://sagamusix.de/download/trilithon/flac/'
FLAC_SHA = '47dfe26bcdbc1d1067be10d07cbe8d7938a8cb7ad1d2850e1800a68f8f27b0c9'
PCM_SHA = '7e8aea6802fbf67a671aad857dfbaceb978559ac367aca3a27cc755537c55342'
FRAMES, CHANNELS, RATE = 10715328, 2, 44100
MEMORY_LIMIT = 6 * 1024**3


def prepare(root):
    import soundfile as sf

    root.mkdir()
    source = root / 'trilithon.flac'
    request = urllib.request.Request(SONG, headers={'User-Agent': 'FM1 research benchmark'})
    with urllib.request.urlopen(request, timeout=120) as response, source.open('xb') as target:
        shutil.copyfileobj(response, target, 1024**2)
    if sha(source) != FLAC_SHA:
        raise ValueError('la descarga FLAC no coincide con la fuente fijada')
    digest = hashlib.sha256()
    with sf.SoundFile(source) as source_audio, wave.open(str(root / 'trilithon.wav'), 'wb') as target:
        if (source_audio.frames, source_audio.channels, source_audio.samplerate) != (FRAMES, CHANNELS, RATE):
            raise ValueError('geometría distinta a la mezcla completa')
        target.setparams((CHANNELS, 3, RATE, FRAMES, 'NONE', 'not compressed'))
        for block in source_audio.blocks(blocksize=65536, dtype='int32', always_2d=True):
            raw = block.astype('<i4', copy=False)
            digest.update(raw.tobytes())
            target.writeframesraw(raw.view('uint8').reshape(-1, 4)[:, 1:].tobytes())
    if digest.hexdigest() != PCM_SHA:
        raise ValueError('PCM decodificado distinto a la referencia')
    print(f'Trilithon completo: {FRAMES} tramas, SHA PCM {PCM_SHA}', flush=True)


@contextmanager
def process(command, log):
    if sys.platform == 'win32':
        from windows_worker import start_worker
        with start_worker([*command, '--log', str(log)], memory_bytes=MEMORY_LIMIT,
                          env=isolated_env()) as worker:
            yield worker
    else:
        with log.open('xb') as stream, subprocess.Popen(
            command, stdout=stream, stderr=subprocess.STDOUT, env=isolated_env(),
        ) as worker:
            try:
                yield worker
            finally:
                if worker.poll() is None:
                    worker.kill()


def tree_rss(pid):
    import psutil

    try:
        root = psutil.Process(pid)
    except psutil.NoSuchProcess:
        return 0
    rss = 0
    for member in [root, *root.children(recursive=True)]:
        try:
            rss += member.memory_info().rss
        except psutil.NoSuchProcess:
            continue
    return rss


def run(root, models, report):
    import torch

    if torch.version.cuda is not None:
        raise ValueError('se requiere el perfil Torch CPU')
    verify_models(models)
    wav, output, log = root / 'trilithon.wav', root / 'result.zip', root / 'engine.log'
    if sha(root / 'trilithon.flac') != FLAC_SHA:
        raise ValueError('la entrada ya no coincide')
    sha_model = sha(models / 'manifest.json')
    command = [sys.executable, str(HERE / 'rpi4' / 'run_engine.py'), str(wav), 'dettato',
               str(models / 'manifest.json'), sha_model, str(output), '--device', 'cpu']
    free_before = peak_free_drop = shutil.disk_usage(root).free
    peak_rss = samples = 0
    start = time.monotonic()
    with process(command, log) as worker:
        while True:
            peak_rss = max(peak_rss, tree_rss(worker.pid))
            peak_free_drop = min(peak_free_drop, shutil.disk_usage(root).free)
            samples += 1
            try:
                exit_code = worker.wait(timeout=0.5)
            except (subprocess.TimeoutExpired, TimeoutError):
                continue
            break
        peak_commit = worker.peak_job_memory() if sys.platform == 'win32' else None
    wall = time.monotonic() - start
    if exit_code:
        raise RuntimeError(f'Dettato terminó con código {exit_code}: {log.read_bytes()[-4096:].decode("utf-8", "replace")}')
    validation = summarize(wav, output)
    with zipfile.ZipFile(output) as archive:
        engine_report = json.loads(archive.read('report.json'))
        members = {name: hashlib.sha256(archive.read(name)).hexdigest()
                   for name in sorted(archive.namelist()) if name != 'report.json'}
    if engine_report['execution_device']['device'] != 'cpu' or validation['model_sha256'] != sha_model:
        raise ValueError('dispositivo o modelo inesperados')
    remaining_temps = list(root.glob('.fm1-*.tmp'))
    if remaining_temps or not validation['events']:
        raise ValueError('temporales residuales o análisis sin emisiones')
    data = {
        'system': platform.system(), 'python': platform.python_version(), 'torch': torch.__version__,
        'wav_sha256': validation['wav_sha256'], 'pcm_sha256': PCM_SHA, 'model_sha256': sha_model,
        'duration_seconds': validation['duration_seconds'], 'exit_code': exit_code, 'samples': samples,
        'seconds_worker': round(wall, 3), 'seconds_inference': engine_report['inference_seconds'],
        'peak_sampled_tree_rss_bytes': peak_rss, 'windows_peak_job_commit_bytes': peak_commit,
        'volume_free_before_bytes': free_before, 'peak_sampled_volume_free_drop_bytes': free_before - peak_free_drop,
        'sizes_bytes': {path.name: path.stat().st_size for path in (wav, output, log, root / 'summary.json')},
        'events': validation['events'], 'quarantines': validation['quarantines'],
        'midi_exported': validation['midi_exported'], 'midi_abstained': validation['midi_abstained'],
        'member_sha256': members,
    }
    encoded = json.dumps(data, indent=2, allow_nan=False)
    report.write_text(encoded + '\n', encoding='utf-8')
    print(encoded, flush=True)


def compare(linux, windows):
    a, b = [json.loads(path.read_text(encoding='utf-8-sig')) for path in (linux, windows)]
    for key in ('wav_sha256', 'pcm_sha256', 'model_sha256', 'duration_seconds', 'torch'):
        if a[key] != b[key]:
            raise ValueError(f'no se puede comparar: {key} distinto')
    if a['system'] != 'Linux' or b['system'] != 'Windows':
        raise ValueError('se requieren las dos plataformas')
    left, right = a['member_sha256'], b['member_sha256']
    if left.keys() != right.keys():
        raise ValueError('faltan miembros de exportación')
    print(json.dumps({
        'equal_members': [name for name in left if left[name] == right[name]],
        'different_members': [name for name in left if left[name] != right[name]],
        'counts': {key: {'linux': a[key], 'windows': b[key]} for key in
                   ('events', 'quarantines', 'midi_exported', 'midi_abstained')},
        'scope': 'WAV y modelo idénticos, SHA por miembro. El informe de tiempos se excluye.',
    }, indent=2, ensure_ascii=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    arg = modes.add_parser('prepare')
    arg.add_argument('root', type=Path)
    arg = modes.add_parser('run')
    for name in ('root', 'models', 'report'):
        arg.add_argument(name, type=Path)
    arg = modes.add_parser('compare')
    for name in ('linux', 'windows'):
        arg.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.mode == 'prepare':
        prepare(args.root)
    elif args.mode == 'run':
        run(args.root, args.models, args.report)
    else:
        compare(args.linux, args.windows)

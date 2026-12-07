"""Authorization, execution and validation around the frozen Dettato runner."""

from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

from admission import approvals
from corpus import verify_corpus
from fixture import CASE_ID, COMMANDS, DELAY, MARKERS, PREROLL, generate
from manifest import asset_path, json_bytes, parse_json, read_json, verify
from wave_qa import file_sha

DETTATO_SHA = '0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52'
HYBRID = Path(__file__).resolve().parents[1] / 'hybrid'
BASELINE = Path(__file__).with_name('stock-baseline.json')
ZIP_NAMES = {'events.json', 'events.csv', 'events.mid', 'rejected-events.json', 'midi-provenance.json',
             'consensus.json', 'report.json'}


def interpreter_candidate(executable, cwd, *, windows):
    """Make a path absolute with native path rules before a child cwd change."""
    from pathlib import PurePosixPath, PureWindowsPath
    import ntpath
    import posixpath

    path_type, path_ops = (PureWindowsPath, ntpath) if windows else (PurePosixPath, posixpath)
    raw = os.fspath(executable)
    reference = path_type(raw)
    if reference.drive and not reference.is_absolute():
        raise ValueError('drive-relative Python paths are ambiguous')
    path = path_ops.normpath(path_ops.join(os.fspath(cwd), raw))
    explicit = reference.is_absolute() or bool(path_ops.dirname(raw))
    return path, explicit


def resolve_python(executable, *, cwd=None):
    """Resolve relative arguments before changing cwd, retaining a venv launcher."""
    cwd = Path.cwd() if cwd is None else cwd
    path, explicit = interpreter_candidate(executable, cwd, windows=os.name == 'nt')
    selected = Path(path)
    if not explicit and not selected.is_file():
        located = shutil.which(os.fspath(executable))
        if not located:
            raise ValueError('Python executable was not found')
        selected = Path(os.path.abspath(located))
    if not selected.is_file() or (os.name == 'nt' and selected.suffix.lower() != '.exe'):
        raise ValueError('path must name an executable Python interpreter')
    return selected


def stock_identity(hybrid):
    baseline = read_json(BASELINE)
    actual, canonical = {}, {}
    for name in baseline['files']:
        data = asset_path(hybrid, name).read_bytes()
        actual[name] = sha256(data).hexdigest()
        canonical[name] = (actual[name] if name == 'DETTATO-MANIFEST.json'
                           else sha256(data.replace(b'\r\n', b'\n')).hexdigest())
    if canonical != baseline['files']:
        raise ValueError('stock engine files differ from the pinned baseline')
    return {'commit': baseline['commit'], 'files': actual}



def runtime_identity(executable, cwd):
    script = """import hashlib, importlib.metadata as md, json, sys
names = ('dettato', 'torch', 'numpy', 'scipy', 'pretty_midi', 'soundfile', 'mido', 'jsonschema')
packages = {}
for name in names:
    package = md.distribution(name)
    record = package.read_text('RECORD')
    if record is None:
        raise SystemExit('missing installation RECORD: ' + name)
    packages[name] = {'version': package.version, 'record_sha256': hashlib.sha256(record.encode()).hexdigest()}
print(json.dumps({'python': sys.version, 'platform': sys.platform, 'packages': packages}))
"""
    completed = subprocess.run([str(executable), '-I', '-B', '-c', script],
                               cwd=cwd, capture_output=True, check=True)
    identity = parse_json(completed.stdout)
    if identity['packages']['dettato']['version'] != '2.0.1':
        raise ValueError('expected Dettato 2.0.1 runtime')
    return identity


def validate_result(archive, mix, hybrid):
    """Validate the entire worker export using the unchanged archive validator."""
    stock_identity(hybrid)
    # Validation loads verified public baseline source. Analysis is executed
    # separately in the selected Python environment.
    sys.path.insert(0, str(hybrid.resolve()))
    try:
        from evaluate_neon import validate_archive
        from pipeline import check_wav
        try:
            with zipfile.ZipFile(archive) as result:
                infos = result.infolist()
                if (set(result.namelist()) != ZIP_NAMES or len(infos) != len(ZIP_NAMES)
                        or any(info.file_size > 64 * 1024**2 for info in infos)
                        or sum(info.file_size for info in infos) > 128 * 1024**2):
                    raise ValueError('invalid result ZIP inventory or size')
                report, rows, rejected = validate_archive(result, file_sha(mix), check_wav(mix))
        except (zipfile.BadZipFile, RuntimeError) as error:
            raise ValueError('invalid result ZIP') from error
    finally:
        sys.path.pop(0)
    if (report['engine'] != 'dettato' or report.get('model_sha256') != DETTATO_SHA
            or report.get('execution_device', {}).get('device') != 'cpu'):
        raise ValueError('expected a Dettato CPU archive with the pinned model')
    return report, rows, rejected


def validate_summary(path, report, rows, rejected):
    summary = read_json(path)
    expected = {'motor': 'dettato', 'dispositivo': 'cpu',
                'duracion_segundos': report['wav']['frames'] / report['wav']['sample_rate'],
                'wav_sha256': report['wav_sha256'], 'modelo_sha256': DETTATO_SHA,
                'notas': sum(row.get('role') != 'percussion' for row in rows),
                'percusion': sum(row.get('role') == 'percussion' for row in rows),
                'cuarentenas': rejected, 'abstenciones_midi': report['midi_abstained'],
                'tiempo_inferencia_segundos': report['inference_seconds']}
    if not isinstance(summary, dict) or any(summary.get(key) != value for key, value in expected.items()):
        raise ValueError('worker summary does not match the verified result ZIP')


def launch_verified(mix_source, input_sha, corpus_sha, registry_sha, model, hybrid, python, output):
    executable = resolve_python(python)
    working = hybrid.resolve()
    model = model.resolve()
    output = output.resolve()
    stock = stock_identity(working)
    if file_sha(model) != DETTATO_SHA:
        raise ValueError('model manifest hash differs from Dettato stock')
    configuration = {'engine': 'dettato', 'device': 'cpu', 'baseline': stock,
                     'interpreter_sha256': file_sha(executable), 'model_manifest_sha256': DETTATO_SHA,
                     'python_flags': ['-I', '-B']}
    with (TemporaryDirectory(prefix='steppa input ') as temp_input,
          TemporaryDirectory(prefix='steppa output ', dir=output.parent) as temp_output):
        isolated = Path(temp_input)
        staging = Path(temp_output)
        mix = isolated / 'mix.wav'
        result = staging / 'result.zip'
        summary = staging / 'summary.json'
        shutil.copyfile(mix_source, mix)
        if file_sha(mix) != input_sha:
            raise ValueError('mix differs from sealed input')
        configuration['runtime'] = runtime_identity(executable, isolated)
        subprocess.run([str(executable), *configuration['python_flags'],
                        str(working / 'rpi4' / 'run_engine.py'), str(mix), 'dettato', str(model),
                        DETTATO_SHA, str(result), '--device', 'cpu'], cwd=isolated, check=True)
        if (file_sha(mix) != input_sha or file_sha(model) != DETTATO_SHA
                or file_sha(executable) != configuration['interpreter_sha256']
                or stock_identity(working) != stock
                or runtime_identity(executable, isolated) != configuration['runtime']):
            raise ValueError('inference input or configuration changed during execution')
        report, rows, rejected = validate_result(result, mix, working)
        validate_summary(summary, report, rows, rejected)
        receipt = {'schema': 'FM1-STEPPA-INFERENCE/1', 'wav_sha256': input_sha,
                   'corpus_sha256': corpus_sha, 'registry_sha256': registry_sha,
                   'configuration': configuration, 'configuration_sha256': sha256(json_bytes(configuration)).hexdigest(),
                   'result_sha256': file_sha(result), 'summary_sha256': file_sha(summary)}
        receipt_bytes = json_bytes(receipt)
        (staging / 'receipt.json').write_bytes(receipt_bytes)
        output.mkdir()
        try:
            for name in ('result.zip', 'summary.json', 'receipt.json'):
                os.replace(staging / name, output / name)
        except OSError:
            shutil.rmtree(output)
            raise
    return sha256(receipt_bytes).hexdigest()


def run_engine(root, seal_sha, model, hybrid, python, output, *, registry_path=None, registry_sha=None):
    if not registry_path or not registry_sha:
        raise ValueError('BLOCKED_RIGHTS: an independently pinned approval registry is required')
    if output.resolve().is_relative_to(root.resolve()):
        raise ValueError('result directory must be outside the case package')
    document = verify_corpus(root, seal_sha, approvals(registry_path, registry_sha), real=True)
    mix = next(asset for asset in document['assets'] if asset['asset_id'] == 'repeat1-mix')
    return launch_verified(asset_path(root, mix['relpath']), mix['sha256'], seal_sha, registry_sha,
                           model, hybrid, python, output)


def verify_receipt(root, expected_sha, *, wav_sha, corpus_sha, registry_sha, hybrid):
    data = asset_path(root, 'receipt.json').read_bytes()
    if sha256(data).hexdigest() != expected_sha:
        raise ValueError('inference receipt SHA-256 mismatch')
    receipt = parse_json(data)
    if (receipt.get('schema') != 'FM1-STEPPA-INFERENCE/1'
            or receipt.get('wav_sha256') != wav_sha or receipt.get('corpus_sha256') != corpus_sha
            or receipt.get('registry_sha256') != registry_sha):
        raise ValueError('inference receipt belongs to a different case, authorization or mix')
    config = receipt.get('configuration', {})
    if (sha256(json_bytes(config)).hexdigest() != receipt.get('configuration_sha256')
            or config.get('baseline') != stock_identity(hybrid) or config.get('engine') != 'dettato'
            or config.get('device') != 'cpu' or config.get('model_manifest_sha256') != DETTATO_SHA
            or config.get('runtime', {}).get('packages', {}).get('dettato', {}).get('version') != '2.0.1'):
        raise ValueError('inference receipt configuration mismatch')
    for key, name in (('result_sha256', 'result.zip'), ('summary_sha256', 'summary.json')):
        if file_sha(asset_path(root, name)) != receipt.get(key):
            raise ValueError('inference output hash differs from receipt')
    return receipt


def score_control(root, seal_sha, archive):
    """Smoke-test the evaluation bridge using only the fixture’s known commands."""
    from hybrid import Event, evaluate, event_from_dict

    manifest = verify(root, seal_sha)
    if manifest['recipe']['id'] != CASE_ID or manifest['technical_status'] != 'checks_passed':
        raise ValueError('control evaluator requires the admitted S04 transport fixture')
    mix = root / 'repeat1' / 'mix.wav'
    mix_qa = manifest['buses']['mix']
    with TemporaryDirectory(prefix='steppa-oracle-') as temporary:
        oracle = Path(temporary) / 'oracle'
        generate(oracle)
        for actual, expected in ((root / 'source.mid', oracle / 'source.mid'),
                                 (mix, oracle / 'repeat1' / 'mix.wav'),
                                 (root / 'repeat1' / 'mix.sync.wav', oracle / 'repeat1' / 'mix.sync.wav')):
            if file_sha(actual) != file_sha(expected):
                raise ValueError('control source, mix or calibration differs from fixture')
    rate = mix_qa['audio']['sample_rate']
    offset = (manifest['recipe']['preroll_frames'] + mix_qa['calibration'][0]['offset_frames'][0]) / rate
    if (manifest['recipe']['preroll_frames'] != PREROLL
            or manifest['recipe']['calibration']['marker_frames'] != MARKERS
            or mix_qa['calibration'][0]['offset_frames'] != [DELAY, DELAY]):
        raise ValueError('control timing differs from fixture')
    reference = [Event(pitch, onset + offset, end + offset, 's04-command-control')
                 for pitch, onset, end in COMMANDS]
    _, predictions, _ = validate_result(archive, mix, HYBRID)
    pitched = [event_from_dict(row) for row in predictions if row.get('role') != 'percussion']
    return {'scope': 'synthetic control against command timing', 'archive_sha256': file_sha(archive),
            'manifest_sha256': seal_sha, 'unscored_percussion': len(predictions) - len(pitched),
            'onset': evaluate(reference, pitched),
            'complete_detected_end_vs_command': evaluate(reference, pitched, offset_mode='mirex')}

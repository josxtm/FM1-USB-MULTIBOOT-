"""Reuse the frozen Dettato runner and evaluator from an independent process."""

from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import zipfile

from fixture import CASE_ID, COMMANDS, DELAY, MARKERS, PREROLL, generate
from manifest import verify
from wave_qa import file_sha

DETTATO_SHA = '0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52'
HYBRID = Path(__file__).resolve().parents[1] / 'hybrid'


def run_engine(root, seal_sha, model, hybrid, python, output):
    manifest = verify(root, seal_sha)
    if manifest['technical_status'] != 'checks_passed':
        raise ValueError('package has unresolved repeat, clipping or alignment checks')
    # Preserve the input used for analysis even if the source package is overwritten.
    with TemporaryDirectory(prefix='steppa-input-') as temporary:
        mix = Path(temporary) / 'mix.wav'
        shutil.copyfile(root / 'repeat1' / 'mix.wav', mix)
        expected = manifest['buses']['mix']['audio']['repeats'][0]['wav_sha256']
        if file_sha(mix) != expected:
            raise ValueError('mix differs from sealed input')
        output.mkdir()
        try:
            subprocess.run([python, str(hybrid.resolve() / 'rpi4' / 'run_engine.py'),
                            str(mix), 'dettato', str(model.resolve()), DETTATO_SHA,
                            str(output.resolve() / 'result.zip'), '--device', 'cpu'],
                           cwd=temporary, check=True)
        except (OSError, subprocess.CalledProcessError):
            shutil.rmtree(output)
            raise


def score_control(root, seal_sha, archive):
    """Smoke-test the evaluation bridge using only the fixture’s known commands."""
    from evaluate_neon import validate_archive
    from hybrid import Event, evaluate, event_from_dict
    from pipeline import check_wav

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
    with zipfile.ZipFile(archive) as result:
        if sum(item.file_size for item in result.infolist()) > 128 * 1024**2:
            raise ValueError('oversize engine archive')
        report, predictions, _ = validate_archive(result, mix_qa['audio']['repeats'][0]['wav_sha256'],
                                                  check_wav(mix))
    if report['engine'] != 'dettato' or report.get('execution_device', {}).get('device') != 'cpu':
        raise ValueError('expected a Dettato CPU archive')
    pitched = [event_from_dict(row) for row in predictions if row.get('role') != 'percussion']
    return {'scope': 'synthetic control against command timing', 'archive_sha256': file_sha(archive),
            'manifest_sha256': seal_sha, 'unscored_percussion': len(predictions) - len(pitched),
            'onset': evaluate(reference, pitched),
            'complete_detected_end_vs_command': evaluate(reference, pitched, offset_mode='mirex')}

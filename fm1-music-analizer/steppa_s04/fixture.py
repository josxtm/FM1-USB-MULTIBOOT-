"""Generate one original transport control. Its patterns are outside the pilot."""

from pathlib import Path
import platform
import wave

from mido import Message, MetaMessage, MidiFile, MidiTrack

from manifest import json_bytes
from wave_qa import file_sha

CASE_ID = 's04-transport-control'
RATE = 44100
FRAMES = 44100
PREROLL = 2205
TAIL = 4410
DELAY = 32
MARKERS = [4096, 32768]
# Literal oracle, independent of the SMF parser. Times exclude pre-roll and delay.
COMMANDS = [(48, 0.0, 0.25), (48, 0.25, 0.5), (67, 0.5, 0.7)]


def write_wav(path, frames):
    with wave.open(str(path), 'wb') as stream:
        stream.setparams((2, 3, RATE, 0, 'NONE', 'not compressed'))
        stream.writeframes(b''.join(value.to_bytes(3, 'little', signed=True) * 2 for value in frames))


def render_control(folder):
    parts = {bus: [0] * FRAMES for bus in ('bass', 'lead')}
    for pitch, onset, end in COMMANDS:
        bus = 'bass' if pitch == 48 else 'lead'
        start = round(onset * RATE) + PREROLL + DELAY
        stop = round(end * RATE) + PREROLL + DELAY
        period = 168 if bus == 'bass' else 56
        for index in range(start, stop):
            parts[bus][index] = 550000 if (index - start) % period < period // 2 else -550000
    # Deliberate mix gain distinguishes this export from an exact stem sum.
    parts['mix'] = [(x + y) * 3 // 4 for x, y in zip(parts['bass'], parts['lead'], strict=True)]
    sync = [0] * FRAMES
    for marker in MARKERS:
        sync[marker + DELAY] = 3000000
    folder.mkdir()
    for bus, signal in parts.items():
        write_wav(folder / f'{bus}.wav', signal)
        write_wav(folder / f'{bus}.sync.wav', sync)


def generate(root):
    root.mkdir()
    (root / 'fixture.py').write_bytes(Path(__file__).read_bytes())
    source = root / 'source.mid'
    mid = MidiFile(type=1, ticks_per_beat=480)
    mid.tracks.append(MidiTrack([MetaMessage('set_tempo', tempo=500000),
                                MetaMessage('time_signature', numerator=4, denominator=4),
                                MetaMessage('set_tempo', tempo=400000, time=480)]))
    mid.tracks.append(MidiTrack([
        Message('program_change', channel=0, program=24),
        Message('note_on', channel=0, note=48, velocity=1),
        Message('control_change', channel=0, control=74, value=90, time=120),
        Message('control_change', channel=0, control=64, value=0),
        Message('note_on', channel=0, note=48, velocity=0, time=120),
        Message('note_on', channel=0, note=48, velocity=86),
        Message('note_off', channel=0, note=48, velocity=64, time=240),
    ]))
    mid.tracks.append(MidiTrack([
        Message('control_change', channel=3, control=101, value=0),
        Message('control_change', channel=3, control=100, value=0),
        Message('control_change', channel=3, control=6, value=2),
        Message('note_on', channel=3, note=67, velocity=92, time=480),
        Message('pitchwheel', channel=3, pitch=-4096, time=120),
        Message('note_off', channel=3, note=67, velocity=47, time=120),
    ]))
    mid.save(source)

    for number in (1, 2):
        render_control(root / f'repeat{number}')

    recipe = {'id': CASE_ID, 'midi_sha256': file_sha(source),
              'provenance': {'source_kind': 'own_smf',
                             'source': 'original S04 synthetic transport control',
                             'rights': 'original fixtures authored for this S04 contribution'},
              'renderer': {'name': 'S04 integer PCM control', 'version': '1',
                           'environment': f'{platform.system()} {platform.machine()} Python {platform.python_version()}',
                           'settings': '44.1 kHz stereo PCM24, integer square waves, mix gain 3/4',
                           'artifacts': {'fixture.py': file_sha(Path(__file__))}},
              'buses': {'mix': 'mix', 'bass': 'bass', 'lead': 'lead'},
              'routing': [{'track': 1, 'channel': 1, 'bus': 'bass', 'instrument': 'square control'},
                          {'track': 2, 'channel': 4, 'bus': 'lead', 'instrument': 'square control'}],
              'preroll_frames': PREROLL, 'tail_frames': TAIL,
              'activity': {'first_active_frames': {'mix': PREROLL + DELAY, 'bass': PREROLL + DELAY,
                                                   'lead': PREROLL + DELAY + RATE // 2}},
              'calibration': {'method': 'two external impulses before known fixture delay',
                              'marker_frames': MARKERS, 'radius_frames': 128, 'min_peak_fs': 0.1,
                              'alignment_tolerance_frames': 0}}
    (root / 'recipe.json').write_bytes(json_bytes(recipe))

    case = {'case_id': CASE_ID, 'split': 'development', 'source_kind': 'own_smf',
            'group_id': 's04-control', 'source_revision': 'original S04 fixture generation',
            'profile_id': 's04-synthetic-control', 'evidence_ids': ['original control oracle'],
            'routes': [{'route_id': 'bass', 'track_index': 1, 'channel': 1, 'role': 'bass_1',
                        'bus': 'bass', 'patch_ref': 'square control', 'ref_scope': 'exhaustive'},
                       {'route_id': 'lead', 'track_index': 2, 'channel': 4, 'role': 'lead',
                        'bus': 'lead', 'patch_ref': 'square control', 'ref_scope': 'exhaustive'}],
            'acoustic': [], 'split_seal_ref': None, 'prior_bank_refs': []}
    (root / 'case.json').write_bytes(json_bytes(case))

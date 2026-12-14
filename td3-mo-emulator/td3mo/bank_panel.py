"""Offline semantic panel backed by a private, persistent synthetic SysEx bank."""
from copy import deepcopy
from pathlib import Path
from .commander_adapter import normalize
from .device import ADDRESSES, VirtualDevice
from .panel import Panel, single
from .track import compile_track
from .vendor.commander_protocol import (Step, Time, Pattern, decode_pattern,
                                        encode_pattern, msg_pattern, pattern_from_message)
from .virtual import ACK, frame


def _read(device, address):
    g, s = address
    group, slot, raw = pattern_from_message(device.exchange(frame(0x77, bytes(address))))
    if (group, slot) != (g, s):
        raise ValueError('bank reply address mismatch')
    return raw


def _musical(pattern):
    """Only note steps carry independent pitch, accent and slide information."""
    return (pattern['triplet'], tuple(
        (step['time'], step['note'], step.get('accent', False), step.get('slide', False))
        if step['time'] == 'note' else (step['time'],) for step in pattern['steps']))


def _encode_edit(pattern, raw):
    old = decode_pattern(raw)
    steps = list(old.steps)
    for i, step in enumerate(pattern['steps']):
        kind = Time(step['time'])
        if kind is not Time.NOTE:
            if step.get('accent', False) or step.get('slide', False):
                raise ValueError('non-note step cannot store accent or slide')
            steps[i] = Step(time=kind)
            continue
        pitch = step['note']
        if not 24 <= pitch <= 60:
            raise ValueError('pitch outside virtual bank encoding (MIDI 24..60)')
        # Prefer existing enharmonic octave spelling when the note is unchanged.
        previous = old.steps[i]
        if previous.time is Time.NOTE and previous.midi_note == pitch:
            note, transpose = previous.note, previous.transpose
        elif pitch == 60:
            note, transpose = 12, 2
        else:
            transpose, note = divmod(pitch - 24, 12)
        steps[i] = Step(note=note, transpose=transpose,
                        accent=step.get('accent', False), slide=step.get('slide', False), time=kind)
    result = encode_pattern(Pattern(steps=steps, length=len(pattern['steps']),
                                    triplet=pattern['triplet']), template=raw)
    if _musical(normalize(result)) != _musical(pattern):
        raise ValueError('pattern failed codec roundtrip')
    return result


class BankPanel(Panel):
    """Owns an isolated VirtualDevice. No external device, port or hardware access.

    Bank edits commit only after encoding and read-back verification. Tracks,
    mode, selected pattern and clock policy remain session-local; snapshots
    persist exactly the original virtual bank schema, not physical Track Mode.
    """
    def __init__(self, snapshot=None):
        self._device = VirtualDevice() if snapshot is None else VirtualDevice.from_snapshot(snapshot)
        super().__init__({a: normalize(_read(self._device, a)) for a in ADDRESSES})

    def read_pattern(self):
        return deepcopy(self._patterns[self._address])

    def write_pattern(self, pattern):
        self._idle()
        if self._mode != 'pattern_write':
            raise ValueError('not in pattern write mode')
        compile_track(single(self._address), {self._address: pattern})
        original = _read(self._device, self._address)
        # An unchanged edit must preserve the entire wire image, including
        # alternate pitch encodings and unused bits in known fields.
        if _musical(normalize(original)) == _musical(pattern):
            if any(s['time'] != 'note' and (s.get('accent') or s.get('slide')) for s in pattern['steps']):
                raise ValueError('non-note step cannot store accent or slide')
            return
        raw = _encode_edit(pattern, original)
        candidate = VirtualDevice.from_snapshot(self._device.snapshot())
        if candidate.exchange(msg_pattern(*self._address, raw)) != ACK:
            raise ValueError('virtual bank write rejected')
        decoded = normalize(_read(candidate, self._address))
        if _musical(decoded) != _musical(pattern):
            raise ValueError('virtual bank read-back mismatch')
        self._device = candidate
        self._patterns[self._address] = decoded
        self._transport = None

    def bank_snapshot(self):
        return self._device.snapshot()

    def save_bank(self, path):
        self._device.save(path)

    @classmethod
    def load_bank(cls, path):
        with Path(path).open('rb') as f:
            return cls(f.read(40001))

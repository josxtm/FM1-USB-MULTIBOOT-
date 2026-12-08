"""Pure offline observers. No MIDI ports, network, transmission or mutation of inputs."""
import hashlib
from collections import Counter
from functools import lru_cache
from pathlib import Path
from core.engine import load, recognize, transpose

CAT = Path(__file__).parent / 'core/catalog.json'
SHA = 'd9e08c1ff738dbce5a01c3ca750c952b1ad718483b292dd8dd468b33b669f424'

def catalogue():
    if hashlib.sha256(CAT.read_bytes()).hexdigest() != SHA:
        raise ValueError('catalogue hash mismatch')
    return load(CAT)

def integer(n, low, high):
    if type(n) is not int or not low <= n <= high:
        raise ValueError('integer outside limits')
    return n

def annotate_pattern(events, scale_id, root):
    """Explicit scale; only own already-decoded notes with explicit musical role."""
    integer(root, 0, 11)
    c = catalogue()
    entry = next((e for e in c['scales'] if e['id'] == scale_id), None)
    if entry is None:
        raise ValueError('unknown scale id')
    allowed = set(transpose(entry, root))
    rows = []
    for i, e in enumerate(events):
        if set(e) != {'role', 'midi', 'start_tick', 'duration_tick'}:
            raise ValueError('invalid note schema')
        n = integer(e['midi'], 0, 127)
        integer(e['start_tick'], 0, 2**31-1)
        integer(e['duration_tick'], 1, 2**31-1)
        if e['role'] not in ('pitched', 'control', 'percussion', 'unknown'):
            raise ValueError('unknown role')
        rows.append({'index': i, 'in_scale': n % 12 in allowed if e['role'] == 'pitched' else None})
    return {'catalog_sha256': SHA, 'scale_id': scale_id, 'root': root,
            'allowed_pitch_classes': sorted(allowed), 'annotations': rows,
            'selected_key': None, 'confidence': None}

class Monitor:
    """Replay a copied stream for one source/channel and explicit session epoch.

    Discontinuity or unsupported pitch semantics invalidates state until reset.
    Caller must provide complete ordered messages, not open a second MIDI port.
    """
    def __init__(self, source, channel):
        if not isinstance(source, str) or not source or len(source) > 80:
            raise ValueError('invalid source')
        self.source = source
        self.channel = integer(channel, 1, 16)
        self.cat = catalogue()
        self.reset()

    def reset(self):
        self.notes = Counter()
        self.last = None
        self.valid = False
        self.reason = 'AWAIT_SILENT_BASELINE'

    def begin(self, seq):
        """Only on an externally verified silent, centered, pedal-off baseline."""
        self.reset()
        self.last = integer(seq, 0, 2**53-2)
        self.valid = True
        self.reason = None

    def invalidate(self, reason):
        self.notes.clear()
        self.valid = False
        self.reason = reason

    def feed(self, seq, source, message):
        integer(seq, 0, 2**53-1)
        if source != self.source:
            self.invalidate('SOURCE_MISMATCH')
            return
        if not self.valid:
            return
        if seq != self.last + 1:
            self.invalidate('SEQUENCE_GAP')
            return
        self.last = seq
        if not isinstance(message, (tuple, list)) or not message:
            self.invalidate('MALFORMED'); return
        if any(type(n) is not int or not 0 <= n <= 255 for n in message):
            self.invalidate('MALFORMED'); return
        s = message[0]
        if s in (0xF8, 0xFA, 0xFB, 0xFC, 0xFE) and len(message) == 1:
            return
        if s >= 0xF0:
            self.invalidate('UNSUPPORTED_SYSTEM'); return
        kind = s & 0xF0
        expected = 2 if kind in (0xC0, 0xD0) else 3
        if not 0x80 <= s < 0xF0 or len(message) != expected or any(n > 127 for n in message[1:]):
            self.invalidate('MALFORMED'); return
        if (s & 15) != self.channel-1:
            return
        if kind == 0xE0 and tuple(message[1:]) != (0, 64):
            self.invalidate('PITCH_BEND'); return
        if kind == 0xB0 and (message[1] in (64, 66, 69) and message[2] >= 64 or message[1] in (6, 38, 96, 97, 98, 99, 100, 101, 120, 121, 123, 124, 125, 126, 127)):
            self.invalidate('UNSUPPORTED_CC'); return
        if kind == 0x90 and message[2] != 0:
            if self.notes[message[1]] >= 1:
                self.invalidate('REPEATED_NOTE_ON'); return
            self.notes[message[1]] = 1
        elif kind in (0x80, 0x90):
            if not self.notes[message[1]]:
                self.invalidate('UNMATCHED_NOTE_OFF'); return
            del self.notes[message[1]]

    @lru_cache(maxsize=64)
    def _matches(self, pcs):
        return tuple((r['id'], r['root']) for r in recognize(self.cat, pcs, 'chords', 'exact'))

    def snapshot(self):
        pcs = tuple(sorted({n % 12 for n in self.notes})) if self.valid else ()
        candidates = [{'id': i, 'root': r} for i, r in self._matches(pcs)] if len(pcs) >= 3 else []
        return {'source': self.source, 'channel': self.channel, 'valid': self.valid,
                'reason': self.reason, 'pitch_classes': list(pcs),
                'bass_pc': min(self.notes) % 12 if self.valid and self.notes else None,
                'candidates': candidates, 'selected': None, 'confidence': None}

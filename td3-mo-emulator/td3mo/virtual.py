"""Offline virtual bank and sample-timed pattern scheduler (no physical I/O)."""
from fractions import Fraction

HEADER = bytes.fromhex('f0 00 20 32 00 01 0a')
ACK = HEADER + bytes.fromhex('01 00 00 f7')
NAK = HEADER + bytes.fromhex('01 00 01 f7')


def frame(cmd, payload=b''):
    if not 0 <= cmd < 128 or any(x >= 128 for x in payload):
        raise ValueError('invalid MIDI data')
    return HEADER + bytes([cmd]) + bytes(payload) + b'\xf7'


def empty_payload():
    data = bytearray(112)
    data[2:34] = bytes([1, 8]) * 16
    data[100:102] = bytes([1, 0])
    data[104:112] = bytes([15]) * 8  # all rests
    return bytes(data)


class VirtualBank:
    """Volatile synthetic 64-slot bank; never represents factory/user patterns."""
    def __init__(self):
        self.slots = {(g, s): empty_payload() for g in range(4) for s in range(16)}

    def exchange(self, message):
        msg = bytes(message)
        if len(msg) < 9 or not msg.startswith(HEADER) or msg[-1] != 247 or any(x >= 128 for x in msg[7:-1]):
            raise ValueError('malformed SysEx')
        cmd, data = msg[7], msg[8:-1]
        if cmd not in (0x77, 0x78):
            raise ValueError('unsupported virtual command; no hardware forwarding')
        if len(data) != (2 if cmd == 0x77 else 114):
            raise ValueError('incorrect pattern length')
        address = tuple(data[:2])
        if address not in self.slots:
            return NAK
        if cmd == 0x77:
            return frame(0x78, data + self.slots[address])
        raw = data[2:]
        if any(x > 15 for x in raw) or not 1 <= (raw[100] * 16 + raw[101]) <= 16:
            raise ValueError('invalid pattern payload')
        self.slots[address] = raw
        return ACK


def schedule(steps, bpm=120, sample_rate=48000, triplet=False, bars=1, gate_ratio=0.55):
    """Normalized steps -> logical gate segments. Slide flag belongs to outgoing note.
    Gate ratio and triplet timing are provisional; no hardware timing claim.
    """
    if not 1 <= len(steps) <= 16 or type(bars) is not int or not 1 <= bars <= 64:
        raise ValueError('invalid pattern length or repeats')
    if type(sample_rate) is not int or not 8000 <= sample_rate <= 192000 or not 20 <= bpm <= 400 or not 0 < gate_ratio <= 1:
        raise ValueError('invalid timing')
    for step in steps:
        if step.get('time') not in ('note', 'tie', 'rest', 'tierest'):
            raise ValueError('invalid step type')
        if step['time'] == 'note' and (type(step.get('note')) is not int or not 0 <= step['note'] <= 127):
            raise ValueError('invalid MIDI pitch')
    unit = Fraction(60 * sample_rate, 1) / Fraction(str(bpm)) / (3 if triplet else 4)
    events, note, gate, accent, slide_out = [], 36, False, False, False
    sequence = steps * bars
    for i, step in enumerate(sequence):
        start, end = round(unit * i), round(unit * (i+1))
        kind = step['time']; slide = False; trigger = False
        if kind == 'note':
            slide = gate and slide_out
            note, accent, trigger, gate = step['note'], bool(step.get('accent')), not slide, True
            slide_out = bool(step.get('slide'))
        elif kind != 'tie':
            gate, slide_out, accent = False, False, False
        # A tie cannot resurrect a closed gate. Keep a note through an outgoing slide or tie.
        next_kind = sequence[i+1]['time'] if i+1 < len(sequence) else 'rest'
        hold = next_kind == 'tie' or (next_kind == 'note' and slide_out)
        stop = end if not gate or hold else max(start+1, min(end, start+round((end-start)*gate_ratio)))
        events.append(dict(sample=start, samples=stop-start, note=note, gate=gate, accent=accent if gate else False, slide=slide, trigger=trigger))
        if stop < end:
            events.append(dict(sample=stop, samples=end-stop, note=note, gate=False, accent=False, slide=False, trigger=False))
            gate, slide_out = False, False
    return events


def midi_trace(segments, channel=0, accent_velocity=110):
    """Virtual MIDI trace; note overlap expresses slide. No port access."""
    if type(channel) is not int or not 0 <= channel <= 15 or type(accent_velocity) is not int or not 1 <= accent_velocity <= 127:
        raise ValueError('invalid MIDI channel/velocity')
    trace, held = [], None
    for s in segments:
        t, n = s['sample'], s['note']
        if not s['gate']:
            if held is not None:
                trace.append([t, 0x80 | channel, held, 0]); held = None
        elif held is None or s['trigger'] or held != n:
            if held is not None and not s['slide']:
                trace.append([t, 0x80 | channel, held, 0])
            # Same-note slide cannot be expressed as a distinct overlapping MIDI note.
            if not (held == n and s['slide']):
                trace.append([t, 0x90 | channel, n, accent_velocity if s['accent'] else 80])
                if held is not None and s['slide']:
                    trace.append([t, 0x80 | channel, held, 0])
            held = n
    if held is not None:
        trace.append([segments[-1]['sample'] + segments[-1]['samples'], 0x80 | channel, held, 0])
    return trace

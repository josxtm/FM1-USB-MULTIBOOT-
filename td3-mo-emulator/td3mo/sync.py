"""Offline clock and normalized control traces. Never electrical or physical I/O."""
from fractions import Fraction


def clock_trace(samples, sample_rate=48000, bpm=120, ppq=24):
    if type(samples) is not int or samples < 1:
        raise ValueError('invalid duration')
    if type(sample_rate) is not int or not 8000 <= sample_rate <= 192000:
        raise ValueError('invalid sample rate')
    if not 20 <= bpm <= 400 or type(ppq) is not int or ppq not in (2, 24, 48):
        raise ValueError('unsupported clock parameters')
    if samples > sample_rate * 120:
        raise ValueError('duration exceeds 120 seconds')
    interval = Fraction(60 * sample_rate, 1) / Fraction(str(bpm)) / ppq
    ticks = []
    i = 0
    while True:
        t = round(interval * i)
        if t >= samples:
            break
        ticks.append(t)
        i += 1
    return ticks


def midi_clock(samples, sample_rate=48000, bpm=120):
    return [[0, 0xFA]] + [[t, 0xF8] for t in clock_trace(samples, sample_rate, bpm)] + [[samples, 0xFC]]


def control_trace(segments, origin_note=36):
    """Target pitch in octaves, not volts. No glide waveform or electrical levels."""
    if type(origin_note) is not int or not 0 <= origin_note <= 127:
        raise ValueError('invalid pitch reference')
    events, last, expected = [], None, 0
    for s in segments:
        t, n, length = s['sample'], s['note'], s['samples']
        if type(t) is not int or t != expected or type(length) is not int or length <= 0 or type(n) is not int or not 0 <= n <= 127:
            raise ValueError('invalid or discontinuous segment')
        expected += length
        state = (n, bool(s['gate']), bool(s['accent'] and s['gate']), bool(s['slide'] and s['gate']))
        if state != last or s['trigger']:
            events.append(dict(sample=t, pitch_target_octaves=(n-origin_note)/12, gate=state[1], accent=state[2], slide=state[3], trigger=bool(s['trigger'])))
            last = state
    if last and last[1]:
        events.append(dict(sample=expected, pitch_target_octaves=(last[0]-origin_note)/12, gate=False, accent=False, slide=False, trigger=False))
    return events

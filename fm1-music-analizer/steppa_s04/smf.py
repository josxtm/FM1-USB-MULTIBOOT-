"""Lossless source custody and an ordered diagnostic view of PPQ SMF."""

from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from struct import unpack_from

from mido import MidiFile


def read_smf(path):
    if path.stat().st_size > 16 * 1024**2:
        raise ValueError('SMF exceeds this tool’s 16 MiB inspection limit')
    return inspect_smf(path.read_bytes())


def vlq(data, offset):
    value = 0
    for _ in range(4):
        if offset >= len(data):
            break
        byte = data[offset]
        offset += 1
        value = (value << 7) | (byte & 0x7f)
        if byte < 0x80:
            return value, offset
    raise ValueError('invalid SMF variable-length value')


def wire_events(chunk):
    """Expand running status while retaining the original status and payload bytes."""
    position = 0
    running = None
    while position < len(chunk):
        delta, position = vlq(chunk, position)
        if position == len(chunk):
            raise ValueError('missing SMF event status')
        marker = chunk[position]
        if marker >= 0x80:
            status = marker
            position += 1
        elif running is not None:
            status = running
        else:
            raise ValueError('SMF data without running status')
        if 0x80 <= status <= 0xef:
            running = status
            length = 1 if status >> 4 in (0xc, 0xd) else 2
            prefix = b''
        elif status in (0xf0, 0xf7, 0xff):
            running = None
            if status == 0xff:
                prefix = chunk[position:position + 1]
                if not prefix:
                    raise ValueError('missing SMF meta type')
                position += 1
            else:
                prefix = b''
            length, position = vlq(chunk, position)
        else:
            raise ValueError('unsupported event status in SMF')
        endpoint = position + length
        if endpoint > len(chunk):
            raise ValueError('SMF event payload exceeds track')
        yield delta, f'{status:02x}', (prefix + chunk[position:endpoint]).hex()
        position = endpoint


def inspect_smf(data):
    if len(data) < 14 or data[:8] != b'MThd\x00\x00\x00\x06':
        raise ValueError('expected a standard six-byte SMF header')
    kind, count, ppq = unpack_from('>HHH', data, 8)
    if kind not in (0, 1) or not count or (kind == 0 and count != 1):
        raise ValueError('expected synchronous SMF format 0 or 1')
    if not 1 <= ppq <= 0x7fff:
        raise ValueError('expected PPQ timing; SMPTE requires a separate contract')

    tracks = []
    position = 14
    tempos = {}
    for track_index in range(count):
        if data[position:position + 4] != b'MTrk' or position + 8 > len(data):
            raise ValueError('missing SMF track chunk')
        size, = unpack_from('>I', data, position + 4)
        end = position + 8 + size
        if end > len(data):
            raise ValueError('truncated SMF track chunk')
        # Bound each parser invocation to its own chunk, even for malformed events.
        header = data[:8] + b'\x00\x00\x00\x01' + data[12:14]
        try:
            track = MidiFile(file=BytesIO(header + data[position:end]), clip=False).tracks[0]
        except (EOFError, OSError, ValueError, IndexError, KeyError) as error:
            raise ValueError(f'invalid SMF track {track_index}') from error
        wire = list(wire_events(data[position + 8:end]))
        position = end
        if len(wire) != len(track):
            raise ValueError('SMF semantic and raw event counts disagree')
        if not track or track[-1].type != 'end_of_track' or any(m.type == 'end_of_track' for m in track[:-1]):
            raise ValueError(f'track {track_index} requires one final End of Track')

        events = []
        tick = 0
        for ordinal, (message, (delta, status, payload)) in enumerate(zip(track, wire, strict=True)):
            if delta != message.time:
                raise ValueError('SMF semantic and raw delta ticks disagree')
            tick += message.time
            fields = message.dict()
            del fields['time']
            # Normalize tuple-valued fields for a stable JSON round trip.
            if isinstance(fields.get('data'), tuple):
                fields['data'] = list(fields['data'])
            if message.type == 'set_tempo':
                if not message.tempo or (kind == 1 and track_index != 0):
                    raise ValueError('tempo must be positive and in the conductor track')
                if tick in tempos and tempos[tick] != message.tempo:
                    raise ValueError('BLOCKED_TIMING: contradictory tempo at the same tick')
                tempos[tick] = message.tempo
            events.append({'event_id': f'e:{track_index}:{ordinal}', 'ordinal': ordinal,
                           'tick': tick, 'delta_ticks': message.time, 'message': fields,
                           'status_hex': status, 'data_hex': payload})
        channels = sorted({event['message']['channel'] for event in events if 'channel' in event['message']})
        tracks.append({'track': track_index, 'channels_zero_based': channels, 'events': events})

    if position != len(data):
        raise ValueError('unexpected bytes after final SMF track')

    # Exact microsecond fractions avoid drift and survive JSON round trips.
    if not tempos:
        tempo_source = 'smf_default'
    elif 0 not in tempos:
        tempo_source = 'smf_default_until_first_change'
    else:
        tempo_source = 'smf_explicit'
    tempos.setdefault(0, 500000)
    changes = sorted(tempos.items())
    tempo_map = []
    origin = Fraction(0)
    previous_tick, previous_tempo = changes[0]
    for tick, tempo in changes:
        origin += Fraction((tick - previous_tick) * previous_tempo, ppq)
        tempo_map.append({'tick': tick, 'us_per_quarter': tempo,
                          'time_us_fraction': [origin.numerator, origin.denominator]})
        previous_tick, previous_tempo = tick, tempo

    for track in tracks:
        index = 0
        for event in track['events']:
            while index + 1 < len(tempo_map) and tempo_map[index + 1]['tick'] <= event['tick']:
                index += 1
            segment = tempo_map[index]
            moment = Fraction(*segment['time_us_fraction'])
            moment += Fraction((event['tick'] - segment['tick']) * segment['us_per_quarter'], ppq)
            event['time_us_fraction'] = [moment.numerator, moment.denominator]

    return {'sha256': sha256(data).hexdigest(), 'format': kind, 'ppq': ppq,
            'tempo_source': tempo_source, 'tempo_map': tempo_map, 'tracks': tracks}

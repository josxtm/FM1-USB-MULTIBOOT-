"""Decode opt-in FM1_PCM_V1 USB packet traces. No resampling or padding."""
import argparse
import hashlib
import json
import re
import wave
from pathlib import Path

PATTERN = re.compile(r'^FM1_PCM_V1 (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) ([0-9a-f]*)$')
MAX_BYTES = 16 * 1024 * 1024


def decode(lines):
    data = bytearray()
    fmt = None
    packets = empty = 0
    for line in lines:
        line = line.rstrip('\r\n')
        if not line.startswith('FM1_PCM_V1'):
            continue
        m = PATTERN.fullmatch(line)
        if not m:
            raise ValueError('malformed PCM trace')
        seq, rate, channels, width, bits, tag, ep = map(int, m.groups()[:7])
        if seq != packets + 1:
            raise ValueError('packet sequence discontinuity')
        if not (1 <= channels <= 8 and 8000 <= rate <= 192000 and
                (width, bits) in ((2, 16), (3, 24)) and tag == 1 and 129 <= ep <= 143):
            raise ValueError('unsupported USB PCM format')
        current = (rate, channels, width, bits, ep)
        if fmt is not None and current != fmt:
            raise ValueError('format changed during capture')
        fmt = current
        payload = bytes.fromhex(m.group(8))
        if len(payload) > 1023 or len(payload) % (channels * width):
            raise ValueError('invalid USB audio frame alignment or size')
        if len(data) + len(payload) > MAX_BYTES:
            raise ValueError('capture quota exceeded')
        data.extend(payload)
        packets += 1
        empty += not payload
    if fmt is None or not data:
        raise ValueError('no nonempty USB PCM captured')
    rate, channels, width, bits, ep = fmt
    result = bytes(data)
    return result, {'schema': 1, 'source': 'USB_ISO_IN_TRACE', 'rate_hz': rate,
                    'channels': channels, 'sample_bytes': width, 'valid_bits': bits,
                    'endpoint': ep, 'packets': packets, 'empty_packets': empty,
                    'frames': len(result) // (channels * width), 'bytes': len(result),
                    'sha256': hashlib.sha256(result).hexdigest(),
                    'continuity': 'received_payload_only_no_gap_reconstruction'}


def write_capture(log, destination):
    with Path(log).open(encoding='utf-8', errors='strict') as lines:
        data, report = decode(lines)
    destination = Path(destination)
    destination.mkdir(parents=True, mode=0o700, exist_ok=False)
    (destination / 'usb.pcm').write_bytes(data)
    with wave.open(str(destination / 'usb.wav'), 'wb') as out:
        out.setnchannels(report['channels'])
        out.setsampwidth(report['sample_bytes'])
        out.setframerate(report['rate_hz'])
        out.writeframes(data)
    (destination / 'usb.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('log')
    p.add_argument('destination')
    a = p.parse_args()
    print(json.dumps(write_capture(a.log, a.destination), indent=2))

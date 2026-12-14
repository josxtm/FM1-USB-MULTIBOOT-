"""Synthetic TD-3-MO device profile; offline SysEx and persistent bank only."""
import hashlib
import json
import os
import tempfile
from pathlib import Path
from .virtual import ACK, HEADER, VirtualBank, frame

SCHEMA = 'td3mo.virtual_device.v1'
PROFILE = 'synthetic_td3mo_2.0.1_protocol'
DEFAULT_CONFIG = bytes.fromhex('00 00 0c 02 02 00 01 02 00 60')
ADDRESSES = tuple((g, s) for g in range(4) for s in range(16))
LIMITS = (15, 15, 24, 12, 2, 1, 1, 3, 3, 127)
# Command -> (configuration index, max value); source: pinned Commander DESIGN.md.
SETTERS = {0x0F: (2, 24), 0x12: (4, 2), 0x14: (5, 1), 0x19: (6, 1),
           0x1A: (7, 3), 0x1B: (8, 3), 0x1C: (9, 127)}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def parse_frame(message):
    msg = bytes(message)
    if len(msg) < 9 or not msg.startswith(HEADER) or msg[-1] != 247 or any(x >= 128 for x in msg[7:-1]):
        raise ValueError('malformed SysEx')
    return msg[7], msg[8:-1]


def validate_config(config):
    if len(config) != 10 or any(x > limit for x, limit in zip(config, LIMITS)):
        raise ValueError('invalid configuration')
    return bytes(config)


class VirtualDevice(VirtualBank):
    """Volatile device; persistence is explicit. No physical MIDI or USB forwarding."""
    def __init__(self):
        super().__init__()
        self.config = DEFAULT_CONFIG

    def exchange(self, message):
        cmd, data = parse_frame(message)
        if cmd in (0x77, 0x78):
            return super().exchange(message)
        replies = {0x04: (b'', 0x05, b'P0DTD\x00'), 0x06: (b'', 0x07, b'TD-3\x00'),
                   0x08: (b'\x00', 0x09, bytes([0, 2, 0, 1])),
                   0x75: (b'', 0x76, self.config)}
        if cmd in replies:
            request, reply, payload = replies[cmd]
            if data != request:
                raise ValueError('incorrect query payload')
            return frame(reply, payload)
        cfg = bytearray(self.config)
        if cmd == 0x0E:
            if len(data) != 3 or data[0] != 1 or any(x > 15 for x in data[1:]):
                raise ValueError('invalid channel setter')
            cfg[:2] = data[1:]
        elif cmd == 0x11:
            if len(data) != 2 or data[0] > 12 or data[1] != 0:
                raise ValueError('invalid bend setter')
            cfg[3] = data[0]
        elif cmd in SETTERS:
            index, limit = SETTERS[cmd]
            if len(data) != 1 or data[0] > limit:
                raise ValueError('invalid setter payload')
            cfg[index] = data[0]
        else:
            raise ValueError('unsupported virtual command; no hardware forwarding')
        self.config = validate_config(cfg)
        return ACK

    def export_bank(self):
        return b''.join(self.exchange(frame(0x77, bytes(addr))) for addr in ADDRESSES)

    def import_bank(self, data):
        """All 64 complete SysEx messages required; commit only after full validation."""
        data = bytes(data)
        if len(data) != 64 * 123:
            raise ValueError('bank must contain 64 complete messages')
        candidate = VirtualBank()
        seen = set()
        for start in range(0, len(data), 123):
            msg = data[start:start+123]
            cmd, payload = parse_frame(msg)
            address = tuple(payload[:2])
            if cmd != 0x78 or address not in ADDRESSES or address in seen:
                raise ValueError('invalid or duplicate slot')
            if candidate.exchange(msg) != ACK:
                raise ValueError('invalid pattern')
            seen.add(address)
        self.slots = candidate.slots

    def snapshot(self):
        payload = dict(schema=SCHEMA, profile=PROFILE, hardware_access=False,
                       config=self.config.hex(), bank=self.export_bank().hex())
        return canonical(dict(payload=payload, sha256=hashlib.sha256(canonical(payload)).hexdigest())) + b'\n'

    @classmethod
    def from_snapshot(cls, data):
        if len(data) > 40000:
            raise ValueError('snapshot too large')
        obj = json.loads(data)
        if not isinstance(obj, dict) or set(obj) != {'payload', 'sha256'}:
            raise ValueError('invalid snapshot envelope')
        p = obj['payload']
        if not isinstance(p, dict) or set(p) != {'schema', 'profile', 'hardware_access', 'config', 'bank'}:
            raise ValueError('invalid snapshot payload')
        if p['schema'] != SCHEMA or p['profile'] != PROFILE or p['hardware_access'] is not False:
            raise ValueError('unsupported snapshot profile')
        if hashlib.sha256(canonical(p)).hexdigest() != obj['sha256']:
            raise ValueError('snapshot digest mismatch')
        if type(p['config']) is not str or type(p['bank']) is not str:
            raise ValueError('invalid snapshot hex')
        device = cls()
        device.config = validate_config(bytes.fromhex(p['config']))
        device.import_bank(bytes.fromhex(p['bank']))
        return device

    def save(self, path):
        """Exclusive atomic publication, no replacement of existing snapshot."""
        path = Path(path)
        with tempfile.TemporaryDirectory(prefix='.td3mo-', dir=path.parent) as directory:
            stage = Path(directory) / 'snapshot.json'
            stage.write_bytes(self.snapshot())
            os.link(stage, path)

    @classmethod
    def load(cls, path):
        with Path(path).open('rb') as f:
            return cls.from_snapshot(f.read(40001))

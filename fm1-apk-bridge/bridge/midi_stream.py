"""Bounded MIDI 1.0 framing, one parser per route/clock. No I/O."""
from contract import ContractError

REALTIME = frozenset((0xf8, 0xfa, 0xfb, 0xfc, 0xfe, 0xff))
SYSTEM = {0xf1: 1, 0xf2: 2, 0xf3: 1, 0xf6: 0}

class MidiStream:
    def __init__(self, max_sysex=768):
        if type(max_sysex) is not int or not 2 <= max_sysex <= 768:
            raise ContractError('sysex_limit')
        self.limit = max_sysex
        self.reset()

    def reset(self):
        self.running = None
        self.pending = bytearray()
        self.needed = 0
        self.sysex = False
        self.last_ns = -1
        self.failed = False

    def feed(self, chunk, mono_ns):
        if self.failed:
            raise ContractError('parser_failed_reset_required')
        try:
            if not isinstance(chunk, bytes) or len(chunk) > 4096:
                raise ContractError('chunk')
            if type(mono_ns) is not int or not self.last_ns <= mono_ns < 2**63 or mono_ns < 0:
                raise ContractError('clock')
            self.last_ns = mono_ns
            out = []
            def emit(data):
                out.append((mono_ns, bytes(data)))
            for b in chunk:
                if b in REALTIME:
                    emit((b,))
                    continue
                if self.sysex:
                    if b == 0xf7:
                        self.pending.append(b)
                        emit(self.pending)
                        self.pending.clear()
                        self.sysex = False
                    elif b >= 128 or len(self.pending) >= self.limit - 1:
                        raise ContractError('invalid_or_oversize_sysex')
                    else:
                        self.pending.append(b)
                    continue
                if b >= 128:
                    if self.pending:
                        raise ContractError('interrupted_message')
                    if b < 0xf0:
                        self.running = b
                        self.needed = 1 if b >> 4 in (12, 13) else 2
                    else:
                        self.running = None
                        if b == 0xf0:
                            self.pending.append(b)
                            self.sysex = True
                            continue
                        if b not in SYSTEM:
                            raise ContractError('unsupported_status')
                        self.needed = SYSTEM[b]
                    self.pending.append(b)
                    if self.needed == 0:
                        emit(self.pending)
                        self.pending.clear()
                    continue
                if not self.pending:
                    if self.running is None:
                        raise ContractError('orphan_data')
                    self.pending.append(self.running)
                    self.needed = 1 if self.running >> 4 in (12, 13) else 2
                self.pending.append(b)
                if len(self.pending) == self.needed + 1:
                    emit(self.pending)
                    self.pending.clear()
            return out
        except ContractError:
            self.failed = True
            raise

    def finish(self):
        if self.failed or self.pending:
            self.failed = True
            raise ContractError('incomplete_or_failed_stream')

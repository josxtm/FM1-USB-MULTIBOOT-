"""Synthetic monophonic MIDI input state, not measured TD-3-MO firmware behavior."""
from .device import validate_config


class MidiInput:
    def __init__(self, config):
        self.config = validate_config(config)
        self.held = {}
        self.cutoff_cc74 = None
        self.pitch_bend = 0
        self.running = False
        self.ticks = 0

    def state(self):
        priority = self.config[4]
        key = (min(self.held) if priority == 0 else max(self.held) if priority == 1 else next(reversed(self.held))) if self.held else None
        note = None if key is None else min(127, max(0, key + self.config[2] - 12))
        return dict(note=note, gate=key is not None, accent=key is not None and self.held[key] >= self.config[9],
                    bend_semitones=self.pitch_bend * self.config[3] / 8192,
                    cutoff_cc74=self.cutoff_cc74, running=self.running, ticks=self.ticks)

    def receive(self, message, source='midi_din'):
        """Consume one complete message; explicit source gates external transport only."""
        if source not in ('midi_din', 'midi_usb'):
            raise ValueError('unsupported virtual MIDI source')
        msg = bytes(message)
        if not msg or msg[0] < 128 or any(x >= 128 for x in msg[1:]):
            raise ValueError('invalid MIDI message')
        status = msg[0]
        before = self.state()
        if status in (0xF8, 0xFA, 0xFB, 0xFC):
            if len(msg) != 1:
                raise ValueError('invalid realtime message')
            if self.config[8] == (1 if source == 'midi_din' else 2):
                if status == 0xFA: self.running, self.ticks = True, 0
                elif status == 0xFB: self.running = True
                elif status == 0xFC: self.running = False
                elif self.running: self.ticks += 1
        elif status & 0xF0 in (0x80, 0x90, 0xB0, 0xE0):
            if len(msg) != 3:
                raise ValueError('invalid channel message')
            if status & 15 == self.config[1]:
                kind, a, b = status & 0xF0, msg[1], msg[2]
                if kind == 0x90 and b:
                    self.held.pop(a, None)
                    self.held[a] = b
                elif kind in (0x80, 0x90): self.held.pop(a, None)
                elif kind == 0xE0: self.pitch_bend = ((b << 7) | a) - 8192
                elif a == 74: self.cutoff_cc74 = b
                elif a in (120, 123): self.held.clear()
                else: raise ValueError('unsupported virtual controller')
        else:
            raise ValueError('unsupported virtual MIDI message')
        after = self.state()
        # Diagnostic policy only: changed held pitch is legato unless multi-trigger is set.
        changed = before['note'] != after['note']
        after['slide'] = before['gate'] and after['gate'] and changed and not self.config[5]
        after['trigger'] = after['gate'] and (not before['gate'] or (changed and bool(self.config[5])))
        return after

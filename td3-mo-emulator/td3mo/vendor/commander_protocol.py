"""TD-3 / TD-3-MO SysEx codec. Pure functions and dataclasses, no I/O.

Byte layouts were verified against a TD-3-MO on firmware 2.0.1 (see
docs/DESIGN.md). The primary written source is Brad Isbell's notes at
https://303patterns.com/td3-midi.html, cross-checked with td3-control,
td3-pattern and behringer-td3-editor.
"""

from __future__ import annotations

import random
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from enum import StrEnum

HEADER: tuple[int, ...] = (0xF0, 0x00, 0x20, 0x32, 0x00, 0x01, 0x0A)
EOX = 0xF7

# Command bytes (byte 7 of the message).
CMD_ACK = 0x01
CMD_SET_MODE = 0x03  # 03 30 = enter DFU. Never sent by this package.
CMD_GET_MODEL_CODE = 0x04
CMD_MODEL_CODE = 0x05
CMD_GET_PRODUCT_NAME = 0x06
CMD_PRODUCT_NAME = 0x07
CMD_GET_FIRMWARE = 0x08
CMD_FIRMWARE = 0x09
CMD_SET_MIDI_CHANNELS = 0x0E
CMD_SET_TRANSPOSE = 0x0F
CMD_SET_PITCH_BEND = 0x11
CMD_SET_KEY_PRIORITY = 0x12
CMD_SET_MULTI_TRIGGER = 0x14
CMD_SET_CLOCK_POLARITY = 0x19
CMD_SET_CLOCK_RATE = 0x1A
CMD_SET_CLOCK_SOURCE = 0x1B
CMD_SET_ACCENT_THRESHOLD = 0x1C
CMD_TEST_MODE = 0x50
CMD_GET_CONFIG = 0x75
CMD_CONFIG = 0x76
CMD_GET_PATTERN = 0x77
CMD_PATTERN = 0x78
CMD_RESET_CONFIG = 0x7D
CMD_POLYCHAIN_STATUS = 0x7E

PATTERN_DATA_LEN = 112  # raw bytes after cmd, group, slot
PATTERN_MSG_LEN = 123  # F0 + 7-byte header incl cmd? no: 7 header + 115 payload + F7
STEPS = 16
NULL_PITCH = 0x18  # C, normal octave: the pad value for unused pitch entries

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "C^"]


class ProtocolError(ValueError):
    """Raised for malformed frames or out-of-range values."""


# ---------------------------------------------------------------- framing


def build(cmd: int, payload: Iterable[int] = ()) -> list[int]:
    """Wrap a command and payload in the TD-3 SysEx frame."""
    body = list(payload)
    for b in body:
        if not 0 <= b <= 0x7F:
            raise ProtocolError(f"payload byte {b:#x} is not a MIDI data byte")
    return [*HEADER, cmd, *body, EOX]


def parse(msg: Sequence[int]) -> tuple[int, list[int]] | None:
    """Return (cmd, payload) if msg is a TD-3 frame, else None."""
    msg = list(msg)
    if len(msg) < len(HEADER) + 2:
        return None
    if tuple(msg[: len(HEADER)]) != HEADER or msg[-1] != EOX:
        return None
    return msg[len(HEADER)], msg[len(HEADER) + 1 : -1]


def is_ack(cmd: int, payload: Sequence[int]) -> bool:
    return cmd == CMD_ACK and len(payload) == 2 and payload[1] == 0


def is_nak(cmd: int, payload: Sequence[int]) -> bool:
    return cmd == CMD_ACK and len(payload) == 2 and payload[1] != 0


def ascii_z(payload: Sequence[int]) -> str:
    """Decode a NUL-terminated ASCII payload (model code, product name)."""
    out = []
    for b in payload:
        if b == 0:
            break
        out.append(chr(b))
    return "".join(out)


def firmware_version(payload: Sequence[int]) -> str:
    """Payload of a 0x09 reply: 00 maj min rev."""
    if len(payload) < 4:
        raise ProtocolError(f"short firmware reply: {payload}")
    return ".".join(str(b) for b in payload[1:4])


# Request messages ----------------------------------------------------------

REQ_MODEL_CODE = build(CMD_GET_MODEL_CODE)
REQ_PRODUCT_NAME = build(CMD_GET_PRODUCT_NAME)
REQ_FIRMWARE = build(CMD_GET_FIRMWARE, [0x00])
REQ_CONFIG = build(CMD_GET_CONFIG)
REQ_POLYCHAIN = build(CMD_POLYCHAIN_STATUS)


def req_pattern(group: int, slot: int) -> list[int]:
    check_address(group, slot)
    return build(CMD_GET_PATTERN, [group, slot])


def msg_pattern(group: int, slot: int, data: Sequence[int]) -> list[int]:
    """The 123-byte pattern message: same shape as a dump, used to write."""
    check_address(group, slot)
    data = list(data)
    if len(data) != PATTERN_DATA_LEN:
        raise ProtocolError(f"pattern data must be {PATTERN_DATA_LEN} bytes, got {len(data)}")
    return build(CMD_PATTERN, [group, slot, *data])


# ---------------------------------------------------------------- nibbles


def split(value: int) -> tuple[int, int]:
    if not 0 <= value <= 0xFF:
        raise ProtocolError(f"value {value} does not fit a byte")
    return (value >> 4) & 0x0F, value & 0x0F


def join(hi: int, lo: int) -> int:
    return ((hi & 0x0F) << 4) | (lo & 0x0F)


def pack_mask(word: int) -> list[int]:
    """16-bit step mask -> 4 low-nibble bytes ordered steps 8-5, 4-1, 16-13, 12-9."""
    return [(word >> 4) & 0xF, word & 0xF, (word >> 12) & 0xF, (word >> 8) & 0xF]


def unpack_mask(b: Sequence[int]) -> int:
    return ((b[0] & 0xF) << 4) | (b[1] & 0xF) | ((b[2] & 0xF) << 12) | ((b[3] & 0xF) << 8)


# ---------------------------------------------------------------- addresses


def check_address(group: int, slot: int) -> None:
    if not 0 <= group <= 3:
        raise ProtocolError(f"group {group} out of range 0-3")
    if not 0 <= slot <= 15:
        raise ProtocolError(f"slot {slot} out of range 0-15")


def slot_to_panel(slot: int) -> tuple[str, int]:
    """slot 0-15 -> ('A'|'B', 1-8) as printed on the panel."""
    return ("B" if slot & 8 else "A"), (slot & 7) + 1


def panel_to_slot(side: str, number: int) -> int:
    if side.upper() not in ("A", "B") or not 1 <= number <= 8:
        raise ProtocolError(f"bad panel address {side}{number}")
    return (number - 1) | (8 if side.upper() == "B" else 0)


GROUP_NAMES = ["I", "II", "III", "IV"]


def address_label(group: int, slot: int) -> str:
    side, number = slot_to_panel(slot)
    return f"{GROUP_NAMES[group]}-{side}{number}"


# ---------------------------------------------------------------- pattern


class Time(StrEnum):
    NOTE = "note"  # gate=1 rest=0: start a new note, consumes a pitch entry
    TIE = "tie"  # gate=0 rest=0: hold the previous note
    REST = "rest"  # gate=1 rest=1: silence
    TIEREST = "tierest"  # gate=0 rest=1: silence, does not retrigger

    @property
    def gate(self) -> int:
        return 1 if self in (Time.NOTE, Time.REST) else 0

    @property
    def rest(self) -> int:
        return 1 if self in (Time.REST, Time.TIEREST) else 0

    @staticmethod
    def from_bits(gate: int, rest: int) -> Time:
        return {(1, 0): Time.NOTE, (0, 0): Time.TIE, (1, 1): Time.REST, (0, 1): Time.TIEREST}[(gate, rest)]


@dataclass(frozen=True)
class Step:
    note: int = 0  # 0-12, 12 = upper C ("C^")
    transpose: int = 1  # 0 down, 1 normal, 2 up
    accent: bool = False
    slide: bool = False
    time: Time = Time.NOTE

    def validate(self) -> None:
        if not 0 <= self.note <= 12:
            raise ProtocolError(f"note {self.note} out of range 0-12")
        if not 0 <= self.transpose <= 2:
            raise ProtocolError(f"transpose {self.transpose} out of range 0-2")

    @property
    def pitch_byte(self) -> int:
        """Wire encoding of the pitch (before nibble split)."""
        v = 12 + self.note + 12 * self.transpose
        if self.note == 12:
            v |= 0x80
        return v

    @property
    def midi_note(self) -> int:
        """MIDI note the device plays for this step (device pitch + 12)."""
        return (self.pitch_byte & 0x7F) + 12

    @property
    def name(self) -> str:
        return NOTE_NAMES[self.note]

    def to_dict(self) -> dict:
        return {
            "note": self.note,
            "transpose": self.transpose,
            "accent": self.accent,
            "slide": self.slide,
            "time": self.time.value,
        }

    @staticmethod
    def from_dict(d: dict) -> Step:
        try:
            s = Step(
                note=int(d.get("note", 0)),
                transpose=int(d.get("transpose", 1)),
                accent=bool(d.get("accent", False)),
                slide=bool(d.get("slide", False)),
                time=Time(d.get("time", "note")),
            )
        except (ValueError, TypeError) as e:
            raise ProtocolError(f"bad step {d!r}: {e}") from e
        s.validate()
        return s


def decode_pitch(raw: int) -> tuple[int, int]:
    """Wire pitch byte -> (note 0-12, transpose 0-2)."""
    v = raw & 0x7F
    upper_c = bool(raw & 0x80) or v == 0x30
    if upper_c:
        t = (v - 24) // 12
        return 12, max(0, min(2, t))
    if v < 12:
        return 0, 0
    if v > 47:
        return 11, 2
    return (v - 12) % 12, (v - 12) // 12


@dataclass
class Pattern:
    steps: list[Step] = field(default_factory=lambda: [Step() for _ in range(STEPS)])
    length: int = 16
    triplet: bool = False

    def validate(self) -> None:
        if len(self.steps) != STEPS:
            raise ProtocolError(f"a pattern has {STEPS} steps, got {len(self.steps)}")
        if not 1 <= self.length <= 16:
            raise ProtocolError(f"length {self.length} out of range 1-16")
        for s in self.steps:
            s.validate()

    @property
    def note_steps(self) -> list[Step]:
        """Steps that start a note, in order: the ones that consume array entries."""
        return [s for s in self.steps if s.time is Time.NOTE]

    @property
    def note_count(self) -> int:
        return len(self.note_steps)

    def to_dict(self) -> dict:
        return {"length": self.length, "triplet": self.triplet, "steps": [s.to_dict() for s in self.steps]}

    @staticmethod
    def from_dict(d: dict) -> Pattern:
        try:
            steps = [Step.from_dict(s) for s in d["steps"]]
            p = Pattern(steps=steps, length=int(d.get("length", 16)), triplet=bool(d.get("triplet", False)))
        except (KeyError, TypeError, ValueError) as e:
            raise ProtocolError(f"bad pattern: {e}") from e
        p.validate()
        return p

    def copy(self) -> Pattern:
        return Pattern(steps=list(self.steps), length=self.length, triplet=self.triplet)

    @staticmethod
    def empty() -> Pattern:
        return Pattern(steps=[Step(time=Time.REST) for _ in range(STEPS)])

    # ----- musical edits, all return new patterns

    def transposed(self, semitones: int) -> Pattern:
        out = []
        for s in self.steps:
            v = 12 + s.note + 12 * s.transpose + semitones
            v = max(12, min(48, v))
            note, tr = decode_pitch(v if v != 48 else 0x30)
            out.append(replace(s, note=note, transpose=tr))
        return Pattern(out, self.length, self.triplet)

    def shifted(self, by: int) -> Pattern:
        n = self.length
        head = self.steps[:n]
        by %= n
        rotated = head[-by:] + head[:-by] if by else head
        return Pattern(rotated + self.steps[n:], self.length, self.triplet)

    def reversed_(self) -> Pattern:
        n = self.length
        return Pattern(list(reversed(self.steps[:n])) + self.steps[n:], self.length, self.triplet)

    @staticmethod
    def random(rng: random.Random | None = None, length: int = 16) -> Pattern:
        """A plausible acid line: root, fifth, octave, a few passing tones."""
        rng = rng or random.Random()
        pool = [0, 0, 0, 7, 7, 12, 3, 5, 10, 2]
        steps = []
        for i in range(STEPS):
            r = rng.random()
            if r < 0.12:
                time = Time.REST
            elif r < 0.22 and i > 0:
                time = Time.TIE
            else:
                time = Time.NOTE
            note = rng.choice(pool)
            transpose = 1 if rng.random() < 0.7 else rng.choice([0, 2])
            if note == 12:
                note, transpose = 0, min(2, transpose + 1)
            steps.append(
                Step(
                    note=note,
                    transpose=transpose,
                    accent=rng.random() < 0.25,
                    slide=rng.random() < 0.2,
                    time=time,
                )
            )
        return Pattern(steps, length, False)


def decode_pattern(data: Sequence[int]) -> Pattern:
    """112 raw data bytes -> Pattern. Tie steps repeat the previous pitch, rests get C."""
    data = list(data)
    if len(data) != PATTERN_DATA_LEN:
        raise ProtocolError(f"pattern data must be {PATTERN_DATA_LEN} bytes, got {len(data)}")
    L = [join(data[i], data[i + 1]) for i in range(0, PATTERN_DATA_LEN, 2)]
    pitches = L[1:17]
    accents = L[17:33]
    slides = L[33:49]
    triplet = bool(L[49] & 1)
    length = L[50]
    if not 1 <= length <= 16:
        length = 16
    gate = unpack_mask(data[104:108])
    rest = unpack_mask(data[108:112])

    steps: list[Step] = []
    cursor = 0
    prev = Step()
    for i in range(STEPS):
        t = Time.from_bits((gate >> i) & 1, (rest >> i) & 1)
        if t is Time.NOTE and cursor < STEPS:
            note, tr = decode_pitch(pitches[cursor])
            s = Step(note, tr, bool(accents[cursor] & 1), bool(slides[cursor] & 1), t)
            cursor += 1
            prev = s
        elif t is Time.TIE:
            s = replace(prev, accent=False, slide=False, time=t)
        else:
            s = Step(time=t)
        steps.append(s)
    return Pattern(steps, length, triplet)


def encode_pattern(pattern: Pattern, template: Sequence[int] | None = None) -> list[int]:
    """Pattern -> 112 raw data bytes.

    With a template (the slot's current bytes) everything the model does not
    own is preserved: the marker word, the reserved word, and array entries
    past the note count. Without one those are zero / 0x18 padding.
    """
    pattern.validate()
    if template is not None:
        out = list(template)
        if len(out) != PATTERN_DATA_LEN:
            raise ProtocolError("template must be 112 bytes")
    else:
        out = [0] * PATTERN_DATA_LEN
        for i in range(16):
            out[2 + 2 * i], out[3 + 2 * i] = split(NULL_PITCH)

    notes = pattern.note_steps
    for i, s in enumerate(notes):
        pitch = s.pitch_byte
        if template is not None:
            # The panel stores the upper C sometimes as 0x30 and sometimes as 0xB0.
            # Keep the slot's own spelling when the pitch is unchanged.
            old = join(template[2 + 2 * i], template[3 + 2 * i])
            if (old & 0x7F) == (pitch & 0x7F) and decode_pitch(old) == (s.note, s.transpose):
                pitch = old
        out[2 + 2 * i], out[3 + 2 * i] = split(pitch)
        out[34 + 2 * i], out[35 + 2 * i] = 0, int(s.accent)
        out[66 + 2 * i], out[67 + 2 * i] = 0, int(s.slide)
    out[98], out[99] = split(1 if pattern.triplet else 0)
    out[100], out[101] = split(pattern.length)
    gate = rest = 0
    for i, s in enumerate(pattern.steps):
        gate |= s.time.gate << i
        rest |= s.time.rest << i
    out[104:108] = pack_mask(gate)
    out[108:112] = pack_mask(rest)
    return out


def pattern_from_message(msg: Sequence[int]) -> tuple[int, int, list[int]]:
    """A full 123-byte dump -> (group, slot, 112 data bytes)."""
    parsed = parse(msg)
    if parsed is None or parsed[0] != CMD_PATTERN:
        raise ProtocolError("not a pattern message")
    payload = parsed[1]
    if len(payload) != 2 + PATTERN_DATA_LEN:
        raise ProtocolError(f"pattern payload is {len(payload)} bytes, expected {2 + PATTERN_DATA_LEN}")
    return payload[0], payload[1], payload[2:]


# ---------------------------------------------------------------- config

KEY_PRIORITY = ["low", "high", "last"]
CLOCK_POLARITY = ["fall", "rise"]
CLOCK_RATE = ["1pps", "2ppq", "24ppq", "48ppq"]
CLOCK_SOURCE = ["internal", "midi_din", "midi_usb", "trigger"]


def _enum_name(names: list[str], v: int) -> str:
    return names[v] if 0 <= v < len(names) else f"unknown_{v}"


def _enum_value(names: list[str], v: str | int) -> int:
    if isinstance(v, int):
        return v
    try:
        return names.index(str(v).lower())
    except ValueError as e:
        raise ProtocolError(f"{v!r} is not one of {names}") from e


@dataclass
class Config:
    midi_out_channel: int = 0  # 0-15
    midi_in_channel: int = 0
    transpose: int = 0  # semitones, -12..12
    pitch_bend_range: int = 2
    key_priority: str = "last"
    multi_trigger: bool = False
    clock_trigger_polarity: str = "rise"
    clock_trigger_rate: str = "24ppq"
    clock_source: str = "internal"
    accent_velocity_threshold: int = 96
    raw: list[int] = field(default_factory=list)

    @staticmethod
    def from_payload(payload: Sequence[int]) -> Config:
        if len(payload) < 10:
            raise ProtocolError(f"config payload too short: {payload}")
        p = list(payload)
        rate = p[7]
        if rate == 8:  # 303patterns.com documents 0x08 for 48 PPQ in one place and 0x03 in another
            rate = 3
        return Config(
            midi_out_channel=p[0],
            midi_in_channel=p[1],
            transpose=p[2] - 12,
            pitch_bend_range=p[3],
            key_priority=_enum_name(KEY_PRIORITY, p[4]),
            multi_trigger=bool(p[5]),
            clock_trigger_polarity=_enum_name(CLOCK_POLARITY, p[6]),
            clock_trigger_rate=_enum_name(CLOCK_RATE, rate),
            clock_source=_enum_name(CLOCK_SOURCE, p[8]),
            accent_velocity_threshold=p[9],
            raw=p,
        )

    def to_dict(self) -> dict:
        d = {k: v for k, v in self.__dict__.items() if k != "raw"}
        d["raw"] = "".join(f"{b:02X}" for b in self.raw)
        return d


def setter_messages(changes: dict, current: Config | None = None) -> list[list[int]]:
    """Build the SysEx setters for a dict of changed config fields.

    The channel setter carries both channels, so a change to either uses the
    other's current value.
    """
    msgs: list[list[int]] = []
    cur = current or Config()
    if "midi_out_channel" in changes or "midi_in_channel" in changes:
        out_ch = int(changes.get("midi_out_channel", cur.midi_out_channel))
        in_ch = int(changes.get("midi_in_channel", cur.midi_in_channel))
        for ch in (out_ch, in_ch):
            if not 0 <= ch <= 15:
                raise ProtocolError(f"channel {ch} out of range 0-15")
        # Measured on the MO: the first payload byte is a flag (0x01), then out, then in.
        # 303patterns.com's written notes say <out> 00 <in>; its own app and the
        # hardware say otherwise.
        msgs.append(build(CMD_SET_MIDI_CHANNELS, [0x01, out_ch, in_ch]))
    if "transpose" in changes:
        t = int(changes["transpose"])
        if not -12 <= t <= 12:
            raise ProtocolError("transpose must be -12..12")
        msgs.append(build(CMD_SET_TRANSPOSE, [t + 12]))
    if "pitch_bend_range" in changes:
        pb = int(changes["pitch_bend_range"])
        if not 0 <= pb <= 12:
            raise ProtocolError("pitch bend range must be 0..12")
        msgs.append(build(CMD_SET_PITCH_BEND, [pb, 0x00]))
    if "key_priority" in changes:
        msgs.append(build(CMD_SET_KEY_PRIORITY, [_enum_value(KEY_PRIORITY, changes["key_priority"])]))
    if "multi_trigger" in changes:
        msgs.append(build(CMD_SET_MULTI_TRIGGER, [1 if changes["multi_trigger"] else 0]))
    if "clock_trigger_polarity" in changes:
        msgs.append(build(CMD_SET_CLOCK_POLARITY, [_enum_value(CLOCK_POLARITY, changes["clock_trigger_polarity"])]))
    if "clock_trigger_rate" in changes:
        msgs.append(build(CMD_SET_CLOCK_RATE, [_enum_value(CLOCK_RATE, changes["clock_trigger_rate"])]))
    if "clock_source" in changes:
        msgs.append(build(CMD_SET_CLOCK_SOURCE, [_enum_value(CLOCK_SOURCE, changes["clock_source"])]))
    if "accent_velocity_threshold" in changes:
        a = int(changes["accent_velocity_threshold"])
        if not 0 <= a <= 127:
            raise ProtocolError("accent threshold must be 0..127")
        msgs.append(build(CMD_SET_ACCENT_THRESHOLD, [a]))
    unknown = set(changes) - {
        "midi_out_channel",
        "midi_in_channel",
        "transpose",
        "pitch_bend_range",
        "key_priority",
        "multi_trigger",
        "clock_trigger_polarity",
        "clock_trigger_rate",
        "clock_source",
        "accent_velocity_threshold",
    }
    if unknown:
        raise ProtocolError(f"unknown config fields: {sorted(unknown)}")
    return msgs


# ---------------------------------------------------------------- misc


def hexstr(data: Iterable[int]) -> str:
    return "".join(f"{b:02X}" for b in data)


def unhex(s: str) -> list[int]:
    s = "".join(str(s).split())
    if len(s) % 2 or any(c not in "0123456789abcdefABCDEF" for c in s):
        raise ProtocolError(f"not a hex byte string: {s[:16]!r}")
    return [int(s[i : i + 2], 16) for i in range(0, len(s), 2)]


def describe(msg: Sequence[int]) -> str:
    """One-line human description of a MIDI message, for the monitor."""
    if not msg:
        return ""
    st = msg[0]
    if st == 0xF8:
        return "Clock"
    if st == 0xFA:
        return "Start"
    if st == 0xFB:
        return "Continue"
    if st == 0xFC:
        return "Stop"
    if st == 0xFE:
        return "Active sensing"
    if st == 0xF0:
        p = parse(msg)
        if p is None:
            return f"SysEx ({len(msg)} bytes)"
        cmd, payload = p
        static = {
            CMD_GET_MODEL_CODE: "Get model code",
            CMD_GET_PRODUCT_NAME: "Get product name",
            CMD_GET_FIRMWARE: "Get firmware",
            CMD_GET_CONFIG: "Get config",
            CMD_CONFIG: "Config dump",
            CMD_SET_MIDI_CHANNELS: "Set MIDI channels",
            CMD_SET_TRANSPOSE: "Set transpose",
            CMD_SET_PITCH_BEND: "Set pitch bend range",
            CMD_SET_KEY_PRIORITY: "Set key priority",
            CMD_SET_MULTI_TRIGGER: "Set multi-trigger",
            CMD_SET_CLOCK_POLARITY: "Set clock polarity",
            CMD_SET_CLOCK_RATE: "Set clock rate",
            CMD_SET_CLOCK_SOURCE: "Set clock source",
            CMD_SET_ACCENT_THRESHOLD: "Set accent threshold",
            CMD_TEST_MODE: "Test mode",
            CMD_RESET_CONFIG: "Reset config",
            CMD_POLYCHAIN_STATUS: "Poly-chain status",
        }
        if cmd == CMD_ACK:
            text = "ACK" if is_ack(cmd, payload) else "NAK"
        elif cmd == CMD_MODEL_CODE:
            text = f"Model code {ascii_z(payload)!r}"
        elif cmd == CMD_PRODUCT_NAME:
            text = f"Product name {ascii_z(payload)!r}"
        elif cmd == CMD_FIRMWARE:
            text = f"Firmware {firmware_version(payload) if len(payload) >= 4 else '?'}"
        elif cmd in (CMD_GET_PATTERN, CMD_PATTERN):
            where = "?"
            if len(payload) >= 2 and payload[0] <= 3 and payload[1] <= 15:
                where = address_label(payload[0], payload[1])
            text = ("Get pattern " if cmd == CMD_GET_PATTERN else "Pattern ") + where
        else:
            text = static.get(cmd, f"cmd {cmd:02X}")
        return f"TD-3 {text}"
    kind = st & 0xF0
    ch = (st & 0x0F) + 1
    if kind == 0x90 and len(msg) >= 3:
        return (
            f"Note on  ch{ch} {midi_note_name(msg[1])} vel {msg[2]}"
            if msg[2]
            else f"Note off ch{ch} {midi_note_name(msg[1])}"
        )
    if kind == 0x80 and len(msg) >= 2:
        return f"Note off ch{ch} {midi_note_name(msg[1])}"
    if kind == 0xB0 and len(msg) >= 3:
        return f"CC{msg[1]} = {msg[2]} ch{ch}"
    if kind == 0xE0 and len(msg) >= 3:
        return f"Pitch bend {((msg[2] << 7) | msg[1]) - 8192} ch{ch}"
    if kind == 0xD0 and len(msg) >= 2:
        return f"Aftertouch {msg[1]} ch{ch}"
    if kind == 0xC0 and len(msg) >= 2:
        return f"Program {msg[1]} ch{ch}"
    if st in (0xA0, 0xA1, 0xA2, 0xA4) and len(msg) >= 3:  # test-mode panel events
        return f"Panel {st:02X} {msg[1]:02X} {msg[2]:02X}"
    return f"{st:02X} ..."


def midi_note_name(n: int) -> str:
    return f"{NOTE_NAMES[n % 12]}{n // 12 - 1}"

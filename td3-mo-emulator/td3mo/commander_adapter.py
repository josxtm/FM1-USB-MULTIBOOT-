"""Normalize patterns with the pinned upstream pure MIT codec; no device I/O."""
from .vendor.commander_protocol import decode_pattern

def normalize(raw):
    if len(raw) != 112 or any(type(x) is not int or not 0 <= x <= 15 for x in raw):
        raise ValueError("invalid nibble payload")
    if not 1 <= raw[100] * 16 + raw[101] <= 16:
        raise ValueError("invalid active step count")
    p = decode_pattern(raw)
    return {
        "triplet": p.triplet,
        "steps": [
            {"time": s.time.value, "note": s.midi_note, "accent": s.accent, "slide": s.slide}
            for s in p.steps[:p.length]
        ],
    }

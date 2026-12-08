"""Pure MIDI 1.0 routing and clock core. No device I/O or wall-clock sleeps."""
from dataclasses import dataclass
from fractions import Fraction
from copy import deepcopy
from steppa_profile import validate as validate_steppa

ROLES = ("minilab", "fm1_a", "fm1_b")
DESTINATIONS = ("fm1_a", "fm1_b")
TRANSPORT = (0xF8, 0xFA, 0xFB, 0xFC)
CHANNEL_LENGTHS = {0x80:3, 0x90:3, 0xA0:3, 0xB0:3, 0xC0:2, 0xD0:2, 0xE0:3}
NANOSECONDS = 1_000_000_000
PPQN = 24

def validate_message(message):
    data = tuple(message)
    if not data or any(type(x) is not int or not 0 <= x <= 255 for x in data):
        raise ValueError("invalid MIDI bytes")
    status = data[0]
    if status < 0x80:
        raise ValueError("complete message with status required")
    if status < 0xF0:
        if len(data) != CHANNEL_LENGTHS[status & 0xF0] or any(x >= 128 for x in data[1:]):
            raise ValueError("invalid channel message")
    elif status in TRANSPORT:
        if len(data) != 1:
            raise ValueError("invalid realtime message")
    else:
        return None  # SysEx, SPP, active sensing, reset etc. deliberately excluded
    return data

@dataclass(frozen=True)
class Route:
    source: str
    destination: str
    input_channel: int
    output_channel: int
    kinds: tuple = (0x80, 0x90, 0xB0, 0xE0)
    cc_allow: tuple = ()

    def __post_init__(self):
        if self.source != "minilab" or self.destination not in DESTINATIONS:
            raise ValueError("only MiniLab -> FM-1 musical routes supported")
        if any(type(x) is not int or not 1 <= x <= 16 for x in (self.input_channel,self.output_channel)):
            raise ValueError("channel must be 1..16")
        if not isinstance(self.kinds,tuple) or any(x not in CHANNEL_LENGTHS for x in self.kinds):
            raise ValueError("invalid message type")
        if (0x80 in self.kinds) != (0x90 in self.kinds):
            raise ValueError("Note On and Note Off must be enabled together")
        if not isinstance(self.cc_allow,tuple) or any(type(x) is not int or not 0 <= x <= 119 for x in self.cc_allow):
            raise ValueError("CC allowlist must be 0..119")

    def transform(self,data):
        kind = data[0] & 0xF0
        if data[0] >= 0xF0 or (data[0] & 15) + 1 != self.input_channel or kind not in self.kinds:
            return None
        if kind == 0xB0 and data[1] not in self.cc_allow:
            return None
        return (kind | (self.output_channel-1), *data[1:])

class Engine:
    """Static musical routes; one selected clock source; no output back to source."""
    def __init__(self,routes=(),master="internal"):
        if master not in ("internal", *ROLES):
            raise ValueError("invalid master")
        self.master = master
        self.routes = tuple(routes)
        keys = [(r.source,r.destination,r.input_channel) for r in self.routes]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate or overlapping route")
        outputs = [(r.destination,r.output_channel) for r in self.routes]
        if len(outputs) != len(set(outputs)):
            raise ValueError("overlapping output channels")
        self.running = False
        self._by_channel = tuple(tuple(r for r in self.routes if r.input_channel == ch) for ch in range(1,17))

    def transport(self,source,status):
        if status not in TRANSPORT:
            raise ValueError("invalid transport status")
        if source != self.master:
            return []
        if status in (0xFA,0xFB):
            self.running = True
        elif status == 0xFC:
            self.running = False
        # Clock can be sent while stopped (tempo preview).
        return [(d,(status,)) for d in DESTINATIONS if d != source]

    def receive(self,source,message):
        if source not in ("internal", *ROLES):
            raise ValueError("unknown source")
        data = validate_message(message)
        if data is None:
            return []
        if data[0] in TRANSPORT:
            return self.transport(source,data[0])
        if source != "minilab":
            return []
        return [(r.destination,out) for r in self._by_channel[data[0] & 15]
                if (out := r.transform(data)) is not None]

    def panic(self):
        # Explicit operator action only; per-channel All Notes Off and sustain release.
        channels = sorted({(r.destination,r.output_channel) for r in self.routes})
        return [(d,(0xB0 | (ch-1),cc,0)) for d,ch in channels for cc in (64,123)]

class Clock:
    """Absolute rational deadlines at 24 PPQN. Polling policy: skip late ticks, never burst."""
    def __init__(self,bpm=125):
        self._set_period(self._period(bpm))
        self.origin = None
        self.index = 0
        self.skipped = 0
        self.last_due_ns = None

    @staticmethod
    def _period(bpm):
        try:
            value = Fraction(str(bpm))
        except (ValueError,ZeroDivisionError):
            raise ValueError("invalid tempo") from None
        if not 40 <= value <= 240:
            raise ValueError("tempo must be 40..240 BPM")
        return Fraction(60*NANOSECONDS,PPQN) / value

    def _set_period(self,period):
        self.period = period
        self._num,self._den = period.numerator,period.denominator

    def _offset(self,index):
        # Exact ties-to-even rounding, equivalent to round(Fraction).
        q,r=divmod(self._num*index,self._den)
        twice=2*r
        return q+int(twice>self._den or (twice==self._den and q%2==1))

    def start(self,now_ns):
        self.origin = now_ns
        self.index = 0
        self.skipped = 0
        self.last_due_ns = None

    def stop(self):
        self.origin = None
        self.last_due_ns = None

    def deadline(self):
        if self.origin is None:
            return None
        return self.origin + self._offset(self.index)

    def poll(self,now_ns):
        deadline = self.deadline()
        if deadline is None or now_ns < deadline:
            return None
        # Find last due tick using the same rounding rule as deadline().
        last = max(self.index, ((now_ns-self.origin)*self._den)//self._num)
        if self.origin + self._offset(last+1) <= now_ns:
            last += 1
        self.last_due_ns = self.origin + self._offset(last)
        self.skipped += last-self.index
        self.index = last+1
        return (0xF8,)

    def set_tempo(self,bpm,now_ns):
        period = self._period(bpm)
        if self.origin is not None:
            # Preserve the next deadline unless it is already past.
            next_ns = max(now_ns,self.deadline())
            self.origin = next_ns
            self.index = 0
        self._set_period(period)
        self.last_due_ns = None

def load_profile(data):
    """Validate a JSON-compatible static profile, return a fresh engine and clock."""
    if not isinstance(data,dict) or set(data) not in ({"master","bpm","routes"}, {"master","bpm","routes","steppa"}) or not isinstance(data["routes"],list):
        raise ValueError("invalid profile")
    routes = []
    fields = {"source","destination","input_channel","output_channel","kinds","cc_allow"}
    for row in data["routes"]:
        if not isinstance(row,dict) or set(row) != fields:
            raise ValueError("invalid route fields")
        if not isinstance(row["kinds"],list) or not isinstance(row["cc_allow"],list):
            raise ValueError("kinds and cc_allow must be lists")
        routes.append(Route(**{**row,"kinds":tuple(row["kinds"]),"cc_allow":tuple(row["cc_allow"])}))
    engine = Engine(routes,data["master"])
    if "steppa" in data:
        validate_steppa(data["steppa"], engine.routes, engine.master)
        engine.steppa = deepcopy(data["steppa"])
    return engine,Clock(data["bpm"])

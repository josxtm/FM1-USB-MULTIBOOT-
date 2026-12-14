"""Semantic headless panel, not a reconstruction of physical button gestures."""
from copy import deepcopy
from .track import SCHEMA, compile_track, entries, Transport, internal_track

MODES = ('pattern_play','pattern_write','track_play','track_write')


def single(address):
    g,s = address
    return dict(schema=SCHEMA, entries=[dict(group=g,slot=s,repeats=1)])


class Panel:
    """Normalized patterns belong to this session, not a second hardware bank."""
    def __init__(self, patterns):
        if not isinstance(patterns,dict) or not patterns or len(patterns)>64:
            raise ValueError('invalid pattern collection')
        for address, pattern in patterns.items():
            if not isinstance(address,tuple) or len(address)!=2:
                raise ValueError('invalid pattern address')
            compile_track(single(address), {address:pattern})
        self._patterns = deepcopy(patterns)
        self._address = min(patterns)
        self._track = single(self._address)
        self._mode = 'pattern_play'
        self._clock = 'internal'
        self._transport = None

    def _idle(self):
        if self._transport is not None and (self._transport.running or self._transport.gate):
            raise ValueError('stop transport before editing')

    def select_mode(self, mode):
        self._idle()
        if mode not in MODES: raise ValueError('invalid mode')
        self._mode = mode
        self._transport = None

    def select_pattern(self, group, slot):
        self._idle()
        if type(group) is not int or type(slot) is not int or (group,slot) not in self._patterns:
            raise ValueError('pattern not present')
        self._address = (group,slot)
        self._transport = None

    def select_clock(self, source):
        self._idle()
        if source not in ('internal','midi_din','midi_usb'):
            raise ValueError('unsupported logical clock source')
        self._clock = source
        self._transport = None

    def write_pattern(self, pattern):
        self._idle()
        if self._mode != 'pattern_write': raise ValueError('not in pattern write mode')
        compile_track(single(self._address), {self._address:pattern})
        self._patterns[self._address] = deepcopy(pattern)
        self._transport = None

    def write_track(self, track):
        self._idle()
        if self._mode != 'track_write': raise ValueError('not in track write mode')
        compile_track(track,self._patterns)
        self._track = deepcopy(track)
        self._transport = None

    def plan(self):
        if self._mode not in ('pattern_play','track_play'):
            raise ValueError('not in playback mode')
        track = single(self._address) if self._mode == 'pattern_play' else self._track
        return deepcopy(track),deepcopy(self._patterns)

    def preview(self,bpm=120,sample_rate=48000,gate_ratio=.55):
        self._idle()
        if self._clock != 'internal': raise ValueError('external clock selected')
        trace = internal_track(*self.plan(),bpm=bpm,sample_rate=sample_rate,gate_ratio=gate_ratio)
        trace['sample_rate'] = sample_rate
        return trace

    def receive(self,sample,status,source):
        if self._clock == 'internal' or source not in ('midi_din','midi_usb'):
            raise ValueError('external MIDI clock required')
        if self._transport is None:
            candidate = Transport(*self.plan(),source=self._clock)
            result = candidate.receive(sample,status,source)
            self._transport = candidate
            return result
        return self._transport.receive(sample,status,source)

    def stop(self,sample):
        if self._transport is not None:
            return self._transport.receive(sample,0xfc,self._clock)
        return None

    def state(self):
        t=self._transport
        return dict(schema='td3mo.panel.experimental.v1',mode=self._mode,group=self._address[0],slot=self._address[1],clock=self._clock,
                    track_entries=len(entries(self._track)),running=bool(t and t.running),gate_led=bool(t and t.gate),
                    step_cursor=t.position if t else 0,hardware_access=False,physical_panel_verified=False)

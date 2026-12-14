"""Experimental track and 24 PPQ transport. Not original firmware Track Mode."""
from fractions import Fraction
import json
from .virtual import midi_trace

SCHEMA = 'td3mo.track.experimental.v1'


def entries(track):
    if not isinstance(track, dict) or set(track) != {'schema', 'entries'} or track['schema'] != SCHEMA:
        raise ValueError('invalid track document')
    rows = track['entries']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 64:
        raise ValueError('invalid track length')
    result = []
    for r in rows:
        if not isinstance(r, dict) or set(r) != {'group', 'slot', 'repeats'}:
            raise ValueError('invalid track entry')
        g,s,n = (r[k] for k in ('group','slot','repeats'))
        if any(type(x) is not int for x in (g,s,n)) or not (0 <= g < 4 and 0 <= s < 16 and 1 <= n <= 64):
            raise ValueError('invalid address or repeat count')
        result.append((g,s,n))
    return result


def encode_track(track):
    entries(track)
    return (json.dumps(track, sort_keys=True, separators=(',', ':'))+'\n').encode('ascii')


def decode_track(data):
    if len(data) > 16000:
        raise ValueError('track document too large')
    def unique(pairs):
        result = {}
        for k,v in pairs:
            if k in result: raise ValueError('duplicate track key')
            result[k] = v
        return result
    track = json.loads(data, object_pairs_hook=unique)
    entries(track)
    return track


def compile_track(track, patterns):
    """Expand normalized bank patterns; retain slot and step provenance."""
    out = []
    for g,s,n in entries(track):
        p = patterns.get((g,s))
        if not isinstance(p,dict) or set(p) != {'steps','triplet'} or type(p['triplet']) is not bool:
            raise ValueError('missing or invalid normalized pattern')
        steps = p['steps']
        if not isinstance(steps,list) or not 1 <= len(steps) <= 16 or len(out)+n*len(steps)>4096:
            raise ValueError('invalid expanded track length')
        for repeat in range(n):
            for i,step in enumerate(steps):
                if not isinstance(step,dict) or set(step)-{'time','note','accent','slide'} or step.get('time') not in ('note','tie','rest','tierest'):
                    raise ValueError('invalid step')
                if step['time']=='note' and (type(step.get('note')) is not int or not 0 <= step['note'] <= 127):
                    raise ValueError('invalid pitch')
                if any(type(step[k]) is not bool for k in ('accent','slide') if k in step):
                    raise ValueError('invalid step flag')
                out.append(dict(step=step.copy(), ticks=8 if p['triplet'] else 6, group=g, slot=s, repeat=repeat, index=i))
    return out


def compile_bank(track, bank):
    """Use existing pinned Commander codec; no separate pattern decoder."""
    from .commander_adapter import normalize
    return compile_track(track, {(g,s):normalize(list(bank.slots[g,s])) for g,s,_ in entries(track)})


class Transport:
    """Finite chain, external MIDI clock only. Start resets; Stop closes gate.
    Continue retains the cursor but cannot resurrect a stopped note. Gate is
    quantized to MIDI ticks; these policies are experimental, not measured.
    """
    def __init__(self, track, patterns, source='midi_din', gate_ratio=.55):
        if source not in ('midi_din','midi_usb') or not 0 < gate_ratio <= 1:
            raise ValueError('invalid transport policy')
        self.plan = compile_track(track, patterns)
        self.source = source
        self.ratio = gate_ratio
        self.position = self.phase = 0
        self.running = False
        self.note, self.gate, self.accent, self.slide_out = 36, False, False, False
        self.last = self.last_tick = -1

    def state(self, slide=False, trigger=False):
        return dict(note=self.note,gate=self.gate,accent=self.accent if self.gate else False,slide=slide,trigger=trigger)

    def close(self):
        self.gate = self.accent = self.slide_out = False
        return self.state()

    def receive(self, sample, status, source):
        if type(sample) is not int or sample < 0 or sample < self.last or type(status) is not int or status not in (0xFA,0xFB,0xFC,0xF8) or source not in ('midi_din','midi_usb'):
            raise ValueError('invalid clock event')
        if source == self.source and status == 0xF8 and sample == self.last_tick:
            raise ValueError('duplicate selected clock tick at same sample')
        self.last = sample
        if source != self.source: return None
        if status == 0xF8: self.last_tick = sample
        if status == 0xFA:
            self.position = self.phase = 0
            self.running = True
            return self.close()
        if status == 0xFC:
            self.running = False
            return self.close()
        if status == 0xFB:
            self.running = self.position < len(self.plan)
            return None if self.running else self.close()
        if not self.running: return None
        if self.position == len(self.plan):
            self.running = False
            return self.close()
        row = self.plan[self.position]
        step, ticks = row['step'], row['ticks']
        kind = step['time']
        state = None
        if self.phase == 0:
            if kind == 'note':
                slide = self.gate and self.slide_out
                self.note,self.gate,self.accent = step['note'],True,bool(step.get('accent'))
                self.slide_out = bool(step.get('slide'))
                state = self.state(slide=slide,trigger=not slide)
            elif kind == 'tie': state = self.state()
            else: state = self.close()
        next_kind = self.plan[self.position+1]['step']['time'] if self.position+1 < len(self.plan) else 'rest'
        hold = next_kind == 'tie' or (next_kind == 'note' and self.slide_out)
        release = max(1,min(ticks,round(ticks*self.ratio)))
        if self.gate and not hold and self.phase == release:
            state = self.close()
        self.phase += 1
        if self.phase == ticks:
            self.position += 1
            self.phase = 0
        return state


def clocked_track(track, patterns, events, samples, source='midi_din', gate_ratio=.55):
    """Replay sample-stamped logical clock events, returning contiguous audio segments."""
    if type(samples) is not int or samples < 1 or samples > 192000*120:
        raise ValueError('invalid render duration')
    if not isinstance(events,list) or len(events)>50000:
        raise ValueError('invalid clock event count')
    t = Transport(track,patterns,source,gate_ratio)
    timeline = {0:t.state()}
    for row in events:
        if not isinstance(row,(list,tuple)) or len(row)!=3 or type(row[0]) is not int or not 0 <= row[0] <= samples:
            raise ValueError('invalid clock row')
        state = t.receive(*row)
        if state is not None: timeline[row[0]]=state
    times = sorted(x for x in timeline if x<samples) + [samples]
    segments = [dict(sample=a,samples=b-a,**timeline[a]) for a,b in zip(times,times[1:])]
    return dict(schema='td3mo.track.trace.experimental.v1',hardware_access=False,segments=segments,
                midi=midi_trace(segments), completed=t.position==len(t.plan),
                limits=['gate quantized to clock ticks','finite track','not hardware Track Mode'])


def internal_track(track, patterns, bpm=120, sample_rate=48000, gate_ratio=.55):
    if type(sample_rate) is not int or not 8000 <= sample_rate <= 192000 or not 20 <= bpm <= 400:
        raise ValueError('invalid timing')
    ticks = sum(r['ticks'] for r in compile_track(track,patterns))
    interval = Fraction(60*sample_rate,1)/Fraction(str(bpm))/24
    count = round(ticks*interval)
    if count > sample_rate*120: raise ValueError('duration exceeds 120 seconds')
    events = [[0,0xfa,'midi_din']] + [[round(i*interval),0xf8,'midi_din'] for i in range(ticks)] + [[count,0xfc,'midi_din']]
    return clocked_track(track,patterns,events,count,gate_ratio=gate_ratio)

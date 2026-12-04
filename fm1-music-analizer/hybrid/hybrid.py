"""Experimental event interchange, conservative agreement and note evaluation."""
from dataclasses import dataclass, asdict, replace
from math import isclose, isfinite
from typing import Optional
import json

@dataclass(frozen=True)
class Event:
    pitch: int
    onset: float
    end: float  # detected end; neither audible end nor MIDI note-off
    engine: str
    frequency_hz: Optional[float] = None
    note_off: Optional[float] = None
    velocity: Optional[int] = None
    instrument: Optional[str] = None
    family: Optional[str] = None  # instrument family
    role: Optional[str] = None
    confidence: Optional[float] = None  # calibrated probability, if calibration_id exists
    spectral_evidence: Optional[dict] = None
    validation: str = 'unvalidated'
    track_id: Optional[str] = None
    audible_end: Optional[float] = None
    model_family: Optional[str] = None
    model_id: Optional[str] = None
    model_revision: Optional[str] = None
    calibration_id: Optional[str] = None
    raw_score: Optional[float] = None
    gm_program: Optional[int] = None  # zero-based predicted/known GM program
    program_source: Optional[str] = None
    velocity_source: Optional[str] = None

    def __post_init__(self):
        if isinstance(self.pitch, bool) or not isinstance(self.pitch, int) or not 0 <= self.pitch <= 127:
            raise ValueError('pitch must be MIDI 0..127')
        if not all(isfinite(x) for x in (self.onset, self.end)) or self.onset < 0 or self.end <= self.onset:
            raise ValueError('invalid event interval')
        if not self.engine:
            raise ValueError('engine required')
        for value in (self.note_off, self.audible_end):
            if value is not None and (not isfinite(value) or value < self.onset):
                raise ValueError('invalid end')
        if self.frequency_hz is not None and (not isfinite(self.frequency_hz) or self.frequency_hz <= 0):
            raise ValueError('invalid frequency')
        if self.confidence is not None and (not isfinite(self.confidence) or not 0 <= self.confidence <= 1 or not self.calibration_id):
            raise ValueError('confidence requires calibration and range 0..1')
        if self.raw_score is not None and not isfinite(self.raw_score):
            raise ValueError('invalid raw score')
        if self.gm_program is not None and (isinstance(self.gm_program, bool) or not isinstance(self.gm_program, int) or not 0 <= self.gm_program <= 127 or not self.program_source):
            raise ValueError('GM program requires provenance and range 0..127')
        if self.velocity is not None and (isinstance(self.velocity, bool) or not isinstance(self.velocity, int) or not 0 <= self.velocity <= 127):
            raise ValueError('invalid velocity')

    def export(self):
        result = asdict(self)
        result['duration'] = self.end - self.onset
        return result

def event_from_dict(row):
    row = dict(row)
    duration = row.pop('duration', None)
    event = Event(**row)
    if duration is not None and (not isfinite(duration) or not isclose(duration, event.end-event.onset, rel_tol=1e-9, abs_tol=1e-9)):
        raise ValueError('duration does not match detected end')
    return event

def load_json(path, engine=None):
    with open(path, encoding='utf8') as f:
        rows = json.load(f)
    if not isinstance(rows, list):
        raise ValueError('expected list')
    return [event_from_dict({**row, **({'engine': engine} if engine is not None else {})}) for row in rows]

def consensus(events, tolerance=0.05, minimum_engines=2):
    """Produce proposals only; ambiguous matches and uncalibrated timing abstain.

    Connected components with more than one event per family are ambiguous (including
    possible reattacks), and are not merged. Never alters the original input events.
    """
    if tolerance < 0 or not isfinite(tolerance) or minimum_engines < 2:
        raise ValueError('invalid consensus configuration')
    events = list(events)
    remaining = set(range(len(events)))
    accepted, abstained, octave_disagreements = [], [], []
    for i, a in enumerate(events):
        for j in range(i+1, len(events)):
            b = events[j]
            if (a.role == 'percussion') == (b.role == 'percussion') and abs(a.pitch-b.pitch) == 12 and abs(a.onset-b.onset) <= tolerance:
                octave_disagreements.append({'indices': [i,j], 'reason': 'octave difference; no automatic correction'})
    while remaining:
        component = {min(remaining)}
        remaining -= component
        frontier = list(component)
        while frontier:
            i = frontier.pop()
            neighbors = {j for j in remaining if (events[i].role == 'percussion') == (events[j].role == 'percussion') and events[i].pitch == events[j].pitch and abs(events[i].onset-events[j].onset) <= tolerance}
            component |= neighbors
            remaining -= neighbors
            frontier.extend(neighbors)
        cluster = [events[i] for i in sorted(component)]
        families = [e.model_family for e in cluster]
        reason = None
        if any(not e.model_family or not e.model_id or not e.model_revision for e in cluster):
            reason = 'model identity incomplete'
        elif len(set(families)) != len(families) or len({e.model_id for e in cluster}) != len(cluster):
            reason = 'multiple events from same family or model; possible duplicate or reattack'
        elif len(families) < minimum_engines:
            reason = 'insufficient independent families'
        elif max(e.onset for e in cluster)-min(e.onset for e in cluster) > tolerance:
            reason = 'ambiguous chained onsets'
        if reason:
            abstained.append({'reason':reason,'evidence':[e.export() for e in cluster]})
            continue
        # Equal measured times need no tie-break; otherwise require explicit, comparable
        # calibrated probabilities and a unique spectral witness for the selected event.
        if len({(e.onset,e.end) for e in cluster}) == 1:
            selected = min(cluster, key=lambda e: (e.engine,e.model_id))
        else:
            supported = [e for e in cluster if e.confidence is not None and e.spectral_evidence and e.spectral_evidence.get('timing_supported') is True]
            calibrations = {e.calibration_id for e in cluster}
            if len(supported) != 1 or len(calibrations) != 1 or None in calibrations or any(e.confidence is None for e in cluster):
                abstained.append({'reason':'timing lacks comparable calibrated spectral evidence','evidence':[e.export() for e in cluster]})
                continue
            selected = supported[0]
            if selected.confidence <= max(e.confidence for e in cluster if e is not selected):
                abstained.append({'reason':'timing evidence and confidence disagree','evidence':[e.export() for e in cluster]})
                continue
        accepted.append({'event': selected.export(), 'supporting_families':sorted(families), 'evidence':[e.export() for e in cluster]})
    return {'accepted':accepted,'abstained':abstained,'octave_disagreements':octave_disagreements,'original_events':[e.export() for e in events]}

def evaluate(reference, predicted, onset_tolerance=0.05, offset_tolerance=None, *, offset_mode=None, end_field='end'):
    """Maximum-cardinality matching. offset_mode='mirex' uses max(.05, .2*reference duration)."""
    if end_field not in ('end','note_off','audible_end'):
        raise ValueError('unknown end field')
    if not isfinite(onset_tolerance) or onset_tolerance < 0 or (offset_tolerance is not None and (not isfinite(offset_tolerance) or offset_tolerance < 0)):
        raise ValueError('invalid tolerance')
    if offset_mode not in (None, 'mirex') or (offset_mode and offset_tolerance is not None):
        raise ValueError('invalid offset mode')
    if offset_mode or offset_tolerance is not None:
        if any(getattr(e,end_field) is None for e in list(reference)+list(predicted)):
            raise ValueError('selected end is unknown')
    def matches(r,p):
        if p.pitch != r.pitch or round(abs(p.onset-r.onset), 4) > onset_tolerance:
            return False
        if offset_mode == 'mirex':
            limit = max(.05, .2*(getattr(r,end_field)-r.onset))
        else:
            limit = offset_tolerance
        return limit is None or round(abs(getattr(p,end_field)-getattr(r,end_field)), 4) <= limit
    edges = [[j for j,p in enumerate(predicted) if matches(r,p)] for r in reference]
    matched = {}
    def visit(i, seen):
        for j in edges[i]:
            if j in seen: continue
            seen.add(j)
            if j not in matched or visit(matched[j],seen):
                matched[j]=i
                return True
        return False
    for i in range(len(reference)): visit(i,set())
    tp=len(matched); fp=len(predicted)-tp; fn=len(reference)-tp
    return {'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,'onset_tolerance_s':onset_tolerance,'offset_tolerance_s':offset_tolerance,'offset_mode':offset_mode,'end_field':end_field}

"""Experimental, dependency-free event interchange and conservative consensus."""
from dataclasses import dataclass, asdict
from math import isfinite
from typing import Optional
import json

@dataclass(frozen=True)
class Event:
    pitch: int
    onset: float
    end: float
    engine: str
    frequency_hz: Optional[float] = None
    note_off: Optional[float] = None
    velocity: Optional[int] = None
    instrument: Optional[str] = None
    family: Optional[str] = None
    role: Optional[str] = None
    confidence: Optional[float] = None  # calibrated only when supplied by a calibrated source
    spectral_evidence: Optional[dict] = None
    validation: str = 'unvalidated'
    track_id: Optional[str] = None

    def __post_init__(self):
        if isinstance(self.pitch, bool) or not isinstance(self.pitch, int) or not 0 <= self.pitch <= 127:
            raise ValueError('pitch must be MIDI 0..127')
        if not all(isfinite(x) for x in (self.onset, self.end)) or self.onset < 0 or self.end <= self.onset:
            raise ValueError('invalid event interval')
        if not self.engine:
            raise ValueError('engine required')
        if self.note_off is not None and (not isfinite(self.note_off) or self.note_off < self.onset):
            raise ValueError('invalid note off')
        if self.frequency_hz is not None and (not isfinite(self.frequency_hz) or self.frequency_hz <= 0):
            raise ValueError('invalid frequency')
        if self.confidence is not None and (not isfinite(self.confidence) or not 0 <= self.confidence <= 1):
            raise ValueError('invalid confidence')
        if self.velocity is not None and (isinstance(self.velocity, bool) or not isinstance(self.velocity, int) or not 0 <= self.velocity <= 127):
            raise ValueError('invalid velocity')

    def export(self):
        result = asdict(self)
        result['duration'] = self.end - self.onset
        return result

def load_json(path, engine):
    """Adapter for pre-normalized JSON; no inference or model execution."""
    with open(path, encoding='utf8') as f:
        rows = json.load(f)
    if not isinstance(rows, list):
        raise ValueError('expected list')
    return [Event(**{**row, 'engine': engine}) for row in rows]

def consensus(events, tolerance=0.05, minimum_engines=2):
    """Require independent engines and matching pitch/onset; unresolved events abstain.

    Output preserves a representative's timing and provenance; no probability calibration
    or instrument/role inference is implied. Greedy clusters are anchored, not transitive.
    """
    if tolerance < 0 or not isfinite(tolerance) or minimum_engines < 2:
        raise ValueError('invalid consensus configuration')
    remaining = sorted(events, key=lambda e: (e.onset, e.pitch, e.engine))
    accepted, abstained = [], []
    while remaining:
        anchor = remaining.pop(0)
        cluster = [anchor]
        used = {anchor.engine}
        keep = []
        for candidate in remaining:
            if candidate.pitch == anchor.pitch and abs(candidate.onset-anchor.onset) <= tolerance and candidate.engine not in used:
                cluster.append(candidate)
                used.add(candidate.engine)
            else:
                keep.append(candidate)
        remaining = keep
        if len(used) >= minimum_engines:
            accepted.append({'event': anchor.export(), 'supporting_engines': sorted(used), 'evidence': [e.export() for e in cluster]})
        else:
            abstained.extend(e.export() for e in cluster)
    return {'accepted': accepted, 'abstained': abstained}

def evaluate(reference, predicted, onset_tolerance=0.05, offset_tolerance=None):
    """Maximum-cardinality one-to-one matching, MIDI pitch exact, seconds tolerances."""
    if not isfinite(onset_tolerance) or onset_tolerance < 0 or (offset_tolerance is not None and (not isfinite(offset_tolerance) or offset_tolerance < 0)):
        raise ValueError('invalid tolerance')
    edges = [[j for j, p in enumerate(predicted) if p.pitch == r.pitch and abs(p.onset-r.onset) <= onset_tolerance and (offset_tolerance is None or abs(p.end-r.end) <= offset_tolerance)] for r in reference]
    matched = {}
    def visit(i, seen):
        for j in edges[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in matched or visit(matched[j], seen):
                matched[j] = i
                return True
        return False
    for i in range(len(reference)):
        visit(i, set())
    tp = len(matched); fp = len(predicted)-tp; fn = len(reference)-tp
    precision = tp/(tp+fp) if tp+fp else None
    recall = tp/(tp+fn) if tp+fn else None
    f1 = 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None
    return {'tp':tp,'fp':fp,'fn':fn,'precision':precision,'recall':recall,'f1':f1,'onset_tolerance_s':onset_tolerance,'offset_tolerance_s':offset_tolerance}

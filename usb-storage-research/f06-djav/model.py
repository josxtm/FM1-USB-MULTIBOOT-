"""Model of two logical slots, not a flasher. SHA-256 checks synthetic data only."""
from dataclasses import dataclass, replace
from hashlib import sha256

LIMIT = 128

@dataclass(frozen=True)
class Artifact:
    target: str
    layout: str
    version: int
    payload: bytes
    digest: str

def verify(a, target, layout):
    return (a is not None and (a.target, a.layout) == (target, layout)
            and type(a.version) is int and a.version >= 1
            and type(a.payload) is bytes and 0 < len(a.payload) <= LIMIT
            and sha256(a.payload).hexdigest() == a.digest)

@dataclass(frozen=True)
class State:
    target: str
    layout: str
    slots: tuple[Artifact | None, Artifact | None]
    active: int = 0
    phase: str = 'stable'
    receipt: tuple[int, str] | None = None

    def valid(self, slot):
        return verify(self.slots[slot], self.target, self.layout)

def fixture(layout, version, name, target='F06-SYNTH'):
    b = ('F06-TEST-ONLY:' + name).encode('ascii')
    return Artifact(target, layout, version, b, sha256(b).hexdigest())

def initial(layout):
    if layout not in ('OLD-MODEL', 'NEW-MODEL'):
        raise ValueError('unknown layout')
    return State('F06-SYNTH', layout, (fixture(layout, 1, 'baseline'), None))

def put(s, i, value, **kw):
    slots = list(s.slots)
    slots[i] = value
    return replace(s, slots=tuple(slots), **kw)

def recover(s):
    """Cold restart: a trial is never confirmation; the verified baseline wins."""
    if s.valid(s.active):
        keep = s.receipt == (
            s.slots[s.active].version, s.slots[s.active].digest)
        s = s if s.phase == 'stable' else put(s, 1-s.active, None)
        return replace(s, phase='stable', receipt=s.receipt if keep else None)
    if s.phase == 'stable' and s.valid(1 - s.active):
        return replace(s, active=1-s.active, receipt=None)
    return replace(s, slots=(None, None), phase='manual_recovery', receipt=None)

def restore(s, backup):
    """An explicitly provided, validated external backup, never auto-selected."""
    if s.phase != 'manual_recovery' or not verify(backup, s.target, s.layout):
        raise ValueError('restore not admitted')
    return put(s, s.active, backup, phase='stable', receipt=None)

def update(s, a, stop=None, trial_ok=True, corrupt_staged=False):
    """Labeled cut points with atomic record replacement assumed, not tested here."""
    allowed = (None, 'before_stage', 'partial', 'staged', 'trial',
               'before_commit', 'after_commit')
    if stop not in allowed:
        raise ValueError('unknown cut')
    if s.phase != 'stable' or not s.valid(s.active) or not verify(a, s.target, s.layout):
        raise ValueError('incompatible or invalid')
    if a.version <= s.slots[s.active].version:
        raise ValueError('stale version')
    if stop == 'before_stage':
        return recover(s)
    i = 1 - s.active
    s = put(s, i, None, phase='staging')
    if stop == 'partial':
        return recover(s)
    s = put(s, i, replace(a, payload=b'invalid') if corrupt_staged else a)
    if stop == 'staged' or not s.valid(i):
        # A bad staged copy is never promoted.
        return recover(s)
    s = replace(s, phase='trial')
    if stop in ('trial', 'before_commit') or not trial_ok:
        return recover(s)
    s = replace(s, phase='stable', active=i, receipt=(a.version, a.digest))
    return recover(s) if stop == 'after_commit' else s

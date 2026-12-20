"""Offline backup evidence checks. Never grants hardware write permission."""
from dataclasses import dataclass
from hashlib import sha256
import re

HEX = re.compile(r"[0-9a-f]{64}")
CHIP = re.compile(r"[0-9A-F]{6}")
MAX_SNAPSHOT = 16 * 1024 * 1024  # laboratory limit, not a flash specification


@dataclass(frozen=True)
class Observation:
    unit_ref: str
    chip: str
    capacity: int
    factory_start: int
    factory_end: int
    factory_digest: str


@dataclass(frozen=True)
class BackupRecord:
    unit_ref: str
    chip: str
    digest: str


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def audit_backup(observed: Observation, record: BackupRecord,
                 first: bytes, second: bytes) -> tuple[str, ...]:
    """Check consistency only. Caller provenance and read independence are not proven."""
    errors = []
    if not isinstance(observed.unit_ref, str) or not observed.unit_ref.strip():
        errors.append("identity_unknown")
    if record.unit_ref != observed.unit_ref:
        errors.append("cross_unit")
    if not isinstance(observed.chip, str) or not CHIP.fullmatch(observed.chip):
        errors.append("chip_unknown")
    if record.chip != observed.chip:
        errors.append("chip_mismatch")
    if type(observed.capacity) is not int or not 0 < observed.capacity <= MAX_SNAPSHOT:
        return tuple(errors + ["capacity_invalid"])
    if not all(isinstance(x, bytes) for x in (first, second)):
        return tuple(errors + ["invalid_read_type"])
    if len(first) != observed.capacity or len(second) != observed.capacity:
        return tuple(errors + ["incomplete_read"])
    if first != second:
        errors.append("reads_differ")
    if not isinstance(record.digest, str) or not HEX.fullmatch(record.digest) or digest(first) != record.digest:
        errors.append("backup_digest_mismatch")
    start, end = observed.factory_start, observed.factory_end
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= observed.capacity:
        return tuple(errors + ["factory_range_invalid"])
    if not isinstance(observed.factory_digest, str) or not HEX.fullmatch(observed.factory_digest):
        errors.append("factory_evidence_missing")
    else:
        factory = first[start:end]
        if all(x == 0 for x in factory) or all(x == 255 for x in factory):
            errors.append("factory_evidence_ambiguous")
        if digest(factory) != observed.factory_digest:
            errors.append("factory_digest_mismatch")
    return tuple(errors)

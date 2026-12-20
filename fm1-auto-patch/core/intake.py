"""AP-02/03 offline intake. No networking, USB, FWSC parsing or flashing."""
from dataclasses import dataclass
from hashlib import sha256
import re
from urllib.parse import urlsplit

MAX_BYTES = 16 * 1024 * 1024  # laboratory policy, not a hardware capacity
DIGEST = re.compile(r"[0-9a-f]{64}")
CHIP = re.compile(r"[0-9A-F]{6}")


def digest_ok(value):
    return isinstance(value, str) and DIGEST.fullmatch(value) is not None


def https_url(value):
    try:
        u = urlsplit(value)
        return (u.scheme == "https" and bool(u.hostname) and
                u.username is None and u.password is None and not u.fragment)
    except (ValueError, TypeError, AttributeError):
        return False


@dataclass(frozen=True)
class Entry:
    project: str
    version: str
    source_url: str
    download_url: str | None
    digest: str | None
    chips: tuple[str, ...]
    license_id: str
    recommendation: int = 0  # editorial score, never downloads

    def __post_init__(self):
        if not all(isinstance(s, str) and s.strip() for s in
                   (self.project, self.version, self.license_id)):
            raise ValueError("missing metadata")
        if not https_url(self.source_url):
            raise ValueError("invalid source")
        if (self.download_url is None) != (self.digest is None):
            raise ValueError("download and digest must be paired")
        if self.download_url is not None and not (
                https_url(self.download_url) and digest_ok(self.digest)):
            raise ValueError("invalid download metadata")
        if not isinstance(self.chips, tuple) or any(
                not isinstance(c, str) or not CHIP.fullmatch(c) for c in self.chips):
            raise ValueError("invalid flash IDs")
        if type(self.recommendation) is not int or not 0 <= self.recommendation <= 100:
            raise ValueError("invalid recommendation")


def top25(entries):
    """One recommendation per project; ties resolved deterministically."""
    ranked = sorted(entries, key=lambda e: (-e.recommendation, e.project.casefold(),
                                            e.version, e.digest or ""))
    result, seen = [], set()
    for e in ranked:
        key = e.project.casefold()
        if key not in seen:
            result.append(e)
            seen.add(key)
        if len(result) == 25:
            break
    return tuple(result)


def verify_payload(entry, chunks):
    """Verify bounded bytes from an injected reader; return no install permission."""
    if entry.digest is None:
        raise ValueError("link-only entry")
    h, size = sha256(), 0
    for chunk in chunks:
        if not isinstance(chunk, bytes):
            raise ValueError("non-byte chunk")
        size += len(chunk)
        if size > MAX_BYTES:
            raise ValueError("laboratory size limit")
        h.update(chunk)
    if not size or h.hexdigest() != entry.digest:
        raise ValueError("payload integrity mismatch")
    return h.hexdigest(), size


@dataclass(frozen=True)
class Profile:
    source_digest: str
    chip: str
    recipe: str


def classify(entry, verified_digest, chip, profiles):
    """A matching recipe is a lab candidate only, never a green/flash state."""
    if entry.digest is None or verified_digest != entry.digest:
        return "BLOCKED_INTEGRITY"
    if not isinstance(chip, str) or not CHIP.fullmatch(chip) or chip not in entry.chips:
        return "BLOCKED_HARDWARE"
    matches = [p for p in profiles if p.source_digest == verified_digest and p.chip == chip]
    if len(matches) != 1 or not matches[0].recipe.strip():
        return "BLOCKED_PROFILE"
    return "LAB_CANDIDATE_ONLY"

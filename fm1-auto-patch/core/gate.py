"""Offline policy model. Never accesses hardware or grants real flash permission."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Evidence:
    device: str
    memory: str
    backup_device: str
    backup_verified: bool = False
    recovery_verified: bool = False
    exact_profile: bool = False
    integrity_verified: bool = False
    audio_validated: bool = False
    physical_validated: bool = False
    usb_exclusive: bool = False
    user_confirmed: bool = False

def blockers(e: Evidence) -> tuple[str, ...]:
    checks = {
        "device_unknown": bool(e.device.strip()),
        "memory_unknown": e.memory in {"OLD", "NEW"},
        "backup_wrong_device": bool(e.device.strip()) and e.device == e.backup_device,
        "backup_unverified": e.backup_verified,
        "recovery_unverified": e.recovery_verified,
        "profile_unverified": e.exact_profile,
        "integrity_unverified": e.integrity_verified,
        "audio_unverified": e.audio_validated,
        "physical_unverified": e.physical_validated,
        "usb_unverified": e.usb_exclusive,
        "authorization_missing": e.user_confirmed,
    }
    return tuple(reason for reason, ok in checks.items() if not ok)

"""TD-3-MO laboratory infrastructure; no synthesis backend yet."""
def capabilities():
    return {
        "schema": "td3mo.capabilities.v1",
        "device": "td-3-mo",
        "mode": "offline",
        "status": "infrastructure_only",
        "hardware_access": False,
        "capabilities": {
            name: "planned" for name in (
                "audio_render", "mo_controls", "sequencer", "pattern_memory",
                "midi", "sysex", "usb_virtual", "cv_gate", "sync", "fm1_adapter"
            )
        },
    }

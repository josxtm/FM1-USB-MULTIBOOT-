"""TD-3-MO laboratory; offline prototype, no calibrated synthesis backend."""
def capabilities():
    return {
        'schema': 'td3mo.capabilities.v1',
        'device': 'td-3-mo',
        'mode': 'offline',
        'status': 'prototype_offline',
        'hardware_access': False,
        'capabilities': {
            name: 'planned' for name in (
                'audio_render', 'mo_controls', 'sequencer', 'pattern_memory',
                'midi', 'sysex', 'usb_virtual', 'cv_gate', 'sync', 'fm1_adapter'
            )
        },
        'diagnostic_capabilities': {
            name: 'software_tested_subset' for name in (
                'reference_wav', 'normalized_step_scheduler', 'synthetic_64_slot_bank',
                'pattern_sysex_read_write_virtual', 'midi_note_trace', 'logical_gate_segments'
            )
        },
        'native_backend': 'blocked_local_source_checkout',
        'commander_codec': 'source_verified_execution_pending',
    }

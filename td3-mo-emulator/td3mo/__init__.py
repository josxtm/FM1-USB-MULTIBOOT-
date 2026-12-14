"""TD-3-MO laboratory; offline prototype, no calibrated synthesis backend."""
__version__ = '0.1.0-RC1'


def capabilities():
    return {
        'schema': 'td3mo.capabilities.v1',
        'device': 'td-3-mo',
        'version': __version__,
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
                'pattern_sysex_read_write_virtual', 'midi_note_trace', 'logical_gate_segments',
                'midi_clock_start_stop', 'logical_sync_pulse_trace', 'normalized_cv_target_trace',
                'native_request_contract', 'reference_integrated_session', 'commander_codec_synthetic_roundtrip'
            )
        },
        'native_backend': 'acid303_headless_software_tested',
        'commander_codec': 'software_tested_synthetic_patterns',
    }

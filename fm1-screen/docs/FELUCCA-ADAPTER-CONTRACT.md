# FELUCCA LIVE adapter contract

Research only; no Android wiring, MIDI transmission, firmware writes or restart.

Inputs: validated FL INFO, TRACK, DUMP and change notifications; session reset on disconnect. The reducer is the authority for known parameter snapshots, not physical UI state. A change invalidates the previous snapshot until refreshed. INFO capability tail remains opaque.

Renderer: original upstream browser WASM, identified by source commit and binary SHA-256. A virtual boot is not a physical instrument reboot. Copy exactly 115200 bytes from web_screen after validating memory bounds; use web_screen_draws as a virtual redraw counter. Never route emulated audio to speakers.

Outputs must carry independent provenance: firmware version, renderer hash, virtual frame revision, parameter snapshot revision, and physicalScreenKnown=false. A virtual framebuffer is not evidence of physical LCD mirroring. Do not mark the frame as parameter-synchronized until an explicit, tested state application mechanism exists.

The upstream web_midi interface is channel MIDI, not a generic FL SysEx ingress. Do not pass FL messages to it or assume it updates the editor state. Investigate existing exported setters or a separately reviewed host-only bridge before implementing state application. No changes to the physical firmware.

Acceptance: malformed input tests, reset and invalidation tests, deterministic virtual framebuffer, source/version provenance, explicit unknown navigation state, no outbound MIDI and no audio output. Physical validation remains separate.

[BRIDGE-01](FELUCCA-BRIDGE-01.md) implements this boundary for the pinned v1.8.4 host variant. Only a verified engine readback and redraw can mark its selected-track and global parameters as synchronized. The independent browser reference remains unchanged.

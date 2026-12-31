# FAB-00 — preflight 2026-12-15
Read-only source audit, not runtime acceptance.
| Repository | Inspected commit | License evidence |
|---|---|---|
| mobile-next/mobile-mcp | 2e10ec1450e59330a9c3ecdf3f27f261feac267d | LICENSE Apache-2.0; package.json Node >=20 |
| oscaracena/net-midi-vd | 2d2788f5aac1a884ba89049b76a8da039049fb33 | LICENSE GPL v3; README Android >=10, MIDI 1 virtual device to Network MIDI 2.0 |
| surban/usb-gadget | d495d3a17623e461d9f752192b9683b62571b136 | LICENSE Apache-2.0, Cargo.toml 1.3.0 Rust >=1.77 |
| xairy/raw-gadget | 8c6de5448ef2b8e4fc37021208c86c3f4dd579dc | root LICENSE fetch 404; audit per component pending |
All source pins inspected through GitHub. Not approved installation pins until transitive/license/security checks.
Local preflight: x86_64, python3, Node 22.16.0, npm and Java found; adb/emulator/sdkmanager not on PATH; /dev/kvm, /dev/raw-gadget, /sys/class/udc not located. No Android execution. Runner external not verified. USB standard MIDI prefers configfs composite; raw gadget fallback, dummy HCD lacks isochronous support. Network MIDI 2.0 requires compatible host endpoint, not raw MIDI TCP. Evaluate upstream NetUMP/BEBSDK referenced by net-midi-vd, before implementing protocol. Mobile MCP local only, no paid cloud or automatic client reconfiguration.
Next gate: offline contract tests and versioned provenance, authorized runner inventory, APK SHA and central profile admission. No real E2E, no agent receipt.

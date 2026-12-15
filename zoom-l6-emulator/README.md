# ZOOM L6 EMULATOR LAB
2026-12-15 UTC — initial infrastructure; no agents, no GUI, no physical writes.
Applies FM1-DOCUMENTATION-STANDARD.md. Architecture baseline main FM1-UNIVERSE.json blob 3a3163f02fa4f784af3c4a56e5058f6cf6e7a695; PROJECTS.json blob ae6d180cf3ff0652d8fd6a7463b4555705df5d43.
## Upstream
https://github.com/derekstavis/zoom-l6-hacks — GPL-3.0-or-later; QEMU GPL-2.0-or-later per upstream README. No proprietary firmware redistribution. Source checkout commit and license files must be verified before execution.
Directly inspected upstream documents: docs/emulator/audio.md blob eb9f106dad8f70e2e1866e3b11ec05c8ec2289f9; docs/emulator/usb.md blob 3bda5c6d3d616e47516dee02e8f51bb93622c222; docs/development/testing.md blob 7fb9fc7097be6b56016299c08132b5a00a4d62cc.
Upstream now documents actual firmware SAI/eDMA processing, WAV injection, SD recording and diagnostic USB stereo roundtrip. Live input and analog fidelity not established. Do not build substitute DSP until gaps measured.
## Roadmap / acceptance
F01 branch and discovery PR; F02 pin source and private stock L6.BIN SHA256; F03 build custom QEMU and run stock L6 boot; F04 control/MIDI cases; F05 WAV input and digital output comparisons; F06 recorder WAV verification; F07 USB diagnostic stereo then multichannel and OS transport separately; F08 FM1/TD3 PCM exchange; F09 APK bridge; F10 physical comparison; F11 audit and archive.
## Operation
Use Linux x86_64 with Rust, QEMU build dependencies, POSIX shared memory and sockets. In pinned upstream checkout run cargo run -p qemu-build -- --minimal only after checking CLI syntax, cargo l6test list, cargo l6test check --config config.toml. Configure only stock L6 package locally. Select L6 headless cases using verified CLI help. Record source commit, binary/firmware SHA256, case IDs, exit status, logs and output hashes. Never count upstream claims as local PASS.
## Interfaces
Adapter to existing FM1 dispatcher only after inspecting its contract; no new authority or CHO destinations. Digital PCM/WAV, MIDI, SD and USB diagnostic paths distinct from OS-level USB device.
## Known issues / execution history
INIT-001: documentation inspected; source checkout/build/firmware execution NOT_EXECUTED. No firmware package or runner verified yet. No new workflows or schedules authorized. No physical tests. No private artifacts generated.
## Changelog
Unreleased: initial architecture, evidence gates and upstream findings.

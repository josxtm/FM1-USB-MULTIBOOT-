# INIT-002 — 2026-12-15 UTC
Source commit: 96682095feb0a7b1cbc8dcc1c615a9641a84dda2 (derekstavis/zoom-l6-hacks).
LICENSE and NOTICE inspected; upstream Rust GPL-3.0-or-later; QEMU model GPL-2.0-or-later. No copied upstream code or firmware.
Stock L6 1.20 official source: https://zoomcorp.com/es/es/noticias/l6_v120/
Expected SHA256 from upstream docs/guides/firmware-packages.md: 0517813eca54f29f6bb70d2010d9b34642c16613bea3e7c8c9e6d73bf1c5ba60. Expected hash is not a measured local hash.
Upstream docs/guides/model-compatibility.md, docs/guides/linux.md, docs/development/tools/l6test.md and qemu-build.md inspected at pin.
Local executor probe: x86_64; git /usr/bin/git; cargo absent; qemu-system-arm absent. git ls-remote returned 128: Could not resolve host: github.com. Container service returned ClientResponseError twice. No source checkout or binary obtained; firmware download URL located, bytes not verified.
boot.sh authored, not executed or syntax-checked in this cycle. Requires clean pinned upstream checkout, Rust and build dependencies, private verified L6.BIN and fresh private output directory. F03 NOT_EXECUTED; no case PASS, no artifact delivery. Retry when a compatible network-enabled executor is available. Existing FM1 dispatcher/runner must be inspected before any integration. No new automations or hardware changes.

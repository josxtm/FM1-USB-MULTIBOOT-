# USB-STORAGE-001 / F03-R2 — polled SIE subset
Parent 0d8104218b58ed145c4f54da20043280f9bfc92e. Research only.
Sources: m-unbricker @204f88ddfb9d9b552018bd199bfa7daf62c1591d src/husb.rs c22a09bfb346739726eed69cd53d9808f1f8fea7 and docs/husb-notes.md c35f93f180af915ca62d516d831bd9cd5f6e054e. Source-based register observations, not independently verified silicon facts. Independent Python model, no copied Rust/SDK driver.
## Local re-execution after interrupted publication
14/14 normal (1.211s), 14/14 Python -O (0.740s), 14/14 with C UBSan library (1.090s), previous transfer fixture regression 19/19 (1.250s). All exit 0; no diagnostic. Same tests not counted multiple times. Local Git blobs sie.py e523c1235b7deccf061e1dfa19b9384116507d4f, test_sie.py 11b3d47e229f5b1a6a21e4f63bb1a86cce8edd38. Libraries SHA256 libbridge.so dbe1ac96be417cdbbd86df5e85663e56c378d61ee912be370d30f6d04636d9bd; libbridge-ubsan.so 5c6ff68cf7f5836a264b91a06b4f324607027bbc399c9d496321948eff16b4f6. No binary published.
From usb-storage-research after building F02-R4 libraries:
```sh
python f03-sie/test_sie.py /tmp/libbridge.so -q
python -O f03-sie/test_sie.py /tmp/libbridge.so -q
python f03-sie/test_sie.py /tmp/libbridge-ubsan.so -q
python f03-host/test_usb_host.py /tmp/libbridge.so -q
```
## Scope and next gate
Seven MMIO addresses, CON1/MACK, indexed EP0/EP1 CSR, 512-byte synthetic RAM/DMA, synchronous control subset and bulk, reset, extraction with external digest, MBR, bounds, stale sessions. No timing/IRQ/CPU execution, physical USB, native Rust engine, firmware or device-role regression. Host-only model rejects device role; unknown SIE reads return zero; no complete hardware trace. Local preflight: cargo/rustc unavailable, engine/FWSC not found in scanned /tmp and /mnt/data depth 4, git ls-remote fails DNS. Native integration NOT_EXECUTED; no central contract edits, hardware, firmware, write or merge. Next native adapter on authorized worker with pinned sources and existing native device regression.

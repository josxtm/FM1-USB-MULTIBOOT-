# USB-STORAGE-COORD-001 / F04-R1
2026-12-17. Base 78ea6defd979c6b5dabc24c4593730ab7d4052bb. Independent synthetic block journal, no changes to native candidate.
Local Python unittest 14/14 PASS, 0.090 s; Python -O 14/14 PASS, 0.076 s. Same cases repeated. Test every_cut_offset covers all 1073 truncation offsets in a 1072-byte journal record (16 header + 1024 payload + 32 digest), with a prior committed sector. No partial data accepted: cuts 0..1071 replay previous state, cut 1072 recovers complete write whose acknowledgement was lost. This is a modeled append-only persistent byte prefix, not an actual power loss or physical durability test.
Other tests cover range, payload, max 16 sectors, immutable 32-sector base, overlapping writes, retry after recovery, stale sessions, sampled corruption, wrong same-size base, duplicate record, invalid cut and geometry. No writes to device or disk images on filesystem. SHA256 binds record to base identity, not authentication.
Reproduce from repository root:
```sh
python usb-storage-research/f04-r1/test_overlay.py -v
python -O usb-storage-research/f04-r1/test_overlay.py -q
```
Source Git blob d87b9e2d81703b1c8961c30463ebe941ae837762; SHA256 8574517d376b61aade22ccf2166e106ff5d791f872a067864dd38ff724f9aa70.
Limits: in-memory model, caller owns trusted immutable base and journal, not security boundary, no fsync/real file/USB transport/FAT write or concurrent access, no durable acknowledgement guarantee outside model. A corrupted final header that increases a valid count may be mistaken for an incomplete append; valid-prefix truncation cannot be detected without independent committed watermark. No claim of exhaustive corruption detection, malicious-media safety, or actual power-loss durability. Next: independent committed watermark and bounded journal, file-backed disposable fixture with fault injection, later FAT mirror/metadata ordering. Native F03-R3/R4 remain read-only. No merge, firmware, hardware, deploy or central contract changes.

# FWI-DYNAMIC-004 — Acquisition queue revision 4
Date: 2026-12-14 (22:27 UTC / 23:27 Madrid). State: QUEUE_TRANSPORT_PASS / 32_SOURCE_BYTES_VERIFIED / 9_NEW_DRIVE_PENDING.

## Inventory reconciliation
Recomputed all 26 locally fetched Drive firmware copies: 15,994,546 bytes, all previously approved digests/lengths match. Latest private receipt SHA-256 cb7a6e97cd440ac4084976d2c5ac421ca3e534d9e2c0ba0b8c26f5db4af699be: revision 3, 26 accepted, 9 VERIFIED_NEW + 3 VERIFIED_EXISTING, 14 rotation deferrals, no conflicts or aliases. v0.4 receipt.ok false due existing rotation defect, not acquisition failure.

## Next original packages
Prioritized next eligible families in the saved Hub catalogue, without a new Hub query. Author-tagged README for each release confirms FM-1 target; FRASIL SMK-37 packages excluded. Author release history and current full bytes reviewed in CI 49408566217 job 152077278105.
| Family | Snapshot current | Previous | Previous -2 |
|---|---|---|---|
| CoralFlower | 8.0.2 | 8.0.1 | 8.0 |
| Clipper | 1.3.1 | 1.3 | 1.2 |
| FRASIL | 3.5 | 3.4.1 | 3.4 |
Queue revision 4, immutable metadata pointer https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/326338742e625a6e449192f1a5b60e2dafa16aac/fm1-practice/knowledge-base/storage/native/acquisition-queue.json . All 23 previous queued identities retained, 9 added, 3 fixed identities remain in worker. 35 potential versions in 13 families, 26 independently verified archived, 9 pending Drive. Existing four automatic Hub rules unchanged; new families admitted via reviewed manifest, not automatic history enumeration.
Final CI https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49408699380/job/152077758616: 33/33 synthetic tests, exact runtime URL revision 4 matches checked-out bytes, 32/32 actual public author package downloads matched size/SHA-256; no private data or binary artifacts published.

## Musical relevance (author documentation, no emulation)
CoralFlower: chord/bass performance, 27 scales, arpeggiator, sequencer, USB MIDI/audio; high relevance to CHORDS and MUSIC THEORY. Clipper: 23 engines/407 sounds, hybrid synthesis, modulation matrix, bass/lead design, no song or drum tracks; complementary to SLOOP. FRASIL: drone, GLINT FM bells, bass/lead layers, MIDI sync, ambient texture; useful for intros/breaks, not measured. FRASIL documents overlapping saved-data flash areas with other firmware: isolate virtual flash per version and back up before any physical use.
JIANT: README currently identifies V10.9.25, previous V10.9.20 and V10.9.07; saved Hub V10.9.07 is metadata-only. Exact immutable package paths and hashes unresolved; do not guess or silently use old catalogue digest. Rank refers to saved catalogue, not current live installations.

No Apps Script changes, trigger change, new Hub request, Drive acquisition, emulator run or Dropbox replication in this revision. Existing handler can acquire all nine in next successful 12-item cycle if no other new pending items; user may run once or allow existing daily trigger. First scheduled execution and v0.4.1 RC deployment still unverified. No merge or extra costs contracted.
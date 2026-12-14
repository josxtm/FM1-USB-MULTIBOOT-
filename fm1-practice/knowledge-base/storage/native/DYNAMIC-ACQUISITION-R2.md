# FWI-DYNAMIC-002 — Queue revision 2, latest+2
2026-12-14. Runtime script unchanged: v0.4 commit 0bacdadba4940fead478d9ed802c9b2c8d4f007c. State: QUEUE_TRANSPORT_PASS / 14_SOURCE_BYTES_VERIFIED / DRIVE_PENDING.

Queue revision 2 (verified readback): https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/c03bed683c8606fae89dca23b170e12bc6e15236/fm1-practice/knowledge-base/storage/native/acquisition-queue.json .
Author release history review: https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49257099762/job/151541441413 . Read author-tagged README for all added versions, distinguish FM-1 assets from SMK-37, retrieve release metadata and check full bytes. No new Hub request; used existing private snapshot 2026-12-14.

| Family | Latest in reviewed snapshot | Previous | Previous -2 |
|---|---|---|---|
| SLOOP | 2.8.5 | 2.8.4 | 2.8.3 |
| Felucca | 1.8.5 | 1.8.4 (already archived) | 1.8.3 |
| Skiff | 2.8 | 2.7.2 | 2.7.1 |
| AMB-1 | 1.3.3 | 1.3.2 | 1.3.1 |
| FMini-1 | 2.6.0 | 2.5.12 | 2.5.0 |

14 queued new original packages, 3 fixed original pins already archived (including Felucca 1.8.4, V15 and Tether 1.2), 17 total version identities, 7 families. Target latest+2 defined for five families; not yet stored. FMini-1 2.5.0 has a legacy filename and README target FM-1; no assumption about compatibility with new flash. Skiff excludes all SMK-37 variants. No redistribution or physical flashing.

Regression fixture decoupled from mutable manifest, current manifest still tested for schema, duplicate keys and digests. Runs 49257359296 and 49257516696: 28/28 synthetic PASS but branch raw HTTP returned revision 1, mismatch; cache bypass also returned old bytes. No false source success. Final run https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49257600364/job/151543109976 at 09:45:41 UTC: 28/28 tests PASS; exact runtime URL returned revision 2, byte-for-byte match, all 14 original upstream packages size and SHA256 verified; QUEUE_TRANSPORT PASS. Test detects stale transport independently of source validation and fails if mismatch persists. Runtime retains monotonic revision/cached pins after acceptance. No private credentials or uploads in CI.

Four automatic Hub identity rules now enabled in manifest (SLOOP, Felucca, AMB-1, FMini-1), with exact author/chip/license/tag/hash matching. Skiff version format 2.8 is not accepted by v0.4 strict three-component auto rule: manage Skiff via reviewed manifest, no false claim of automatic discovery/admission for every family. Author history enumeration and new-family authorization still require reviewed queue updates. Tether chronology unresolved; V15 historical/stock successor provenance pending.

Drive rechecked owner and 01-ORIGINALS, 00-INDEX, 07-HISTORY: only existing three original families, no v0.4 queue checkpoints or receipts. Actual private deployment still requires owner replacing existing Code.gs with v0.4, owner constant, then diagnostic and batch. No change to existing trigger. Up to 12 items per batch, 17 total, at least two successful batches under current budget; remaining packages deferred, not errors. Re-run only the batch handler; Hub daily guard prevents duplicate request. Verify private readback before admission to emulator. No Dropbox automation, new costs, merge or deletion.
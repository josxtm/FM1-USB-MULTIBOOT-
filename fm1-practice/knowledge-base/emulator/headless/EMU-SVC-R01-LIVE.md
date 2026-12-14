# EMU-SVC-R01-LIVE — persistent claim / actual worker / custody
2026-12-14. Continuation of R01, candidate only. Existing public repository; no Sheets, extra repository, production credentials or contracted infrastructure. Correct operational Drive account verified through explicit connector selection; existing FM1_FILES root reused. No private IDs or links in public Git.

## Evidence
Original F02 public synthetic archive independently downloaded from designated Drive: 210738 bytes, outer SHA256 81f64eaffa99b22007f9aea880b24f2a6399d573d759a06846a25ccd4360f0ac, inner SHA256 2e6d701518d8a7af21e520343566a566a6cf283fae98d886bd20e8617c810114; both CRC and 7/7 manifest entries PASS.

Test branch test/fm1-r01-live-ledger. Worker probe commit dc11c051134f7943b308cee69ffb62ac46aab780 (blob 7b1a70d9dfe1c184d49bb7b0798f93a6079f1f02), workflow commit 4c01b0d951dd7d1c7727e2d8293f1f142c0edae7. Exact two synthetic fixtures only. Workflow permissions {}, one immutable added dispatch file, expected push operator, first attempt, pinned reducer reads predecessor ledger, blob and claim identity checked before worker execution. Same compatible Ubuntu userspace and original motor, E01/E02/E03 local worker. Only bounded public LCD and PCM export with original receipt, no private firmware/data. External Direction operator writes ledger submit/claim before dispatch and binds observed run via provider metadata, conditional update, then reads actual result and captures.

| Fixture | SCREEN | Original FWI |
|---|---|---|
| Run | 49201308337 | 49201542642 |
| Job | 151359290044 | 151360038003 |
| Dispatch commit | 27eb4867d4e29b75e85c36243e4953da3388734a | 7d101e31e19ada1359e503ac1055ea4db9b6c147 |
| Result | LCD CAPTURE_VERIFIED | 6/6 CAPTURE_VERIFIED |
| Receipt SHA256 | 2ec4abfa0359dd295b8685a1de387a06bed38a2754be61b8d8f252800982d468 | a871321ffb33a0e6240e4dfbe78b28a7bef10c569585842ca6d2d9dd9da3f312 |
| Artifact ID | 16712841025 | 16712817756 |
| Outer SHA256 | 5eb9ddf5bb1ad640a0bc15d4ee24f3a308c918a0e8856bc2bc34f25a751c14bb | 0106297aa99edd8a434a1b7e6dfd640d2d36f356699e10f9b419870130a475be |
| Outer bytes | 5422 | 205794 |
| Inner manifest entries | 3/3 | 4/4 |
| Drive ownership, upload, download, local SHA/CRC re-read | PASS | PASS |

Both distinct hosted runs completed success. FWI emitted LCD 172815 bytes and PCM16 429936 bytes. Each log records LEDGER_CLAIM_VERIFIED; second runner replays previous completed state. Final ledger commit 7f566ded6a043ef87ecf5f1ffc7f8527a557831d, blob b79ce7a6f2f8a27e7e2c8637f40502112368ee82, 8 events, 2 verified attempts, readback exact. No archive or ack events because Dropbox second replica and independent consumer ACK absent. Worker log's NOT_CERTIFIED cross-run flag remains correct for production; sequential cross-run replay is demonstrated, not general failure recovery or concurrent live scheduling.

## Reconciler
Pure candidate execution_ledger_reconcile.mjs blob 6a02b914cd32daf6485957306a5def6ed51e28d4, tests blob 8c08ea69b6776dbb65bfaa97950e735f30722f5e. 12/12 synthetic tests in V8 with exact published function. Strict run/branch/workflow/actor/attempt, terminal status, claim/request/receipt/capabilities and artifact/readback identity checks. Test-only policy and trusted observations, no credentials or write authority. Not yet wired as autonomous control-plane adapter; actual ledger events were written by Direction after independent provider and byte checks.

## Scope / blockers
PASS_LIVE_SEQUENTIAL_LEDGER_LAB, not universal certification. 4/9 hosted profiles unchanged, only Felucca request route. Drive transfer uses authorized ChatGPT connectors, not direct Actions OAuth. Original PCM24 engine and HOST_WASM kit not located by searches of designated Drive; no private links or credentials exported. No new grants, no merge, no deletions. Existing public artifacts retain 7-day provider expiry. Need reconcile actual cancelled/failed and ambiguous launches, production admission and independent consumer ACK, verified backup, direct scoped transfer or approved operator transport, remaining five profiles. Preserve test branch and evidence, no production activation.

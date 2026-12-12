# Felucca LIVE — research handoff to ANALIZER

Status: source evidence, not implementation or physical certification. SCREEN 031 physical observation: USB MIDI notes received, LCD black, Big Screen requests unanswered. Exact LCD replication remains unproven.

Sources pinned to tags:
- https://github.com/hugelton/Felucca/blob/v1.8.4/firmware/src/editor.c (blob 5584a0cd181f7cc49c4f0f40187bfc9c3b19d292)
- https://github.com/hugelton/Felucca/blob/v1.8.4/web/EDITOR_PROTOCOL.md (blob 476144ac10b8ab0a71b313806f710a9ff0fca987)
- https://github.com/illuminus5/skiff/blob/v2.7/firmware/src/cast.c (blob 02efffd4b7fef77f7d124dc49bcb94282684311c)
- https://github.com/illuminus5/skiff/blob/v2.7/web/emu/cast_follow.c

FL framing F0 7D 46 4C cmd args F7; all payload bytes seven-bit. v14 = lo + 128*hi - 8192. INFO advertises counts and tagged capabilities; no CAST tag documented in Felucca 1.8.4. cast.c lookup returned 404; absence alone is not exhaustive proof. Skiff CAST requires firmware-side events and exact replay may require restart; excluded from SCREEN live prototype.

Allowed requests (hex command): INFO 01 empty, DUMP 04 empty, TRACK 1B empty, WATCH 16 argument 03 or 00, PING 19 empty. No arbitrary outbound command, no write, no restart. WATCH is a transient subscription, expires after 3 seconds; PING about once per second. Pushes CHANGED 17, RELOAD 18, STEP_CHANGED 1A, TRACK_CHANGED 20 may arrive while awaiting replies. Track changed only covers level/pan/mute of nonselected tracks. RELOAD requires fresh snapshot. Serialize requests, bounded timeout, reject malformed lengths and stale state, stop on disconnect. INFO counts must drive DUMP length. Do not confuse FL with FS Big Screen. No claims of physical page/cursor/LED telemetry.

Acceptance: isolated decoder fixtures including malformed and truncated messages; no changes to stable mirror path; physical validation by Jose; LIVE label distinct from real LCD. ANALIZER owns compatibility conclusions. This document is a handoff candidate, not confirmation of delivery to another agent. Multilingual 032 remains separate; no build bump or merge for this research.

# USB-STORAGE-COORD-001 / F04-R2 — durable-prefix journal candidate
2026-12-17. Parent 56d0bdf472b322d49830c7fe883f79973456793f. Separate research line, no changes to native candidate.
## Executed locally
Python 3.13.5, Linux temporary directories. python test_journal.py -v: 15/15 PASS (6.155 s); python -O test_journal.py -q: 15/15 PASS (5.266 s). Same cases repeated. Four real child process exits (os._exit(73)) after log fsync, temporary marker fsync, atomic marker replacement, directory fsync. First two recover previous committed state; last two recover new complete write on the observed running filesystem. Prior committed sector preserved in all four. Seven injected prefix lengths 0,1,15,16,511,1071,1072 before marker publication are discarded, including full uncommitted record. No actual machine power outage. Test files are disposable and cleaned by TemporaryDirectory.
Independent marker contains base SHA256, committed length, sequence and prefix SHA256 plus own checksum. Log appended and fsynced before temporary marker fsync, replace and directory fsync. Invalid committed data/header/marker, missing marker, truncation and rollback of log alone rejected; wrong base rejected; bounded journal 1 MiB, medium <=16 MiB, sectors 512 bytes, up to 16 sectors/write. No source image writes (immutable base in memory). No FAT mutation, MSC transport or native emulator write enabled.
## Reproduction
From repository root:
```sh
python usb-storage-research/f04-r2/test_journal.py -v
python -O usb-storage-research/f04-r2/test_journal.py -q
```
SHA256:
- journal.py 0e824f8f9600a1ab1765b72cc830825f9a0f23b0416ed2182107d6cea9624879
- test_journal.py e062185034b14184d2beb5069ed3d8e7bd5214077550481c87d39132c4a481c1
## Limits and next gate
Trusted private directory, single writer, caller must close/invalidate prior instance before reopening; no locks or concurrent writer safety; no hostile symlink/path protection; not an authenticated log. Rollback of both marker and matching journal is not detectable without an independent external trusted pin. New-directory creation does not fsync its parent; no crash-safe provisioning claim. Process exit is not storage/power-failure durability; filesystem/device guarantees and lost flushes not tested. No compaction, not production-ready. Compared with R1, full record without committed marker is discarded. Next F04-R3: independent FAT32 fixture with mirrored FAT and directory update ordering, transactional metadata groups and reopen checks; then BOT WRITE10 only on disposable image. No original firmware or physical operations, merge, changes to central contract or deployed service.

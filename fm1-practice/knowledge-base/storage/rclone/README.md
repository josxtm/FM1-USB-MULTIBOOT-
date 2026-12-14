# FM1 Storage — Rclone transport v0.1 (candidate)

Primary: Google Drive, `FM1_FILES/FIRMWARE LAB/01-ORIGINALS`. Backup: Dropbox, same logical path. Reuse this transport from FWI, EMULATOR LAB and other authorised consumers; it is not an acquisition service or emulator.

## Install on an authorised persistent machine
Use the official package instructions at https://rclone.org/install/ and Python 3.10+. Run `rclone version`. Never install by executing unreviewed scripts from this repository. Do not copy tokens to chat, PRs, CI logs or repository files.

Configure locally with `rclone config`, remote name `fm1-drive`, backend Google Drive, authenticate as the approved owner. Configure `fm1-dropbox` similarly using the authorised Dropbox account. Use the minimum scope that permits writing and reading the approved existing folder (Drive file-only scope may not see a folder created by another application; verify this and request wider scope only if needed). The code defaults assume each remote is rooted at the account's normal root; a restricted root requires a reviewed configuration change to the path. Do not use shared/public URLs for credentials. Keep rclone config outside the repository and readable only by the worker account. Official setup: https://rclone.org/drive/ , https://rclone.org/dropbox/ , https://rclone.org/remote_setup/ .

Check manually with `rclone lsf "fm1-drive:FM1_FILES/FIRMWARE LAB/01-ORIGINALS" --max-depth 1` and corresponding Dropbox path before any write. Verify intended account and effective permissions in each provider. Do not expose private paths, file IDs, token or full listings publicly.

## Interface
```sh
python3 fm1_storage.py put /absolute/path/to/original.fwsc --name felucca --version 1.8.4 --sha256 EXPECTED_LOWERCASE_64_HEX --filename felucca-1.8.4.fwsc
python3 fm1_storage.py get /absolute/path/to/new-output.fwsc --name felucca --version 1.8.4 --sha256 EXPECTED_LOWERCASE_64_HEX --filename felucca-1.8.4.fwsc
```
Replace the placeholder with independently checked expected SHA-256 from intake. CLI creates the content-addressed key name/version/SHA-256/original filename, snapshots and verifies input, copies with immutable flag and reads bytes back from each provider. Never sync, delete, or overwrite. Drive first, then backup; temporary provider error can use Dropbox, hash conflict fails closed. Reconcile by repeating put with the same verified source, never by overwrite. Exit 0 requires at least one verified copy for put or verified local download for get; VERIFIED_PRIMARY is not dual custody. WRITE_UNVERIFIED means a write may have happened; next attempt begins with readback. Record JSON privately, do not send private artifact names/hashes to public repository unless authorised. No arbitrary network download, public link or credentials management.

## Gates
`python3 -m unittest -v test_fm1_storage.py` from this directory. Tests use synthetic bytes, two local simulated providers, and a real local rclone backend when installed. No cloud auth in CI. F02/F03 acceptance requires a separately approved synthetic cloud probe: SHA-256 match after Drive upload and readback, independently repeat on Dropbox, then simulate outage using an isolated test configuration or transport (do not revoke account access or delete originals). Real firmware acquisition only after review. One authorised writer per key: cross-worker locks, backend duplicate-name handling and atomic distributed ledger are NOT implemented. No credentials, persistent worker, scheduler or production deployment included. Get uses same-filesystem hardlink for safe no-clobber; filesystems without hardlink support fail closed. Do not flash hardware.

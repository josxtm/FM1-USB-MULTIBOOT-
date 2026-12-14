# FELUCCA — FMA1 offline intake
Base: f3529246b0ce3de1d0ecdb4482be0bcb8fd57ef1. Android Lab #10 (48973204112) SUCCESS in minimal APK and full SCREEN debug APK: both panel hashes, lifecycle and offline checks. Exact #37 (48973204025) 37/37. SCREEN 032 remains frozen.
Source contract: ANALIZER 297b96d89bb8fc520a847f972494089b6ad098f0, core Journal.kt and Midi.kt. FMA1 magic 4 bytes, records direction ordinal RX=0 TX=1 GAP=2 MARK=3, signed big-endian nanos 64-bit, unsigned big-endian length 16-bit, max chunk 4096, journal 16 MiB. Read the original MIDI-RAW.bin from the full verified ANALIZER archive; do not treat SYSEX.jsonl or textual summaries as complete capture. This reader does not open ZIPs or verify archive manifests. Caller must verify archive CRC and SHA256SUMS before extracting the original.
The consumer reconstructs only complete FL SysEx across fragments, excludes interleaved realtime bytes, preserves order of completion, invalidates on gaps, TX, MARK, aborts, overflow and unfinished SysEx. TX is an opaque observation and is never replayed. Derived sequence and completion time are not instrument provenance; FMA1 writer clamps timestamps, and no loss marker does not establish zero loss. Other non-FL MIDI does not represent LCD. DUMP remains track-ambiguous; TRACK_DUMP explicitly identifies a track but does not establish freshness or globals. No renderer invoked. No physical state inferred. Seven synthetic regression tests; CI pending. No changes to ANALIZER.
Run: node --test fm1-screen/tools/felucca-fl-fma1.test.mjs
Use inspectFma1(Uint8Array) from felucca-fl-fma1.mjs to obtain an evidence report with raw journal SHA-256. Limit derived records to 10000 and source records to 1000000; reject overflow rather than silently truncating. Physical capture remains required.

## Archive integrity gate (host-only candidate)

Before inspecting FMA1, run the standard-library Python verifier on the original full ANALIZER ZIP, kept private. It reads all members to EOF (ZIP CRC), verifies an exact one-to-one SHA256SUMS manifest, rejects unsafe/duplicate names and unsupported entries, bounds sizes and requires SESSION schema 1 with hasRaw=true and MIDI-RAW magic. It never extracts arbitrary paths. Optional --raw-out creates a new file without overwrite (0600 on POSIX). It does not validate the full FMA1 record structure; the existing Node inspector remains required.

```sh
python fm1-screen/tools/verify_fma1_archive.py /private/session.zip --expected-sha256 TRUSTED_ZIP_SHA256 --raw-out /private/verified-raw.bin
node --input-type=module -e 'import {readFileSync} from "node:fs"; import {inspectFma1} from "./fm1-screen/tools/felucca-fl-fma1.mjs"; console.log(JSON.stringify(inspectFma1(readFileSync(process.argv[1]))))' /private/verified-raw.bin
python -m unittest discover -s fm1-screen/tools -p test_verify_fma1_archive.py -v
```

Replace TRUSTED_ZIP_SHA256 with a separately verified digest; if unavailable, omit that option and externalDigestMatched remains false. An internal manifest is integrity evidence, not authentication. Keep the report and raw data private. Local Python tests: 7/7 PASS with synthetic archives (valid, digest mismatch, missing/duplicate/altered manifest, unsafe/duplicate entry names, reduced/invalid raw, corrupt CRC, size limit). No real ANALIZER archive, Android integration or physical instrument was tested by this gate. No TX, no renderer, no live synchronization, no new permissions. No dependency on additional modules. Existing 032 remains frozen.

## Unified offline intake and CI

Preferred host entry point: `python3 fm1-screen/tools/inspect_fma1_archive.py /private/session.zip --expected-sha256 TRUSTED_ZIP_SHA256`. Optional external digest as above. The verified raw journal passes directly via stdin to the existing Node inspector; no intermediate raw file is needed. A digest or source-format mismatch, invalid journal, timeout or unexpected decoder authority rejects the entire result. The JSON report is sensitive session evidence; keep it private. Do not pipe into a renderer or a live transport.

Six additional synthetic integration tests exercise fragmented FL, GAP and observed TX, rejection before decoding, structurally invalid journals, CLI failure without partial output and decoder digest mismatch. Dedicated read-only CI `.github/workflows/fm1-fma1-offline.yml` runs both Python test suites and existing FL/FMA1 Node regressions. Results pending remote execution; no physical capture or Android production integration implied. SCREEN 032 remains unchanged.

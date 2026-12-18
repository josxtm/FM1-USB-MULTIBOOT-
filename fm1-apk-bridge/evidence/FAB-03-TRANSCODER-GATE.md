# FAB-03 — transcoder acceptance gate
Use the original MIT NetUMP at the existing lock pin. The new check_transcoder.c covers 251 planned valid-input cases (112 channel voice, 10 system, 6 short SysEx, 122 fragmented SysEx, one MIDI 2.0 CC downconversion). No claims about malformed input, Android, transport timing or exact MIDI 2.0 downconversion. Run only on staged, verified upstream files:
```sh
gcc -std=c11 -O2 -Wall -Wextra -I /path/to/verified/NetUMP check_transcoder.c /path/to/verified/NetUMP/UMP_Transcoder.c -o /tmp/fab-transcoder-check
/tmp/fab-transcoder-check
```
Status NOT_EXECUTED for this C check: local git ls-remote still returns DNS failure; GCC available. Independent local Python regression executed 58/58 normal and 58/58 -O, eight source/test git blob hashes and central contract hash match existing pins.
Static audit: upstream expects well-formed complete messages. Validate lengths and status before dereferencing; reject empty or malformed MIDI, UMP word-count mismatches, SysEx payload count >6 and invalid sequencing; cap assembly length before calling decoder (including final F7); separate decoder state per group/session. Never claim lossless MIDI 2.0 to MIDI 1.0 conversion. GetSYSEXChunkFromUMP complete-packet path writes up to 8 bytes including F0/F7 despite header saying at least 7; use >=12 bytes and validate length. No direct forwarding of UMP words into a MIDI 1.0 Android port. Parser/running status, timestamp policy, Android and admission remain separate gates.

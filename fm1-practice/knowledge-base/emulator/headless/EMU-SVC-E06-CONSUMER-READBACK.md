# EMU-SVC-E06 — independent bounded consumer readback

2026-12-14. No new firmware execution in this readback; existing E06 run 49252920237 was launched by the owner operator in the previous cycle. Consumer label SCREEN is a fixture, not an independent module ACK. No change to deployment, admission, firmware or permissions.

## Actual independent local evidence

Artifact 16735061401 materialized in a local sandbox, ZIP outer 5442 B and inner 5892 B, both CRC PASS. Exact request/receipt/LCD external pins from job 151527257156 and provider artifact metadata. The PPM is 240 x 240 RGB, 172815 bytes including header. The offline verifier checks bounded ZIP sizes, exact member names, CRC, duplicate JSON keys, explicit external pins, request scope, manifest links, receipt and PPM structure. It does not execute firmware, contact a network, or extract archive members.

Local Python normal: one positive and eight negative altered external-pin/identity cases PASS (all rejected as expected). Python -O CLI positive PASS. Source SHA256 402999015c16997087f6713081a9224e0eade90b11b576170e454333b0e660e1; git blob 78503860f95c368738e1c83d2b6d98571bb69a63. Published bytes verified against local tested blob. No signed provenance, full dispatcher replay, persistent service or private custody is claimed. Consumer obtains trusted pins independently from the provider run and job logs, never solely from the archive itself.

Run: https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49252920237

```sh
python3 verify_public_lcd.py FM1-E06-PUBLIC-LCD-49252920237.zip \
  --outer debea44ac48919e55675f2b0c19be0792c1050190a16ed64378335c2e80e4a1c \
  --inner 5afa58caff67e378a1d46868906d83ac4004192cc7917e191459076600858f9a \
  --request 01a9a8eb9bb61d3b0b2166e6cb7774cc7f50d8a652808f7e22a487e517e0fe5d \
  --receipt a0ddd724151ca57d0080947c3d8eca6a2c486d1d318e14a50cf743e4637a0cc1 \
  --lcd a870d5390fe74c3fdd9afe2fe83fd97bd6313bc9683093e3ef7f9031fbced5a4 \
  --run 49252920237 --commit ff384da6ec45810bc4fff836d721e39a5bdb4c8f --consumer screen
```

## PCM24 separate candidate clarification

Read original Actions job 151384205620, [run 49209056631](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49209056631), head abfe3136895478573ca34ca46075bd0dea617895, terminal FM1_PCM24_CONTRACT_ACCEPTANCE PASS_CANDIDATE_ONLY: four executions, historical profiles unchanged 9, two new candidate profiles. V15 candidate 7/7 and Felucca candidate 6/6 CAPTURE_VERIFIED; both isolation summaries pass. Two acceptance rounds match historical PCM16, active PCM24 and quiet PCM24. Earlier run 49207226811 failed with AttributeError in dispatch; later run is a separate successful test. Reconstructed executable SHA256 48acffcc085ca2bb32108a188ba9de29f519484d81422a6539d9162222794453 differs from original 2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283. No runtime/profile promotion here: 4/9 original hosted profiles remain, two additional candidate-only profiles verified on isolated test branch.

## Storage

Designated Drive owner verified; exact DJ001/CJ002 searches empty and engines folder directly listed empty. Local sandbox DNS returns errno -3 for Dropbox and GitHub; no attempt to expose bearer URLs or private binaries in public CI. The original ZIPs remain required for their historical identity. GitHub-to-Drive connector handoff failed INVALID_ARGUMENT in previous cycle. No dual custody, no independent consumer ACK or universal service certification.

# FAB-01 — Regression evidence
Tested source commit: 094fad12c6710efdd13789f7adc66b67dca50e31
Python 3.13.5. Local source reconstructed byte-for-byte, checked using git hash-object against GitHub:
- bridge/contract.py aea25d501bb540cc116599c8277266b8434f0850
- bridge/trace_v2.py 778af2d18d879bd76de623122f7225eb2f7743f4
- tests/test_contract.py f1d1555b79cc9b3433b7ce7cc985015a2377a790
- tests/test_trace_v2.py d70ef8e21abae11267e7b2bd069874423569da28

Commands (from fm1-apk-bridge):
```sh
PYTHONPATH=bridge python -m unittest discover -s tests -v
PYTHONPATH=bridge python -O -m unittest discover -s tests -v
```
Both runs: 29 tests, 0 failures, 0 errors, 0 skips, OK. V1 11; V2 18. Each combined stdout/stderr log SHA256 f4b7a95fc2779399a2fd93d92058919e07181c907d8d1c742313e08299b10468. Raw logs retained in local temporary execution environment; not yet archived in GitHub or central storage. No Android, USB, MIDI network or backend execution. Validates structure, not authenticity, authorization, complete MIDI message semantics or physical fidelity.

# FAB-01 — regression of routing planner
Source commit b8824f90d0d4d8b8e0562979b0ef9ce144b43012. Six local files verified byte-for-byte via git hash-object against GitHub:
contract.py aea25d501bb540cc116599c8277266b8434f0850
trace_v2.py 778af2d18d879bd76de623122f7225eb2f7743f4
router.py eed071878bef52c1d2a14960633b4939a2debfda
test_contract.py f1d1555b79cc9b3433b7ce7cc985015a2377a790
test_trace_v2.py d70ef8e21abae11267e7b2bd069874423569da28
test_router.py 76ff8394c84a126a54b322c09bc3e75f7c2b7653

Commands from project root:
PYTHONPATH=bridge python -m unittest discover -s tests -v
PYTHONPATH=bridge python -O -m unittest discover -s tests -v

Both exit codes 0, 43 tests in 0.002s, OK. V1 11, V2 18, router 14. Both raw logs SHA256 c184789d47c519521d422c758d69f70e419f8563b05f303351f0ea20bd5f6bbb. Logs archived separately pending transfer from local environment. Direct git remote DNS unavailable; connector source used and blob hashes verified. No Android, network MIDI, dispatch or hardware execution. Planner does not provide authenticated admission or persistent instrument state.

## FM1 adapter audit
PR #233 open, not merged, head ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee.
lab_contract.py blob 54d9d57b041165db19ce379c94ce163bcba85187
lab_dispatch.py blob 46558938e1c08335b782338f34ef24c8df70d907
Native profile catalog is authority. plan(request) is pure planning and status PLANNED_NOT_EXECUTED; dispatch requires approved trusted single-user lab, verified local inputs, and external consumer admission. No use of E06 belonging to other consumers. verify_receipt validates artifacts; a planner result is not a receipt.
MVP adapter must preserve raw MIDI trace; translate only complete explicit 3-byte note messages, reject other messages and incomplete streams pending parser; map channel nibble to 1..16; Note On velocity zero becomes semantic Note Off with original bytes retained, but native USB byte parity cannot be claimed for such conversion. For strict USB byte parity reject Note On zero in initial adapter. Native USB events must be earlier than duration-40ms; no silent truncation. No splitting active note across independent runs; no live claim. Request capabilities must match profile and actual admission. No arbitrary CC/clock/SysEx. Panel and descriptor probes have additional duration and quota constraints. Adapter initially pure planner only.
# FAB-04 — central contract planning regression

2026-12-15. Bridge source commit 3712e1ae8e30fec18c57bff6f45ba8380ad2259f. Eight Python source/test blobs checked against GitHub by git hash-object. Central PR #233 commit ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee; lab_contract.py reconstructed from connector and verified blob 54d9d57b041165db19ce379c94ce163bcba85187; SHA256 c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15.

## Executed locally
- PYTHONPATH=bridge python -m unittest discover -s tests -v: 58/58, exit 0.
- PYTHONPATH=bridge python -O -m unittest discover -s tests -v: 58/58, exit 0.
- PYTHONPATH=bridge python checks/central_check.py /path/to/pinned/lab_contract.py: 5 native plans accepted, 4 expected WASM rejections, exit 0.
- PYTHONPATH=bridge python -O checks/central_check.py /path/to/pinned/lab_contract.py: identical results, exit 0.

One representative copy per pair of byte-identical logs, transcribed from local output: unit58.log SHA256 98b59f3643d9a1e9ace739ca140ad78a5a21e22e88120006d46cce6e730796b3; central-plans.json SHA256 1f28b54f9ed4faa2cbbfd90aed45a4e5bbd515d3d663cffd3ecaa40e486bbd7c. Original logs remain in local execution environment. 

## Limits
Synthetic trace, planning only. All central requested capabilities NOT_EXECUTED. No firmware, engine, audio, LCD, Android, USB or network runtime tested. No external consumer admission obtained. No modification of main or central emulator. Git direct DNS still unavailable; source fetched via GitHub connector. Exact pinned contract file must be supplied to reproduce check; no copy of central source committed. Next gate: authorized native runner and admission, then actual capture; NetUMP host integration and Android remain pending.

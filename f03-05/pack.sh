#!/bin/bash
set -euo pipefail
z=FM1-DOCK-F03.05-FX-DSP-R1.zip
test ! -e "$z"
find evidence -type f -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum *.md *.py *.sh summary.json >> SHA256SUMS
zip -q -r "$z" evidence *.md *.py *.sh summary.json SHA256SUMS
sha256sum "$z" > "$z.sha256"

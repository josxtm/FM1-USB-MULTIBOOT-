#!/bin/bash
set -euo pipefail
test "$(git -C "$DOCK" rev-parse HEAD)" = 859f94a8efa8e7261e910ccb53dc173446d187ea
git -C "$DOCK" diff --exit-code HEAD -- tests modules tools firmware docs/modules
archive=$(dirname "$FW")/fm1-emu-0.6.0-linux-x86_64.tar.gz
echo "68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0  $archive" | sha256sum -c
echo "650d176c541985b2bdddd1247aeac0c2aaa3634784622926e84bfe5df826a615  $FW" | sha256sum -c
tar -xOf "$archive" --wildcards '*/fm1-live' | cmp - "$FM1_LIVE"
sha256sum "$archive" "$FW" "$FM1_LIVE"
uname -sm
gcc --version
python3 -c 'import numpy,PIL,sys; print(sys.version,numpy.__version__,PIL.__version__)'
cd "$DOCK"
git rev-parse HEAD
sha256sum tests/{fx_host.c,fx_dsp_test.py,emu_test.py} tools/{tryit,dock,hbmod}.py firmware/dock/hb_module.h modules/{fxtrio,fxchorus,fxflanger,fxdelay,fxphaser,fxtremolo,fxdrive,fxcrush,freeverb}/*.c modules/lib/fx_sweep.h docs/modules/modules.json

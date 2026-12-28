#!/bin/bash
set -euo pipefail
test ! -e evidence || { echo 'Use a fresh directory with scripts only'; exit 2; }
export DOCK="$PWD/source"
export FW="$PWD/fm1-dock-1.2.0-empty.fwsc"
export FM1_LIVE="$PWD/fm1-emu-0.6.0-linux-x86_64/fm1-live"
git clone --depth 1 -b v1.2.0 https://github.com/joakimeriksson/fm1-dock.git source
gh release download v1.2.0 -R joakimeriksson/fm1-dock -p "$(basename "$FW")"
gh release download v0.6.0 -R joakimeriksson/fm1-emu -p 'fm1-emu-0.6.0-linux-x86_64.tar.gz'
echo '68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0  fm1-emu-0.6.0-linux-x86_64.tar.gz' | sha256sum -c
tar xzf fm1-emu-0.6.0-linux-x86_64.tar.gz
mkdir evidence
bash inputs.sh | tee evidence/inputs.log
python3 -u native.py 2>&1 | tee evidence/native.log
python3 -u emu.py 2>&1 | tee evidence/emu.log
python3 audit.py
python3 fichas.py
python3 -c 'import json,sys;sys.exit(any(r["native"]!="PASS" or r["emu"]!="PASS" for r in json.load(open("summary.json"))))'

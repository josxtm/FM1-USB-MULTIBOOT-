#!/bin/bash
# Desde la raíz descomprimida, en un Linux con namespaces de usuario.
set -euo pipefail
mkdir -p logs
for id in 003 004 007 008; do
 (cd history/TDL-$id && sha256sum -c SHA256SUMS)
done
box=(bwrap --unshare-all --die-with-parent --new-session --cap-drop ALL
 --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64
 --dev /dev --proc /proc --tmpfs /tmp --clearenv --setenv PATH /usr/bin)
for id in 003 004 007 008; do
 "${box[@]}" --ro-bind "$PWD/history/TDL-$id" /suite --chdir /suite \
 /usr/bin/python3 -B -m unittest -v >logs/TDL-$id.txt 2>&1
 tail -4 logs/TDL-$id.txt
done
if [[ ${1:-} == history ]]; then exit 0; fi
"${box[@]}" --ro-bind "$PWD/history" /lab/history --ro-bind "$PWD/code" /lab/code \
 --ro-bind "$PWD/ref/brickfm/fm1proto.py" /lab/ref/brickfm/fm1proto.py \
 --ro-bind "$PWD/corpus" /lab/corpus --chdir /lab \
 /usr/bin/python3 -B -m unittest discover -s code -v >logs/TDL-009.txt 2>&1
tail -4 logs/TDL-009.txt
python3 -B - <<'PY'
import re,pathlib
counts=[]
for id in ['003','004','007','008','009']:
 s=pathlib.Path('logs/TDL-'+id+'.txt').read_text()
 if not s.rstrip().endswith('\nOK'): raise RuntimeError(id)
 counts.append(int(re.search(r'^Ran (\d+) tests',s,re.M)[1]))
if counts[:4]!=[10,15,31,36] or not counts[4]: raise RuntimeError(counts)
print('TDL-003/004/007/008/009',counts,'PASS',sum(counts))
PY

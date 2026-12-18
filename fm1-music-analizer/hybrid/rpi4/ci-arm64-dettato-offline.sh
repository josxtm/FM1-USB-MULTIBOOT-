#!/bin/sh
set -eu
[ "$(uname -m)" = aarch64 ] || exit 1
snapshot() {
 python - "$1" >> /results/memory-stages.jsonl <<'PY'
import json,sys,time
from pathlib import Path
root=Path('/sys/fs/cgroup')
def read(name):
 try:return (root/name).read_text().strip()
 except OSError:return None
def pairs(name):
 value=read(name)
 if value is None:return None
 try:return {k:int(v) for k,v in (line.split() for line in value.splitlines())}
 except (ValueError,TypeError):return None
print(json.dumps({'stage':sys.argv[1],'monotonic':time.monotonic(),'memory.current':read('memory.current'),'memory.peak':read('memory.peak'),'memory.max':read('memory.max'),'memory.swap.current':read('memory.swap.current'),'memory.events':pairs('memory.events'),'memory.stat':pairs('memory.stat'),'memory.pressure':read('memory.pressure')}))
PY
}
snapshot inicio_contenedor
python - <<'PY'
import socket
s=socket.socket();s.settimeout(3)
try:s.connect(('1.1.1.1',443))
except OSError:print('PASS: conexión exterior bloqueada')
else:raise SystemExit('FAIL: hay conexión exterior')
finally:s.close()
PY
(cd /wheels-bp && sha256sum --strict -c SHA256SUMS)
(cd /wheels-det && sha256sum --strict -c SHA256SUMS)
BP=/tmp/bp/bin/python
DET=/tmp/det/bin/python
if sh /source/fm1-music-analizer/hybrid/rpi4/install-onnx-offline.sh /wheels-bp /tmp/bp --accept-partial-onnx; then
 echo 'Instalación ONNX completa sin incompatibilidades.'
else
 status=$?
 [ "$status" -eq 2 ] || exit "$status"
 echo 'Instalación ONNX: estado parcial conocido, no PASS oficial.'
fi
snapshot instalacion_bp
if "$BP" -m pip check > /results/bp-pip-check.txt 2>&1; then
 cat /results/bp-pip-check.txt
else
 cat /results/bp-pip-check.txt
 [ "$(wc -l < /results/bp-pip-check.txt)" -eq 1 ] && grep -Fx 'basic-pitch 0.4.0 requires tensorflow, which is not installed.' /results/bp-pip-check.txt || exit 1
 echo 'pip check FAIL conocido: ruta ONNX parcial.'
fi
sh /source/fm1-music-analizer/hybrid/rpi4/install-dettato-offline.sh /wheels-det /tmp/det
snapshot instalacion_dettato
"$DET" -m pip check | tee /results/dettato-pip-check.txt
"$DET" -c 'import torch,dettato,numpy,soundfile,soxr;print(torch.__version__)' > /results/dettato-import.txt
sha256sum /models/manifest.json > /results/model-manifest-sha.txt
"$DET" - <<'PY'
import math,struct,wave
sr=22050
with wave.open('/tmp/dettato-synthetic.wav','wb') as w:
 w.setparams((1,2,sr,0,'NONE','not compressed'))
 w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*220*i/sr)) if sr//4<i<sr*5//4 else 0) for i in range(sr*2)))
PY
/usr/bin/time -v -o /results/dettato-time.txt "$DET" /source/fm1-music-analizer/hybrid/pipeline.py /tmp/dettato-synthetic.wav --engine dettato --model /models/manifest.json --sha256 0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52 --out /tmp/dettato-out.zip > /results/dettato-log.txt 2>&1
snapshot tras_inferencia_dettato_directa
"$DET" - <<'PY'
import json,zipfile
with zipfile.ZipFile('/tmp/dettato-out.zip') as z:
 if z.testzip() is not None:raise ValueError('ZIP inválido')
 open('/results/dettato-report.json','wb').write(z.read('report.json'))
PY
BP_MODEL=$("$BP" -c 'from pathlib import Path; import basic_pitch; print(Path(basic_pitch.__file__).parent / "saved_models/icassp_2022/nmp.onnx")' 2>/dev/null)
"$BP" /source/fm1-music-analizer/hybrid/rpi4/ci_arm64_two_engines.py "$BP" "$BP_MODEL" "$DET" /models/manifest.json /results/two-engines.json
snapshot tras_trabajos_secuenciales

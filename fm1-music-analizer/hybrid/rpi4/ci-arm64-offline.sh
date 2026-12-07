#!/bin/sh
# Se ejecuta dentro de un contenedor ARM64 con red deshabilitada y wheelhouse de solo lectura.
set -eu
[ "$(uname -m)" = aarch64 ] || { echo 'No es ARM64'; exit 1; }
python - <<'PY'
import socket
s=socket.socket();s.settimeout(3)
try:
    s.connect(('1.1.1.1',443))
except OSError as e:
    print('PASS: conexión exterior bloqueada:', type(e).__name__)
else:
    raise SystemExit('FAIL: conexión exterior posible')
finally:
    s.close()
PY
(cd /wheels && sha256sum --strict --check SHA256SUMS)
python -m venv /tmp/fm1-clean-venv
P=/tmp/fm1-clean-venv/bin/python
"$P" -m pip install --no-index --no-deps --find-links=/wheels -r /source/fm1-music-analizer/hybrid/requirements-onnx-lock.txt -r /source/fm1-music-analizer/hybrid/requirements-qa-lock.txt 'basic-pitch==0.4.0' 'setuptools==80.10.2'
"$P" -m pip freeze > /results/packages.txt
if "$P" -m pip check > /results/pip-check.txt 2>&1; then
 echo 'pip check: PASS'
else
 cat /results/pip-check.txt
 # Es una ruta parcial explícita, no se acepta que otros errores queden ocultos.
 [ "$(wc -l < /results/pip-check.txt)" -eq 1 ] && grep -Fx 'basic-pitch 0.4.0 requires tensorflow, which is not installed.' /results/pip-check.txt || exit 1
 echo 'pip check: FAIL conocido; TensorFlow ausente, instalación ONNX parcial.'
fi
"$P" -c 'import numpy,scipy,soundfile,soxr,mido,pretty_midi,jsonschema,onnxruntime,basic_pitch; print("PASS: imports nativos")'
PYTHONDONTWRITEBYTECODE=1 "$P" -m unittest discover -s /source/fm1-music-analizer/hybrid/tests -q > /results/tests.txt 2>&1
MODEL=$("$P" -c 'from pathlib import Path; import basic_pitch; print(Path(basic_pitch.__file__).parent / "saved_models/icassp_2022/nmp.onnx")' 2>/dev/null)
"$P" /source/fm1-music-analizer/hybrid/qa_e2e_synthetic.py --model "$MODEL" --sha256 2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec --out-dir /tmp/fm1-synthetic > /results/e2e.json
"$P" - <<'PY'
import json,zipfile
from pathlib import Path
data={}
for path in sorted(Path('/tmp/fm1-synthetic').glob('*.zip')):
    with zipfile.ZipFile(path) as z:
        data[path.stem]={'events':json.loads(z.read('events.json')),'quarantine':json.loads(z.read('rejected-events.json'))}
Path('/results/synthetic-events.json').write_text(json.dumps(data,sort_keys=True,allow_nan=False))
PY
"$P" /source/fm1-music-analizer/hybrid/rpi4/ci_arm64_backend.py "$MODEL" 2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec "$P" > /results/backend-e2e.json

#!/bin/sh
# Instalación parcial ONNX en entorno nuevo. No descarga paquetes ni modelos.
set -eu
[ "$(id -u)" -ne 0 ] || { echo 'No ejecutar como root.' >&2; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo 'BLOCKED: se requiere ARM64.' >&2; exit 1; }
[ "$#" -eq 3 ] && [ "$3" = '--accept-partial-onnx' ] || { echo 'Uso: install-onnx-offline.sh WHEELHOUSE VENV_NUEVO --accept-partial-onnx' >&2; exit 2; }
WHEELS=$(CDPATH= cd -- "$1" && pwd)
DEST=$2
[ ! -e "$DEST" ] && [ ! -L "$DEST" ] || { echo 'El destino ya existe; no se sobrescribe.' >&2; exit 1; }
HERE=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 "$HERE/rpi4/verify_wheelhouse.py" "$WHEELS"
python3 -m venv "$DEST"
# Un fallo deja el entorno aislado para inspección; no cambia paquetes de sistema.
"$DEST/bin/python" -m pip install --no-index --find-links "$WHEELS" --no-deps -r "$HERE/requirements-onnx-lock.txt" -r "$HERE/requirements-qa-lock.txt" 'basic-pitch==0.4.0' 'setuptools==80.10.2'
"$DEST/bin/python" -c 'import numpy, scipy, soundfile, mido, pretty_midi, mir_eval, jsonschema, onnxruntime, basic_pitch; print("Importaciones ONNX: PASS")'
echo 'Comprobación de dependencias declaradas; TensorFlow puede faltar:'
CHECK=$(mktemp)
trap 'rm -f -- "$CHECK"' EXIT HUP INT TERM
if "$DEST/bin/python" -m pip check > "$CHECK" 2>&1; then
 cat "$CHECK"
 echo 'pip check: PASS'
else
 cat "$CHECK" >&2
 echo 'pip check: FAIL. Entorno ONNX parcial, NO es una instalación completa de Basic Pitch.' >&2
 if [ "$(wc -l < "$CHECK")" -eq 1 ] && grep -Fxq 'basic-pitch 0.4.0 requires tensorflow, which is not installed.' "$CHECK"; then
  echo 'Estado PARCIAL (código 2): solo se ha detectado la dependencia TensorFlow ausente.' >&2
  echo "Para evaluación local, verifique el modelo y configure FM1_PYTHON=$DEST/bin/python; consulte RPI4-ARM64-DEPLOYMENT.md. No se ha certificado en Raspberry Pi." >&2
  exit 2
 fi
 echo 'Se han detectado otras incompatibilidades; no use el entorno hasta resolverlas.' >&2
 exit 1
fi
echo 'Pendiente: verificar modelo autorizado, inferencia real y compatibilidad en Raspberry Pi.'

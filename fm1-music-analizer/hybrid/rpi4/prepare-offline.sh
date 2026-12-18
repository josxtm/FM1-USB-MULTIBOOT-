#!/bin/sh
# Preparación ONLINE de una ruta ONNX parcial en la misma arquitectura/ABI objetivo.
set -eu
[ "$(id -u)" -ne 0 ] || { echo 'No ejecutar como root.' >&2; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo 'BLOCKED: preparar en ARM64; no reutilice ruedas x86-64.' >&2; exit 1; }
[ "$#" -eq 1 ] || { echo 'Uso: prepare-offline.sh DIRECTORIO_NUEVO' >&2; exit 2; }
[ ! -e "$1" ] && [ ! -L "$1" ] || { echo 'El destino existe; no se sobrescribe.' >&2; exit 1; }
DEST=$1
HERE=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
mkdir -m 700 "$DEST"
# El usuario debe proporcionar pip/wheel de construcción y revisar procedencia y licencias.
python3 -m pip wheel --no-deps --wheel-dir "$DEST" -r "$HERE/requirements-onnx-lock.txt" -r "$HERE/requirements-qa-lock.txt" 'basic-pitch==0.4.0' 'setuptools==80.10.2'
(cd "$DEST" && sha256sum ./*.whl | LC_ALL=C sort > SHA256SUMS)
python3 --version > "$DEST/PREPARATION.txt"
uname -m >> "$DEST/PREPARATION.txt"
printf '%s\n' 'ONNX parcial: Basic Pitch declara TensorFlow; sin validación física.' >> "$DEST/PREPARATION.txt"
echo 'Preparación completada. Compruebe licencias y SHA256SUMS por canal independiente antes de trasladar.'

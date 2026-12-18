#!/bin/sh
# Preparación ONLINE en ARM64; no modifica la instalación de usuario.
set -eu
[ "$(id -u)" -ne 0 ] || { echo 'No ejecutar como root.' >&2; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo 'Se requiere ARM64.' >&2; exit 1; }
[ "$#" -eq 1 ] || { echo 'Uso: prepare-dettato-offline.sh DIRECTORIO_NUEVO' >&2; exit 2; }
[ ! -e "$1" ] && [ ! -L "$1" ] || { echo 'Destino ya existe.' >&2; exit 1; }
DEST=$1; HERE=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
mkdir -m 700 "$DEST"
python3 -m pip wheel --no-deps --wheel-dir "$DEST" -r "$HERE/requirements-dettato-lock.txt" -r "$HERE/requirements-qa-lock.txt"
python3 -m pip download --no-deps --dest "$DEST" 'sympy==1.14.0' 'decorator==5.3.2'
python3 -m pip download --no-deps --dest "$DEST" 'torch==2.7.1' --index-url https://download.pytorch.org/whl/cpu
(cd "$DEST" && sha256sum ./*.whl | LC_ALL=C sort > SHA256SUMS)
python3 "$HERE/rpi4/verify_wheelhouse.py" "$DEST"
printf '%s\n' 'Obtenga por separado pesos fijados y autorizados con fetch_dettato.py; revise licencias, ABI y hashes antes de transferir.'

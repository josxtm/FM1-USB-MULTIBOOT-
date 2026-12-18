#!/bin/sh
# Instalación OFFLINE en venv nuevo; las ruedas y los modelos se preparan antes.
set -eu
[ "$(id -u)" -ne 0 ] || { echo 'No ejecutar como root.' >&2; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo 'Se requiere ARM64.' >&2; exit 1; }
[ "$#" -eq 2 ] || { echo 'Uso: install-dettato-offline.sh WHEELHOUSE VENV_NUEVO' >&2; exit 2; }
WHEELS=$(CDPATH= cd -- "$1" && pwd); DEST=$2
[ ! -e "$DEST" ] && [ ! -L "$DEST" ] || { echo 'Destino ya existe.' >&2; exit 1; }
HERE=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
python3 "$HERE/rpi4/verify_wheelhouse.py" "$WHEELS"
python3 -m venv "$DEST"
"$DEST/bin/python" -m pip install --no-index --no-deps --find-links "$WHEELS" -r "$HERE/requirements-dettato-lock.txt" -r "$HERE/requirements-qa-lock.txt" 'torch==2.7.1'
"$DEST/bin/python" -m pip install --no-index --no-deps --find-links "$WHEELS" 'sympy==1.14.0' 'decorator==5.3.2'
"$DEST/bin/python" -m pip check
"$DEST/bin/python" -c 'import torch,dettato,numpy,scipy,soundfile,soxr,mido,pretty_midi,jsonschema;print("Importaciones Dettato: PASS")'
echo 'Verifique los modelos autorizados por separado y ejecute diagnóstico; no se ha certificado Pi física.'

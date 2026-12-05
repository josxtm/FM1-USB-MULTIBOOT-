#!/bin/sh
set -eu
[ "$#" -eq 1 ] || { echo 'Uso: update.sh DIRECTORIO_EXTRAIDO' >&2; exit 2; }
exec "${FM1_PYTHON:-python3}" "$(dirname "$0")/release_manager.py" update "$1"

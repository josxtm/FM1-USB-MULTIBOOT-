#!/bin/sh
set -eu
[ "$#" -eq 1 ] || { echo 'Uso: rollback.sh hybrid-backup-IDENTIFICADOR' >&2; exit 2; }
exec "${FM1_PYTHON:-python3}" "$(dirname "$0")/release_manager.py" rollback "$1"

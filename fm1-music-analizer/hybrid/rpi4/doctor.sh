#!/bin/sh
set -eu
exec "${FM1_PYTHON:-python3}" "$(dirname "$0")/doctor.py" "$@"

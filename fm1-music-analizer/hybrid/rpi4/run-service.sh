#!/bin/sh
set -eu
PYTHON=${FM1_PYTHON:-python3}
exec "$PYTHON" "$HOME/.local/share/fm1-analizer/hybrid/rpi4/server.py" --config "$HOME/.config/fm1-analizer/config.json"

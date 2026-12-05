#!/bin/sh
set -eu
[ "$(id -u)" -ne 0 ] || { echo 'No ejecutar como root.' >&2; exit 1; }
[ "$(uname -m)" = aarch64 ] || { echo 'BLOCKED: requiere Raspberry Pi OS ARM64; no se modificó el sistema.' >&2; exit 1; }
MEM_KIB=$(awk '/^MemTotal:/ {print $2}' /proc/meminfo)
[ -n "$MEM_KIB" ] && [ "$MEM_KIB" -ge 3000000 ] || { echo 'Memoria total inferior al umbral orientativo de 3.000.000 KiB.' >&2; exit 1; }
PYTHON=${FM1_PYTHON:-python3}
PYTHON=$(command -v "$PYTHON") || { echo 'No se encuentra el intérprete seleccionado.' >&2; exit 1; }
[ "$(df -Pk "$HOME" | awk 'NR==2 {print $4}')" -ge 1048576 ] || { echo 'Se requiere 1 GiB libre como mínimo.' >&2; exit 1; }
"$PYTHON" -c 'import numpy,scipy,soundfile,mido,pretty_midi,mir_eval,jsonschema,onnxruntime,basic_pitch' || { echo 'BLOCKED: prepare un entorno ARM64 con dependencias y pesos autorizados antes de instalar.' >&2; exit 1; }
SRC=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BASE="$HOME/.local/share/fm1-analizer"
DEST="$BASE/hybrid"
CFG="$HOME/.config/fm1-analizer"
UNIT="$HOME/.config/systemd/user/fm1-analizer.service"
[ ! -e "$DEST" ] && [ ! -L "$DEST" ] && [ ! -e "$CFG" ] && [ ! -L "$CFG" ] && [ ! -e "$UNIT" ] && [ ! -L "$UNIT" ] || { echo 'Ya existe una instalación/configuración/unidad; no se sobrescribe.' >&2; exit 1; }
umask 077
mkdir -p "$BASE" "$HOME/.config/systemd/user"
STAGE=$(mktemp -d "$BASE/.setup.XXXXXXXX")
installed_dest=0; installed_cfg=0; installed_unit=0; success=0
cleanup() {
 if [ "$success" -ne 1 ]; then
  [ "$installed_unit" -eq 0 ] || rm -f -- "$UNIT"
  [ "$installed_cfg" -eq 0 ] || rm -rf -- "$CFG"
  [ "$installed_dest" -eq 0 ] || rm -rf -- "$DEST"
 fi
 rm -rf -- "$STAGE"
}
trap cleanup EXIT HUP INT TERM
cp -a "$SRC" "$STAGE/hybrid"
mkdir "$STAGE/config"
"$PYTHON" - "$STAGE/config" "$CFG" "$BASE" "$PYTHON" <<'PY'
import json,secrets,sys
from pathlib import Path
staged,cfg,base,python=map(Path,sys.argv[1:]);(staged/'token').write_text(secrets.token_urlsafe(36)+'\n')
data={'bind':'127.0.0.1','port':8765,'token_file':str(cfg/'token'),'data_dir':str(base/'jobs'),'analysis_address_space_bytes':2684354560,'min_available_bytes':536870912,'min_disk_bytes':1073741824,'max_upload_bytes':104857600,'max_temp_c':80,'engines':{}}
(staged/'config.json').write_text(json.dumps(data,indent=2)+'\n');(staged/'environment').write_text('FM1_PYTHON='+str(python)+'\n')
PY
cp "$STAGE/hybrid/rpi4/fm1-analizer.service" "$STAGE/fm1-analizer.service"
mkdir -p "$BASE/jobs"
mv "$STAGE/hybrid" "$DEST"; installed_dest=1
mv "$STAGE/config" "$CFG"; installed_cfg=1
mv "$STAGE/fm1-analizer.service" "$UNIT"; installed_unit=1
success=1
echo 'Archivos instalados. Configure motor, ruta Python/modelo y SHA en config.json; consulte el manual. Servicio no activado automáticamente.'

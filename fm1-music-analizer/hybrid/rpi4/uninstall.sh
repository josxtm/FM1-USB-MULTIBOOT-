#!/bin/sh
set -eu
[ "$(id -u)" -ne 0 ] || { echo 'No ejecutar como root.' >&2; exit 1; }
if command -v systemctl >/dev/null; then systemctl --user stop fm1-analizer.service 2>/dev/null || true; fi
printf 'Escriba ELIMINAR para retirar el programa (se conservan configuración y trabajos): '
read -r answer
[ "$answer" = ELIMINAR ] || { echo 'Cancelado.'; exit 1; }
rm -rf -- "$HOME/.local/share/fm1-analizer/hybrid"
rm -f -- "$HOME/.config/systemd/user/fm1-analizer.service"
echo 'Programa retirado. Configuración y trabajos permanecen en el directorio del usuario.'

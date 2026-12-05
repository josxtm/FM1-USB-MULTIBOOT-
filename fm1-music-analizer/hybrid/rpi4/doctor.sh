#!/bin/sh
set -u
printf 'Arquitectura: '; uname -m
printf 'Python: '; python3 --version
printf 'Memoria: '; awk '/MemAvailable/ {print $2 " KiB disponibles"}' /proc/meminfo
printf 'Espacio: '; df -h "$HOME" | awk 'NR==2 {print $4 " disponibles"}'
if [ -r /sys/class/thermal/thermal_zone0/temp ]; then printf 'Temperatura miligrados C: '; cat /sys/class/thermal/thermal_zone0/temp; else echo 'Temperatura: desconocida'; fi
if command -v vcgencmd >/dev/null 2>&1; then vcgencmd get_throttled || true; else echo 'Throttling: desconocido'; fi
if command -v systemctl >/dev/null 2>&1; then systemctl --user is-active fm1-analizer.service 2>/dev/null || true; fi
printf 'Configuración: %s\n' "$HOME/.config/fm1-analizer/config.json"

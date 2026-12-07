#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Requiere JDK 21, Linux y archivos congelados listados en el informe.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
root=$(cd "${1:?Indicar directorio con an/, sc/ y lib/}" && pwd)
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
cp=$(printf '%s:' "$root"/lib/*.jar)
for mod in an sc; do
    case "$mod" in
      an) k=fm1-analizer; driver=analyzer ;;
      sc) k=fm1-screen; driver=screen ;;
    esac
    mapfile -d '' -t files < <(find "$root/$mod/$k/core/src/main/kotlin" -name '*.kt' -print0 | sort -z)
    java -cp "$cp" org.jetbrains.kotlin.cli.jvm.K2JVMCompiler -no-stdlib -no-reflect \
      -jvm-target 17 -classpath "$cp" -d "$out/$mod" "${files[@]}" "$src/S01-vector.kt" "$src/S01-$driver.kt"
    echo "=== $mod ==="
    java -cp "$cp$out/$mod" "S01_${driver}Kt"
done

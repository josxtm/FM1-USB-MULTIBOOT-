# Compilaciones y validación de FM1 MULTIBOOT OS

## Alcance de los workflows existentes

| Workflow | Función y salidas |
|---|---|
| [FM-1 RAM diagnostics](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f353134fa83c0dbd873fd323d79e015e54a7a336/.github/workflows/diagnostics.yml) | Simulación de almacenamiento, compilación pi32v2, ELF, APP1 experimental, mapa, informes y SHA-256; consistencia con asset Android. |
| [Embedded multiboot core](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f353134fa83c0dbd873fd323d79e015e54a7a336/.github/workflows/embedded-multiboot-core.yml) | C99, sanitizers, FAT32/FM1CAT, render, recuperación y Flash virtual, objetos y ELF, comprobación MB_LAUNCH_BLOCKED. |
| [Android RAM Loader](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f353134fa83c0dbd873fd323d79e015e54a7a336/.github/workflows/android-ram-loader.yml) | APK comp15, pruebas JVM, lint, firma debug y SHA-256; sin carga física. |
| [Cover Flow simulator](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f353134fa83c0dbd873fd323d79e015e54a7a336/.github/workflows/coverflow-simulator.yml) | Pruebas UI Node.js 22; regresión histórica, no firmware. |

Los filtros de ruta no disparan todos los workflows en cada PR. No presentar ausencia de ejecución como PASS ni forzar una compilación adicional para documentación.

## Comandos existentes (software, en copia autorizada)

~~~sh
make test
make core-test
make firmware-tools-test
make flash-backup-audit-test
make boot-recovery-test
make virtual-installer-test
python3 -m unittest discover -s tests -p '*test.py'
~~~

La compilación de diagnóstico usa Linux x86-64 y toolchain pi32v2 fijada mediante scripts/get-toolchain.sh; el [README](../README.md) conserva los comandos originales. El [README Android](../android/README.md) conserva requisitos JDK17/SDK35, y el [simulador](../simulator/README.md) su procedimiento. Estos comandos no se han ejecutado nuevamente en esta normalización; CI existente conserva su resultado por revisión. No ejecutar herramientas sobre dispositivos físicos o respaldos privados.

## Última evidencia consultada

PR #99, [run 46565114234](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46565114234), job 142361994312, satisfactorio. Logs: simulación de almacenamiento, toolchain, build y validación RAM, correspondencia asset Android; hashes de ELF y BIN OK. Artefacto [15447811679](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46565114234/artifacts/15447811679), fm1-usb-diagnostics-ram-prototype, digest Actions sha256:d4136c924010af8f691f7508bc7df3fc621a8a7c1501cf2d5eeb450a43ae4496, contrastado con metadatos. No descargado nuevamente; no atribuir ese digest a archivo interno. No se observa nueva APK ni otros tres workflows de la PR #99 en la consulta.

Los [resultados 5X.2-R](goose/FASE-5X2R-RESULTADOS.md) conservan cuatro CI históricos y 19 tests Python locales declarados. Los niveles son distintos: simulación, compilación host, enlace para arquitectura, identificación USB reportada y prueba física de ejecución. Ninguno autoriza por sí solo instalación.

## Condiciones de seguridad

Mantener MB_LAUNCH_BLOCKED y política fail-closed. No considerar un mapa sintético como mapa autorizado, ni inferir recuperación a partir de un fixture. No modificar bootloader, DARK-1, hardware, Flash o credenciales. Cualquier ensayo físico requiere alcance independiente autorizado y evidencia de seguridad; esta documentación no propone ejecutarlo. [Seguridad Flash](goose/FLASH-INSTALLATION-SAFETY.md) · [Seguridad Android](ANDROID-RAM-LOADER-SECURITY.md) · [Incidencias](KNOWN_ISSUES.md).

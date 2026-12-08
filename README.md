# FM1 MULTIBOOT OS — Fase 5X.2-R

**Estado técnico de referencia:** fase 5X.2-R, NO-GO para multiboot autónomo físico. Proyecto aplazado. La arquitectura vigente conserva selector textual, catálogo, auditor y Flash virtual; descarta RAM como medio para ejecutar firmwares completos. [Estado y arquitectura](docs/PROJECT-STATUS.md) · [Validación y compilaciones](docs/VALIDATION.md) · [Historial](docs/HISTORY.md) · [Incidencias y prioridades](docs/KNOWN_ISSUES.md).

El bootloader y hardware se mantienen intactos; ninguna instalación física se habilita. La documentación y resultados de fase 1 se conservan a continuación como antecedente, no como estado integral del proyecto.

## Antecedente — diagnóstico USB Host (fase 1)

Prototipo de diagnóstico USB Host para **M-VAVE FM-1 con AC791N**. La configuración objetivo es Flash Puya `0x856014`, de 1 MiB, con DARK-1. El binario es una aplicación experimental **de RAM**. La compilación produce un ELF de auditoría y un binario plano APP1. No se han ejecutado en un FM-1 físico.

| Componente | Estado |
|---|---|
| Enumeración USB, MSC/BOT y FAT32 de solo lectura | Verificados con lector simulado. |
| ELF pi32v2 y binario APP1 | Compilados y validados en software. |
| Controlador USB0, LCD y botones | Prototipo enlazado, pendiente de verificación en el FM-1. |
| VBUS, rol USB-C y carga desde Android 16 | Pendientes. DARK-1 usa su Flash para la etapa OTA por MIDI. Las herramientas Android examinadas no ofrecen una vía compatible para este APP1. |

La validación de seguridad sigue pendiente antes de publicar un procedimiento de carga física.

- [Investigación USB Host, mapa y pruebas](docs/USB-HOST-INVESTIGATION.md)
- [Compatibilidad de Android y límites del despliegue](docs/ANDROID-INSTALLATION.md)
- [Licencias y atribuciones](NOTICE.md)

## Compilar y probar en Linux x86-64

```sh
make test
scripts/get-toolchain.sh
make all
(cd build && sha256sum -c SHA256SUMS.txt)
```

El workflow usa las mismas instrucciones. El binario esperado es `build/fm1-usb-diagnostics-ram-experimental.bin`. El informe `build/elf-report.txt` y el mapa permiten revisar la arquitectura y los rangos. El ejecutable de simulación comprueba el flujo desde los descriptores USB hasta los bytes leídos del archivo.

## FM1 DOCUMENTATION STANDARD v1.0

Directiva obligatoria: [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) (PR #95, main). Cada responsable conserva su ámbito, permisos y estado operativo.

Mantener fases, funciones reales de diagnóstico USB Host, prototipos RAM y requisitos de compilación, artefactos ELF/APP1, hashes, mapa y resultados de pruebas de software. Registrar errores de USB, ROM y carga, con evidencia y límites. No presentar prototipos como instalación física validada ni tocar flash, firmware, bootloader o hardware. No reactivar el desarrollo por la adopción.

Mantener README o equivalente, características, instalación/operación, arquitectura, cambios, plan, errores, pruebas e historial de compilaciones/ejecuciones. Registrar fecha UTC, revisión/PR/run, versión real, artefacto/hash cuando conste, PASS/FAIL/SKIPPED/NO ACREDITADO, síntoma, evidencia, causa confirmada o hipótesis y seguimiento. Reutilizar documentos existentes. No inventar resultados ni crear versiones por cambios Markdown. Normalización documental y corrección de producto son trabajos independientes: validar enlaces y diff, documentar el fallo sin arreglar PR ajenas, respetar protecciones y continuar otro módulo si queda integración pendiente. No crear automatizaciones, cambiar frecuencias ni activar un proyecto pausado. La adopción de la norma no equivale a auditoría integral de manuales.

## Arquitectura común FM1 UNIVERSE

Consultar [mapa maestro](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json) y [documentación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) de `main` integrado antes de trabajar o representar relaciones. Fijar SHA, preservar IDs y etiquetar como obsoleta cualquier copia que no pueda actualizarse. No sustituir contratos técnicos, permisos, estados, telemetría ni aristas operativas de AUTO-RESOLVED. No reactivar módulos ni ampliar alcance por esta referencia.

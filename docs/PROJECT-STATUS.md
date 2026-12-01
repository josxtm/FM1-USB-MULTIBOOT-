# FM1 MULTIBOOT OS — Estado y arquitectura de referencia

Revisión documental: 2026-12-01. Fase técnica de referencia **5X.2-R**. Proyecto aplazado, sin orden de reanudación. El objetivo es un selector autónomo de aplicaciones musicales desde microSD, preservando el bootloader y el hardware. El objetivo completo sigue **NO-GO** en el equipo físico; no hay selector persistente validado ni writer físico autorizado.

## Arquitectura vigente frente a antecedentes

| Componente | Evidencia y alcance |
|---|---|
| Diagnóstico USB Host | Prototipo APP1 experimental y ELF enlazados; MSC/BOT y FAT32 simulados, no lector físico acreditado. |
| Biblioteca Android | FM1 RAM Loader Kotlin/Compose, SAF, exportación de catálogo y diagnóstico limitado; carga RAM física bloqueada. [Manual](../android/README.md). |
| Catálogo | [FM1CAT v1](FM1CAT-v1.md), rutas acotadas, inspector de imágenes y huellas. Una imagen reconocida sigue sin autorización de ejecución. |
| Selector embebido | Núcleo C99, render textual 240×240, controles locales PRESETS/PLAY, integración simulada de almacenamiento. |
| Flash virtual | Auditor y política fail-closed, perfiles sintéticos, verificación y recuperación simulada. No writer físico. |
| Cover Flow | Simulador histórico de interfaz, regresión únicamente; no arquitectura final. [Manual](../simulator/README.md). |
| APP1/RAM | Antecedente experimental. La fase 5X.2-R descarta SRAM como soporte de firmwares completos. No confundir RAM con Flash/XIP. |

~~~mermaid
flowchart LR
  A[Android: catálogo] --> S[MicroSD]
  S --> M[MSC/BOT y FAT32]
  M --> C[FM1CAT y selector textual]
  C --> I[Inspector y política]
  I --> V[Flash virtual]
  V --> R[Reinicio simulado]
  I -. bloqueado .-> P[Equipo físico]
~~~

Diagrama de diseño y simulación, no ejecución observada. USB-C Host y acceso preboot no acreditados. El stage-2 SPI/m-card descrito por fuentes públicas requiere modificación física y no demuestra selector persistente; no se adopta. La recuperación independiente y el contrato de entrada deben existir antes de cualquier reconsideración.

## Documentos canónicos

- [Arquitectura 5X.2-R](goose/FASE-5X2R-ARQUITECTURA.md) y [resultado 5X.2-R](goose/FASE-5X2R-RESULTADOS.md) prevalecen para estado técnico sobre la propuesta histórica [arquitectura v0.1](FM1-MULTIBOOT-ARCHITECTURE.md).
- [Selector persistente](goose/SELECTOR-PERSISTENTE.md), [política Flash](goose/FLASH-INSTALLATION-SAFETY.md), [corrección del auditor](goose/FASE-5X2-RESULTADOS.md).
- [Investigación USB Host](USB-HOST-INVESTIGATION.md), [limitaciones Android](ANDROID-INSTALLATION.md), [seguridad RAM Loader](ANDROID-RAM-LOADER-SECURITY.md).
- [Validación y compilaciones](VALIDATION.md), [historial](HISTORY.md), [incidencias y prioridades](KNOWN_ISSUES.md).

No modificar las fuentes de hardware, bootloader, firmware, autorización o políticas por esta normalización. Preservar informes históricos y utilizar referencias en lugar de copiarlos.

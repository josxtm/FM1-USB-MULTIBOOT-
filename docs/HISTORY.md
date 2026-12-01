# Historial y registro de evidencias

Revisión documental 2026-12-01. Índice de antecedentes seleccionados; los informes por fase en docs/goose/ son fuentes canónicas, no se reescriben.

| Fase | Resultado documentado |
|---|---|
| 1 | [Diagnóstico USB Host](USB-HOST-INVESTIGATION.md): almacenamiento simulado, APP1 experimental y ELF. |
| 2 | [Seguridad Android](ANDROID-RAM-LOADER-SECURITY.md): identificación de solo lectura y simulación; comp3 reportó respuesta WL82/UBOOT1.00, no prueba ROM limpia. |
| Diseño inicial | [Arquitectura v0.1](FM1-MULTIBOOT-ARCHITECTURE.md): propuesta Cover Flow, no selector físico. |
| 3B/4A | [Auditoría de arquitectura](goose/FASE-3B-4A-AUDITORIA.md) y [resultados 4A](goose/FASE-4A-RESULTADOS.md). |
| 5R | [Decisión de viabilidad](goose/FM1-MULTIBOOT-FEASIBILITY-DECISION.md): métodos de ejecución no acreditados de forma universal. |
| 5X.2 | [Auditor Flash](goose/FASE-5X2-RESULTADOS.md): CRC, anidamientos y límites corregidos con fixtures sintéticos. |
| 5X.2-R | [Resultados](goose/FASE-5X2R-RESULTADOS.md): objetivo textual y Flash virtual, SRAM descartada para firmwares completos, NO-GO físico. |
| PR #99 | [Adopción estándar](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/99) integrada, fusión f353134fa83c0dbd873fd323d79e015e54a7a336. |

## Evidencias CI históricas conservadas

Según informe de 5X.2-R, sobre f8d89f73fe317f3d29c29746bbe931bc1b702ec0: Embedded core [45074703773](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/45074703773), Cover Flow [45074707434](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/45074707434), RAM diagnostics [45074710419](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/45074710419), Android [45074713391](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/45074713391), todos reportados success; 19 tests Python locales reportados. No se releen todos sus logs en esta auditoría.

PR #99: CI 46565114234 comprobado directamente por logs y metadatos, artifact 15447811679. Ver [ficha de validación](VALIDATION.md). No implica una nueva fase técnica.

## Unreleased — normalización documental
Portada actualizada al alcance 5X.2-R, índice de arquitectura, pruebas, historial e incidencias añadidos; antecedentes y fuentes de producto conservados. No nueva versión, APK, firmware, prueba física o alteración del protocolo.

## Registro obligatorio de cada compilación o ensayo
Fecha UTC; fase y revisión; PR/run/job; fuente y checkout; herramienta y configuración; artefactos, tamaño, SHA-256 y firma si corresponde; cambios; PASS/FAIL/SKIPPED/NO ACREDITADO por prueba; síntoma, evidencia, causa confirmada o hipótesis, alternativa; limitaciones y próxima prioridad. Distinguir resultados propios y referencias históricas. No publicar respaldo privado, claves, identificadores ni credenciales. No crear versiones o commits por no-op.

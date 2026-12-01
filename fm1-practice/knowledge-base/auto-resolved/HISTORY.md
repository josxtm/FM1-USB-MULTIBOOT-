# Historial y evidencias de AUTO-RESOLVED

Revisión documental: 2026-12-01. Hitos recuperados; no inventario exhaustivo de ciclos.

| Versión / referencia | Cambio y evidencia | Límite |
|---|---|---|
| v1.0 / GOD-TEST-001 | Piloto ANALIZER: lectura de ruta y acuses [recepción](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/824c31a617e8c64315e244c1109e3ce8c527cc5d), [cierre](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/b187a158ce8024c507233361d0695f812b189f48). | Invocación manual, no ciclo autónomo. |
| AR-CHECK-002 | Tres de cuatro destinatarios con recepción y cierre según guion histórico; WIFI pausado antes del ensayo. PR #72 corrigió aceptación de IDs con dos puntos. | No extrapolar a v1.3 ni al estado vigente. |
| v1.2 / [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84) | SQ-80: resultado integrado, recuperación de cierre y recepción PRACTICE. [Informe](../reports/AUTO-RESOLVED-VALIDACION-OPERATIVA-v1.2.md). | Invocaciones manuales separadas; no integración ZIP privado ni cierre de solicitud amplia. |
| v1.3 / [PR #86](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/86), [#87](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/87) | Recuperación local, atomicidad por archivo, baseline y fallback. 102 y 111 pruebas compartidas respectivamente según informe técnico. | No garantía de atomicidad multiarchivo o efecto externo exactamente una vez. |
| v1.3 / [PR #88](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/88) | Cierre técnico común, fusión 68c631daeb5fc42d1b95db11a5e583bf23c7f7fb; CI 46539190237 y 46539190416 correctos. | Certificación individual separada. |
| v1.3 / [PR #89](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/89) | Adopción selectiva, fusión 3740c9b86ffd1795bd4677e422f336dd504c94e9; CI 46540703784 y 46540703876 correctos. SCREEN preparado entonces. | No equivale a nueve nodos certificados. |
| Ensayo CAS | [Informe técnico](../reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md): conflicto HTTP 409 real y reconciliación con dos IDs preservados en rama aislada. | Intercalación controlada, no carrera espontánea ni garantía universal. |
| [PR #111](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/111) | [CI 46755112182](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46755112182), job 143028431130, 111 pruebas del conjunto compartido; baseline verificada, 0 errores/2 avisos. | No pruebas exclusivas del protocolo ni certificación de ciclos de todos los nodos. |

## Auditoría documental de estado

Consulta de tareas el 01-12: PRACTICE, ANALIZER, SCREEN, Knowledge Radar y mejora transversal habilitados, con referencia v1.3 en sus instrucciones; Agenda deshabilitada con referencia v1.3 y WIFI deshabilitado. Se han leído fechas de última ejecución, no los resultados completos de cada una. No se cambia configuración. No se certifica funcionamiento ordinario por la existencia de una ejecución.

## Unreleased — normalización documental
Índice de documentación, arquitectura, historial e incidencias añadidos; guion maestro conserva versión 1.3 y antecedentes. No nuevos mecanismos, órdenes o pruebas del protocolo.

## Registro ordinario
Fecha UTC, nodo y revisión; autorización; modalidad (fixture, prueba controlada, manual, ordinaria); orden/resultado/acuse o trabajo local sin orden; evidencia PR/CI/commit; fallo y alternativa; efecto previo e idempotencia; límites, estado de certificación y siguiente criterio. Conservar informes canónicos y no duplicar telemetría.

[Mantenimiento permanente](../DOCUMENTATION-MAINTENANCE.md).

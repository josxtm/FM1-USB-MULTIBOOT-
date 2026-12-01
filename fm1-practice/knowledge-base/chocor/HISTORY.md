# Historial de CHOCOR

Auditoría documental: 2026-12-01. Hitos recuperados; no inventario exhaustivo de ciclos.

| Referencia | Evidencia |
|---|---|
| [CHO v2](../CHO-V2-ARCHITECTURE.md) | Coordinación persistente, registro de solicitudes, respuestas, tareas y eventos. |
| [PR #77](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/77) | Cola priorizada consultiva y dependencias; fusión 7c70100c13db2f256f4085a966ec733d86d11091. [CI 46528932720](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46528932720) y [46528932770](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46528932770): success. |
| [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84) | Resolución documental SQ-80, lote integrado en bf0c044bd244de85cfa3c56e12b5344a43bb02b6. |
| [PR #89](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/89) | Adopción selectiva del protocolo AUTO-RESOLVED, no ampliación general de permisos. |
| [PR #110](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/110) | Normalización de CHOA y auditoría compartida correcta con 2 avisos. |

## Caso de trazabilidad SQ-80

- [Solicitud original](../coordination/requests/practice-firmware-catalogue-closure-20261129.json): catálogo y variantes, alcance amplio, priority high, status pending en revisión auditada.
- [Tarea](../coordination/tasks/choa-d6005e406932fd7cbcb1483b.json): finding_id del mismo nombre, propietario knowledge-radar, status pending en revisión auditada.
- [Lote de resolución](../batches/2026-11-30-sq80-resolution-v1.0.0.json): resolución de una discrepancia específica de versiones y manual, con integration_status practice pending.
- [Informe AUTO-RESOLVED](../reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md) registra cierre único y recepción PRACTICE, correspondientes a invocaciones manuales. No equivale al cierre de la solicitud amplia ni prueba integración privada. No repetir efectos o modificar estados CHOCOR en esta PR documental.

## Evidencia de última auditoría consultada

[Run 46587895783](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46587895783), [job 142438171949](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46587895783/job/142438171949), 01-12 06:06 UTC: 111 pruebas compartidas, baseline CHOA verified e4085430877f3abc401e39181f49efae1cfccb8a, REVIEW_REQUIRED 0 errores / 2 avisos. [Artefacto 15458435497](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46587895783/artifacts/15458435497), v2.1.135-r1, digest de Actions `sha256:ca95c64775d318b9a1de7a055d5f055935130600d5631fdb33b634be5e1cafe8`, observado en logs y metadatos. No descargado nuevamente; no atribuir ese digest a archivo interno. No se ha leído la cola completa ni el informe de avisos exacto; sin cifras nuevas de tareas o cierres.

## Unreleased
Normalización detallada, procedimientos, criterios e incidencias; no modificar registros, motor, órdenes ni estados.

## Registro ordinario
~~~markdown
Fecha UTC / revisión / handoff:
Solicitud, tarea y finding IDs; propietario y criterio:
Dependencias, propuesta y estado verificado:
Respuesta, evidencias, lote/PR/run y resultado:
Integración por destino; errores, alternativas y límites:
Pendientes, siguiente candidato o no-op razonado:
~~~

Conservar los registros y enlaces existentes, sin crear otro canal de coordinación.

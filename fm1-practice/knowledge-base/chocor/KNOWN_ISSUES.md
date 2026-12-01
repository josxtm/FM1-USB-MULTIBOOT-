# Incidencias, límites y prioridades

Auditoría documental 2026-12-01. No son nuevos fallos de código reproducidos.

| ID | Estado | Criterio de seguimiento |
|---|---|---|
| CHOCOR-001 | SQ-80: cierre AUTO-RESOLVED documentado, tarea y solicitud CHOCOR pending. | Reconciliar evidencia y criterios por el responsable autorizado; no cerrar automáticamente ni repetir la resolución. |
| CHOCOR-002 | Cero o varias solicitudes activas candidatas impiden propuesta unívoca. | Revisar coincidencias reales; evitar reasignaciones y solicitudes duplicadas. |
| CHOCOR-003 | Dependencias pendientes o propietario discrepante impiden candidatura normal. | Conservar bloqueo y revisar otro candidato independiente permitido. |
| CHOCOR-004 | Finding no observado no equivale a resuelto. | Mantener ID y tarea hasta evidencia de corrección y aceptación. |
| CHOCOR-005 | La cola es consultiva y no concede permisos o ejecución automática. | Respetar pausas y órdenes selectivas existentes; no emitir órdenes ficticias. |
| CHOCOR-006 | Integración verificada en historial no acredita contenido, física ni ausencia de reversión. | Verificar alcance y resultado en el consumidor, no inventar cierres. |
| CHOCOR-007 | Última cola completa y avisos exactos no recuperados en esta revisión. | Recuperar el artefacto exacto antes de afirmar recuentos o causas. |

## Prioridades permanentes
1. Mantener referencias, reglas de coordinación y criterios de aceptación actualizados.
2. Revisar hallazgos y dependencias reales; reutilizar resultados previos y conservar IDs.
3. Registrar discrepancias entre solicitud, tarea, orden y resultado, sin alterar estados por documentación.
4. Mantener historial de bloqueos y decisiones verificables, sin duplicar registros ni generar commits por no-op.
5. Coordinar con CHOA y responsables sin asumir sus competencias. Manager excluido; pausas y horarios intactos.

[Operación](OPERATION.md) · [Criterios](TESTING.md) · [Historial](HISTORY.md).

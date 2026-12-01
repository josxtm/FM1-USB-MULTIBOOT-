# Incidencias, límites y prioridades

Fecha de auditoría 2026-12-01. Son límites y pendientes observados, no errores de producto nuevos reproducidos.

| ID | Estado | Criterio |
|---|---|---|
| CHOA-001 | REVIEW_REQUIRED, 2 avisos en run 46577111779. | Recuperar informe exacto e identificar hallazgos; no atribuir causas ni cerrar sin prueba. |
| CHOA-002 | Baseline puede faltar, caducar, ser ambigua o fallar digest/procedencia. Última consultada verificada. | Rechazar entrada inválida, conservar auditoría completa, registrar motivo. |
| CHOA-003 | not_observed no demuestra resolución. | Exigir evidencia de decisión/corrección y validación, conservar tarea e historial. |
| CHOA-004 | Variantes y fuentes compartidas no siempre son duplicados reales. | Revisar identidades y evidencia; no fusionar forks por nombre o eliminar originales. |
| CHOA-005 | Una propuesta no acredita aceptación ni ejecución de CHOCOR. | Mantener ID y estado real; no repetir propuestas cuando existe tarea ni reasignar sin permiso. |
| CHOA-006 | Auditoría estructural no certifica semántica de todos los documentos, física o integración privada. | Mantener verificación diferenciada y remitir al responsable. |
| CHOA-007 | Revisión de avisos exactos y delta actual no realizada en esta normalización. | Leer el artefacto correspondiente antes de publicar cifras o cierres adicionales. |

## Prioridades permanentes
1. Recuperar evidencia exacta y mantener referencias, contrato y criterios de auditoría actualizados.
2. Priorizar hallazgos nuevos/modificados con evidencia; conservar no observados sin cierre automático.
3. Remitir dependencias reales a CHOCOR y registrar la decisión del responsable.
4. Mantener historial de fallos y recuperación, no duplicar informes ni crear versiones por no-op.
5. Documentar errores ajenos sin reparar código o PR de producto para completar la normalización.

Mantener permisos y programación existentes; no reactivar pausados ni incluir Manager en mantenimiento obligatorio. [Operación](OPERATION.md) · [Criterios](TESTING.md) · [Historial](HISTORY.md).

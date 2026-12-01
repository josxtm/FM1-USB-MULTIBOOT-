# Incidencias, límites y prioridades del protocolo

Auditoría 2026-12-01. No se han reproducido errores nuevos de código en esta normalización.

| ID | Estado | Criterio |
|---|---|---|
| AR-001 | Antecedente de rechazo de IDs con dos puntos, corregido por PR #72 según guion. | Conservar error histórico y cobertura de duplicados. |
| AR-002 | WIFI sin cierre en ensayo histórico AR-CHECK-002 debido a pausa. | No reactivar ni repetir por documentación. |
| AR-003 | SQ-80: cierre/recepción registrados, tarea/solicitud CHOCOR pending en revisión anterior. | Conservar discrepancia; responsable reconcilia criterios, sin repetir efecto ni cerrar automáticamente. |
| AR-004 | CAS controlado con HTTP 409; no carrera espontánea ni exactamente una vez garantizado. | Recuperar por SHA e ID; verificar efecto anterior antes de reintentar. |
| AR-005 | Certificación ordinaria individual no acreditada en esta revisión; tareas consultadas sin inspeccionar resultados completos. | Conservar evidencia por nodo y distinguir modalidades, no certificar por CI común. |
| AR-006 | Referencias históricas a SCREEN pausado; tarea observada activa. | Distinguir cronología, configuración y autorización vigente; no cambiar programación por texto histórico. |
| AR-007 | Dos avisos del sincronizador en CI #111; contenido exacto no inspeccionado. | Registrar pendiente; no atribuir causas ni resolver desde documentación. |

## Prioridades permanentes
Mantener guion y evidencias por revisión, preservar órdenes y acuses inmutables, revisar certificaciones por nodo sin duplicar efectos, actualizar referencias y registrar fallos y alternativas. No introducir capas ni automatizaciones adicionales. No modificar código, hardware, firmware, permisos o pausas para completar documentación. Manager excluido del mantenimiento obligatorio.

[Operación](OPERATION.md) · [Historial](HISTORY.md) · [Guion maestro](../AUTO-RESOLVED.md).

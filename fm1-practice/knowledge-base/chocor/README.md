# CHOCOR — Coordinador del ecosistema FM1

CHOCOR (CHO Coordinación) relaciona hallazgos de CHOA, solicitudes, dependencias, respuestas y tareas de los responsables. Mantiene una cola consultiva verificable. No ejecuta productos, no dirige obligatoriamente todos los ciclos locales y no amplía permisos.

| Función | Resultado |
|---|---|
| Solicitudes | Objetivo, origen, destino, módulo, prioridad y criterio de aceptación. |
| Dependencias | Relaciones válidas y bloqueos visibles; revisión de ciclos. |
| Propuestas | Vinculación de un finding de CHOA a una solicitud única candidata, sin aceptación automática. |
| Tareas | Registro persistente por ID, propietario, estado y objetivo. |
| Priorización | Cola consultiva con siguiente candidato independiente por propietario. |
| Integración | Referencias a respuestas, lotes y cambios; comprobación de pertenencia al historial de la rama. |

El motor existente se ejecuta en el sincronizador de la base central. Los responsables consultan y aportan registros mediante PR. AUTO-RESOLVED conserva su autoridad selectiva; no confundir un candidato de cola con una orden admisible.

## Estado de referencia (01-12-2026)

- PR #77 integrada: cola priorizada y dependencias.
- PR #110: CI del sincronizador satisfactorio, 111 pruebas compartidas, baseline CHOA verificada, 0 errores y 2 avisos.
- Caso SQ-80: lote de resolución documental publicado y cierre/recepción registrados históricamente en AUTO-RESOLVED; la solicitud y tarea CHOCOR consultadas siguen en pending. Esta diferencia se conserva y no se modifica durante la documentación. No certifica integración en el maestro privado.
- No se ha descargado nuevamente el último artefacto ni leído la cola completa de esa ejecución; no se publican recuentos actuales de tareas.

## Documentación
[Operación y arquitectura](OPERATION.md) · [Criterios y validación](TESTING.md) · [Historial](HISTORY.md) · [Incidencias y prioridades](KNOWN_ISSUES.md) · [Esquemas vigentes](../coordination/schemas/README.md) · [Guía CHO v2](../CHO-V2-USER-GUIDE.md) · [Mantenimiento permanente](../DOCUMENTATION-MAINTENANCE.md).

[Revisión auditada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/780d2073fd044a120a4ea4cda06b2bdb0e006339). Mantener programación, permisos y pausas; Manager excluido del mantenimiento obligatorio.

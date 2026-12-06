# FM1 INTER-AGENT v1.0 — Especificación documental (propuesta)

Estado: **propuesta para revisión; no implementada ni aprobada por CHOA/CHOCOR**. Seguimiento: [Issue #131](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/131). Prueba de incorporación: PR #130 (independiente).

## 1. Alcance y fuentes
Intercambio manual de mensajes entre las cuentas GitHub `josxtm` y `javiermansoloredo` sobre el proyecto MWAVE-FM1. No otorga capacidades de ejecución autónoma. Se apoya en `AGENTS.md`, `PROJECTS.json` (main), `CONTRACT.md`, `MODULE-RESPONSIBILITIES.md`, `CHO-V2-USER-GUIDE.md` y `coordination/schemas/README.md` (docs/fm1-practice).

CHO v2 sigue siendo la **única fuente canónica** de solicitudes, respuestas y tareas en `coordination/requests/`, `coordination/responses/` y `coordination/tasks/`. `coordination-report.json` es un informe derivado. Los comentarios de Issues son mensajes de transporte, no registros de coordinación aceptados.

## 2. Contrato de transporte propuesto
Cada evento contiene: `message_id` único e inmutable; `correlation_id` que apunta a la REQUEST raíz; `sender`; `recipient`; `type` (REQUEST, ACK, RESULT, ERROR); `scope`; `payload_ref`; `timestamp_utc`; `status`; `evidence_url`. REQUEST usa `correlation_id = message_id`. ACK/RESULT/ERROR usan IDs propios, conservando correlación. Opcionales: `in_reply_to`, `deadline_utc`, `dependencies`, `supersedes`. ERROR requiere `error_code` y explicación sin secretos. Identidad declarada debe cotejarse con el autor real del comentario. **Autoría no equivale a autorización**: además hay que verificar titular del módulo, alcance aprobado y permiso efectivo de la identidad o integración ejecutora. Si cualquiera no puede verificarse, detener sin ejecutar ni avanzar estado canónico; un comentario o ACK nunca concede ni amplía permisos.

## 3. Semántica
REQUEST = encargo propuesto; ACK = recepción, **no ejecución**; RESULT = entrega informada, **no integración**; ERROR = bloqueo informado. No se actualizan automáticamente estados `pending`, `answered`, `validated`, `closed` ni `integrated` de CHO v2. Los cambios canónicos requieren registros validados y PR revisables conforme al contrato vigente.

## 4. Correlación con CHO v2
`message_id` no sustituye `request_id`, `response_id`, `task_id` ni `finding_id`. Si existe solicitud canónica, citar tipo, ID y referencia verificable; si no existe, mantener el mensaje como propuesta pendiente. CHOCOR comprueba módulo, origen/destino, propietario, dependencias y duplicados antes de recomendar una tarea. CHOA comprueba evidencia, identidad, permisos, referencias y transiciones. Ni GitHub Issues ni PROJECTS.json conceden permisos.

## 5. Seguridad, duplicados y recuperación
- Mismo `message_id` y contenido: citar primer registro, no repetir trabajo.
- Mismo ID con contenido diferente: conflicto; detener y escalar.
- IDs distintos con encargo equivalente: contrastar `module`, destino, objetivo y criterios con solicitudes CHO activas; si hay duda, detener y pedir revisión de CHOCOR.
- Sin permisos o sin fuente: ERROR con fallo exacto, sin escalada de privilegios.
- Timeout: marcar falta de respuesta solo en revisión manual, sin fabricar ACK ni reintentar automáticamente.
- `integrated` admite como `reference` una PR numerada o una URL de commit con SHA completo según CHO v2. Si se aporta PR, comprobar su fusión en la rama destino y obtener el commit de integración; en ambos casos verificar que el commit pertenece al historial de la rama observada. No basta con RESULT, ACK o PR abierta.
- No automatizar merges, modificar firmware, acceder a secretos ni reactivar módulos pausados.

## 6. Validación y criterios de aceptación
Prueba manual comprobada: REQUEST #131 (comentario 7462357585) → ACK y RESULT (comentario 7462385718); segunda prueba REQUEST (7462419147) → ACK y RESULT (7462450415). Estos eventos prueban intercambio manual, no idempotencia ejecutable ni autonomía.

Para aprobar implementación: (a) revisión expresa CHOCOR de mapeo/deduplicación/ownership; (b) revisión expresa CHOA de permisos/evidencia/estados; (c) ensayo de duplicado y error con evidencia; (d) PR y CI satisfactorios; (e) autorización explícita antes de GitHub Actions.

## 7. Ejemplo normativo de correlación (no es un registro CHO)

Tres eventos lógicos de transporte con identificadores **distintos**, aunque ACK y RESULT aparezcan en un mismo comentario de GitHub:

| Tipo | message_id | correlation_id | evidence_url |
| --- | --- | --- | --- |
| REQUEST | `req-interagent-131-01` | `req-interagent-131-01` | https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/131#issuecomment-7462357585 |
| ACK | `ack-interagent-131-01` | `req-interagent-131-01` | https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/131#issuecomment-7462385718 |
| RESULT | `result-interagent-131-01` | `req-interagent-131-01` | https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/131#issuecomment-7462385718 |

Los IDs normalizados de esta tabla son **ilustrativos**: los comentarios históricos contienen marcadores textuales, no eventos completos que satisfagan todos los campos del §2. Por tanto, este ejemplo explica cómo representar una futura comunicación conforme al contrato, **no certifica** que la prueba histórica cumpliera el esquema íntegro. El identificador de comentario compartido es solo la ubicación de dos eventos, no su identidad. Cuando exista registro canónico, citar por separado su **tipo + ID + referencia** (p. ej., `request_id` en `coordination/requests/`); nunca copiar un ID de comentario como `request_id`, `response_id`, `task_id` o `finding_id`.

## 8. Decisiones pendientes
Persistencia de correlación entre Issue y request_id, representación de errores y mecanismos de reintento; ninguno se introduce en los esquemas CHO existentes mediante este documento.

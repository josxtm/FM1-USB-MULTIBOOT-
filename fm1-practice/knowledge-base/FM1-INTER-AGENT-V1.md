# FM1 INTER-AGENT v1.0 — Especificación documental (propuesta)

Estado: **propuesta para revisión; no implementada ni aprobada por CHOA/CHOCOR**. Seguimiento: [Issue #131](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/131). Prueba de incorporación: PR #130 (independiente).

## 1. Alcance y fuentes
Intercambio manual de mensajes entre las cuentas GitHub `josxtm` y `javiermansoloredo` sobre el proyecto MWAVE-FM1. No otorga capacidades de ejecución autónoma. Se apoya en `AGENTS.md`, `PROJECTS.json` (main), `CONTRACT.md`, `MODULE-RESPONSIBILITIES.md`, `CHO-V2-USER-GUIDE.md` y `coordination/schemas/README.md` (docs/fm1-practice).

CHO v2 sigue siendo la **única fuente canónica** de solicitudes, respuestas y tareas en `coordination/requests/`, `coordination/responses/` y `coordination/tasks/`. `coordination-report.json` es un informe derivado. Los comentarios de Issues son mensajes de transporte, no registros de coordinación aceptados.

## 2. Contrato de transporte propuesto
Cada evento contiene: `message_id` único e inmutable; `correlation_id` que apunta a la REQUEST raíz; `sender`; `recipient`; `type` (REQUEST, ACK, RESULT, ERROR); `scope`; `payload_ref`; `timestamp_utc`; `status`; `evidence_url`. REQUEST usa `correlation_id = message_id`. ACK/RESULT/ERROR usan IDs propios, conservando correlación. Opcionales: `in_reply_to`, `deadline_utc`, `dependencies`, `supersedes`. ERROR requiere `error_code` y explicación sin secretos. Identidad declarada debe cotejarse con el autor real del comentario.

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
- `integrated` exige evidencia de PR fusionada en rama destino y commit perteneciente al historial observado; no basta con RESULT, ACK o PR abierta.
- No automatizar merges, modificar firmware, acceder a secretos ni reactivar módulos pausados.

## 6. Validación y criterios de aceptación
Prueba manual comprobada: REQUEST #131 (comentario 7462357585) → ACK y RESULT (comentario 7462385718); segunda prueba REQUEST (7462419147) → ACK y RESULT (7462450415). Estos eventos prueban intercambio manual, no idempotencia ejecutable ni autonomía.

Para aprobar implementación: (a) revisión expresa CHOCOR de mapeo/deduplicación/ownership; (b) revisión expresa CHOA de permisos/evidencia/estados; (c) ensayo de duplicado y error con evidencia; (d) PR y CI satisfactorios; (e) autorización explícita antes de GitHub Actions.

## 7. Decisiones pendientes
Persistencia de correlación entre Issue y request_id, representación de errores y mecanismos de reintento; ninguno se introduce en los esquemas CHO existentes mediante este documento.

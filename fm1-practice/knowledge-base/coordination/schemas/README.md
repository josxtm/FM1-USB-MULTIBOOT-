# Esquemas de coordinación v1

El validador ejecutable en `cho/coordinator.py` controla los registros al construir el informe. Cada archivo JSON de coordinación contiene un objeto. Los identificadores usan minúsculas, dígitos, guiones y guiones bajos. Las fechas se expresan en ISO 8601 UTC. Cada identificador es único en su directorio.

| Directorio | Campos |
|---|---|
| `requests` | `request_id`, `origin_project`, `destination_project`, `module`, `objective`, `priority`, `status`, `created_at`, `dependencies`, `related_batches`, `related_pull_requests`, `acceptance_criteria`. `transitions` es una lista opcional de objetos con `status` y `at`. |
| `responses` | `request_id`, `response_id`, `source_project`, `findings`, `evidence`, `limitations`, `resulting_batches`, `integration_status`, `reference`. |
| `integrations` | `event_id`, `project`, `module`, `version`, `kind`, `created_at`, `evidence`, `reference`. |
| `tasks` | `task_id`, `request_id`, `project`, `objective`, `status`. |

`dependencies` en solicitudes contiene IDs de solicitudes. `related_batches` y `resulting_batches` contienen nombres exactos de lotes. `related_pull_requests` contiene URLs de PR. `findings` y `acceptance_criteria` contienen uno o más textos. `priority` admite `low`, `normal`, `high` y `urgent`. Las tareas admiten `pending`, `in_progress`, `blocked`, `done` y `cancelled`.

`reference` identifica una URL de commit con SHA completo o una PR numerada. La evidencia usa la clasificación del contrato. Una respuesta debe proceder del proyecto destinatario y conservar sus limitaciones.

Los eventos admiten `located`, `documented`, `source_inspected`, `hypothesis`, `prepared`, `integrated`, `software_test`, `physical_external` y `physical_own`. Los eventos de documentación, código, hipótesis y pruebas requieren al menos una evidencia de su clase. Para `integrated`, la referencia debe apuntar al cambio que incorpora la integración.

El historial comienza en `pending`. Las transiciones admitidas se definen en `TRANSITIONS` y cada fecha debe ser posterior a la anterior. Para publicar una respuesta antes de su revisión, se puede conservar el estado actual de la solicitud. `answered`, `validated` y `closed` requieren una respuesta registrada.

Las tareas originadas en CHOA pueden incluir `finding_id`. Este identificador compartido es único entre tareas. Las propuestas de CHOCOR se publican en `choa-chocor-handoff.json`; para registrarlas, añade la tarea revisada por PR.

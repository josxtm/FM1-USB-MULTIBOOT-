# Arquitectura y operación de CHOCOR

~~~mermaid
flowchart LR
  A[CHOA: hallazgos] --> H[Handoff]
  S[Solicitudes y dependencias] --> H
  H --> P[Propuestas]
  P --> V[Revisión autorizada]
  V --> T[Tareas registradas]
  T --> Q[Cola consultiva]
  Q -. candidato .-> R[Responsable del módulo]
  R --> E[Respuesta / evidencia]
  E --> S
~~~

El diagrama es una relación lógica, no tráfico observado ni despacho automático.

| Fuente | Uso |
|---|---|
| [coordinator.py](../cho/coordinator.py) | Validar registros, relaciones, historial, evidencias y dependencias. |
| [handoff.py](../cho/handoff.py) | Relacionar hallazgos y solicitudes, conservar tareas asociadas. |
| [task_queue.py](../cho/task_queue.py) | Derivar cola consultiva y candidato independiente por proyecto. |
| [integrations.py](../cho/integrations.py) | Verificar referencias de integración mediante GitHub en lectura. |
| [Esquemas de coordinación](../coordination/schemas/README.md) | Campos de solicitudes, respuestas, tareas y eventos. |

## Ciclo operativo

1. Recuperar revisión integrada, informes de CHOA y registros existentes. Comprobar si la necesidad está ya cubierta por una solicitud, un lote o una tarea. No duplicar investigaciones.
2. Relacionar finding con solicitudes activas del mismo módulo. El handoff produce propuesta si existe una sola candidata y no hay tarea vinculada; si hay cero o varias, revisar sin asignación automática.
3. Revisar propietario, objetivo, dependencias, permisos, pausas y criterios de aceptación. La propuesta solo pasa al registro persistente mediante actuación autorizada y PR. Conservar finding_id único.
4. Consultar cola y bloqueos. Una tarea bloqueada no impide revisar otro candidato independiente del mismo propietario. No reasignar ni reactivar por prioridad.
5. El responsable registra respuesta, evidencia y referencia real; el coordinador conserva el historial cronológico. No inventar conversaciones, ejecución o integración.
6. Verificar evidencia de aceptación y estado correcto. El cierre de una orden AUTO-RESOLVED no cambia automáticamente la tarea ni la solicitud CHOCOR; revisar sus criterios por separado.
7. Mantener documentación, informes y referencias; registrar no-op justificado cuando no haya cambios.

## Estados de la solicitud

pending → accepted → in_progress → answered → validated → closed. Rutas alternativas: pending/accepted/in_progress/blocked pueden cancelar; accepted/in_progress pueden bloquear; blocked puede volver a in_progress; answered/validated pueden retornar a in_progress. Consultar TRANSITIONS en el código para la regla exacta. Cada transición tiene fecha UTC estrictamente posterior; answered, validated y closed requieren respuesta.

Las tareas tienen su propio estado (pending, in_progress, blocked, done, cancelled); no aplicar las transiciones de solicitud a las tareas.

## Cola consultiva

Prioridad urgent, high, normal, low; después proyecto e ID. El algoritmo distingue terminal, owner_review, waiting_dependencies, blocked, inactive_request, finding_not_observed y candidate_for_review. Las dependencias se consideran satisfechas únicamente con solicitud validated o closed. El primer candidato independiente por proyecto aparece en next_review_by_project. No es autorización de ejecución. [Criterios](TESTING.md).

## Reconciliar trabajo publicado con la tarea

El informe completo `auto-resolved.json` del sincronizador incluye
`chocor_reconciliation.tasks`. Utiliza resultados, cierres y entregas que el
observador ya ha validado en Git. No cambia los registros persistentes, las solicitudes,
las órdenes, el estado de ningún nodo ni los permisos.

- `awaiting_work_receipt`: resultado publicado, pero falta un cierre de la orden.
  Recuperar el acuse por la vía autorizada sin repetir el efecto.
- `awaiting_delivery_receipt`: la orden está cerrada, pero falta una recepción
  de la revisión y el blob exactos por el destinatario declarado.
- `review_task_closure`: el responsable puede contrastar la evidencia para
  cerrar **solo la tarea concreta**. La solicitud general conserva sus propios
  criterios; una recepción documental no equivale a integrar un ZIP privado.

Si no hay resultado validado o la tarea dejó de ser elegible, no se propone
un cierre. Consultar [verificación operativa](../reports/CHOA-CHOCOR-VALIDACION-2026-12-02.md).

En el mismo workflow, la cola publicada `chocor-task-queue.json` y su Markdown
reflejan la evidencia observada para las tareas coincidentes. Cuando hay resultado
publicado, la tarea ya no aparece como candidata a trabajo nuevo: conserva su
estado persistido y muestra el acuse o revisión que falta. Si varias órdenes
acreditan efectos para la misma tarea, queda en `review_multiple_effects`.
La revisión siguiente por propietario puede pasar a una tarea independiente.
Se conserva el SHA de los estados observados; una cola sin ese campo solo
representa el inventario estático del auditor.

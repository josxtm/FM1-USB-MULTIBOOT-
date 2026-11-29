# Guía de CHO v2

1. Consulta `PROJECTS.json` en main para localizar el proyecto. Lee el registro técnico para identificar su capacidad e índice.
2. Ejecuta la construcción y abre el índice específico. Consulta `all-index.json` para localizar aportaciones y `duplicate-report.json` para revisar coincidencias. Una fuente puede respaldar varias investigaciones.
3. Publica novedades con un lote nuevo en `batches/`. Declara módulo, destino, evidencia y limitaciones. Abre una PR hacia `docs/fm1-practice`.
4. Para pedir colaboración, añade un registro a `coordination/requests/` con estado `pending`. Consulta `coordination-report.json` para ver respuestas, aportaciones y dependencias pendientes.
5. Publica una respuesta en `coordination/responses/` mediante PR y conserva el ID de la solicitud. Registra las transiciones con fecha UTC. Para verificar trabajo realizado, consulta la referencia y agrega un evento con la evidencia del cambio. Los estados por proyecto se consultan en `project-state.md`.
6. Revisa ambas variantes en `conflict-report.json` antes de importar contenido conflictivo. Mantén el histórico para preservar la trazabilidad.
7. Para incorporar un proyecto, registra primero su identidad en main. Actualiza el SHA de inventario y configura sus capacidades, módulos y destino en una PR revisable.

Consulta los campos y ejemplos en [coordination](coordination/schemas/README.md).

## Intercambio entre CHOA y CHOCOR

CHOA es el rol de auditoría. CHOCOR es el rol de coordinación de CHO v2. En un hilo nuevo, pide a CHOA revisar un módulo y citar el commit. Pide a CHOCOR consultar `choa-chocor-handoff.json` en el artefacto de esa ejecución.

CHOA registra conflictos, registros sin destino y módulos con dependencias bloqueadas. CHOCOR propone una tarea cuando hay una sola solicitud activa para el módulo. Si hay varias o falta una solicitud, el informe conserva el hallazgo y las coincidencias para revisión. Los identificadores de hallazgo se calculan a partir de su identidad y se conservan al cambiar el commit o las evidencias.

Para aceptar una propuesta, revisa el proyecto y la solicitud y copia el objeto de `task_proposals` a `coordination/tasks/<task_id>.json` mediante una PR. El campo `finding_id` vincula la tarea al hallazgo y es único entre tareas. Si el hallazgo ya tiene tarea, el siguiente informe la vincula. Si el hallazgo desaparece, muestra `observed: false` y conserva el estado registrado de la tarea para revisión. Los agentes intercambian datos mediante los informes y las PR de GitHub.

## Verificar el estado integrated

La auditoría completa consulta GitHub en modo lectura. Para cada evento o registro con estado `integrated`, obtiene la rama del proyecto de la referencia fijada de `PROJECTS.json`. Si la referencia es una PR, comprueba que se fusionó en esa rama y toma su SHA de fusión. Luego verifica que el commit pertenece al historial del SHA de rama observado. Las respuestas de coordinación con estado `integrated` requieren su evento asociado.

Consulta `integration-verification.json` en Actions para ver los commits, las ramas observadas y los motivos de cualquier fallo. Una referencia inexistente, una PR abierta, un commit fuera del historial o una consulta fallida hacen fallar la auditoría. En local se puede usar `GH_TOKEN` para la consulta. `--validate-only` comprueba estructura y referencias internas. La auditoría completa con `--out` comprueba GitHub cuando hay integraciones declaradas.

La verificación acredita que el cambio entró en el historial de la rama. La revisión de su contenido y una eventual reversión requieren evidencia adicional.

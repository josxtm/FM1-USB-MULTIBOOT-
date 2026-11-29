# Guía de CHO v2

1. Consulta `PROJECTS.json` en main para localizar el proyecto. Lee el registro técnico para identificar su capacidad e índice.
2. Ejecuta la construcción y abre el índice específico. Consulta `all-index.json` para localizar aportaciones y `duplicate-report.json` para revisar coincidencias. Una fuente puede respaldar varias investigaciones.
3. Publica novedades con un lote nuevo en `batches/`. Declara módulo, destino, evidencia y limitaciones. Abre una PR hacia `docs/fm1-practice`.
4. Para pedir colaboración, añade un registro a `coordination/requests/` con estado `pending`. Consulta `coordination-report.json` para ver respuestas, aportaciones y dependencias pendientes.
5. Publica una respuesta en `coordination/responses/` mediante PR y conserva el ID de la solicitud. Registra las transiciones con fecha UTC. Para verificar trabajo realizado, consulta la referencia y agrega un evento con la evidencia del cambio. Los estados por proyecto se consultan en `project-state.md`.
6. Revisa ambas variantes en `conflict-report.json` antes de importar contenido conflictivo. Mantén el histórico para preservar la trazabilidad.
7. Para incorporar un proyecto, registra primero su identidad en main. Actualiza el SHA de inventario y configura sus capacidades, módulos y destino en una PR revisable.

Consulta los campos y ejemplos en [coordination](coordination/schemas/README.md).

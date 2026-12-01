# Criterios de validación y evidencias

| Comprobación | Criterio |
|---|---|
| Identidad | IDs válidos, únicos por tipo; finding_id único entre tareas. |
| Solicitud | Origen y destino registrados y distintos, módulo, objetivo, prioridad y criterios explícitos. |
| Dependencias | Referencias existentes y sin ciclos; bloqueos visibles. |
| Transiciones | Estado coherente con historial, UTC y fechas estrictamente crecientes. |
| Respuesta | Destinatario original como autor, evidencias, limitaciones, lotes y referencia válida. |
| Eventos | Clase de evidencia coherente; no duplicar identidad semántica. |
| Integración | Evento asociado cuando corresponde, PR fusionada en rama correcta o commit perteneciente a su historial. |
| Autoridad | Cola consultiva; no confundir propuesta, tarea, orden selectiva, resultado y cierre. |

El verificador de integración comprueba el SHA de fusión o commit y su ascendencia respecto al head observado. No acredita por sí solo el contenido funcional, la ausencia de reversión posterior, una entrega privada o una prueba física.

## Validación reproducible

En una copia autorizada con las referencias fijadas disponibles, desde raíz:
~~~sh
python3 fm1-practice/knowledge-base/sync_audit.py --out /tmp/chocor-check --validate-only
python3 -m unittest discover -s fm1-practice/knowledge-base -v
~~~

La validación de estructura no sustituye la auditoría completa con índices y comprobación de GitHub. Seguir [operación central](../OPERATION.md) y el [workflow vigente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-practice-knowledge.yml). No ejecutar nuevos trabajos de producto para mantener documentación.

PR #77 validada mediante CI de sincronizador y catálogo. PR #110: 111 pruebas del conjunto compartido, no 111 pruebas exclusivas de CHOCOR. Consultar [informe de CHO v2](../CHO-V2-TEST-REPORT.md) y [historial](HISTORY.md).

## Cierre y mantenimiento

Un finding ausente no demuestra resolución. Una tarea done no prueba por sí sola el cumplimiento de todos los criterios de una solicitud amplia. Una respuesta integrada requiere referencia y evento que la respalden. No cerrar estados para hacerlos coincidir visualmente; documentar discrepancia y remitirla al responsable autorizado.

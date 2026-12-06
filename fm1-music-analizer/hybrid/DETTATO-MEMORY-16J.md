# Dettato: memoria en canciones completas — fase 16J

Fecha UTC: 2026-12-06. Estado: **ensayo en curso, sin optimización aprobada**. Referencia de código `aaaf7de`; RC2 `74fa669` permanece congelada. Revisión científica de Dot `55f9976`, corte 303: diagnóstico de alternativas RAW/REPAIR/GROUPED, no autoriza selección ni corrección. No se altera la rama documental.

## Arquitectura y medición

Dettato 2.0.1 carga transcriptor, reparador, agrupador y percusión en CPU. El transcriptor usa ventanas de 8 s, salto de 2 s, y acumula mapas y tres buffers globales `float16` de activaciones: hidden para reparación, hidden y stem para agrupación. La memoria crece con la duración; en CPU la opción host del paquete no descarga estos buffers. La agrupación y reparación consumen las activaciones globales; dividir la canción o cambiar ventanas sin paridad alteraría el contexto. El flujo conserva la entrada y valida sus hashes antes y después.

El cgroup actual está montado sin escritura, límite 8 GiB: no se pudo crear uno nuevo por fase ni fijar el presupuesto 2,5 GiB. La monitorización propia registra `/proc/PID/status`, `smaps_rollup` y `memory.current`, `memory.stat` y `memory.events` del cgroup compartido cada 5 s; los valores del cgroup incluyen otros procesos y caché, y no establecen picos exclusivos ni separación precisa por etapa. No se vacía la caché global.

## Mecanismo 1: arenas del asignador

Se ensaya únicamente `MALLOC_ARENA_MAX=1` en un proceso nuevo con `OMP_NUM_THREADS=2`, `OPENBLAS_NUM_THREADS=1`, mismos WAV, pesos y parámetros de inferencia. Es una opción de asignación, no modifica pesos, precisión, ventanas ni decodificador. El primer banco es Caesium completo, WAV SHA-256 `174202c05fbc50d1d9284e2e71feb1d3f76536e982650bcaa2e2951c3e523fd4`, manifiesto de pesos SHA-256 `0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52`. Salidas locales nuevas `caesium-arena1.zip`, `caesium-arena1-resource.json`, `caesium-arena1-memory.jsonl` y `caesium-arena1.log` en `/tmp/fm1-fulltrack-16e`; no se publican audio ni eventos.

A los primeros 18 muestreos, el máximo RSS del proceso fue 3.516.336 KiB y RSS anónimo 3.416.220 KiB; el cgroup compartido alcanzó 3.570.835.456 B anónimos y 575.102.976 B de caché de archivo. Estos son valores preliminares y no picos finales ni una prueba de mejora: la memoria anónima ya supera 2,5 GiB. La inferencia sigue activa y no hay salida final validada. No seleccionar esta configuración por estas cifras.

Stock histórico Caesium: RSS máximo del árbol muestreado 3.914.309.632 B, PSS 3.911.884.800 B y 966,461 s; la ejecución compartió máquina con tareas breves, por tanto no es una comparación aislada. Tras terminar, validar ZIP y comparar JSON, CSV, MIDI, cuarentenas y puntuaciones con stock; medir el pico final. Si no hay reducción fiable o hay cualquier discrepancia musical, rechazar el mecanismo; no activar en producción. La paridad por sí sola no certifica precisión musical. Sin referencias exhaustivas no se calcula TP/FP/FN de la mezcla.

## Reanudación

Comprobar el proceso antes de actuar: `ps -eo pid,etime,cmd | grep '[c]aesium-arena1'`. Si terminó con informe `exit_code: 0`, verificar la salida con `summarize_fulltrack.py` y contrastar el contenido con `/tmp/fm1-fulltrack-16e/caesium-dettato.zip`, preservando puntuaciones, orden, cuarentenas y exportaciones. Los archivos temporales pueden desaparecer; no presupongas que existen. Si falló, conservar los logs y registrar FAIL. Persisten `confidence:null` y `BLOCKED_FOR_SELECTION`; no tocar Dot, PRACTICE ni el maestro privado.

## Resultado final del mecanismo 1

La ejecución de Caesium completa terminó con código 0. La validación de ZIP y reimportación MIDI pasó: 2.999 eventos, cero cuarentenas, 2.367 notas MIDI y 632 abstenciones. `events.json`, `events.csv`, `events.mid`, `midi-provenance.json`, `rejected-events.json` y `consensus.json` coinciden **byte a byte** con el resultado stock histórico: conserva alturas, ataques, finales, puntuaciones, orden, cuarentenas y exportaciones en esta canción. El ZIP entero no es idéntico: contiene metadatos de ejecución, y su SHA-256 es `e6f125f0ad979d554aa885fcbbb61d72a16382d57bead714d5b2f48e95f096c9`.

| Medida | Stock histórico | MALLOC_ARENA_MAX=1 |
|---|---:|---:|
| Pico RSS árbol muestreado cada 0,5 s | 3.914.309.632 B | 3.918.741.504 B |
| Pico PSS árbol muestreado | 3.911.884.800 B | 3.916.324.864 B |
| Tiempo total | 966,461 s | 932,350 s |

**Resultado: FAIL para el objetivo de memoria; paridad PASS solo para Caesium.** El RSS medido es 4.431.872 B superior al histórico, cerca del margen de muestreo; una ejecución por ruta y la carga compartida histórica no permiten concluir una diferencia pequeña ni una mejora de tiempo. Ambas superan 2,5 GiB. La monitorización adicional cada 5 s registró máximo RSS anónimo del proceso 3.717.080 KiB; cgroup compartido: anónimo máximo 3.883.016.192 B, caché de archivo máxima 575.102.976 B, `memory.events` sin OOM ni OOM kill. Los máximos de distintas series no son necesariamente simultáneos. Los cuatro archivos de pesos suman 112.758.556 B en disco: no se presupone que todo ese tamaño corresponda a memoria residente exclusiva. No se pudo asignar el pico a cada tensor o fase sin cgroups independientes.

No se repitieron Trilithon ni Resonance con esta opción: al no mostrar una reducción efectiva en el primer banco y superar el presupuesto, no existe candidata que promover; sus paridades para esta variación quedan **SKIPPED**, no PASS. No se activa la opción ni se publica RC3. No se cambió código de producción. Una futura alternativa sería almacenar progresivamente los buffers en disco y limitar la ventana residente, con cuidado de conservar el orden exacto de acumulación y la lectura de reparación/agrupación; requiere diseño y validación independientes, y no se presenta aquí como solución comprobada.

Regresión local: `FM1_REQUIRE_QA_DEPS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/fm1-hybrid-venv/bin/python -m unittest discover -s fm1-music-analizer/hybrid/tests -q` — 139 descubiertas, 138 PASS y 1 SKIPPED. Las baterías pesadas adicionales no se repitieron. La política operativa sigue manual, `confidence:null` / `BLOCKED_FOR_SELECTION`.

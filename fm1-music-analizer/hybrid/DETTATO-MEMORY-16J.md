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

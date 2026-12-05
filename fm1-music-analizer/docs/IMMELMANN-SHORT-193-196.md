# Immelmann: una nota corta corroborada que Basic Pitch no propone · cortes 193–196

5 de diciembre de 2026 UTC. Fase 14. Una nota de una composición y una cadena nueva para este ensayo. **No es una métrica de canción, ni una mejora de producto.** `confidence:null` / `BLOCKED_FOR_SELECTION`.

**Fuente y reproducción.** [Proyecto original Immelmann, James Burton (jimsey)](https://www.jimsey.org/sunvox/2017/09/21/sunvox-lagrange-point.html). Reusar los hashes, términos, cautelas de licencia y [runtime SunVox y procedimiento 189–192](IMMELMANN-SUNVOX-189-192.md). No redistribuir el proyecto, muestras ni audio y no alinear al máster. NumPy y SciPy para las sondas; Basic Pitch 0.4.0, licencia Apache-2.0, ONNX Runtime 1.20.1 CPU, modelo `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec` y decodificador `9c813509acf57ed9b902d2b9fcd9f8118b2c5ffe568a06df9cfa60f5c5ee2572`. Dependencias según [el ensayo de contexto](BP-CONTEXT-PCM-186-188.md). No se cambia stock.

## 193–194 · Admisión de una voz diferente

**Hipótesis.** En otra voz del mismo proyecto puede corroborarse una nota corta de altura estable con un Note Off explícito. No recontar las copias del par no tonal anterior. Congelar el filtro antes de renderizar: módulo generador no silenciado, Note On con módulo explícito y sin controlador ni efecto en la celda, Note Off en la misma columna a ≤125 ms y sin comandos intermedios que cambien su significado. Censo separado de reataques del mismo módulo/tecla en 35–250 ms, con las mismas restricciones. Agrupar clones por matriz y coordenada. Aparecen 160 instancias de gate corto compatibles, **cuatro geometrías de celda distintas en una sola voz**, y ningún par de reataque que cumpla el nuevo filtro. Elegir la primera cronológicamente, no por rendimiento.

**Prueba causal.** Nota de comando de 120 ms, clave nominal MIDI 36. Render A original, B copia materializada, C borra únicamente el Note On y conserva el Note Off. B/C también por salida directa de esa voz. Retener relojes, conexiones de entrada del módulo y los otros patrones. Estéreo float32 44,1 kHz, dos réplicas exactas por brazo, desde cero hasta +0,75 s después del objetivo, callback 512 frames. Mezcla A=B muestra a muestra. B−C cambia desde +1,293 ms en mezcla y +0,340 ms en salida directa sin precursor >1e−5 FS antes de −20 ms. En 90 ms, seno/coseno y DC al pitch nominal: R²=0,9856 mezcla, 0,9932 directa; alternativas de octava no se acercan. Se supera la puerta congelada R² ≥0,70 / amplitud ≥0,002 FS. **PASS de admisión por altura e inicio causal** para este evento, no para el catálogo ni para reataques. El Note Off del proyecto se mantiene por separado del soporte operativo por RMS.

## 195–196 · Basic Pitch se queda antes del mínimo de duración

**Método.** Pasar por el motor cuatro entradas congeladas: mezcla y directa, con y sin el comando. Misma ganancia fija de 0,25 (predeclarada para los cuatro brazos, porque el float original puede exceder 1 FS), promedio estéreo, remuestreo polifásico 44,1→22,05 kHz. Parámetros stock: onset 0,5, cuadros 0,3, mínimo 11 frames; registrar el chequeo de la línea 416 sin cambiar entradas al decodificador. Salidas con/sin instrumentación idénticas. Buscar eventos objetivo de altura 36 a ±50 ms del inicio diferencial. Soporte operativo B−C con bloques de 220 frames: termina a +124,17 ms (no equivale al Note Off de +120 ms).

| Brazo | Máx. onset efectivo objetivo (±50 ms) | Máx. nota en el gate | Emisiones totales |
|---|---:|---:|---:|
| Mezcla original | 0,2847 | 0,1883 | 0 |
| Mezcla, omisión | 0,2300 | 0,1474 | 0 |
| Directa original | 0,3541 | 0,2724 | 0 |
| Directa, omisión (silencio) | no finito | 0,0989 | 0 |

**Resultado.** No hay pico efectivo ≥0,5 en los originales, y **cero cuadros** de la altura objetivo alcanzan 0,3 dentro del gate. No se observó evaluación primaria de duración ni un rechazo por máscara del objetivo. Frente a los casos Bass House, aquí la nota corta respaldada acústicamente no llega a la puerta de inicio; la duración mínima no es la causa localizada. Un único objetivo ausente por brazo original; cero emisiones en controles de omisión. No se computan precisión, sensibilidad o F1 globales cuando el resto de la mezcla no tiene referencia.

**Control de silencio.** En directa sin el comando, PCM exactamente cero (no en mezcla), se reproduce un aviso de división inválida al escalar las diferencias de frames en `get_infered_onsets`; 7.480 valores no finitos en la matriz efectiva y salida vacía válida, no caída de exportación. No confundirlo con la falta de pico del positivo ni con una probabilidad. Transferible a QA como control de silencio exacto con arrays internos no finitos; un arreglo necesitaría prueba de paridad con los casos no silenciosos y queda fuera de esta intervención.

**Estado:** PASS de admisión y diagnóstico sobre un control; BLOCKED como recuperación y selección. Sin cambios de umbral, etiquetas o salida. Lote 195 ≈0,25 s inferencia/instrumentación, RSS ≈187 MiB; no es coste de despliegue. [Manifiesto sanitizado](IMMELMANN-SHORT-EVIDENCE-193-196.json), SHA-256 `0a8b44c1e5d93e34eefac3ee0ed48b7d686a0966918f7be6d63514e38a57c955`. Codex y maestro no modificados.

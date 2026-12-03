# QA

2026-12-03 UTC · base f2848d8 · cambios: hybrid.py, tests y documentos de esta carpeta.

- PASS: cuatro pruebas unitarias sintéticas, validación de intervalo, coincidencias, duplicados, abstención y tolerancia de final.
- SKIPPED: motores y maestro privado, mir_eval, WAV, bancos, CPU/RAM, offline en dispositivos, CI y certificación. No disponibles o aún no implementados.
- Regresiones musicales: desconocidas; no se ha ejecutado el motor original. Ninguna mejora se aprueba con este resultado.
- Siguiente: comparar por caso con referencias acústicas validadas y banco reservado separado.

## Fase 2 — 2026-12-03 UTC

- PASS local: 15 pruebas sintéticas con Python 3.12 y mir_eval 0.8.2, jsonschema 4.23.0; incluye contraste independiente limitado a un caso, esquema y puerta por caso.
- PASS simulado: conversión de resultados de Dettato con objeto falso; no equivale a inferencia.
- SKIPPED: inferencia real de todos los motores, benchmark musical, pruebas de hardware y no regresión musical; faltan dependencias/modelos y maestro. Prueba real de CI pendiente de ejecución en GitHub.
- Hallazgo Dot: el consenso anterior empeoró nota completa y perdió ataques correctos en mshoxxDB; no se acepta para integración.

El workflow de GitHub Actions pasó en la PR: ejecuciones 47197422757 y 47197484692. Posteriormente se añadieron pruebas de borde mir_eval y un contrato aislado de la máscara vacía; no constituye una ejecución del motor privado ni demuestra su integración. La compuerta de conteos no comprueba que las identidades de las notas acertadas se conserven: eso requiere evidencia adicional antes de aceptar.

## Fase 3 — 2026-12-03 UTC · inferencia real

- PASS de ejecución: Basic Pitch 0.4.0 ONNX, CPU Linux x86-64, Python 3.12 y onnxruntime 1.32.0; voz real `vocadito_10`, 9,10 s, WAV SHA-256 `0978bde1c130ae26a9cfcd90012f12fdaf9877bbe45cf21c5237ba7ac9b8703b`, modelo `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. Emitió 28 eventos; ZIP íntegro y 28 notas MIDI. Inferencia 13,36 s en primera ejecución, incluye carga/JIT; no es perfil estable. No sobrescribe salida existente.
- Referencia: [vocadito v3](https://doi.org/10.5281/zenodo.5578807), Bittner, Pasalo, Bosch, Meseguer Brocal y Rubinstein, CC BY 4.0; ZIP oficial verificado por MD5 publicado `dea40fd18f14d899643c4ba221b33a46`, WAV idéntico al de pruebas del repositorio de Basic Pitch. No es reserva independiente. Dos anotadores separados, frecuencias originales en Hz, mir_eval 0.8.2, 50 centésimas/50 ms y tolerancia de final MIREX: A1 inicio 10/18/25 TP/FP/FN (F1 31,75 %), completa 8/20/27 (25,40 %); A2 inicio 9/19/18 (32,73 %), completa 7/21/20 (25,45 %). El final anotado es acústico, no Note Off. No extrapolar al banco electrónico ni interpretar como resultado del consenso.
- PASS control sintético: dos segundos de silencio, 0 eventos. Tiempo de inferencia 1,89 s y pico de proceso 306900 KiB en ensayo separado; no comparable con la grabación vocal.
- PASS 20 pruebas unitarias locales, que incluyen WAV inválido/truncado. No sobrescritura y lectura JSON/MIDI verificadas por separado.
- SKIPPED: Dettato, v2.77, comparación híbrida, polifonía, mezcla bajo/percusión, canciones completas, banco independiente y no regresión musical. No se ha medido RAM de la grabación vocal. `unshare -n` fue rechazado por el entorno; no se certifica offline a nivel de red. Dependencias ONNX instaladas con `--no-deps` por incompatibilidad declarada de TensorFlow en Python 3.12, ver RUN-ONNX.md.

### Dettato y combinación

- PASS ejecución real Dettato 2.0.1 CPU, el mismo WAV, 27 eventos vocales. Cuatro pesos y cuatro configuraciones locales fijados por revisiones y SHA-256 en `DETTATO-MANIFEST.json`. Pipeline: 55,20 s incluida carga. Una ejecución separada, con sockets Python bloqueados, 45,18 s y pico 1.588.988 KiB; no certifica bloqueo de red nativo.
- Anotación A1: inicio 13/14/22 TP/FP/FN (F1 41,94 %), completa 9/18/26 (29,03 %). A2: inicio 14/13/13 (51,85 %), completa 10/17/17 (37,04 %). Misma comparación y límites que Basic Pitch. No indica generalización ni mejora híbrida.
- PASS combinación de ambas salidas: 41 abstenciones, cero propuestas aceptadas, CSV/JSON/MIDI de Basic Pitch idénticos byte a byte; los dos archivos originales se conservan. Es una ruta de referencia con análisis de desacuerdos, no consenso validado. CI de la fase anterior: 47217336479 PASS.
- PASS 21 pruebas locales ligeras; CI del último cambio pendiente. `eval_vocadito.py` excluye percusión para la comparación melódica.

## Fase 4 — 2026-12-03 UTC

- **PASS ejecución, no aceptación:** mezcla propia sintética con FluidSynth, TimGM6mb GPL-2, bajo, lead, acorde PAD y bombo, 27 notas melódicas programadas. Referencia: ataques y MIDI Note Off programados; no referencia de fin audible. WAV SHA-256 `c364d12a2f83fc39fb838cfd605753df1b7ff14d1ae9800f6250060657966163`; referencia `942e2bdc234ad283b0790916b050be371132e398d7e5db6d857355329fb5bac6`; SoundFont `c5378b62028c920cb11e4803327983fee2f2cdff5dc89c708e39da417e51c854`. No se publican audio ni SoundFont. Datos y generador en `BENCHMARK-RESULTS.json` y `generate_development_audio.py`.
- Basic Pitch: inicio 24/23/3 TP/FP/FN, completas 3/44/24; Dettato: 26/0/1 y 24/2/3. El híbrido mantuvo Basic Pitch exactamente, 49 abstenciones, 0 propuestas: mismos conteos que Basic Pitch. Conteos contrastados con mir_eval 0.8.2. Tiempos 2,95 s y 33,02 s incluyendo carga, procesos concurrentes: no una comparación fiable de rendimiento. RAM por motor en este ensayo **SKIPPED**. Los resultados son de una mezcla sintética de desarrollo y no prueban rendimiento en canciones electrónicas reales ni ventaja híbrida.
- **FAIL paridad por bloques:** WAV de 70,59 s creado concatenando 13 copias del mismo clip sintético; no es una canción natural continua. Comparación con ejecución entera Basic Pitch, máximo uno a uno: 555 coincidencias de inicio, 7 solo por bloques, 14 solo en entero; con finales 546, 16 y 23. Tiempos 3,38 s por bloques y 3,29 s completo; picos 305.712 y 323.084 KiB respectivamente, procesos distintos. No son medidas de perfiles ni demuestran ausencia de regresión. `blocks.py` es experimental y no se integra por defecto. Continuidad en bordes y reataques requieren evaluación real.
- **PASS pruebas sintéticas:** exportación MIDI multipista, programa GM declarado, canal de percusión, velocidad y Note Off, reimportación y procedencia; inspección del ZIP y copia aislada de ensayo con rechazo de ruta insegura y sobrescritura; protección por identidad de nota; propiedad de bloques y errores. La función de candidato solo admite fixture sintético, no el maestro real. 29 pruebas ligeras locales PASS.
- **BLOCKED:** ZIP y estructura del maestro v2.77, integración auténtica y rollback verificable, calibración acreditada, reserva de canciones reales independiente y evaluación electrónica con material de referencia no comercial. `mshoxxDB` es CC BY-NC-SA 4.0; no se han importado sus datos ni inferido autorización para uso comercial. No se han ejecutado perfiles BALANCED/MAX como productos completos ni probado hardware. Las reglas de Dot rechazadas no se han activado.

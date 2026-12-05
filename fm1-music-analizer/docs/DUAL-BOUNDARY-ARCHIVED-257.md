# DUAL-BOUNDARY-ARCHIVED-257 | Un eco supera todas las guardas de 232

05/12/2026 · Fase 15D. **FAIL como selector; PASS en reproducción del control.** El resultado de desarrollo Tectonic (+8/−0, sin nuevos FP en su ámbito) se conserva. Fuera de ese banco, 232 propone una nota falsa en un arpegiador con eco y una coincidencia útil sobre una referencia parcial de bajo seco. Mantener `confidence:null` y `BLOCKED_FOR_SELECTION`. No recalibrar 232 sobre estos casos.

## Protocolo congelado

Cribado retrospectivo fijado antes de ejecutar el cruce 232, sobre cinco realizaciones históricas que no se usaron para ajustar 232. No se escogieron por reacción a la regla. No constituyen una reserva prospectiva de canciones completas. Se congelaron PCM, WAV, traza stock y referencia por SHA-256; ningún evento de referencia entró en la generación de propuestas. Se reejecutó Basic Pitch en los cinco WAV y se usó la traza Dettato stock archivada ligada al mismo WAV. El evaluador solo abrió referencias tras sellar la lista de propuestas.

Se mantuvieron igualdad de altura, ±25 ms de ataque, ±50 ms de fin, coincidencia única recíproca, intervalos válidos y vetos de colisión con GROUPED y entre propuestas de la misma altura (inicio ≤50 ms o solape >20 ms). Solo se estudian bajas por puntuación, sin vetos por ventana; se propone el intervalo RAW, nunca el del testigo BP. El plan exigía ≥1 completa recuperada, ninguna identidad perdida y cero FP nuevos en negativos con referencia exhaustiva. La coincidencia entre motores no es una corroboración acústica independiente.

Entradas: [Bass House Template de o / _T_R_O_N_](https://lmms.io/lsp/17600), cadena seca 176 y CC BY de versión no especificada; [Angry bass de AlejanDrop](https://lmms.io/lsp/24758), segunda ventana seca B de 145 y CC BY no especificada; [InnerRecreation de Settel](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Settel-InnerRecreation.mmpz), [Artistic 2.0](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT#L53-L55), coro C, arpegio seco L y el mismo arpegio con eco filtrado E, de 112. Se excluyeron airstream_crater (muestras faltantes), DDA02 (alineación no acreditada) y Freedom (PCM no determinista), antes del cruce. Las variantes históricas de Settel no son cadenas de productores distintos.

| Realización | Bajas por puntuación / dentro del WAV | Coincidencia de ambos límites y recíproca | Propuestas | Global del ámbito |
|---|---:|---:|---:|---|
| Bass House, seco | 5 / 5 | 1 | 1 | Parcial: coincidencias completas 8→9 de 16 bandas dominantes corroboradas. +1/−0 en ese eje |
| Angry bass, B | 7 / 7 | 0 | 0 | Sin exposición a la guarda final |
| Settel, coro seco | 0 / 0 | 0 | 0 | 7/1/2 → igual en nota completa |
| Settel, arpegio seco | 0 / 0 | 0 | 0 | 32/0/0 → igual |
| Settel, arpegio con eco | 2 / 1 | 1 | 1 | **32/0/0 → 32/1/0**, tanto ataque como nota completa |

El añadido de Settel queda fuera de las 32 identidades de comando. Conserva todos los aciertos, pero reduce precisión de 100 % a **96,97 %** y F1 de 100 % a **98,46 %**; sensibilidad 100 % en este control. El efecto se reconstruyó **bit a bit**: eco de 10.452 muestras (≈237 ms), cruce estéreo, paso bajo Butterworth de orden 2 a 750 Hz, ganancia 0,53. Al quitar el efecto desaparece la falsa propuesta manteniendo exactamente las mismas referencias. La geometría falsa es compatible con la copia retardada de la nota anterior (errores de 30,51 ms en ataque y 28,42 ms en final frente a su comando desplazado), no con una nota nueva. No se infiere que todo evento con ese retardo sea un eco ni que el final acústico coincida con el comando. El control es una realización derivada, no la mezcla original.

La propuesta Bass House coincide en ataque y duración con un comando en el eje de **banda dominante**; no demuestra que esa banda sea la fundamental, ni permite computar precisión, FP globales o atribución instrumental de la voz. No compensa el falso positivo de Settel. Tampoco una abstención en coro o subgrave acredita recuperación.

## Transferencia y reproducción

**No incorporar 232 como selector.** Usar Settel L/E como QA de coincidencia falsa que sí supera todas las guardas, no como ajuste de umbrales. Un futuro proponente necesita un testigo que distinga contribución de fuente y efecto; si no está presente en las entradas reales, abstención. Rollback: descartar la lista diagnóstica y conservar GROUPED intacto.

Geometría de origen IEEE float32 estéreo 44,1 kHz. Basic Pitch 0.4.0 Apache-2.0, ONNX Runtime 1.20.1, NumPy 2.2.6, CPU x86-64 2/1 hilos, plegado estéreo por media y resample_poly 1:2. Padding inicial 30·256/2 muestras, ventanas 43.844 con hop 36.164, lote por realización, decoder stock .5/.3/mín.11; hashes del PCM mono y del tensor de ventanas en el manifiesto. Dettato 2.0.1/Torch 2.7.1 CPU, pesos locales fijados por sus manifiestos; versiones y recetas históricas en 112, 145 y 176. El cruce tardó <2 ms/realización, inferencia BP tras carga 0,12–0,32 s, RSS máximo 300,2 MiB medido en x86-64. Repetimos Dettato en ambos brazos con propuestas: coincidencia exacta en RAW, REPAIR, GROUPED, tokens y pistas stock; 30,78 s / 1.459 MiB para Bass House y 51,53 s / 1.539 MiB para Settel E. No extrapolar a Raspberry Pi.

[Manifiesto y métricas agregadas](DUAL-BOUNDARY-ARCHIVED-EVIDENCE-257.json), SHA-256 `813d5e5de3c03193b732518c806546c05a196050088df9928c6e4fe75e564b63`. No contiene eventos, audio, MIDI, proyectos, pesos ni parches privados. PR #119 se mantiene en borrador, publicada en `07e24fb`; [Hybrid QA](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47537004489) en verde, fuera de esta prueba musical. No se modificaron Codex ni el maestro.

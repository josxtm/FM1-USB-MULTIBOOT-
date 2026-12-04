# OPL2-PERIOD-ATTRIBUTION-123 · altura despachada y periodo acústico no son lo mismo

**2026-12-04 · PASS causal para un patch OPL2 con esta configuración · SKIPPED corrector.** Misma fuente y autor que [122](MONODREAM-OPL2-PAIRED-122.md); no es otra reserva. Ningún WAV original, referencia MIDI, salida stock, preset del usuario ni rama de ingeniería se cambió.

## Qué se comprobó

En la pista A de [chilling, de monodream](https://lmms.io/lsp/23543), el comando sale a la altura esperada. [LMMS InstrumentTrack](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/InstrumentTrack.cpp) conserva la tecla dado baseNote 57/masterPitch 0, y el [instrumento OPL2](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/opl2/opl2instrument.cpp) suma 12 al índice LMMS para su tabla afinada a 440 Hz en MIDI 69. No hubo error de despacho. Es un patch OPL2 de dos operadores con `fm=0` (conexión aditiva según el registro de algoritmo fijado); este ensayo no valida una cadena con FM activa. La voz tiene el multiplicador del operador 1 en 2 y onda seno absoluto (2) en operador 2, multiplicador 1. La hipótesis es que ambas fuentes pueden aportar energía con periodo de octava. No se afirma que cualquier ajuste de un sintetizador OPL2 produzca esto ni que se haya identificado un preset fuera del proyecto.

## Ensayo reproducible

1. Congelar el WAV A y las etiquetas de comando originales según 122. Protocolo causal separado SHA-256 `cedc8d1de5bec7e0f44b5f0e098617f3dff465a0c778cf586d92d2dbd4cbf747`. No usar salidas de transcriptores para elegir la altura del sonido.
2. En copias del render, M solo cambia `op1_mul: 2 → 1`; W solo cambia `op2_waveform: 2 → 0` (seno absoluto a seno ordinario); Z cambia ambos. Todo lo demás se deja fijo, incluida la altura comandada. Dos renders exactos en PCM por brazo. Se conservó una salida W con terminación abortada `QThread: Destroyed while thread is still running` como error, no como render aceptado; se repitió el brazo en dos ejecuciones correctas nuevas con HOME aislado, misma receta y sin elegir por puntuación.
3. En 40 comandos completamente contenidos, dos Hann de 35 ms centrados a +55/+103 ms de su inicio, comparar picos en ±4 % alrededor de f y 2f. Exigir que una banda sea ≥8× la otra en ambos centros y correlación ≥0,75 al periodo de la banda elegida. No cubrir con relleno la nota truncada en el extremo de clip. Esto da **altura periódica corroborada**, no orden de osciladores de una muestra desconocida, final acústico ni Note Off observado.
4. Mantener campos separados `command_pitch` y `corroborated_periodic_pitch`, con abstención para bandas en conflicto. La pista seca A es el testigo de la altura de su fuente; en K no estimar altura acústica global ni convertir el golpe de bombo en nota tonal.

| Brazo | Comando corroborado en f | Banda 2f corroborada | Ambiguo por coexistencia |
|---|---:|---:|---:|
| A, original | 0 | 40 | 0 |
| M, solo multiplicador | 0 | 0 | 40 |
| W, solo forma de onda | 0 | 0 | 40 |
| Z, ambos controles | 40 | 0 | 0 |

En A la mediana de la razón de amplitudes de banda 2f/f fue 4.572,31 en las ventanas calificadas (correlación mínima 0,99996 al periodo de 2f). Z encontró la dirección opuesta, razón 2f/f 0,000175, correlación mínima 0,99982 al periodo f. Las ablaciones de un solo parámetro dejaron ambas bandas en competencia bajo estos umbrales; no son falsos positivos ni omisiones de un motor. El cambio combinado devuelve el soporte en f sin mover el comando: evidencia causal de que la forma de onda y el multiplicador, en conjunto, explican este caso, no de que cada uno aisladamente duplique todo el audio.

**Transferencia.** No activar una corrección de octava. Reportar por separado cuando se puntúa frecuencia periódica corroborada con tiempo de comando, y abstenerse del atributo de instrumento/preset fuera de la fuente conocida. Sin inferencia en las copias M/W/Z ni sustitución retrospectiva de referencias. [Manifiesto y SHA](MONODREAM-OPL2-PAIRED-122.json), Python/NumPy/SciPy y LMMS 1.2.2 (licencia del proyecto autor: Creative Commons (by), versión no especificada). No se redistribuyen WAV, proyecto, parámetros ajenos fuera de los cambios causales descritos ni modelos.

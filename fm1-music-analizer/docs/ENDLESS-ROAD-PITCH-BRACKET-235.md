# ENDLESS-ROAD-PITCH-BRACKET-235 · interpolación tímbrica por altura

**FAIL de mejora**: interpolar los perfiles armónicos de las dos alturas vecinas no mejoró la reconstrucción en las alturas retenidas. No se toca FMP2/FVS1, no se pasa a firmware ni se atribuye un preset.

Se usó únicamente el bajo seco exacto y preservado en [234](ENDLESS-ROAD-RESERVE-234.md), por Maxime/Mubstep, sintetizado por TripleOscillator. Gates de 150 ms, velocidad y panoramización constantes; extraer 290 ms, incluidos 140 ms tras el comando, sin incorporar la nota siguiente. El criterio estricto retiene alturas interiores que tienen al menos dos alturas distintas a cada lado; son **5 notas, repartidas en dos alturas**, y la muestra no permite generalizar. Se retuvo cada altura íntegra: el reconstructor no recibe amplitud, fase, envolvente ni muestras de las notas evaluadas.

## Contraste

- Proyectar los 16 primeros parciales nominales mediante mínimos cuadrados localizados (base seno/coseno y DC, Hann de ±33 ms, centros de 0 a 300 ms en rejilla de 15 ms). Extraer tabla de amplitudes de las otras alturas.
- Baseline: mediana de la curva de amplitudes por altura y luego mediana global excluyendo la de prueba. Variante: dos medianas correspondientes a las alturas vecinas estrictas e interpolación lineal en semitonos. Ambas sintetizan PCM con las mismas fases iniciales sintéticas, sin ajuste con el audio retenido. No simulan los osciladores de la máquina ni polífonos.
- Comparar PCM con análisis secundario: Hellinger cuadrada de la distribución espectral de parciales en ventanas Hann de 64 ms, FFT 4096 y bandas ±13,2 Hz; error absoluto RMS en dB por bloques de 15 ms, suelo de amplitud 0,0001. Menor es mejor. Criterio previo: mejor mediana y sin regresión por altura.

| Prueba estricta | Mediana de error espectral | Mediana de error de envolvente |
| --- | ---: | ---: |
| Perfil temporal global | 0,08516 | 5,504 dB |
| Interpolación entre alturas | 0,08648 | 5,567 dB |

Las dos alturas empeoran en ambas métricas bajo el criterio estricto. Como verificación exploratoria, ampliar a 13 notas con un solo vecino a cada lado tampoco mejora ambas medianas (0,08552 → 0,08586; 5,508 → 5,572 dB). No se relajan criterios ni se vuelve a ajustar. El ensayo no aísla si el error se debe al filtrado, a batidos, a la evolución de fase u otros efectos del parche. Una coincidencia espectral no identificaría síntesis FM ni recuperaría parámetros del preset original.

Repetición estricta con NumPy 2.3.5 y SciPy 1.17, un hilo BLAS, evidencia idéntica en dos procesos. Sonda de síntesis/puntuación ~0,12 s y RSS de proceso ~63,4 MiB en x86-64, no en Pi 4. SHA del plan `2b9e08f619755b6d4b688194d5f68a88bf8bd9e6f42f00531bee2a053bce556d`; controlador estricto `26951e1b1dc3b2c5ee09d9e7ae7226ee81f30f7b132fa5d389dfa01a1f9b329e`; [evidencia](ENDLESS-ROAD-PITCH-BRACKET-EVIDENCE-235.json) SHA `53a98a907647d2c8e5edf9ef9f13e00279b8fb859ec35fe008d11287d7ead193`. Se publican solo procedimiento y métricas agregadas. Rollback: mantener el formato y reproductor validados, no transferir esta interpolación como mejora. `confidence:null/BLOCKED_FOR_SELECTION`.

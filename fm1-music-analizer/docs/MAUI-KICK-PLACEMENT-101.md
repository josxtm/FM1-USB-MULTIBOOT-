# MAUI-KICK-PLACEMENT-101 | Bombo desplazado y reparador de Dettato

**PASS para el banco y la atribución por etapa. No se propone activar ningún corrector.** Una voz y un fragmento, no una certificación de sensibilidad en electrónica o sobre canciones comerciales. `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

¿Las pérdidas por mover el bombo aparecen en RAW, o las introduce la reparación? Como control positivo del reparador, buscar si retira falsos positivos del mismo bajo sin perder identidades correctas. Comparar además si un mismo patrón de bombo desplaza Basic Pitch y v2.77 de modo similar. Este es otro productor y otra forma de onda de percusión que Momo64; no es una repetición de ese banco.

Fuente: Alf42red, *Mauiwowi*, [proyecto incluido en LMMS 1.2.2](https://github.com/LMMS/lmms/blob/v1.2.2/data/projects/demos/Alf42red-Mauiwowi.mmpz), CC BY-SA según créditos del paquete (sin versión indicada). Dos compases iniciales `[0,384)` de 48 ticks por negra a 102 BPM; pista 1 ZynAddSubFx (bajo) y pista 7 AudioFileProcessor (bombo), numeración desde cero. Mantener notas, duraciones, velocidades, volumen y preset de las dos pistas; desviar cada una al bus directo sin FX y renderizar en proyectos separados, sin el acompañamiento original. Añadir 48 ticks de entrada y extraer 246.701 cuadros estéreo float32 a 44.100 Hz. Dos renders por pista, con PCM idéntico dentro de cada par. Las 13 referencias de comando y su altura de despacho se fijaron antes de inferir: para este Zyn, usar la clave XML con base 57/transposición 0, no la altura nominal LMMS. Los 13 picos dominantes iniciales del WAV aislado quedaron dentro de 9 cents de esa altura en ambos renders; no se aplicó cambio de octava a la salida de ningún motor. Validación en un montaje seco derivado de un proyecto musical, no la mezcla original.

Condiciones:
- **A:** bajo intacto.
- **AK:** A más bombo de la pista original en su posición original.
- **AS:** A más exactamente el mismo bombo retrasado 2.867 muestras (+65,01 ms).
- **K y KS:** esos mismos bombos, sin voz ni referencias tonales.

La extensión admite toda la capa de bombo en ambos casos; desplazamiento exacto con ceros, sin envolver muestras activas, misma energía y pico, sin normalización ni recorte. Cada mezcla se recalculó como la suma exacta en float32. Sobre los primeros 70 ms de cada comando, mediana bombo/bajo en RMS −3,73 dB (AK) y −13,69 dB (AS); proyección local sobre los armónicos 1–4, −5,32 y −62,45 dB. Es una medición en pistas separadas, no un clasificador ni una explicación completa de la respuesta del modelo.

## Método y resultados

Mismas entradas para Dettato 2.0.1 CPU, Basic Pitch 0.4.0/ONNX Runtime 1.20.1 y v2.77; sin que los algoritmos accedan a referencias. Para comparar, tono exacto, ±50 ms al ataque, final dentro de máx(50 ms, 20 % de duración) de la referencia de comando, cardinalidad verificada con mir_eval 0.8.2. Los fines puntuados no son el final audible y no prueban recuperar MIDI Note Off de una mezcla desconocida. El alcance es transcripción tonal, no reconocimiento de percusión o instrumentos.

Dettato usa la transformación stock de cada etapa; el observador copia candidatos antes del veto y decisiones después del veto sin cambiarlos, y se verifica que reaplicar el reparador sobre su propia tabla devuelve exactamente los eventos REPAIR. Mantener separado el índice de tabla cuantizada (4 decimales) del tiempo crudo. Los parámetros no se ajustaron usando este banco.

| Motor / etapa | A: ataque / completa (TP/FP/FN) | AK: ataque / completa | AS: ataque / completa |
|---|---|---|---|
| Dettato RAW | 13/1/0 · 13/1/0 | 13/0/0 · 13/0/0 | 13/1/0 · 13/1/0 |
| Dettato REPAIR y GROUPED | 13/0/0 · 13/0/0 | 13/0/0 · 13/0/0 | 13/1/0 · 13/1/0 |
| Basic Pitch | 10/7/3 · 4/13/9 | 10/6/3 · 4/12/9 | 6/10/7 · 4/12/9 |
| v2.77 | 1/8/12 · 1/8/12 | 2/6/11 · 1/7/12 | 1/5/12 · 1/5/12 |

En A, REPAIR eliminó un falso positivo de RAW con puntuación interna 0,295 (<0,4), sin pérdida de ninguna identidad. En AS, el único falso positivo tonal ya existía en RAW: de un solo comando en el bajo salieron dos eventos contiguos a la misma altura; el segundo apareció ~64 ms después del comando y no tenía un ataque de referencia propio. REPAIR conservó ambos (puntuaciones internas 0,822 y 0,531) y adelantó la segunda detección 25 ms, convirtiendo la contigüidad en solape. No causó ese falso positivo; tampoco lo eliminó. No se observó pérdida de ninguna de las 13 identidades correctas de Dettato en ninguna etapa ni posición del bombo. No se generaliza la resistencia a fuentes distintas.

En Basic Pitch, AK conservó las 10 identidades de ataque de A; AS perdió 4 de esas 10 y no añadió ninguna. Para nota completa, igualar recuento no significa igualar salida: los dos montajes con bombo ganaron una y perdieron una identidad respecto a A. La reducción del solapamiento en el ataque bajo la ventana de medida no aseguró mejores resultados. En v2.77, AK ganó un ataque y no perdió el previo, pero las tres condiciones conservaron una misma nota completa. No se propone combinar detecciones a partir de estos resultados.

## Reproducción y límites

Descargar [LMMS 1.2.2](https://github.com/LMMS/lmms/releases/tag/v1.2.2), revisión `94363be152f526edba4e884264d891f1361cf54b`, AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`. Extraer AppImage y desempaquetar MMPZ (longitud inicial de cuatro bytes seguida de zlib). Preparar las dos pistas con el protocolo anterior y renderizar con `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render TRACK.mmp -a -s 44100 -x 1 -o TRACK.wav`. Medir SHA del bloque PCM y no del RIFF que incluye la fecha del chunk PEAK. Plan privado congelado `863121c1592fa3f12e860b2311c270f0bc6352df83596dc45cd99d91c43ec477`; fuente MMPZ `d0eeb8ac8138124a68199375f3c8f2cd3fe1ac7ea2fc388e2b71dc6bd8b99bdf`. El manifiesto declara los hashes PCM completos, los recuentos y revisiones. Dettato y Basic Pitch tienen código Apache-2.0; los pesos no se redistribuyen. La prueba v2.77 es inferencia sobre copia autorizada, no ensayo nuevo en el registro privado de 89 ni integración STAB.

El siguiente ensayo debe separar el segundo evento verdadero, el segundo evento inventado y el falso positivo de otro pitch, con controles de percusión y fuentes independientes. Una coincidencia de altura o dos intervalos contiguos no justifican ni fusionar ni preservar por defecto; ningún resultado de esta ficha autoriza sustituir GROUPED por RAW ni son un umbral de selección.

En los controles K y KS sin voz, Dettato y v2.77 no emitieron notas, y Basic Pitch emitió una en cada uno. Al repetir AS con el método stock sin instrumentación, cada evento, orden y tiempo de RAW, REPAIR y GROUPED coincide exactamente con la ejecución observada (salida tonal; no se evaluó MIDI ni clasificación GM). En el lote concurrente de A/AK/AS: Dettato 56,45–57,23 s y ~1.519 MiB RSS, Basic Pitch 0,46–0,53 s y ~210 MiB, v2.77 7,49–7,94 s y hasta 486 MiB. No son mediciones aisladas de latencia de producto.

# MOMO-ALTERNATE-DURATION-226: no hay recuperación adicional demostrada

**FAIL como testigo complementario. PASS para reproducir los recuentos Dettato.** En el tramo corto 1-AB y 1-ABK, YourMT3+ no aporta ninguna identidad correcta adicional de altura/inicio ni de nota completa respecto de Dettato GROUPED. Los resultados pertenecen a un solo productor y dos ventanas controladas, no a otra reserva.

## Hipótesis y protocolo

¿Aporta un transcriptor secuencial un final acertado que falta en Dettato, sin usar como entrada el bombo aislado ni la referencia de comando? Entradas [224](MOMO-PCM-REPRODUCTION-224.md), mismos WAV de las realizaciones congeladas, misma ganancia. Fijados antes de inferir: YourMT3+ en 0-A/AK y 1-A/AK, 1-AB/ABK; Dettato independiente en 1-AB/ABK. Referencias de pitch despachado por Zyn, no transposición global. Inicio ±50 ms, fin ±máx(50 ms, 20 % del gate), altura exacta, emparejamiento uno a uno por `mir_eval 0.8.2`, sin ambigüedad de candidatos con las tolerancias evaluadas. No se puntúa el final acústico. Todas las emisiones **tonales** entran en TP/FP/FN; la percusión de cada motor se registra aparte, sin usar un código de batería como altura de bajo. No se reevalúan los resultados antiguos de BP o v2.77.

## Resultado comparativo

| Entrada | YourMT3+ inicio | YourMT3+ completa | Dettato GROUPED inicio | Dettato GROUPED completa |
|---|---:|---:|---:|---:|
| 0-A | 19/20/11 | 18/21/12 | No reejecutado | No reejecutado |
| 0-AK | 23/14/7 | 20/17/10 | No reejecutado | No reejecutado |
| 1-A | 16/15/0 | 16/15/0 | No reejecutado | No reejecutado |
| 1-AK | 9/7/7 | 8/8/8 | No reejecutado | No reejecutado |
| 1-AB | 21/33/7 | 20/34/8 | 28/1/0 | 27/2/1 |
| 1-ABK | 9/3/19 | 6/6/22 | 28/1/0 | 27/2/1 |

Celdas en TP/FP/FN. En las dos mezclas cortas coinciden también los recuentos RAW/REPAIR/GROUPED. Las 20 y 6 notas completas acertadas por YourMT3+ están entre las acertadas por Dettato; no se recupera la omitida en ninguna condición. En A→AK del tramo largo, YourMT3+ gana tres identidades completas pero pierde una; en el corto pierde ocho y no gana ninguna. No compensar pérdidas por mejora agregada, ni escoger un motor por condición retrospectivamente. En el tramo corto 1-AB/ABK Dettato etiqueta con programa GM80 las 29 emisiones tonales de ambas capas. YourMT3+ cambia la distribución de programas al añadir K; ninguna etiqueta demuestra sintetizador, rol ni identidad de preset.

## Reproducción y coste

Sobre PCM original estéreo a 44,1 kHz, promedio mono float32; Dettato 2.0.1 con `Audio.at(16000)`, Torch 2.7.1 CPU, dos hilos. Modelo YourMT3+ y licencias según el [corte 215](FOUR-GATED-ATTACKS-213-215.md); promedio mono y `resample_poly(160,441)` al modelo fijado, CPU con tres hilos, Transformers 5.13.1. No se redistribuyen pesos o material del compositor. Controles calculados de lecturas WAV y hashes reales; SHA por PCM interno, recursos, precisión, sensibilidad y F1 en [evidencia 226](MOMO-ALTERNATE-DURATION-EVIDENCE-226.json), SHA-256 `64f6982f0867582b260e54f5f13aba3f1ac47b5b460b968f9f79a109af165a4f`. Plan previo SHA `eb663ac42e249910f590a2bc250b255e110de24c7b22103f056e657bdebf718e`. Carga Dettato 1,69 s; 50,34–51,26 s por mezcla, pico 1.589 MiB. Carga YourMT3+ 6,66 s; 1,20–2,47 s por archivo, pico 811 MiB. Procesos concurrentes parcialmente; resultados x86_64, no predicción de rendimiento Pi.

Siguiente: conservar el baseline y dirigir las pruebas a candidatos con evidencia observable no resuelta, no a sustituir Dettato por este transcriptor ni sumar sus salidas. Rollback: ninguno, los motores y archivos originales no se modificaron. `confidence:null/BLOCKED_FOR_SELECTION`.

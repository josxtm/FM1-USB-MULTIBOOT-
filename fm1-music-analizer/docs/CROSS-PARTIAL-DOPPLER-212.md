# CROSS-PARTIAL-DOPPLER-212 · trayectoria en parciales no usados en el ajuste

05/12/2026 · Auditoría 022. **FAIL como testigo de una voz o selector.** No se habilita un corrector ni se altera la rama de Codex o el maestro. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

En una voz con modulación de altura, la trayectoria instantánea de frecuencia relativa medida en dos parciales podría predecir la de otros dos parciales no usados para estimarla. A diferencia del barrido de bombo 210, esta prueba no supone una forma fija para la percusión: mide movimiento en grupos espectrales disjuntos a partir del **mismo PCM**. La hipótesis es falsable dentro de un dominio con parciales visibles; no equivale por sí misma a identificar un instrumento.

- Entrada: audio original y candidato RAW; mono a 8 kHz, MIDI 32–67. Ventanas Hann de 36 ms, 24 centros desde +50 ms cada 12 ms del ataque RAW, candidato con ≥360 ms de soporte. Proyectar h1–h4 en banda compleja nominal; amplitud percentil 10 ≥0,001 FS en cada parcial. Derivar frecuencia por giro de fase y convertir a cents relativos al múltiplo nominal. Abstenerse con |cents| >45 o desacuerdo RMS >6 cents dentro de cualquiera de los pares h1/h2 o h3/h4.
- **Predicción fuera de banda:** centrar por separado ambos pares y tomar media de frecuencias relativas de h1–h2 como predictor de h3–h4, sin reajustar fase, retardo ni pendiente para que encajen. Exigir movimiento del predictor ≥5 cents RMS, correlación ≥0,80 y RMS residual ≤0,50 del RMS de la trayectoria retenida. Por debajo de ese movimiento no hay observación útil. Salida: apoyo o un motivo de abstención; ninguna edición ni confianza.
- Banco congelado: 8×30 casos procedurales, seed 212733, y dos fragmentos históricos B0/B1 de NiftySardine con compresor y sus trazas originales RAW del corte 148. Estos clips provienen del bajo aislado y no demuestran separación en mezcla de la canción. Entradas y referencias no alteradas. Para pasar: cero atribuciones falsas en negativos difíciles y validación posterior en reserva por productor/cadena, no abierta si falla la primera puerta.
- Plan SHA `0519c1b5fd3397e0f95447b7744e767e0267a1369824725a7d3e777f8feede27`. Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0, BLAS un hilo. Controlador local SHA `d3de9302b43120da1e7cf03e767f271481bf2c1900434ccb7cf4cef95f4011ad`. Solo se distribuyen alcance, parámetros y métricas sintéticas/agregadas; no audio ni código de motores.

## Resultados

| Conjunto sintético (30 por fila) | Apoyados |
|---|---:|
| Trayectoria coherente | 30 |
| Coherente con ruido | 30 |
| Coherente y parcial débil | 8 |
| Movimientos opuestos | 0 |
| Frecuencias de modulación diferentes | 3 |
| Parciales retenidos estacionarios | 0 |
| Dos fuentes con movimiento compartido y fase/gain que igualan el positivo | 30 |
| Misma señal, atribución alternativa de la fuente | 30 |

TP/FP/FN de la **decisión sintética de atribuir una sola fuente**, no de nota completa: **68/63/22**; precisión 51,91 %, sensibilidad 75,56 %, F1 61,54 %, cobertura 54,58 %. De 90 negativos físicamente distinguibles, admite **3**. Los otros 60 son controles de no observabilidad (duplicados byte a byte de los positivos de las respectivas semillas). El movimiento compartido demuestra modulación común en esas líneas de señal, no un oscilador o instrumento único. Al tratarlo como criterio de origen, los admite incorrectamente.

Nifty en soporte: **0 propuestas en 8 candidatos RAW** (cuatro abstenciones por afinación y cuatro por desacuerdo intragrupo). No se abren reservas adicionales ni se estiman identidades recuperadas o perdidas; baseline intacto. Coste del lote: ~0,44 s / 103,5 MiB. No generalizar a otros productores ni repetir bajando el mínimo de movimiento o amplitud.

[Manifiesto 212](CROSS-PARTIAL-DOPPLER-EVIDENCE-212.json), SHA-256 `1a7ddd1d13dcab43d34835f794a1888fb2f470fdfbe9111237a18f128a619eb3`. Rollback: descartar diagnóstico opcional, conservar el original. Para otro intento hace falta un observable independiente de la fase/frecuencia instantánea (por ejemplo excitación de ataque distinta o identidad de fuente autenticada), o cambiar al rescate por causa del decodificador.

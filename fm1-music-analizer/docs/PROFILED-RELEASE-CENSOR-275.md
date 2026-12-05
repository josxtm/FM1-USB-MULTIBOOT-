# PROFILED-RELEASE-CENSOR-275 · Modelos rivales para el final acústico

**Fase 16C / Auditoría 031 · 5 diciembre 2026 UTC. FAIL para selección.** Nueva hipótesis: un final de soporte compacto solo puede corregirse si un modelo de release finito predice mejor la envolvente temporal retenida que la persistencia tonal o una cola exponencial. No basta una caída de amplitud, una pendiente de fase ni un umbral de silencio. Ningún corrector activado.

## Método y datos

- Entrada: PCM original, altura y límites del candidato de motor. Mono aritmético a 16 kHz, amplitud de f0 por demodulación en cuadratura con ventana Hann de 48 ms; tramas cada 10 ms entre −280 y +300 ms alrededor del final candidato, no antes de 80 ms tras ataque. Esta envolvente local no establece que cada contribución provenga del mismo instrumento. En el modelo se integra la respuesta ideal en la misma ventana para no confundir ensanchamiento con cola.
- Se enfrentan tres familias: constante, exponencial después de un tramo sostenido (τ 35/65/95/140/230 ms) y caída a cero después de sostén (40/70/100/130/160/190 ms, exponentes 0,5/1/2). Comienzos de release desde −240 ms respecto al borde candidato en pasos de 20 ms. Dos pliegues alternos de bloques contiguos de 20 ms: seleccionar en dos tercios, contraste en tercio no usado. Ajustar piso y escala no negativos, comparar error cuadrático normalizado. Exigir ganancia ≥0,004 frente al mejor nulo en ambos pliegues, coincidencia de ambos finales ≤40 ms, corrección de >30 y ≤160 ms, horizonte posterior de ≥60 ms y ausencia de persistencia/eco según el veto fijado. Sin aprendizaje a partir de las referencias. Las ventanas Hann adyacentes se solapan: los bloques retenidos comprueban predicción local, no son muestras acústicamente independientes ni una reserva de productor.
- Banco propio 60 pares candidato/realización: 12 por familia; compacta genuina, sostenida, exponencial, eco con copia retrasada 222 ms, y automatización de bus que reproduce exactamente el PCM de la compacta pero no el comando. Tres alturas 33/40/47, cuatro fases e interferencia tonal a cinco semitonos; límite inicial alterna ±75 ms en los controles. Criterio previo: ≥9/12 compactas dentro de ±30 ms y cero cambios ante sostenido, exponencial o eco que invade el intervalo.
- Segunda parte: rehechos Stanley y Xcalibur del [corte 268](DRY-GATE-RESERVE-PREFLIGHT-268.md) (LMMS 1.2.2, CC BY según las fichas). Coincidieron por SHA los **dos PCM** y los **dos archivos de 26 referencias causales** en total; derivadas secas, no mezclas completas. Se repitió Basic Pitch ONNX 0.4.0/ORT 1.20.1 en los PCM reglados. Sin usar señales de supresión ni referencias: candidatos y decisiones sellados primero, evaluación después. Stanley puntúa altura y tiempos exactos; Xcalibur, solo tiempos, por pluralidad de alturas de oscilador. Los relojes del soporte operativo y del comando no se mezclan.

## Resultado

| Control | Propuestas |
|---|---:|
| Compacto verdadero | 0/12 |
| Gemelo de automatización PCM idéntico | 0/12 |
| Sostenido | 0/12 |
| Exponencial | 0/12 |
| Eco / segundo tramo aparente | **2/12 espurias** |

Aunque el modelo compacto sin veto estima su final con mediana de +7,5 ms en los positivos, no se puede presentar esa cifra como recuperación: el margen sobre el mejor modelo nulo nunca alcanza el criterio en los doce, y el margen máximo de 0,00246 es menor de 0,004. El control de eco sí supera la guarda dos veces. Relajar la aceptación sin información independiente no resuelve esa inversión. Los gemelos no pueden aclarar cuál era el comando, aun si el final de soporte fuese observable.

Stanley: 7/7 candidatos se auditan; 0 cambios, cinco correcciones candidatas demasiado pequeñas o lejanas y dos sin ventaja frente al mejor nulo. Se conservan 6/1/14 TP/FP/FN de ataque, 0/7/20 de nota completa operativa y 5/2/15 de comando. Regla sin recuperación; seis ataques emparejados son una exposición positiva de duración, no un banco sin oportunidades. Xcalibur: única emisión insuficiente en f0 y no empareja ataque, sin cambios. No confundir abstención con acierto ni estos resultados secos con precisión en mezcla.

0,095 s y 86 MiB para ajuste de los 60 controles; 0,043 s y 94 MiB para ambos PCM y ocho candidatos, NumPy 2.3.5/SciPy 1.17.0, BLAS un hilo x86-64, no ARM64 físico. La inferencia BP previa y el render no están incluidos en esos tiempos. [Evidencia agregada, parámetros y hashes](PROFILED-RELEASE-CENSOR-EVIDENCE-275.json), SHA-256 `dd9eb2b939a3c5461e69fda8f1164e19a4e9b6b47a927a2b6b101ad70eecb360`. Plan congelado `47185b27886f1a91f7aed9fdc252c1edfd3b6f36a4aac028d3a11de5932c918c`. Solo pruebas y hashes; no se publica PCM/audio ni MIDI privado. Rollback no aplicable. `confidence:null/BLOCKED_FOR_SELECTION`. No repetir cambiando el umbral sobre los mismos negativos: hace falta evidencia independiente de que la energía posterior pertenece a la misma fuente.

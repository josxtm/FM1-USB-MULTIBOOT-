# 17E · Sensibilidad musical en Acid Techno WIP · Corte 311-DOTJAV

**Diagnóstico concluido. No se ensayó un corrector.** De las 75 omisiones de ataque finales, 51 no tienen un pico de la altura anotada que supere el umbral stock dentro de la ventana, 2 tienen pico pero carecen de nota RAW físicamente admisible y 22 pierden su identidad en REPAIR. GROUPED no añadió pérdidas de identidad respecto a REPAIR en el ámbito medido. `confidence:null` · `BLOCKED_FOR_SELECTION`.

[Protocolo previo](PROTOCOL-17E.md) · [Agregado con SHA y transiciones](METRICS-311-DOTJAV.json) · [Reproducción](README.md).

## Evidencia por etapa

Una pasada stock observada sin referencias, sobre el mismo WAV de [309](../phase17c-dotjav/RESULT-309-DOTJAV.md), mismos pesos y versiones. Repitió exactamente el SHA GROUPED de 309, incluidas las 105 emisiones de kit (no puntuadas). Los tiempos musicales y las referencias no se ajustaron. Trazas y mapas se sellaron antes de leer la referencia de 104 comandos graves y 48 melódicos. El reloj PCM de [310](../phase17d-dotjav/RESULT-310-DOTJAV.md) sigue como diagnóstico; no se usó para forzar ataques ni cambiar tiempos.

TP/FP/FN · **precisión / sensibilidad** contra comandos en la banda indicada. FP significa emisión sin pareja de comando en esta métrica, no evento acústico inexistente; «completa» incluye fin de comando, no fin audible.

| Banda | Etapa | Ataques | Notas completas |
| --- | --- | --- | --- |
| grave | RAW | 60/0/44 · 100.00 % / 57.69 % | 37/23/67 · 61.67 % / 35.58 % |
| grave | REPAIR | 39/0/65 · 100.00 % / 37.50 % | 29/10/75 · 74.36 % / 27.88 % |
| grave | GROUPED | 39/0/65 · 100.00 % / 37.50 % | 29/10/75 · 74.36 % / 27.88 % |
| melodico | RAW | 39/0/9 · 100.00 % / 81.25 % | 31/8/17 · 79.49 % / 64.58 % |
| melodico | REPAIR | 38/0/10 · 100.00 % / 79.17 % | 30/8/18 · 78.95 % / 62.50 % |
| melodico | GROUPED | 38/0/10 · 100.00 % / 79.17 % | 30/8/18 · 78.95 % / 62.50 % |

De RAW a REPAIR se perdieron **21 ataques y 8 notas completas graves**, y **1 ataque y 1 nota completa melódicos**, sin ganancias ciertas ni identidades ambiguas. Las 21 pérdidas graves de ataque corresponden a **descarte por puntuación** observado en los tokens; el caso melódico es una nota conservada cuyo fin reparado sale del WAV, por lo que queda fuera de soporte incluso para la métrica de ataque. REPAIR descartó 21 tokens globales, no insertó ninguno. GROUPED deduplicó dos emisiones en el censo global, pero no perdió ni ganó identidades admitidas. La precisión grave de nota completa aumenta de 61,67 % a 74,36 % mientras cae su sensibilidad de 35,58 % a 27,88 %: sustituir GROUPED por RAW sería un intercambio, no una victoria general.

## Por qué faltan los ataques

| Primera pérdida observable | Grave (65) | Melódica (10) |
| --- | ---: | ---: |
| Sin pico admitido de la altura en ±50 ms | 43 | 8 |
| Pico retenido, RAW con nota fuera de soporte físico | 1 | 1 |
| Descarte de REPAIR por puntuación | 21 | 0 |
| Fin de REPAIR fuera de soporte | 0 | 1 |

La reconstrucción del selector de picos coincidió con todos los inicios RAW, en ambos carriles. No apareció una omisión atribuida a NMS en este recorte. Para los casos sin pico admitido sí se observaron máximos locales subumbral en la ventana de centro de cuadro; su razón mediana frente al umbral stock del carril fue **0,041 grave / 0,011 melódica**. Son puntuaciones internas, no probabilidades de comando. Esto no demuestra ausencia de un ataque acústico.

| Factor descriptivo (puede solaparse con otros) | Grave omitidos/total con factor | Melódico omitidos/total con factor |
| --- | ---: | ---: |
| Reataque contiguo, misma altura y ≤120 ms entre ataques | 56/56 | 0/0 (no aplicable) |
| Gate ≤120 ms | 64/96 | 0/0 (no aplicable) |
| Solapamiento entre roles >20 ms | 49/88 | 10/48 |
| Cambio de altura contiguo | 0/24 | 1/31 |
| Otra altura solapada en el mismo rol >20 ms | 0/0 | 0/0 |

Los 56 reataques graves de esta definición son también gates cortos; no sumar ambos grupos ni atribuir causalidad separada. Los gates cortos sin ese reataque acumularon **8/40** omisiones. Los graves sin solapamiento entre roles omitieron 16/16, todos parte de los reataques cortos; no hay base para atribuir el fallo a la interferencia. En melodía, todo el tramo anotado se solapa con el otro rol, sin control interno. No hubo ataque RAW de otra altura de la misma banda a ±50 ms en las omisiones; esto no descarta otras fuentes u octavas. Las emisiones largas de igual altura son **compatibles con continuación o fusión** en 23 omisiones graves y 8 melódicas; no prueban que el modelo uniera dos eventos discretos. No se identificó un mínimo de duración del decoder como criterio de descarte: su código impone un mínimo al final de las notas decodificadas.

## Puerta de decisión: `BLOCKED_NO_NOVEL_SUPPORTED_MECHANISM`

El cuello de botella principal está antes de RAW, compatible con lo ya observado en [Acid 80](../DOT-TO-CODEX-HANDOFF.md#43-acid-lb302-80-reataques-del-mismo-tono-y-gates-cortos-en-una-producción-acid). Los descartes REPAIR son un segundo problema y no justifican recuperar todos los tokens por su cuenta: en este caso se ven correctos a posteriori y no hay testigo nuevo sin referencias que distinga reataque, sustain y eco. Estos datos tampoco justifican bajar el umbral. No repetir [DUAL-BOUNDARY](../DETTATO-DUAL-BOUNDARY-232.md), [BRACKET](../PHASE15D-TECTONIC-PRE-RAW-250-253.md), [RAW-HELDOUT-REATTACK](../RAW-HELDOUT-REATTACK-EVIDENCE-300.json) ni reconstruir por repetición. No hubo mecanismo nuevo, ganancias experimentales ni segunda evaluación.

Ocho pruebas sintéticas PASS; ejecución Linux x86-64 CPU, observador 72.95 s, MSI y CUDA no probados. First Light, Tectonic, ramas originales, CODEX JAV, PRACTICE y maestro se conservan; no publicar WAV, mapas, notas, pesos ni archivos privados.

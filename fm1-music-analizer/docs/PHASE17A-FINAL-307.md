# Fase 17A · Separación armónica competitiva en First Light · Corte 307

Ámbito: un único mecanismo experimental a partir de la mezcla PCM16 original. Baseline e insertos de [306](PHASE16O-FINAL-306.md), no otro banco. No es validación independiente ni una nueva versión de producto. `confidence:null` / `BLOCKED_FOR_SELECTION`.

Se recapturó Dettato GROUPED stock sobre la mezcla; la huella de las emisiones aplanadas coincide exactamente con 306. Se conservaron las fronteras entre grupos para asignar regiones tiempo-frecuencia según sus parciales candidatos; los grupos compiten y las celdas compartidas sin dominancia quedan en el residual. No entraron insertos, MIDI, etiquetas GM, nombre de instrumento ni pistas originales. Se congelaron [parámetros y criterios](phase17a/PROTOCOL.md) antes de inferir. Se sellaron estimaciones y transcripciones antes de recrear las referencias para la evaluación.

**Resultado:** +3,44 dB de SI-SDR para el bajo con respecto al inserto. Las 72 notas de bajo correctas ya se detectaban completas desde la mezcla stock: se conservaron todas, sin ganar identidades nuevas. No se generó una estimación melódica. **No se incorpora el separador.**

## Cobertura del separador

La regla admitió solo el objetivo grave. De los tres grupos tonales de mezcla, uno reúne 72 eventos graves y tiene aproximadamente 0,08 % de solapamiento temporal propio. Los otros dos reúnen respectivamente 228 y 45 eventos en la banda melódica, ambos con suficiente densidad, pero tienen 49,57 % y 99,73 % de solapamiento, por encima del 20 % fijado. El procedimiento abstuvo el objetivo melódico; no se trata de una detección fallida de ataques del motor y no se la contabiliza como cero aciertos. La mezcla original alcanzó 32/32 ataques y 21/32 completas de comando para ese objetivo. No se modificó la regla tras observarlo.

## Comparación

Altura exacta e inicio a ±50 ms, emparejamiento uno a uno. Nota completa de **comando** añade final en máx(50 ms, 20 % del intervalo); no certifica el final acústico. Los insertos con efectos se usan únicamente como contraste de referencia, no se presupone que sean sumandos de la mezcla. Bass y Lead son los dos objetivos anotados; percusión, acordes y demás voces no se certifican como fuentes separadas. Las emisiones sin pareja con ese objetivo no equivalen a falsos positivos globales de la mezcla. SI-SDR compara una realización alineada con el inserto sin ajustar retardo, con una sola ganancia, no acredita identidad de fuente ni compensa pérdidas musicales.


| Objetivo | Brazo | Ataques correctos | Completas de comando |
|---|---|---:|---:|
| Grave | Mix / Basic Pitch | 35/72 | 11/72 |
| Grave | Mix / Dettato | 72/72 | 72/72 |
| Grave | Inserto / Basic Pitch | 45/72 | 11/72 |
| Grave | Inserto / Dettato | 72/72 | 72/72 |
| Grave | Grupo en mezcla / Dettato | 72/72 | 72/72 |
| Grave | Estimación / Dettato | 72/72 | 72/72 |
| Melódico | Mix / Basic Pitch | 26/32 | 8/32 |
| Melódico | Mix / Dettato | 32/32 | 21/32 |
| Melódico | Inserto / Basic Pitch | 32/32 | 2/32 |
| Melódico | Inserto / Dettato | 32/32 | 32/32 |

## Identidades y semejanza de audio

| Objetivo | SI-SDR mezcla → estimación (Δ) | Ataques ganados/perdidos | Completas ganadas/perdidas | Sin pareja de ataque, grupo → estimación |
|---|---:|---:|---:|---:|
| Grave | +0.21 → +3.66 (+3.44 dB) | 0/0 | 0/0 | 0 → 0 |

- **Grave**: `NO_MUSICAL_GATE`. Aunque la mejora acústica supera +3 dB, el reanálisis produjo 102 eventos en la ruta tonal (72 en banda, 27 fuera de banda y 3 fuera de soporte) y 42 en la ruta de percusión, frente a cero en el inserto auténtico. Esas emisiones son un aviso de contaminación o artefactos, no evidencia suficiente para atribuirlas a uno u otro mecanismo. No se cuentan como aciertos graves ni se descartan de la captura.
- **Melódico**: `ABSTAIN_NO_GROUP`.

## Recursos y reproducibilidad

| Etapa | Segundos | RSS máxima proceso (MiB) |
|---|---:|---:|
| grave | 159.78 | 1723.3 |
| mix | 164.99 | 1706.0 |
| sep | 1.15 | 367.9 |

Capturas en Linux x86-64 CPU. La mezcla, el separador y el reanálisis del bajo se ejecutaron en etapas sucesivas; son mediciones de laboratorio, no del portátil. La adaptación y la prueba en el MSI físico **no se ejecutaron**.

[Protocolo y código](phase17a/) con siete pruebas, incluidos silencio, asignación competitiva, parcial compartido indistinguible y conservación del residual. El segundo pase del separador, con las mismas emisiones, reprodujo los SHA de la estimación y el residual; no es una segunda inferencia completa de Dettato. [Evidencia agregada](FIRST-LIGHT-ARMONICA-COMPETITIVA-EVIDENCE-307.json), SHA-256 `fbfedea0086d040ada8de899d06f52106aeebccd140398fd0dcc8b0b266f7e81`. No se publican audios, stems, MIDI, pesos ni notas individuales. Conservar transcripción stock, sin sustitución ni unión. Un corte; no se prueban otros mecanismos ni se ajustan umbrales sobre este resultado.

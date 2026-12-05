# Dettato: inserciones del mismo token y periodicidad en DDA02 · cortes 182–185

5 de diciembre de 2026 UTC. Fase 14 científica. QA de procedencia, **sin nuevo corrector**, `confidence:null` / `BLOCKED_FOR_SELECTION`. No se repitió inferencia ni se cambiaron referencias. El conjunto de trazas históricas es desarrollo, no reserva.

## 182 · DETTATO-TOKEN-SIBLING-AUDIT · PASS de QA

**Hipótesis.** El vínculo con el mismo token, incluso si hay dos eventos contiguos de la misma altura, no distingue una división errónea de un nuevo ataque real. Sobre trazas previas de Dettato 2.0.1, buscar una inserción GROUPED con candidato de slot único, salida `inserted` y una sola emisión retenida de la misma altura/grupo ligada al token RAW de origen. Fijado antes del censo: el final retenido debe adelantarse ≥40 ms, la diferencia de inicio RAW/retención debe ser ≤50 ms, el valor absoluto del hueco entre retención e inserción debe ser ≤50 ms y el inicio de la inserción debe estar dentro de RAW. Se usa el vínculo de ventana/token/slot, no el `raw_id` nulo de la fila exportada. Causas ausentes o múltiples se abstienen. El censo no produce cambios, TP ni FP.

| Trazas del inventario disponible | Cantidad |
|---|---:|
| Compatibles / omitidas por esquema | 38 / 3 |
| Emisiones agrupadas | 1.133 |
| Inserciones con vínculo único a candidato aceptado | 14 |
| De la misma altura que la nota RAW de origen | 5 |
| Pasan el filtro de geometría | 3 |

Una es el [falso corte de Jersey ya identificado](JERSEY-RAW-END-179-181.md); las dos nuevas oportunidades aparecen en [DDA02 de John Oestmann, CC0](https://johnoestmannmusic.com/dda02/). No son dos reataques genuinos certificados. El inventario contiene tratamientos pareados y notas relacionadas, no 38 observaciones independientes.

## 183–184 · Descarta el bounce como referencia y comprueba la pista solista

**183 · DDA02-BOUNCE-SIBLING-AUDIT · FAIL de admisión.** Congelado antes del cálculo: convertir anclas de las regiones de audio Ardour (282.240.000 superclocks/s) a frames a 48 kHz. Probar correlación normalizada estéreo por canal, sin DC, búsqueda ±2.400 muestras en tres repeticiones de ajuste no objetivo (segundos locales 0,6–1,2). Todos los picos deben ser ≥0,20 y coincidir con una tolerancia de dos muestras. El máximo de los seis fue 0,0252; en los objetivos ninguno superó 0,0218. La sesión archivada marca la pista de ese bounce como silenciada y otra pista como solista. La sesión y el WAV pueden representar estados diferentes: no se abre una validación de ataque con el bounce, ni se cambian UUID, ganancias o posiciones para forzar coincidencia.

**184 · DDA02-ACTIVE-ROUTE-COMMAND-CHECK · PASS de estructura / BLOCKED de equivalencia.** La ruta MIDI activa y marcada en solo tiene una región a origen, con Vitalium y REEV-R activos. A una velocidad constante de ≈57 negras/min, el rango de sesión predice 4.850.526,318 frames; el WAV publicado tiene 4.850.526. Esta concordancia confirma un reloj compatible, **no** que el WAV sea ese render. Mido 1.3.3: el archivo de la ruta solista (19.200 ticks por negra) contiene un solo comando completo; ambos objetivos caen durante su sostén, sin Note On ni Note Off a ±50 ms de los candidatos. No se postuló una transposición ni se usaron pistas no solistas como verdad de referencia. Sin render idéntico no puede declararse que la pista solista produzca ambos eventos, ni contar los dos como falsos positivos acústicos o como reataques de comando.

## 185 · DDA02-HELD-COMMAND-CARRIER · PASS de observación, no selector

**Prueba acústica.** En el [PCM original congelado en 117](BASELINE-OPPORTUNITY-CENSUS-117.md), medir el máximo coeficiente complejo alrededor de la altura 79 (21 frecuencias de −35 a +35 cents), RMS de las dos magnitudes de canal, Hann 40 ms/salto 4 ms. Ajustar el retardo únicamente con envolvente antes de 9,0 s, por correlación de Pearson y búsqueda de 0,45 a 1,20 s; medir la correlación posterior con el retardo fijo y sin usar la posición de las inserciones para ajustarlo.

**Resultado.** Período de 744 ms (r=0,802 en ajuste y r=0,9997 en el tramo posterior), frente a 735,600 ms entre inserciones (−8,400 ms respecto al período). Esto respalda repetición de la banda acústica incluso donde la sesión solista sostiene un único comando; no identifica si la causa es articulación generada por el sintetizador, modulación, delay u otro estado de render. El tramo posterior es sólo un control temporal dentro del mismo audio, no una reserva de productor. Para admitir una prueba de recuperación, se requiere una referencia causal de la fuente y, además, un positivo de reataque con la misma geometría. No borrar candidatos porque encajen en la periodicidad.

**Transferencia.** Conservar en el evaluador la distinción entre repetición acústica, ataque de evento y Note On comprobado. Negativo: bounce presente y alineación fallida; límite: comando de sesión que no se ha cotejado con un render exacto. No se promueve ninguna edición ni se alteran emisiones. [Manifiesto sanitizado](DETTATO-TOKEN-SIBLING-EVIDENCE-182-185.json), SHA-256 `8de2ec5cd873167dcdee074f9566adbe0c517bd155e980ed08143c405277856e`. NumPy 2.3.5 / SciPy 1.17.0; CPU, cada sonda ≈0,5–1,3 s con arranque, sin volver a ejecutar un motor. No incluye proyectos, MIDI, audio, pesos ni trazas crudas. Codex y maestro sin cambios.

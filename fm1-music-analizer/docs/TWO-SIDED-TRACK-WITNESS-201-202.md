# Fase 14 ampliada: testigo de pista y operaciones atómicas · 201–202

5 de diciembre de 2026 UTC, Auditoría 021. `confidence:null` / `BLOCKED_FOR_SELECTION`. Se mantiene el resultado histórico de [TWO-SIDED-CARRIER 173–175](DETTATO-TWO-SIDED-CARRIER-173-175.md): +3 notas completas, −0 identidades, +0 FP en Jersey XPS. Es desarrollo, no reserva. Esta variante **no es desplegable**.

## 201 · TWO-SIDED-TRACK-WITNESS: medir pistas reales, no inferirlas de la mezcla

**Hipótesis.** En un enrutamiento lineal conocido, un tap directo anterior a los efectos, el retorno y las otras pistas de **la misma ejecución** permiten distinguir una portadora de la fuente candidata de una copia sólo en el retorno o de otra fuente a la misma altura. El audio contrafactual, la desmezcla sin procedencia y un stem calculado por resta del propio bus no satisfacen ese contrato.

**Entradas y límites.** Candidato Dettato RAW con descarte por puntuación, sin usar la cuantía como confianza, e identidades stock. PCM mono finito de bus, directo, retorno y resto con mismo reloj y origen, procedencia comprobada externamente y hashes fijados. Si faltan pistas, su adición no reproduce el bus, la pista directa comparte una mezcla desconocida o el reloj no está demostrado, abstenerse. No basta con que coincidan hashes: eso no certifica que el tap preceda a los efectos.

**Algoritmo congelado.** 1) Aplicar 173/175 sin retocar al tap directo: MIDI 24–43, 0,58–1,85 s, análisis 4 kHz y proteger solapamientos/colisiones con stock. 2) Verificar residuo de la suma directa + retorno + resto ≤1e−5 FS de pico desde 330 ms antes hasta 330 ms después. 3) En ventanas Hann de 220 ms a inicio+170 ms, centro y final−170 ms, estimar el parcial objetivo del directo; exigir amplitud ≥0,002 FS y que supere 1,5 veces la suma de las amplitudes de retorno y resto en esa frecuencia. 4) A inicio−220/final+220 ms, usar ajuste de DC más seno/coseno y rival dominante (si difiere) para excluir continuación en el directo >2 % de amplitud interior. 5) Sólo emitir una propuesta separada; no cortar, borrar ni editar una fila stock. Las referencias intervienen después de acabar la inferencia experimental.

**Resultado en controles sintéticos congelados:** 600 casos, 40 por clase, semilla 201431. Los positivos incluyen un ataque real al que concurre otra fuente simultánea; dejarlo sin propuesta cuenta como FN.

| Proponente | TP | FP | FN | Precisión | Sensibilidad | F1 | Cobertura |
|---|---:|---:|---:|---:|---:|---:|---:|
| 175, bus único | 120 | 243 | 40 | 33,06 % | 75,00 % | 45,89 % | 60,50 % |
| 201, pistas declaradas | 120 | 56 | 40 | 68,18 % | 75,00 % | 71,43 % | 29,33 % |

El cambio gana las 40 detecciones positivas con fuente homófona fuera del gate y se abstiene en las 40 que antes se aceptaban con competidor simultáneo: **+40/−40 respecto a los aciertos del proponente 175**, no mejora de sensibilidad. Las salidas stock no se alteran. Rechaza 40/40 casos de eco con donante anterior, 40/40 retornos filtrados sin señal directa y 40/40 con toma desalineada. **Falla** en 16/40 continuidades del 2 % y en 40/40 adversarios donde el supuesto artefacto ya reside en el tap directo y todos los PCM son indistinguibles de un ataque genuino. Los hashes agregados de esa clase y del positivo directo son idénticos. No eliminar estos negativos de las métricas ni ajustar el 2 % después de la prueba. Sin reserva de productor/cadena con pistas simultáneas y routing verificados: **FAIL como selector, BLOCKED para integración**. XPS procesado y su render alternativo no constituyen ese par de taps. Coste del lote: 5,12 s (incluye 175), pico de proceso 85,52 MiB, sin inferencia Dettato. Python/NumPy 2.3.5/SciPy 1.17.0; plan y parámetros reproducibles en el informe y manifiesto, sin PCM ni código privado. [Manifiesto 201](TWO-SIDED-TRACK-WITNESS-QA-201.json), SHA-256 `3809324b757eb508758987d0000b9bb328a32f014d3e4ec0643c153abe59017a`.

## 202 · Operaciones atómicas: contrato de revisión, no regla musical

[Vectores QA 202](ATOMIC-RELATED-EDITS-QA-202.json), SHA-256 `ef133933f671437f58c3e1b12240f518b1f95d567174c61e281c7a1b7f6d9191`. Once casos sintéticos ejecutados contra el verificador de referencia, 11/11 conformes. **No ejecutados todavía contra el código de Codex**, y no se modifica su rama.

- Cada lote declara revisión inmutable, identificadores únicos, valores previos exactos, ventanas respaldadas y referencia a evidencia independiente por operación. La revisión de geometría recibe estas propuestas; no las construye. El indicador de evidencia del vector es un dato de prueba, no una confirmación productiva.
- Semántica: intervalos en frames `[inicio, fin)` no vacíos y dentro del soporte. Sustituir, insertar y retirar como una sola propuesta: un valor anterior obsoleto, operación incompleta, edición fuera del WAV o solapamiento nuevo en la misma pista/altura rechaza **el lote entero**. Se conserva el resto. Dos lotes con un destino común o geometrías incompatibles se abstienen ambos; un par que toca fin e inicio exactamente no colisiona. No cambiar canal/track para esconder solapamiento; exportación MIDI debe pasar además sus propias restricciones.
- El vector con extensión y retirada admite sólo la **previsualización**, no una escritura. En el caso de reataque candidato con la misma geometría, sin evidencia externa no se admite. La retirada nunca se justifica por compartir token RAW. La tabla distingue propuesta, previsualización, stock, y etiquetas que sólo irían al evaluador. Todo stock permanece intacto. Usar como QA de contrato para las interfaces de Codex, no como un coordinador nuevo.

## Restauración de finales: siguiente prueba que merece cálculo

[96](DETTATO-REPAIR-CAUSAL-96.md) distingue baja por puntuación y veto de frontera; [108](DETTATO-DISTINCT-HARMONIC-108.md) aporta sólo techo de restauración con referencias; [112](RESTORE-RAW-END-COHERENT-112.md) prueba que el rollback de todos los finales gana siete pero pierde dos identidades correctas; [153](NIFTY-REPAIR-COHORT-153.md) demuestra que la cohorte modifica al vecino en el mismo audio; [179–181](JERSEY-RAW-END-179-181.md) separa testigo de continuación y riesgo de solape de la inserción vecina. Hacer la próxima prueba sólo cuando haya evidencia independiente para **las dos** notas o una auténtica pareja de controles que distinga reparación beneficiosa de prolongación indebida. No repetir fase, energía, paneo o continuidad como prueba única; no exportar la elección oracular.

[Índice de sincronización](PHASE14-SCIENCE-TRANSFER-INDEX.md). No se tocó el maestro ni la rama de Codex; no se presentó una mejora de precisión general.

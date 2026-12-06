# LOOPCRAFT-BASS-CAUSAL-CLOCK-294

**Fase 16D · 6 de diciembre de 2026 UTC.** Seis intervenciones del bajo de First Light. Estima un reloj de efecto causal, no un final acústico puro o un Note Off inferido. Se separa expresamente un rastro que invade una nota vecina.

## Diseño

[Banco previo 292–293](LOOPCRAFT-FIRST-LIGHT-292-293.md), [fuente fijada](https://github.com/storytold/loopcraft/tree/fee5a3c42c7bf7a46cdf9516befbe07ae5b1ac20), MIT o Apache-2.0 para el proyecto/demo. Compilación con Rust 1.95.0 y lockfile original. Reproducción del WAV canónico y del ciclo guardar → recargar sin alterar la sesión. PCM16 estéreo 44,1 kHz sin normalizar; contraste render de mezcla y solo del inserto Bass. No se convierte el solo en stem aditivo, ni se borra el procesado de la fuente.

Se fijaron los seis primeros eventos de la pista Bass en la primera exposición del patrón (compases 4–8, contados desde cero). Para cada caso, cargar la demo original, ejecutar `note.remove` sobre el canal 5, patrón 2, índice 0–5, guardar una copia y renderizar en el modo original. El MIDI volvió a exportarse sin expandir. La misma edición quita tres repeticiones del evento en la canción; se evalúa únicamente antes de la segunda, sin contarlas como independientes. No se cambia otra nota, mezcla o efecto. Contraste de muestras en aritmética entera; fuera del ámbito de los comandos no se modifica la referencia.

Criterio fijo: residuo máximo de los canales >2 LSB en PCM16, prefijo exacto hasta 10 ms antes, inicio dentro de −10/+50 ms del comando y ≥100 ms sin nuevo residuo por encima del umbral antes de la segunda exposición. Si el residuo rebasa el inicio siguiente, queda solo como evidencia contextual. El final exclusivo de ese residuo no es una frontera perceptiva. Se conserva RMS máximo en bloques de 5 ms como observación, no como corrección ni selector.

## Resultados

El control de guardado y recarga conservó byte a byte la mezcla, el inserto solo y el MIDI del corte 292. También se reprodujo el WAV canónico desde dos cargas nuevas. El MIDI de cada intervención confirmó tres desapariciones del evento repetido y **cero cambios** en los otros eventos. Verificación con recompilación local; coincidieron los archivos de audio, no se presupuso que el binario reconstruido fuera idéntico.

| Resultado en primera exposición | Inserto Bass en solo | Mezcla nativa |
|---|---:|---:|
| Prefijo exacto y efecto causal acotado | 6/6 | 6/6 |
| Primer residuo por encima de 2 LSB | +4 a +5 muestras | +4 muestras |
| Último límite exclusivo respecto de Note Off de comando | +391,95 a +494,626 ms | +374,943 a +490,567 ms |
| Efecto más allá del siguiente ataque programado | 6/6 | 6/6 |
| Final acústico local admitido | 0/6 | 0/6 |

Un paso de 4–5 muestras equivale aquí a aproximadamente **0,09–0,11 ms**: buena correspondencia al reloj de comando dentro del alcance probado, no una medida perceptual ni una estimación del transcriptor. El contraste de las 12 señales externas no se interpreta como 12 casos independientes: son seis ediciones vistas en dos buses. El residuo tardío puede incluir respuesta a notas vecinas, estado del sintetizador, procesado de la fuente y el limitador de máster; no se atribuye de forma separada ni se llama cola audible de la nota borrada. El resultado previo de Basic Pitch se mantiene como comparación de comando, no se vuelven a etiquetar sus emisiones.

Coste x86-64: dos renders nuevos, un guardado/recarga y seis intervenciones en 34,476 s de pared (sin compilación); posproceso NumPy 2.3.5/Python 3.12.16: 0,995 s y 239.404 KiB RSS. No es una medición en Raspberry.

## Transferencia

- **PASS como testigo contextual de arranque** en estas seis primeras exposiciones de First Light; reproducir el control de prefijo y exportación MIDI-diff antes de reutilizar.
- **FAIL por aislamiento insuficiente** para proporcionar un borde acústico propio de la nota. No etiquetar ventanas de entrenamiento con el final de la diferencia. Una prueba posterior puede intervenir en la duración de comando preservando el ataque, aislar procesado de inserto y máster en ramas por separado, o usar una cadena nueva con espacio temporal suficiente; no cambiar el umbral sobre estos resultados.
- **Sin cambio de modelo, inferencia ni selector**. No integrar contrafactuales como entradas del detector. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback no aplica. [Evidencia agregada y hashes](LOOPCRAFT-BASS-CAUSAL-EVIDENCE-294.json), SHA-256 `12e5dec5a923d2ccf8e79ffbf02aa66c817e5603879f452840330bfa0bb9f2fb`.

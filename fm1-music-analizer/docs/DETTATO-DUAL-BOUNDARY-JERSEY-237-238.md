# Jersey 237–238 · El rescate por dos límites no se generaliza a este bajo

Fase 15B · 05/12/2026. **237: FAIL de recuperación en XPS. 238: FAIL de la hipótesis de que los tres ataques ya habían superado la puerta de ataque.** Se conserva el **PASS limitado a desarrollo** de [Tectonic 232](DETTATO-DUAL-BOUNDARY-232.md). Los cortes 237–238 son un contraste externo de archivo, con oportunidades positivas conocidas y productor distinto; no son una reserva nueva ni una evaluación general de Jersey Club. No hay corrector nuevo. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## 237 · Mismo algoritmo, cuatro realizaciones acreditadas

Congelé el protocolo antes de abrir propuestas: un éxito requería recuperar al menos una completa en XPS, sin perder identidades ni introducir FP en el ámbito puntuado. Se tomaron los renders A preservados de [179–181](JERSEY-RAW-END-179-181.md) y se recortaron exactamente los frames `[2094750,2646000)`: **12,5 s, 551.250 frames, estéreo flotante little-endian, 44.100 Hz**, sin cambios de ganancia o muestreo. Las huellas WAV y PCM coinciden en los cuatro casos con el manifiesto 171. Los dos motores quedan ligados al mismo WAV por la huella de las trazas. Para reconstruir la geometría, usar [Jersey 171](JERSEY-PATTERN-BUS-169-172.md) y, para los brazos P, el [kit 214](JERSEY-REPRODUCTION-KIT-214.md), no otro render de similares tiempos. [Fuente LMMS 23789](https://lmms.io/lsp/23789), ficha CC0. No se redistribuyen WAV, proyectos ni referencias por nota.

Se reproduce el pseudocódigo público de 232: solo tokens RAW con descarte por puntuación, sin veto de ventana, dentro del WAV, y una correspondencia recíproca única de Basic Pitch stock a igual altura, hasta 25 ms de ataque y 50 ms de final. Conserva GROUPED intacto y se abstiene ante los conflictos de ataque (≤50 ms) o solapamiento (>20 ms) de igual altura. No leer referencias en el proponente ni cruzar audios entre motores. Se puntúa después como en 171: diez alturas corroboradas y tiempos de **comando**, no de final audible; ataque ≤50 ms y completa con final dentro del mayor de 50 ms y el 20 % de la duración. Contar emisiones del ámbito temporal con inicio antes de 11,70 s, y no atribuir los demás eventos a esa fuente. En mezcla, un FP es una emisión no emparejada con esta referencia, no prueba de que todo lo restante sea espurio.

| Brazo | Descartes por puntuación | Fuera de soporte | Sin los dos límites BP | Propuestas | Baseline TP/FP/FN inicio; completa |
|---|---:|---:|---:|---:|---|
| XPS, bajo procesado | 8 | 2 | 6 | 0 | 0/8/10; 0/8/10 |
| XPM, bajo procesado + bombo | 0 | 0 | 0 | 0 | 10/64/0; 0/74/10 |
| XLS, bajo alternativo | 4 | 2 | 2 | 0 | 1/9/9; 1/9/9 |
| XLM, mezcla alternativa | 4 | 0 | 4 | 0 | 9/57/1; 1/65/9 |

**+0/−0 identidades, +0 FP, 0 de 16 descartes propuestos (0 % de cobertura total).** Precisión, sensibilidad y F1 no se mueven. En las **tres** completas que RAW acertaba y REPAIR descartó en XPS, BP sí emitió esa altura en algún lugar, pero ninguna emisión tenía el ataque dentro de 25 ms. La barrera de este caso está antes de la comparación de finales. Que XPM no proponga nada no valida el rechazo de percusión: ni siquiera tiene la categoría de descarte que necesita 232.

## 238 · ¿Puede obtenerse el segundo testigo desde el decodificador?

Inferencia nueva de Basic Pitch 0.4.0, ONNX Runtime 1.20.1 CPU, dos hilos intra y uno inter, NumPy 2.2.6. Media de los canales y resample_poly 1:2, ventanas de la geometría 171 (ocho por brazo) en un solo lote; modelo SHA-256 `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. Se verificó la huella del PCM de modelo 171 y todas las notas stock en orden. Se trazó el decodificador con activaciones copiadas; los frames, alturas, amplitudes y orden coinciden exactamente con la llamada no instrumentada. La evaluación lee las tres identidades después de capturar la inferencia. Modelo, trazador y hashes crudos de tensores están en la evidencia, sin publicar pesos ni activaciones.

| Sobre las 3 alturas de las oportunidades XPS | XPS, bajo | XPM, bajo + bombo |
|---|---:|---:|
| Pico neuronal de ataque ≥0,5 | 0 | 2 |
| Candidato tras inferir picos ≥0,5 | 0 | 2 |
| Al menos un frame tonal ≥0,3 junto al ataque | 0 | 1 |
| Aceptación del candidato de ataque | 0 | 2 |
| Descarte de ataque por mínimo de duración / por máscara | 0 / 0 | 0 / 0 |
| Nueva emisión Melodia con inicio en la zona | 0 | 0 |

Los resultados son iguales a ±25 y ±50 ms del ataque RAW, a altura exacta. La hipótesis de un descarte rescatable **después** de la puerta de ataque falla en XPS; los valores no se interpretan como probabilidad ni como ausencia acústica. XPM es un contraste con bombo acreditado por el ensayo causal de 171, no una corroboración de XPS disponible en producción: dos activaciones reaparecen con el contexto distinto, pero desaparece el tipo de descarte de Dettato exigido por 232. No cruzar XPS/XPM para crear artificialmente dos testigos. No inferir atribución de fuente a partir de ese contraste y no rebajar la duración mínima global.

## Reproducción, recursos y transferencia

- [237 · evidencia agregada](DETTATO-DUAL-BOUNDARY-JERSEY-EVIDENCE-237.json): SHA-256 `abef367b9d52d8ba1da9612ecb66ba297a066bb5bc130a38461a4c89eeae9230`; incluye plan congelado, huellas por realización y métricas. El proponente sobre trazas tarda ~0,45 ms sumando los cuatro brazos, sin cargar motores. Pico del proceso completo de evaluación ~95,3 MiB x86, incluye WAV y evaluador, mir_eval 0.8.2 (MIT).
- [238 · evidencia agregada](JERSEY-BP-RAW-DISAGREEMENT-EVIDENCE-238.json): SHA-256 `f29ba7e491acb018432598b20337dd52687560365af1636334441a9782a47587`; Basic Pitch código/modelo bajo Apache-2.0 según el paquete, ORT MIT. 0,34–0,48 s por 12,5 s, con traza y verificación, hasta 302,2 MiB de pico acumulado en el proceso x86. No es rendimiento de Raspberry Pi 4.
- **Reinferencia Dettato.** En XPS y XPM se repitió Dettato 2.0.1 con Torch CPU 2.7.1, dos hilos, y el observador fijado en 171 (`7a59fe0d197f59eab6d6f2efb32f47f801719a177226ff906f80fc22755f3d01`). Las trazas nuevas son idénticas a las archivadas excluyendo solo el registro de recursos (incluyen RAW, REPAIR, GROUPED, tokens, ventanas y salida musical). XPS: 15/8/8 emisiones, 72,46 s y 1.539 MiB; XPM: 79/80/80, 72,46 s y 1.687 MiB (pico acumulado en el mismo proceso x86). SHA-256 de las trazas canónicas no redistribuidas: `08ade6b494b1ed38af59fb74b88ac93fd75eef2571ac46e54d1befcd9862132b` y `95602cad08d19e7502e010d3aa8b46dbeb7b14b8e2b3aef9c92a3aab6480864c`, respectivamente.
- **Decisión y rollback:** sólo transferir el negativo como regresión diagnóstica, conservar el stock sin alta alternativa. La próxima hipótesis necesita un testigo que no exija una nota BP ya decodificada en XPS y que sobreviva a ecos, continuidad modulada, capas homófonas y controles de percusión, antes de recomendar implementación. No modificar rama Codex, PR ni maestro.

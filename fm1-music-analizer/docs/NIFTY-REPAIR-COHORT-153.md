# NIFTY-REPAIR-COHORT-153: sensibilidad del extremo al conjunto de notas

**Fase 14 · PASS de contraste causal del reparador · corrección SKIPPED.** Cambiar solo el conjunto de entradas a REPAIR separa el efecto del vecino del cambio en la onda del portador. El trasplante de una detección entre dos renders no es un algoritmo disponible para una mezcla desconocida.

## Método
- Mismos D0/B0 de [148](NIFTY-COMPRESS-CYCLE-148-150.md) y [151](NIFTY-COMPRESS-LOCALITY-151.md), NiftySardine, fuente CC BY de versión no especificada; exacta paridad del observador con los RAW, REPAIR, GROUPED, candidatos y emisiones stock archivados en los dos WAV. PyTorch 2.7.1+cpu, Dettato v2.0.1, CPU dos hilos, revisión y pesos fijados por [contrato previo](NIFTY-COMPRESS-CYCLE-EVIDENCE-148-150.json).
- Fijar salidas RAW y vectores de evidencia antes de ejecutar el reparador. En D0, retirar solo la nota anterior (p35) y su vector, o retirar solo p40 como negativo de otra ventana. En B0, comprobar que RAW carece de p35 y añadir únicamente el token y su vector exacto de D0. No recalcular características de las demás filas ni seleccionar desde MIDI. Compare el final REPAIR de la nota vecina p34 con ataque a ≤50 ms del RAW seco y coincidencia única dentro del WAV. Mantener filtrado y umbrales stock. No ejecutar el agrupador sobre los contrafactuales.
- Si el extremo se desplaza ≥50 ms en este contraste se considera un efecto temporal sustantivo, no una nueva identidad correcta. Los eventos usan ventanas de 8 s según la implementación. La evidencia del trasplante es de otro render: la intervención no distingue el peso del token del de su vector acústico.

## Resultado

| Condición de entrada a REPAIR | Variación de final p34 vs D0 | Delta vs misma onda | Emisiones p35 |
|---|---:|---:|---:|
| D0 original | +0.0 ms | +0.0 ms | 1 |
| D0 sin p35 | +241.4 ms | +241.4 ms | 0 |
| D0 sin p40 del tramo anterior | +0.0 ms | +0.0 ms | 1 |
| B0 original | +247.6 ms | +0.0 ms | 0 |
| B0 con p35 de D0 | +1.1 ms | -246.5 ms | 1 |

En D0, retirar solo p35 reproduce la extensión de B0 con 6.2 ms de diferencia; retirar p40 en la ventana anterior no produce una extensión sustantiva. La ausencia de ese paquete de entrada a REPAIR basta en este contraste, incluso sin cambiar la onda.
Al aportar el paquete de p35 desde D0 a B0, el extremo cambia -246.5 ms sobre la misma onda; el residuo respecto a D0 es +1.1 ms. No es una recuperación autónoma: ese paquete procede de un control emparejado.

El audio queda fijo dentro de cada bloque al cambiar solo la cohorte vista por REPAIR. La magnitud se interpreta únicamente para ese ejemplo. El destino no puede inferir un p35 válido a partir de este resultado; no se repone un token en producción y no se cambia el extremo automáticamente. Sin métricas F1 ni una reserva científica nueva para el trasplante. Siguiente criterio: contrastar el mismo protocolo en otros productores con correcciones REPAIR válidas y límites donde resulte imposible recuperar la evidencia de una nota.

[Manifiesto sanitizado](NIFTY-REPAIR-COHORT-EVIDENCE-153.json) · SHA-256 cfa1e6d0d1cba3061681e95a476a682c7c4ee553ef915c4e2f48de0bb767a8dd. Parámetros, hashes de evidencia y métricas de intervención; sin PCM, filas de notas, modelos ni pesos. confidence:null y BLOCKED_FOR_SELECTION.

# NEON-DRUM-ATTRIBUTION-152 — procedencia de las emisiones de percusión

**Fase 14 · PASS de diagnóstico causal sobre un render; no se activa un filtro.** En Neon Skyline, con pista de batería de PCM exactamente nulo, el bajo aislado provoca más emisiones de percusión que la mezcla. Parte de las etiquetas del conjunto, especialmente platillos, solo se reproduce al combinar fuentes tonales.

## Receta y controles

- Demo nativa [vibez, revisión 1d2c708](https://github.com/alexanderwanyoike/vibez/tree/1d2c708ffedfbe03256e1cc9003c57be417cdfcd), licencia GPL-3.0-or-later declarada en el workspace. [Render y pistas](NEON-SKYLINE-RENDER-REPRODUCTION.md). No se redistribuyen WAV, proyectos ni referencias por nota. Recorte exacto de 64 beats a 124 BPM, 1.486.451 frames a 48 kHz. Todas las combinaciones de las tres pistas tonales en f32 —bajo, acordes, lead, en ese orden— sin ajuste de niveles ni clipping. 111 reproduce bit a bit el PCM archivado. No se cuenta el patrón de batería programado sin audio como golpes físicos.
- Dettato v2.0.1, rama de percusión únicamente, entrada mono a 44,1 kHz SoXR HQ, pesos fijados y CPU PyTorch 2.7.1+cpu con dos hilos. El resultado del 111 coincide en las ocho emisiones stock previas, altura, tiempo y velocidad de exportación. En cada entrada se ejecutan las dos cabezas como de costumbre; después se reaplica el decodificador con rama fijada como contraste, sin modificar logits, umbral 0,5 ni WAV. El valor interno del router no es confianza de instrumento.
- Para localizar una identidad de 111 en otro brazo: misma etiqueta de clave, ataque ±40 ms y asignación uno a uno. Se contabilizan todas las emisiones; no se eliminan por timbre predicho. “Necesario” se refiere solo a las combinaciones probadas.

| Brazo | Percusión stock | Coinciden con las 8 del original | Kit fijo | Orquestal fija |
|---|---:|---:|---:|---:|
| 000, silencio | 0 | 0 | 0 | 0 |
| 001, lead | 0 | 0 | 0 | 0 |
| 010, acordes | 1 | 0 | 0 | 1 |
| 011, acordes + lead | 0 | 0 | 0 | 0 |
| 100, bajo | 23 | 2 | 23 | 87 |
| 101, bajo + lead | 26 | 2 | 26 | 80 |
| 110, bajo + acordes | 7 | 6 | 7 | 51 |
| 111, mezcla original | 8 | 8 | 8 | 25 |

Todas las producidas en los ocho casos son FP de **percusión acústica**, no FP tonales. Sin el bajo, ninguna identidad de 111 se reproduce. Con bajo aislado se reproducen las dos de clave 38, pero no los seis platillos 49/57. Con bajo+acordes se reproducen cinco de esos platillos y una identidad 38. El router elige kit tanto para bajo solo como para las combinaciones que contienen bajo; por tanto, el cambio de rama no explica por sí solo las diferencias de emisiones. No identifica qué ataque exacto de instrumento “es” un plato.

## Control positivo y veto

Se añade el mismo bombo sintético de 160 ms, seno de frecuencia descendente y clic breve, cuatro veces (3,2/9/15/26 s) al silencio y a 111, sin normalización. Es una intervención analítica y no un kit comercial. Resultados TP/FP/FN de inicio ±40 ms, coincidentes para evento de percusión cualquiera y para clave nominal GM36:

- Solo bombo: **4/0/0** para stock y ambas ramas fijadas.
- Bombo + tonal: **1/8/3** stock y kit fijo; **1/46/3** orquestal fija. Los TPs de ambas ramas corresponden a golpes distintos; no se recomienda reasignar ni unir salidas. Se conservan las ocho falsas identidades del original en stock.

El detector toma transitorios tonales por percusión, pero no es válido “arreglarlo” eligiendo siempre una rama, descartando todo lo que coincida con bajo, o aceptando la clave como instrumento. El sintetizador observado y el rol son metadatos separados. Sin evidencia de generalización o aprobación en reserva. Coste transcripción de percusión por aproximadamente 31 s: 3,44–4,62 s y pico de proceso 772,5 MiB. No incluye inferencia tonal, repara­ción, agrupador ni maestro.

[Manifiesto sanitizado](NEON-DRUM-ATTRIBUTION-EVIDENCE-152.json) · SHA-256 ad680ce51ad33eb4f4c2f55d86a57251419607ac695c53a26c3554100bb0a726. Reproduce el alcance, hashes de audio/entrada de modelo, métricas y dependencias sin publicar recursos. confidence:null/BLOCKED_FOR_SELECTION.

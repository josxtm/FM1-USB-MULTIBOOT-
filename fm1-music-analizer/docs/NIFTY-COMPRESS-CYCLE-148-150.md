# NIFTY-COMPRESS-STAGES-148 y CYCLE-ALIGN-END-150

**Fase 14. PASS del contraste causal, no de una corrección.** La compresión de una sola pista cambia el resultado de los transcriptores aun cuando, en los dos recortes probados, la señal estéreo se ajusta a un mismo multiplicador positivo por muestra. Eso no autoriza a normalizar ni a escoger el resultado de un motor según su nivel.

## Captura y puntuación

- [NiftySardine, Klyschiga kromatiska klockor](https://lmms.io/lsp/24734): ambient, CC BY según la ficha sin versión. Bajo aislado ZynAddSubFX, 50 BPM, mismo instrumento/comandos. D es la pista sin su inserto; B activa Calf Compressor. [Receta y WAV congelados por SHA](NIFTYSARDINE-RENDER-ADMISSION-147.md). No se emplea la mezcla original no repetible.
- Cortes [0,16) y [16,32) s, 705.600 frames por WAV, misma media de ambos canales y soporte por motor; sin aumentar ni normalizar nivel. Dettato v2.0.1 CPU, pesos fijados, SoXR HQ a 16 kHz, retune 1, con paridad del observador sobre sus salidas stock. Basic Pitch v0.4.0, ONNX 1.20.1 CPU, polifase a 22,05 kHz y parámetros stock; decodificación con y sin observación idéntica. v2.77 y fusión SKIPPED.
- En la nota de comando «tecla XML − (93 − 57)» se usa solo el despacho específico de [LMMS/ZynAddSubFX](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/InstrumentTrack.cpp#L384-L408), no un desplazamiento MIDI universal. Las **22** alturas de despacho fueron corroboradas en dos ventanas centrales del PCM seco de su mismo bajo (p31–43, resolución 5 cents, detección del fundamental por encima de su subarmónico). Se mantienen los tiempos programados: no se miden aquí ataque/final audible ni la recuperabilidad de Note Off.
- Una a una, altura exacta, inicio ≤50 ms y final ≤máx(50 ms, 20 % del gate). En cada ventana se evalúan solo comandos enteros; los eventos de la misma altura iniciados dentro de un comando cortado quedan censurados. Salidas fuera de WAV se cuentan aparte, sin reinterpretar ni recortar tiempos de detección. El manifiesto conserva los recuentos de percusión y la precisión, sensibilidad y F1 tonal calculados.

## Resultado del inserto (148)

Donde la norma de muestra seca supera 0,001 FS, el ajuste vectorial B(t) = g(t)·D(t) da g(t)>0 en todas las muestras incluidas, sin inversión de signo sobre el suelo. Normas del residuo estéreo, relativas al húmedo: 1,82e−8 y 1,97e−8. Los cocientes de ganancia percentil 5–95 son 0,80–2,34 y 0,92–2,29; no se trata de un único aumento de ganancia. Este resultado corresponde al audio de salida del render, no prueba que cada entrada remuestreada conserve exactamente la forma.

TP/FP/FN de inicio y nota completa coinciden en estos casos:

| Ventana | Dettato RAW/REPAIR/GROUPED, D → B | Basic Pitch, D → B |
|---|---|---|
| 0–16 s · 5 referencias | 4/0/1 → 3/0/2 | 3/5/2 → 2/7/3 |
| 16–32 s · 3 referencias | 3/0/0 → 3/0/0 | 2/4/1 → 2/4/1 |

- En el primer corte, Dettato pierde **una identidad ya en RAW**, sin ganancia compensatoria. La que pierde Basic Pitch es otra: el ataque de una detección de altura correcta pasa de −6,2 a +86,6 ms frente al comando, fuera de tolerancia. Los rechazos por mínimo de Basic Pitch son 6→9 y 4→9 respectivamente, sin atribuirles esa pérdida de identidad.
- En cada ventana se conserva otra identidad Dettato, pero con B su final queda **247,6 y 246,3 ms** más tarde que con D en REPAIR/GROUPED, frente a cambios RAW de hasta **1,94 ms** en las identidades compartidas. Los dos finales siguen dentro de las tolerancias de esos gates largos: una tabla de F1 no mostraría el desplazamiento. No es un desfase fijo ni una medición acústica del final.
- Una emisión inicial RAW/REPAIR fuera de soporte por ventana y condición queda registrada, no corregida. Dettato no emitió percusión en ninguno de los cuatro casos. Coste observado: Dettato 82,2–88,6 s por 16 s, pico 1.570–1.679 MiB; Basic Pitch 0,24–0,39 s de inferencia/decodificación por recorte, sin contar arranque.

## Preservar el extremo RAW mediante ciclos normalizados (149/150)

Hipótesis nueva frente a 112: en vez de comparar decaimientos de amplitud, buscar la desaparición de una forma periódica estable. Entrada: PCM con procedencia aislada, par RAW→GROUPED de misma altura e inicios compatibles; salida: propuesta experimental de restaurar únicamente el extremo RAW o abstención. No recibe ningún tiempo de referencia.

1. Alturas 36–84; duración RAW ≥150 ms, prolongación 90–420 ms, inicios a ≤25 ms. Rechazar pares fuera de soporte o con un vecino de igual altura que solape >12 ms.
2. Siete afinaciones alrededor de la altura, de −30 a +30 cents en pasos de 10. Centrar por canal 64 muestras equifásicas de cada ciclo, normalizar conjuntamente y proyectar respecto de los tres primeros de seis ciclos anteriores, con dos periodos de margen. Mínimo RMS 0,001 FS; mediana coseno de validación ≥0,94.
3. Tras 1,5 periodos, examinar ocho ciclos, con fase reexpresada en el mismo origen y búsqueda acotada ±6 bins. Requiere al menos siete ciclos por encima de su suelo y una caída simultánea de mediana/máximo de similitud ≤0,55/0,76. El silencio bajo el suelo deja de ser evidencia de forma, por diseño. Sin recalibrar umbrales sobre el proyecto.

**149 FAIL de implementación.** Los ciclos posteriores comenzaban a media vuelta y se comparaban como si empezaran en fase cero. Este error corta incluso un seno sostenido y sus variantes de ganancia. **150** corrige solo el origen: rotación de 32 de 64 bins, preservando tiempos, controles y umbrales. El seno y su modulación de amplitud ahora se conservan; el seguimiento queda descartado musicalmente:

| Familia procedural, 24 casos cada una | Propuestas con 150 |
|---|---:|
| Cese brusco con entrada de otra frecuencia | 23 |
| Mismo cese tras compresión positiva | 23 |
| Cese de excitación con cola exponencial | 0 |
| Cese en silencio digital | 0 |
| Nota sostenida con reducción de ganancia | 0 |
| Nota sostenida con modulación de fase | 0 |
| Nota sostenida enmascarada por otra señal | 11 |
| Nota sostenida que cambia de forma/filtro | 4 |
| Sustitución abrupta por forma de la misma altura con fase desplazada, sin segundo gate verificable | 18 |

Puerta previa: ≥75 % de verdaderos controles y cero falsos recortes. **150 FAIL**: 46/96 controles positivos y 33/120 negativos, cobertura escasa de colas/silencio. Estos negativos son continuidades o situaciones sin evidencia para un nuevo gate; no constituyen una métrica de transcripción. Cinco controles explícitos de abstención/continuidad adicionales pasan: AM sostenida, vecino de igual altura, falta de procedencia, ataque incompatible y fuera de soporte. La reserva nueva para una corrección se deja **SKIPPED**, sin ocuparla ni ajustar umbrales. Prueba diagnóstica en 148: 150 propuso dos ediciones, ambas sobre la misma identidad musical en los brazos D y B del primer corte. Acercaron su extremo al comando, pero no recuperaron notas previamente incorrectas; tampoco perdieron identidades. El recorte 149 adicional del segundo corte desaparece con el arreglo de fase..

## Entregables

[Manifiesto sanitizado](NIFTY-COMPRESS-CYCLE-EVIDENCE-148-150.json) (SHA-256 8dd1b6515920a79e7e5a37b0e1a32881f85f024a464e33c9aaf7b3918532e8af). Incluye hashes WAV/PCM/input del motor, configuración, dependencias, métricas agregadas y hashes de vectores f32le sintéticos. QA propio: semilla 512149, 216 controles de 1,5 s a 16 kHz por versión, más los cinco casos explícitos. El detector de ciclos no utiliza red ni pesos. No se distribuye código privado, audio, referencias individuales, pesos ni ningún proyecto del autor. Sin ajuste en PR #119 ni maestro; confidence:null y BLOCKED_FOR_SELECTION.

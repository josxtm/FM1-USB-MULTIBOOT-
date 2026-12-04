# STEM-INTERVENTION-END-124 · preservar finales con un stem alineado, sin fusionar eventos

**2026-12-04 · BLOCKED por cobertura en desarrollo; no promoción.** Proponente ejecutado, no nuevo motor ni plugin. Usa A/K de [122](MONODREAM-OPL2-PAIRED-122.md) **después** de conocer los resultados de ese banco, nunca como reserva independiente. No cambia ninguna salida stock.

## Hipótesis, parámetros y abstención

Una pista seca rastreable puede corroborar un final RAW en mezcla, pero solo si coincide la identidad y no compite otra emisión de la misma altura. El proponente toma WAV f32 estéreo, WAV de fuente y WAV de interferencia alineados, hashes congelados y trazas RAW/GROUPED. Verifica igualdad exacta `K = f32(f64(A) + f64(D))` y pico ≤1; no intenta invertir un limitador, stem desconocido, reverb o mezcla no lineal.

- Candidato: vínculo único RAW→GROUPED, prolongación de 90–300 ms, RAW de ≥100 ms, inicios a ≤25 ms. Otra nota de igual altura que ocupe >12 ms del tramo de extensión provoca abstención. No hay recorte al siguiente ataque ni edición independiente del vecino.
- Exigir una sola nota a ≤25 ms de inicio en RAW y GROUPED de la pista fuente, final a ≤35 ms del RAW de mezcla, y ≤15 ms entre los dos finales de fuente. Las dos etapas son del mismo motor, no dos fuentes de evidencia.
- Respaldar con ≥2 parciales de p entre los cuatro primeros, proyecciones Hann de 30 ms y al menos 4× en amplitud frente a sondas ±4,4 %, por encima de 0,00008 FS y del 5 % de la amplitud fundamental/armónica más fuerte. Medianas en centros −52/−39/−26 ms frente al punto medio de RAW y GROUPED ±12 ms. Requiere que ≥2 parciales y su mediana caigan ≥18 dB. En presencia sostenida, falta de resolución, identidad doble, límites de WAV o fuente incompleta, abstenerse. La salida sería el final RAW original del mismo evento; no acepta editar el ataque ni prueba el instante exacto de comando.

## Resultado

- Mezcla K: 39 filas stock, 38 fuera de la clase y una con la extensión de 159,30 ms ocupada enteramente por otro evento del mismo tono. **Cero propuestas**. La pérdida de final que 122 atribuye a REPAIR no convierte automáticamente en segura una operación local: el vecino se debe preservar y su soporte requiere hipótesis conjunta. No se ocultó ni se recortó.
- Controles sintéticos, tres alturas y cinco situaciones por altura: positivo seco 2/3 propuestas, 1 abstención por resolución. Tono que sigue pese a un final temprano del modelo 0/3 propuestas; fuente con final largo legítimo 0/3; colisión del mismo tono 0/3; doble identidad de fuente 0/3. Un descuadre de una sola muestra de la suma exacta también se rechaza. Los 12 negativos sintéticos no son una medida de precisión musical general.
- No se cambiaron TP/FP/FN de K ni se modificó ninguna identidad. No se certifica sensibilidad por los dos positivos sintéticos. Antes de plantear un vector de transferencia de corrector, hace falta una regla atómica nueva, otra cadena y productor independiente con ambos finales y negativos válidos. El contrato de abstención se conserva como QA.

Protocolo SHA-256 `3dc5a6df107e94fe0f21256debe220c518c6df95492e8e6dcc9bb7d3b0f6b3d3`; prueba `924d93cf7fa5f6f484bacf64b5c89eeaa625f29c57c7a4815ae50606a463d9b5`. Dependencias NumPy, SciPy, proyecciones lineales y el banco de QA de [monodream](https://lmms.io/lsp/23543), Creative Commons (by) sin versión declarada; no se republican audio, MIDI, proyecto ni pesos. `confidence:null/BLOCKED_FOR_SELECTION`.

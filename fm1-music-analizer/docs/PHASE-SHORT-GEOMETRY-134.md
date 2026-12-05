# PHASE-SHORT-GEOMETRY-134 | El final de la periodicidad no es el final de la nota

**FAIL. No activar ni transferir como corrector.** PHASE-COH-RELEASE-79 original congelado, sin cambios. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Hipótesis y protocolo

En la geometría original, un candidato debe quedar después del inicio +180 ms y antes del final stock −60 ms. Bajar aisladamente el filtro de 260 ms no puede habilitar candidatos en notas de menos de 240 ms. Para comprobar si una geometría más corta daba cobertura sin perder identidades, se diseñó una **rama experimental separada** para intervalos stock de [205,260) ms, desplazando únicamente el límite de inicio +180 a +120 ms. No se toca ventana de estimación, proyección, filtros de energía y fase, conflicto con armónicos vecinos, ventanas de soporte, screening de finales o requisito de un candidato único. El corte exige procedencia seca conocida y, si falta evidencia, conserva los intervalos stock.

Pseudocódigo de QA: `if not source_verified or not 0.205 <= stock_duration < 0.260: abstain; evaluate PHASE79 using max(initial_grid,onset+0.120) as lower bound and stock_end-0.060 as upper bound; propose only if exactly one candidate`. Esto no es una política de aceptación musical. Si una propuesta elimina una identidad stock válida, falla aunque el F1 agregado mejore. El audio analítico es mono 16 kHz, sin referencias como entradas de corrección.

**Matriz analítica inicial** (seed NumPy 13417, 24 casos por clase): MIDI entero 43–74, fase inicial en [−2,2), amplitudes relativas .16/.095/.052 en f, 2f y 3f, rampas de 4 ms, comienzo .25 s y end stock entre .470 y .505 s. En los positivos, cesa a .385 s, con corrector evaluado a ±30 ms. Negativos: stock válido, bajada de nivel durante 62 ms con regreso, cola periódica débil al 5,5% y reataque de la misma altura a .403 s, registrado aparte en el control de solape. Criterio predefinido: cero falsos cambios, cero identidades perdidas, ganancia en reserva independiente antes de considerar promoción.

| Escenario | Propuestas |
|---|---:|
| Fin temprano limpio | 24/24 en ≤30 ms |
| Nota stock válida, bajada y retorno, cola periódica débil, vecino de igual altura | 0/24 en cada clase |

Histórico: abstención por duración en todos los 120 candidatos. Variante: 24 propuestas, 96 abstenciones, 0,72 s y pico 27,4 MiB para matriz/generación CPU de un hilo. Estos datos solos habrían dado 24 TP / 0 FP / 0 FN en el nivel **propuesta de fin**, no en música real.

**Contraste más exigente congelado después**, seed 134181, independiente del primer generador (no una reserva de productores). 24 nuevas alturas y fases por clase, gate original .250–.495 s cuyo final stock coincide con comando. Entre .385 y .495 se transforma el mismo objeto musical con fundido de 4 ms a otra coloración tonal (1,41f; amplitud .017 FS), ruido filtrado 250–3400 Hz (RMS .013 FS), o FM rápida de profundidad de fase 7,5 rad a 87 Hz (.017 FS). En todos sigue habiendo soporte no silencioso. Se mide preservación del **comando de duración conocida**; no se presume identidad física de una nota a partir de esa cola.

| Negativo adicional | Propuestas falsas que pierden la identidad stock (>50 ms) | Menor RMS en la zona activa de la cola |
|---|---:|---:|
| Nueva coloración | **24/24** | 0,01196 FS |
| Textura filtrada | **24/24** | 0,01300 FS |
| FM rápida | **24/24** | 0,01133 FS |

La pérdida de periodicidad **no** basta para convertir un cambio tímbrico en Note Off. En conjunto analítico: 24 TP, 72 FP, 0 FN y 96 abstenciones; precisión 25%, sensibilidad 100%, F1 40% en la matriz de fin, no métricas de libro musical ni calibración. Mantener stock, no cambiar umbrales de 79 y no ajustar esta reserva. Alternativa futura: separar hipótesis de final de excitación tonal de continuidad de la fuente y exigir evidencia independiente; si no es observable, abstenerse.

SHA-256: contrato histórico `246b0c0646f398ad9bd4fa5bf0e0edbafbb1b866b8690051529a027357ee00c8`, plan `fa7c31d30ef87d0cb6866e3d7c40243b986a9623fc9f11983cea282a4fc986c9`, variante QA `8e9c9368e5a17344140dcc1baf0bb8cca9ae4ac3c9b98642aa26044aae0842c8`, primeros controles `90b68b7fab2b10d5b5f924f65ed5b2e80108ed34faa993cbf57a805372fda81f`, plan adicional `c435e9e9580696e3d5032033f30abac8e5d4b8018dfe711576bfe17b57760f99`, resultado adicional `a61f873f907e4246b3db9e951b9d898dad9430a31d46e2fa012248377f88c29d`. Dependencias de QA: Python, NumPy, SciPy (Butterworth). Señales sintéticas propias; no código privado, datos musicales ni pesos distribuidos.

## Pista seca de un productor distinto

En el T seco de [Paolo 132](PAOLO-SYNCARP-SHAKER-132.md), el histórico se abstuvo por duración en las 320 emisiones examinadas (64 de Basic Pitch, 64 de v2.77 y 64 por cada etapa diagnóstica Dettato). No son 320 notas independientes. La rama corta abrió el filtro de duración a 316/320 emisiones (63 por etapa/Basic Pitch y 64 del propio), pero **no propuso ningún final**. 315 abstenciones por evidencia insuficiente, una por centros válidos insuficientes dentro de la banda habilitada; las otras cuatro quedaron fuera por duración. En la mezcla W no se verifica la atribución individual de la fuente y ambos caminos se abstienen. Este censo no sustituye los negativos de preservación ni valida el alcance general.

SHA-256 del resultado seco congelado `635ecea94f154f84c092d00cf0b25f5d73422806839ef6acb3aa6062215477ef`.

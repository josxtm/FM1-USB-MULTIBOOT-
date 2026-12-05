# PITCHMIX-LOCALITY-266 | Bloque individual y distancia entre carriles

05/12/2026 · Fase 16B · **A · Diagnóstico causal de laboratorio**, no corrección. [264](CONTEXT-OPERATOR-SPLIT-264.md) mostró que trasladar la mezcla de alturas en los cinco primeros bloques puede devolver picos sin conservar el resto del mapa. Esta prueba contrasta si el efecto se concentra en un bloque o en ciertos desplazamientos.

Dettato 2.0.1, mismos WAV B (bajo) y BM (bajo+melodía) del [derivado tonal reproducible de MilkyGoose](MILKYGOOSE-ADDITIVE-RENDER-245.md), licencia CC BY no especificada en la ficha; retune 1,0 y segundo lote nativo de dos ventanas stock (0 y 2 s). Trasladar solo la salida P de un **PitchMix** en uno de los bloques 0–4, enumerando los cinco y ambos sentidos. La convolución temporal, BatchNorm, residual y todos los demás bloques se ejecutan sin sustituir sus parámetros. Se ponen a prueba también dos familias predefinidas **en los cinco bloques**: vecinos ±1/±2 y desplazamientos armónicos ±12/±19/±24/±28/±31. Para cada familia sumar a la P stock del receptor la diferencia entre la contribución parcial del donante congelado y la contribución parcial calculada sobre la convolución vigente del receptor. No suprimir capas ni reentrenar pesos.

Control de identidad: seis cabezas exactas con observadores y sin ellos; tres transportes del mismo brazo (P completa, vecinos y armónicos) deben conservar las seis cabezas. El transporte de P completa en los cinco bloques debe reproducir las métricas de 264. La referencia solo evalúa picos ya producidos, ±50 ms e igual semitono, con umbrales de ataque stock y exclusión de borde; grupos de seis y ocho objetivos en ventanas solapadas, **no 14 identidades independientes**. Los picos globales registran cambios colaterales, no FP sin referencia exhaustiva. Sin reserva independiente ni estimación de nota completa.

## Resultados

Los controles de identidad fueron exactos en B y BM, y ambos transportes de P completa reprodujeron el contraste de 264. En stock: B tiene 6/6 y 8/8 picos objetivo (9 y 8 picos globales), BM tiene 0/6 y 0/8 (9 y 14 globales). Primer carril, dos ventanas en orden:

| Intervención | B→BM: objetivos | B→BM: globales | BM→B: objetivos |
|---|---:|---:|---:|
| P completa, bloques 0–4 | 6 / 8 | 42 / 43 | 6 / 8 |
| Solo bloque 0 | 2 / 0 | 27 / 24 | 6 / 8 |
| Solo bloque 1 | 1 / 0 | 26 / 24 | 6 / 8 |
| Solo bloque 2 | 0 / 0 | 16 / 16 | 6 / 8 |
| Solo bloque 3 | 0 / 0 | 12 / 14 | 6 / 8 |
| Solo bloque 4 | 0 / 0 | 17 / 17 | 6 / 8 |
| Vecinos ±1/±2, bloques 0–4 | 6 / 8 | 23 / 25 | 6 / 8 |
| Armónicos, bloques 0–4 | 0 / 0 | 19 / 19 | 6 / 8 |

**Los carriles vecinos bastaron para devolver 6/6 y 8/8 picos en B→BM**, frente a ninguno con los desplazamientos armónicos ensayados. Ningún bloque individual reprodujo ese efecto en ambas ventanas. Cambiar solo P **no eliminó picos objetivo al invertir donante y receptor** en ningún brazo, y los vecinos elevaron el total de picos de BM de 9/14 a 23/25, pese a ser menos que el trasplante completo (42/43). No hay preservación global del mapa ni evidencia de que se recuperaran notas. Es una pista concreta para contrastar competencia local, no para silenciar semitonos cercanos o presumir que el PCM contiene una fuente separable.

## Alcance

No interpretar resultados de estados trasplantados como información disponible desde una mezcla. Los pesos aprendidos y el estado del receptor interactúan; un incremento bajo umbral no refuta una contribución. La descomposición no demuestra qué armónicos o voces estuvieron físicamente presentes ni autoriza falsas correcciones de octava. No se modificaron las salidas del motor, se transfieren solo métricas y controles. Rollback: omitir el transporte y devolver el motor stock.

[Evidencia agregada, SHA-256 `d5cabbba58b5374e73b1b06ce6c308d99cd05e9de05bfcedd11dacd661fc2959`](PITCHMIX-LOCALITY-EVIDENCE-266.json). Plan `2b5344942194ad0d87b364bf92246af8b4f20505baf8f9afcca495a39fa1f611`. La primera ejecución dejó registradas todas las métricas directas y se detuvo antes de guardar el JSON completo; el segundo controlador ejecutó solo la dirección inversa con guardado por caso y el mismo algoritmo congelado. Se adjunta SHA del registro y ambos controladores. Dettato 2.0.1 Apache-2.0 con pesos fijados por SHA, Torch 2.7.1+cpu, NumPy 2.2.6; segunda ejecución 276,2 s y 3.556 MiB RSS x86-64. La caché de estados es de laboratorio y supera el presupuesto previsto para Pi 4; no hay medición ARM64 física. Codex, maestro, hardware y PRACTICE intactos. `confidence:null/BLOCKED_FOR_SELECTION`.

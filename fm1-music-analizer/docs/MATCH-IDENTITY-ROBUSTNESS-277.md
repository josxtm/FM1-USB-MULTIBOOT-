# MATCH-IDENTITY-ROBUSTNESS-277 · Conservación de identidades bajo emparejamientos máximos

**Clase:** QA transferible; PASS del evaluador en los casos probados. **Motor y selector:** sin cambios; `confidence:null` y `BLOCKED_FOR_SELECTION`. No es una recuperación musical.

## Hipótesis y protocolo congelado

Un recuento TP/FP/FN exacto no garantiza que el mismo evento, o incluso la misma referencia, quede emparejado en todas las soluciones máximas. Un cambio aparente de identidad puede proceder únicamente del desempate. El protocolo se fijó antes de leer los resultados (SHA-256 `bc1a1cb32a84fc84595e5d15d16e023ac5bd84dd70d2aca91774c142bb15c3f6`). Entradas: notas emitidas y referencias congeladas ya admitidas para evaluación; nunca disponibles como entradas del selector. Altura MIDI exacta en este banco de alturas enteras, inicio ≤50 ms y para nota completa final ≤máx(50 ms, 20 % de duración de referencia). Distancias temporales redondeadas a cuatro decimales como en [mir_eval 0.8.2](https://github.com/mir-evaluation/mir_eval/blob/0.8.2/mir_eval/transcription.py). No cambia ventanas, roles, exclusiones o conteos históricos.

## Algoritmo reproducible

1. Formar el grafo bipartito de pares dentro de tolerancia; calcular su cardinalidad máxima M. Si M=0, no hay pares admisibles ni identidades cubiertas.
2. Una arista (r,e) puede aparecer en algún máximo si al quitar r y e, y reservar (r,e), el residual tiene cardinalidad M−1. Si una arista no pasa, no es candidata para la atribución aunque esté dentro de tolerancia.
3. Una referencia o emisión es **siempre cubierta** si quitar su vértice reduce M; **a veces cubierta** si aparece en alguna arista admisible y quitarla no reduce M; **nunca cubierta** en caso contrario. Si un vértice participa en más de una arista admisible, no vincularlo a una pareja única. Separar pertenencia y pareja.
4. Entre dos salidas, una pérdida cierta pasa de *siempre* a *nunca*; una ganancia cierta, de *nunca* a *siempre*. Informar por separado compatibilidad con ganancia/pérdida (algún máximo por lado), sin inferir un conteo conjunto realizable. La ambigüedad puede existir incluso con idéntica salida: no es una regresión musical observada ni prueba de conservación. Si los máximos no permiten resolver la identidad afectada, abstenerse de certificarla. Incluir la comparación determinista habitual para continuidad operativa, sin otorgarle atribución acústica.

## Pruebas y alcance

- **689 grafos exhaustivos**, tamaños 0–3 por lado. Cardinalidad, pertenencia y aristas admisibles coinciden con enumeración directa. Se comprobó inversión de orden de filas/columnas en las cuatro familias sintéticas y los grafos de archivo.
- Dos referencias próximas con una emisión compatible con ambas: 1 TP invariante, **ninguna** referencia garantizada; forzar un desempate al comparar con una emisión compatible solo con la primera puede aparentar una ganancia y una pérdida sin cambio de TP. Con dos emisiones intercambiables, ambas referencias están cubiertas pero ninguna pareja es única. Control con dos asignaciones únicas incluido.
- **Tectonic histórico**, referencia de comando tonal parcial: el mismo WAV de 604.800 tramas a 44,1 kHz, 174 notas evaluables y tres salidas archivadas. Ataque y nota completa conservan exactamente los TP/FP/FN históricos. No hubo referencias cuya cobertura dependiera del desempate; sí **un ataque de v2.77 con dos emisiones admisibles**. Por tanto no se puede certificar cuál emisión individual lo representa. Entre Dettato GROUPED y Basic Pitch hay 21 coberturas completas exclusivas del segundo y 61 exclusivas del primero; son oportunidades/regresiones de una comparación entre salidas, no una propuesta de sustitución.
- **Stanley 268**, voces secas y soporte operativo: 6/1/14 de ataque y 0/7/20 de nota completa en Basic Pitch, sin ambigüedad de asignación. El fallo de duración de ese banco no se explica por desempate. El test no asigna fuente ni modifica la evidencia causal del 276.
- [Vectores sintéticos, métricas agregadas y hashes](MATCH-IDENTITY-ROBUSTNESS-EVIDENCE-277.json), SHA-256 `485a5f6eff3405f1192caa167f3a27ffc00f8d9a4c31bdb936e54a428cf37add`. Controlador local SHA-256 `3fa218551b250e7be2f1e5302b4a0339db94c361cf803d9c1e7868b703b9377e`. No se publican notas de canciones, audio, pesos ni código privado. Los vectores propios se pueden reproducir con el pseudocódigo y el JSON.

## Límites, dependencias y rollback

QA offline en x86-64, NumPy 2.3.5 y SciPy 1.17.0 (BSD-3-Clause), sin inferencia ni pesos en esta ejecución: 0,984 s tras importar dependencias, máximo RSS 54.408 KiB. No mide Pi 4 física. Las referencias naturales son bancos históricos de desarrollo, no reserva de validación musical. Para grafos mayores, considerar descomposición por componentes y medir antes de activar la revisión; el QA no necesita estar en el backend ni modificar ejecución, puntuación, esquema o exportaciones. Rollback: omitir el informe suplementario de identidad, mantener íntegro el evaluador stock.

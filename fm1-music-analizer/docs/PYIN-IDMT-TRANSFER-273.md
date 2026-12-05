# PYIN-IDMT-TRANSFER-273 · El resultado seco no se generaliza al bajo grabado

**Fase 16C / Auditoría 031 · 5 diciembre 2026 UTC. FAIL como sustituto; diagnóstico de transferencia.** Se mantiene el código y los parámetros de [pYIN 272](PYIN-SUB-VOICE-272.md). No se ajustan umbrales sobre este resultado. Este banco no es EDM y sí contiene articulaciones y patrones de bajo real.

Cuatro pistas `001/007/013/017` por índice fijado del [IDMT-SMT-Bass-Single-Track v1.0, Fraunhofer IDMT](https://doi.org/10.5281/zenodo.7544099), **CC BY-NC-ND 4.0**, evaluación local no comercial, sin redistribución, anotaciones de autor de ataque, final publicado y altura. 80,96 s y 212 referencias. Corpus conocido de la investigación, cadena independiente de Stanley/TripleOscillator; no se usó para seleccionar parámetros pYIN ni en los conjuntos del aprendiz. El final publicado del corpus no equivale al reloj operativo causal de 268. No se comparan directamente los F1 de nota completa entre ambos relojes.

Mismo WAV por pista para Basic Pitch 0.4.0 ONNX/ORT1.20.1 y pYIN/librosa 0.10.2.post1, preprocesamiento legítimamente distinto (22,05 frente a 16 kHz, filtrado polifásico). No stems ni referencia en inferencia. Todos los resultados/silencios se contabilizan. Emparejamiento uno a uno por pitch, ataque ≤50 ms y para completa final publicado a ≤máx(50 ms, 20 % de duración). Puntuación solo después de sellar salidas y validar hashes de WAV/refs. Sin limpieza retrospectiva de falsos eventos ni cambio de pitch.

| Métrica | Basic Pitch TP/FP/FN · F1 | pYIN TP/FP/FN · F1 | Identidades pYIN ganadas/perdidas frente a BP |
|---|---:|---:|---:|
| Altura y ataque | 140/277/72 · 44,52 % | 73/158/139 · 32,96 % | +9 / −76 |
| Nota completa con final publicado | 78/339/134 · 24,80 % | 53/178/159 · 23,93 % | +14 / −39 |

Catorce identidades completas exclusivas observadas no son una propuesta de unión: no disponemos de un selector que acepte esas detecciones sin añadir otras incorrectas. Declive que impide promover pYIN como motor general de bajo o como clasificador de fuentes. La evidencia positiva 272 sigue siendo válida solo en subgrave seco dentro del reloj de soporte.

Sin pesos pYIN; licencia ISC de librosa. 7,61 s pYIN, 1,36 s BP con sesión y cachés disponibles; 539,7 MiB RSS pico conjunto secuencial del proceso x86-64, no ARM64 físico ni costo aislado de servicio. [Evidencia 273](PYIN-IDMT-TRANSFER-EVIDENCE-273.json), SHA-256 `4e6a18775206f060704622e161b075bd4f048739b828d10f4b3dc347309b15f4`. `confidence:null/BLOCKED_FOR_SELECTION`. No se añade ni modifica ningún componente stock; rollback no aplicable. La próxima hipótesis deberá corroborar candidatos concretos, no cambiar rangos según lo que falló aquí.

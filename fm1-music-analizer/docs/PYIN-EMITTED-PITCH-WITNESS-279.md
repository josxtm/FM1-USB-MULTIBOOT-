# PYIN-EMITTED-PITCH-WITNESS-279 · Periodicidad en candidatos realmente emitidos

**Fase 16D · 5 de diciembre de 2026. PASS como contraste diagnóstico, FAIL como selector de eventos.** `confidence:null` / `BLOCKED_FOR_SELECTION`. No altera ninguna nota, final o familia.

**Pregunta:** ¿la trayectoria pYIN apoya la altura periódica de candidatos stock sin convertir periodicidad en evento nuevo? Se fija [pYIN 272](PYIN-SUB-VOICE-272.md): mono 16 kHz, remuestreo polifásico, 27,5–180 Hz, ventana 2.048, salto 160, resolución 0,1. Para cada emisión Basic Pitch, contar todas las tramas en [inicio+30 ms, fin−30 ms]; exigir ≥8 tramas interiores y ≥75 % de ellas sonoras y a no más de 50 cents de la altura emitida. Los no sonoros cuentan contra el 75 %. La regla no recibe referencia, etiquetas de monofonía ni stems. No se usa un control post hoc para escoger el resultado.

**Prueba:** 24 presentaciones de señales propias, 20 PCM float32 mono distintos a 44,1 kHz; cuatro MIDI objetivo (38, 41, 43, 46), seis condiciones. Exposición significa emisión stock de esa altura a ±50 ms del objetivo 0,85 s, no una nota impuesta al algoritmo.

| Control | Emisiones expuestas | Testigo de periodicidad |
|---|---:|---:|
| Nota seca | 4 | 4 |
| Nota con otra voz alta | 4 | 4 |
| Armónico que emerge en una nota grave sostenida | 2 | 1 |
| Bombo resonante con barrido | 1 | 0 |
| Eco directo | 4 | 4 |
| Reproducción intencional idéntica al eco | 4 | 4 |

Generador reproducible: 2 s por condición; evento de 400 ms con ataque lineal de 10 ms y borde lineal de 65 ms al final, suma de senos de pesos 0,56/0,23/0,095 y fases 0/0,25/−0,39. Capa: nota una octava más siete semitonos arriba, 1 s desde 0,35 s, ganancia 0,72. Eco/repetición: nota inicial en 0,22 s y copia 0,67× en 0,85 s, mismas muestras para ambas etiquetas. Armónico: nota una octava inferior, comienza en 0,27 s, ventana 1 s con rampas de 40/100 ms; pesos 0,12/0,03 en fundamental y tercer parcial, segundo de peso 0,15 más 0,75 multiplicado por rampa creciente a 0,58 s local (16 ms) y decreciente hasta 0,97 s local (140 ms), fase 0,31. Bombo: seno con fase integrada de un barrido de +125 Hz que decae hacia la altura objetivo con τ=10 ms, nivel 0,74 y decaimiento τ=160 ms. No son pistas de productores ni validación sobre música comercial.

En los cuatro renders derivados de 278, el testigo aparece en **14 de 19 emisiones**: Stanley 7/7, Xcalibur TripleOscillator 0/1 y los dos LB302 5/7 y 2/4. **No es una métrica de acierto**: el banco incluye reloj de referencia solo temporal y ámbitos parciales. No equivale a monofonía operativamente corroborada. El negativo de armónico pasa y los cuatro alias eco/repetición son indistinguibles, como exige su igualdad PCM. Esto impide usar el testigo como comprobación independiente de ataque, final, fuente, ausencia de mezcla o identidad del comando. Abstenerse de una decisión que no se justifique con otros datos. No hacer unión automática.

[Evidencia, recursos y hashes](PYIN-EMITTED-PITCH-WITNESS-EVIDENCE-279.json): SHA-256 `1a1aaa91780810f916af2106a48255e817cb5365b71d86c883cbe3c5cb2cf1f3`. CPU x86-64, 27,98 s con sesión ONNX precargada (incluye pYIN y compilación inicial) y 473.548 KiB RSS de proceso; no perfila una Pi 4. Basic Pitch 0.4.0 Apache-2.0, libROSA 0.10.2.post1 ISC, SciPy/NumPy BSD-3-Clause, ORT 1.20.1 MIT. Rollback: omitir el informe de evidencia; no se modificó inferencia de producción.

**Cruce posterior con etiquetas selladas.** [Evaluación](PYIN-EMITTED-PITCH-POSTSCORE-279.json), SHA-256 `0a32030db685616c097971653983dcc8aa49d81b002e419a7c4d3feaadf09f99`: Stanley 6/6 parejas de ataque con periodicidad, LB302 pista 12 1/2. En esos dos bancos hay una emisión no emparejada de Stanley y otra desconocida LB302 que sí pasan. Las decisiones no se recalcularon tras leer las etiquetas. Este resultado no es sensibilidad de detección de notas, ni verifica atribución de fuente.

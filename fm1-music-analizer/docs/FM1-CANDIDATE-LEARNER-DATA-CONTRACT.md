# FM1-CANDIDATE-LEARNER · Contrato de datos y piloto 269–270

**Fase 16C / Auditoría 031.** Resultado: **FAIL como selector**, piloto reproducible. `confidence:null` / `BLOCKED_FOR_SELECTION`. No se altera ningún motor, ponderación, umbral stock ni el maestro. No se repite 264–265: se añade un aprendiz ligero con información histórica medible en la mezcla original, sin donantes ni conocimiento del efecto aplicado.

## Datos admitidos y bloqueos

| Fuente | Rol permitido aquí | Lo que no aporta |
|---|---|---|
| Piloto sintético propio 269 | Entrenamiento/ajuste/validación/reserva disjuntos por familia de render; etiquetas conocidas por intervención | Productores independientes, candidatos elegidos por motor, precisión en obras comerciales. |
| Tectonic común 230 / inferencias exactas 267 | Transferencia ciega de puntajes 270, solo dentro del ámbito tonal anotado. Sin aprendizaje. | Verdades negativas causa a causa ni validación global; un compositor ya estudiado. |
| MilkyGoose 249–255 | Diagnóstico de omisiones de bajo; conserva nueve ataques parciales corroborados en su realización derivada | Etiquetas negativas exhaustivas para ecos, percusión, otras voces o familias sobre el mix. |
| Settel 257, casos Gemini PCM y cortes 265/267 | Negativos de regresión; NO consumir en entrenamiento/recalibración porque ya influyeron en el diseño. | Capacidad de inferir comandos distintos de PCM idéntico. |
| Stanley y Xcalibur 268 | Dos productores, soporte/fin de comando de voces secas congelados | No etiquetan ni validan ataque/eco de una mezcla, mismo TripleOscillator. |
| mshoxxDB / bancos comerciales privados | No incluidos. Requieren permisos/alcance, alineación acústica y distinguir MIDI/síntesis/octavas, además de separación por productor y cadena. | No usar puntaje de motores como pseudoetiqueta. |

**Contrato por fila:** versión, ID candidato, versión de motor y modo si consta, identidad PCM (SHA-256, geometría, canal), productor/composición/cadena/parent de render, reloj de ataque/final de candidato con unidades, ámbito anotado, pruebas acústicas y etiqueta abstención/ambigua, licencia de datos. Registrar train/development/validation/reserve por grupos de productor+composición+cadena; todos los derivados y gemelos de una fuente van en un mismo grupo. Sin metadatos de construcción/verdad durante inferencia. Las activaciones sin referencias bien alineadas no se publican ni se usan para entrenar. Clasificar de forma separada familia, rol, fuente, efecto y nota: positivo solo si existe nuevo evento atribuible dentro del ámbito anotado. Sostenido, eco, armónico, otra fuente tonal y percusión son etiquetas con testigo, no equivalentes por temporalidad. Final acústico necesita dominio y observación distintos del Note Off. Desconocido o PCM indistinguible obliga a abstención, no adivinar.

## Piloto sintético preregistrado · 269

PCM estéreo float32 LE a 16 kHz, 2 s, una hipótesis por ejemplo en 1,10 s y MIDI 33/36/39/42/45/48, definida tanto para positivos como negativos. 32 realizaciones por clase y familia: nuevo, sostenido AM, eco LP, armónico de fuente una octava por debajo y bombo; ruido y competencia tonal en todos los ejemplos. Semilla `SeedSequence([160269,familia,caso])`. Entrenamiento: FM y seno recortado (320); desarrollo: triangular asimétrico (160); validación: aditivo (160); reserva sintética: plegado asimétrico (160 evaluables + 32 alias, 16 pares PCM idénticos). Total 832. No duplicados de PCM entre particiones; solo los gemelos previstos en reserva y sus descriptores son idénticos. No equivalen a 832 ataques generados por motor. Etiquetas de controlador, controles de 310–610 ms y duración 135–250 ms, síntesis DSP propia; dependencias NumPy BSD-3, SciPy BSD-3 y scikit-learn BSD-3. No se redistribuyen clips, tiempo por nota privada ni pesos.

- **Regla local congelada:** RMS pos/pre ≥1,30 y proporción armónica ≥0,25. Versión con abstención exige además correlación de copia ≤0,83; rechaza si RMS<0,8 o proporción<0,15, el resto se abstiene.
- **Aprendiz:** estandarización solo sobre train; regresión logística `lbfgs`, semilla 269, hasta 1.000 iteraciones. C=0,1 o 1 seleccionado en desarrollo por F1 (empate el menor), ambos modelos fijaron C=0,1. Ocho descriptores locales: ratios, contraste de RMS, evolución de fundamentales/armónicos y continuidad; 16 ventanas Hann de 48 ms separadas 16 ms. Cinco de historia: correlación común de copia en tres de cinco bandas, extremos, distancia a mediana y coherencia de banda. Bandas a 4 kHz con búsqueda 280–660 ms y segmento temprano de 68 ms, sin reloj de eco conocido. No es normalización global del motor. El modelo pequeño tiene 200/320 bytes en float64 para coeficientes+media+escala+sesgo (no serializador). Corte fijo 0,50; con abstención solo propone >0,80 y rechaza <0,20.
- **Resultados reserva:** local 32 TP /117 FP /0 FN, F1 35,36 %; local con abstención 3/54/29, F1 6,74 %. Logística local 7/7/25, F1 30,43 %; completa 9/6/23, F1 38,30 %, precisión 60 %, sensibilidad 28,13 %. Las 6 falsas completas son ecos. En validación: local entrenada 12/3/20 y completa 16/7/16: subir F1 no garantiza que baje FP. La completa acepta 6/32 realizaciones ambiguas (tres pares); con abstención acepta **0/32 ataques válidos** y se abstiene en los 32 alias, cobertura 66,875 % de decisiones de los 160 evaluables; cobertura no es recuperación. No sustituir señal de ataque por etiqueta de eco ni interpretar el puntaje como probabilidad de acierto.
- 4,50 s y 328,4 MiB RSS x86-64 para extracción, entrenamiento y evaluación; ~14 ms para ajuste+evaluación después de extraer. No medido en Pi 4; se puede ejecutar por ventanas/secuencialmente sin tener ambas redes pesadas en memoria. Versiones NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. [Evidencia 269](FM1-CANDIDATE-LEARNER-EVIDENCE-269.json) SHA-256 `97e5e0ef4eba025d1a5d3e38fca8cac883a79c728b5fb6a235ab00a1ba875c66`.

## Traslado a candidatos reales · 270

Tectonic histórico exacto. Se usan BP y RAW/GROUPED de las inferencias stock del 267. Modelos 269 reconstituidos sin nuevo ajuste de parámetros, SHA idénticos antes de inferir. Candidatas BP MIDI28–72, inicio 0,83 s a fin−0,5 s, duración ≥90 ms y final dentro del archivo. De 173 emisiones: 15 fuera de geometría/registro, 124 con ataque RAW de igual altura a ±50 ms, 7 colisionan con GROUPED válido (inicio ≤50 ms o solape >20 ms), 0 colisiones entre candidatas restantes, **27 auditadas**. Existen 170 filas GROUPED, 168 válidas por geometría para vetos, la evaluación conserva el ámbito histórico. No se ha aplicado el filtro a la producción. El censo, la extracción y todas las decisiones se sellaron antes de leer referencias; ninguna limitación cronológica seleccionó positivas.

| Proponente diagnóstico | Ataque TP / FP / FN | Completa TP / FP / FN | Ganadas completas / perdidas |
|---|---:|---:|---:|
| Dettato GROUPED, intacto | 144/16/30 | 144/16/30 | 0/0 |
| Añadir las 27, techo de exposición, no método | 159/28/15 | 153/34/21 | +9/0 |
| Regla simple | 156/22/18 | 151/27/23 | +7/0 |
| Regla con abstención | 147/19/27 | 146/20/28 | +2/0 |
| Aprendiz local o completo, con o sin abstención | 144/16/30 | 144/16/30 | 0/0 |

La regla simple añade 11 FP completos y la de abstención añade cuatro; ambas fallan seguridad. Ningún aprendiz propuso nada: **rechazó** los 27, ni siquiera abstención selectiva en Tectonic. La referencia muestra 15 oportunidades de ataque y 9 completas, no un banco sin exposición. No usar ninguna de estas hipótesis de forma operativa. Coste incremental 0,42 s para reconstruir/extraer/evaluar sobre un WAV de 13,71 s con 27 candidatas; 147 MiB RSS de proceso, no contiene inferencias neuronales nuevas. [Evidencia 270](FM1-CANDIDATE-NATURAL-EVIDENCE-270.json), SHA-256 `bbe6093d98a415b98e940162488651cf5c7d8c4d6af2a1fd1b444804735d879e`.

**Siguiente barrera comprobada:** faltan candidatos provenientes de motores y negativos completos con procedencia acústica por productor/cadena. No repetir el mismo clasificador cambiando C o los cortes sobre estos bancos. Un nuevo mecanismo deberá entrenarse sobre candidatos efectivamente emitidos, separar tareas de ataque y de atribución, preservar alias negativos y sumar observables independientes del nivel. Las matrices por clase y SHA de scripts/datos de prueba quedan en las evidencias. No hay artefacto desplegable. Rollback: solo retirar este experimento; motor, pesos y resultados stock permanecen intactos.


### 275–276 · Final acústico y dependencia de candidatos emitidos

[275](PROFILED-RELEASE-CENSOR-275.md): cero correcciones válidas en 12 releases compactos y cero cambios en ocho candidatos de los dos bancos secos; dos cambios espurios ante eco. FAIL, no retocar la misma guarda. Los dos bancos 268 se regeneraron por SHA de PCM y referencias. [276](PROPOSAL-CAUSAL-READBACK-276.md): 26 inferencias de supresión individual. En Stanley seis ataques correctos dependen del comando propio, pero cuatro también cambian al retirar otro. La causalidad del detector no es etiqueta de instrumento: usar como QA, nunca contrafactuales como entradas ni pseudoetiquetas. No se activa selección automática.

### Corte 277 · QA de identidades bajo emparejamientos máximos

[MATCH-IDENTITY-ROBUSTNESS-277](MATCH-IDENTITY-ROBUSTNESS-277.md): separar cardinalidad, cobertura segura y ambigua, y pareja única. 689 grafos exhaustivos y cuatro vectores temporales; se conservan los TP/FP/FN en archivos de Tectonic y Stanley. Una referencia de ataque de v2.77 en Tectonic admite dos emisiones. Para Codex: incorporar solo como QA opcional de conservación, sin alterar el evaluador stock ni etiquetar automáticamente. Los posibles cambios de identidad no son pérdidas confirmadas; no se activa selección automática.

### Fase 16D · Candidatos emitidos y evidencia especializada

[Índice 16D](PHASE16D-SCIENCE-TRANSFER-INDEX.md) y [contrato de datos](FM1-EMITTED-CANDIDATE-DATA-CONTRACT.md). [Corte 278](EMITTED-CANDIDATE-CENSUS-278.md): 146 filas de Basic Pitch y Dettato por etapa en cuatro realizaciones derivadas reproducibles. Dos referencias nuevas de altura y soporte en LB302; no hay reserva independiente ni negativos reales inequívocos suficientes: entrenamiento **BLOCKED**. Los desconocidos no son falsos positivos confirmados. [Corte 279](PYIN-EMITTED-PITCH-WITNESS-279.md): la periodicidad confirma 7/8 parejas de ataque admitidas, pero también emisiones sin verdad fuerte. Pasan un armónico espurio y los cuatro ecos indistinguibles de reproducciones deliberadas; no distingue un evento nuevo. No usar como selector ni sustituir motores. `confidence:null` / `BLOCKED_FOR_SELECTION`.

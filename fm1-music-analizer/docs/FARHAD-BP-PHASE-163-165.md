# FARHAD-BP-PHASE-163–165: desaparición de una portadora bajo mezcla

**Fase 14 · PASS causal, corrección SKIPPED.** En esta pista TripleOscillator, Basic Pitch transcribe la portadora nominal aislada y deja de emitirla al añadir otro oscilador. Con solo dos osciladores, cambiar la fase de uno recupera las 128 detecciones completas del eje nominal; con los tres, el mismo cambio no recupera ninguna. El resultado depende del contexto de la fuente y no justifica corregir fase en una mezcla.

## Preparación

- [Farhad, progressive house drop](https://lmms.io/lsp/24637), CC BY declarada sin edición. [Protocolo de la pista T aislada](FARHAD-PROGRESSIVE-158-160.md). Se mantienen los mismos 128 comandos, octavas H0/H1/H2 verificadas previamente, EQ, mezclador, LMMS alpha.2 y 1.405.440 frames a 44,1 kHz. T es una pista con tres osciladores, no la mezcla original del productor.
- Axyz representa las tres fuentes prendidas/apagadas por sus volúmenes nativos; T=111. Dos renders deterministas de cada combinación. Rxyz ajusta solo el RMS global al de T como control, sin clip, no como recomendación. Para 164, R ajusta al RMS del brazo natural de dos osciladores; en 165 al T. Cada variante retiene su propio SHA PCM/WAV.
- Basic Pitch v0.4.0, ONNX Runtime 1.20.1 CPU, remuestreo polifásico y mínimos stock. La traza no altera las detecciones. Correspondencias 1:1: altura exacta, inicio ±50 ms y extremo ±máx(50 ms, 20 % del gate). H0 es la altura nominal y una portadora corroborada; H1/H2 son las otras portadoras de los **mismos comandos**. Un oscilador desactivado se registra aparte: sus frecuencias todavía pueden coincidir con armónicos de los activos. Los FP de un eje no prueban silencios en otros.

## 163: apagar o encender osciladores

| Caso (orden H0/H1/H2) | H0 completa TP/FP/FN | Descartes por mínimo cerca de un inicio H0 |
|---|---|---:|
| A100, solo H0 | 116/6/12 | 10 |
| R100, solo H0 con RMS de T | 118/6/10 | 15 |
| A110 / R110, añadir H1 | 0/128/128 en ambos | 87 / 88 |
| A101 / R101, añadir H2 | 0/119/128 y 0/120/128 | 70 / 77 |
| T, los tres | 0/217/128 | 60 |

Con H2 solo, 52/128 completas en su eje (41/128 tras igualación RMS); con H1 solo, 123/128 (124/128 con RMS de T). Las dos fuentes inferiores bastan individualmente para que H0 deje de emitirse. Igualar niveles no resuelve el fenómeno; no atribuirlo a un mínimo global ni al “grave” en abstracto.

## 164: detunar o cambiar la fase

| Brazo de dos osciladores | Modificación de la portadora inferior | H0 completa TP | Observación de la otra portadora |
|---|---|---:|---|
| A110, original | Ninguna | 0 | H1: 121 completas |
| P110 / N110 | +1 / −1 semitono | 0 / 0 | H1 esperada desplazada: 126 / 124 |
| X110 / RX110 | Fase H1 0→90°, niveles nativo / RMS igual | **128 / 128** | H1 conserva 121 en total, pero gana una identidad y pierde otra |
| A101, original | Ninguna | 0 | H2: 41 completas |
| P101 | +1 semitono | 0 | H2 esperada desplazada: 87 |
| N101 | Solicitud de −1 desde −24 | 0 | PCM bit a bit igual; **control sin efecto**, no desplazamiento |
| X101 / RX101 | Fase H2 0→90° | 0 / 0 | H2 cae a 31 completas en ambos |

El caso sin efecto coincide con el [límite de ±2 octavas y fase en grados de LMMS](https://github.com/LMMS/lmms/blob/4e677cb6c6ab7ac8bec221097053753c1eb273e3/plugins/TripleOscillator/TripleOscillator.cpp#L77-L90). No se puntúa N101 como oscilador físicamente desplazado. X110 no cambia ni altura ni reloj: dato causal de esa fuente, no un corrector. Conserva solo tres descartes del mínimo cerca de H0 y emite 256 eventos (128 correctos de H0, 128 fuera de ese eje). En el eje H1 los falsos positivos y la identidad perdida impiden aceptar el caso como mejora general.

## 165: repetir la intervención con los tres osciladores

| Caso | H0 completas | H1 completas (ganadas/perdidas frente a T) | H2 completas (ganadas/perdidas) |
|---|---:|---|---|
| T | 0 | 126 (referencia) | 36 (referencia) |
| J1, fase H1 90° | 0 | 128 (+2/−0) | 49 (+17/−4) |
| J2, fase H2 90° | 0 | 128 (+2/−0) | 30 (+2/−8) |
| JB, ambas | 0 | 122 (+0/−4) | 34 (+2/−4) |

A RMS de T se mantiene H0=0 en los tres brazos; H2 en RJ1 da 48 (+16/−4), sin cambio cualitativo. La proyección Hann de 85 ms en la frecuencia H0, al 28 % y 72 % del gate, sube +25,87 dB de mediana para X110 frente a A110 y +23,37 dB al igualar RMS. En J1 frente a T también sube +11,73 dB (+12,11 igualando RMS), **sin ninguna nueva H0**. Es una medida de banda que incluye a los otros osciladores, no prueba de que la amplitud por sí sola explique la clasificación.

**Transferencia:** usar los casos pareados para validar robustez conocida y preservar identidades en todos los ejes declarados. Ni detunar, normalizar, cambiar fase ni unir detecciones es una solución validada para audio arbitrario. No hay probabilidades calibradas. PR y maestro sin cambios. confidence:null / BLOCKED_FOR_SELECTION.

[Manifiesto sanitizado](FARHAD-BP-PHASE-EVIDENCE-163-165.json) · SHA-256 e4e42a9bb898a9000ce842aa75f71a2140b5474990195bc7cd59f64d5b45d08f. Métricas completas, SHA de PCM/modelo, dependencias, licencias y alcance; no contiene notas individuales, WAV, proyectos privados ni pesos.

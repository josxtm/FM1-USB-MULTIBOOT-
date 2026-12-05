# PAOLO-SYNCARP-SHAKER-132 / PAOLO-SHAKER-GAIN-HEADROOM-133

**PASS para reproducibilidad y contraste causal de estos extractos. BLOCKED para la mezcla nativa planificada en 132.** La derivada controlada de 133 no sustituye al original, no es la mezcla de los productores y no autoriza una corrección. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Hipótesis, origen y referencias congeladas

Separar los fallos de duración presentes en RAW de los introducidos por REPAIR y comprobar la cobertura de PHASE79 para notas electrónicas cortas conocidas. Mantener el audio tonal fijo y añadir un shaker ajeno para estudiar cuánto cambia la inferencia, aunque el shaker por sí mismo no emita notas en un motor.

- **T:** [Evening lights de Paolo](https://lmms.io/lsp/24762), proyecto original de trance en LMMS, CC BY según ficha (versión no declarada). MMPZ SHA-256 `348d28bd13e38040b43adc552205d2c5b1ea55aec0e7b1c21982de66464bcb02`. Pista 8 en base cero: TripleOscillator con sincronía de osciladores, no FM físico. Arpegiador de LMMS y generación de acordes desactivados nativamente; 64 comandos directos consecutivos de 214,286 ms, 63 fronteras contiguas y sin dos pitches iguales seguidos. No identificar la frecuencia por el nombre del patch.
- **D:** [The worst hardcore song ever de decaf coffee bean](https://lmms.io/lsp/24767), ficha CC BY sin variante declarada, MMPZ `e587cc2ca9f35ebb632afdb5052081be2f100eb436ad106141cc299d3c1e86be`. Pista 5: shaker de la librería de LMMS `drums/shaker01.ogg`, SHA-256 `cda85ddc40d9dc55634cc152128bc398c31de8486fee85f86818312303374e5f`. Solo se usa como control de rol percusivo; no se presume ausencia de estructura espectral o altura.
- LMMS 1.2.2, binario `7a4b1f6b892025e82ec47b364330d1c59ea658239cbede02390981651c750e3e`. Aislar las pistas, preservar automatización y parámetros de instrumento, retirar inserts y dirigir a master seco. Renderizar en dos procesos por stem (`QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render <stem.mmp> -a -s 44100 -x 1 -o <stem.wav>`). Elegir primer bloque de 10 ms a ≥0,001 FS RMS, retroceder a rejilla 400 ms y fijar 14 s. Ventanas T 58,0–72,0 s, D 0–14 s, 617.400 frames float32 estéreo; ambos renders originales igualan PCM íntegro. El pico crudo de D fue **1,34658 FS**, así que la mezcla nativa se bloqueó por la guarda previa.
- **133, derivación de headroom**, congelada antes de inferir: `P=float32(float64(D)*0.35)`, `W=float32(float64(T)+float64(P))`; verificar suma bit a bit y pico ≤1,0 FS sin compresor, limitador, clipping ni adaptación posterior. P pico 0,47130, W pico 0,49055. P/T +6,10 dB RMS global y mediana +6,20 dB en ventanas −20/+60 ms alrededor del comienzo de comandos, por lo que es un control de intrusión fuerte. El criterio original se mantiene fallido, no se reetiqueta D como válido.
- Antes de inferir se congelaron los ejes comando y altura calculada por base. El período corroborado mediante dos espectros Hann de 34 ms y correlación de lag (umbral ≥0,70, magnitud de pico ≥0,28 del máximo) fue en **64/64** una octava por debajo del piano roll, dentro de los cuatro candidatos prefijados. No implica corrección universal de octava. Para las notas completas se puntúa **fin del comando** (±máx(50 ms, 20% de duración), no fin audible, que no está etiquetado. Coincidencia de inicio ±50 ms e identidad una a una; métricas cruzadas con mir_eval. W usa las mismas 64 referencias de T; no se editó ninguna.

La mayor línea espectral en las ventanas secas se sitúa en la altura de piano roll (mediana de proyección relativa 1,000). Sin embargo, la correlación mediana a ese período es **0,198**, frente a **0,999995** a la frecuencia una octava por debajo, donde la proyección mediana es 0,811. A dos octavas por debajo hay repetición de dos ciclos, pero no una componente corroborada (proyección mediana 0,0063). Así se explica por qué la línea espectral dominante no basta para decidir qué período etiquetar; no se atribuye el mecanismo a un operador individual sin una intervención.

## Resultados congelados

TP/FP/FN, sobre el período corroborado, con tiempos de comando:

| Motor | T inicio · F1 | T completa · F1 | W inicio · F1 | W completa · F1 |
|---|---|---|---|---|
| Basic Pitch 0.4.0 ONNX | 64/0/0 · 100% | 63/1/1 · 98,44% | 52/12/12 · 81,25% | 51/13/13 · 79,69% |
| Dettato RAW/REPAIR/GROUPED (cada etapa) | 0/64/64 · 0% | 0/64/64 · 0% | 0/64/64 · 0% | 0/64/64 · 0% |
| v2.77 stock melódico | 64/0/0 · 100% | 64/0/0 · 100% | 64/0/0 · 100% | 64/0/0 · 100% |

Por ser 64 referencias y 64 emisiones admisibles en cada casilla, precisión y sensibilidad coinciden numéricamente con F1 en estos dos extractos. No generalizar a otros timbres, medios comerciales ni mezcla original. En el eje **nominal del piano roll** (también igual al despacho calculado en este patch), Dettato obtiene 64/0/0 en todos los casos y etapas, mientras Basic Pitch y v2.77 tienen cero coincidencias. Su elección de octava ocurre ya en RAW: **0 identidades ganadas o perdidas por REPAIR** en cualquiera de esos ejes. Una sola etiqueta GM80, no una corroboración de instrumento. Las 64 emisiones de los observadores coinciden con el camino stock; no cambiar el selector ni corregir octavas globalmente.

- **Oportunidad selectiva de Basic Pitch:** 45 rechazos primarios por duración en T, 73 en P y 102 en W; P por sí solo emite cero notas. Los 12 ataques correctos que desaparecen entre T y W presentan **exactamente un** rechazo primario cada uno a la altura corroborada y dentro de ±50 ms: dos de 5 tramas, seis de 6, tres de 7 y uno de 8. Ninguno tiene una emisión stock de otra altura dentro de esa misma ventana. Esto confirma la presencia de propuestas internas, no que tengan finales correctos ni que se puedan aceptar sin falsos positivos. No se rescató ninguno ni se redujo el mínimo. Solo 5 rechazos son iguales T/W en altura, inicio y fin; de P a W solo 1 coincide de forma exacta. La percusión modifica el decodificador, no se limita a añadir sus candidatos: 15/64 emisiones stock son exactamente iguales T/W. En T la única nota completa perdida acaba prematuramente, al borde extremo de la ventana (comando 14,000 s, Basic Pitch 13,893 s), se conserva en las métricas y no se presume cola más allá del recorte.
- **PHASE-COH-RELEASE-79** congelado: en T las 320 emisiones reunidas (distintas representaciones de 64 notas, no casos independientes) están por debajo de 260 ms; todas se abstienen. La [variante corta 134](PHASE-SHORT-GEOMETRY-134.md) abre el criterio temporal para 316 emisiones, sin proponer finales nuevos. No se habilita el modo corroborado sobre las emisiones de W, porque la fuente de una detección individual no queda demostrada por conocer las dos pistas.
- Coste observado en los mismos WAV: Dettato 2.0.1/Torch 2.7.1 CPU, T 69,68 s /1.562 MiB y W 73,83 s /1.682 MiB; Basic Pitch 0.4.0/ORT 1.20.1 CPU tras cargar sesión, T 0,455 s /262 MiB, W 0,223 s /299 MiB; v2.77 T 10,70 s /379 MiB y W 10,87 s /406 MiB, modo melódico con BPM140 y remuestreo estéreo16k, no exportación, hardware ni percusión propia. Cero caídas en estos dos casos, que no se cuentan en el QA privado de estabilidad.

## Integridad y transferencia

| Artefacto | SHA-256 |
|---|---|
| Plan 132 / congelación nativa | `417f7320d10fd341348c8f9b95d3331ac1ff73d9a9a49da8cb579269bf42198b` / `3e23083a5b53d1e7a6563d1f774cafd10e262cfc9804c01dbbb415b1f6f366f2` |
| Plan 133 / congelación derivada | `4a6b58e3f4be409078b60be3a929b60059798ef8a7724e37f962ba17a769d55c` / `6b05932de577e654229e586f6120362d41c12e9222e7097b2658fc7b0ad11afe` |
| PCM T / D original bloqueado | `070724ec44757219534de71840e11188bf8e434c7345da64e5539dd85b122912` / `c192f17f0e791118ecb87de33d9014719e84da452899446860514f36d26353c6` |
| PCM P / W | `b577afde5a0460ffebc56ce992c921aa97efa7da0a20728536b4fa3cdd55d42b` / `68303fbd04fe2bed19176cf45e86d49cbe3872b516951671dc8e68137ef9dcb5` |
| Referencias T y W / métrica | `640557af6e237d825e95bdb0748dd802888c22a72fa67c01d251c91e69b4c6f5` / `c4367af51dc131a92320d14314c93951f01560ae9fc1e19a0745becee1675f52` |
| Trazas Dettato T / W | `f65f846d6dc71c7caac0878955962c93b1a211d29d838d1cafa028588089561f` / `30f26c188e8e589204abc04bc00ced2280bede93d372ad86be570fd8fcacac94` |
| Censo causal de candidatos | `dd25eef648f380b1310aa0a04bbb05d22ef5ec06de452b31b0f196136c59194b` |

Dependencias: LMMS GPL-2.0-or-later, Basic Pitch Apache-2.0 y Dettato según revisión auditada, Python/NumPy/SciPy/mir_eval. No se redistribuyen el sample, proyectos, rendiciones, notas, pesos ni código privado. Para un recuperador nuevo, usar los doce rechazos como **desarrollo** si los usa para diseñar parámetros y reservar un productor/cadena nuevo para evaluar; protección de vecinos, identidades ya válidas, ecos, shaker P y falsos ataques como negativos. No modificar rama Codex ni maestro.

# TECTONIC-COMMON-230: matriz de cuatro motores sobre el PCM histórico

**PASS para comparación e identidad de entrada. Ningún corrector activado.** Se ejecutaron Basic Pitch 0.4.0, Dettato 2.0.1 (RAW, REPAIR y GROUPED), YourMT3+ y v2.77 melódico sobre el mismo WAV de [223](TECTONIC-HISTORICAL-RECLIP-223.md). Son 13,7143 s de un proyecto LMMS, no una grabación comercial ni una reserva nueva.

## Geometría y reproducción

Render completo resuelto SHA `4966d7cead5ded924658827f686258b2693b763757ce54df651f04ccfc1e8bea`, proyecto SHA `77e2dd014b7dfa38e387fa2ae8124fe305aafc89233f14be9e6cfbeeb55d05c9`. Recorte `[604800,1209600)`, 604.800 tramas a 44.100 Hz, 2 canales F32; WAV `61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8`; PCM `63d197a8f2e6b09ffc6bcb32dcf0e927447e40ca2dbd613843db5a0d70739bd1`. Reejecutar la receta 223 con la copia autorizada del render resuelto; un render diferente no se acepta por nombre. No saturar picos >1 FS ni normalizar. El modo privado leyó el maestro v2.77 congelado; no se modificó ni se distribuye.

Referencias SHA `84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386`: 190 comandos de tres pistas tonales (7, 8, 9; índices LMMS), 174 dentro de las guardas históricas. Mantener el bombo en el audio, no puntuar hits sin etiquetas. Descartar de la puntuación eventos no físicos o fuera de ámbito; informar ambos recuentos. Inicio ±50 ms, fin ±máx(50 ms, 20 % del gate), altura del comando nativo tras base de pista y emparejamiento uno a uno cotejado con mir_eval. El fin no significa cese acústico. Los falsos positivos son **detecciones no emparejadas en el ámbito anotado**, no una afirmación instrumentada sobre todas las fuentes.

### Preprocesamiento y recursos x86-64

| Motor | Ruta congelada | Carga / inferencia (s) | RSS MiB |
| --- | --- | ---: | ---: |
| Basic Pitch 0.4.0 / ORT 1.20.1 | Media F32, polifásico 22,05 kHz, CPU 2 hilos; 0,5/0,3/11 stock | no separada / 0,44 | 261,0 |
| Dettato 2.0.1 / PyTorch CPU 2.7.1 | SoundFile media F32, SoXR HQ 16 kHz, percusión a 44,1 kHz; retune ratio 1 | 2,20 / 72,22 | 1.612,5 |
| YourMT3+ / PyTorch CPU 2.7.1 | Media F64, polifásico 16 kHz, F32; adaptador y tensores de 229 | 7,40 / 5,77 | 841,4 |
| Maestro v2.77 | Polifásico estéreo F64 16 kHz, BPM 140, ruta melódica | no separada / 13,73 | 402,8 |

Ejecuciones parcialmente concurrentes en x86-64, no comparación de latencia controlada ni rendimiento de Pi 4. El adaptador de YourMT3+ avisó de pico >1 en su entrada sin normalizar; se mantuvo el preprocesamiento fijado. El gancho Python bloqueó conexiones durante inferencia, no es aislamiento del SO. Los SHA por ruta están en [evidencia 230](TECTONIC-COMMON-EVIDENCE-230.json) `8e0141a8f1d32c20effb8fb513a7a93b9d54c0fadc7ab38532ac3b9522ccb9aa`. Licencias de código/pesos y versiones en el [perfil Pi 4](RPI4-SCIENCE-MATRIX-15B.md); proyecto/renderer según [reproducción LMMS](LMMS-RENDER-REPRODUCTION.md). No se redistribuyen audio, referencias ni pesos.

## Resultados, no globales

| Motor/etapa | Altura/inicio TP/FP/FN · F1 | Completa TP/FP/FN · F1 |
| --- | ---: | ---: |
| Dettato RAW | 157/50/17 · 82,41 % | 148/59/26 · 77,69 % |
| Dettato REPAIR y GROUPED, cada una | 144/16/30 · 86,23 % | 144/16/30 · 86,23 % |
| Basic Pitch | 143/20/31 · 84,87 % | 104/59/70 · 61,72 % |
| YourMT3+ | 54/116/120 · 31,40 % | 28/142/146 · 16,28 % |
| v2.77 | 41/33/133 · 33,06 % | 13/61/161 · 10,48 % |

Precisión/sensibilidad completa de GROUPED: 90,00/82,76 %; Basic Pitch 63,80/59,77 %; YourMT3+ 16,47/16,09 %; v2.77 17,57/7,47 %. Trazadas 170 tonal/1 percusión en GROUPED, 173 tonal/109 percusión en YourMT3+; percusión separada, no descartada de la contabilidad. Tonales brutas de BP/v2.77: 173/78. Las tres rutas Dettato no son motores independientes.

- **Complementariedad validada solo a posteriori:** BP y GROUPED comparten 114 ataques y 83 completas, con 29/21 identidades respectivamente que BP acierta y GROUPED no. Entre los cuatro motores, solo GROUPED y BP obtienen identidades exclusivas (24/19 ataques, 55/16 completas); 21 ataques y una nota completa son comunes a los cuatro. Oráculo: 173/174 ataques y 165/174 completas presentes en alguna salida, es exclusivamente un **techo de sensibilidad** con referencia, no un motor ni una estimación de precisión. Sin coincidencias de emisiones no emparejadas entre BP y GROUPED bajo mismo pitch/±50 ms; sí hay 15 entre GROUPED y YourMT3+ en cada eje. No ampliar semántica más allá de las pistas anotadas.
- **Dettato:** RAW→REPAIR pierde 13 ataques y 9 completas, todas las pérdidas vinculadas a token por debajo del umbral de puntuación; REPAIR recupera 5 completas y reduce los no emparejados de 59 a 16. REPAIR→GROUPED no cambia identidades puntuadas. Entre las 157 coincidencias de inicio RAW hay nueve finales prematuros; conservar RAW globalmente degrada. La prueba [232](DETTATO-DUAL-BOUNDARY-232.md) ensaya rescate selectivo sin tocar REPAIR.
- **Basic Pitch:** de 31 omisiones de inicio, 14 tienen soporte de trama ≥0,3 pero ningún pico primario ≥0,5 en ±50 ms; 11 tienen candidatos rechazados por duración que seguían cortos sin máscara; 6 tienen al menos un rechazo cuyo recorrido original sin borrado superaba el mínimo. Son mecanismos observados del decodificador, no garantía de nota recuperable. La traza reprodujo exactamente la salida stock. Total 119 rechazos primarios por duración; no son 119 omisiones reales. De 143 parejas de inicio, 18 finales tardíos, 21 prematuros, 104 dentro de tolerancia. Un evento distinto cerca o una nota anterior que cruza el ataque son geometrías, no prueba de octava, reataque, interferencia ni identidad de instrumento.
- **Límite:** no hay anotación de golpes, síntesis o roles que permita afirmar atribución instrumental ni separar en este recorte todas las causas de interferencia armónica/percusiva. No se asignan causas por propiedad de GM. El índice separa rechazos y oportunidades.

Plan `2f94a07e9e0bfeff9d1a3a071927337109ae2a5da84138cd062d4677e0a6c04d`; controladores de inferencia BP/v2.77 `3b4efefc1fe70bc463107cd8f7fad4d5210704d4fe8a4ffce585e83e02ced37c`, Dettato/YourMT3+ `21766f06c159fe01cbf6c635c3b8a60c8be6d0752355559e4a3ca15695881e6a`; traza BP `8945a8efc2fff47263f1d56549d979baa640f1df8a21563c9e8a8318f31f832b`. Para reproducir la traza, capturar desde el decodificador de origen las variables de cada descarte previo al `continue` de longitud, recalcular el mismo recorrido sobre la matriz sin borrado y exigir igualdad de notas con y sin trazas. Handoff: solo métricas/contratos públicos y entradas legítimas ya autorizadas; sin trasladar la copia privada del render. Rollback: usar solo las salidas stock. `confidence:null/BLOCKED_FOR_SELECTION`.

# MOMO-DOUBLE-BASS-KICK-94

04/12/2026 · External Intelligence Fase 11 · validación acústica independiente

**PASS para reproducir el diagnóstico y verificar la ruta de altura de este banco; BLOCKED para corrección musical o selección.** STAB-277-EMPTY-MASK recibe una verificación independiente de estabilidad, no de precisión. Ni el motor estable ni la PR #119 se modificaron.

En A+K, Basic Pitch pasó de 31 a 0 notas completas correctas sobre las mismas 46 referencias de A; Dettato conservó las 46 sin falsos positivos. Al sumar ambas capas de bajo y bombo, Dettato obtuvo 81/82 notas completas y dos falsos positivos (F1 98,18 %), dentro de estos dos renders. Ninguna de estas cifras es una certificación global.

## Hipótesis y protocolo

Separar el efecto de añadir otra voz grave (B) del que causa el bombo (K) sobre las duraciones y los reataques del bajo A. El material es el arreglo humano de [Momo64, *esp*](https://lmms.io/lsp/index.php?action=show&file=1534), demo con licencia Artistic 2.0 según el [inventario de LMMS 1.2.2](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). Son renders de sintetizadores software, no grabaciones de bajo o sintetizador físico ni mezclas comerciales. Los dos extractos son de un mismo autor y no miden generalización entre productores.

- Fuente: `data/projects/demos/Momo64-esp.mmpz` en la distribución oficial LMMS 1.2.2 / `94363be152f526edba4e884264d891f1361cf54b`. Archivo zlib precedido por cuatro bytes de longitud. Pistas XML base cero 0 «analogue bass», 1 «bass3 analog», 11 «kick_hiphop01.ogg». Tramos semiabiertos de ticks originales `[9984,10752)` y `[3840,4224)`; notas positivas no silenciadas, sin recortar ningún gate. No exportar el proyecto ni los medios.
- Abrir una copia por tramo y pista: dejar una sola pista con su instrumento, preset, volumen y notas; retirar la automatización y los controladores globales del render causal; fijar el inicio con 96 ticks de preentrada, 138 BPM, 48 ticks por negra, pitch maestro 0. En K resolver el sample del paquete a ruta absoluta. No heredar automatización ni conservar la mezcla master del proyecto original. Cada copia conserva una pista maestra de ganancia unitaria y sin FX.
- Ejecutar, en dos procesos por vía (repeticiones secuenciales), `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy squashfs-root/AppRun render PROYECTO.mmp -a -s 44100 -x 1 -o VIA.wav`. Se comparan los float32 PCM, no los metadatos RIFF. Seis pares exactos. Por tramo, construir A, B, A+K, A+B y A+B+K con las mismas vías, sumar estéreo float64 y convertir una vez a float32; sin normalización por condición. Ganancia común 1 en ambos tramos. No hay mezcla desconocida ni preprocesado universal.
- Las referencias guardan por separado clave XML, tiempos de comando y mapeo de altura. La hoja congelada original conserva `key+12` como codificación nominal; **no es el comando Zyn**. Referencia de diagnóstico de interpretación de estos presets: `key - (basenote - 57)` con los límites de la clave de LMMS; ambas bases son 57, sin trasposición global. [InstrumentTrack.cpp](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/InstrumentTrack.cpp) aplica la trasposición, [ZynAddSubFx.cpp](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/zynaddsubfx/ZynAddSubFx.cpp) no suma 12 y [LocalZynAddSubFx.cpp](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/plugins/zynaddsubfx/LocalZynAddSubFx.cpp) pasa la misma clave a `noteOn`. El espectro aislado lo corrobora, p. ej., XML 40 → ~82 Hz en A, XML 52 → ~164 Hz y armónicos en B. A también tiene energía fuerte a la mitad de frecuencia. Esto **no** determina un único F0 perceptivo en cada ataque ni se extiende a TripleOscillator u otros plugins. El mapa alternativo se derivó tras detectar el problema en los espectros y se registra sin cambiar la hoja nominal; los resultados no sirven de certificación ciega.
- Altura exacta en semitonos, inicio ±50 ms, fin ±máx(50 ms, 20 % del gate). Asignación uno a uno comprobada con `mir_eval 0.8.2`, sin seleccionar solo positivos. El final evaluado es el del comando, no un final audible. Reataque = nueva nota de la misma altura en una pista cuyo inicio coincide con el fin del comando previo. K no se anota como nota tonal y sus detecciones no atribuibles cuentan como FP. No usar la referencia como entrada del motor. Por diseño no hay predicciones de confianza nuevas; permanece `confidence:null` y `BLOCKED_FOR_SELECTION`.

## Evidencia

Se conservan 30 y 16 comandos de A, 24 y 12 de B, y 13 y 6 reataques contiguos de A. La adición del bombo modifica los resultados aun con A bit a bit idéntico. En 23 de los 46 ataques de A coincide un golpe; la mediana de la razón de amplitud A/K en la frecuencia de despacho, ventana Hann de +15 a +115 ms, es −5,18 dB si coincide, +35,58 dB si no. No es una variable de decisión: algunos ataques perdidos no coincidían con bombo. La energía a media frecuencia y las identidades de la voz de origen no se convierten en reglas de transposición o separación.

La tabla usa la altura de despacho Zyn. Cada celda es **TP/FP/FN de inicio · TP/FP/FN de nota completa**; F1 se deriva como `2TP/(2TP+FP+FN)`. Un error de ejecución no se contabiliza como cero notas.

| Tramo/condición | Basic Pitch | Dettato reparado/agrupado | v2.77 |
|---|---|---|---|
| 1/A | 28/22/2 · 25/25/5 | 30/0/0 · 30/0/0 | 0/122/30 · 0/122/30 |
| 1/B | 24/2/0 · 18/8/6 | 24/0/0 · 24/0/0 | 20/3/4 · 15/8/9 |
| 1/AK | 5/11/25 · 0/16/30 | 30/0/0 · 30/0/0 | Error WAV→CSV confirmado |
| 1/AB | 41/13/13 · 25/29/29 | 54/0/0 · 54/0/0 | 17/44/37 · 14/47/40 |
| 1/ABK | 29/15/25 · 14/30/40 | 54/0/0 · 54/0/0 | 13/36/41 · 7/42/47 |
| 2/A | 9/15/7 · 6/18/10 | 16/0/0 · 16/0/0 | 0/63/16 · 0/63/16 |
| 2/B | 12/1/0 · 10/3/2 | 12/0/0 · 12/0/0 | 7/0/5 · 7/0/5 |
| 2/AK | 3/7/13 · 0/10/16 | 16/0/0 · 16/0/0 | Error WAV→CSV confirmado |
| 2/AB | 21/6/7 · 14/13/14 | 28/1/0 · 27/2/1 | 10/14/18 · 7/17/21 |
| 2/ABK | 13/13/15 · 6/20/22 | 28/1/0 · 27/2/1 | 6/18/22 · 5/19/23 |

### Identidades y coste

Para seguir solo la voz A con denominador 46, se informa cuántas identidades gana (+) y pierde (−) al mantener los mismos PCM del bajo. Los efectos de una segunda voz no se evalúan sumando aciertos de B a los de A.

- Basic Pitch, A → AK: inicio +0/−29 (8 conservados); nota completa +0/−31 (0 conservadas).
- Basic Pitch, A → AB: inicio +3/−8 (29 conservados); nota completa +3/−16 (15 conservadas).
- Basic Pitch, AB → ABK: inicio +3/−23 (9 conservados); nota completa +1/−16 (2 conservadas).
- Dettato, A → AK: inicio +0/−0 (46 conservados); nota completa +0/−0 (46 conservadas).
- Dettato, A → AB: inicio +0/−0 (46 conservados); nota completa +0/−0 (46 conservadas).
- Dettato, AB → ABK: inicio +0/−0 (46 conservados); nota completa +0/−0 (46 conservadas).
- Basic Pitch, CPU local: mediana 0.26 s de inferencia, máximo RSS de proceso 280 MiB (10 condiciones válidas; ejecuciones concurrentes, sin tiempo de inicialización del modelo).
- Dettato, CPU local: mediana 65.02 s de inferencia, máximo RSS de proceso 1643 MiB (10 condiciones válidas; ejecuciones concurrentes, sin tiempo de inicialización del modelo).
- v2.77, CPU local: mediana 8.92 s de inferencia, máximo RSS de proceso 428 MiB (8 condiciones válidas; ejecuciones concurrentes, sin tiempo de inicialización del modelo).
- En estas ocho condiciones con A, los recuentos de Dettato son iguales en las etapas cruda/reparada/agrupada; el buen resultado no se atribuye al reparador.

Basic Pitch 0.4.0, ONNX Runtime 1.20.1 CPU, pesos SHA-256 `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`; procesamiento mono 22.050 Hz, onset 0,5/frame 0,3, longitud 11 frames. Los diez resultados se repitieron exactamente salvo tiempos/RSS. Dettato 2.0.1, PyTorch 2.7.1 CPU, mono 16 kHz, revisiones de pesos a0d1e354/5633f28e/5a94cea2 (Apache-2.0 según tarjetas), etapas de transcripción original/reparada y agrupada conservadas; no se autoelige la variante. v2.77 original del maestro congelado, análisis estéreo remuestreado a 16 kHz a 138 BPM. No se redistribuyen pesos o material del maestro.

### Estabilidad WAV→CSV

- Tramo 1, A+K: el CLI original termina con código 1 en la reducción armónica y deja solo cabecera. RC1: código 0, 81 filas con intervalos válidos. Mismo SHA-256 de WAV `d2736e142145a6cdc2ff948c21e9797230234631f44e4f63387383c5834360f8`.
- Control A sin bombo, tramo 1: ambos binarios exportan 122 filas e idéntico CSV SHA-256 `625a351c6b686e67349ef3b205627a4378f9a2476e8871672493ecfa8955ff91`.
- Tramo 2, A+K: el CLI original termina con código 1 en la reducción armónica y deja solo cabecera. RC1: código 0, 46 filas con intervalos válidos. Mismo SHA-256 de WAV `9138a1337465797069a42f570bdc2ae291f693c2c077acd7e6361d28e73d2598`.
- Control A sin bombo, tramo 2: ambos binarios exportan 63 filas e idéntico CSV SHA-256 `23a5607381d12580264f23a66c5d27d922e4939c2c78e4b77940e043ddcc22a8`.

El fallo no es silencio ni «sin notas»: el proceso falla y deja una salida incompleta. Recuperar la exportación no demuestra fidelidad de esas filas. Estos dos casos externos no se añaden a las 89 regresiones privadas. No hay certificación v2.78.

### Hashes y vectores de reproducción

- Proyecto comprimido: `e6e2fc135fa7640668810ecb2f4a5d328f6b9956cd37f5a5bd50bf5a1ba1ea83`.
- AppImage: `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`.
- Sample de bombo oficial: `f26cdc6eb1286693235698eddfca75f6c5cc1d83bbf3d35fc0a779d0887bf12f`.
- `plan.json` (evidencia de laboratorio privada): `163097ffe62fc19d81162c878da5c850f593dd4765e54c673606cd0fd5f7e06c`.
- `pitch-route.json` (evidencia de laboratorio privada): `fdbd1ed24a5a40eead27aae3e593391091b95cf4bfb19c1dd76d840438ccc31d`.
- `audio-lock.json` (evidencia de laboratorio privada): `762aafc78e7e71ddeb59e4d196bcf6c336aff5c7c594fc6568d5b52cd3d4fd22`.
- `bp-replay-lock.json` (evidencia de laboratorio privada): `393ed7410cdd11e6121b8f5d90ec7fac251768b0d3265576eaf724dbcd224f60`.
- `harmonic-diagnostic.json` (evidencia de laboratorio privada): `bdf2e0f770d8ba401453e87ffb00e47a1f859c5ac8314c7a9d352781b02c655c`.
- `report-zyn.json` (evidencia de laboratorio privada): `25569a3bd653d7ba9236af6c35fa14b0020d3a2b20e1a06cae8034bd942f9ecf`.
- `report-nominal.json` (evidencia de laboratorio privada): `99ffdf3264308d0ce34f5cc0c88a3cbe7c91ab6f5d20c14185fcbe69f2d2c99d`.
- `cli-report.json` (evidencia de laboratorio privada): `8984c01322a882a968c4b851dc2d08caebcb60297138d5253f14915467291edb`.

| Vector | Frames estéreo | SHA-256 de PCM float32 little-endian intercalado |
|---|---:|---|
| 0-A | 460032 | `76ac08015d4cae88cf6d15266ffad2ffe785523624938e886cc8bd602b4bc07c` |
| 0-AB | 460032 | `f55e6394d26901d25649f0e7e74231b8ceb59fba5fb9af4b7494eac06a58099a` |
| 0-ABK | 460032 | `98e96fe5477ec9c4a1aa108bf1f7cd659a0c8cbfb4834eb1fcb9fe9000c054e3` |
| 0-AK | 460032 | `ff89ed6f692677451b3f0cb8361d464a12783297a847df3ee9cc4c77449b19a0` |
| 0-B | 460032 | `c8beb8a29cc97e13acb07fd15b640e82952db755d858681adcbdf380a7a31950` |
| 1-A | 306688 | `bcacf6accd24ac55ea4e0149e81f9e77c99ff7f95d5370947821b53df3c39c66` |
| 1-AB | 306688 | `929073212d0d8d42a7f52bd63bfbae2a057782198b27b46f965ad3bc5713b565` |
| 1-ABK | 306688 | `529861fec695e15d724866e6078cb6e121b491c9c9ee263c83f91d702fe95b70` |
| 1-AK | 306688 | `67c5a4c57a5c03ff7cf801e02c754516707f0ff38df3db56efa00c400c01a2fb` |
| 1-B | 306688 | `692c88efa2077ba875b223721bdfe5ecb0b8eb0b5ee37f9beddf9cb3f31160df` |

### Puerta de transferencia

**PASS**: validar el despachador de notas de Zyn de esta versión al construir referencias de prueba y conservar ambos campos. Entrada: versión fijada, tipo de plugin, clave original, nota base, pitch maestro. Salida: clave de despacho, referencia nominal intacta y procedencia. Abstenerse si no consta la cadena o si el instrumento aplica una transformación interna no verificada. Son vectores observables del motor, no identificación de una nota audible.

**PASS**, acotado: dos recuperaciones adicionales del guard de estabilidad conocido, dos CSV de control sin cambios. **BLOCKED**: ninguna regla de corrección de octavas o finales; no propagar ajustes ni clasificar un único resultado como prueba entre productores.

### Reproducción independiente 224 y control 226

La [receta 224](MOMO-PCM-REPRODUCTION-224.md) reprodujo 10/10 hashes históricos a partir de LMMS y recursos oficiales. Mantener el clip en tick cero y desplazar cada nota por 96 ticks de preentrada; el control con clip desplazado es 76.800 tramas más corto. Existe un manifiesto compatible por condición. Los recuentos de Dettato en 1-AB y 1-ABK volvieron a coincidir en [226](MOMO-ALTERNATE-DURATION-226.md); YourMT3+ no añadió identidades válidas. No reinterpretar como validación independiente sobre otro productor.

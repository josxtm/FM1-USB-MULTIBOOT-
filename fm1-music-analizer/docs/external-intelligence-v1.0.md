# EXTERNAL INTELLIGENCE v1.0

Fecha: 2026-12-03 UTC. Estado: **activo, en evaluación**. Sin compilación nueva ni cambios del motor. El maestro privado v2.77 sigue congelado (SHA-256 `1822767dcca512bde189b880ec78634f40265135751b583ab94462a820f74cf0`); si aparece un sucesor verificable, se conserva íntegro y se añade como referencia versionada.

**Vigente desde el 6 de diciembre de 2026 UTC: [directiva MSI Windows/CUDA](PLATAFORMA-MSI-WINDOWS-CUDA.md).** Objetivo único: Windows x86-64, 16 GB de RAM, GTX 1060 de 6 GB (Pascal `sm_61`), CPU/CUDA y operación offline. Raspberry Pi 4, ARM64 y el límite experimental de 2,5 GiB son históricos; no condicionan nuevos ensayos. Esta nota no reabre la [fase 16O](PHASE16O-FINAL-306.md).

**Filtro de External Intelligence (10 % del esfuerzo Dot):** admitir una hipótesis nueva con utilidad musical medible antes de evaluar otro modelo. Para el perfil operativo, documentar código/pesos, licencias, hashes y la compatibilidad de los binarios y operadores concretos con Windows y Pascal; no incorporar un candidato incompatible. Mantener el modo CPU como línea de contraste y exigir prueba offline CPU/CUDA y regresiones por identidad antes de declarar paridad. Ver [pruebas y prioridades](PLATAFORMA-MSI-WINDOWS-CUDA.md). Todo lo que sigue conserva su fecha y su entorno originales.

## Fases y puertas de aceptación

1. **Admisión.** Fijar revisión de código, origen y hash de pesos, licencia de cada componente y dataset, dependencias, límites de entrada y entorno CPU/GPU. Documentar PASS/FAIL/SKIPPED de preparación, ejecución y offline; no instalar en el maestro.
2. **Banco común.** Congelar WAV y referencias con hashes, manifiesto, identificadores y condiciones de uso. Cada motor recibe el mismo audio y se evalúa con el mismo MIDI; si requiere otra tasa, solo el adaptador resamplea. Separar reproducción, desarrollo y reserva independiente. Reservar por pieza/autor o familia de timbre, verificar solapamiento conocido con entrenamiento por motor y marcar desconocido donde el inventario no sea auditable. Ningún ajuste de umbral usando reserva.
3. **Comparación.** Motor propio, transcriptores directos y, por separado, separador + transcriptor o reparador de eventos. Puntuar precisión, sensibilidad y F1 de altura exacta con inicio (±50 ms) y de nota completa (fin ±50 ms o 20 % de duración si es mayor), con emparejamiento uno a uno. Para instrumentos, publicar F1 por familia GM y por programa cuando haya etiquetas compatibles; percusión por separado. Sin etiquetas o sin salida instrumental, N/D. Medir carga fría, latencia, factor tiempo real y RSS máximo por proceso; registrar threads, backend y GPU/VRAM si procede. Probar sin acceso a red tras preparar pesos.
4. **Integración.** Solo si mejora las métricas pactadas en una reserva independiente y no degrada la ruta propia ni los casos protegidos de v2.77. Guardar ruta propia, modo experimental, trazabilidad del resultado, degradación comprensible y posibilidad de revertir. No dar por aprobado un híbrido si solo aumenta sensibilidad y empeora el F1 completo. No declarar 100 % sin validación independiente reproducible, cero falsos y cero omisiones en el alcance pactado.
5. **Timbres FM.** Investigar por separado estimación de parámetros y recreación acústica. Usar notas aisladas de un sintetizador de referencia, presets propios/calibrados y pruebas con alturas, velocidades y duraciones reservadas. Comparar espectro, envolvente y respuesta a la velocidad al re-renderizar; parámetros plausibles pueden no ser únicos. Dexed/DX7 o Vital no equivalen a presets del FM‑1. No escribir en hardware, bootloader ni firmwares originales. Diseño offline como objetivo, no todavía validado en Android.

## Inventario inicial de los 12 repositorios

Las licencias de código no se presumen aplicables a todos los pesos, datasets o componentes incluidos. Los requisitos del autor no son mediciones nuestras.

| Fuente primaria y revisión corta | Función y entorno | Estado y límites |
|---|---|---|
| [Dettato](https://github.com/kobimusic/dettato/tree/097b0bd3061ff367e36d4f9a1b9970aa0a62ae1a) · 097b0bd | Cuatro etapas: notas, reparación, agrupado, percusión. Python ≥3.10, PyTorch ≥2.2, SciPy, soxr, SoundFile y safetensors. CPU disponible; autor recomienda CUDA, también MPS. Percusión requiere fuente ≥40 kHz. | Código y pesos declaran Apache-2.0; algunas fuentes de entrenamiento tienen términos no comerciales. Cuatro modelos descargados y verificados por SHA-256; cargar desde disco. Prioridad de comparación multicanal por instrumento. |
| [mshoxxDB](https://github.com/mic-tae/mshoxxdb/tree/e95ca88ea283b379039366be9111311a839a0f31) · e95ca88 | Banco de música producida en Reason. FLAC y MIDI por pista; no es un transcriptor. | [v1.2 de Zenodo](https://doi.org/10.5281/zenodo.19599752), CC BY-NC-SA 4.0. Uso de investigación documentado, sin redistribuir audio ni MIDI. Reservas diagnósticas separadas; MIDI de control puede estar octavado respecto al audio. |
| [Basic Pitch Python](https://github.com/spotify/basic-pitch/tree/fa5997af0a8210982619003269994a1be25eddf3) · fa5997a | Polifónico sin identidad instrumental; ONNX CPU, TFLite, TF o Core ML; entrada mono 22,05 kHz. | Apache-2.0; versión comparada 0.4.0 ONNX, local. Apto como referencia ligera; no se adopta sin comparar. |
| [Demucs](https://github.com/facebookresearch/demucs/tree/e976d93ecc3865e5757426930257e200846a520a) · e976d93 | Separador de pistas; PyTorch, torchaudio y FFmpeg según formato. CPU o GPU; GPU de 3 GB en condiciones reducidas o alrededor de 7 GB por defecto según su documentación. | Código MIT; archivado. El mantenedor indicó [uso científico para los pesos preentrenados, no cubiertos por MIT](https://github.com/facebookresearch/demucs/issues/327). No incorporarlos al producto; una pista «other» tampoco identifica timbres. |
| [MT3-Infer](https://github.com/openmirlab/mt3-infer/tree/2ea7d3ebbce9ea7bb65110a779e59ac357f2d7e4) · 2ea7d3 | Adaptadores PyTorch para MR-MT3, MT3-PyTorch y YourMT3; gestiona pesos. No cuenta como modelo adicional. | MIT para el envoltorio; el repositorio declara código vendorizado sin licencia para MT3-PyTorch, MIT para MR-MT3 y Apache-2.0 para su variante de YourMT3. Aislar backend, cotejar derechos antes de integrar; consumo aún no medido. |
| [YourMT3](https://github.com/mimbres/YourMT3/tree/8a4fbcabdf660f9f06bcb6f12bbf00d9b3139b98) · 8a4fbca | Transcripción multitarea por instrumento, con checkpoints distintos según variante. Ruta PyTorch; documentación muestra demo con GPU. | GPL-3.0 del repo directo. No intercambiar con la licencia de un árbol vendorizado o del Space; revisar checkpoint y compatibilidad de distribución por separado. |
| [MuScriptor](https://github.com/muscriptor/muscriptor/tree/2d8f3289cd65b743fb2aee9ce78131214a744ca4) · 2d8f328 | Transcriptor de 103 M, 307 M o 1,4 B parámetros. El autor recomienda small para CPU; large para GPU. | MIT para código, CC BY-NC 4.0 para pesos con aceptación requerida. Pendiente de acceso autorizado; no aceptar condiciones ni incluir pesos por defecto. |
| [ZFTurbo MSS](https://github.com/ZFTurbo/Music-Source-Separation-Training/tree/a939b38dcf606c6e444aadacd133ef741e4df507) · a939b38 | Banco de arquitecturas de separación; PyTorch ≥2.6 y torchaudio compatible. Las configuraciones de entrenamiento usan como referencia una A6000 de 48 GB, no es un mínimo de inferencia. | Código MIT; licencias, formatos y coste dependen del checkpoint. El autor [declaró MIT para los pesos de Mega 53](https://github.com/ZFTurbo/Music-Source-Separation-Training/issues/245); no certificó derechos sobre todos los audios de entrenamiento. |
| [Sound2Synth](https://github.com/Sound2Synth/Sound2Synth/tree/44d9176176d794f7fe3ec96573ce758f4a56896c) · 44d9176 | Predicción de parámetros FM en Dexed. PyTorch/Lightning, flujo original PyAU/macOS y alternativa de plugin; GPU recomendada para entrenar. | Sin licencia explícita del repo principal ni checkpoints de inferencia localizados en esta revisión. Referencia de investigación; no incorporar código ni presumir ejecución. |
| [Syntheon](https://github.com/gudgud96/syntheon/tree/8a7f5c32ee7e704b3553cc75074bb7db4921da52) · 8a7f5c3 | Estima presets; Vital soportado, Dexed en desarrollo. Torch/librosa y dependencias de audio. | Apache-2.0 para el repo; árbol contiene ficheros de checkpoints y presets, revisar términos de cada uno. Vital no es evidencia de reconstrucción FM. |
| [mir_eval](https://github.com/mir-evaluation/mir_eval/tree/862261303e42a24bb7eec6333df03d7100af5f93) · 8622613 | Evaluador CPU (NumPy/SciPy), no motor de inferencia. | MIT; usar como contraste del emparejamiento en escenarios con el mismo tratamiento de bordes y tolerancias. |
| [Basic Pitch TS](https://github.com/spotify/basic-pitch-ts/tree/2d498f82b61c71898edf0e8dd661b99076676c8b) · 2d498f8 | TensorFlow.js y Tone MIDI; candidato para navegador offline. | Apache-2.0 para el repo. Es de la misma familia que Python; comprobar paridad, memoria y empaquetado local antes de pruebas Android. |

## Banco común inicial

Seis ventanas mono de 30 s de Beneath, Ecco y Uridium 2 de mshoxxDB v1.2. PCM16 canónico a 44,1 kHz; misma etiqueta de control para todos. 1.038 notas melódicas evaluables, sin equiparar el MIDI suministrado a altura acústica certificada. Sin etiquetas de percusión o instrumentos GM compatibles para estas mezclas. Se usa como diagnóstico ya visto, no como reserva final. Mantener el banco FluidSynth y el banco de FM‑1 emulado con etiquetas exactas como perfiles separados, y la regresión histórica sin cambios.

No se publican ZIP, códigos de la aplicación, pesos, WAV, MIDI, datos privados ni ubicaciones privadas. Solo guion, procedencia y métricas agregadas según [FM1 DOCUMENTATION STANDARD v1.0](../../FM1-DOCUMENTATION-STANDARD.md).


## Primer corte medido: comparación lado a lado (2026-12-03 UTC)

**PASS**: mismo manifiesto, mismos WAV y referencias verificadas por hash (manifiesto SHA-256 `6b9946f207e4702ff09051b522893583cc5fab7ab67aab5b17daea63e49f09ac`). Licencia del archivo oficial de mshoxxDB comprobada. Las cinco fuentes de entrenamiento declaradas por Basic Pitch no incluyen mshoxxDB; las fichas de Dettato describen fuentes y material sintético no publicado, por lo que la ausencia de intersección no se puede certificar. No hubo entrenamiento ni ajuste de umbrales sobre las ventanas. `mir_eval` 0.8.2 reprodujo los 64 conteos verificados en este corte.

### mshoxxDB: seis fragmentos de 30 s, 1.038 etiquetas melódicas MIDI originales

| Ruta | Inicio P / S / F1 | Nota completa P / S / F1 | Completa TP/FP/FN |
|---|---:|---:|---:|
| v2.77 | 18,24 / 15,22 / **16,60 %** | 9,12 / 7,61 / **8,30 %** | 79/787/959 |
| Basic Pitch 0.4.0 ONNX | 21,54 / 14,55 / **17,37 %** | 2,14 / 1,45 / **1,73 %** | 15/686/1023 |
| Basic Pitch TS 1.0.1 | 21,54 / 14,55 / **17,37 %** | 2,14 / 1,45 / **1,73 %** | 15/686/1023 |
| v2.77 + reemplazo por finales de Basic Pitch | 18,24 / 15,22 / **16,60 %** | 7,85 / 6,55 / **7,14 %** | 68/798/970 |
| Unión v2.77 + Basic Pitch | 17,50 / 24,57 / **20,44 %** | 6,31 / 8,86 / **7,37 %** | 92/1365/946 |

P = precisión; S = sensibilidad. **FAIL de integración**: ambos híbridos empeoran el F1 completo frente a v2.77. En TS y Python, 735 eventos de salida prefiltrado se emparejaron uno a uno con las tolerancias, sin faltantes; no son dos modelos independientes. **PASS de ejecución local**: ONNX con pesos locales; TS con grafo y pesos locales y llamadas `fetch` bloqueadas durante la inferencia. **FAIL de backend WASM** de TFJS 3.21.0: `Unknown dtype undefined`; no se ha verificado Android.

Medianas iniciales en CPU AMD EPYC 9V74, sin GPU, seis fragmentos de 30 s: en una repetición secuencial con conteos idénticos, v2.77 ≈23,67 s y ≈403 MiB RSS; Basic Pitch ONNX ≈0,51 s y ≈319 MiB. TS en Node CPU, ensayo separado ≈33,85 s y ≈237 MiB. Son límites orientativos de proceso bajo la carga del equipo, no comparativa móvil ni garantía de rendimiento. Inicializar v2.77 desde el evaluador ≈0,46 s, el motor ONNX ≈0,15 s y el grafo TS ≈0,008 s (sin contar el arranque de Node/importación de TFJS).

### Dettato: ejecución local verificada, comparación electrónica aún parcial

Pesos de cuatro etapas fijados a revisiones verificadas con SHA-256. PyTorch 2.7.1 CPU, dos threads. En las **dos ventanas de Beneath** con 93 etiquetas, Dettato acertó 29 ataques y 23 notas completas (F1 29,00 % y 23,00 %). En esas mismas ventanas v2.77 acertó 6 y 0; la comparación de todos los temas no se da por terminada. Dettato tardó 145–151 s por ventana y registró ≈1,8–1,9 GiB RSS, sin contar almacenamiento de dependencias. En la primera ventana, la reparación elevó de 14 a 17 notas completas; el agrupado conservó esos 17 aciertos y redujo los falsos de 34 a 32. Se reprodujo esa ruta sin conexiones de red con los pesos preparados localmente.

En **tres mezclas nuevas de FluidSynth**, con 87 notas y programas GM conocidos, Dettato acertó 86 ataques (F1 98,85 %) y 51 notas completas (58,62 %). En los mismos WAV v2.77 acertó 22 ataques y 10 completas; Basic Pitch, 45 y 11. Dettato acertó la familia GM en solo 9 de 87 ataques y el programa exacto en 0 de 87. Para v2.77 y Basic Pitch las métricas instrumentales son N/D porque no etiquetan instrumento. Percusión: N/D en estos bancos. No se debe trasladar el resultado sintético a un máster real ni considerar correcta la asignación de pistas.

### Reconstrucción FM: control mínimo de identificabilidad

**PASS para el control sintético, no para el FM‑1**. En dos operadores de topología, fase y eventos conocidos, se ajustó un solo ejemplo con ruido y se re-renderizaron cinco notas con alturas, velocidades y duraciones distintas: error RMS relativo de 0,027 a 0,030 %. Invertir el signo del índice y desplazar la fase moduladora π produjo prácticamente el mismo WAV. Adoptar la reproducción acústica como verificación, no exigir coincidencia única de parámetros. Sound2Synth y Syntheon/Dexed quedan en revisión; no se ha cargado ni publicado un preset.

**Siguiente fase.** Terminar Dettato en Ecco y Uridium 2; cuantificar qué aporta reparación sin arrastrar etiquetas instrumentales dudosas. Comparar un separador concreto con el mismo corpus, un híbrido justificado y una reserva fresca con altura acústica y Note Off verificados. **SKIPPED en este corte**: ejecución de Demucs/ZFTurbo, MT3-Infer/YourMT3 y MuScriptor; no confundir auditoría inicial de fuentes con validación de modelos. El maestro v2.77 sigue intacto.


## Segundo corte: Dettato y separación real en CPU (2026-12-03 UTC)

Se fijó [Demucs HTDemucs](https://github.com/facebookresearch/demucs) 4.0.1, checkpoint oficial `955717e8` SHA-256 `8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4`. **PASS local, sin red**: pesos en disco y bloqueo de conexiones Python. PyTorch 2.7.1, modo solo pesos con una lista limitada para la estructura oficial; el cargador sin esa compatibilidad dio error, no se deshabilitó la protección. CPU, dos threads. No se publica el checkpoint ni audio.

### Reserva nueva: diez mezclas de bajo y acordes con etiquetas exactas

Las fuentes se generaron en FluidSynth con datos nuevos y programas fijados. Se congeló el WAV de mezcla antes de medir. La ruta separada transcribe de forma independiente las salidas bass y other; se aplicó una regla fija de roles y duplicados. «Pistas originales» es una referencia de diagnóstico, no información disponible al cargar una mezcla desconocida. Las cuatro mezclas con percusión añadida se evalúan solo por las notas melódicas, no por el reconocimiento de golpes.

| Reserva y ruta (transcriptor Basic Pitch ONNX) | F1 inicio | F1 completo | Completas TP/FP/FN |
|---|---:|---:|---:|
| Seis sin percusión: mezcla directa (174 notas) | 47,46 % | 7,75 % | 16/223/158 |
| Seis sin percusión: Demucs bass + other, transcritas por separado | 57,56 % | 6,34 % | 13/223/161 |
| Seis sin percusión: pistas originales por separado | 70,92 % | 8,67 % | 17/201/157 |
| Cuatro con percusión: mezcla directa (116 notas) | 28,01 % | 9,12 % | 14/177/102 |
| Cuatro con percusión: Demucs bass + other, transcritas por separado | 53,96 % | 8,63 % | 12/150/104 |
| Cuatro con percusión: recombinar sin la pista drums, transcribir una vez | 47,06 % | 13,24 % | 18/138/98 |
| Cuatro con percusión: pistas originales por separado | 71,81 % | 6,18 % | 8/135/108 |

La separación del primer banco mejoró la relación señal/distorsión respecto a la mezcla en mediana (SI-SDRi ≈15,8 dB bajo y ≈15,6 dB acordes) y aun así **empeoró las notas completas**. La ruta sin batería mejoró el segundo banco en conjunto, pero no todos los clips; no se adopta como ruta automática. El separador añadió una mediana de unos 7 segundos por clip de 6,5 s en estas pruebas; el proceso combinado alcanzó ≈1,4 GiB RSS.


### Seis mezclas diagnósticas de mshoxxDB

Mismo manifiesto y las 1.038 etiquetas originales. Solo cambió la entrada del transcriptor. Las rutas separadas deduplican por altura e inicio; no aplican un filtro de registro de los bancos sintéticos.

| Ruta | F1 inicio | F1 completo | Completas TP/FP/FN |
|---|---:|---:|---:|
| Basic Pitch sobre la mezcla directa | 17,37 % | 1,73 % | 15/686/1023 |
| Demucs bass + other, transcritas por separado | 21,79 % | 3,93 % | 46/1256/992 |
| Demucs bass + other + vocals, transcritas por separado | 20,30 % | 3,67 % | 47/1477/991 |
| Recombinar sin la pista drums y transcribir una vez | 20,14 % | 3,39 % | 33/875/1005 |

La mejor ruta separada con Basic Pitch quedó por debajo del **8,30 %** de F1 completo de v2.77 y casi duplicó los falsos frente a Basic Pitch directo. Mediana del separador ≈22 s por fragmento de 30 s; proceso combinado ≈1,64 GiB RSS. El MIDI de algunas pistas está octavado respecto al audio; las cifras son diagnósticas contra las etiquetas originales.

### Dettato: prueba de separación con el mismo WAV y el mismo MIDI

En un caso pareado de FluidSynth que ya tenía resultado directo, Dettato pasó de **23/6/6 a 25/4/4** completas (TP/FP/FN, 29 referencias), conservando los 29 ataques y sin ataques falsos. El tiempo pasó de ≈58 s a ≈109 s (≈8 s de separación y ≈101 s de transcripción en las dos pistas), con ≈1,95 GiB RSS. Los roles del separador no son el programa GM predicho por Dettato; no se usan como prueba de identificación instrumental. El resultado de un solo clip no valida integración.

**Decisión:** conservar v2.77 y no activar Demucs por defecto. Guardar la reducción de percusión y la ruta Dettato con separación como opciones en evaluación, sometidas a una reserva nueva, comparación por clip, coste y regresión. Ningún cambio de hardware, firmware ni artefactos publicados.


### Dettato: comparación completa de los seis fragmentos

**PASS de ejecución; FAIL de integración por ahora.** En el manifiesto común de mshoxxDB, Dettato 2.0.1 obtuvo **452/580/586** (TP/FP/FN) para altura e inicio, P/S/F1 **43,80/43,55/43,67 %**; para nota completa, **211/821/827**, P/S/F1 **20,45/20,33/20,39 %**. En esos mismos WAV, la v2.77 obtuvo 158 ataques y 79 completas (F1 completo 8,30 %); Basic Pitch, 151 y 15 (1,73 %). Las cifras no demuestran 100 % ni equivalen a transcribir altura acústica sin corrección del MIDI. `mir_eval` volvió a reproducir los 72 conteos del conjunto de herramientas contrastado.

Dettato tardó una mediana de 141,08 s en CPU por fragmento de 30 s y registró ≈1.910 MiB RSS, sin medición Android. La última ventana no completó la primera ejecución en paralelo (proceso terminado, causa no confirmada); repetirla sola validó su resultado. Ecco muestra un problema de duración útil para la siguiente etapa: **133 de 142** ataques emparejados tuvieron un final posterior al umbral permitido, con retraso mediano de **114–117 ms** por fragmento. No se aplica una compensación fija: hay que distinguir la cola audible de Note Off con evidencia del audio y una reserva fresca.

**Siguiente comprobación:** evaluar la reparación acotada de finales y la ruta de Dettato con y sin separación en una reserva no usada para decidir los parámetros. Priorizar el inicio, la tasa de eventos falsos y la duración, y medir los roles sin confundirlos con el nombre de la pista. No cambiar el motor propio ni el paquete maestro.


## Tercer corte: cola audible frente a Note Off en Ecco (2026-12-03 UTC)

Se conservaron los dos WAV y sus referencias. Para explicar el sesgo se
consultó una pista original alineada de mshoxxDB, obtenida de la publicación
canónica, con verificación del CRC. No se usó la pista ni el MIDI de referencia
como entrada de Dettato, ni se publican las fuentes. Se identificaron 133
ataques emparejados cuyo fin excede la tolerancia de Note Off. De ellos,
129 pertenecen de forma inequívoca a `mel1sup`; dos eran demasiado débiles
para la comparación acústica. Quedaron **127 casos inspeccionables**.

- **PASS: cola acústica observable.** Los 127 conservaban energía coherente
  con los armónicos de la nota 70 ms después de soltar la tecla, antes de
  un ataque vecino. A +105 ms, **126 de 127** seguían por encima de −12 dB
  respecto al nivel armónico previo, con medianas −3,1 y −3,3 dB por
  fragmento. El umbral es de diagnóstico, no audibilidad perceptiva
  universal. La siguiente nota suele empezar unos 119 ms después de Note
  Off, por lo que la prueba no certifica el instante exacto en que termina
  toda cola. Sí descarta interpretar el retraso como notas ya silenciosas.
- **FAIL: corregir automáticamente el MIDI en Ecco.** El detector de cambio
  de pendiente, con las notas ya emparejadas para diagnóstico, propuso
  siete finales en la pista aislada y solo dos estuvieron a ±50 ms de
  Note Off. En la mezcla propuso doce, con cinco aciertos. No se modificó
  ninguna nota de Ecco ni se ajustó un recorte fijo.
- **PASS de control independiente con perfil calibrado.** En señales
  sintéticas nuevas e independientes de Ecco, el estimador sin filtro
  acertó los 16 finales con caída brusca, se abstuvo en los 16 de caída
  lenta y propuso 16 finales sin justificación en las muestras one-shot:
  se verificó que el mismo PCM resulta de enviar Note Off en dos instantes
  distintos. Una protección experimental exige primero probar el timbre
  con pares donde solo cambia la duración MIDI. En otra tanda, conservó
  los 16/16 finales de caída brusca, se abstuvo en los 16 de caída lenta y
  evitó las 16 estimaciones inventadas en one-shot. También se abstuvo ante
  un perfil no calibrado o cuando variaba la ganancia antes de Note Off.

**Decisión:** conservar el fin audible sin recortarlo. Estimar por separado
Note Off solo si el perfil y la señal aportan evidencia; permitir «no
verificable» para sonidos no calibrados. La separación de timestamps queda
como prueba privada, no como cambio de v2.77 ni como ajuste validado para
grabaciones arbitrarias. La siguiente fase debe validar la protección con
otros motores y timbres de reserva antes de promoverla.


## Cuarto corte: calibrar el detector, no solo el timbre (2026-12-03 UTC)

Se probó el detector aislado en dos motores independientes, FluidSynth
(TimGM6mb) y FM1-GM simulado. No se usó el FM-1 físico. Altura e inicio
eran entradas conocidas, y el fin audible usado por el detector se midió
por nivel de la señal; el Note Off real se reservó para la evaluación.
No se puede trasladar este resultado de fin de nota a la exactitud total.

**Fallo descubierto.** Que la onda cambie al soltar la tecla no garantiza
que el estimador detecte el cambio correcto. En la primera tanda de 160
casos, la protección que solo verificaba la respuesta del timbre conservó
86 aciertos pero dejó pasar **9 estimaciones incorrectas**. Por ejemplo,
los cuatro finales estimados para el programa 95 de FM1-GM quedaron fuera
de tolerancia. Los sonidos demasiado débiles para verificar se mantuvieron
como no concluyentes.

**Cambio de laboratorio.** La protección nueva exige tres pares de
calibración en alturas y duraciones controladas, sin casos de evaluación.
Como mínimo dos pares tienen que acertar los dos finales (±50 ms) y seguir
el desplazamiento real del Note Off (±30 ms), sin estimaciones de calibración
erróneas. Luego se congela la regla y se puntúan notas nuevas con otras
velocidades, alturas y duraciones. La ausencia de evidencia sigue produciendo
`sin estimar`, sin editar el comienzo ni el fin audible.

| Reserva nueva | Sin filtro: correctos / incorrectos / sin estimar | Con calibración del detector | Error absoluto mediano / máximo de los emitidos |
|---|---:|---:|---:|
| FluidSynth: 100 notas, 10 programas | 50 / 10 / 40 | **44 / 0 / 56** | 3 / 34 ms |
| FM1-GM: 60 notas, 6 programas | 37 / 4 / 19 | **30 / 0 / 30** | 2 / 10 ms |
| Total: 160 notas aisladas | 87 / 14 / 59 | **74 / 0 / 86** | — |

**Decisión:** conservar el resultado experimental de precisión, pero no
promoverlo todavía. Evita las 14 estimaciones erróneas en esta reserva a
cambio de abstenerse en 13 casos que antes acertaba. No es validación de
mezclas ni de programas desconocidos. Siguiente prueba: aplicar el perfil
a notas con interferencia independiente y con perfiles deliberadamente
equivocados, sin recalibrar con la reserva. No se modifica la v2.77 ni se
publican datos privados.


## Quinto corte: interferencia y timbre declarado incorrectamente (2026-12-03 UTC)

Prueba privada en FluidSynth y FM1-GM simulado. Se usaron seis programas
que habían pasado calibración, con altura e inicio conocidos. El candidato
repite el timbre declarado con un conjunto fijo de velocidades y verifica
que su forma de onda explica la grabación, incluida la zona de la cola.
No recibe el Note Off verdadero; lo usa solo la evaluación. Residuo máximo
fijado en 0,18, normalizado en amplitud. Comparación acotada a sonido seco,
origen conocido y condiciones del mismo motor; no identifica presets
arbitrarios.

| Primer banco (ambos motores) | Casos | Propuestas sin verificación de onda | Aceptadas / correctas con verificación |
|---|---:|---:|---:|
| Nota aislada | 36 | 36 | 36 / 36 |
| Ruido débil | 36 | 36 | 36 / 36 |
| Timbre declarado incorrecto | 36 | 29 | 0 / 0 |
| Solape de otra altura | 36 | 32 | 0 / 0 |
| Solape de octava | 36 | 33 | 0 / 0 |
| Solape que entra tarde | 36 | 30 | 0 / 0 |

El filtro bloqueó 124 propuestas en 144 casos fuera de su ámbito; 40 de esas
propuestas además se equivocaban en el tiempo respecto a la referencia.
Las restantes no se consideran válidas solo por coincidir en tiempo.

En una **segunda reserva**, sin cambiar el límite, hubo 48 casos por condición:
48/48 correctos en señal sola, 46/48 con solape débil (nivel relativo 0,12,
dos abstenciones), 0/48 emitidos con solape de nivel 0,22 y 18/48 en eco
de 56 ms (30 abstenciones). Ninguno de los 112 finales emitidos en esta
segunda reserva se salió de ±50 ms. La validación no demuestra reconocer
cualquier timbre equivocado, en particular si dos orígenes producen el mismo
sonido, ni que pueda procesar mezclas comerciales.

**Decisión:** conservar el control en laboratorio; no activar en archivos
normales. Si el origen/calibración no son verificables, informar solo el fin
audible y dejar Note Off sin estimar. La v2.77 no se modificó, no se publicaron
WAV ni presets y no se probó hardware.


## Sexto corte: exportación separada y protección del formato original (2026-12-03 UTC)

Se probó un adaptador privado CSV. `end` conserva la marca de fin
detectada y se distingue de `midi_note_off`. El CSV ampliado añade estado
y perfil, no cambia el original. En la ruta normal (audio de origen no
verificado), Note Off queda vacío; un valor ausente no se convierte en
cero, silencio o fin audible. Solo el productor de una prueba controlada
puede aportar una estimación vinculada al hash del WAV y al hash de las
notas. El CLI normal no admite esa entrada ni la confianza de un perfil
declarado por el usuario. La vinculación es integridad del ensayo local,
no autenticación general de un timbre.

- **PASS: formato y regresión.** Los 3.794 eventos archivados de 89 casos
  conservaron altura, inicio y fin; no se presentó como reinferencia
  el bloque histórico. Se regeneraron los ocho WAV reservados verificando
  su hash de muestras y se ejecutó el motor v2.77 de nuevo: 267 eventos
  iguales a sus archivos de referencia (tolerancia numérica 1e−8).
  Paso real WAV → CLI de v2.77 → CSV ampliado: 18 eventos sin cambios, y
  el archivo original permaneció idéntico.
- **PASS: aceptación limitada.** Cuatro perfiles, dos de cada motor,
  calibrados independientemente. En 16 notas nuevas de origen
  comprobado el CSV registró 16 estimaciones correctas (±50 ms) sin
  alterar el fin detectado. Los 16 casos con origen no coincidente
  no emitieron Note Off. La ruta normal dejó vacío el campo en los 32
  controles. Se rechazaron evidencia obsoleta, índices duplicados,
  tiempos no finitos, archivos existentes y valores fuera de rango.
- **Error encontrado y corregido en el importador experimental.** En
  los seis WAV diagnósticos compartidos, Dettato devolvió 1.056 eventos
  brutos. Dos finales quedaron 5,90 ms y 0,50 ms más allá del último
  fotograma de audio. El importador recortó solo esos dos al límite del
  WAV y registró ambos cambios; se conservaron los 1.056 eventos, los
  resultados originales del motor y todas las métricas de los cortes
  previos. Los 1.056 campos Note Off quedaron vacíos al tratarse de
  grabaciones de origen no certificado. Los 1.056 eventos brutos no se
  comparan con los 1.032 puntuados en el banco, que aplica un margen
  de bordes.

**Decisión:** fase de exportación comprobada en laboratorio, sin nueva
compilación ni cambios en la v2.77. La validación global sigue abierta:
reducir falsos positivos de transcripción y validar una mezcla de reserva
con marcas acústicas y MIDI separadas, sin relajar la no regresión.


### Primer control de falsos eventos tras cerrar la exportación

**FAIL de descarte automático.** En el diagnóstico de seis WAV, se
probó retirar notas de Dettato sin apoyo armónico local suficiente en la
mezcla (sin mirar las referencias al decidir). Los falsos ataques bajaron
de 580 a 495, pero los aciertos cayeron de 452 a 319: se perdieron **133
ataques correctos para retirar 85 falsos**. En notas completas pasó de
211/821/827 a 159/655/879 (TP/FP/FN). El control queda descartado como
filtro, no se modifica ninguna salida ni se retocan umbrales sobre este
banco diagnóstico. La siguiente vía debe combinar la confianza del motor
con evidencia de voces, y medirse en audios de reserva sin desalineación
de altura entre audio y MIDI.


## Séptimo corte: acuerdo entre motores y preparación de MR-MT3

**PASS para conservar la salida original; FAIL como filtro automático.**
Se emparejaron uno a uno altura e inicio (±50 ms) de Dettato con v2.77 y
Basic Pitch sobre los seis WAV ya congelados. Las etiquetas 0/1/2 apoyos
no cambian ni borran las notas. Las métricas siguientes son diagnósticas:

| Grupo de Dettato | Aciertos de inicio | Falsos | Precisión de inicio |
|---|---:|---:|---:|
| Salida completa | 452 | 580 | 43,80 % |
| Corroborada por al menos otro motor | 194 | 150 | 56,40 % |
| Corroborada por los dos | 45 | 15 | 75,00 % |
| No corroborada | 258 | 430 | 37,50 % |

El acuerdo indica dónde mirar primero, no qué borrar: exigir al menos
un apoyo habría quitado 430 falsos, pero también **258 ataques
correctos**. Tampoco confirma Note Off: entre las 60 corroboradas
por ambos motores solo 12 acertaron la nota completa. No se integra
la marca como confianza validada sin reserva nueva.

**PASS de suministro, SKIPPED de inferencia MR-MT3.** Descargado solo
`mt3.pth` (183.672.643 bytes) de la [revisión fijada en Hugging Face](https://huggingface.co/gudgud1014/MR-MT3/tree/7bd24c3e1dc26468a6a9354c0a4f174405c9bad8).
Su SHA-256 `b8a3807ed265059abd25ad7f68142c06c35e8f6144dcaa45bd55946a3745398f`
coincide con el [catálogo de MT3-Infer](https://github.com/openmirlab/mt3-infer/blob/2ea7d3ebbce9ea7bb65110a779e59ac357f2d7e4/mt3_infer/config/checkpoints.toml).
Lectura estática del contenedor, sin deserializar objetos; quedan
preparar dependencias y verificar carga solo pesos e inferencia local.
El catálogo declara el mismo hash para `mr_mt3` y `mt3_pytorch`;
no tratarlos como evidencia independiente sin separar adaptadores y
comprobar la procedencia. No se ha homologado ningún backend nuevo.

Inventario: 12 fuentes con revisión inicial. Ejecución con audio:
Dettato, Basic Pitch Python/TS y Demucs. Usados también mshoxxDB como
banco y mir_eval como evaluador. Pendientes las pruebas de MT3-Infer,
YourMT3 y MuScriptor como transcriptores; de una arquitectura/peso fijo
de ZFTurbo como separador; y de Sound2Synth y Syntheon para timbre.
El checkpoint preparado no cuenta como prueba con audio. La v2.77 y
sus artefactos siguen sin cambios.


## Octavo corte: MR-MT3 evaluado en CPU, sin red

Se ejecutó el adaptador MR-MT3 de [MT3-Infer, revisión fijada](https://github.com/openmirlab/mt3-infer/tree/2ea7d3ebbce9ea7bb65110a779e59ac357f2d7e4),
con PyTorch 2.7.1 CPU, Transformers 5.13.1 y los pesos verificados en el
corte anterior. En la copia local se exigió carga solo de pesos; se
bloquearon conexiones durante inferencia y la carga devolvió **cero
claves faltantes o inesperadas**. El primer intento no guardó el JSON
por un tipo NumPy; se corrigió el serializador sin alterar la inferencia.
Hay avisos de compatibilidad y filtros mel, por lo que se conserva el
entorno fijado, no se presupone que cualquier versión sea equivalente.

### Tres mezclas controladas de FluidSynth, 87 notas

| Ruta | Ataques TP/FP/FN | Completas TP/FP/FN | F1 completo |
|---|---:|---:|---:|
| v2.77 | 22/112/65 | 10/124/77 | 9,05 % |
| Basic Pitch Python | 45/69/42 | 11/103/76 | 10,95 % |
| Dettato | 86/1/1 | 51/36/36 | 58,62 % |
| MR-MT3 | 41/66/46 | 13/94/74 | 13,40 % |

MR-MT3 terminó en una mediana de 6,36 s por cada 6,5 s de audio y
817 MiB RSS, sin medir Android. No acertó programa GM ni familia
con altura e inicio en esta reserva. Más rápido que Dettato en esos
ensayos, no sustituto de Dettato, y sin prueba de identificación
generalizada.


### Primer contraste electrónico completado: Beneath, dos ventanas, 93 referencias

v2.77: 6/197/87 ataques y 0/203/93 completas. Basic Pitch Python:
24/153/69 y 4/173/89. Dettato: 29/78/64 y 23/84/70. MR-MT3:
8/172/85 y 2/178/91 (F1 completo 1,47 %). CPU MR-MT3: mediana 36,53 s
por 30 s de audio. Se mantuvo el MIDI de referencia tal como se publicó,
sin corregir octavas. Exigir acuerdo con MR-MT3 para aceptar Dettato
eliminaría 24 inicios correctos en estas ventanas; no se aplica ningún
filtro ni se altera la ruta estable.


### Cuatro ventanas electrónicas terminadas, 522 referencias

Contraste sobre exactamente Beneath 15–45 y 60–90, Ecco 15–45 y
Uridium 2 60–90. Todavía no es una comparación de las seis ventanas.

| Ruta | Ataques TP/FP/FN | Completas TP/FP/FN | F1 completo |
|---|---:|---:|---:|
| v2.77 | 47/405/475 | 27/425/495 | 5,54 % |
| Basic Pitch Python | 54/333/468 | 8/379/514 | 1,76 % |
| Dettato | 225/354/297 | 109/470/413 | 19,80 % |
| MR-MT3 | 48/482/474 | 28/502/494 | 5,32 % |

La mediana de MR-MT3 fue 79,00 s y 858 MiB RSS por ventana de
30 s, con carga de CPU variable. **FAIL de integración:** aunque
acierta una completa más que v2.77 en este subconjunto, introduce
77 falsos adicionales y su F1 es menor. El acuerdo con MR-MT3
suprimiría 324 ataques falsos de Dettato a cambio de perder **200
correctos**; no se activa para borrar eventos.

**Prueba de rendimiento en laboratorio.** Evitar volver a decodificar
segmentos que ya emitieron su fin produjo tokens idénticos a la ruta
original en dos mezclas controladas de 6,5 s: 9,14 → 5,55 s y
5,95 → 4,51 s para la decodificación medida. No se aplica por defecto
ni se presupone equivalencia en mezclas densas. Quedan validar Ecco
60–90 y Uridium 2 15–45 y comprobar equivalencia ampliada de la
optimización, sin modificar v2.77 ni publicar audio o pesos.


### Variante rápida: control real y dos ventanas restantes

El control Beneath 15–45 produjo **exactamente las mismas notas, pistas
y métricas** con ambos decodificadores; inferencia 28,33 → 17,91 s. Las
otras dos ventanas se terminaron solo con la variante rápida: no se
suman a las cuatro de la ruta original como si la equivalencia estuviera
probada allí. En la ruta original, Ecco 60–90 agotó el límite de 240 s;
Uridium 2 15–45 no produjo resultado en la tanda agrupada.

| Ventana (mismas referencias) | MR-MT3 rápido · ataques TP/FP/FN | MR-MT3 rápido · completas TP/FP/FN | v2.77 completas TP/FP/FN | Dettato completas TP/FP/FN |
|---|---:|---:|---:|---:|
| Ecco 60–90 (96) | 25/453/71 | 14/464/82 | 8/186/88 | 5/97/91 |
| Uridium 2 15–45 (420) | 17/262/403 | 7/272/413 | 44/176/376 | 97/254/323 |

Tiempo variante rápida: 98,50 s y 66,07 s en CPU, respectivamente.
Ecco mejora en aciertos absolutos de final, pero genera demasiadas
notas falsas; Uridium pierde muchos aciertos. **No se incorpora
MR-MT3 ni se activa la optimización en el motor de producto.**
La v2.77 permanece intacta. Se cierra esta tanda y se espera a la
siguiente revisión, sin arrancar otra fase en paralelo.


## Noveno corte: confianza de Dettato y mezcla FM con dos finales distintos

Se leyó la puntuación del reparador de [Dettato](https://github.com/kobimusic/dettato/tree/097b0bd3061ff367e36d4f9a1b9970aa0a62ae1a)
por nota, diferenciando notas conservadas e insertadas. Se vinculó
por altura e identidad temporal a la salida agrupada (si la relación
fuera ambigua, no se filtra). No se usó la velocidad MIDI como confianza,
ni se reestimaron tiempos o instrumentos. Inferencia CPU y carga local
sin conexiones de red.

Se congelaron seis mezclas FM originales de bajo y acordes de ocho
segundos: dos para calibración (55 notas) y cuatro inéditas para
reserva (109). El MIDI se leyó de vuelta y se contrastó con los tiempos
programados. Se comprobó el pico de altura de cada nota aislada dentro
de 12 cents. Se midió aparte el final audible como el último bloque
de 10 ms a menos de 40 dB por debajo del RMS máximo de la nota aislada,
sin equipararlo al mensaje Note Off. Las colas de la reserva superaban
el Note Off en 0,160–0,611 s. Se contaron también los extremos del WAV,
sin excluir ataques falsos cerca de los bordes. El evaluador propio
y mir_eval 0.8.2 reprodujeron todos los recuentos en la reserva y
la calibración.

| Ruta en la reserva FM | Altura e inicio TP/FP/FN | Completa contra Note Off TP/FP/FN | Completa contra final audible TP/FP/FN |
|---|---:|---:|---:|
| v2.77 | 37/63/72 | 16/84/93 | 7/93/102 |
| Dettato sin cambios | 109/0/0 | 109/0/0 | 0/109/109 |
| Dettato con umbrales de diagnóstico (0,65 / 0,80) | 109/0/0 | 109/0/0 | 0/109/109 |

F1 contra Note Off: 15,31 % v2.77 y 100 % Dettato **solo en esas cuatro
mezclas controladas y con la tolerancia acordada**. No certifica
reconstrucción de finales audibles, identificación instrumental, ni
transcripción general. Dettato: mediana 44,70 s por 8 s de audio y pico
de proceso 1.708 MiB en la tanda local (incluye el evaluador y v2.77).
La calibración no encontró un umbral que eliminase falsos sin pérdida:
la salida de partida ya acertaba las 55 notas de calibración. No se
eligieron parámetros mirando la reserva.

### Referencias reales: diagnóstico y calidad de etiquetas

Se repitieron Beneath 15–45 y Ecco 15–45 de mshoxxDB. La salida
agrupada sin filtro coincide nota por nota con las corridas archivadas;
se recuperó la confianza de los 154 eventos agrupados antes de excluir
los bordes. Estos dos fragmentos son un diagnóstico conocido, no otra
reserva. El umbral 0,65/0,80 estaba fijado antes de esta prueba.

| Ventana | Inicios sin filtro | Inicios con filtro | Completas sin filtro | Completas con filtro |
|---|---:|---:|---:|---:|
| Beneath 15–45 | 18/31/29 | 18/29/29 | 17/32/30 | 17/30/30 |
| Ecco 15–45 | 46/50/4 | 44/11/6 | 4/92/46 | 4/51/46 |
| Total (97 notas) | 64/81/33 | 62/40/35 | 21/124/76 | 21/81/76 |

El filtro quita 41 falsos de ataque, pero también **dos ataques
correctos**. El F1 de ataque sube (52,89 % → 62,31 %), sin cumplir la
condición de no perder aciertos. **FAIL de integración:** no se cambia
ni la transcripción ni la versión maestra. La confianza puede servir
para señalar notas dudosas, no para borrarlas automáticamente.

**Control prospectivo de otras referencias reales.** En cinco tramos
nuevos de dos obras de mshoxxDB, se buscaron notas aislables con
evidencia de altura y ataque medidos en los stems, sin ver la salida de
ningún motor ni cambiar una etiqueta. Separando esas dos comprobaciones
se verificaron ambas en 26 de 42 notas aptas para el control (entre
218 eventos MIDI disponibles en esos tramos). El subconjunto más útil
fue 90–102 s (16 verificaciones, de 43 eventos); no basta para una
partitura completa ni para estimar la precisión global. Las notas no
verificadas no se tratan como falsos del motor. El fin audible queda
sin certificar en este material. Los siguientes ensayos separarán
referencias plenamente anotadas y controles de sensibilidad con
referencias parciales.

No se publicaron WAV, MIDI, pesos, código de las pruebas ni paquetes
privados. La v2.77 conserva su SHA-256 verificado; no se libera ninguna
candidata.


## Décimo corte: estimación separada del final audible

Se añadió un experimento de solo lectura sobre la salida de Dettato:
proyectar la mezcla en la frecuencia de la nota y compensar frecuencias
vecinas. Se comparó el cruce directo del umbral con extrapolar una
pendiente estable de decaimiento. Se dejan marcas en blanco ante
armónicos indistinguibles, reataques o evidencia insuficiente. Se
conservan íntegros altura, inicio y fin original; ningún valor
estimado se presenta como Note Off MIDI.

Se congeló una reserva nueva de cuatro mezclas FM de seis segundos
(80 notas): mezcla seca, bajo débil, mezcla con ruido y reataques.
Cambian los patrones y las envolventes respecto a calibración; se
incluyen colas de uno y dos decaimientos. Se verificaron los MIDI de
referencia por lectura de vuelta y la altura de cada voz aislada. El
final acústico es el último bloque de 10 ms a no más de 40 dB por
debajo del máximo RMS de la voz aislada; en estas notas queda entre
0,124 y 0,580 s después del Note Off. El algoritmo se fijó antes de
evaluar la reserva. Criterio principal: tolerancia de inicio de
50 ms y de final de 50 ms o el 20 % de la duración, si es mayor.

| Resultado sobre las mismas 80 referencias | Final audible TP/FP/FN | Instalado en el maestro |
|---|---:|---|
| v2.77, fin original | 17/72/63 | Sin cambios |
| Dettato, fin original | 0/81/80 | No |
| Campo opcional, cruce directo | 37/9/43 | No |
| Campo opcional, ajuste de decaimiento | 43/0/37 | No |

El ajuste de decaimiento acertó 43 de los 43 finales estimados y
dejó el resto sin estimar: sensibilidad 53,75 %, F1 69,92 %. En la
comprobación más estricta, con ±50 ms en el final de todas las
notas, acertó 42 de 43 (mediana de error absoluto 10,76 ms y P95
35,74 ms en los 43 aciertos del criterio principal). Por caso
acertó 12, 12, 12 y 7; en reataques el cruce directo acertó 11,
por lo que el ajuste no domina en todos los casos. Se descartó
estimar 21 marcas por colisión armónica. La salida completa de
Dettato conserva 80/1/0 tanto en inicio como en Note Off; el
falso ataque no se ha corregido. No se midió identificación por
programa GM: las dos voces son roles de síntesis sin etiqueta GM.

Los recuentos se repitieron con mir_eval 0.8.2, sin diferencias.
Los controles de silencio y reataque cercano no emitieron una
marca indebida. En CPU local sin conexiones durante la inferencia:
carga 2,56 s, mediana 34,53 s de Dettato por 6 s de audio y 47 ms
adicionales para ambos cálculos de finales; RSS pico del proceso
1.732 MiB, incluyendo los evaluadores y v2.77. No es una prueba de
latencia en Android.

**PASS del campo opcional en reserva FM controlada; no apto todavía
para integración.** La cobertura es parcial, hay un ataque falso
y falta una validación de finales con otro renderizador y con
referencias reales verificadas. No se activa el campo ni se anuncia
una versión. El maestro v2.77 conserva su SHA-256. Solo se
publicaron agregados; no se publicaron WAV, MIDI, pesos, ZIP ni código.


## Undécimo corte: el final audible no generaliza al cambiar de sintetizador

Se congelaron el método y sus umbrales antes de la prueba. Para
distinguir la fórmula FM anterior del síntoma general se preparó
una reserva de 60 notas, tres WAV mono de 9 s, con FluidSynth y
TimGM6mb: bajo y piano eléctrico, bajo sin trastes y caja de música,
y bajo con púa y guitarra. Se sumaron voces renderizadas por separado;
cada voz concuerda con su segunda captura y se comprobó su MIDI.
Una ejecución inicial reutilizó el sintetizador y no repitió el WAV
exactamente. Se corrigió instanciándolo por nota. Otra captura de
6 s se descartó antes de inferir: cortaba la cola de la caja de música.

| Ruta sobre los mismos 60 eventos | Ataque TP/FP/FN | Completa contra Note Off TP/FP/FN | Completa contra final audible TP/FP/FN |
|---|---:|---:|---:|
| v2.77 | 32/121/28 | 16/137/44 | 10/143/50 |
| Dettato sin cambios | 60/12/0 | 48/24/12 | 24/48/36 |
| Campo opcional, cruce directo | Sin cambios | Sin cambios | 28/10/32 |
| Campo opcional, ajuste de decaimiento congelado | Sin cambios | Sin cambios | 6/0/54 |

El ajuste de decaimiento baja de 43/80 aciertos en FM a 6/60 en
el renderizador distinto: 10 % de sensibilidad y F1 18,18 %.
Resuelve seis marcas dentro de ±50 ms, pero no ofrece ninguna en
dos de los tres casos. El cruce directo sube a 28/60, con diez
marcas incorrectas. Las colas medidas se extienden de 43 ms a
2,209 s después del Note Off, y doce superan 960 ms, el horizonte
de búsqueda del método desde el fin de partida. En la otra
dirección, 32 eventos no dieron un tramo suficientemente largo
para ajustar el decaimiento; 20 quedaron ambiguos por solapamiento
de armónicos. El clasificador de Dettato acertó solo 12/60 ataques
también por programa y familia GM (12/60/48 en ambos recuentos).
Se repitieron los recuentos de final con mir_eval. CPU: 48,67 s
de inferencia por cada 9 s de audio y RSS pico compartido de
1.734 MiB. **FAIL de generalización: no incorporar ninguna variante.**

### Control con pistas grabadas: ataque, no certificación de final

Se verificó altura e inicio en 14 notas de piano de Melodikus y
dos del bajo de Just Hot Air sobre tramos de 12 s de mshoxxDB. No
se certificó ningún final audible: en el bajo faltó separación
respecto al siguiente ataque y en el piano el nivel previo
impide medir el umbral elegido. No se convirtieron estos casos
en etiquetas supuestas ni se usaron como negativos.

| Ruta | Piano solo | Piano superpuesto | Bajo superpuesto |
|---|---:|---:|---:|
| v2.77, entrada diagnóstica a 128 BPM | 8/14 | 9/14 | 0/2 |
| Basic Pitch Python | 14/14 | 14/14 | 2/2 |
| Dettato | 14/14 | 14/14 | 0/2 |

La superposición se creó a partir de dos pistas distintas con
igual nivel RMS; no es una mezcla publicada por el artista.
Cada ruta recibe el mismo WAV dentro de cada condición. Aquí solo
se cuenta sensibilidad en las notas verificadas: se desconocen
otros positivos y no se calcula precisión ni F1. Basic Pitch
aporta evidencia de los dos ataques del bajo que Dettato no
detectó, pero eso no justifica fusionar notas sin una referencia
completa que pueda detectar falsos. No se modifica la v2.77 ni se
publican datos, WAV, MIDI, pesos o scripts.


## Duodécimo corte: reconstrucción espectral FM y límites de identificación

Se comparó una plantilla analítica de armónicos (expansión de
[Jacobi–Anger, NIST](https://dlmf.nist.gov/10.12)) con muestras
generadas por un oscilador independiente, escrito en C con
acumulador de fase. El estimador recibe una nota aislada, su
altura MIDI y una ventana estacionaria. No recibe el índice,
la relación de frecuencias, la fase ni la amplitud usados para
generarla. Busca un **timbre equivalente** de dos operadores,
con relaciones enteras 3–8; no infiere ADSR, efectos, topología
original ni un preset del FM‑1. La configuración quedó fija
antes de puntuar el banco privado.

- Espectro limpio: recuperó relación exacta e índice dentro
  de 0,04 rad en los 18 casos distintos compatibles, más los
  dos miembros del control de equivalencia. Error mediano
  de índice: 0,00082 rad; máximo: 0,00125 rad. Se abstuvo en
  los diez controles fuera de alcance (incluidos profundidad
  casi nula, otros generadores, desafinación y relación 2).
- Al aplicar los parámetros a 36 notas de otras alturas, sin
  volver a ajustar, el error medio en la magnitud normalizada
  de los armónicos fue 0,00062 frente a 0,90119 para una onda
  sinusoidal sola; no es una métrica de parecido perceptivo.
- El mismo timbre se produjo con modulación calculada en vivo
  y con una tabla de ondas: las muestras de 16 bits difieren
  como máximo en una unidad de cuantización. El audio no
  permite identificar de forma única cuál de esos dos métodos
  lo generó. Por eso la salida se etiqueta como equivalente.
- CPU local, un hilo, 0,43 s para las 30 notas de evaluación
  (incluye preparación y lectura), 114 MiB RSS pico. No es
  una medida de Android.

### Condiciones con filtros y solapamiento: FAIL de generalización

Ocho perfiles nuevos, sin reajustar el estimador. En la tabla,
«incorrecto» significa que emitió parámetros equivalentes pero
no coincidían con los del sintetizador antes del filtro.

| Condición | Correctos | Se abstuvo | Incorrectos |
|---|---:|---:|---:|
| Perfil nuevo sin filtro | 8 | 0 | 0 |
| Paso bajo | 2 | 6 | 0 |
| Paso alto | 0 | 7 | 1 |
| Inclinación espectral | 0 | 4 | 4 |
| Dos notas superpuestas | 0 | 4 | 0 |

Algunos filtros engañan a la compuerta de confianza. No se
promociona la salida como preset recuperado ni se integra en
el motor. La reproducción de un espectro equivalente no
demuestra haber recuperado el patch original.

**Syntheon, revisión fijada.** Su [API pública](https://github.com/gudgud96/syntheon/blob/8a7f5c32ee7e704b3553cc75074bb7db4921da52/syntheon/main.py)
solo registra Vital; la prueba Dexed está comentada. La
[ruta interna de Dexed](https://github.com/gudgud96/syntheon/blob/8a7f5c32ee7e704b3553cc75074bb7db4921da52/syntheon/inferencer/dexed/dexed_inferencer.py)
carga un checkpoint y modifica niveles de seis operadores de
un preset existente con una [configuración fija de frecuencias](https://github.com/gudgud96/syntheon/blob/8a7f5c32ee7e704b3553cc75074bb7db4921da52/syntheon/inferencer/dexed/models/conf/recipes/model/tcnres_f0ld_fmstr_noreverb.yaml).
No equivale a recuperar una configuración FM arbitraria.
Checkpoint presente en el árbol, no admitido para inferencia
sin confirmar sus condiciones y procedencia por separado.
**SKIPPED de ejecución**, no un fallo medido del modelo.
Sound2Synth sigue como referencia, sin permiso ni pesos de
inferencia verificados. No se descargaron pesos para
ejecutarlos, no se cargaron presets en hardware y no se
publicaron WAV, código ni paquetes privados. Maestro v2.77
conservado íntegro.


## Decimotercer corte: rescate de ataques graves con Basic Pitch

La ruta de laboratorio conserva todas las notas de Dettato:
solo propone añadir ataques de Basic Pitch ausentes en el
registro grave (MIDI 28–49). Se exige evidencia independiente
de periodicidad en la mezcla pasada por una banda grave,
coincidencia de altura y ataque, y se rechazan duplicados o
candidatos graves concurrentes. Esto no separa fuentes ni
clasifica una nota como instrumento bajo. Como contraste,
se midió también la unión por registro sin ese control.

La regla se congeló antes de inferir cinco mezclas nuevas
de seis segundos (138 notas: 48 bajo, 90 teclas). Incluyen
bajo débil, teclas en registro grave, distorsión, un bajo FM
y un control de teclas con bombo sin bajo. Se verificó el
MIDI de ida y vuelta y la presencia de la frecuencia
fundamental en cada voz aislada. Todos recibieron el mismo
WAV; la duración se puntuó contra Note Off, no contra la
cola audible. El primer intento del banco de desarrollo
falló al serializar un entero NumPy; se corrigió el guardado
sin cambiar ninguna regla, tolerancia ni predicción.

| Ruta en reserva | Altura e inicio TP/FP/FN | Completas contra Note Off TP/FP/FN | Ataques de bajo anotados |
|---|---:|---:|---:|
| v2.77 | 63/131/75 | 25/169/113 | 7/48 |
| Basic Pitch Python | 117/68/21 | 24/161/114 | 41/48 |
| Dettato | 137/0/1 | 112/25/26 | 48/48 |
| Unión por registro | 137/10/1 | 112/35/26 | 48/48 |
| Adición con evidencia periódica | 137/0/1 | 112/25/26 | 48/48 |

Con el filtro no se añadió ningún evento en la reserva. El
ataque perdido por Dettato era de teclas. Por tanto, el banco
no demuestra recuperación de notas de bajo omitidas aunque la ruta
conserve los aciertos. Los recuentos se contrastaron con
mir_eval. CPU, medianas por WAV de 6 s: 34,81 s de Dettato,
73 ms de Basic Pitch, 56 ms adicionales del filtro y 4,69 s
de v2.77; RSS pico del proceso combinado 1.849 MiB. No es
una comparación de uso de RAM por motor ni un ensayo Android.

**Contraste con material grabado.** Se reprodujeron sin
reentrenar las notas archivadas de seis ventanas de mshoxxDB
(1.038 referencias en el diagnóstico anterior). La unión
por registro pasa de 452/580/586 a 455/689/583 ataques: tres
aciertos más a costa de 109 falsos según el MIDI publicado.
El filtro pasa a 452/582/586: añade dos falsos y recupera
cero ataques. Se conservó la misma exclusión de bordes y no
se corrigieron las etiquetas del conjunto. Además, en el
control parcial anterior, Basic Pitch conserva los dos
ataques de bajo corroborados acústicamente: **ninguno de
los dos obtiene apoyo del detector periódico**. Es una
explicación de por qué la evidencia de ambos enfoques no
se puede convertir en una adición automática.

**FAIL de integración.** No se fusionan salidas ni se cambia
el motor maestro. El contraste con etiquetas parciales no
determina precisión y el de seis ventanas es diagnóstico,
no otra reserva independiente. Solo se publicaron agregados
y metodología; la v2.77 conserva su SHA-256.


## Decimocuarto corte: reserva con piano y contrabajo grabados

Se admitieron las [muestras instrumentales de la Universidad de Iowa](https://theremin.music.uiowa.edu/mis.html)
tras comprobar el permiso de uso en la página del titular.
Se partió de su [piano Steinway](https://theremin.music.uiowa.edu/mispiano.html)
y [contrabajo pizzicato](https://theremin.music.uiowa.edu/MISdoublebass.html).
Se verificaron ataque y altura en cada fuente aislada y se
excluyeron antes de la inferencia los recortes cuya altura
no superó la comprobación. En cada modalidad se usaron nueve
notas fuente verificadas. No se presupone que los motores
nunca hayan visto esas grabaciones: su solapamiento con
entrenamiento no está auditado.

Se construyeron cuatro mezclas mono de 6 s (108 eventos,
36 de bajo y 72 de piano), con mezcla equilibrada, bajo
atenuado, piano en registro más bajo y control sin contrabajo.
Son composiciones de prueba hechas con grabaciones, no
interpretaciones comerciales originales. Todos los motores
usaron el mismo WAV de cada caso. Una regeneración produjo
exactamente el mismo manifiesto y los doce WAV, MIDI y
referencias. El MIDI registra **el disparo y la liberación
aplicados a la muestra**, no el Note Off original del músico.
El final audible se midió en la voz recortada y fundida; no
se presupuso cuándo se soltó la tecla o terminó el pizzicato
en la toma original.

| Motor | Altura e inicio TP/FP/FN | Completa contra liberación aplicada TP/FP/FN | Completa contra final audible TP/FP/FN |
|---|---:|---:|---:|
| v2.77 | 76/32/32 | 68/40/40 | 67/41/41 |
| Basic Pitch Python | 91/17/17 | 68/40/40 | 75/33/33 |
| Dettato | 108/2/0 | 108/2/0 | 108/2/0 |

**Dettato: 99,08 % de F1** en las tres métricas de esta reserva,
con dos notas falsas y cero omitidas. En altura e inicio
detectó 36/36 notas de contrabajo y 72/72 de piano. Sin embargo,
etiquetó **todos los eventos como piano**: 72/38/36 por programa
y familia GM. Ni Basic Pitch ni la v2.77 aportaron una etiqueta
instrumental comparable. La ruta de Dettato supera el umbral
de notas en este banco controlado, pero no la prueba de
instrumentación, cero falsos ni generalización a mezclas
electrónicas. No se incorpora al maestro.

Los recuentos se contrastaron con mir_eval. CPU, mediana por
cada 6 s: 36,76 s de Dettato, 4,30 s de v2.77 y 78 ms de Basic
Pitch. RSS pico combinado: 1.805 MiB. La v2.77 usó 128 BPM
como ajuste diagnóstico; no se infería el tempo a partir de
etiquetas. No se publica audio, MIDI, código ni versión
candidata; la v2.77 conserva su SHA-256.

## Diagnóstico instrumental: las notas de bajo llegan al agrupador

**PASS, reproducción.** Se repitió la inferencia offline sobre los cuatro WAV congelados de Iowa, con 108 anotaciones, y se verificó igualdad exacta con las salidas archivadas. De las tres mezclas se reprodujeron también las seis contribuciones aisladas conservando su ganancia original. Solo se observaron las probabilidades anteriores al agrupamiento; no se cambiaron pesos, umbrales, notas ni archivos de referencia.

| Referencia y condición | Clase más probable de cada nota, antes de agrupar | Etiqueta de la pista exportada |
|---|---|---|
| Contrabajo en mezcla, 36 notas | 30 bajo eléctrico, 5 bajo sintético, 1 contrabajo | 36 piano |
| Piano en mezcla o control negativo, 72 notas | 72 piano | 72 piano |
| Contrabajo aislado, 36 notas | 17 bajo eléctrico, 7 bajo sintético, 12 lead sintético | 24 bajo eléctrico, 12 lead sintético |
| Piano aislado, 54 notas | 53 piano, 1 lead sintético | 54 piano |

**Interpretación.** En esta mezcla el modelo reconoció un rol amplio de bajo en las 36 notas correctas antes de agruparlas, pero el resultado por pista perdió ese rol. Identificó la clase acústica exacta como primera opción solo en 1/36; apareció entre las tres primeras en 36/36. Prescindir del agrupador no es aún una solución: en solo, el resultado por nota empeoró para un ataque de piano y no recuperó el contrabajo exacto. Los dos falsos de transcripción se mantienen. No se puede inferir robustez cuando ambos instrumentos comparten el mismo registro a partir del banco de Iowa.

**PASS, admisión preliminar de una fuente de contraste.** Once registros de piano vertical de [VSCO 2 CE (CC0)](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) y ocho anclas de contrabajo acústico de [Karoryfer Meatbass (CC0)](https://github.com/sfzinstruments/karoryfer.meatbass/tree/ac9e859564bda286ab5ec672d00ff1aa2fef2895) pasaron una comprobación independiente de altura y periodicidad. El subconjunto de contrabajo de VSCO inspeccionado no pasó y no se admite. Existe al menos una altura de referencia compartida por los dos instrumentos admitidos. **SKIPPED, ensayo de transferencia:** el protocolo se congeló antes de inferir sobre esas fuentes. Separará rol, clase exacta y detección de notas, con un control de piano grave y eventos del mismo registro en ambos instrumentos. La v2.77 permanece intacta; no se ha integrado ningún cambio.

## Transferencia con piano y contrabajo en la misma altura

**PASS, banco e inferencia.** Cinco WAV de seis segundos, 120 notas y 24 ataques de la misma altura MIDI (57), repartidos por igual entre los dos instrumentos en dos mezclas. Se alternó quién tocaba primero, con 190 ms entre ataques y solapamiento de sus colas. Se regeneraron los 15 WAV/MIDI/referencias byte por byte y se contrastaron los recuentos con mir_eval. Son montajes de dos grabaciones CC0 distintas de las de Iowa, no interpretaciones completas ni datos con solapamiento de entrenamiento descartado. El MIDI registra la liberación aplicada en el montaje, no el Note Off original.

| Motor | Altura e inicio TP/FP/FN | Completa contra liberación aplicada TP/FP/FN | Completa contra final audible TP/FP/FN |
|---|---:|---:|---:|
| Dettato, cinco clips | 118/4/2 | 107/15/13 | 107/15/13 |
| Basic Pitch Python, cinco clips | 98/71/22 | 50/119/70 | 67/102/53 |
| v2.77 sin cambios, cuatro clips válidos (90 referencias) | 50/71/40 | 47/74/43 | 47/74/43 |
| v2.77 con guarda experimental, cinco clips | 67/97/53 | 59/105/61 | 59/105/61 |

**FAIL, etiquetado antes de agrupar.** Sobre los mismos eventos de Dettato, la etiqueta por nota recuperó 26/42 ataques de bajo frente a 8/42 con el grupo, pero el piano bajó de 78/78 a 57/78, incluido el control de piano grave (21/21 a 19/21). Solo identificó 2/12 ataques de bajo en la altura compartida y 1/42 como contrabajo acústico exacto. No se cambiaron ni reasignaron eventos; el etiquetado alternativo se rechaza por regresión. Dettato dio 97,52 % F1 en altura e inicio y 88,43 % F1 en nota completa. Mediana CPU por clip: 36,47 s Dettato; 4,49 s v2.77 en los clips válidos; 75 ms Basic Pitch. RSS pico combinado: 1.824 MiB.

**FAIL reproducido en v2.77 y PASS de una protección local.** La mezcla con bajo más tenue disparó una reducción de máximo sobre un conjunto vacío en la fase armónica; no se contabiliza como una transcripción de cero notas. Una guarda experimental se abstiene en ese tramo cuando no hay picos aptos y permite terminar el clip. En los otros cuatro clips y en las ocho pruebas sintéticas reservadas, las notas coincidieron exactamente con las de v2.77 sin cambios. El parche no se incorporó al maestro ni se publicó; la versión congelada es idéntica. La guarda corrige la interrupción, no la precisión ni la identificación instrumental.

## Regresión de la guarda y segundo transcriptor instrumental

**PASS para la protección contra cierre; no implica mejora de transcripción.** Se repitió la inferencia offline sin y con la guarda en seis ventanas de música electrónica de mshoxxDB y cuatro montajes acústicos de Iowa, todos ya congelados. Los **1.007 eventos de salida** coincidieron exactamente en los diez WAV, también con los resultados archivados. Ningún tramo nuevo activó la guarda. Una prueba unitaria en el límite del umbral confirmó que se omite solo el tramo que no aporta ningún pico elegible. Esto amplía a 22 los casos de salida idéntica (incluidos los 12 de la tanda anterior), además del caso original que deja de cerrarse. La protección queda como parche interno de QA: no se modificó ni se publicó el maestro v2.77.

**FAIL para MR-MT3 como alternativa instrumental en este banco.** Con los mismos cinco WAV de piano y contrabajo y las mismas 120 referencias anteriores, [MT3-Infer](https://github.com/openmirlab/mt3-infer/tree/2ea7d3ebbce9ea7bb65110a779e59ac357f2d7e4) ejecutó su adaptador MR-MT3 en CPU y sin red, con los pesos ya fijados. Altura e inicio: 69/103/51 TP/FP/FN (47,26 % F1); nota completa contra liberación aplicada: 45/127/75; contra final audible: 41/131/79. Las 172 notas con altura se etiquetaron como piano: 58 de piano correctas y **0/42 de contrabajo**, tanto usando programa GM exacto como el rol amplio de bajo. Generó además nueve eventos de percusión, fuera del recuento de altura. Mediana 8,84 s por seis segundos de WAV; RSS pico 817 MiB en proceso separado. No se integra ni se usa para corregir las etiquetas de Dettato.

## Qué aporta separar las pistas originales

**PASS para el diagnóstico, no para el producto.** Se regeneraron byte por byte los WAV y sus referencias. En las tres mezclas del banco de transferencia (90 notas), se pasaron a los transcriptores las contribuciones originales de piano y bajo por separado, con la misma ganancia que tenían en la mezcla. Estas pistas se conocen porque se construyeron los clips; el analizador no sabe extraerlas de una canción.

| Motor | Altura e inicio: mezcla → pistas originales (TP/FP/FN) | Nota completa contra final audible: mezcla → pistas originales |
|---|---:|---:|
| Dettato | 89/3/1 → 89/1/1 | 78/14/12 → 89/1/1 |
| Basic Pitch Python | 74/53/16 → 77/46/13 | 46/81/44 → 60/63/30 |

Con las pistas originales, Dettato acertó la altura, el ataque y ambos finales de las 60 notas de las dos mezclas que comparten MIDI 57. En el conjunto de tres mezclas aún quedó un falso y una omisión. Reconoció el rol de bajo en 32/33 notas y en los 12 ataques de bajo en la altura compartida, pero identificó solo **8/33** como contrabajo acústico exacto. Separar explica buena parte del error en duración y rol, no resuelve por sí solo el timbre exacto. Medianas por dos pistas de seis segundos: 69,37 s Dettato y 142 ms Basic Pitch, RSS combinado 1.785 MiB. Los límites de la referencia no cambian: el Note Off original no está disponible.

**FAIL para Demucs en el solapamiento crítico.** Se ejecutó HTDemucs con pesos fijados y sin ajuste sobre los mismos tres WAV. La señal de bajo mejoró globalmente una mediana de +9,76 dB SI-SDR frente a la mezcla, pero empeoró **−17,56 dB** en la mediana de los doce solapamientos de la misma altura. El canal `other` y la mezcla menos el bajo tampoco mejoraron materialmente el piano en esos tramos. La mejora global de audio no certifica que las notas solapadas se separen bien. No se promovió un híbrido ni se cambió la v2.77.

## Prueba de cambios en el ataque y del separador con salida de piano

**FAIL del descriptor de ataque.** Se fijaron dos variantes con las grabaciones aisladas y mezclas de Iowa, antes de leer la reserva de otros intérpretes. Se comparó el perfil de armónicos normalizado a la altura de cada nota, con y sin descontar la energía anterior al ataque. La altura absoluta no era una entrada del clasificador. Ninguna variante recuperó bajo en desarrollo al exigir que no reclasificara piano ni eventos falsos. En los cinco WAV de transferencia tampoco cambió ninguna etiqueta. En las notas de altura compartida, la capacidad de ordenar bajo por encima de piano fue AUC 0,42 sin descuento y 0,56 con descuento (azar: 0,50). No se ajustó el umbral en la reserva y no se incorpora el descriptor.

**FAIL de HTDemucs 6S + Basic Pitch.** Se probó la [versión oficial de seis salidas de Demucs](https://github.com/facebookresearch/demucs), con pistas específicas de piano y bajo, pesos de su registro oficial y CPU offline, en los mismos tres WAV mixtos. La mejora mediana global fue +10,09 dB SI-SDR para bajo y +2,72 dB para piano, pero en los doce solapamientos de la misma altura fue **−15,60 dB para bajo y −4,24 dB para piano**. Puesto delante del mismo Basic Pitch, el separador obtuvo 72/74/18 en altura e inicio, frente a 74/53/16 sin separar; en nota completa contra final audible, 46/100/44 frente a 46/81/44. La ruta de bajo recuperó **0/12** de los ataques del registro compartido. Mediana del separador: 5,92 s por WAV de seis segundos, con 1.519 MiB de RSS combinado. No se integra.

La v2.77 sigue intacta. La separación ideal con pistas originales conserva valor diagnóstico, pero ni las variantes de Demucs ni el descriptor probado reproducen ese resultado a partir de la mezcla.

## Mega 53: primera prueba offline de contrabajo y piano

**PASS para licencia de pesos y ejecución CPU.** [ZFTurbo confirmó MIT para los pesos del modelo de 53 pistas](https://github.com/ZFTurbo/Music-Source-Separation-Training/issues/245), sin avalar los derechos de todos los audios de entrenamiento. El solapamiento con el banco de prueba no se ha podido certificar. Se verificaron los hashes publicados de configuración y checkpoint de [v1.0.21](https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/tag/v1.0.21), con el código de la revisión fijada. Carga estricta, solo tensores, sin red durante la inferencia. El modo CPU usa FP32 y el selector de salidas del modelo para ejecutar las dos pistas pedidas, con el contexto oficial de 20 s completado con silencio para el clip de seis segundos. Coste observado: 82,23 s de inferencia y 4.892 MiB de RSS; no es una prueba de viabilidad en la tablet.

**Mejora localizada, no apta para integrar.** En el único clip fijo con bajo tenue y altura compartida (30 notas), las dos pistas de Mega 53 mejoraron una mediana de +16,61 dB de SI-SDR para bajo y +4,58 dB para piano en los seis solapamientos frente a la mezcla. Precediendo a Basic Pitch, recuperó los 6/6 ataques de bajo en esos solapamientos frente a 0/6 con HTDemucs 6S; recuperó 4/6 de piano. En la prueba completa del clip: 24/17/6 en altura e inicio, regresión frente al Basic Pitch directo (26/15/4). Nota completa: 11/30/19 contra la liberación aplicada y 16/25/14 contra el final audible, frente a 8/33/22 y 15/26/15 en directo. No se integra: falta reproducir la mejora fuera de un solo clip y evitar la regresión de ataques. La v2.77 no se ha modificado.


## Mega 53: comparación en cinco clips congelados

**PASS de reproducción offline.** Se cargó una vez el mismo modelo fijado y se ejecutaron las dos salidas en los cinco WAV de transferencia: tres mezclas (90 notas) y dos controles aislados (30 notas). Se reprodujeron los conteos de notas y el resultado de separación del piloto de bajo tenue. Con tres hilos de CPU, la mediana de inferencia fue de 77,18 s por WAV de 6 s (12,86 veces su duración), la carga inicial de 10,48 s y el pico de RSS de 5.001 MiB. En los doce solapamientos, la mejora mediana fue +16,61 dB de SI-SDR para bajo y +7,84 dB para piano. Las dos mezclas de altura compartida usan la misma interpretación con dos niveles de bajo, no doce interpretaciones independientes.

| Alcance | Ruta | Altura e inicio (TP/FP/FN; F1) | Completa contra liberación aplicada | Completa contra final audible |
|---|---|---:|---:|---:|
| Tres mezclas | Basic Pitch directo | 74/53/16; 68,20 % | 34/93/56; 31,34 % | 46/81/44; 42,40 % |
| Tres mezclas | Mega 53 + Basic Pitch | 76/45/14; 72,04 % | 36/85/54; 34,12 % | 58/63/32; 54,98 % |
| Cinco clips | Basic Pitch directo | 98/71/22; 67,82 % | 50/119/70; 34,60 % | 67/102/53; 46,37 % |
| Cinco clips | Mega 53 + Basic Pitch | 104/90/16; 66,24 % | 58/136/62; 36,94 % | 82/112/38; 52,23 % |

**FAIL de integración del transcriptor híbrido.** En los cinco clips, la precisión de ataque bajó de 57,99 % a 53,61 %, aunque la sensibilidad subió de 81,67 % a 86,67 %. En piano grave aislado aparecieron 31 falsos ataques frente a 12 sin separar. Las referencias de duración siguen midiendo liberación aplicada al render y final audible, no el Note Off original de las grabaciones.

**FAIL de reclasificación automática; hallazgo útil en mezclas.** En una prueba separada se mantuvieron exactamente las alturas, inicios y duraciones de Dettato. Solo se comparó la etiqueta de rol, usando una coincidencia no ambigua de altura e inicio (±50 ms) con las notas transcritas de las pistas separadas. En las mezclas, el bajo pasó de 0/33 a 26/33 aciertos sin falsos bajos, y el piano conservó sus 57/57. En la altura compartida, el bajo pasó de 0/12 a 12/12 y el piano se mantuvo en 12/12. Sin embargo, un piano grave aislado pasó a bajo y el bajo aislado bajó de 8/9 a 5/9. Las etiquetas indican roles, no un programa exacto de contrabajo. No se integra ninguna ruta; tampoco se reajustan umbrales sobre estos clips. La v2.77 sigue intacta.


### Prueba de sugerencias sin cambiar la transcripción

**PASS acotado, sin integración.** La variante exige coincidencia única por ambos lados en altura e inicio (±50 ms) y al menos dos ataques separados más de 100 ms en cada pista estimada. Solo propone etiquetar como bajo una nota que Dettato ya etiquetó como piano. No sugiere el cambio inverso ni altera la transcripción de partida.

En la revisión retrospectiva de los cinco clips anteriores, conservó los 12/12 ataques de bajo en altura compartida y no propuso cambios en los dos controles aislados. Se contrastó la regla sin ajustarla en dos clips con grabaciones de otros instrumentos e intérpretes, del banco previo de Iowa: en la mezcla con bajo enmascarado propuso 12 cambios correctos de 12, con 18/18 de piano conservadas; en piano aislado no hizo ninguna propuesta y conservó 18/18. En la mezcla quedó un falso ataque previo de Dettato, sin cambio. Los registros de piano y bajo no se cruzan en estos dos clips de Iowa, así que esta comprobación no valida nuevos solapamientos ni generaliza a canciones. La separación tardó entre 76 y 77 s de CPU por clip de 6 s, con pico de 4.968 MiB de RSS. No se toca la v2.77 ni se promueve una versión.


### Reserva de altura compartida con otra fuente

**PASS de reproducibilidad; FAIL de transferencia del asesor.** Se construyeron dos mezclas nuevas y dos controles aislados (48 referencias en total) con [grabaciones de University of Iowa Electronic Music Studios](https://theremin.music.uiowa.edu/mis.html). Piano y contrabajo comparten las alturas MIDI 41 y 45; se verificaron los fundamentales aislados antes de mezclar. Las dos mezclas usan secuencias distintas, con 12 pares de ataques solapados en total. Se congelaron los WAV y sus referencias antes de inferir y se regeneraron byte por byte (SHA-256 del manifiesto: `9c25279120a0384f8fa88946fa4c888d6ec9e5ea2fcd6fb918998db5223b2506`). La regla de sugerencias no se reajustó.

Dettato acertó 46/6/2 en altura e inicio, 41/11/7 contra la liberación aplicada y 37/15/11 contra el final audible (TP/FP/FN). Etiquetó como guitarra acústica los 40 eventos que detectó en las mezclas y los seis del piano aislado. El asesor se abstuvo en los cuatro casos: solo estaba autorizado por su regla a sugerir bajo sobre notas agrupadas como piano. No corrigió ningún ataque solapado ni empeoró el registro de notas. Las seis notas de bajo aislado conservaron su rol amplio de bajo.

El diagnóstico por separado mostró que Mega 53 + Basic Pitch recuperó 8/12 ataques compartidos de bajo y 9/12 de piano en las mezclas, pero la salida de bajo contenía 11 falsos ataques al pasarle solo piano grave. Por eso no se amplía la reclasificación a cualquier etiqueta. Mediana de separación: 77,28 s por clip de 6 s; RSS pico 4.936 MiB. No se integra ni se modifica la v2.77.


## Dónde se pierden notas y finales en la v2.77

**PASS de trazabilidad.** Se observaron las siete etapas de la ruta original, sin alterar sus salidas, en seis mezclas FM sintéticas con MIDI programado y ocho mezclas ya fijadas de FM1-GM emulado. Las catorce reejecuciones reprodujeron el registro de eventos o los conteos archivados y los dos evaluadores concordaron. En estos clips las seis etapas posteriores al detector inicial no cambiaron ningún evento. El detector por cuadros y el banco de candidatos del rescate inicial cubren MIDI 45–84; eso no limita de la misma forma todas las rutas de la aplicación.

**FAIL de relleno automático de graves.** En las cuatro mezclas FM reservadas, la v2.77 omitió las 43 notas inferiores a MIDI 45; otro conjunto de cinco mezclas controladas GM/FM añadió 42 omisiones en ese registro. Añadir solo eventos de Dettato bajo el límite, sin quitar ni mover los del motor propio, recuperó 43/43 y 42/42 respectivamente. Pero en el diagnóstico de mshoxxDB solo recuperó nueve ataques según las referencias suministradas y añadió 255 falsos frente a esas mismas referencias. Exigir además periodicidad independiente redujo el balance a dos recuperaciones y 58 falsos. Las etiquetas MIDI de mshoxxDB no certifican la altura acústica de todos los timbres. Aun así, el resultado no alcanza el requisito de no regresión; no se integra la ruta.

**Mejora de Note Off experimental, no del final audible.** En la reserva FM, 18 de los 37 ataques correctos de la v2.77 tenían el final demasiado tarde frente al Note Off y tres demasiado temprano. Una regla fija acepta solo un final al menos 50 ms anterior propuesto por Dettato, cuando el evento coincide por altura e inicio en ambos sentidos y el cambio deja al menos 50 ms de duración. Se contrastó sobre los mismos eventos y con una segunda fuente emulada, manteniendo las alturas y ataques exactamente iguales:

| Banco | Nota completa contra Note Off, antes → con propuesta (TP/FP/FN) |
|---|---:|
| FM reservado, 109 notas | 16/84/93 → 34/66/75 |
| FM1-GM emulado, 72 notas de reserva | 15/105/57 → 24/96/48 |
| Cinco mezclas controladas GM/FM, 138 notas | 25/169/113 → 44/150/94 |
| mshoxxDB conocido, referencia MIDI no acústica | 79/787/959 → 87/779/951 |

En FM1-GM, nueve de los once cambios corrigieron finales, uno siguió dentro de tolerancia y otro afectó a un ataque que ya era falso. En FM, si se usara esta propuesta como final audible, los aciertos de nota completa caerían de siete a cero. La propuesta queda como diagnóstico de Note Off; no sustituye el final audible ni se promueve a la v2.77. Ningún firmware, dispositivo ni recurso privado se publicó o modificó.


### Prueba causal: cambiar solo el Note Off

**PASS de reproducción; FAIL de estimación automática.** Se congelaron cuatro pares de mezclas sintéticas, con 96 notas en total. En cada pareja se retrasó 160 ms el Note Off de seis notas objetivo; se mantuvieron las alturas, los ataques, el nivel de mezcla y las notas acompañantes. En los sonidos de disparo único, los dos WAV fueron idénticos byte por byte aunque el MIDI era diferente. Manifiesto SHA-256: `a172034e0dfb665933e1cef34fda821775edb8a14ea800844ec5bdde39f25a68`.

| Grupo de notas objetivo | Propuestas acertadas ±50 ms / emitidas | Parejas con ambos finales correctos |
|---|---:|---:|
| Caída rápida | 12 / 12 | 6 / 6 |
| Caída lenta | 8 / 11 | 3 / 6 |
| Mezcla con otra nota y eco | 12 / 12 | 6 / 6 |
| Disparo único sin efecto audible del Note Off | 12 propuestas sin evidencia audible | No evaluable con el audio |

La regla de adelanto no distingue por sí sola el último caso: emitió el mismo resultado ante los dos comandos distintos. Una calibración separada en seco, con alturas y duraciones ajenas a las mezclas, sí clasificó ese timbre como no observable. Los otros tres perfiles respondieron al cambio de tecla, pero eso no certifica el instante exacto: quedaron tres propuestas erróneas en la caída lenta y una abstención. La inferencia externa tardó una mediana de 35,70 s por WAV de 7 s y el proceso combinado alcanzó 1.706 MiB de RSS.

**PASS del exportador conservador.** Se ejecutó la salida normal con los 105 eventos del motor propio de estos ocho WAV: conservó todas las alturas y duraciones de entrada y dejó vacíos los 105 campos de Note Off no verificado, aunque en paralelo existían sugerencias experimentales. El exportador no confunde el último punto audible con el mensaje MIDI. La v2.77 sigue intacta; no se integra la regla automática.


## Comprobar el ataque grave antes de añadirlo

**FAIL de integración.** En ocho mezclas emuladas con pistas originales verificadas, la v2.77 omitió las 40 notas de bajo por debajo de MIDI 45. Para 30 de ellas había una predicción sin pareja una o dos octavas por encima, cerca del ataque. Un análisis fijo del fundamental confirmó el ataque de 34 de las 40 en la mezcla y de 36 en sus pistas aisladas. La coincidencia temporal con la octava no demuestra que esa predicción sea la misma nota.

Se probó añadir una nota grave externa solo si su fundamental subía al menos 6 dB respecto al tramo previo y sobresalía al menos 6 dB sobre las bandas vecinas. Recuperó 39 de las 43 omisiones graves en la reserva FM sin sumar falsos, pero en mshoxxDB el total pasó de 158/708/880 a 165/799/873 (TP/FP/FN). Como en las otras pruebas, los MIDI de mshoxxDB no son una certificación acústica. El aumento de falsos frente a esas referencias impide promoverlo.

## YourMT3+: comparación offline con pesos oficiales

**PASS para acceso y ejecución; FAIL de integración.** La [ficha oficial de los pesos](https://huggingface.co/mimbres/YourMT3/tree/e45ebd70398682d54b7bb1901a5216e18f3b1824) indica Apache-2.0 y el depósito oficial permite descargar sin aceptación previa. Esto es independiente de la licencia GPL-3.0 del repositorio de GitHub. Se usó el código vendorizado Apache-2.0 de MT3-Infer, fijado por revisión. Se verificaron los 542.707.465 bytes del checkpoint YMT3+ frente a su SHA-256 oficial, se descartaron los metadatos de entrenamiento sin ejecutar sus clases, y se cargaron los 192 tensores en CPU sin red. No se usó la deserialización sin restricciones del cargador de origen. El solapamiento con entrenamiento no está certificado.

| Banco común | Altura e inicio (TP/FP/FN) | Nota completa contra MIDI o liberación aplicada | Nota completa contra final audible |
|---|---:|---:|---:|
| Cuatro mezclas FM, 109 notas | 72/35/37 | 49/58/60 | 7/100/102 |
| Cinco clips de transferencia instrumental, 120 notas | 110/33/10 | 88/55/32 | 88/55/32 |
| Seis fragmentos de mshoxxDB, 1.038 notas melódicas evaluables | 200/892/838 | 72/1020/966 | N/D |

En transferencia recuperó 21/42 etiquetas amplias de bajo y 77/78 de piano; en la altura compartida acertó 3/12 ataques de bajo y 12/12 de piano. En el audio electrónico, la nota completa quedó por debajo incluso de la v2.77 (79 aciertos, 787 falsos), a pesar de encontrar más ataques. Las 1.053 salidas de percusión no se puntuaron por falta de referencia comparable. Medianas: 1,29 s por seis segundos en transferencia y 6,47 s por 30 segundos en mshoxxDB; pico máximo de RSS 934 MiB. No se reemplaza el motor. [MuScriptor small](https://huggingface.co/MuScriptor/muscriptor-small) sigue con aceptación de condiciones para acceder y no se ejecutó ni se descargó mediante copias de terceros. La v2.77 permanece intacta.


## Límite de las combinaciones y auditoría de la referencia electrónica

Se midió un **techo teórico de cobertura**, no un motor combinado: con las referencias ya conocidas, el evaluador eligió la mejor coincidencia uno a uno de entre las notas realmente emitidas. No se combinaron trozos de notas ni se generó una salida de usuario.

| Alcance | Mejor motor solo | Techo sin YourMT3+ | Techo con YourMT3+ |
|---|---:|---:|---:|
| mshoxxDB, altura e inicio (1.038 etiquetas) | 452 | 529 | 574 |
| mshoxxDB, nota completa contra el MIDI publicado (1.038 etiquetas) | 211 | 271 | 311 |
| FM reservada, nota completa contra el final audible (109 notas) | 64 | 64 | 66 |
| Transferencia instrumental, nota completa contra el final audible (120 notas) | 107 | 108 | 108 |
| Transferencia instrumental, rol amplio de bajo (42 notas) | 21 | 8 | 22 |

El conjunto de transferencia compara Dettato, Basic Pitch, MR-MT3 y YourMT3+; en los demás se usa v2.77 en lugar de MR-MT3. Para rol se excluye Basic Pitch, que no da instrumentos. El techo no mide precisión y no garantiza que exista una regla para elegir esas notas sin saber la respuesta.

**Aclaración: nota sin correspondencia MIDI no equivale siempre a nota falsa.** Se revisaron las pistas originales disponibles sin cambiar el banco. En dos ventanas de la misma canción, el bajo ofreció 37 ataques aislables donde hubo acuerdo entre pico espectral, periodicidad y ataque. La altura audible estaba dos octavas por debajo de lo anotado en el MIDI de control en esos 37 casos. Contra la altura realmente observada, Dettato acertó 37/37, Basic Pitch 32/37, YourMT3+ 17/37 y la v2.77 0/37 en la mezcla original. Son ataques positivos, no una prueba de precisión ni de Note Off.

La regla de ataque grave de la prueba anterior recuperó los 37 ataques corroborados; 33 de esos eventos están entre los 91 que habían quedado sin correspondencia con el MIDI. Por tanto, al menos 33 no son falsos acústicos. El resto no queda validado ni automáticamente descartado por esta revisión. Se conservan las métricas históricas contra MIDI y el resultado acústico por separado; no se cambia ningún denominador y no se integra la regla ni se altera la v2.77.


## Cobertura de pistas y prueba de transferencia FM con comandos originales

**mshoxxDB: FAIL para certificar negativos de la mezcla completa.** En seis ventanas fijas se examinaron 168 bloques de un segundo, con 100 ms de contexto por lado. En 25 todos los bajos aislados disponibles estuvieron por debajo de −80 dBFS de pico. Ninguna mezcla estuvo por debajo de ese umbral ni se reconstruyó con la suma directa de sus pistas locales dentro de esa tolerancia. La diferencia puede deberse a pistas no disponibles, niveles o procesamiento de mezcla. No se convierte una pista de bajo silenciosa en una etiqueta negativa de toda la mezcla y no se modifica el banco original.

**YM2413-MDB v1.0.2: PASS de preprueba de referencia; SKIPPED para certificación general.** [Depósito publicado en Zenodo](https://zenodo.org/records/7520537), con licencia CC BY 4.0 en su ficha. Se eligieron por metadatos cuatro piezas cortas de juegos distintos. Se extrajeron únicamente las dos primeras para esta fase, verificando intervalo HTTP y CRC de cada miembro ZIP. Las otras dos no se ejecutaron. En las dos muestras, los 956 eventos de escritura YM2413 y la duración reconstruida a 44,1 kHz coincidieron entre los VGM y YDR publicados. Los WAV tienen una muestra menos que sus comandos; no se aplicó corrección temporal. La [especificación VGM](https://github.com/vgmrips/vgmplay-legacy/blob/master/VGMPlay/vgmspec171.txt) y el [manual Yamaha OPLL](https://map.grauw.nl/resources/sound/yamaha_ym2413.pdf) definieron el reloj, las escrituras y la altura. Se excluyeron ciclos en la misma muestra, cambios de frecuencia, volumen o timbre dentro de una nota, percusión y bordes, y se conservaron 37 anclas de tecla estable (27 por debajo de MIDI 45). El MIDI de conversión directa coincide en el ataque exacto de las 37 y en ambas marcas exactas de 36. La subida de energía en la frecuencia prevista, sin retocar la altura ni el tiempo, respalda 11 anclas en el WAV: no respalda ni invalida las demás.

| Motor, dos WAV originales, CPU offline | Altura e inicio de tecla (37 anclas) | Altura e inicio y fin de tecla (37) | Inicio en las 11 anclas corroboradas en WAV | Ataques graves según comandos (27) |
|---|---:|---:|---:|---:|
| v2.77 | 5 | 5 | 5 | 0 |
| Basic Pitch ONNX | 18 | 14 | 11 | 9 |
| Dettato | 37 | 37 | 11 | 27 |

Se usa emparejamiento uno a uno (±50 ms al inicio, y el mayor de 50 ms o el 20 % de la duración al cierre). Fin de tecla no equivale a final audible. Las predicciones que quedan fuera de estas anclas no se pueden clasificar: no se calcula precisión, F1 ni identificación instrumental completos. El origen es FM de videojuegos, no música electrónica moderna; el solapamiento con entrenamiento no está certificado. Dettato tardó 32,6–35,6 s por cada corte de unos 6 s (pico 1.587 MiB RSS, observación de preprueba, no medición dedicada de rendimiento). Se confirma el hueco grave del motor propio en otro origen, pero **no se aprueba ninguna integración**. Pendientes: negativos con percusión sola y positivos de bajo grabado de fuente verificable. La v2.77 permanece intacta.

## Controles de bajo grabado y percusión sin melodía

**PASS en preprueba de contraste; FAIL para promocionar la regla actual.** Se usaron [IDMT-SMT-Bass-Single-Track](https://zenodo.org/records/7544099) e [IDMT-SMT-Drums](https://zenodo.org/records/7544164), CC BY-NC-ND 4.0, únicamente para evaluación privada no comercial. El manifiesto de selección se cerró antes de inferir. Se conservó la reserva sin usar y no se presume independencia del entrenamiento. Un negativo se marcó **SKIPPED** porque su XML identifica otra toma distinta del WAV. No se corrigió renombrándolo ni se introdujo otro para cubrirlo.

- En cinco fragmentos de bajo eléctrico aislado, la v2.77 acertó 0/74 notas graves nominales de altura e inicio, Dettato 73/74 y la regla de incorporación por subida de fundamental 57/74 (64 añadidas en total, siete no confirmadas por ese subconjunto). Sobre las ocho anclas con respaldo espectral en el WAV: 0/8, 8/8 y 8/8, respectivamente. El XML no valida el final audible ni las predicciones fuera del subconjunto.
- En dos fragmentos que solo contienen bombo, caja y charles, la v2.77 emitió 66 eventos melódicos sin referencia y Dettato no emitió ninguno. La regla no añadió graves, pero tampoco quita los 66 eventos previos porque es solo aditiva. No se puntuó el reconocimiento de golpes.
- La subida de energía grave por sí sola no certifica el rol musical: 31 de 901 hipótesis distintas de altura y tiempo colocadas en golpes de batería pasaron la regla. Eran propuestas artificiales del evaluador, no falsos positivos medidos del motor. El siguiente contraste debe separar bombo solo de bombo con bajo coincidente, sin vetar por coincidencia temporal.
- Ejecutar solo el camino melódico de Dettato reprodujo exactamente las 93 salidas de altura de las dos prepruebas YM2413, en el mismo orden; no se verificó una mejora de velocidad. No se incorpora un modo nuevo ni se modifica la v2.77.

## Bajo contra el mismo bombo: prueba causal y reserva

Se dejó idéntica la pista de percusión de cada par. Las variantes añadieron bajo eléctrico grabado a nivel igual o 6 dB por debajo, con el ataque coincidente con el bombo o separado 180 ms. La ventana y el ataque de referencia se fijaron antes de ejecutar los motores; cada ataque tenía respaldo acústico en la toma aislada. Son mezclas privadas de control, no canciones naturales completas. No se publica el material de origen ni sus derivados.

| Alcance | v2.77 | Basic Pitch | Dettato | Regla rápida aditiva |
|---|---:|---:|---:|---:|
| Desarrollo: ataques controlados de bajo (6) | 0 | 6 | 6 | 6 |
| Desarrollo: salidas melódicas en dos negativos de percusión | 67 | 3 | 0 | 67 existentes, 0 añadidas |
| Reserva: ataques controlados de bajo (6) | 0 | 5 | No ejecutado | 3 |
| Reserva: salidas melódicas en cuatro negativos de percusión | 151 | 10 | No ejecutado | 151 existentes, 0 añadidas |

Dettato asignó correctamente una categoría amplia de bajo eléctrico a los seis ataques del desarrollo. La v2.77 no emitió esas alturas graves. En reserva se analizaron los cuatro negativos; dos de los pares asignados no tenían un ataque de bajo corroborable en el intervalo prefijado y no se puntuaron como positivos. La regla aditiva no quita eventos que ya emitía la v2.77. En las dos pérdidas de reserva en que Basic Pitch sí proponía la nota, la regla volvía a admitirla al sustraer la pista exacta del bombo conocida por el evaluador. Eso aísla un efecto de enmascaramiento, pero esa pista no está disponible en una mezcla del usuario y no es una solución de producto.

**FAIL de integración.** La misma regla rápida, sin reajustar, aumenta los aciertos de ataque de 37 a 69 en 109 notas de la reserva FM anterior, pero añade dos falsos de ataque y pasa de 16/81/93 a 18/113/91 en nota completa respecto al Note Off (TP/FP/FN). En mshoxxDB conserva el MIDI original: los aciertos de ataque pasan de 158 a 164 y los eventos sin correspondencia MIDI, de 708 a 782. Por separado, recupera 32 de 37 ataques graves corroborados acústicamente. No se toman los eventos sin correspondencia MIDI como falsos acústicos confirmados. No hay candidata aprobada ni cambios en la v2.77.

## Instrumento, final audible y decisión de integración

**Altura correcta no equivale a función musical correcta.** En los 37 ataques de bajo corroborados de una misma pieza de mshoxxDB, Dettato acierta altura e inicio en 37 y asigna los 37 a *synth lead* en vez de al rol de bajo aportado por la pista. En dos reejecuciones con la pista de bajo original aislada (30 s cada una), vuelve a dar 37 aciertos de altura e inicio y la misma categoría en los 37. Por tanto, en este caso la mezcla no es la causa necesaria de la discrepancia. YourMT3+ acierta altura e inicio en 17 y también el rol amplio de bajo en 15. Basic Pitch no aporta etiquetas de instrumento. Las seis pruebas de bajo eléctrico grabado sí dieron la categoría correcta con Dettato; no se extrapola entre timbres. El rol de una pista no identifica el preset empleado. Las 27 anclas YM2413 bajo MIDI 45 de la preprueba proceden de selecciones de timbre de tipo guitarra, otro motivo para no etiquetar por altura sola.

**Final audible medido por separado.** En las 109 notas FM controladas, la v2.77 da 7/90/102 contra final audible (TP/FP/FN). La regla rápida, con o sin estimación armónica derivada de una [separación por medianas](https://www.dafx.de/paper-archive/details.php?id=DsmIVcydPX66AuaqEmKyTQ), da 23/108/86. Hay más aciertos y también 18 falsos adicionales en esta métrica. Contra MIDI Note Off da 18/113/91, comparado con 16/81/93 de v2.77. En la prueba electrónica, la corrección armónica deja igual la recuperación acústica de 32/37 y agrega seis eventos sin correspondencia MIDI respecto a la regla rápida anterior. No supera la prueba de no regresión. El control reproducible de aceptación comprueba el SHA del maestro, conserva cada caso y denominador, y no permite aprobar por mejora agregada, evidencia incompleta o resultados diagnósticos. **No se publica una candidata.**

Como fuente adicional, se verificaron los metadatos de [WaivOps EDM-TECH](https://zenodo.org/records/17584890), CC BY 4.0: 11.270 inventarios de sonidos por bucle, 258 que incluyen la etiqueta de sintetizador de acordes y ningún campo con marcas temporales por nota o golpe. No se descargó el audio de 12,1 GB ni se admite como banco de transcripción alineado. El inventario por bucle no certifica por sí solo negativos acústicos.

## Equivalencia de timbre FM bajo ecualización: reserva sintética

Se contrastó un estimador de modulación de fase estacionaria de dos operadores, con altura de portadora conocida. Usa las parejas de bandas laterales para estimar la influencia de una ecualización suave antes de aproximar relación e índice de modulación, a partir de las magnitudes de Bessel descritas por [Chowning](https://aes.org/publications/elibrary/elibrary-page/?id=1954). El protocolo y los 84 WAV de reserva quedaron fijados antes de mirar resultados. Se cambió el generador respecto al ensayo de desarrollo y se variaron notas, fases, índices y filtros. Acierto exige relación exacta e índice dentro de 0,04 radianes; no identificar un caso cuenta como abstención.

| Condición, 12 por fila | Estimador anterior: aciertos | Estimador nuevo: aciertos |
|---|---:|---:|
| Sin filtro | 12 | 12 |
| Pasa-altos variado | 1 | 10 |
| Pasa-bajos variado | 2 | 6 |
| Banda de ecualización destacada o atenuada | 0 | 1 |
| Ecualización combinada | 0 | 6 |
| Nota superpuesta | 0 | 0 |
| Relación no entera fuera del modelo | 0 | 0 |

**PASS en el protocolo sintético acotado:** 35 aciertos, 49 abstenciones, ninguna estimación errónea (antes: 15 aciertos, 68 abstenciones, 1 errónea). Se repitió la ejecución y se obtuvo el mismo resultado. Sigue siendo una equivalencia de sonido en señales controladas, no una recuperación del preset o topología reales del FM-1 ni una garantía en una mezcla musical. Solo investigación offline, sin integración y sin cambios al maestro.

## Transferencia de timbre entre notas en un sintetizador FM emulado

Referencia independiente del generador analítico anterior: [emu2413](https://github.com/digital-sound-antiques/emu2413/tree/01e190e16480cc957ac9895100884aaba39ca2bc), implementación C con licencia MIT. La compilación local de Game Music Emu no admitía YM2413; se sustituyó solo el renderizador de prueba, sin cambiar el estimador ni la selección de sonidos. Se congelaron 15 sonidos de fábrica y ocho configuraciones controladas del chip, con una nota de ajuste y tres alturas de transferencia. No son grabaciones del FM-1.

- **Parámetros FM equivalentes:** de 253 comprobaciones previstas, 123 pasaron el filtro de estabilidad y 130 no eran aptas. El estimador emitió una aproximación en 11 comprobaciones, todas del mismo sonido controlado sin realimentación; las 11 superaron el criterio espectral frente a una senoide. No emitió ninguna aproximación para los sonidos de fábrica, las configuraciones con realimentación o las relaciones solapadas. **No se generaliza** el resultado de la reserva sintética a presets.
- **Reproducción por semejanza sin identificar parámetros FM:** a partir de una nota aislada por sonido, se compararon 92 notas emuladas nuevas a otras alturas y duraciones de pulsación. Con la misma envolvente de amplitud, el error espectral mediano (distancia coseno de magnitudes, menor es mejor) fue 0,1253 con una senoide, 0,01495 con armónicos fijos y 0,00590 con armónicos que evolucionan durante la nota. La mejora mediana no es uniforme: en dos notas el error aumentó más de 0,01 frente a armónicos fijos. El error relativo mediano de envolvente quedó aproximadamente en 0,0256 en las tres variantes. Se usaron los tiempos de tecla declarados, no tiempos inferidos del audio.

Ambas evaluaciones se repitieron desde procesos nuevos con resultados idénticos.

**Decisión:** conservar la reproducción por semejanza como experimento. No prueba equivalencia de fase, identificación de preset, fidelidad perceptiva, ni funcionamiento sobre mezclas o hardware real. No pasa el criterio de ausencia de regresiones ni cambia el estado de aceptación del transcriptor. v2.77 sigue intacta.

## Exportación offline de rol aportado por pistas alineadas

Se verificó un CSV auxiliar sobre nueve mezclas preparadas con grabaciones de dos bancos acústicos. El programa solo acepta que las pistas sumen el WAV de mezcla muestra a muestra dentro de la tolerancia de redondeo PCM16. Usa la subida local de armónicos para respaldar, nota a nota, un rol **declarado por quien aporta la pista**. Mantiene el orden, altura, inicio, fin y etiqueta original del motor en las 174 filas. No separa una mezcla y no verifica por sí mismo que la pista llamada «bajo» contenga un bajo.

| Banco | Rol de bajo correcto / falsos / omitidos | Piano correcto / falsos / omitidos | Bajos correctos con piano en la misma altura |
|---|---:|---:|---:|
| Registros graves de Iowa | 27 / 3 / 3 | 18 / 3 / 0 | 12 / 12 |
| Segundo banco de fuentes grabadas | 39 / 3 / 3 | 77 / 0 / 1 | 12 / 12 |

En los mismos eventos, el criterio de pista más fuerte acertó 18 de esos 24 bajos solapados; la etiqueta del motor por sí sola, ninguno. De 164 ataques con altura e inicio emparejados, el CSV respaldó bien 161 y se abstuvo en tres. Asignó además nueve roles a eventos sin correspondencia en la referencia: no corrige los falsos de transcripción. Dos ejecuciones dieron resultados idénticos. Con pistas desplazadas 20 ms, ausentes o duplicadas se abstuvo; rechazó un registro ligado a otro WAV y no sobrescribió archivos.

**Decisión:** conservar el auxiliar como prueba privada. No generaliza a canciones masterizadas, no arregla las duraciones ni acredita una interfaz offline final. No se integra ni cambia v2.77.

## Verificación offline de la interfaz incluida en el maestro

Se abrió el HTML original desde el ZIP congelado, como archivo local en Chromium 143 con la red bloqueada, en tres tamaños (escritorio, tableta horizontal y móvil vertical). No hubo solicitudes externas de la app ni excepciones JavaScript. En los tres tamaños pasaron las 16 pestañas, el cambio de canción y bloque, el cuaderno local tras recarga, el rechazo de un WAV no reconocido, inicio y parada del audio sintético y exportación e importación del proyecto multipatrón, incluido el rechazo de un proyecto inválido.

**Descarga repetida de MIDI:** en la misma sesión, la undécima descarga individual no llegó tanto al recorrer los ejercicios hacia delante como al hacerlo hacia atrás. El archivo que falló cambió con el orden; un ejercicio inicialmente afectado descargó bien por separado. Los 16 MIDI embebidos se verificaron con un lector independiente. En una copia privada se probó una sola descarga ZIP con los 16 ejercicios didácticos: abrió sin errores, los MIDI coincidieron byte por byte y el ZIP fue idéntico en los tres tamaños y al repetir la prueba. No se modificó el maestro ni se distribuyó la copia.

**Alcance:** se probaron tamaños de pantalla emulados, no un dispositivo Android. No se verificó la carga positiva del álbum privado ni una transcripción de WAV nueva desde el HTML: esa interfaz sirve análisis precalculados y no incluye el motor experimental v2.77. Las pruebas de navegación y exportación didáctica no sustituyen la aceptación del transcriptor.

## Prueba de inferencia real desde un WAV nuevo, offline en navegador

Se verificó un HTML privado autónomo de 3,79 MB: archivo WAV local → transcripción con [Basic Pitch TypeScript](https://github.com/spotify/basic-pitch-ts) 1.0.1 en WebAssembly → descarga CSV. El modelo no se modificó ni se descargó durante la ejecución. Se resolvió una incompatibilidad del enmarcado de audio con el backend WASM. El prototipo no altera ni se integra en el maestro v2.77.

Los seis WAV de 30 s de mshoxxDB y las referencias MIDI fueron exactamente los del banco anterior, sin ajustar umbrales. El CSV produjo el mismo conjunto de notas, alturas y tiempos que Basic Pitch TypeScript en Node; en una ventana cambió solo el orden frente a esa salida. Dos ejecuciones en navegador reprodujeron las filas y su orden. Frente a los MIDI publicados:

| Ruta | Altura e inicio: aciertos / sin correspondencia / omitidas · F1 | Nota completa: aciertos / sin correspondencia / omitidas · F1 |
|---|---:|---:|
| v2.77 | 158 / 708 / 880 · 16,60 % | 79 / 787 / 959 · 8,30 % |
| Prototipo Basic Pitch WASM | 151 / 550 / 887 · 17,37 % | 15 / 686 / 1.023 · 1,73 % |

Desde la lectura del WAV hasta las notas transcurrieron 3,62–4,98 s por recorte en Chromium x86, incluida la carga local en el primer recorte; la descarga del CSV se verificó aparte. Pico de memoria proporcional del árbol del navegador: 391 MiB. No se observaron peticiones externas. Admite PCM16 mono o estéreo de 0,25 a 30 s a 16, 22,05, 44,1 o 48 kHz. Controles de silencio y entradas inválidas correctos; un tono sintético generó una nota adicional a 48 kHz. No identifica instrumento ni interpreta el fin estimado como MIDI Note Off. No es una medición en Android físico.

**Decisión:** la ruta WAV nuevo → CSV funciona sin Internet. No se integra: la mejora modesta de F1 de inicio no compensa la regresión fuerte de notas completas.

## Fin audible por nota en pistas alineadas: mejora parcial, sin integración

Se probó una columna opcional de fin audible que no sustituye el fin original ni modifica altura, ataque, etiquetas o número de eventos. Solo estima el cruce del 1 % del nivel de pico cuando las pistas reconstruyen la mezcla, hay una nota dominante y coinciden la envolvente de la pista y la energía de su altura. No es un umbral de audición humana ni un mensaje MIDI Note Off. Margen de evaluación: 50 ms.

- **Nueve mezclas de muestras grabadas, con las 174 detecciones originales intactas:** ofreció 32 finales, de los que 31 coincidieron con la referencia; se abstuvo en 142. Al conservar el fin anterior cuando se abstiene, los aciertos suben de 134 a 136 sobre 168 notas de referencia. También ofreció un fin para un evento de altura errónea ya presente en el motor.
- **Reserva de 69 notas con inicios conocidos y perturbados, a partir de las mismas familias de muestras y con nuevos montajes:** acertó las 35 estimaciones que emitió; se abstuvo en 44 filas, incluidos diez eventos señuelo. Conservar el fin anterior en las abstenciones da 60 aciertos frente a 53. Es una prueba condicional al ataque disponible, no una prueba de transcripción libre ni de intérpretes nuevos.
- **Caso de octava:** el evento incorrecto coincidía con el segundo armónico de la nota real. Un veto de subarmónicos bloqueó 6 de 6 falsos de octava sintéticos y conservó 6 de 6 notas altas sin interferencia; se abstuvo también en 6 mezclas con ambas octavas. No bloqueó el error de octava de la grabación. Un componente de octava grave débil no basta para decidir qué nota se tocó.

Las dos evaluaciones se repitieron con resultados idénticos.

**Decisión:** conservar el auxiliar como prueba privada. La baja cobertura y el evento incorrecto impiden ofrecer una actualización fiable. El maestro v2.77 no cambia.

## Comprobación de octava con armónicos impares

Se probó una segunda comprobación que retira la energía explicada por la nota alta y busca, en dos ventanas, armónicos que solo encajan en la octava grave. En siete ataques aislados de bajo grabado, tanto la comprobación anterior como la nueva rechazaron los siete candidatos provocados una octava por encima. Ninguna rechazó los siete candidatos correctos de bajo ni los nueve de piano. Son consultas con ataques conocidos, no nuevas detecciones. El ensayo sintético mantuvo el mismo patrón que la comprobación anterior.

La nueva comprobación tampoco resolvió el error del pasaje de bajo que motivó esta fase: la afinación estimada no fue estable entre ventanas y los armónicos graves no se distinguieron del entorno con suficiente margen. Se conservó la evidencia sin modificar la nota, rebajar los umbrales sobre el mismo ejemplo o tocar v2.77. Los resultados se reprodujeron en otra ejecución. No hay mejora comprobada que justifique integrar esta alternativa.

## Qué limita más la transcripción: altura, ataque o duración

Se reevaluaron las mismas predicciones y referencias congeladas, emparejando cada evento como máximo una vez. Los ensayos de corrección ideal miran la referencia: son techos, no resultados del motor. No cambian el criterio oficial de 50 ms de inicio ni el de nota completa.

| Banco y motor | Notas de referencia | Altura e inicio exactos | Completas | Techo si solo se arregla el final |
|---|---:|---:|---:|---:|
| Electrónica, etiquetas MIDI publicadas, v2.77 | 1.038 | 158 | 79 | 158 |
| FM controlado, v2.77, Note Off | 109 | 37 | 16 | 37 |
| Grabaciones ensambladas, Dettato, fin audible | 120 | 118 | 107 | 118 |

En el MIDI electrónico, incluso pudiendo corregir idealmente una o dos octavas por evento, sin perder aciertos previos, v2.77 solo ganaría 99 inicios; corregir el tiempo individual dentro de 250 ms sin cambiar la altura aportaría como máximo 142. Los techos no se suman. Un solo ajuste de reloj elegido sin usar la pieza que se evalúa redujo los aciertos de 158 a 150; ni siquiera eligiendo ese ajuste conociendo cada recorte se pasa de 181. Las discrepancias entre el MIDI publicado y el audio del bajo ya verificadas se mantienen aparte: no todo emparejamiento por octava representa un error del motor.

**Prioridad:** en las mezclas, recuperar ataques con altura respaldada por el audio antes de retocar duración de forma general. En grabaciones aisladas o con fuentes verificables, donde la geometría ya es buena, sigue teniendo sentido mejorar la estimación del fin audible. En FM controlado, las salidas de Dettato coincidieron con los 109 Note Off pero quedaron antes de los 109 finales acústicos: son referencias distintas. Ambas reevaluaciones se repitieron con resultados idénticos. No se modificó ni se publicó otra versión del transcriptor.

### Ataques breves en una segunda mezcla electrónica (2026-12-03, 14:44 CET)

- **PASS, contraste parcial.** En dos segmentos congelados de 30 s de una misma pieza de mshoxxDB se revisaron las nueve parejas de pista aislada y MIDI. La prueba para notas largas no obtuvo casos corroborables. Una regla separada, para eventos cortos, contrastó inicio de energía, espectro y periodicidad en dos ventanas de 50 ms antes de abrir las predicciones. Corroboró 5 de 147 etiquetas de aproximadamente 119 ms; las otras 142 no quedaron validadas por esta prueba, no se contaron como errores ni se cambiaron. Los cinco controles de inicio desplazado no se activaron.
- Con la mezcla original, sin alterar WAV ni MIDI canónicos, v2.77 coincidió con 2/5 ataques corroborados, Dettato y Basic Pitch con 5/5 cada uno y YourMT3+ con 2/5; la unión dio 5/5. Las cinco alturas también coincidían con las etiquetas originales. Solo es una verificación de positivos en una pista aislada, no una estimación de precisión, de duración ni un conjunto nuevo de aceptación. No confirma que todas las omisiones frente a las etiquetas se deban al motor.
- **FAIL, sustracción de fuentes.** En ninguno de los 60 bloques de un segundo la suma de las nueve pistas reprodujo la mezcla dentro de la tolerancia de cuantización. Ajustar ganancias en un segmento y aplicarlas al otro dejó residuos RMS del 110 % y 103 % del nivel de la mezcla. No se usó esa resta para etiquetar falsos positivos. Las comprobaciones se repitieron con resultados idénticos. Sin integración ni modificación de v2.77.

### Reataques cortos sobre colas: prueba con ausencia emparejada (2026-12-03, 15:14 CET)

**FAIL, no integrar el detector.** Se compararon dos formas de buscar un ataque nuevo: aumento espectral directo y cambio que sigue siendo visible tras estimar la cola previa. Se fijaron los ajustes en cinco pares con síntesis FM. La reserva fue de ocho pares con otra síntesis y otras secuencias: señal idéntica en cada par salvo cinco reataques del mismo tono a distintos niveles. Se verificaron referencias y WAV por hash. Solo se evaluó altura e inicio (±50 ms), sin inferir duración.

| Método | Mezcla con reataques: aciertos / falsos / omitidos | Reataques detectados de 40 | Control sin reataques: aciertos / falsos / omitidos | Falsas detecciones en los 40 huecos de control |
| --- | ---: | ---: | ---: | ---: |
| v2.77 | 74 / 56 / 86 | 1 | 76 / 43 / 44 | 0 |
| v2.77 + aumento directo | 131 / 310 / 29 | 12 | 116 / 219 / 4 | 0 |
| v2.77 + estimación de la cola | 132 / 241 / 28 | 14 | 116 / 154 / 4 | 0 |
| Basic Pitch TS, CPU, sin ajustar | 148 / 24 / 12 | 32 | 116 / 42 / 4 | 11 |

Basic Pitch detectó 21 reataques solo donde estaban presentes. En otros 11 pares también los detectó cuando solo seguía sonando la cola; en 8 no detectó el reataque en ninguna variante. La prueba sugiere que merece la pena validar sus propuestas, no aceptarlas automáticamente. El criterio de no regresión impide integrar cualquiera de las adiciones espectrales. La batería electrónica real, los resultados de nota completa y el maestro v2.77 permanecen intactos.

### Validación de propuestas de Basic Pitch con continuidad de fase (2026-12-03, 15:44 CET)

**FAIL, no integrar.** Se limitaron las nuevas propuestas a notas que Basic Pitch ya detectaba y v2.77 no emitía en el mismo instante. Se comparó aumento de amplitud con cambio de fase respecto de la cola prevista. Se fijaron los ajustes en los cinco pares FM anteriores y se validaron en ocho pares nuevos generados por FM1-GM, con 32 reataques y sus 32 controles de ausencia. Los WAV y las referencias se reprodujeron byte a byte; los resultados de ataque se repitieron idénticos. No hubo prueba con un equipo físico.

| Método | Presencia: aciertos / falsos / omitidos de inicio | Reataques de 32 | Ausencia: aciertos / falsos / omitidos de inicio | Falsos en los 32 puntos de control |
| --- | ---: | ---: | ---: | ---: |
| v2.77 | 54 / 125 / 74 | 6 | 47 / 124 / 49 | 0 |
| v2.77 + propuestas validadas por amplitud | 69 / 135 / 59 | 8 | 59 / 133 / 37 | 0 |
| v2.77 + propuestas validadas por fase | 65 / 131 / 63 | 10 | 53 / 131 / 43 | 1 |
| Basic Pitch TS, CPU, sin ajustar | 78 / 62 / 50 | 18 | 54 / 68 / 42 | 3 |

Basic Pitch detectó 15 reataques solo donde estaban presentes. Aunque redujo los falsos de inicio, perdió aciertos de inicio frente a v2.77 en cuatro segmentos. En nota completa contra el Note Off programado, pasó de 17 a 14 aciertos en presencia y de 14 a 11 en ausencia, también con menos falsos. No se convierte una mejora global de inicio en aprobación de nota completa. Los filtros añadieron falsos; el maestro y el banco de aceptación original siguen intactos.

### Diagnóstico antes y después del decodificador de Basic Pitch (2026-12-03, 16:14 CET)

**PASS, causa localizada; FAIL, no integrar cambios generales.** En 22 WAV ya congelados se capturaron las salidas por altura y tiempo de Basic Pitch TS. El decodificador instrumentado reprodujo todas las notas del motor sin cambios. En dos archivos, las matrices volvieron a salir idénticas. Los recuentos se repitieron exactamente.

- **Bajo real comprobado:** Basic Pitch emitió 32 de 37 ataques. En cuatro de los cinco restantes, la red sí produjo un pico a tiempo, pero el decodificador conservó otro pico posterior de la misma altura, entre 73 y 107 ms después de la referencia. El posterior consumió la actividad que sostenía al anterior. Es un fallo concreto de selección de inicio, no de detección de altura en esos cuatro casos. No se generaliza a todo mshoxxDB.
- **Reataques emulados:** de 32, se emitieron 18. Otros siete tenían picos por encima del umbral habitual que el decodificador no convirtió en notas: tres por duración y cuatro por actividad ya asignada. En sus 32 controles sin reataque también hubo cinco picos en puntos falsos, además de los tres eventos falsos ya emitidos. Aceptar automáticamente esos picos no es seguro.
- **Mezclas electrónicas completas:** frente al MIDI publicado, el mejor emparejamiento posible de los picos omitidos por encima del umbral añadiría solo 39 aciertos a los 151 emitidos, sobre 1.038 etiquetas. Es un límite retrospectivo, no una predicción. Bajar el mínimo general de 11 a 5 cuadros añadió 33 aciertos de inicio y 277 falsos en los seis segmentos. Desactivar los inicios inferidos desde la energía redujo 20 falsos, pero perdió un acierto. Ninguna de las dos variantes se integra. Se mantiene la reserva y el maestro v2.77 intacto.

### Corrección selectiva de un inicio desplazado (2026-12-03, 16:44 CET)

**PASS acotado, sin integración.** La variante corrige el inicio que Basic Pitch asignó a un pico tardío solo cuando el pico anterior es de la misma altura, la señal apoya ese inicio y no se distingue un segundo ataque. No añade notas ni cambia su altura o el final emitido.

- En el bajo real ya diagnosticado subió de **32 a 35 de 37** ataques corroborados. El resultado del banco electrónico completo contra el MIDI publicado no cambió, ni en ataques ni en notas completas.
- En ocho mezclas nuevas con cambios de timbre, reataques genuinos, entradas tardías y eco, los ataques pasaron de **75/26/13 a 77/24/11** (aciertos/falsos/omitidos) y las notas completas de **10/91/78 a 11/90/77**. Ningún archivo perdió aciertos. La variante rechazó las tres propuestas de mover un reataque genuino; preferir siempre el pico anterior perdió tres identidades ya acertadas y empeoró la nota completa en un archivo.
- Los ocho WAV volvieron a renderizarse idénticos y la reevaluación coincidió. El ensayo aprueba esta corrección puntual frente a Basic Pitch, no un motor completo ni su integración con v2.77. Faltan más casos reales independientes para saber cuándo es fiable. El maestro sigue intacto.

### Transferencia de la corrección a mezclas de muestras grabadas (2026-12-03, 17:14 CET)

**PASS acotado frente a Basic Pitch sin corrección.** Sin cambiar la regla, se verificaron nueve WAV y sus referencias congeladas de piano y contrabajo en dos bancos ya existentes. Son grabaciones ensambladas, no canciones comerciales ni grabaciones del FM-1 físico. Los cinco inicios corregidos correspondían a notas de contrabajo: tres en un fragmento de bajo solo y dos en mezclas. No se asignaron instrumentos de manera automática.

| Banco | Ataques: antes → después (aciertos/falsos/omitidos) | Nota completa contra el corte programado | Nota completa contra el final audible |
| --- | --- | --- | --- |
| Transferencia, 120 notas | 98/71/22 → 101/68/19 | 50/119/70 → 50/119/70 | 67/102/53 → 70/99/50 |
| Contraste, 108 notas | 91/17/17 → 93/15/15 | 68/40/40 → 69/39/39 | 75/33/33 → 77/31/31 |

Ningún WAV perdió un acierto previamente identificado ni empeoró en las tres métricas. Se reprodujeron las salidas de los tres fragmentos que cambiaron. Es una corrección de inicio dentro de un motor externo experimental; no corrige por sí sola el final ni justifica sustituir v2.77.

**FAIL, consenso para notas cortas.** Para evitar bajar globalmente la duración mínima, se probó aceptar una nota corta solo cuando un pico descartado de Basic Pitch coincidía con una nota corta de Dettato. No añadió notas en los dos bancos de grabaciones. En el banco electrónico emitió 22 eventos adicionales frente al mismo MIDI: un acierto más y 21 falsos más. La regla se descarta. Maestro y datos de aceptación intactos.

### Estabilidad ante un cambio de encuadre del mismo WAV (2026-12-03, 17:44 CET)

**PASS, diagnóstico reproducido; FAIL, no integrar el consenso.** En los mismos 22 WAV se añadió silencio inicial de 64, 128 o 11.025 muestras a 22,05 kHz. El resto de cada señal quedó idéntico. Al comparar solo se restó el retraso exacto, sin ajustar tiempos a las referencias. Dos señales completas y el cálculo de las métricas se repitieron con el mismo resultado.

- En los seis fragmentos de electrónica, de 701 notas emitidas por Basic Pitch sin añadir silencio, **516** conservaron altura e inicio (±50 ms) en las tres variantes. **419** conservaron además el final (±80 ms). De los 151 aciertos frente al MIDI publicado, 134 fueron estables; también fueron estables 382 de los 550 eventos sin correspondencia. La estabilidad no sirve por sí sola para decidir qué nota es real.
- Con el desplazamiento de medio segundo, se mantuvo el inicio de 102/138 eventos cerca de los límites nominales de ventana y de 478/563 lejos de ellos. La diferencia orienta el diagnóstico; no demuestra por sí sola que cruzar un límite cause el error.
- Aceptar solo propuestas adicionales presentes en las tres variantes añadió 12 eventos al banco electrónico: **un acierto y once falsos más** frente al MIDI publicado. No mejoró la nota completa. Tampoco añadió reataques correctos en FM1-GM y produjo un falso más en los controles de ausencia. No se elige un desplazamiento según el resultado del banco ni se modifica v2.77.

### Reconstrucción de timbre entre alturas y duraciones (2026-12-03, 18:14 CET)

**PASS, mejora descriptiva reproducible; sin integración.** A partir de cuatro notas aisladas por timbre (dos alturas y dos duraciones), el prototipo estimó cómo cambian 16 armónicos durante el ataque, la nota sostenida y la cola. Recreó 189 notas reservadas con otras alturas y duraciones: 135 de 15 timbres de YM2413 emulado y 54 de seis timbres sintéticos. Se proporcionaron la altura y los tiempos de tecla; el experimento no los deduce del audio. Se rehicieron los WAV y las métricas con resultados idénticos.

| Referencia | Error espectral mediano, un perfil → varios perfiles | Error de envolvente mediano |
| --- | ---: | ---: |
| YM2413 emulado, 135 notas | 0,0456 → 0,0228 | 0,1061 → 0,0589 |
| Sintética, 54 notas | 0,0157 → 0,0053 | 0,1038 → 0,0591 |

Menor es mejor. En YM2413 se identificaron 18 casos fuera del criterio de confianza fijado con las muestras iniciales. Entre los 117 restantes hubo cuatro retrocesos espectrales y dos de envolvente que superaron sus márgenes. En las 24 notas sintéticas donde el final de la cola se pudo medir con todos los métodos, su error mediano bajó de 55 a 35 ms. Usar la afinación nominal A4=440 en la recreación apenas cambió la mediana espectral de YM2413 (0,0228 → 0,0230).

El resultado representa una aproximación reproducible del sonido, no los operadores, sus envolventes originales ni un preset exacto del FM-1. No modifica el transcriptor ni requiere tocar el equipo físico.

### Perfiles de timbre ligeros y límites al copiar efectos (2026-12-03, 18:44 CET)

**PASS, formato experimental offline.** En los mismos 21 timbres, conservar la curva cada 10 ms y comprimir la amplitud llevó el perfil de 46.597 bytes sin comprimir a una mediana de 3.104 bytes (rango 1.629–6.109). Comprimir los datos de precisión completa, sin cuantizar, dio una mediana de 18.368 bytes. En las 189 notas reservadas no hubo deterioros que superaran los márgenes de espectro (+0,01) o envolvente (+0,02); los máximos fueron +0,00057 y +0,00396. Un segundo decodificador JavaScript comprobó los 21 perfiles. Es un ahorro de almacenamiento, no una medición de memoria o latencia en Android.

Reducir también los instantes de la curva a solo 14 puntos dio perfiles de 1.463 bytes, pero degradó la envolvente en 26 de 135 notas de YM2413 y en 23 de 54 sintéticas con la selección adaptativa. Se descarta esa simplificación.

**Límite al reconstruir desde audio con efectos.** Si las muestras de entrada llevaban eco y ecualización desconocidos, recrear un sonido seco elevó en YM2413 el error mediano de envolvente de 0,0589 a 0,0993 y el del final de la cola de 0 a 50 ms como mediana. Con el filtro y el eco de prueba suministrados de antemano, la corrección volvió a los valores del original dentro de los márgenes. Eso no es quitar eco a ciegas ni recuperar la configuración de un preset. Sin cambios en v2.77.

### Reproducción local de perfiles de timbre en navegador (2026-12-03, 19:14 CET)

**PASS, prueba de software separada del maestro.** Un HTML autocontenido abre un perfil local FMP2, recrea la nota elegida y permite escuchar y exportar un WAV. En Chromium 143 sin conexión, los 21 perfiles a tres alturas y duraciones (63 combinaciones) generaron las mismas muestras PCM16 que el renderizador Python de referencia. Se hicieron cuatro comprobaciones adicionales en otros tamaños de pantalla y se repitió la prueba completa con salidas idénticas. Tres WAV necesitaron reducir el volumen uniformemente para evitar saturación, sin recortar picos.

La prueba cubrió carga, reproducción y descarga en vistas emuladas de escritorio, tableta y móvil, sin solicitudes de red. También comprobó el rechazo de perfiles malformados y de valores fuera de rango. Crear un WAV de dos segundos tardó unos 9 ms de mediana en el equipo de prueba, sin contar carga, reproducción ni descarga. No es una medición en Android físico. No se publica el prototipo ni se modifica v2.77.

### Estabilidad de la transcripción y del CSV (2026-12-03, 19:44 CET)

**PASS en copia privada; no se modifica ni se sustituye el maestro.** Una mezcla grabada de bajo y piano hacía fallar la búsqueda de acordes porque intentaba medir la posición estéreo de un conjunto vacío. En el tramo que disparaba el error dominaba una frecuencia de 64,45 Hz, por debajo de la banda de esa etapa. El pico más fuerte dentro de la banda tenía solo un 0,94 % de la potencia del máximo, por debajo del umbral ya existente del 5 %. Una autocorrelación independiente confirmó 64,52 Hz. La corrección omite solo ese intento de recuperación cuando no hay picos suficientes; no cambia el umbral ni añade candidatos.

- Se ejecutó el motor completo, original y corregido, en los 81 casos históricos y los ocho reservados, regenerando las entradas y verificando sus hashes. Las 89 filas coincidieron exactamente entre ambas ejecuciones y con el registro del maestro; incluyen seis controles de silencio con PCM idéntico. Son inferencias completas en esta revisión, no solo una repetición de resultados archivados.
- También se ejecutaron 22 entradas electrónicas, de grabaciones recompuestas y de emulación, más 24 variantes de nivel derivadas de ocho de ellas. Total: **135 ejecuciones por versión, 130 entradas PCM distintas; 134 salidas idénticas y un fallo recuperado**. En seis pruebas aparte de WAV a CSV, cinco archivos fueron idénticos byte a byte; el que fallaba produjo 43 eventos. En este último, 17/30 coinciden en altura e inicio y 12/30 también en fin. La estabilidad no equivale a una mejora de precisión ni a una candidata de lanzamiento.
- Se comprobó por separado una exportación de prueba que solo publica CSV completos: una entrada inválida o un fallo de cálculo no deja una cabecera engañosa. No sobrescribió un archivo existente y, con dos escrituras simultáneas, solo una obtuvo el nombre de salida. Los CSV correctos conservaron sus bytes. Probado en Linux con un sistema de archivos que admite enlaces duros; en otros se rechaza la operación sin publicar un CSV incompleto. Sin prueba en Android físico.

### Ataques cortos de bajo en otro tema electrónico (2026-12-03, 20:14 CET)

**Tres ataques corroborados; sin cambios en el banco ni en el motor.** En los dos fragmentos canónicos de Uridium de mshoxxDB hay pistas aisladas disponibles para bajo y piano, no para el resto. Aplicar sin cambios el criterio usado en Ecco no confirmó ninguna de las 467 marcas MIDI de este subconjunto. De las 35 notas de bajo cortas y lo bastante separadas para probarlo, todas tuvieron un ataque a tiempo. En una lectura diagnóstica, 16 mostraron acuerdo entre periodo de la onda y espectro por debajo del rango de alturas que comprobaba el criterio anterior.

Se congeló una comprobación específica de graves. Confirmó 18 notas sintéticas y no confundió ninguno de sus 18 controles de nota sostenida con un ataque nuevo. En los fragmentos canónicos confirmó tres notas cortas del bajo aislado **dos octavas por debajo de lo que indica su MIDI**. En la mezcla, la energía en la frecuencia fundamental correspondiente aumentó entre 17 y 26 dB en esos ataques. Dettato detectó las tres con la altura acústica correcta; v2.77, Basic Pitch y YourMT3+ no las detectaron con esa altura. Son comprobaciones de tres positivos, no una medida de precisión sobre la canción.

En otros dos fragmentos del mismo tema, sin usar salidas de motores, el criterio conservador no confirmó notas: un fragmento aportó 21 candidatas separadas y el otro ninguna que cumpliera el requisito. No se generaliza la corrección de octava ni se sustituye el MIDI publicado. Los registros de comprobación se reprodujeron exactamente. v2.77 permanece intacta.

### Reataques densos: distinguir una nota nueva de la cola y de otra octava (2026-12-03, 20:44 CET)

**FAIL como comprobación general; no se integra.** Se probó si una nueva entrada de armónicos explica el audio mejor que la continuación de una nota en la misma altura. El método recibe la altura y el tiempo a comprobar: no genera notas por sí solo. Los umbrales se fijaron con 12 frases sintéticas y sus controles de ausencia, octava y semitono, antes de transferirlos a las ocho mezclas emuladas FM1-GM ya congeladas.

| Comprobación | Detectó 32 ataques reales | Falsos en 32 colas sin ataque | Confundió 32 controles de otra octava |
| --- | ---: | ---: | ---: |
| Variación de magnitud | 18 | 6 | 21 |
| Continuación de fase anterior | 0 | 0 | 0 |
| Ajuste armónico de la altura propuesta | 0 | 0 | 0 |
| Ajuste que contrasta alturas competidoras | 0 | 1 | 0 |

El ajuste armónico por sí solo ya se abstuvo en todos los positivos de desarrollo; no se cuenta como mejora. Incluso sin umbral, la continuación de fase dio más evidencia al ataque que a su cola emparejada en 25/32 casos, y el ajuste que contrasta alturas en solo 6/32. Restar digitalmente la mezcla gemela sin el ataque aisló la aportación conocida: la magnitud reconoció 32/32, frente a 18/32 en mezcla. Esa resta no está disponible en una canción real y no corrige los falsos de octava. No se reajustaron umbrales tras ver el resultado. Repetición exacta del registro; sin cambios en v2.77.

### WAV largos con separaciones verificadas (2026-12-03, 21:14 CET)

**PASS limitado a lotes con pausas digitales; no amplía v2.77 a canciones continuas.** Una herramienta de prueba deja intacto el análisis normal hasta 60 s. En archivos más largos solo separa por el centro de pausas de al menos dos segundos de muestras cero en ambos canales, después de convertir la frecuencia, y exige que cada tramo quede dentro de 60 s. Una pausa muy baja pero no nula no cuenta. Si no puede procesar el archivo entero, lo rechaza sin dejar un CSV parcial.

En ocho clips distintos el CSV conservó exactamente los bytes del comando original. Un WAV ensamblado de 68,76 s, con esos ocho clips y dos repeticiones, produjo 272 eventos idénticos al análisis separado de los diez tramos, respetando la posición exacta de cada bloque. La segunda ejecución produjo el mismo CSV. Tardó 68–69 s y el proceso alcanzó unos 409 MiB de memoria en el equipo de prueba. Un WAV continuo de 64 s fue rechazado sin archivo de salida. En muestras de prueba a 44,1 y 48 kHz, una pausa de exactamente 2 s se quedó ligeramente por debajo tras la conversión y se rechazó; una de 2,05 s se aceptó para planificar la separación. No se probó en Android ni se modificó el maestro.

### Comprobación de la PR de consenso con salidas reales archivadas (2026-12-03, 21:14 CET)

La [PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/119) sigue abierta en borrador. Pasaron sus cuatro pruebas locales; no se localizaron ejecuciones de GitHub Actions para la revisión probada. Además se reprodujeron el fallo al reimportar su propio JSON, el doble voto por nombre de una misma familia de modelo y las diferencias de tolerancia y de criterio para los finales. No se escribió ni se fusionó la rama.

En los seis WAV fijos de mshoxxDB, se ejecutó el consenso sobre predicciones archivadas de esos WAV, sin volver a ejecutar motores. Basic Pitch Python y TypeScript por sí solos reprodujeron exactamente las cifras de Python (151 ataques correctos, 550 sin correspondencia y 887 omitidos frente al MIDI). Al votar con los tres nombres, 461 de 735 eventos aceptados antes de excluir los bordes solo tenían los dos votos de Basic Pitch. Contar una sola implementación de esa familia y Dettato produjo 139/128/899 en ataques y 40/227/998 en notas completas. Frente al maestro, subió el F1 de ataques de 16,60 % a 21,30 %, pero bajó el de nota completa de 8,30 % a 6,13 % y se perdieron 19 ataques correctos. Las cifras se refieren al MIDI publicado, con las limitaciones ya documentadas. **FAIL de integración:** no hay mejora sin regresión y el prototipo no ejecuta todavía los motores por sí mismo.

## Consolidación científica · reserva por composición (3 de diciembre de 2026)

El [traspaso técnico a Codex](DOT-TO-CODEX-HANDOFF.md) separa las mejoras que se pueden implementar, las que solo sirven como pruebas acotadas y las descartadas. Mantiene la recuperación de estabilidad STAB-277-EMPTY-MASK como primera transferencia. No se modificó ni se fusionó la PR #119.

### Mezcla no usada para ajustar: The Soulmate (Inst)

En [mshoxxDB v1.2](https://zenodo.org/records/19599752) se congelaron antes de ejecutar los motores dos ventanas de 30 s de una composición EDM/Pop distinta de las tres del diagnóstico anterior. Se usaron los mismos WAV y MIDI originales, con 251 notas melódicas evaluables al excluir los bordes. El autor coincide con el de algunas piezas ya vistas; la pertenencia al entrenamiento de los motores es desconocida. La reproducción del recuento fue exacta. Este ensayo no representa canciones comerciales ni una prueba ciega por artista.

| Motor | Inicio: TP/FP/FN · F1 | Completa: TP/FP/FN · F1 | Tiempo CPU por 30 s · mayor pico RSS |
| --- | ---: | ---: | ---: |
| v2.77 | 60/366/191 · 17,73 % | 26/400/225 · 7,68 % | 24–25 s · 385 MiB |
| Dettato 2.0.1 | 164/102/87 · 63,44 % | 147/119/104 · 56,87 % | 139–143 s · 1.949 MiB |
| Basic Pitch Python | 83/181/168 · 32,23 % | 42/222/209 · 16,31 % | 0,45–0,73 s · 308 MiB |

**PASS de ejecución; no se promueve Dettato.** En esta composición mejoró los conteos de inicio y final MIDI, pero sigue fallando en el rol del bajo y el tiempo/coste impiden tratarlo como un sustituto general. El banco contrastado no aporta por sí solo evidencia de ausencia de regresiones ni de precisión en audio comercial.

### Altura física y etiqueta MIDI, en carriles separados

La prueba previa para ataques aislados no confirmó ninguno en estas dos ventanas. El diagnóstico de flujo espectral de los stems no mostró un gran desplazamiento temporal común (picos a 0–10 ms en las seis combinaciones de pista/ventana con muestra suficiente). Un criterio complementario de **altura sostenida**, no de ataque, confrontó el periodo de la onda con armónicos espectrales de órdenes coprimos. Así puede identificar una fundamental aunque el segundo o tercer armónico domine, y permite abstenerse ante ambigüedad. Pasaron cuatro controles con fundamental ausente del espectro, cuatro de octava real y uno de ruido sin detección.

En la pista de bajo, el criterio apoyó **50 de 65** notas aislables de los dos fragmentos y **28 de 31** en una tercera ventana de la misma composición, no puntuada por motores. Las 78 alturas medidas quedaron dos octavas por debajo de sus etiquetas, con evidencias en dos observaciones por evento. En los 50 casos de la mezcla canónica, cerca del inicio **nominal del MIDI** (no un inicio audible certificado), Dettato produjo la altura acústica en 34, Basic Pitch en 19 y v2.77 en 0. Las 34 coincidencias acústicas se repartieron entre GM 0 (15) y GM 80 (19), sin etiquetar el rol de bajo. No se reescribió el banco ni se aprobó una corrección de octava general.

Como reserva exploratoria se congeló otra composición de distinto compositor original, Maldito (8-Bit), del mismo productor del dataset. Se corroboraron once ataques de una pista por separado; la comparación con el maestro quedó **SKIPPED en ese corte** hasta fijar un tratamiento del tempo variable. Se completó en el apartado «Reserva de tempo variable» de este documento. Ninguna de sus etiquetas se usó para ajustar estos motores.

### Separar detección y rol de bajo al añadir percusión (3 de diciembre de 2026, 21:44 CET)

**Prueba causal en dos ventanas fijas de 6 s, no una nueva mezcla comercial.** Los siete stems publicados no reconstruyeron la mezcla original: su suma dejó un residuo RMS relativo del 30–36 %, y ajustar ganancias en la primera ventana todavía dejó cerca del 29 % en la segunda. Por eso se contrastaron el bajo declarado, la pista de percusión publicada y su suma digital exacta a una ganancia común, sin hacer pasar esa suma por la mezcla original. La pista de percusión contiene más que un bombo, de modo que esta prueba no aísla el efecto del bombo solo.

| Motor, mismas entradas por condición | Alturas corroboradas cerca del inicio nominal, bajo solo (de 14) | En la suma (de 14) | Eventos melódicos en percusión sola |
| --- | ---: | ---: | ---: |
| v2.77 con corrección de estabilidad, en copia | 0 | 0 | 36 |
| Dettato | 2 | 5 | 0 |
| Basic Pitch Python | 5 | 7 | 0 |

Son positivos de altura corroborada contra el tiempo del MIDI, no inicios acústicos certificados ni F1 de todas las notas. En Dettato, cinco aciertos aparecieron al añadir percusión en la primera ventana y se perdieron dos en la segunda: **no se conservó ninguno de sus dos aciertos aislados**. Las siete coincidencias entre ambas condiciones recibieron código de sintetizador lead, no de bajo. Basic Pitch no etiqueta instrumento; conservó sus cinco aciertos y añadió dos. No se convierte la diferencia de conteos en una mejora general ni se consideran todos los eventos melódicos de una pista de percusión como falsos positivos sin una referencia gestual completa.

**STAB-277-EMPTY-MASK: repetición del fallo en un segundo tipo de entrada.** La percusión de la segunda ventana produjo la misma excepción de conjunto vacío en v2.77. La copia corregida conservó exactamente las cinco salidas que ya funcionaban y produjo un CSV de 15 eventos en el caso que fallaba. Esto amplía la evidencia de estabilidad; no valida los 15 eventos como notas reales. El maestro quedó intacto. Los recuentos se repitieron exactamente sin volver a ejecutar los modelos.

### PR #119: controles nuevos verificados sin tocar la rama

El [CI de la PR #119](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47197694023) pasó en el head `3a63b59`. Se repitió localmente el consenso de ese head sobre las salidas ya archivadas de seis fragmentos anteriores y dos de la nueva composición. Sin confianza calibrada y evidencia temporal comparables, **no aceptó propuestas** y conservó todos los eventos originales como entradas. Entre Basic Pitch Python y Dettato, 274 grupos en los seis fragmentos anteriores y 129 en los dos nuevos se abstuvieron por esa falta de respaldo temporal calibrado, entre otros motivos. Python y TypeScript de Basic Pitch ya no obtuvieron dos votos. Esto verifica la abstención con datos sin calibrar, no la precisión de un motor híbrido ni el comportamiento de sus adaptadores en inferencia real. No se inventaron puntuaciones ni se intercambiaron los finales detectados por Note Off.


### Reserva de tempo variable: Maldito (8-Bit)

**PASS de ejecución y puntuación reproducible; sin elegibilidad de integración.** Se usaron dos ventanas ya congeladas, 15–45 s y 60–90 s, de una composición 8-bit/punk no utilizada para ajustar los motores. Comparte productor con otras piezas del banco; no se conoce su pertenencia al conjunto de entrenamiento de cada motor. Las tres pistas MIDI originales comparten 30 marcas de cambio de tempo. Antes de inferir se fijó para v2.77 el escalar predominante en cada ventana, 168 y 167 BPM, respectivamente. Ese dato auxiliar no equivale a una rejilla variable ni altera los tiempos de la referencia. Dettato y Basic Pitch no recibieron un BPM; todos recibieron el mismo audio canónico de cada ventana.

| Motor | Altura e inicio: TP/FP/FN | P/S/F1 (%) | Nota completa: TP/FP/FN | P/S/F1 (%) | Intervalo por WAV de 30 s; pico RSS |
| --- | ---: | ---: | ---: | ---: | --- |
| v2.77 | 174/677/1.026 | 20,45/14,50/16,97 | 133/718/1.067 | 15,63/11,08/12,97 | 30,09–31,61 s; 362 MiB |
| Dettato | 494/903/706 | 35,36/41,17/38,04 | 437/960/763 | 31,28/36,42/33,65 | 134,60–139,58 s; 1.924 MiB |
| Basic Pitch Python | 273/690/927 | 28,35/22,75/25,24 | 185/778/1.015 | 19,21/15,42/17,11 | 0,44–0,64 s; 370 MiB |

P: precisión; S: sensibilidad. Los 1.200 eventos se evalúan contra el MIDI publicado, no contra una transcripción acústica total. En un carril separado, sobre 11 ataques y alturas que se corroboraron en **una** pista melódica aislada antes de inferir, Dettato detectó 11 cerca del ataque audible y los otros motores 10 cada uno (±50 ms). Al usar los inicios nominales de esos mismos eventos el recuento no cambió. Este conjunto positivo pequeño no estima falsos positivos, duración, rol instrumental ni rendimiento sobre los bajos.

Como diagnóstico, se emparejó por altura e inicio sin usar el final para decidir la pareja. Frente a Note Off, en Dettato hubo 32 finales demasiado tempranos y 26 demasiado tardíos; en Basic Pitch, 23 y 68; en v2.77, 19 y 24. «Demasiado» significa superar la tolerancia de 50 ms o 20 % de la duración, lo que sea mayor. Las parejas pueden diferir de las usadas para F1 completo. No se midió el final audible ni se justifica un desplazamiento global de finales. Las métricas se recalcularon dos veces con idéntico resultado; no se declara una segunda inferencia. Huella del agregado: `9a5fabe98e719c207590bff183cd19d82097855bb273e351cbeb076321f68252`. No se cambió el maestro, no se promovió un motor y no se intervino en #119.

### FMP2: nivel por velocidad, separado del timbre

En FM1-GM simulado, una curva de ganancia calibrada redujo el error absoluto mediano de 1,777 dB (ganancia lineal) a **0,025 dB** en 180 notas de reserva; máximo de 0,126 dB y sin regresiones mayores de 0,20 dB. La prueba rechazó cuatro controles FM donde la velocidad cambia los armónicos. Este **PASS de calibración aislada** no resuelve la velocidad original de un audio, el timbre dependiente de velocidad ni la exactitud física del FM-1. Véase [FMP2-VELOCITY-GAIN en el traspaso](DOT-TO-CODEX-HANDOFF.md#9-fmp2-velocity-gain--pass-en-calibración-aislada-integración-skipped). No se cambió el perfil compactado ni el reproductor.


### Fundamental de bajo: una octava distinta no implica una transposición segura

Se congelaron dos composiciones no usadas para ajustar el observador: **A Haunted Dream** y **Good Times**, del mismo productor de [mshoxxDB v1.2](https://doi.org/10.5281/zenodo.19599752). En dos ventanas fijas por pieza se probó, sin cambiar parámetros, el método de parciales coprimos y periodo temporal sobre dos pistas de bajo aisladas por composición. Los intervalos se tomaron del MIDI publicado, pero su altura no fue una entrada al observador.

| Composición | Eventos aislados aptos por duración | Alturas corroboradas | Diferencia frente al MIDI |
| --- | ---: | ---: | --- |
| A Haunted Dream | 5 | 4 | 4 a −12 semitonos |
| Good Times | 135 | 106 | 105 a −12; 1 a −9 semitonos |
| Total | 140 | 110 | 109 a −12; 1 a −9 |

Son estimaciones de altura dentro del intervalo, no ataques ni finales certificados. En 51 casos el parcial dominante no fue la fundamental en al menos una de las dos vistas; en 50 ocurrió en ambas. En el caso de −9 semitonos, un tercer análisis descriptivo de cruces ascendentes dio 92,04 Hz en 16 ciclos, frente a 103,37 Hz en el intervalo precedente. No se confirma la causa de la diferencia ni se modifica el MIDI. Este resultado no es intercambiable con los −24 semitonos observados en The Soulmate. No hay suficientes controles reales negativos (uno en estos tramos) para dar una precisión poblacional de las confirmaciones.

**FAIL de transferencia a mezcla.** Con las 110 alturas ya fijadas y usando los mismos intervalos nominales como ayuda, se aplicó el observador sin cambios a las mezclas originales. En A Haunted Dream se abstuvo 4 veces; en Good Times coincidió 23 veces, se abstuvo 79 y dio 4 resultados incompatibles con la altura de la pista objetivo. En los cuatro, el resultado de mezcla fue una octava inferior a la del bajo objetivo; el otro bajo mostraba parciales cerca de 46, 93 y 139 Hz en el intervalo solapado, compatibles con una fuente simultánea. El análisis estricto de ese otro bajo no llegó a certificar su altura en esos intervalos: las cuatro discrepancias son fallos de atribución, no cuatro notas falsas demostradas. Con estos datos no se debe usar esta comprobación para añadir, eliminar o transponer notas de una mezcla, ni para identificar el instrumento. Evaluaciones aislada y de mezcla repetidas con resultados idénticos. No hubo inferencia de transcriptores, ensayos de hardware ni cambios en el maestro o #119.


### Good Times: tres motores sobre la mezcla con dos capas de bajo

**PASS de ejecución y verificación de métricas; integración SKIPPED.** Se utilizaron las ventanas 15–45 s y 60–90 s ya fijadas de [mshoxxDB v1.2](https://doi.org/10.5281/zenodo.19599752), con el conjunto completo de nueve MIDI publicados y las mismas dos señales PCM16 para los tres motores. La composición ya se había usado para observar referencias acústicas, no para ajustar los motores; no se conoce el solapamiento con entrenamiento externo. Se mantuvo el tiempo original y solo v2.77 recibió el tempo de metadatos de 122 BPM.

| Motor | Altura e inicio: TP/FP/FN | P/S/F1 (%) | Nota completa: TP/FP/FN | P/S/F1 (%) | Por WAV de 30 s; pico RSS |
| --- | ---: | ---: | ---: | ---: | --- |
| v2.77 | 115/564/390 | 16,94/22,77/19,43 | 51/628/454 | 7,51/10,10/8,61 | 23,96–27,57 s; 418 MiB |
| Dettato | 203/393/302 | 34,06/40,20/36,88 | 117/479/388 | 19,63/23,17/21,25 | 135,89–141,16 s; 1.926 MiB |
| Basic Pitch Python | 140/394/365 | 26,22/27,72/26,95 | 43/491/462 | 8,05/8,51/8,28 | 0,49–0,62 s; 370 MiB |

P: precisión; S: sensibilidad. Comparación sobre 505 notas MIDI evaluables con los márgenes de borde habituales. Los 12 recuentos por motor, ventana y métrica coincidieron con mir_eval. Los agregados se reprodujeron byte por byte a partir de las salidas; no es una segunda inferencia. Huella del resultado: `b6b10a77e73719c90aa525eecf673ed6f87bcb47ddb712ec4a4b3a0abc4c8856`.

**Resultado favorable pero acotado:** cerca del inicio MIDI nominal (±50 ms), Dettato recuperó las 106 alturas acústicas positivas que ya se habían corroborado en las dos pistas aisladas; Basic Pitch 68 y v2.77 27. Las 106 coincidencias de Dettato recibieron programa GM 33 (índice desde cero, familia de bajo), frente al diagnóstico de lead en The Soulmate. Esto demuestra que su comportamiento de familia cambia con el material. No prueba identificación de instrumento o preset, precisión del conjunto, timing de ataque acústico ni F1 de nota completa. Sobre las alturas nominales de esos mismos testigos los conteos fueron 33, 51 y 39, respectivamente; no se reetiquetó ninguna referencia.

En los cuatro casos exploratorios de solapamiento en octava, Dettato emitió las dos alturas candidatas; Basic Pitch ambas en dos casos y solo la superior en otros dos; v2.77 ninguna cerca del inicio nominal. **La pareja acústica no quedó certificada:** la pista inferior mostró periodos que bajan hacia 46 Hz, y el requisito de estabilidad dentro del intervalo original no pasó en ninguno de los cuatro casos. No son cuatro aciertos de octava demostrados, ni se puede inferir cuántas fuentes identificó el motor. No fusionar, descartar o imponer octavas a partir de estos ejemplos.

### Preparación de controles de bombo con referencia temporal

- **[WaivOps EDM-TECH](https://doi.org/10.5281/zenodo.17584890), CC BY 4.0:** se verificaron los 11.270 JSON oficiales; contienen clases presentes, tempo y compás, no instantes de golpe ni Note Off. 48 tienen solo la clase kick y 8 solo la clase sub kick rumble. Sin audio examinado ni tiempos, queda **SKIPPED** para medir ataques.
- **[Groove MIDI Dataset](https://magenta.withgoogle.com/datasets/groove), CC BY 4.0:** se verificaron el MIDI oficial y tres miembros WAV canónicos por extracción selectiva. De cinco golpes de bombo preseleccionados (tres intérpretes de batería electrónica, sin otro ataque MIDI en ±250 ms), tres superaron la comprobación de energía acústica en dos bandas cerca del golpe; dos requirieron abstención. Los tres pueden usarse como controles positivos de percusión para una futura adición causal a bajo grabado. Pueden contener colas de otros golpes. No representan mezclas comerciales ni sustituyen un banco de bajo y bombo con pistas separadas. Aún no se ejecutó ningún transcriptor sobre esos controles.


### Interferencia causal de un bombo grabado sobre el bajo

Tres pistas de bajo de [mshoxxDB](https://doi.org/10.5281/zenodo.19599752) y tres controles de golpe de [Groove MIDI Dataset](https://magenta.withgoogle.com/datasets/groove) se combinaron en tres celdas, fijadas antes de consultar la salida de los motores. Se compararon cuatro WAV mono de 7,2 s: bajo solo, percusión sola, suma digital alineada por MIDI y suma con el golpe 120 ms después. La percusión se escaló a +6 dB RMS comparando los primeros 150 ms de cada evento respecto al bajo; ganancia común final, sin recorte. Son mezclas controladas de fuentes grabadas, no canciones comerciales ni una prueba del balance habitual.

| Motor | Bajo solo | Percusión sola | Suma alineada | Golpe 120 ms después | Salidas tonales en percusión sola |
| --- | ---: | ---: | ---: | ---: | ---: |
| v2.77 original | 0/3 | 0/3 | 0/3 | Excepción | 7 |
| Dettato | 3/3 | 0/3 | 2/3 | 1/3 | 2 |
| Basic Pitch Python | 2/3 | 0/3 | 2/3 | 2/3 | 2 |

La tabla mide coincidencias de altura de bajo corroborada cerca del inicio **nominal** (±50 ms). No mide F1, final audible ni precisión poblacional de rol. En la suma alineada, Basic Pitch y Dettato conservaron los mismos dos testigos. En la suma retrasada, los dos de Basic Pitch fueron distintos del único de Dettato: los resultados se complementan en estos tres positivos, **pero no hay una regla validada para aceptar esa unión**. Dettato etiquetó como sintetizador lead todas las coincidencias de bajo en las tres condiciones; en percusión sola marcó los tres golpes cercanos como clase 36, y dos de tres en cada suma. Los fragmentos de percusión pueden contener colas de otros golpes; no deben considerarse una anotación negativa exhaustiva de todas las salidas.

El observador acústico, sin usar transcripción y con intervalos conocidos, corroboró 3/3 en bajo solo, 2/3 en la suma alineada y 1/3 con retraso, con abstenciones y sin alterar alturas. En Linux x86, Dettato tardó 46,22–48,31 s por 7,2 s, con pico de 1.608 MiB; Basic Pitch 0,10–0,27 s y 267 MiB; v2.77 4,74–5,86 s y 408 MiB, incluida la entrada fallida. Recuento reproducido exactamente a partir de las salidas. Huella: `f33476c3a0e49b6b517ae28b28e38b869a605f5333f7ca755b9e0fd71a4ded91`.

**STAB-277-EMPTY-MASK: tercera configuración reproducida.** La suma con golpe retrasado provocó la misma excepción de conjunto vacío en `harmonic275.resolve`. En las copias de QA, la corrección conservó las tres salidas que ya funcionaban y produjo 39 eventos en la cuarta; en WAV→CSV, el original devolvió error con solo la cabecera y la copia validada devolvió 39 filas. Ninguna de esas 39 filas coincidió con los tres testigos de altura cerca del inicio: la corrección es de estabilidad, no de transcripción. Se conserva aparte de las 135 inferencias históricas y no se modifica el maestro.

### PR #119: pérdidas y duplicados reproducidos en límites de bloques fraccionarios

En el head `6a153f6`, [el CI ligero pasó 29 pruebas](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47220296491/job/144660452910). El informe de Codex verifica la ejecución de ambos motores y declara pendiente la paridad musical de la ruta por bloques. En una revisión independiente del archivo de ese mismo head, un oráculo determinista colocó eventos exactamente en los límites de los núcleos y a una muestra de distancia. Entre 20 configuraciones, hubo 19 omisiones y 15 duplicados, todos exactamente en el límite y con duraciones fraccionarias. Las cuatro tasas de muestreo con los parámetros por defecto 20/2 s pasaron este control específico; eso no demuestra paridad con música. No se modificó, comentó ni fusionó la PR.


### FMP2: modelar armónicos que cambian con la velocidad

La prueba previa de FM1-GM modelaba una ganancia dependiente de velocidad, no cambios de timbre. Para ensayar ese otro efecto se ejecutó sin interfaz el núcleo de [Google Music Synthesizer for Android](https://github.com/google/music-synthesizer-for-android/tree/f67d41d313b7dc85f6fb99e79e515cc9d208cfff), revisión `f67d41d`, Apache 2.0. Se prepararon cuatro voces FM propias con moduladores sensibles a velocidad y dos controles de ganancia. No se usaron bancos de fábrica, código de firmware ni presets del usuario.

A partir de cinco velocidades de calibración en dos alturas se interpoló el cambio por armónico en dos tramos de la nota (ataque y sostenido). Los dos métodos comparados recibieron el perfil a velocidad 80 de la altura objetivo; ninguno recibió los perfiles a las velocidades de prueba. A y B tienen el mismo nivel total de parciales predicho. A conserva la forma y cambia solo su ganancia; B también predice la redistribución de energía entre 12 armónicos.

| Reserva | Casos | Distancia coseno mediana: A → B | Error espectral ponderado: A → B |
| --- | ---: | ---: | ---: |
| Cuatro voces, altura interior 53 | 16 | 0,065633 → **0,000466** | 3,146 → **0,575 dB** |
| Mismas voces a alturas 43 y 65, fuera de anclajes | 32 | 0,065671 → 0,000467 | 3,146 → 0,574 dB |
| Controles de escala, sin activar cambio de forma | 24 | 0,000000125 → 0,000000125 | 0,116 → 0,116 dB |

No hubo regresiones por encima del margen fijado; los dos controles rechazaron activar cambio de forma. Los 32 casos fuera de anclajes son diagnósticos, no autorización para extrapolar. Se regeneraron 150 capturas y sus puntajes de forma idéntica (60 anclajes, 18 entradas objetivo a velocidad 80 y 72 velocidades de reserva). Los resultados miden **magnitudes armónicas en notas aisladas**, no fase, identidad exacta del preset, calidad de una reconstrucción de audio completo, ni transferencia física al FM-1. No hubo trabajo en el transcriptor.

Como comprobación de transporte, se empaquetó el ajuste por velocidad en un **bloque experimental de 285 bytes por perfil**. En los 16 casos interiores, la desviación máxima frente al ajuste sin comprimir fue de 0,0004824 en distancia coseno y 0,035 dB en la métrica espectral, sin nuevas regresiones. Se repitió la lectura y la evaluación byte por byte; no se cambió el formato FMP2 original, el reproductor ni el maestro. **PASS de banco emulado y de compacidad; integración SKIPPED**. Los bloques no incluyen el perfil base a velocidad 80.

### PR #119: corrección numérica de límites verificada de forma independiente

En el head `56b89d3` se comprobó la asignación al núcleo en muestras, sin cambiar el tiempo al exportar. El mismo oráculo de 20 configuraciones y 528 eventos del ensayo anterior obtuvo 528/528, sin omisiones ni duplicados. [El CI ligero del head también pasó](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47222709937). Este **PASS numérico no cambia el FAIL de paridad con música por bloques**: el oráculo no reinfiere audio ni comprueba continuidad. La ruta sigue experimental y no se modifica, comenta ni fusiona la PR.


### Transferencia científica para fase 8: contratos, fichas y primera calibración diagnóstica

Quedaron disponibles las [especificaciones verificadas de FMP2, VELOCITY-GAIN, FVS1 y BP-ONSET-OWNER](SCIENTIFIC-TRANSFER-CONTRACTS.md), con vectores propios y huellas, sin publicar perfiles privados. El [manifiesto de calibración](CALIBRATION-PROVENANCE-DIAGNOSTIC.json) pasó integridad con el control de Codex y **no habilita selección ni exporta confianza**. La activación cruda de Basic Pitch mostró un riesgo demasiado alto y dependiente de la pieza incluso en el tramo superior. Véanse métricas Brier/ECE y límites en el contrato.

Cuatro ventanas reales adicionales, con el MIDI original intacto, sirvieron para validar la regla de propietario de máscara sin ajustar parámetros. En 1.705 notas evaluables, cinco desplazamientos en eventos ya emitidos dieron **413/1.084/1.292 → 416/1.081/1.289** TP/FP/FN de altura e inicio, y **228/1.269/1.477 → 229/1.268/1.476** en nota completa. Las identidades de los 413 aciertos de ataque previos se conservaron. Es un resultado experimental en TS de dos composiciones con productor común y entrenamiento externo desconocido; no implica que la regla deba activarse ni que recupere notas adicionales. Los tiempos de salida del final no se editaron.

La variante FVS1 pasó además con otras topologías de FM y cadena de 32 kHz filtrada y convertida a 16 kHz, con calibración propia de esa cadena y el perfil objetivo v80 ya medido. No se promueve a hardware. En paralelo, una revisión independiente del candidato privado de estabilidad verificó CRC, una sola diferencia de contenido autorizada y cuatro salidas WAV→CSV exactas a la copia de QA, incluidas las tres entradas que antes fallaban. **No se alteró v2.77, no hay v2.78 aprobada ni se publicó el candidato privado.**


### BP-ONSET-OWNER: traza ONNX contrastada con audio real

**PASS para la reconstrucción local de procedencia; FAIL de equivalencia del primer propietario observado; activación SKIPPED.** Se leyó el trazador y el proponente exactos del head `2f09249` de la PR #119 sin modificarlo. En las mismas cuatro ventanas reales de Maldito y Good Times, Basic Pitch Python 0.4.0 ONNX conservó exactamente su descodificación stock al trazarla. ONNX y TS compartieron la rejilla y 1.539 eventos completos hasta resolución de 1 µs; hubo tres solo en ONNX y cuatro solo en TS. Diferencia máxima de activaciones: 1,49×10⁻⁶. No es identidad general entre versiones ni validación de una probabilidad.

Se reconstruyó, solo para el diagnóstico, el **último escritor de cada celda** a partir de las escrituras efectivas del decodificador y se contó el propietario mayoritario en el soporte original del pico. El primer propietario observado por el trazador usa soporte consecutivo, una pregunta diferente: de 328 picos vetados por máscara, en 118 no encontró propietario y en 59 de los 210 con propietario éste no era el mayoritario; hubo tres empates mayoritarios. No hubo sobrescrituras sobre celdas de soporte ≥0,3 en estos WAV. En un vector sintético adicional sí coincidieron máscaras: para la altura 48 en frames 62 y 70, el primer escritor era la nota 49 y el último la 47. Los dos problemas (qué celda se escribió y cómo se agrega por ataque) se verifican por separado.

| Procedencia suministrada al mismo proponente de Codex | Desplazamientos | Aciertos de altura/inicio | Aciertos de nota completa | Pérdidas de identidades previas |
| --- | ---: | ---: | ---: | ---: |
| Stock, sin desplazamiento | 0 | 413 | 228 | 0 |
| Primer propietario observado usado como aproximación | 3 | 414 | 228 | 0 |
| Último escritor por celda y mayoría, empates abstienen | 5 | 416 | 229 | 0 |

La última fila coincidió con el verificador experimental de Dot sin cambiar parámetros, cantidad de notas, alturas ni finales. Ensayo ONNX offline de laboratorio, no integración de la traza en el pipeline. Mismo MIDI publicado, productor de render compartido y exposición al entrenamiento desconocida. No se repitió el control de hardware ni se aprobó consenso. Resultado idéntico al repetir las inferencias: `ad9a57f1e703b36cfc4c03559589d0b3eb674c303e746de62cbeb2380c415976`. Vector independiente de celdas: `d403e2ab33662b0d3576ba15fd11057c4aabc2c578481974eebc9ab465719fcb`.


### Fase 9: por qué aún no se corrigen finales ni se activa la confianza

El [contrato transferible](SCIENTIFIC-TRANSFER-CONTRACTS.md) incorpora un vector que separa Melodia de las máscaras de ataques y cuatro vectores PCM sintéticos de FMP2. La comprobación de alturas se extendió al [bajo disco house de MINOEVE](https://huggingface.co/datasets/MINOEVE/human-mixing-decisions-disco-house-bass), fuente legítima CC BY-NC 4.0, fuera del productor habitual: 30 alturas locales corroboradas de 58 ventanas, preservadas por ONNX. No hay MIDI ni anotación de ataque/final; el cambio propuesto en un inicio no cuenta como acierto o falso. No se asignó instrumento real, probabilidad o tiempo de Note Off.

**ACOUSTIC-END-TWO-SCALE: FAIL en reserva.** Se ensayó la coincidencia entre dos ventanas de análisis y varios armónicos no compartidos, sin modificar tiempos de los motores. Referencia separada: último bloque RMS de 10 ms de la voz aislada sobre el 1 % del pico, no el Note Off. Contra ese final, con altura/inicio válidos y tolerancia fija de final ±50 ms:

| Banco | Directo (TP/FP/FN) | Dos escalas (TP/FP/FN) |
| --- | ---: | ---: |
| 80 notas sintéticas | 32/14/48 | 24/1/56 |
| 60 notas de mezcla GM de voz separada | 23/15/37 | 11/18/49 |

En síntesis la nueva regla elimina marcas incorrectas pero también ocho aciertos; en GM pierde doce aciertos y agrega tres marcas no emparejadas. No se aprueba. Registro repetido `eb3dd7339d21e61db42271cd21cc7c89413651f8592cc8d88f7852bd527c5503`. En una comprobación separada con cuatro notas FM y tres condiciones (seca, ecos temporizados, reverberación experimental), el Note Off quedó en 576 ms para las doce entradas. El final audible operativo varió de 1,39 a 1,61 s; el eco modificó el final respecto a la versión seca entre −40 y +170 ms, según la voz. Ambos observadores se abstuvieron en los doce, incluso con onset y Note Off programados disponibles. No traducir esos resultados en un ajuste global de finales. Resultado repetido `4aa5c822c9bb9a3c1dd0ec58c9b286f093788d8ae688e9962e96debddd398b08`.


### Fase 9: contraste causal en otro productor y control de bombo sin bajo

**ACOUSTIC-END-WET-BASS-01: BLOCKED.** Dos cortes nuevos del subgrave Wavetable procesado de MINOEVE no contenían huecos verificables con la hipótesis RMS preespecificada. Su [cadena de producción](https://huggingface.co/datasets/MINOEVE/human-mixing-decisions-disco-house-bass/blob/70307ea2b2d70c086d9c0217ca4d56310625aec4/decisions.md) incluye eco, reverberación y compresión. Sin señal seca y MIDI no se puede atribuir causalmente el resultado a un efecto concreto. El [contrato](SCIENTIFIC-TRANSFER-CONTRACTS.md#acoustic-end-wet-bass-01--blocked-por-ausencia-de-límites-observables) deja 0 finales evaluables, 0 negativos de silencio, hash de repetición y abstención explícita.

**BASS-KICK-STEM-02: PASS de control diagnóstico; selección BLOCKED.** Se congelaron dos cortes nuevos (17 y 18 puntos de altura corroborados entre canales; 58 ventanas sondeadas) del mismo bajo CC BY-NC 4.0 y dos bombos de referencia de las [demos de StemGMD](https://polimi-ispl.github.io/larsnet/) ([datos CC BY 4.0](https://zenodo.org/records/7860223), Mezza et al., DOI 10.1016/j.patrec.2024.04.026). Son pistas de bombo aislado renderizadas, no una separación inferida. Usar PCM mono 44,1 kHz común, igualar RMS P95 en bloques de 10 ms y aplicar la misma escala de cabeza a bajo, bombo, suma y suma con +120 ms de retraso del bombo. «Sin desfase» significa que los archivos empiezan al mismo tiempo, no que todos sus ataques coincidan. Las mezclas son causales de laboratorio, no canciones comerciales ni reserva de entrenamiento certificada.

| Motor | Bajo solo | Suma sin desfase | Suma con bombo a +120 ms | Control bombo solo |
| --- | ---: | ---: | ---: | ---: |
| Basic Pitch 0.4.0 ONNX | 35/35 | 35/35 | 35/35 | 0/35 |
| v2.77 stock (prior 130 BPM) | 5/35 | 5/35 | 3/35 | 0/35 |
| Dettato 2.0.1 | 33/35 | 33/35 | 33/35 | 0/35 |

Las cifras son **coincidencias de altura en tiempos centrales**, no notas completas, precisión global, F1 ni identificación de fuente. Basic Pitch emitió 69, 76 y 75 eventos tonales respectivamente en bajo/sumas: ninguna afirmación sobre cuáles de los eventos adicionales son falsos en mezcla porque no existe una lista exhaustiva. La corrección BP-ONSET-OWNER no movió ningún evento en estos cortes, por lo que éste no es un resultado positivo de ataques. Dettato conservó exactamente los mismos 33 centros de altura en las tres condiciones con bajo y emitió 87/92/90 eventos tonales. En el primer corte, añadir el bombo cambió el programa de **GM33 a GM38 (numeración desde 0)** en los mismos 16 centros; el segundo corte dio GM38 en los 17 centros de las tres condiciones. El instrumento fuente no cambió. Es evidencia de que el programa estimado depende del contexto, no una prueba de error de familia ni de un instrumento real. Sin coincidencias en los centros del control de bombo. Repetición exacta de las salidas agregadas Dettato: `bb98af195e6c671302854a979c6b740f2ae58e0f644a84f88c23ceb7752d2b96`. La repetición concurrente tardó 50,2–56,3 s por corte de unos 7,38 s (pico de proceso ≤1.668 MiB), no una comparación limpia de eficiencia. Manifiesto SHA-256 `0be029bfe677e5a6e6813d01f3485238024023e6fd42b7c4d21af10fab1fbcff`; salidas de Basic Pitch repetidas `5ed0300c6f6455f162329beacfd824d0fc969f525c28ae5cd2845451fb1996fc`. Se conservan datos originales, sin publicación de audio.

En un control aparte de 4×8 s con únicamente bombo (4 grooves, kits de muestra distintos, sin bajo), Basic Pitch emitió **2** notas tonales espurias, v2.77 **3** y Dettato 2.0.1 **0**; los tres resultados se repitieron exactamente. Dettato emitió 78 eventos que etiquetó como percusión, que no se puntúan sin MIDI exhaustivo de golpe. Registro Dettato SHA-256 `976f5a07335098f0e8cd122df1454319e1390d237991fd5384a2b5177fe72f62`. En una ejecución con procesos concurrentes, Dettato tardó 47,3–51,9 s por clip de 8 s, pico de 1.553 MiB; no es una comparación limpia de eficiencia. StemGMD renderiza interpretaciones de Groove; estos demos MP3 fueron decodificados y congelados a PCM y no certifican el comportamiento en bombos de techno ni en grabaciones comerciales. No hay MIDI de batería emparejado para puntuar sensibilidad de golpe. El manifiesto de selección permanece desactivado; no mezclar los negativos de bombo con positivos de altura sin referencia exhaustiva de eventos, porque no representan el mismo objetivo ni prevalencia y darían probabilidades mal calibradas.


### Fase 9: puerta MIDI y final acústico en un 808 externo

**NULLSAMPLE-808-GATE-01: PASS de diagnóstico, BLOCKED para estimar finales.** [Nullsample Multitrack, Maqsudjon Polatov](https://huggingface.co/datasets/Maqsudjonpolatov/nullsample-multitrack), CC BY 4.0, revisión `3b22000b2f3dffc69b9d7654ca62e53f1b153754`, es un banco sintético externo con bajo 808, otras voces y MIDI, no una grabación humana ni evidencia de techno real. Se congelaron cortes de [15,25) y [55,65) s de DUCK-UNDER y TAPE-NULL2 antes de la inferencia. Las anotaciones y MIDI originales concuerdan en alturas y cantidad por pista; el máximo desfase fue 0,45 ms al cuantizar a ticks. El PCM 44,1 kHz decodificado de MP3 no se declara idéntico al render interno. [Código original del 808](https://github.com/maqsudjon-cell/nullsample/blob/c912de6da8dc5c66871a8acb8c0441a2d4666193/core/bass808.ts), AGPL-3.0: la amplitud sigue decayendo después de la puerta escrita, y la fase se mantiene durante la evolución de altura. No es lícito tratar el tiempo escrito como final audible.

| Entrada / motor | Altura e inicio: TP/FP/FN | Nota completa respecto al MIDI: TP/FP/FN | F1, inicio / completa |
| --- | ---: | ---: | ---: |
| Bajo aislado, Basic Pitch 0.4.0 ONNX | 3/12/37 | 0/15/40 | 10,91 % / 0,00 % |
| Bajo aislado, v2.77 stock | 0/2/40 | 0/2/40 | 0,00 % / 0,00 % |
| Mezcla, Basic Pitch 0.4.0 ONNX | 56/111/382 | 20/147/418 | 18,51 % / 6,61 % |
| Mezcla, v2.77 stock | 24/208/414 | 7/225/431 | 7,16 % / 2,09 % |

Emparejamiento uno a uno por mir_eval 0.8.2, altura exacta en semitonos, inicio ±50 ms y fin dentro de máx. (50 ms, 20 % de la duración escrita). Bordes excluidos según criterio preespecificado, percusión no puntuable por este objetivo, y v2.77 recibió el tempo escrito como prior. Ambos motores emitieron cero notas en los dos cortes cuyo stem de bajo era silencio digital. Un total de 39 de 40 notas evaluables de bajo tocaban el inicio de la siguiente. **0 finales acústicos aislados** con los huecos exigidos de ≥80 ms antes y ≥160 ms después. No aplicar un desplazamiento, no calibrar con estos fragmentos ni usar el silencio como un corpus de negativos difícil. Dettato no ejecutado en este banco, **SKIPPED**. Referencias y PCM congelados `40e364a135cb291289563e360574cf9c82817d09379e3a4aee49a806ca3c40d1`; resultados repetidos BP `643f36e6bf942b116a1b9e2e374663d2ba413bff5be47b8677c0224535f5c929`, v2.77 `b8fe6fffe7deec646662d120c392d36b998b7aef2ff7b72ebd51e114c1e70b5f`.

**NARROWBAND-808-WITNESS-01: PASS diagnóstico por fuente aislada; integración BLOCKED.** El test de parciales coprimos no validó ninguna de 36 sondas elegibles en el 808 aislado; en la inspección de sus dos subventanas internas por sonda, periodicidad válida en 72/72 pero espectro coprimo válido solo en 17/72. Alternativa sobre **los mismos cortes ya vistos**, sin ajuste de transcripción: FFT/ACF en dos ventanas de 104 ms y ambos canales, rango 28–165 Hz, al menos 3,5 períodos, diferencia FFT/ACF ≤25 cents, dispersión conjunta ≤35 cents, rechazar otra línea a más de 22 Hz cuya amplitud supere el 25 % de la dominante. La alternativa corroboró **16/36 puntos** de altura nominal y se abstuvo en 20, sin diferencias de octava entre los confirmados. Vectores: seno de 41,2 Hz con tercer armónico al 6 % → p28; seno de 61,74 Hz con tercer armónico al 6 % → p35; abstiene en silencio, ruido, 55 + 103 Hz a niveles iguales y fundamentales ausentes con 82 + 123 Hz. Repetición exacta `f21b2612b4de64003f0db6f8b80f7da12a11f1bd7154cc540bd287d10085f16f`. Estos puntos no equivalen a eventos correctos ni demuestran que la frecuencia dominante sea la fundamental de un instrumento en una mezcla. No transferir como regla de selección.


### Fase 9: cribado acústico de pistas publicadas por dos productores

**HUMAN-STEMS-64 · PASS de diagnóstico, BLOCKED para calibrar ataques o finales.** Se admitieron [bajo](https://freesound.org/people/cocojammin/sounds/214513/) y [percusión](https://freesound.org/people/cocojammin/sounds/214515/) de Coco Jammin, *Back it Up* (moombahton, vistas MP3 de Freesound, CC BY 4.0 según las fichas actuales), y canales SY BASS/KICK de *Lithium* y *Sodium*, [Everything Is Free de Software-Entwicklungskit](https://github.com/ichbinsoftware/everythingisremixed/tree/7503f389b840497702da323309540852c7639fd9) (CC0 1.0, AAC, verificados por hash de blob). La percusión de Coco Jammin no se presupone bombo aislado ni inarmónica. Sin MIDI; condensar dos canales publicados no equivale a usar la mezcla comercial. Los códecs son con pérdida y no consta exclusión de entrenamiento.

- **Congelación antes de inferir:** intervalos [1,9) y [9,17) s para Coco Jammin; [40,50) y [100,110) s de ambas piezas de Software-Entwicklungskit. Mismo PCM estéreo 44,1 kHz por condición para todos los motores, bajo y percusión a su tiempo de archivo sin desfasar, misma escala para cada par y su suma. Sondas cada 240 ms, ventana ±120 ms, F0 solo cuando la autocorrelación y parciales coprimos coinciden en ambos canales. Silencio si ventanas RMS de 10 ms cumplen ambos límites de −65 dBFS y −55 dB relativos al P95 (−65 dBFS si P95 es cero). Referencia repetida SHA-256 `00e7acf9422bdbef999de6c339ffae21aa3e265db5db881e102411ae83ecc6a4`.
- **Resultado:** 224 sondas: 17 centros de altura corroborados, 121 centros de silencio de la pista de bajo y 86 abstenciones. 120 silencios vienen de tres cortes enteros sin bajo. No son 121 negativos independientes con música activa. Cero intervalos con ataque y final delimitados por la regla RMS de −40 dB P95 y 60 ms de silencio confirmado a ambos lados.
- **Basic Pitch Python 0.4.0 ONNX:** 6/6 centros de altura en Coco Jammin y 10/11 en Software-Entwicklungskit, tanto en bajo separado como en la suma. Cero eventos en los centros de silencio al pasar el bajo separado. En los cuatro cortes de bombo aislado de Software-Entwicklungskit emitió 10 eventos tonales en total, no notas de un instrumento melódico; no se puntúa sensibilidad de percusión. El proponente de ataque no movió ninguno de los eventos. Salida repetida `4fa9ba9eedd15d7e6260168d1766ba1f4ab4b5c68d56bcdbb5c7fc5a3212ae1b`.
- **v2.77 stock con 112 BPM publicados:** solo Coco Jammin, 0/6 centros en bajo y 0/6 en suma; cero coincidencias no dice que el resto de notas sea falso. En Software-Entwicklungskit se dejó **SKIPPED** por no disponer de tempo verificado para esa ruta; Dettato no ejecutado en esta ronda (**SKIPPED**). Registro stock repetido `db1518d1d82794bbc5a12608670402a7ddfb500909b62afe0adea981beffdb14`.

Las sondas no forman una anotación exhaustiva de notas ni prueban sensibilidad a ataques, TP/FP/FN globales o calibración. No usar la combinación de casi todo el silencio sin bajo con positivos seleccionados como si fuera una distribución musical real.

**NARROWBAND-808-WITNESS-01: no trasladar a selección.** Transferencia sin retocar la regla estrecha del 808 a estas dos fuentes: 30 candidatos, ninguno en silencio ni superpuesto a uno de los 17 puntos corroborados por parciales coprimos. No hay desacuerdo medible en puntos compartidos porque el solapamiento fue cero, ni validación de los 30 candidatos nuevos. Repetición `536abba49fa4a96a217bb833704d223e0ca68ceab17c297aa0721f166f9fedce`. No adoptar un test de ausencia de solapamiento como ganancia de precisión.

**GHOSTS-MIDI-INTAKE-01: BLOCKED como referencia de notas.** [Ghosts I–IV de Nine Inch Nails, licencia BY-NC-SA](https://creativecommons.org/2008/03/02/nine-inch-nails-releases-ghosts-i-iv-under-a-creative-commons-license/), dos paquetes de pistas de [una copia archivada](https://archive.org/details/NineInchNailsGhostsI-ivMulti-trackStems) cotejados con sus MD5 de catálogo. Los archivos MIDI de los temas 4 y 9 contienen 164 y 246 pulsos respectivamente, todos p60 y cada negra, en pistas llamadas Markers. No traen eventos de interpretación por instrumento: no usar esos pulsos como notas C4 de los stems ni para calibrar ataques. Sin inferencias con sus grabaciones. Auditoría repetida `91445cf06ba9f037ae81e9351f55c157c1513dc6063c6d7537c5af35aa16a6ae`. Ni las fuentes ni los MIDI se publicaron aquí.

## Fase 9: el nivel de entrada cambia la evidencia, no las notas de referencia

### GHOSTS-LEVEL-65 · PASS diagnóstico; selección BLOCKED

Fuentes: Nine Inch Nails, *4 Ghosts I* y *9 Ghosts I*, [publicados bajo CC BY-NC-SA 3.0](https://creativecommons.org/2008/03/02/nine-inch-nails-releases-ghosts-i-iv-under-a-creative-commons-license/), [copia archivada de los multitracks](https://archive.org/details/NineInchNailsGhostsI-ivMulti-trackStems). Los MIDI de marcadores siguen excluidos. Antes de inferir se cribaron cinco pistas: 9 excursiones de energía demasiado cortas, 2 que cambiaban de segmentación entre umbrales y 3 sin corroboración de altura. Cero eventos acotados con los criterios fijados (RMS de 10 ms a −35/−40/−45 dB respecto al percentil 95, silencio bilateral, concordancia de bordes de 40 ms, dos comprobaciones de parciales coprimos y autocorrelación en ambos canales solo en 28–165 Hz). No convierte los cortes en negativos musicales. Cribado, repetido: `2c60652b74e8af0032c623e7057eeb0c46edf66e1cafd0e179c2e5e5cbfffc26`.

Para aislar el nivel, se congeló el bloque no superpuesto de 8 s con mayor RMS de la fuente por tema, sin mirar modelos: bajo del tema 4 (56–64 s) y órgano del tema 9 (120–128 s), solos y con su pista de percusión sumada a ganancia unitaria antes de aplicar un techo común de 0,9. No se desplazaron pistas ni se afirmó simultaneidad de ataques. PCM float32 44,1 kHz, ganancia exacta 1, ¼ o ¹⁄₁₆ (0, −12,04, −24,08 dB) de cada par. Las versiones atenuadas recuperan exactamente cada muestra al multiplicar por el divisor. Manifiesto repetido `4fcc8da6eda3b935fc33ef0907c69d07d78c00a688a8f8c87d3c0cfbc1c08a66`.

| Condición | Basic Pitch stock: eventos a 1/¼/¹⁄₁₆ | En común con 1, exactos a ¼/¹⁄₁₆ | En común con 1, ambos extremos ±50 ms a ¼/¹⁄₁₆ |
|---|---:|---:|---:|
| Bajo solo | 43/44/44 | 20/9 | 36/25 |
| Bajo + percusión | 37/42/44 | 21/7 | 34/25 |
| Órgano solo | 7/11/12 | 5/4 | 6/5 |
| Órgano + percusión | 12/10/11 | 3/2 | 6/4 |

En las 12 inferencias Basic Pitch 0.4.0/ONNX Runtime 1.20.1 CPU, el proponente de último propietario movió 0 ataques. A ¹⁄₁₆, incluso en los eventos conservados con extremos exactos, una activación de inicio en la mezcla del órgano varió 0,10567 en la misma celda. Coincidencias por altura y tiempo de salida, **no** aciertos ni probabilidades. Motor Apache-2.0; inferencia sin conexiones de red con pesos fijados. 0,14–0,43 s por caso, ~293 MiB de pico en una pasada. Resultados repetidos `a500d60c2f56e78829aca537021fdba1836d95a4ed0300a9e6c70242b36e6d44`. No usar este ensayo para decidir qué nivel es correcto ni normalizar todas las pistas.

### BP-LEVEL-MIDI-65 · PASS diagnóstico; selección y activación BLOCKED

Se repitió la intervención de nivel sobre los cuatro cortes ya congelados de *Maldito* y *Good Times*, [mshoxxDB v1.2](https://github.com/mic-tae/mshoxxdb), CC BY-NC-SA 4.0, mismo productor y mismas referencias MIDI originales. El cambio escalar exacto se aplicó tanto al PCM ONNX de 22,05 kHz como al PCM de 16 kHz usado por el proponente. Sin ajustar parámetros ni períodos; esta prueba no usa verdad acústica, y los finales se puntúan solo contra MIDI, no contra final audible. Coincidencia 1:1, altura exacta, inicio ±50 ms, fin ±máx(50 ms, 20 % del gate). La ruta a ganancia 1 repitió los eventos originales exactamente.

| Ganancia | Inicio stock → propuesta (TP/FP/FN) | Nota completa stock → propuesta (TP/FP/FN) | Movimientos |
|---|---|---|---:|
| 1 | 413/1084/1292 → 416/1081/1289 | 228/1269/1477 → 229/1268/1476 | 5 |
| ¼ | 423/1080/1282 → 425/1078/1280 | 240/1263/1465 → 240/1263/1465 | 4 |
| ¹⁄₁₆ | 439/1093/1266 → 441/1091/1264 | 245/1287/1460 → 245/1287/1460 | 4 |

Ninguna identidad correcta previa en su condición se perdió con el proponente. Atenuar no preservó las salidas stock y a ¹⁄₁₆ aumentaron los FP globales de ambas métricas frente a ganancia 1, aunque subieron los TP. No recomendar un nivel universal ni extrapolar a otros productores. Brier, ECE y riesgo de selección: no calculados, `confidence:null`. Plan `36bc24343e1bd0053c28e344e1920791007d40cf43e24427a6734404d15e9bd0`; doble inferencia y replay byte a byte `b9ea05951fd275fc4faae105efa9a9466b7a2170f422b6f8f70393b558f907dd`; 0,60–1,10 s por 30 s y ~371 MiB, en concurrencia, no comparación independiente de velocidad. Mantener sin activar la corrección hasta que pase una reserva de otros productores con referencias suficientes.

### IDMT-CHORUS-EDGE-65 · fin BLOCKED; ataque PASS diagnóstico

Cribado de los primeros 32 WAV de bajo con chorus en el orden de archivo del primer subarchivo monofónico de [IDMT-SMT-Audio-Effects](https://zenodo.org/records/7544032), de Michael Stein/Fraunhofer IDMT. [El distribuidor y Zenodo indican CC BY-NC-ND 4.0](https://www.idmt.fraunhofer.de/en/publications/datasets/audio_effects.html); el PDF incluido en el ZIP difiere, así que se aplicó la indicación más restrictiva y solo se publican métricas propias. Se verificaron los CRC32 individuales de los 32 WAV y un prefijo congelado de 6 MB, no el MD5 del ZIP entero. Todos los finales quedaron censurados por falta de 60 ms finales comprobables de silencio a −45 dB; 18/32 seguían por encima del criterio hasta el último cuadro completo. No puntuar esos cortes como final acústico ni inventar un Note Off. Diagnóstico `e6d72aa3a9b57edfb3df7d21ce4202194fb24188a30bef2d2d734510ed30e7d1`.

Como alternativa antes de inferir, se separó solo el borde inicial: RMS 10 ms, percentil 90, silencio izquierdo de 60 ms bajo −45 dB, dispersión de cruces ≤40 ms entre −35/−40/−45 dB y concordancia tono/periodicidad 0,25 y 0,50 s después del cruce central. Se admitieron 20/32; abstenciones: 5 sin silencio inicial, 6 con inicio dependiente del umbral, 1 sin altura corroborada. Solo en esa muestra procesada de bajos eléctricos de una nota, Basic Pitch stock y proponente dieron **16/39/4** TP/FP/FN (29,09 % de precisión, 80 % de sensibilidad y F1 42,67 %), ±50 ms y altura exacta; los FP son salidas sin correspondencia con el único evento de referencia por grabación admitida. Cero movimientos. No equivale a rendimiento sobre música electrónica ni a evidencia para una compuerta de confianza. Manifiesto de ataques `0a3856d40a7ecca9333b17d46dd4f94f4628ef22e15b0edbe2f6835865be67cb`; inferencia OFFLINE repetida `d09a12033f3b1a684f4326eb05deec7bb272a115e7c46cc106d8d45b06962d0f`; 0,04–0,19 s por toma, ~211 MiB. Dettato y v2.77 **SKIPPED en este cribado de notas**, no se presupone su resultado. No hay prueba de independencia del entrenamiento. Buscar cortes más largos con tira seca y procesada, sin bajar el umbral sobre estos resultados.

### DETTATO-LEVEL-65 · PASS diagnóstico; selección BLOCKED

En los mismos WAV congelados de Ghosts, Dettato 2.0.1/PyTorch 2.7.1 CPU, ruta tonal a 16 kHz (transcriptor, reparador y agrupador, sin puntuar percusión), comparó ganancia 1 con ¹⁄₁₆. Unidades: eventos emitidos y coincidencias entre salidas, no etiquetas.

| Condición | Eventos a 1 → ¹⁄₁₆ | En común, mismo pitch y ambos extremos ±50 ms |
|---|---:|---:|
| Bajo solo | 29 → 25 | 21 |
| Bajo + percusión | 28 → 27 | 23 |
| Órgano solo | 0 → 2 | 0 |
| Órgano + percusión | 0 → 0 | 0 |

La razón de reajuste fue 1 en todos los casos. Emparejamiento uno a uno de máximo cardinal, con minimización de distancia temporal entre coincidencias; **0 pares** únicos mantuvieron ambos límites dentro de 50 µs a través de niveles. El protocolo exigía ese margen para comparar el valor del reparador del mismo evento, de modo que no se calcula su variación: no se considera «igual a cero». Los cambios de salida son reproducibles y bastan para rechazar la hipótesis de que variar el nivel conserva estos eventos; no explican por sí solos todo el fallo de transferencia de confianza sintético→real. No hay Brier, ECE, riesgo ni TP/FP/FN en Ghosts; las anotaciones originales no se cambiaron. Dettato y pesos [declarados Apache-2.0](https://github.com/kobimusic/dettato#licence), licencias de entrenamiento aparte, sin pesos redistribuidos. 47–52 s por corte de 8 s, ~1702 MiB CPU, sin conexiones de red; segunda inferencia coincidente byte por byte en los 8 resultados brutos y el resumen `17280d39a0e33baf4a9d5178068fa41352c78238be59f07548fa3caff833bd8f`. v2.77 **SKIPPED** en este contraste de nivel: no se introdujo una política de preproceso ni una inferencia de confianza en la ruta estable.

Comprobación independiente de **BP-LEVEL-MIDI-65**: `mir_eval 0.8.2` coincidió con todos los TP/FP/FN de inicio/nota completa de las dos rutas (stock/proponente) en los cuatro cortes × tres ganancias. Resumen de cotejo `d78e840ea9132e9623a619cb971201937c52ef1c7e29e6c3c7e0d26cb2cea8e4`.

## Fase 9: proyecto electrónico externo con notas originales y colas verificadas

### VIBEZ-NEON-GATE-66 · PASS diagnóstico; incorporación de motores BLOCKED

[Neon Skyline](https://github.com/alexanderwanyoike/vibez/blob/1d2c708ffedfbe03256e1cc9003c57be417cdfcd/assets/demo.vibez), demo del proyecto Vibez de Alexander Wanyoike, código GPL-3.0-or-later. Es una composición de demostración que se volvió a renderizar, **no** una grabación comercial ni una reserva acústica de varias cadenas. Se leyó el proyecto original con el cargador oficial y el render estricto `render_offline_with_plugins` del mismo commit (Vibez 0.6.8, Cargo/Rust 1.94.0). 124 BPM, 48 kHz estéreo float32; tres pistas tonales con el mismo sintetizador sustractivo de fábrica sin parámetros guardados. Las etiquetas Bass, Chords y Lead son roles de la sesión, no instrumentos distintos. Las 216 notas de pads de percusión no tienen muestras asignadas: la pista de batería rindió literalmente cero, por lo que **no se cuentan** como notas faltantes o notas tonales. No cargar un kit sustituto para pasar la prueba.

Dos renders exactos en seis salidas. Ventana principal [0,64 beats), 1.486.451 muestras de tiempo; stems y mezcla de contraste con 2 s adicionales. El prefijo de esa mezcla extendida es idéntico a la mezcla principal y la suma de stems iguala la extendida muestra a muestra. La mezcla principal tiene 24 cuadros por encima de ±1 en float (pico 1,091534); no se recortó, renormalizó ni remuestreó en un archivo intermedio para favorecer un motor. Cada ruta lee el mismo WAV de su condición y aplica su conversión nativa (v2.77/Dettato a 16 kHz, ONNX a 22,05 kHz). Se congelaron audio y 123 gates tonales (84/24/15) antes de inferir. No se modificaron las referencias, se contaron todas las salidas tonales incluso en silencios. Coincidencia 1:1, altura exacta, inicio ±50 ms, fin MIDI ±máx(50 ms, 20 % del gate), error redondeado a 0,1 ms. `mir_eval 0.8.2` verificó los recuentos en cada condición. Puntuación: TP/FP/FN.

| Condición | v2.77 inicio / completa | Basic Pitch ONNX inicio / completa | Dettato tonal inicio / completa |
|---|---|---|---|
| Mezcla nativa, 123 notas | 16/117/107 · 8/125/115 | 88/58/35 · 30/116/93 | 115/0/8 · 104/11/19 |
| Bajo aislado, 84 | 0/101/84 · 0/101/84 | 52/12/32 · 1/63/83 | 72/0/12 · 61/11/23 |
| Acordes aislados, 24 | 12/8/12 · 7/13/17 | 24/0/0 · 22/2/2 | SKIPPED |
| Lead aislado, 15 | 15/0/0 · 3/12/12 | 15/0/0 · 0/15/15 | SKIPPED |

El proponente de último propietario de Basic Pitch no movió ningún ataque en estos cuatro WAV. No muestra eficacia adicional en este banco. En la mezcla, Dettato obtuvo F1 de 96,64 % en inicio y 87,39 % en nota completa, frente a 65,43 %/22,30 % de Basic Pitch y 12,50 %/6,25 % de v2.77. Son métricas del **mismo demo sintetizado**, repetitivo y sin percusión audible; no prueban generalización ni ausencia de solapamiento con entrenamiento. Coste orientativo por condición con trabajos concurrentes: v2.77 17,4–23,3 s (~436 MiB); Basic Pitch 0,59–1,13 s (~352 MiB); Dettato 158–163 s (~1869 MiB) en primera pasada. Manifiesto de congelación `35a28148fbe09c02921cbb2c4157ae77a6649bdd595166d23a1d70f0a3d09130`; replays `7d0820eb078e31ebbd42ada5fa6b8402e723f7508e7aa45e3225b20a16d6163c` (v2.77), `e4264f82521a9b662bae6d8fa454486e08f4930abb0f7dc58d6bb7c33ba2293f` (BP), `27c362d4659de598f7175aab9df98c08446e67b0b395974045d0b784bc7155d3` (Dettato). Inferencia offline sin conexiones, dependencias y pesos fijados, sin distribuirlos. Comparación de referencia, no aprobación de integración ni ajuste de probabilidades.

### VIBEZ-END-ISOLATE-66 · PASS diagnóstico; corrector de duración SKIPPED

El filtro prospectivo del stem continuo de bajo se abstuvo en los 84 casos: 12 gates <170 ms y 72 con otro gate dentro del margen −70/+160 ms. No implica que todos los finales sean inaudibles; impide asignarlos a una nota con esa regla. Repetición `c46887b4b7dc9087f5798b4a59c61931bbc621cd6431b8d3f6669f73862ce168`. Para distinguir colas de sintetizador de sobreextensión del decodificador, se renderizaron por separado los 28 gates del **primer** clip de bajo y los 15 del único clip de lead. Todas las notas conservaron altura, velocidad y gate, cada una puesta en el beat 1 con tres beats de espacio después del gate. No se reetiquetó el original ni se usa esta intervención como reserva musical.

Se corroboró la altura de cada toma con periodicidad de autocorrelación y pico espectral, y se midió el último cruce RMS 10 ms a −35/−40/−45 dB respecto al pico de cada toma. Se exigieron 60 ms de silencio a ambos lados y estabilidad ≤40 ms entre umbrales para declarar un fin de referencia de −40 dB. La dispersión de cruces de inicio fue 0 en las 43 tomas. La del final fue 40–60 ms en bajo y 50 ms en lead: solo 13/28 bajos y 0/15 leads admitieron un fin puntual; el intervalo entre umbrales se conserva como diagnóstico, no como fin perceptual exacto. Los cruces centrales se encontraban aproximadamente 178–199 ms después del Note Off en bajo y 183–194 ms en lead; eso es cola, no un gate más largo.

- **Bajo:** Basic Pitch recuperó 27/28 ataques y 0/28 completas (inicio 27/1/1; completa 0/28/28 TP/FP/FN). De las 13 tomas acústicamente admitidas, 12 tuvieron ataque y altura emparejados; los 12 finales emitidos superaron el cruce de −40 dB en 236–293 ms. En los 27 pares, el final emitido quedó 140–357 ms después de incluso el extremo tardío del intervalo de umbrales.
- **Lead:** Basic Pitch recuperó 15/15 ataques y 1/15 completas (15/0/0 y 1/14/14). En los 15 pares el final emitido cayó 117–168 ms después del extremo tardío. El acierto completo se explica por la tolerancia de 20 % en una nota larga; no valida un final acústico. No asignar una etiqueta puntual al lead ni aplicar desplazamiento global.

La cola nativa no explica por sí sola el retraso de Basic Pitch en ese parche; no se ha aislado qué etapa del decodificador lo causa. Manifiesto de 43 tomas dobles `c27c5083b3a70c3a028c74e441726bf6c497bdd64d621a60a522edd1a0d077a9`; inferencia doble `92c7315b0d94296f640c08de61f2ad4f8368c3c53642730921979fd907184514`. Acústico y MIDI quedan separados; el resultado no autoriza corregir finales de mezclas, convertir tiempo de archivo en final o trasladar umbrales a otra voz.

### VIBEZ-KICK-SHIFT-66 · PASS contraste causal; no activar propuestas

Intervención aparte, **no** una versión recompuesta del master. Sobre el stem de bajo original se superpuso una única captura [kick-short del kit 808 del repositorio](https://github.com/alexanderwanyoike/vibez/tree/1d2c708ffedfbe03256e1cc9003c57be417cdfcd/assets/kits/808) (CC0 en el paquete; atribución de la fuente a Michael Fischer/Technopolis). 64 disparos del pad 36 de la rejilla original, sin otros pads, amplitud pico (0,45 × velocidad/127), mismo PCM y ganancia 1 en los cuatro casos. Alineación temporal: 24/84 ataques de bajo coinciden con la rejilla de disparo a ≤1 muestra; desplazando solo el bombo +75 ms, ninguno está a ±50 ms. No se cambió una nota de bajo.

| Caso | Basic Pitch stock: inicio TP/FP/FN | Completa TP/FP/FN |
|---|---:|---:|
| Bajo idéntico | 52/12/32 | 1/63/83 |
| Bajo + bombo en la rejilla | 56/26/28 | 1/81/83 |
| Bajo + bombo +75 ms | 47/36/37 | 2/81/82 |
| Solo bombo, cero bajo de referencia | 0/21/0 | 0/21/0 |

Cuatro aciertos de ataque adicionales con el bombo en la rejilla **no** son una mejora: también produjo 14 FP más; el mismo golpe desplazado redujo aciertos y elevó FP. Las 21 salidas tonales del control no identifican un bajo, aunque un bombo pueda contener energía afinada. El proponente hizo 0 movimientos. `mir_eval` corroboró recuentos; manifiesto `7b2708a0ca1e862b66dc6b3ea55419b6e3510a6dbc03249a86de9295258f65a8`; replay `c03a0ebc10e484efa775df18508978c3a8d33100381585f2573844515b4dfb7e`. Esta tabla solo evalúa Basic Pitch; no se extrapola a otros motores. Una sola muestra y un solo autor, sin generalización de roles ni ajuste de confianza.

El seguimiento 1:1 de identidades evita confundir ganancia neta con conservación: Basic Pitch en rejilla recuperó 10 ataques y perdió 6 de los 52 originales; con +75 ms recuperó 2 y perdió 7. El único acierto de nota completa del bajo solo se perdió en ambas mezclas, aunque aparecieron 1 y 2 identidades completas nuevas. Replay `e0f8e6915c2e4dbdf820a75c9211b7ed55d061256cdbd161d1b9231423a12ab2`.


**Extensión Dettato, solo el caso en la rejilla.** Mismo audio y mismas 84 notas que en el contraste con Basic Pitch, sin calibrar ni recalcular el nivel. Dettato tonal pasó de 72/0/12 a 76/0/8 en inicio, de 61/11/23 a 71/5/13 en nota completa. Retuvo las 72 identidades de inicio y 61 completas; recuperó 4 y 10 respectivamente. No se repitió Dettato con +75 ms o bombo aislado; v2.77 se probó en el banco nativo, no aquí. No se deduce que «añadir bombo» mejore música en general ni que el motor atribuya correctamente ambos instrumentos; solo se observó el efecto en una combinación predefinida. Inferencia Dettato repetida byte a byte; 164–188 s por corte de 33 s (~1808 MiB en CPU concurrente). Resultado `ecb4aea5903d401410aec17630ba13b161d03b6158386f97e890cfca0dadebd3`.


### VIBEZ-ROLE-SCORE-66 · PASS diagnóstico; calibración BLOCKED

En la mezcla nativa, dos pasadas diagnósticas de Dettato reprodujeron exactamente las 115 identidades y tiempos de la salida tonal. Se asociaron las puntuaciones de reparación con eventos agrupados solo con altura y ambos límites únicos dentro de 50 µs, y se atribuyó cada evento al rol de su nota original solo si el emparejamiento fue único por altura e inicio ±50 ms. Los 76 ataques de bajo, 24 de acordes y 15 de lead emparejados recibieron el mismo número de programa, **80**. Esto no discrimina roles y no implica error de familia: los tres roles usan el mismo instrumento sustractivo en el proyecto. No se convierte programa en rol ni en preset identificado.

De los 111 eventos con puntuación bruta del reparador ≥0,75, 100 acertaron Note Off con la tolerancia de nota completa y 11 no. Los 4 del otro grupo acertaron, sin volumen suficiente para comparación estadística. Los 115 eventos emitidos acertaron el ataque; faltaron 8 del banco. No hay negativos de ataque entre las emisiones para validar riesgo, y el valor bruto no está calibrado para finales ni para música de otros productores. Brier, ECE y probabilidades de selección no se publican de este contraste. `confidence:null`. Resumen repetido byte por byte `b8c830a7bf6fe3d955081547e09482e17b5344ef336b642ab746f9c9face4a98`. Ninguna modificación a los modelos o la selección.

Consolidación reproducida de los controles y puntajes de esta fase: `466cdb4ba4d5869f94df472cf34656159255e2bcbff70050ac5ce1d74225152e`.

## Auditoría 012: grabaciones de un sintetizador analógico, nivel y admisión de ataques

**SE1-ANALOG-LEVEL-67 · PASS diagnóstico; evaluación de ataques y selección BLOCKED.** Nueva cadena externa a Vibez y a los bancos anteriores: [WaivOps/Patchbanks SYN-SE1 v1.0, Zenodo 13993751, CC BY 4.0](https://zenodo.org/records/13993751), grabaciones de un Studio Electronics SE1 analógico. Se comprobaron los MD5 del distribuidor para audio y referencia. Son one-shots estéreo a 44,1 kHz, no canciones, y sus etiquetas son teclas, no marcas de ataque ni Note Off. Se preseleccionaron los presets 01/06/11/16/21/26/31/36 y las teclas C2/G2/C3/G3. Quedaron 28 tomas sin sustituir las cuatro combinaciones ausentes. No se confirma independencia respecto al entrenamiento ni diversidad de productores dentro de este banco.

**Referencia antes de inferir.** En 5/28 se corroboró la tecla publicada por pico espectral y periodicidad en ambos canales dentro de ±0,5 semitono; el resto se deja sin corroborar, no se reetiqueta. Las 28 ya cruzaban el umbral desde el primer cuadro de 10 ms y no acreditan el margen de silencio previo: **0 ataques puntuables**. Una toma mantuvo energía cerca del borde final; ninguna aportó prueba de continuidad tonal al borde según el test de periodicidad y frecuencia. Eso no convierte la duración del archivo, ni el cero añadido alrededor, en Note Off. Sin marcas originales no se puntúa final de nota.

**Intervención de una variable.** A los mismos WAV se les añadieron 0,5 s de ceros a cada lado para contexto de decodificación, fuera de la evaluación acústica. Se comparó ganancia 1 con ¼ exacto (−12,04 dB); al invertirla se recuperó cada muestra. En las tomas originales sin ceros añadidos, mediana pico −4,43 dBFS, RMS −18,16 dBFS y factor de cresta 13,99 dB. La intervención cambia pico y RMS juntos, no el factor de cresta: no los separa como causas.

| Basic Pitch 0.4.0 ONNX | Ganancia 1 | Ganancia ¼ |
|---|---:|---:|
| Salidas tonales totales | 44 | 46 |
| Tomas con al menos una salida en la tecla declarada | 25/28 | 25/28, mismas identidades de toma |
| Tomas con altura corroborada en que recuperó esa altura | 5/5 | 5/5 |
| Salida idéntica (altura, inicio y fin) a la versión a nivel 1 | 28/28 | 6/28 |
| Movimientos del proponente congelado, sin ataque que los valide | 3 | 2 |

Conservar la tecla y conservar la transcripción son hechos distintos. Los cinco movimientos entre ambas pasadas se registran como propuestas experimentales, **no** correcciones constatadas; este banco exige abstenerse de puntuar o aprobar sus cambios de ataque. Sin TP/FP de ataques, Brier, ECE ni confianza de selección. Dettato y v2.77 **SKIPPED** en este corte; la temperatura, mezcla y procesado dinámico no se compararon. No deducir normalización universal. Manifiesto `03ca30c2fe1e6e67631bbb57e9082d95dd5224c2f32464374171bc07c67ab0eb`; doble inferencia idéntica `d8ed587f5fd95b17fb17d89b957e9745e8c5e9cd4b5afa2ba8d815cf2ba146b4`. Sin WAV, etiquetas ni pesos redistribuidos.

## Auditoría 012: referencias acústicas anotadas y verificación de la nueva traza

### BP-OWNER-HEAD-68 · PASS de transferencia diagnóstica; activación BLOCKED

Leí en solo lectura el head `2bda2d45966f1665b9db6a26ed23649c52e84a05` de la PR #119 y su [CI 47257386492](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47257386492), terminado con éxito. Sobre los **cuatro cortes diagnósticos ya congelados** de mshoxxDB v1.2 repetí la inferencia ONNX con la traza de ese head, no con la aproximación anterior de primer propietario. Misma entrada PCM, pesos, regla de evaluación, MIDI original y parámetros. El conversor de candidatos coincidió con la reconstrucción independiente de último escritor, mayoría, empate y altura propia: 328 descartes por máscara, 3 empates y 321 candidatos admitidos por procedencia/identidad. Las 98.841 escrituras Melodia son un registro separado, no se concedió a esa etapa propiedad de ataques.

Resultado reproducido: stock → propuesta **413/1084/1292 → 416/1081/1289** en altura e inicio, **228/1269/1477 → 229/1268/1476** en nota completa MIDI (TP/FP/FN). Cinco movimientos, sin perder identidades correctas previas. Artefacto de replay `bff78743ef8db5117b7a5bb51b98c7bbe55feb5f4958441440cba73192d294c1`. Es compatibilidad con el resultado anterior en dos temas del mismo productor, **no** nueva reserva electrónica ni prueba que habilite la corrección. Audio, MIDI y matrices se mantienen privados.

### GOOD-SOUNDS-ACOUSTIC-68 · PASS diagnóstico externo; activación BLOCKED

[Good-sounds, MTG/UPF, Zenodo 4588740](https://zenodo.org/records/4588740): usé los registros de flauta, clarinete y trompeta de tres intérpretes con marcas manuales de inicio, comienzo de release y offset final. En la descripción se declara CC BY-NC 4.0 aunque el campo de Zenodo indica BY; se aplicó para esta investigación la condición más restrictiva y no se publica material fuente. Las entradas de bajo y violonchelo no tienen pares manuales completos de inicio y final en los metadatos: no se sustituyeron por notas supuestas. No es un banco electrónico ni independencia confirmada del entrenamiento.

Se fijaron seis notas no usadas como referencia del corpus, por cuantiles de ID de cada instrumento con marcas y audio completo, antes de inferir. Se verificaron los MD5 de las tablas y CRC de los 18 WAV obtenidos por rangos. Se conservaron las marcas de muestra y el campo semitone original; el contrato de evaluación deriva la altura de nombre+octava científica (C4=MIDI60, en esta muestra equivalente a semitone+12) y la corrobora con periodicidad y picos del espectro. **16/18** admitidas (5/6/5), dos abstenciones por falta de corroboración. PCM mono 48 kHz, sin ediciones temporales. Referencia congelada `1769660c8b34419c3a6ebcff0e572a6cfda47001a5a146bdcb218bf2d025232e`.

Con la traza real de Codex, la reconstrucción independiente coincidió en todos los propietarios utilizables. En las 16 tomas originales hubo 8 candidatos con procedencia en 7 tomas; 4 alturas originales fuera de 31–84. No se movió ninguna nota, ni en seco ni con el eco controlado. Las razones de rechazo se contabilizan por candidato y nota propuesta, no por grabación: en seco 8 fuera de ventana/rango, 1 propietario no correspondiente y 1 evidencia acústica insuficiente. Resultado stock y proponente iguales contra marcas acústicas del corpus: **7/15/9** altura+inicio y **3/19/13** nota completa (TP/FP/FN, ±50 ms ambos bordes); el marcador final es acústico, no MIDI Note Off. Contra el ataque de la fuente fija, el par con eco dio **8/16/8**; no se puntuó un final húmedo supuesto. Inferencia repetida byte a byte `58ed7effd2edd53dbef6205652fae673603c32a2e0c0eea76ac4ddec92a98512`. Una prueba de abstención en estas tres familias no mide eficacia en una mezcla electrónica.

### GOODSOUNDS-RELEASE-KNEE-68 · FAIL como estimador de release transferible

Hipótesis nueva, no es la regla de dos escalas: estimar el **comienzo manual de release** por quiebre de pendiente en la envolvente, con altura y ataque suministrados. Comparar RMS contra magnitud de cinco armónicos y contra esa magnitud con guarda de fase del fundamental, sin mirar la marca de release al ejecutar. Ventana Hann de 40 ms, paso 10 ms a 16 kHz, F0 local en 120 ms desde 160 ms postataque dentro de ±50 centésimas de la altura nominal. Ajuste lineal previo [−180,−35] ms y posterior [+25,+155] ms: pendiente previa [−28,40], posterior ≤−65 y caída de pendiente ≥70 dB/s, residual de cada ajuste ≤6 dB, energía previa ≥−32 dB de la amplitud de referencia. Se abstiene si aparecen candidatos distantes ≥80 % del mejor. La guarda exige resultante circular ≥0,90 tras detrendar fase previa. Parámetros congelados. Parejas: señal directa más una sola copia a +180 ms y amplitud 0,35, sin cambiar la excitación. En el procesado se usa la marca **seca** solo como objetivo de la excitación original, no como fin audible del eco.

| Evidencia | Seco: aciertos / errores / abstenciones | Eco: aciertos / errores / abstenciones |
|---|---:|---:|
| Pendiente RMS | 7/8/1 | 3/6/7 |
| Pendiente armónica | 5/10/1 | 3/9/4 |
| Armónicos con guarda de fase | 5/10/1 | 3/9/4 |

Tolerancia ±50 ms, 16 casos por condición. La guarda cambió un tiempo con eco sin mejorar la cuenta. Entre los pares en que ambas versiones devolvieron una estimación, el desplazamiento mediano fue +141 ms (RMS, 9 pares), +189 ms (armónicos, 12) y +199 ms (armónicos+fase, 12). No adoptar: dirección y cobertura varían y el eco puede dominar el quiebre. No usar ninguna de estas cifras para corregir todos los finales, ni confundir inicio de release, fin audible o MIDI Note Off. Replay `0f46bb4fd4e12b47e7e3b2490dad715b6adc6fed3b2b041e83eaf1459a5a35d8`.

### GOOD-SOUNDS-LEVEL-68 · PASS contraste causal; calibración BLOCKED

Mismas 16 tomas sin eco, solo ganancia 1→¼ exacta con recuperación inversa de cada muestra; mismas anotaciones del evento de origen. Se conservaron exactamente las salidas completas de **10/16** tomas y 15 eventos exactos en común. Basic Pitch pasó de **7/15/9 a 8/17/8** en inicio y de **3/19/13 a 4/21/12** completos acústicos (TP/FP/FN); el proponente no movió notas a ningún nivel. Más TP y más FP no respaldan una normalización global. Muestra pequeña, tres intérpretes y sin prueba de generalización entre grabaciones comerciales; no ajustar ni publicar confianza. Replay `b10f1dfaa73f04b9d67f716e89a95e3557c565c1eb74b78130883a18a631b288`.

### GOODSOUNDS-DETTATO-68 · PASS contraste acotado, no selección

Primera y última toma admitida por cada familia, seleccionadas por orden de entrada: 6 WAV secos idénticos entre motores. Inicio y final acústico anotados, altura exacta y ±50 ms. Dettato tonal 2.0.1 obtuvo **4/1/2** en inicio y **0/5/6** completos; Basic Pitch, en esas mismas seis tomas, **3/5/3** y **0/8/6**. Tres ataques compartidos, uno exclusivo de Dettato en registro agudo fuera de la banda del proponente, y dos omitidos por ambos. Ningún motor aportó una nota completa en ese subconjunto. v2.77 **SKIPPED**: no hay tempo de proyecto para estas tomas aisladas. Los cuatro emparejamientos de Dettato emitieron programas numéricos 11, 71, 10 y 56; no son cuatro verificaciones de identidad instrumental. Repetición exacta `0dd401fd9e4f0a611cb642fbb3a732b1f8ebc9cee621e05e9def37d8fe0bb3f6`; 31–52 s por toma en primera pasada y ~1690 MiB CPU. Sin regla de recuperación aprobada.

Como control de la intervención de eco, su inverso con retardo y ganancia **ya conocidos** recuperó las tomas directas con error máximo absoluto 3,45×10⁻⁸ en float: `4d82734674508457341e6f2246b1d58095b4d00b2daaa582d7581faa23ad8679`. No es cancelación de reverberación desconocida. Las marcas originales de inicio de release y fin están separadas por 177–408 ms (mediana 277 ms). En 7 ataques secos acertados de Basic Pitch, 3 fines fueron tempranos, 3 dentro de ±50 ms y 1 tardío: no extrapolar la prolongación observada en Neon Skyline a todo el audio.

## Fase 10: matriz de coincidencia musical y casos sin detectar

**ENGINE-IDENTITY-69 · PASS diagnóstico; fusión y selección BLOCKED.** Nueva hipótesis sobre **salidas stock ya verificadas**, sin repetir inferencia ni ajustar en reserva: los aciertos exclusivos de un motor no se distribuyen igual en dos cadenas. Se analizaron la mezcla nativa y bajo aislado de Neon Skyline, y cuatro recortes fijados de Maldito / Good Times de mshoxxDB. No se agrupa bajo aislado con la mezcla porque repite las mismas 84 notas. Por motor se emparejan notas 1:1, altura exacta, inicio ±50 ms y final MIDI ±máx(50 ms, 20 % del gate). Se conserva la exclusión original de bordes de mshoxxDB; se cotejan los TP/FP/FN de cada motor con los recuentos archivados y `mir_eval 0.8.2`. Para asociación ambigua se conserva el recuento pero no se promociona su identidad.

| Banco y métrica | Solo BP | Solo Dettato | Solo v2.77 | BP+Dettato | BP+v2.77 | Dettato+v2.77 | Los 3 | Ninguno |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Neon mezcla, inicio (123) | 0 | 27 | 0 | 72 | 0 | 0 | 16 | 8 |
| Neon mezcla, completa (123) | 0 | 71 | 0 | 25 | 0 | 3 | 5 | 19 |
| Neon bajo, inicio (84) | 1 | 21 | 0 | 51 | 0 | 0 | 0 | 11 |
| Neon bajo, completa (84) | 1 | 61 | 0 | 0 | 0 | 0 | 0 | 22 |
| mshoxxDB, inicio (1.705) | 32 | 277 | 71 | 223 | 21 | 60 | 137 | 884 |
| mshoxxDB, completa (1.705) | 26 | 316 | 59 | 120 | 7 | 43 | 75 | 1.059 |

En Neon mezcla las 71 completas exclusivas de Dettato contienen 64 gates <250 ms y 60 notas de bajo por el rol de la sesión. En las mismas etiquetas acierta 73/92 gates <250 ms y 31/31 más largos. Eso localiza el aporte observado y los fallos, pero el registro, el rol, la duración y la repetición están correlacionados con ese patrón y el mismo sintetizador. No explica por sí solo un efecto causal ni certifica una nueva composición. En mshoxxDB hay 33 asignaciones de referencia potencialmente ambiguas para inicio y 2 para completa. Las completas aportadas por los otros motores donde falla Dettato no autorizan aceptar automáticamente esas salidas.

**Salidas sin correspondencia con el MIDI.** Tras emparejar cada motor, se enlazan únicamente salidas de motores distintos, con misma altura e inicio a ≤50 ms y, para completa, ambos límites a ≤50 ms. Solo se cuentan como grupos los componentes mutuamente compatibles con una salida por motor; se apartan cadenas ambiguas. En las notas completas de mshoxxDB, grupos exclusivos BP/Dettato/v2.77 **932/1.016/1.083**; pares BP+Dettato/BP+v2.77/Dettato+v2.77 **214/54/140**; compartidos por los tres **45**; abstención por asociación ambigua **24 salidas por motor**. No significan errores acústicos confirmados si la referencia MIDI difiere del sonido. En Neon mezcla: 110/11/119 grupos completos exclusivos, 6 BP+v2.77 y 0 triples. Una unión heredaría muchas salidas sin referencia; la matriz no emite notas.

Replay sin nueva inferencia `1559d4ba5b144ba8bbf9818882fd14d1824d1a6286cfe1276f857f3fc51c52d6`; plan `849577ecdef604f614994a5e07378bf8150fe4c6c93a729b95265ed909f0d178`. [Vibez GPL-3.0-or-later](https://github.com/alexanderwanyoike/vibez/blob/1d2c708ffedfbe03256e1cc9003c57be417cdfcd/assets/demo.vibez) y [mshoxxDB CC BY-NC-SA 4.0](https://github.com/mic-tae/mshoxxdb); no se publican las notas, archivos ni pesos.

### FMP2-FVS1-WHOLE-PCM-69 · PASS de referencia numérica, no acústica

Después de verificar el orden histórico de FMP2, se probó una nota completa con rampas cúbicas confinadas a los dos tramos de FVS1, continuidad de fase sintética y armónicos 13–16 intactos antes del techo global. Dos implementaciones reprodujeron 448.000 muestras en catorce vectores, incluyendo rechazo por identidad, cadena, vínculo SHA, velocidad, altura o gate. Si el nivel obliga a bajar el techo, ese factor se aplica a toda la onda. [Contrato y vectores para Codex](SCIENTIFIC-TRANSFER-CONTRACTS.md#fmp2-fvs1-whole-pcm-69--pass-numérico-fidelidad-acústica-e-integración-blocked). No se tocó el renderer de Codex, no se cambió ningún vector histórico, y no se validó todavía con una voz FM independiente ni con hardware.

## Fase 10: Farbro en LMMS, validación independiente de Neon

**LMMS-FARBRO-70 · PASS como diagnóstico reproducible en WAV congelado; FAIL para generalizar ≥95 %.** Hipótesis: el rendimiento de Dettato observado en Neon se conserva al pasar de su sintetizador sustractivo único a otra producción humana con sintetizadores, mezcla y percusión distintos. No se modificó ningún motor ni se ajustó el banco después de inferir.

- **Fuente:** [Farbro, Tectonic, proyecto original en LMMS 1.2.2](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Farbro-Tectonic.mmpz), [licencia del proyecto: CC BY según inventario original](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). Es una producción de autor renderizada localmente, no una captura comercial. LMMS 1.2.2 AppImage Linux, Qt offscreen, float estéreo a 44,1 kHz, oversampling 1, con el directorio de recursos de LMMS como directorio de trabajo. Hay avisos sobre rutas de onda de usuario vacías para osciladores de formas internas y bibliotecas Carla no instaladas; no se sustituyeron muestras o presets. No republicar audio, proyecto, notas ni dependencias. Se desconoce el solapamiento con entrenamiento.
- **Entrada congelada antes de inferir:** compases 9–16 (índices 8:16), 13,714 s, 140 BPM nativo, pico flotante 1,43319 sin recorte ni ganancia global; percusión presente en el WAV y excluida como referente tonal. 190 órdenes de nota se cruzan con la ventana; 174 puntúan después de bordes fijos (ataques entre 0,5 s y duración−0,5 s, finales hasta duración−0,1 s). Identidad por pista y evento del proyecto. Se conserva la afinación central `69 + key − baseNote` de [NotePlayHandle](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/src/core/NotePlayHandle.cpp), sin corregir la referencia con salidas. Las 174 notas puntúan el mismo gate programado de 223,214 ms. En renders solistas, el pico espectral central dominante coincide con la nota nominal en **183/188** ventanas legibles (±45 cents); no se alteraron las cinco restantes. Este control no es una anotación de fundamental ni mide finales audibles.
- **Puntuación:** asignación uno a uno de máxima cardinalidad, altura entera exacta, tolerancia de ataque 50 ms y de final `max(50 ms, 20 % del gate)`, verificación independiente con mir_eval. BP Python 0.4.0/ONNX 1.20.1 y Dettato 2.0.1 reciben mono por media estéreo y sus tasas de entrada respectivas (22.050 y 16.000 Hz); v2.77 conserva estéreo y recibe 16.000 Hz/140 BPM. Offline durante inferencia, en CPU. TP/FP/FN y F1 de nota contra el gate, no finales acústicos:

| Motor | Altura e inicio TP/FP/FN · F1 | Nota completa TP/FP/FN · F1 | CPU misma prueba / RSS aprox. |
|---|---:|---:|---:|
| Dettato | 144/16/30 · 86,23 % | 144/16/30 · 86,23 % | 75,55 s / 1.618 MiB |
| Basic Pitch | 143/20/31 · 84,87 % | 104/59/70 · 61,72 % | 0,46 s / 261 MiB |
| v2.77 | 41/33/133 · 33,06 % | 13/61/161 · 10,48 % | 14,67 s / 403 MiB |

Los 144 aciertos de ataque de Dettato pasan también el criterio de final de gate. En BP hay 18 finales tardíos y 21 prematuros en 143 aciertos de ataque (>50 ms), sin dirección global justificable. Los exclusivos de nota completa son **60 Dettato, 18 BP, 0 v2.77**; quedan **9 omitidos por todos**. Los 18 exclusivos de BP pertenecen a la pista Bell 2, que es un sintetizador, no prueba de detección de una campana física. Las pistas y los motores se complementan en este WAV, sin regla de adopción ni licencia para unir sus salidas.

**Integridad:** commit LMMS `94363be152f526edba4e884264d891f1361cf54b`, blob del proyecto `c639401e308bbe918653d066cec6fdab984bb698`, AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`, manifiesto `6456a602653d95a241752b0e519c090cbebf6296d6d745321f6a9ae9eab483e2`, WAV `61b06a2e779b2627e8b6e6e45552e19b87af5f4603299d9dac1868cf79277bf8`. Dos inferencias sobre el WAV congelado reprodujeron las salidas exactas de cada motor. Informe agregado SHA-256 `6dd6e5a86918c55be5eef78dfa97e82f7d4a47cb03768dbf4aae9b5f5233274f`. Los controles solistas no se usaron para ajustar puntuación. Un render independiente no fue idéntico muestra por muestra: residuo RMS relativo −43,55 dB en la ventana, sin atribuir causa.

**Límites y abstención:** no extrapolar desde un productor, un recorte, duraciones uniformes o esta licencia a música grabada real, ni inferir precisión instrumental, final audible, gating para releases largos o probabilidad de acierto. Ningún algoritmo cambia; `BLOCKED_FOR_SELECTION` y `confidence:null` se conservan.

**Control de segundo render.** Se congeló una segunda ejecución nativa de la misma sesión, sin cambiar referencias: manifiesto `62cf0b64e55a614fea1729578748bfba140f3c14066ce3f5924c4310d5027b47`, agregado `a68a5fa250ee789172d1bb1e761e6efb2d686a31dd724dea2ec191b425afb4e6`. Dettato y v2.77 conservaron todos los recuentos y las identidades válidas; los tres mantuvieron las identidades de ataque. BP ganó dos identidades completas sin perder ninguna (106/57/68, 62,91 %). En ninguno de los tres fueron idénticos todos los eventos crudos entre renders. Este control no es otro productor ni se cuenta como segunda composición.

## Fase 10: qué parte del final de nota depende de la cadena

**LMMS-POPSIP-GATE-LEAVEOUT-71 · PASS causal en una pista; FAIL como estimador general del final.** Hipótesis: el final de la contribución de una nota puede separarse del cierre del sintetizador midiendo qué cambia al retirar ese único gate de la sesión. En [Electric Dancer, Popsip](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Popsip-Electric%20Dancer.mmpz), [inventario de licencias](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT) CC BY-NC (sin versión indicada), se usó solo el bajo BitInvader, no la mezcla original ni las voces Zyn. El mismo proyecto se renderizó en LMMS 1.2.2, 44,1 kHz float estéreo y oversampling 1. Ocho gates centrales preseleccionados (dos por 120, 240, 360 y 480 ms, incluidas repeticiones de altura), cada uno retirado por separado sin tocar el resto. Controles de rerender y señal antes del gate: diferencia PCM cero en las ventanas analizadas en las tres condiciones.

**Método:** restar render sin ese gate del render con todos los gates; observar la energía de la diferencia PCM en RMS estéreo con ventana 20 ms y paso 10 ms. Se mide el último cruce por debajo de −30/−35/−40 dB relativos al máximo de la diferencia, con ≥60 ms de contexto posterior más guardas. Abstenerse con desacuerdo superior a 50 ms, efecto por debajo de 10⁻⁴ de amplitud RMS, contorno abierto al final, o residuo de rerender o previo superior al 0,1 % del pico. Es una medición contrafactual del **aporte de la nota en esa cadena**, que puede incluir interacciones con efectos no lineales. No aproxima por sí sola el umbral auditivo ni separa fase, release del oscilador y cola de efectos en una toma comercial.

| Condición nativa | Final operativo frente al cierre del gate | Conclusión |
|---|---|---|
| Todas las inserciones desactivadas; ADSR y ruteo intactos | 8/8 a +10 ms en las tres rejillas de RMS | Resolución de esta medición, no desplazamiento universal |
| Solo desactivado Calf Reverb en la pista Bass It Up | 8/8 acotadas entre +40 y +60 ms | Persiste una contribución de la cadena |
| Cadena original de bajo | 0/8 límites estables; todos exceden el límite por lo menos a −35 dB | Abstenerse; no etiquetar la reverberación como sustain ni Note Off |

**Efecto sobre transcripción:** al desactivar únicamente esa reverberación, BP pasó de 32/6/12 a 33/13/11 en altura/inicio y de 15/23/29 a 11/35/33 en nota completa contra el gate. Al desactivar todas las inserciones registró 36/5/8 y 16/25/28. Quitar reverberación mejoró la posibilidad de acotar una cola en esta pista, **no** garantiza mejorar reconocimiento ni programación temporal. Se conservan las predicciones y la calibración bloqueada.

**Reproducción:** informe SHA-256 cadena original `3a7024140a31deeb8c307ccbf1c39ad4f86b878e3593ed1a98b68dda3bb991c6`; sin todas las inserciones `4cf6f0a3626a2a9dabed0291d902539f4bf0f56c423fb181b54a350e9e89fc33`; sin solo la reverberación `62e94cbc2ee2a1fead074f9a1772078368c399f19f0312cdc032a5c907207967`. Reejecución del medidor idéntica en las tres condiciones. BP 0.4.0/ONNX 1.20.1, mismos gates 125 BPM; sus predicciones se reprodujeron exactamente en cada WAV congelado. No se modificó el proyecto fuente ni se publican renders, MIDI o presets. No transferir como corrección de final.

## Fase 10: dos capas de bajo y percusión en Popsip

**LMMS-POPSIP-LAYER-71 · PASS como diagnóstico causal; generalización ≥95 % FAIL en mezcla.** Nuevos datos frente a Farbro: otra autoría, otro sonido, cuatro duraciones y tres alturas graves. En el proyecto original de Popsip, la base de BitInvader y la del subgrave TripleOscillator difieren: el único oscilador activo del subgrave está dos octavas por debajo de su propia nota base. Aplicada esa configuración nativa, ambas capas ordenan **exactamente las mismas alturas y gates**. Cada identidad tonal se puntúa una vez. La coincidencia del pico dominante alrededor del centro con la altura nominal se comprobó en las 44 notas evaluadas de **cada** capa (±45 cents), sin ajustar alturas con un motor.

**Fuentes y protocolo:** LMMS 1.2.2 en commit `94363be152f526edba4e884264d891f1361cf54b`, [sesión Popsip](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/Popsip-Electric%20Dancer.mmpz), [licencia CC BY-NC según inventario de la distribución](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). Se silenciaron las demás pistas al renderizar los solos, sin alterar sus notas, posiciones, ganancia ni efectos activos. Bombo y clap se renderizaron juntos para la condición de percusión. Se comprobó señal con subida de energía en los 32 golpes esperados del bombo solista; el cargador Zyn mostró aviso XML incluso con Zyn silenciado, por lo que no se certifica el estado exacto del preset. Las combinaciones son sumas posrender en 44,1 kHz float estéreo, no la mezcla original ni simulación exacta de su máster no lineal. La suma no se limitó ni normalizó (pico 1,548 con percusión). Región fija 32,64–48,00 s a 125 BPM. Se puntuaron 44/47 gates compartidos: 22 de 120, 8 de 240, 10 de 360 y 4 de 480 ms. El reataque con automatización de afinación se mantuvo fuera por guarda predefinida; no se reescribió. Referencia de cierre programado, no borde acústico con efectos.

**Entrada** idéntica por condición para los motores; **salida** de notas stock, altura exacta, asignación uno a uno intercotejada con mir_eval, ±50 ms de inicio y final `max(50 ms, 20 % del gate)`. Basic Pitch 0.4.0/ONNX 1.20.1 mono 22.050 Hz; Dettato 2.0.1 mono 16 kHz; v2.77 estéreo 16 kHz/125 BPM. Offline CPU, sin ajustar el umbral. Cifras **TP/FP/FN**, previo a cualquier fusión:

| Condición | Dettato: inicio / completa | BP: inicio / completa | v2.77: inicio / completa |
|---|---:|---:|---:|
| Bajo nativo solo | 44/0/0 · 44/0/0 | 32/6/12 · 15/23/29 | 0/88/44 · 0/88/44 |
| Bajo + subgrave | 44/7/0 · 44/7/0 | 30/3/14 · 12/21/32 | 0/89/44 · 0/89/44 |
| Bajo + subgrave + percusión | 44/13/0 · 32/25/12 | 13/20/31 · 3/30/41 | 0/86/44 · 0/86/44 |
| Subgrave solo | SKIPPED | 6/9/38 · 3/12/41 | 0/0/44 · 0/0/44 |
| Percusión sola, cero referencias tonales | SKIPPED | 0 eventos de altura | 1 evento de altura |

Al añadir percusión Dettato conservó todas las identidades de inicio, pero perdió 12 completas: los 12 finales problemáticos fueron prematuros en más de 50 ms, y todos los gates de 480 ms fallaron el criterio completo. El F1 completo pasa **100,00 % → 92,63 % → 63,37 %**. En la última condición ganó 29 completas exclusivas, tres compartidas con BP, ninguna exclusiva de BP/v2.77 y 12 omitidas por los tres. En ese render el bajo aislado es un control de 44 notas, **no** un 100 % del producto ni de la canción. Dettato ~86–88 s y 1,6 GiB RSS por 15,36 s de audio; BP <0,5 s y ~270 MiB; v2.77 ~8–11 s y ~430 MiB. No se diagnostica identificación instrumental a partir de la etiqueta predicha.

**Control de ganancia.** Aumentar solo el bajo ×1,94933 (+5,798 dB), para igualar RMS a bajo + subgrave y sin recorte, conservó en BP todas las identidades puntuadas y sus recuentos en ambas métricas, aunque no los tiempos exactos. Así, ese incremento escalar no basta para reproducir los efectos de la capa. No aísla forma, dinámica y fase por separado. Sin propuesta de normalización.

**BP-ONSET-OWNER congelado.** En seis WAV (las tres condiciones con bajo, sin efectos, sin reverberación y con ganancia RMS emparejada), la traza reconstruida coincide con último escritor/mayoría por celda: 51 candidatos enmascarados, dos empates y 49 candidatos con mismo propietario de altura. Cero cambios. Ocho gates de altura 29 por condición quedan fuera de la banda 31–84; el tiempo, propietarios, reataques o evidencia insuficiente también limitan cobertura. Informe SHA-256 `5b99e4ad122c5a5fd26679c0257a9de387c03e0cb00530d8fc499894fbed76a8`. No ampliar banda ni activar la corrección.

**Integridad:** blob fuente `1c935dbe1264073b6a6acf4ca61e7041ba64a9e8`; control de altura `c31b6b429c041e1b1218e2cf3c595f8a8e23edfb7c9f9c1707828f782691264f`; manifiestos bajos `99bea6e6033ecb80e41f61e2a6ae92099957570c3c2d3d2b1d58d935ca92575b`, `238bc126a2d017fbebb1cd7dfaf3e613cf5e30481c7f010652a0f902514a1dd1`, `696d6eea18a46e27e4d06d61a34d6c7811f5be70b86417766621e2f9f0c57f59`; control de ganancia `24f2ba0ab4ae5b1f8f22f11fb436158c7ac44482f4c63ef214b5be36ec5bbd41`; agregado `7d47e65a7e8b38f67c8566d970567ffa847b3b46b1e5f06b3a52db90e85556ad`. Son pruebas de una producción y una cadena renderizadas, sin afirmaciones sobre grabación comercial ni generalización instrumental. No incorporar unión, ajuste de finales, probabilidades ni selección. `BLOCKED_FOR_SELECTION` y `confidence:null` intactos.

**Replay verificado:** las 13 inferencias ejecutadas se repitieron sobre sus WAV congelados y conservaron exactamente los eventos, las identidades y el informe agregado SHA-256 indicado. El tiempo y la memoria se registran aparte.

## Fase 10: finales censurados y fragmentación en NSynth

**NSYNTH-EDGE-72 · PASS como diagnóstico; atribución automática del final FAIL.** Fuente: [Google Magenta, NSynth Test](https://magenta.withgoogle.com/datasets/nsynth), CC BY 4.0, notas monofónicas renderizadas desde librerías de instrumentos registrados como electrónicos. No se conoce hardware exacto ni solapamiento con entrenamiento de los motores. El protocolo publicó una orden sostenida de 3 s y 1 s posterior; la orden no es una anotación de inicio audible, comienzo de release ni final percibido. Se conservaron las alturas y duraciones nominales. Cuatro muestras por grupo de metadatos: caída rápida, cola larga y sin ninguna de esas etiquetas; selección determinista por instrumentos y extremos/cuantiles de registro a v75/100, sin elegir por resultados. Los cuatro ejemplos de cola larga proceden del mismo órgano, no de cuatro cadenas.

En la señal original a 16 kHz, dos ventanas de 120 ms, a partir de 3,76 y 3,88 s, cruzaron nivel relativo ≥−40 dB, autocorrelación ≥0,58 alrededor del periodo nominal (±3,5 %) y ≥65 % de energía en las seis primeras regiones armónicas. Los cuatro ejemplos con cola larga conservan **periodicidad compatible cerca del borde**, sin final acústico verificable. Cinco quedan bajo −50 dB de pico RMS a partir de 2,8 s, pese a que la orden seguía activa hasta 3 s; tres son indeterminados. La regla no identifica fundamental ni propietario: en seis controles sintéticos rechazó silencio, ruido y clic, pero admitió **la sustitución por la octava superior y un zumbido de 50 Hz**. Por tanto, no usarla para confirmar una nota en mezcla ni inferir Note Off.

**Basic Pitch con el mismo frente de onda.** Prefijo digital fijo de 0,5 s en ambas condiciones, única intervención: uno más de silencio al final en la segunda. Sin escalado, resample polyphase 16 kHz→22.050 Hz, stock Python 0.4.0/ONNX 1.20.1. Las 12 parejas conservan los mismos TP/FP/FN de inicio **10/60/2** (±50 ms), y de fin programado **0/70/12** (criterio estricto ±50 ms) o **1/69/11** (tolerancia relativa del 20 %, aquí ±600 ms). El cero añadido no recupera ningún final. Cambian los tiempos crudos en cuatro clips (8/12 idénticos): precisamente los cuatro clips con cola larga no identificada. En estos cuatro casos una orden de órgano generó entre **3 y 13 fragmentos de la altura nominal**. Las ventanas son notas aisladas, no polifonía. Repeticiones exactas sobre WAV congelado. No aplicar padding como corrección ni evaluar contra finales supuestos; v2.77 **SKIPPED** por falta de tempo de referencia para su interfaz.

**BP-FRAGMENT-ATTRIBUTION-72 · PASS diagnóstico; retirar Melodia FAIL; retirar inferencia de ataques PROMETEDOR, integración BLOCKED.** Cambiar únicamente un conmutador del decodificador sobre las mismas activaciones permite atribuir causas. En NSynth 12, los cuatro clips de órgano generaron 29 fragmentos nominales: **28 en la etapa de ataques y uno en Melodia**. Quitar Melodia redujo el total emitido 70→58, pero perdió un ataque correcto y no recuperó fines. En Farbro perdió tres ataques correctos; en cuatro ventanas mshoxxDB perdió seis identidades de inicio, ganó una y perdió dos completas. No desactivarlo de forma global.

Sin inferencia de ataques desde activaciones de nota (ataques neuronales originales y Melodia intactos): en NSynth 12, 70→60 salidas con los mismos diez ataques correctos y sin notas completas contra ±50 ms. En 8 notas de instrumentos electrónicos **distintos**, congeladas antes de probar el conmutador y sin cambios de umbral, los ataques pasan de 6/34/2 a **6/30/2**, conservando las seis identidades; las notas completas pasan de 0/40/8 a **2/34/6** con ±50 ms de fin programado. Farbro conservó sus identidades y métricas; las cuatro ventanas archivadas de mshoxxDB conservaron sus identidades y perdieron solo una salida falsa. Esto sugiere un experimento acotado, no una recomendación de producto: faltan composiciones de reserva de otros productores con buen ground truth de duración y verificación sobre notas débiles/reataques. El resultado no reconstruye lo que no se oyó.

**Integridad:** archivo oficial SHA-256 `0f9ba5d62beba9ec4612f918d19f5e87a681822f1c566124f05fe8b27a51934c`, MD5 verificado con cabecera Google, manifiesto 12 `e5e784161cf5867e4125d4133341b416d365960dc8083ff1c488aa3cf3900e9a`, manifiesto 8 `8e5644ca18507b1b8600aee5000192ecafb2c1f7cb117efff278e048ea383b49`, test espectral `aba42ad5e6c396058d869dbe9ad8455e2a09a19de92bac27d02371bec3209290`, controles `fbd0575696010b5adcf75c2a45a2e5c35dbdd5353d51a88cbc1f3ea350df7e1b`, Basic Pitch agregado `08defd760344f92771214f19cf271559bf3caeedc14ab2b9774f496b8c6da1c4`, etapa `533b71863b313eaabb9f487837bffb54ba6e0a267713be7ae98a045d2bae1c85`, otros instrumentos `292d16bca3f23902bb961dbf67282bcb9ef2f0ad24a7aa9db9c2ee1555254a78`, Farbro `d40b5fc6b42cd22cf5942d4568d36235bbbdf4e496c45e1cd853480242dd664f`, mshoxxDB `c3864443154dd90cf6aea5ab5126df6910893d9edaaee1fa1d4e6148139cca03`. Independencia del segundo grupo no se presume fuera del corpus; sin activación, `confidence:null` y `BLOCKED_FOR_SELECTION`. No se comparte audio ni pesos.

**Dettato en seis casos prefijados de las mismas condiciones.** El conteo de altura/inicio 6/2/0 y de nota completa 2/6/4 (tanto ±50 como ±600 ms) fue igual con y sin padding. Solo tres pares de salidas fueron idénticos: en los dos ejemplos de caída rápida, sin añadir señal, los finales se desplazaron **+1.259,2 y +1.719,7 ms**; ambos quedaron más allá del WAV extendido. El otro cambio fue +19,794 ms en un órgano. Queda verificado que el reparador de evidencia produce los dos finales fuera de rango y que el adaptador/exportador de Codex los acepta en un caso reproducible con stub. Esto impide tratar el final crudo como una medida fiable; ver [protección y vector](SCIENTIFIC-TRANSFER-CONTRACTS.md#raw-end-outside-audio-72--fail-de-la-ruta-de-exportación-protección-pendiente). Dos pasadas idénticas, agregado SHA-256 `21febf7cfa74d1f02711e2217dfae4766dd43fdb7d8a26bfe84f389401d5565a`. Dettato 2.0.1 CPU, ~37–48 s por clip de 4,5/5,5 s en estas ejecuciones simultáneas, ~1.690 MiB RSS. El guardarraíl de exportación sigue pendiente; no hay cambio de motor o firmware.

## Prueba EGSet12: reataques y nivel (corte 73)

**Estados:** PASS de reproducción numérica; FAIL de activación de BP-ONSET-OWNER y de desactivación global de `infer_onsets`; calibración `BLOCKED_FOR_SELECTION`. Diagnóstico de transferencia a **guitarra eléctrica real** (un intérprete, un amplificador, un micrófono); no certifica electrónica, no se presume separación del entrenamiento de todos los modelos. Fuente primaria [EGSet12 v1](https://zenodo.org/records/11406378), Pedroza, Abreu, Corey y Roman, CC BY 4.0, [DAFx 2024](https://www.dafx.de/paper-archive/2024/papers/DAFx24_paper_99.pdf).

**Entrada y trazabilidad.** Las 12 parejas WAV/JAMS oficiales, comprobadas contra los MD5 del depositante, sin alterar sus etiquetas. 1.547 eventos de altura después de colapsar 20 unísonos exactamente coincidentes en altura/inicio/final (no se cambian tiempos ni se puntúa cuerda). 44 reataques de igual altura en la misma cuerda en la toma 04: separación ≤180 ms y final anterior a ±35 ms del siguiente ataque. Los WAV PCM24 a 48 kHz eran exactamente duplicados entre canales solo en 6/12. Se congeló antes de inferir el promedio de canales en float64, /2³¹, luego float32; ganancias 1 y 0,25 y remuestreo polifásico 147/320 para BP, 1/3 para evidencia acústica. No ecualización ni normalización. Plan SHA-256 `25efa0d32ef8afc642675e9b784627675fd6774967aff073a6c2f868ee5e552b`, aclaración preinferencia `51d5bbcd54a111916ad19eed4c0454ffe99aad98a8227bbc0b24d6f8af0c8521`.

**Método.** Basic Pitch 0.4.0 (Apache-2.0), ONNX Runtime 1.20.1 CPU, pesos `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`, parámetros stock 0,5/0,3/11, Melodia activo. Se comparte exactamente la misma activación dentro de cada par con/sin `infer_onsets`. Para OWNER se mantienen parámetros y política del head de Codex `db0a11f`, blobs trazador `feb5024db41ce31ca982695736d1dde708abdfb5` y proponente `d314b9ef35026e7abade11e54c3a5b564b554354`; se toma el mismo tensor, la misma posición stock y solo se mueve el inicio. Altura exacta, inicio ±50 ms, fin ±max(50 ms, 20 % de duración publicada), emparejamiento uno a uno y cardinalidad contrastada con mir_eval 0.8.2. JAMS es referencia publicada, no Note Off físico ni final audible certificado.

| Variante | Ganancia | TP/FP/FN ataque | TP/FP/FN completa | Identidades perdidas ataque/completa |
|---|---:|---:|---:|---:|
| Stock | 1 | 1188/372/359 | 866/694/681 | — |
| Sin inicios inferidos | 1 | 1189/366/358 | 869/686/678 | 0/0 |
| OWNER congelado | 1 | 1192/368/355 | 868/692/679 | 4/2 |
| Stock | 0,25 | 1187/402/360 | 859/730/688 | — |
| Sin inicios inferidos | 0,25 | 1189/396/358 | 863/722/684 | 1/0 |
| OWNER congelado | 0,25 | 1191/398/356 | 861/728/686 | 4/2 |

- **Identidad, no solo F1.** OWNER sube F1 de ataque 76,47→76,73 % y completo 55,75→55,87 % a nivel original. A ambos niveles adelanta indebidamente varios reataques de la toma 04 unos 116 ms. Tres de los cuatro ataques perdidos pertenecen a los reataques publicados; en dos grupos afectados un testigo independiente (paso alto 2 kHz, energía en 5 ms, prominencia 5 dB, separación 30 ms) muestra dos transitorios separados, compatibles con los dos ataques; no asigna pitch a cada transitorio y en otro grupo solo encontró uno. Otra pérdida de ambos niveles está en la toma 06. Se registran 154/148 descartes por máscara, 19/15 empates y 133/125 candidatos admisibles de OWNER; 11/10 movimientos. Melodia quedó separado.
- **Ablación de energía inferida.** La variante global no recuperó más de los 44 reataques clasificados (stock y variante: 19 ataques en ambos niveles). En la toma 02 a ×0,25 falta un ataque previamente correcto, no un mero cambio de emparejamiento: no queda propuesta de esa altura dentro de ±100 ms. El pico directo cae de 0,5034 a 0,4607 entre 1 y 0,25; la inferencia stock conserva el evento. Al modificar solo la ganancia, stock gana 18 y pierde 19 identidades de ataque, gana 19 y pierde 26 completas; ninguna de las 12 salidas crudas es idéntica. No usar niveles absolutos como confianza.
- **Reproducción.** Dos pasadas idénticas de cada comparación BP: SHA-256 ablation `a09a4d61f203d9d9b6fac1df38dd21581dbcb032fb5b125632d5888c90ffb970`; OWNER `7ac27f5d8025632435afa100e07199dd1fd8dbcc6bd55e63cbb46e5564c0f619`; resumen de identidades OWNER `c4366f0f603012a163219798a544587f9e851f9e781dc55145598bf657ec552e`; testigo post hoc `0bb1eeb6e840cae6a4ffb68999134b5aa3c092d8c8186f1c5b6a50d287718983`. ONNX + ambas decodificaciones: 0,32–0,64 s por ejecución de toma en la primera pasada, pico de proceso alrededor de 543 MiB hasta la toma 09 (ver registro completo), no extrapolar al equipo FM-1. Se mantienen los WAV, las anotaciones, el código de laboratorio y las salidas por nota fuera del repo.
- **Decisión.** No activar OWNER ni deshabilitar inicios inferidos globalmente. Si se estudia un veto de reataque, congelar una hipótesis explícita antes y comprobarla en otra cadena y sobre la reserva electrónica intacta, con conservación por identidad y no solo F1 total. No introducir cambios en el maestro ni en #119. La comparación completa con otros motores no forma parte de este resultado verificado.

## Trilithon: cortes reales de bajo en una edición techno (corte 74)

**PASS** diagnóstico reproducible de altura y cierre; **BLOCKED** como aval de fidelidad global, corrección de finales o calibración. [Saga Musix, *Trilithon*, Outline 2022](https://sagamusix.de/en/music/#t-trilithon): el autor ofrece tanto el proyecto Impulse Tracker como el FLAC publicado bajo [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). Solo investigación no comercial; aquí no se redistribuyen obra, muestras, proyecto, clips ni datos nota a nota. No es un render sintético compuesto para esta prueba, pero tampoco una grabación de un sintetizador físico verificado.

**Referencia congelada antes de ejecutar.** Proyecto IT SHA-256 `3e15f98b696d44460c81c49cf42a7177a6e0e289e1b7ca91dbebe3902e7aa78a`, ZIP del autor `e2f7841b83054bfcd30f402354e4b60a38b6557fe9356ce2143615fbe57b06e1`, FLAC `47dfe26bcdbc1d1067be10d07cbe8d7938a8cb7ad1d2850e1800a68f8f27b0c9`. libopenmpt 0.7.13 CPU generó reloj de filas con pasos de 1 ms y audio estéreo float32 a 48 kHz; tempo 130, 6 ticks/fila. Se usó el orden 2 (8,768–16,152 s, más 500 ms de contexto a cada lado). Tres canales de bajo disparan simultáneamente la misma fundamental; se puntúa **una** identidad por ataque. Las 32 fundamentales del orden, MIDI 29–34, se corroboraron en las tres capas aisladas con análisis espectral (máximo 28,22 cents de error de rejilla). Esa relación entre altura del tracker y altura acústica es específica de esas muestras, no una regla de transposición. La edición FLAC y el render nativo son distintos: ocho ventanas dan correlación 0,9901–0,9984 y desfase absoluto inferior a 0,41 ms. El control causal bajo+bombo nativo coincide con la suma de las pistas a −155 dB de residuo; no es una mezcla alternativa del máster. Manifiesto `9ff59c0bcc5b4e870c62dde6a7d48a028013b9c1794008234041eb72bbaefc42`, extracción de filas `486f7cdf82e54efcd1c77618323fa850044d9c02eaf4cce38567988d22ff4661`, alineación `41988172956bfb2cc83290bc767e99321ac7b2f266e02696ff033fb766c85f5e`.

| Entrada | Motor | Ataques de bajo acertados/32 | Otras propuestas dentro de ventana |
|---|---|---:|---:|
| Bajo nativo solo | Basic Pitch ONNX 0.4.0 | 24 | 14 |
| Bajo + bombo nativos | Basic Pitch | 23 | 14 |
| FLAC publicado | Basic Pitch | 17 | 41 |
| Bajo nativo solo | v2.77 | 0 | 62 |
| Bajo + bombo nativos | v2.77 | 0 | 62 |
| FLAC publicado | v2.77 | 0 | 16 |

Ataques ±50 ms, altura exacta, cardinalidad uno a uno contrastada con mir_eval 0.8.2. En la edición publicada “otras propuestas” pueden ser instrumentos sin etiquetar: **no se tratan como falsos positivos globales**, ni se calcula F1 para toda la mezcla. El patrón repite varias alturas y pertenece a un solo autor. No usarlo para certificar el 95 %. Todos los resultados de esta tabla tienen dos salidas iguales; Dettato se registra por separado cuando estén completas sus dos pasadas.

**Por qué medir los finales aparte.** El tracker contiene 23 cortes explícitos simultáneos `^^^` (Note Cut; [no es Note Off](https://wiki.openmpt.org/Manual%3A_Patterns)), con nueve comandos de final desconocidos. La energía RMS en el bajo aislado a 25–45 ms después del corte cae al menos 100,9 dB con respecto a antes del corte en los 23 (hay piso numérico). Entre los 19 ataques stock correctamente emparejados que tienen corte, solo **2** finales se sitúan a ±50 ms del comando y **17** se retrasan, mediana +100,45 ms; en los 17 tardíos la salida de activación de la altura sigue ≥0,3 en al menos dos frames del intervalo postcorte, antes del siguiente disparo. Con bombo: 3/19 dentro y 16 tardíos; con edición publicada: 3/16 dentro y 13 tardíos. No se asigna a un armónico o instrumento de la mezcla la causa del error. Comparación de tiempo `b1024221d29307bdeefb4db6d72b53e17344b0ead5551186bbae935e29eae176`; activación en silencio `3eb6a7247faf9e0b4916589e5a3929be8cacecf66b92624b8a60bc76ff5e01a6` repetida exacta. Este fallo no se soluciona extendiendo colas ni recortando globalmente; no se ha aprobado una corrección.

### Trilithon: réplica Dettato y control de contexto

- Dettato 2.0.1 CPU, revisión `097b0bd`, dos pasadas idénticas en cada entrada: **32/32 ataques del bajo** en solo, bajo+bombo y FLAC publicado, con 1, 1 y 37 propuestas adicionales en la ventana respectivamente. **23/23 cortes** dentro de ±50 ms en las tres condiciones; mediana −5,2 ms, −5,4 ms y −13,5 ms. Comparación de tiempo y hashes `fc57d9f6e721314e086cfa8c36d693ba92ef0a0dfc1018101939b99d2047d8b5`. Inferencia CPU ~62–69 s por 8,384 s; no es tiempo real. Hay un único patrón y las otras voces del FLAC no tienen referencia exhaustiva. La etiqueta GM80 aparece incluso en el bajo aislado; no inferir rol ni preset. El grupo del FLAC añade GM38, sin validar atribución nota a nota.
- La guardia de soporte temporal sigue justificada: en el control bajo+bombo se registra un final crudo 11,0 ms fuera del WAV; en el FLAC se registran dos, +6 y +1 ms. Están fuera del intervalo puntuado de ataques; no ocultarlos ni tratarlos como finales audibles o Note Off. No se atribuye aquí el origen a una etapa interna ni se modifica el exportador.
- **Control causal de Basic Pitch.** Al sustituir por ceros todo el audio posterior a corte+45 ms, sin cambiar el audio anterior ni el número de muestras, persisten **17/17 retrasos** previos del bajo aislado. Se conservaron los 19 ataques emparejados y aparecieron tres adicionales; 21 finales tardíos en esa intervención. La nota siguiente no es condición necesaria del fallo. Plan `27174f912cfddd6417e2f6ae6c12cc41da7ed6bb51df4020ac2c8f99479a267f`, doble réplica `1006dc919c844f86f8eabcd90bf32b234f9f85de3bbf052bfedd7ee759800d0d`. Este control no es una corrección.
- BP-ONSET-OWNER exacto head `db0a11f` propone **cero movimientos** en las cuatro condiciones, con 15/13/26/0 candidatos de máscara y dos empates en publicada; dos referencias de bajo quedan por debajo del mínimo de altura. SHA `c37f75f8a637685bb5d32508b559103c81db407d7832698653f8677a990ea155`, dos réplicas idénticas. No generalizar la política ni relajar ventanas sobre este banco. La selección de motores y la calibración permanecen bloqueadas.

### Corte 75: segunda producción publicada y límites de la generalización

En [Electronic Sentience de Alpha C](https://modarchive.org/index.php?query=168296&request=view_by_moduleid), el mismo patrón fuente lleva a Dettato de 24/24 ataques en solo a 15/24 en el render nativo con mezcla; Basic Pitch 3/24 → 0/24 y v2.77 4/24 → 1/24. Es un objetivo de 24 disparos acústicamente verificados, no un banco exhaustivo. Un contrafactual de muestra nula conservó comandos y corroboró 12 finales operativos, distintos de Note Off y de fin audible; Dettato acertó 4/12 y 3/12 endpoints con tolerancia de 50 ms. El contraste de ganancia en solo pierde una identidad correcta de Basic Pitch aun manteniendo el conteo. Se conservan los motores y la abstención; ninguna regla nueva se activa. Consulte [traspaso científico §36](DOT-TO-CODEX-HANDOFF.md#36-electronic-sentience-pitch-75-y-render-support-75) para licencias, dependencias, métricas y SHA.

**Cierre de la comparación EGSet12 (corte 75).** Misma reserva de cuatro tomas, 397 eventos de guitarra eléctrica grabada. F1 altura/inicio 93,62 % Dettato, 79,80 % Basic Pitch, 46,59 % v2.77; F1 de nota completa 72,70 %, 54,10 % y 28,49 %. Dettato supera a los comparadores, pero 67 identidades completas no las recupera ningún motor; 14 grupos falsos se comparten por los tres. [Desgloses, controles de reataque, métrica y SHA](DOT-TO-CODEX-HANDOFF.md#37-egset-engine-identity-75-cierre-del-comparador-independiente-de-guitarra). No activar combinación ni extrapolar a electrónica.

### Corte 76: reataques rápidos y ganancia local en ProTracker

En [Harm Me With Harmony de Jester/Sanity](https://modarchive.org/index.php?query=44369&request=view_by_moduleid), Dettato recupera 126/168 ataques verificados tanto en solo como en mezcla, pero sólo 10/22 reataques cercanos de igual altura. Basic Pitch recupera 33/35 ataques (de 168 en solo/mezcla) y v2.77 recupera 9/11. Una copia contrafactual cambia sólo el volumen de 40 disparos: Dettato gana ocho identidades sin perder otras, pero Basic Pitch pierde quince aunque el conteo sube en dos. El mismo modelo sobre el original no mejora. Se conserva `confidence:null` y no se activa selección, unión ni normalización automática. [Matrices, trazabilidad y límites](DOT-TO-CODEX-HANDOFF.md#38-protracker-reattack-76-reataques-rápidos-en-una-tercera-producción).

### Corte 77: reconstrucción del bus directo con un eco estéreo conocido

La duración no se puede deducir restando un retardo fijo. Con un único eco lineal, distinta ganancia por canal y una ruta de señal conocida, la diferencia estéreo permite reconstruir el bus seco. Basic Pitch reproduce 16/16 salidas secas: 0→5 notas completas correctas sobre 16 referencias de soporte directo, sin perder ataques correctos. En seis mezclas de reserva construidas con otras grabaciones se recuperan cinco señales de referencia y se conserva la entrada en una. No aplicar a la música comercial ni a rutas no verificadas. [Evidencia, abstenciones y transferencia](DOT-TO-CODEX-HANDOFF.md#39-stereo-tap-unmix-77-eco-asimétrico-de-una-sola-copia). La corrección BP-ONSET-OWNER y la selección por confianza siguen desactivadas.

**Segunda comprobación del corte 77:** en seis tríos de reserva con el mismo enrutamiento, las notas completas pasan de 1 a 9 de 18, pero se pierde la única identidad previamente correcta (se conservan los 15 ataques). La recuperación del bus seco sigue siendo útil para diagnóstico; sustituir las notas stock queda rechazado. No se amplía tolerancia ni se recalibra.

### Corte 78: delay y reverberación reamplificados con hardware

[EGFxSet](https://zenodo.org/records/7044411) aporta seco, delay y hall correspondientes a seis tonos de guitarra. Basic Pitch pasa de 3 emisiones posteriores de la misma altura en seco a 29 con delay, 24 cerca de múltiplos de 500 ms. No se declaran falsos ataques por simple periodicidad. El final directo no se puede certificar sobre estos cortes con fade publicado. El modelo fijo de cuatro copias reduce parte del residuo con los pares nuevos, pero su error impide usarlo para corrección. [Detalles y guardas para Codex](DOT-TO-CODEX-HANDOFF.md#41-egfxset-hardware-fx-78-repeticiones-con-delay-físico-y-límites-de-la-referencia).

### Cortes 79 y 80: final acotado y reataques en acid techno

Una propuesta por pérdida de periodicidad mejora 3 finales anotados en reserva de guitarra, sobre 1.526 emisiones y sin perder identidades; no es una corrección general ni se activa por defecto. [Contratos y alcance](DOT-TO-CODEX-HANDOFF.md#42-phase-coh-release-79-finales-tardíos-con-evidencia-de-pérdida-de-periodicidad).

En la producción [Acid Techno WIP de Cyanomixer](https://lmms.io/lsp/17008), render reproducible de LMMS, los reataques de bajo se confirman con un contrafactual de gate unido. Dettato recupera sólo 0, 0 y 2 de 28 reataques según ventana aunque alcance 20/24 ataques del lead. El método de final conservador no cambia nada aquí; esta diferencia por rol y cadena impide generalizar la mejora de otros bancos. [Tabla y evidencia](DOT-TO-CODEX-HANDOFF.md#43-acid-lb302-80-reataques-del-mismo-tono-y-gates-cortos-en-una-producción-acid).

### Corte 81: reataques con pares causales y falsa separación estéreo

Dos proyectos LMMS congelados, FinalStep y Progress, permiten separar un reataque del sostenido con los mismos ajustes y la misma excitación total. Dettato y Basic Pitch recuperan los 15 ataques de referencia y no inventan otro en esos 15 bordes eliminados; sus métricas de nota completa y sus falsos por altura siguen siendo distintos. v2.77 abre cuatro bordes eliminados en la ruta estéreo de FinalStep; forzar mono elimina esos cuatro, pero pierde doce ataques reales en la versión original. El criterio armónico fijo sólo marca 2/15, así que no se activa. [Evidencia, parámetros y métricas](DOT-TO-CODEX-HANDOFF.md#45-gate-restart-81-reataque-frente-a-nota-sostenida). No es validación global sobre mezclas electrónicas.

### Corte 82: percusión, reataques y salida del maestro

Mismos comandos y pista, con desplazamiento de 53,56 ms sólo en una capa [WaivOps EDM-TECH](https://zenodo.org/records/17584890). Basic Pitch pasa de 6 a 3 aciertos de reataque de los seis contrastados; los tres tenían pico, dos se descartan por duración y uno por máscara. Dettato conserva los seis pero aparecen falsas emisiones en mezcla con percusión desplazada. Dividir selectivamente recupera dos inicios y mejora el final de dos notas anteriores en desarrollo; en reserva de otro autor no emite propuestas. No se activa ni se cambia el umbral global. El STAB RC1 existente recuperó cuatro WAV→CSV que dejaban sólo cabecera con exit 1 en stock, y conservó la salida de percusión sola. No certifica v2.78. [Handoff §46 y §47](DOT-TO-CODEX-HANDOFF.md#46-stab-277-empty-mask-drum-82-cuatro-mezclas-recuperadas-por-stab-rc1).

### Fase 11: causalidad del release y límites de reataque

El nuevo banco de [PpTrip](https://github.com/LMMS/lmms/blob/v1.2.2/data/projects/demos/Oglsdl-PpTrip.mmpz) compara los mismos 55 comandos con release nativo y a cero. Dettato pasa de 42 a 55 coincidencias completas al cambiar la señal; Basic Pitch y v2.77 pierden algunas identidades de inicio. No implica una corrección sobre la mezcla original. El método PHASE de final se abstiene en 614 emisiones; la traza distingue duración corta, armónicos compartidos y caída insuficiente. La única división SHORT-SPLIT adicional se observa sin release en pista aislada y no autoriza activación. [Métricas, receta y SHA](DOT-TO-CODEX-HANDOFF.md#49-pptrip-release-83-separar-el-fin-de-comando-de-la-cola-del-sintetizador).

En el preset LB302, con DEAD activado, tres pares de uno/dos gates dan PCM idéntico. Con DEAD desactivado se distinguen, pero fase, amplitud y forma aisladas no separan por sí solas reataque de modulación y eco. [Controles](DOT-TO-CODEX-HANDOFF.md#48-lb302-dead-gate-83-dos-comandos-pueden-producir-el-mismo-audio). [Neon Skyline](NEON-SKYLINE-RENDER-REPRODUCTION.md) ya dispone de controlador y lock reproducidos en compilación independiente y seis hashes PCM exactos. El maestro y la PR de implementación se conservan.


### Fase 11: transferencia de duración y reproducción, corte 84
Cotejo independiente sin tocar el maestro ni la rama de Codex. FMP2/FVS1: 448.000 muestras idénticas a los vectores congelados, no es validación acústica. PHASE mantiene los tres aciertos históricos y ninguna pérdida en 397 referencias, pero no es equivalente a bajo nivel y difiere en dos posiciones submilisegundo. El guard temporal conserva el diagnóstico de los finales inválidos; la cuantización MIDI aún pierde eventos muy cortos o puede abortar el ZIP completo en el borde. [Resultados, vectores y criterios para Codex](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/85a6937aa56739e0c0095b9c96e2596117a84366/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#51-codex-parity-and-midi-84-finales-reproducción-y-cuantización). Sin activación por defecto ni cambio en la calibración.


### Fase 11: reataques en ThreeOh, corte 85
21 renders congelados, siete condiciones por altura (MIDI 36/39/43), con repeticiones idénticas. Hay cambio acústico de un reataque al mismo pitch sin reinicio del oscilador. Basic Pitch recupera el segundo gate en 1/3 sin acento, 3/3 con acento y 1/3 con bombo. Dos sin acento carecen del pico crudo local correspondiente; controles sin gate producen picos altos. [Datos y límites](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/00875c89eaa9836d47ea1dc9043394c4cd0d22eb/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#52-threeoh-acid-gates-85-una-segunda-cadena-confirma-el-problema-de-los-reataques). No hay autorización para aceptar propuestas por amplitud o activación ni para reconfigurar SHORT-SPLIT-82.


### Fase 11: duración causal y bajo a capas (corte 86)
[ThreeOh](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/a01c200f4095862394858cfd6f2b238a25a563da/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#53-release-translation-86-seguir-el-cambio-de-duración-no-equivale-a-acertar-el-final): 12 renders pareados con diferencia real de gate de 128 ms. El valor estimado puede seguir ese cambio y aun así acabar después de la cola operativa; no se ajustan finales ni se inventa Note Off. [Electric Dancer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/a01c200f4095862394858cfd6f2b238a25a563da/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#54-dancer-unison-86-dos-comandos-separados-por-24-semitonos-pueden-sonar-al-unísono): nueva composición humana electrónica re-renderizada en seco, dos capas que coinciden acústicamente bajo el patch, suficientes para separar métrica nominal y de grupo. El nivel es un factor, pero no explica todas las pérdidas al combinar. Ni inferencia de confianza ni cambios en el maestro.


**Comparación posterior en ThreeOh (mismos 21 renders):** Dettato confirma 24/0/6 ataques y 16/8/14 notas completas en estos controles, con diferencia por acento y bombo frente a Basic Pitch. La pérdida de un fin correcto se localiza en repair, no en la fuente ni en el agrupador. [Matriz por identidad y replay](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/63df3edcc46d1d4a764d3ec63bba29c13419a641/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#55-threeoh-dettato-stages-86-un-final-acertado-en-crudo-se-pierde-en-la-reparación). Se mantiene `confidence:null` y `BLOCKED_FOR_SELECTION`.


### Fase 11: equivalencia de render y reparación de reataques (corte 87)
[Paridad LMMS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f425222e19925ec13528192035b53324ed260eda/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#56-lmms-wav-peak-87-el-sello-de-tiempo-del-contenedor-no-es-audio): las tres pistas secas conservan el bloque de audio exacto; se identificó un sello de escritura RIFF que no debe invalidar el banco. [Etapas Dettato](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/f425222e19925ec13528192035b53324ed260eda/fm1-music-analizer/docs/DOT-TO-CODEX-HANDOFF.md#57-dancer-dettato-stages-87-el-reparador-puede-fusionar-dos-notas-audiblemente-distintas): onda y pareja obtuvieron 24/24 grupos completos en cuatro compases secos, no 48 comandos ni separación de fuentes. En sub aislado, el reparador pierde cuatro ataques y tres completas acertadas en crudo. El salto de fase recuperó tres notas completas en desarrollo, pero aceptó una modulación sin ataque en 3/3 controles nuevos, por lo que queda rechazado para integración. No hay porcentaje global, candidata ni cambio de calibración.

### Corte 88: reproducir el banco sin confundir referencia y toma

[Receta LMMS auditada](LMMS-RENDER-REPRODUCTION.md). Tectonic reproduce 190 etiquetas de comando, 174 puntuables, pero el PCM nuevo difiere incluso al silenciar Hat_o. No mezclar tres renders del mismo proyecto con tres composiciones de reserva. El control de finales en Zen separa VCA y cutoff con 16 renders repetibles; es evidencia causal acotada, no detector de Note Off. Ningún motor ni regla se activa por defecto.

### Corte 89: ganancia aislada frente a ganancia relativa

[Causal de Tectonic](LMMS-TECTONIC-BELL-89.md): cinco sumas de stems congelados y tres motores; se distingue ausencia en transcriptor de descarte en reparación. En Dettato, completar la sensibilidad al duplicar Bell en la suma introdujo ocho falsos positivos netos adicionales. No se recomienda normalizar ni subir la ganancia. El banco no establece validez en otras voces o cadenas.

### Corte 90: límite de duración en BuzzerBeater

[Control KICKER-GATE-CAP-90](LMMS-KICKER-GATE-CAP-90.md): 24 comandos con duraciones de referencia diferentes y audio idéntico bajo una cadena conocida. No hay un único final de comando verificable a partir del audio en este alcance, aunque el reataque de control sí produce una diferencia de PCM. Mantener originales, evaluar por separado el soporte acústico y registrar la ambigüedad. No hay cambio de motor.

### Corte 91: finales comprobados y colas de efecto

[END-STEM-ORACLE-91](END-STEM-FIR-91.md): la contribución de nota debe validarse con tres renders verificables, no basta la diferencia de mezclas. En Zen, los taps conocidos añaden ~387–389 ms al soporte final. La inversión FIR conserva esa referencia seca únicamente en cadena certificada. No fusionar nunca los criterios de final de comando y soporte acústico en una sola cifra de precisión.

### Corte 92: estimación de duración con voz y ruta seca comprobadas

[Control por plantillas](ZEN-TEMPLATE-DURATION-92.md): 23/23 comandos completos en dos frases reservadas de un único instrumento seco calibrado y 0 FP, frente a 7/23 completos de Dettato, 5/23 de Basic Pitch y 2/23 del maestro. No es una métrica global. El control de eco exacto demuestra por qué un residuo pequeño no basta para decidir un reataque. Consenso y confianza general siguen bloqueados.

### Corte 93: la recalibración de plantillas no garantiza transferencia

[Reserva BitInvader y control Kicker](TEMPLATE-PATCH-TRANSFER-93.md). Los 23 aciertos del corte 92 siguen siendo específicos de Zen. Otro sintetizador con suma exacta de notas aisladas no conserva necesariamente su forma temporal al cambiar la posición o la articulación. Diferenciar estimación cruda de puerta de aceptación y separar evidencia de ataque de evidencia de final. No cambia la selección ni el maestro.

### Corte 94 — Momo64, duración y enmascaramiento por bombo

[Informe reproducible](MOMO-DOUBLE-BASS-KICK-94.md). Dos extractos de la misma composición y stems deterministas en LMMS 1.2.2. Evidencia causal: al añadir solo K, Basic Pitch pierde las 31 identidades completas de A previamente válidas y Dettato conserva 46/46, cero FP en A+K. La ruta de Zyn se trazó hasta la nota pasada al plugin: separar esa clave de la codificación nominal y de la nota audible. Dos fallos armónicos WAV→CSV se recuperan con STAB RC1; no se contabilizan como regresiones privadas ni justifican integración o confianza calibrada.

### Corte 95 — Banda grave y complemento del bombo

[Informe reproducible](KICK-COMPLEMENT-120-95.md). Controles FIR complementario, RMS igual, polaridad y desplazamiento. Dos líneas de bajo y mismo bombo; el efecto por banda no se generaliza. Conservadas las referencias de comando y la abstención de selección.

### Corte 96 — Operaciones del reparador Dettato

[Informe, ablaciones y vectores](DETTATO-REPAIR-CAUSAL-96.md). La pérdida del par de Dancer resulta de alargamiento más rechazo por score, no agrupación. Se reprodujo el final regresivo de ThreeOh y las cinco duraciones que la edición sí mejora en Tectonic. FAIL para corte por caída espectral local (falsos cortes por modulación); no cambiar decisiones ni calibración.

### Corte 97 — Contrafactual de ventanas de Dettato

[Informe reproducible](DETTATO-WINDOW-COUNTERFACTUAL-97.md) · [manifiesto](DETTATO-WINDOW-COUNTERFACTUAL-97.json). El contexto de vecinos cambia decisiones con audio y reloj local constantes; un desplazamiento que ayuda a una composición perjudica a otra. La invariancia completa de +8 s falló por tres entradas RAW negativas. No sustituir REPAIR, alterar el veto ni usar desacuerdo como confianza.

### Corte 98 — Retorno de soporte tras un aparente final

[Informe y alcance](DETTATO-END-LOOKAHEAD-98.md). El retorno armónico veta caídas breves, no las largas, y responde también a ecos. Cuatro vectores de fase libre demuestran un caso de comandos no identificables incluso con el PCM completo. No promover la regla ni declarar mejora de F1 musical.

### Corte 99 — Arpegio breve, bombo y ambigüedad de fin de comando

[Informe](GREIPPI-ARP-KICK-99.md). En un arpegio nuevo, 28 ataques de Dettato se conservan en todas las etapas, pero 20 finales discordan del comando. El PCM seco idéntico con gates diferentes refuta que todos los finales puedan recuperarse desde el audio. Continuar con bancos de fuentes separadas, sin corregir globalmente ni alterar calibración.

### Corte 100: causa de omisiones cortas de Basic Pitch en Greippi

[informe GREIPPI-BP-DURATION-100](GREIPPI-BP-DURATION-100.md) · [manifiesto](GREIPPI-BP-DURATION-100.json). Ensayo sobre el PCM y las referencias congeladas del corte 99. Los ocho ataques cortos omitidos tenían pico y soporte local antes del filtro; el descarte de longitud se reprodujo en seco y con bombo. La reducción a 4 recuperó esas notas, pero añadió 28 FP frente a stock en el control sin música tonal. **PASS diagnóstico, FAIL corrección global.** No se modificaron motores, pesos, confianza ni selección. Falta un discriminador acústico o una evidencia de fuente que funcione en material independiente y conserve las identidades válidas.

### Corte 101: colocación del bombo en Mauiwowi

[informe MAUI-KICK-PLACEMENT-101](MAUI-KICK-PLACEMENT-101.md) · [manifiesto](MAUI-KICK-PLACEMENT-101.json). Segunda cadena para el contraste causal de bajo/bombo. Al mover sólo la percusión +65,01 ms, Dettato mantuvo las 13 identidades completas, pero apareció un FP de división desde RAW; el reparador sí eliminó otro FP en el control seco. Basic Pitch pasó de diez a seis ataques correctos con el desplazamiento, pese a reducirse la energía coincidente con el arranque en la ventana medida. No se extendió este resultado al producto ni a la mezcla original del proyecto. **PASS diagnóstico; sin corrector aprobado**.

### Corte 102: reataque real frente a división falsa

[informe MAUI-GATE-SPLIT-102](MAUI-GATE-SPLIT-102.md) · [manifiesto](MAUI-GATE-SPLIT-102.json). Un cambio de una compuerta a dos altera el audio, pero el reataque objetivo no llega a RAW; en la secuencia de control con bombo existe otro reataque en RAW que REPAIR descarta. El total de notas completas lo enmascara por reasignación. Se mantienen los emparejamientos congelados y se añade diagnóstico con identidades ancladas por inicio. Las medidas locales de RMS y armónicos se solapan entre compuerta única y partida; no hay regla aprobada.

### Corte 103: reataques de Namitryus y falsos ataques por modulación

[informe NAM-GAPLESS-REATTACK-103](NAM-GAPLESS-REATTACK-103.md) · [manifiesto](NAM-GAPLESS-REATTACK-103.json). Otro productor: 28/28 reataques en Dettato RAW y 27/28 después de reparación con control de soporte. Se distingue eliminación aprendida de prolongación fuera del WAV; en sostenido el motor devuelve una octava superior. Basic Pitch cubre los 28 ataques nativos, pero detecta 21 marcas sin comandos nuevos al modular amplitud. Comparación causal, sin validar una corrección ni sobreinterpretar etiquetas/puntuaciones.

- **04/12/2026 · [VIBED-WAV-EDGE-104](VIBED-WAV-EDGE-104.md)** · [manifiesto](VIBED-WAV-EDGE-104.json). Cuerda pulsada VibedStrings de otro productor: dos realizaciones, cinco condiciones. Con el mismo prefijo ONNX, el silencio final desplaza ambos finales de Basic Pitch +162,54 ms por el horizonte de decodificación. Dettato conserva la última nota en ambas duraciones completas y el reparador elimina un FP temprano en un render sin perder las 21 identidades. El motor original expone el desborde de 30,187 µs al confundir longitudes nativa/resampleada; comprobación estricta de cuarentena PASS. Diagnóstico de censura y causalidad, no corrector: rechazar relleno como reparación y mantener la selección bloqueada.

- **04/12/2026 · [ZYN-COARSE-OCTAVE-105](ZYN-COARSE-OCTAVE-105.md)** · [manifiesto](ZYN-COARSE-OCTAVE-105.json). Un −12 aparente nace en la configuración del sintetizador antes del motor. En QA, evidencias de altura y comando se miden por separado. Dettato reconoce las dos capas del control equilibrado; al bajar solo la grave −18,06 dB pierde las 16 identidades graves ya en RAW, sin que baje el recuento de TP frente a la altura despachada. REPAIR/GROUPED quitan FP sin causar esas omisiones. No corrigir octavas globalmente ni concluir fidelidad general en música electrónica.

- **04/12/2026 · [CODEX-WAV-SHORT-AUDIT-106](CODEX-WAV-SHORT-AUDIT-106.md)**. Head Codex 9f0c896, CI verde y 62 pruebas locales PASS. WAV válidos preservados; dos declaraciones data incoherentes y dos casos de cuantización siguen pendientes. Rescate de descartes Basic Pitch con evidencia armónica en 56 clips: ninguna recuperación y un eco falso. Preservado el mínimo global y documentada la hipótesis alternativa sin ajustar la reserva.

- **04/12/2026 · [NEON-RESAMPLE-REPLAY-107](NEON-RESAMPLE-REPLAY-107.md)**. SoXR y polifase explican la diferencia 144/146 de Basic Pitch sin ganar o perder identidades correctas. Dettato pierde 11 completas válidas y recupera 2 al reparar; GROUPED no añade pérdidas. Híbrido conserva baseline, 179 abstenciones. Las ocho salidas de percusión no están respaldadas por el bus silencioso. Verificación de fila y recuento pendiente en el evaluador. No se aprueba un corrector automático.

- **04/12/2026 · [DETTATO-DISTINCT-HARMONIC-108](DETTATO-DISTINCT-HARMONIC-108.md)**. Arranque Fase 13: se enlazan 115 retenidas sin arbitrariedad en Neon. Siete finales extendidos y cuatro verdaderas bajas; sin fusión ejecutada, inserción o fallo adicional en GROUPED. El contrafactual demuestra que finales y bajas son objetivos separables preservando las 104 identidades correctas de REPAIR, pero usa referencia y no generaliza. Gate armónico rechazado en Thomasso/Neon: 0 rescates Dettato; BP una recuperación de inicio solamente, sin nota completa y sin mejora con bombo; no bajar umbrales. Veto de copia acústica directo falla con eco filtrado, abstenerse para PCM ambiguos.

- **04/12/2026 · [CODEX-MIDI-ROUNDTRIP-109](CODEX-MIDI-ROUNDTRIP-109.md)**. Head 5b40006, CI 47412880833, 66 pruebas ligeras; 1.403 controles independientes confirman la corrección del colapso por ticks, con JSON/CSV conservados. La reimportación con voces solapadas de misma altura/canal tiene una ambigüedad preexistente. No se toca la rama de Codex ni el maestro. Selección automática bloqueada.

- **04/12/2026 · [CODEX-STAGE-PARITY-110](CODEX-STAGE-PARITY-110.md)**. Head 9de9b21, 77 pruebas locales, paridad de 123 eventos y 115 vínculos Dettato. PHASE reproduce exactamente 1.526 decisiones en cuatro pistas EGSet, con tres ganancias completas preexistentes y cero pérdidas; no hay autorización de selección. WAV y procedencia de PCM verificadas. Quedan el falso desajuste del comparador ante cuarentena y dos inconsistencias de archivos auxiliares que el evaluador no detecta. Se entregan controles separados; no se modifica Codex ni el maestro.

- **04/12/2026 · [CODEX-REVIEW-TECTONIC-111](CODEX-REVIEW-TECTONIC-111.md)**. Head fda1554, 82 pruebas locales y CI verde. Comparación nueva en render Tectonic congelado distinto de Codex, BP 143/19/31 inicio y 103/59/71 completa en ámbito parcial. Evaluador y revisión permanecen diagnósticos; distinguir fidelidad del render y geometría de propuestas de corrección. La cuarentena ya se revalida.

- **04/12/2026 · [RESTORE-RAW-END-COHERENT-112 y FILTERED-COPY-LTI-113](RESTORE-RAW-END-COHERENT-112.md)**. Arranque Fase 14: Settel independiente, tres realizaciones; ninguna prolongación admisible. La regla de fase y decaimiento no rescata los finales perdidos en Neon y acepta la caída larga por modulación. El rollback global de finales gana siete pero pierde dos identidades. El ajuste de copia causal reconoce ecos filtrados y también cuatro reataques con velocidad distinta; rechazo de ambos correctores.

- **04/12/2026 · [CODEX-QUARANTINE-MIDI-114](CODEX-QUARANTINE-MIDI-114.md)**. Head 63d46b9, 88 pruebas locales y CI verde. Verificados el control de solape MIDI y la comparación separada de cuarentena Dettato. El metadato de duración del informe aún debe compararse con el WAV real. No se toca el maestro ni se habilita selección.

- **04/12/2026 · [ATOMIC-DUAL-SIGNATURE-115 y BP-SHORT-NUCLEUS-116](ATOMIC-DUAL-SIGNATURE-115.md)**. Se rechazan dos proponentes, sin tocar motores: la firma doble confunde un reinicio de filtro y no supera los pares nativos; el criterio corto se queda sin finales concordantes. En cadena nueva Saber, REPAIR causa 11 pérdidas de nota completa en el arpegiador y 12 en su control de sostenido; los nueve ataques omitidos por BP están en rechazos primarios de duración pero discrepan de Dettato al final. No activar ni generalizar.

- **04/12/2026 · [BASELINE-OPPORTUNITY-CENSUS-117](BASELINE-OPPORTUNITY-CENSUS-117.md)**. Se criban sin anotaciones dos obras públicas de un productor nuevo. Ocho oportunidades estructurales de finales en airstream_crater y ninguna en DDA02. Se conservan ventanas, PCM, procedencia de la fuente y bloqueo de referencia (muestra faltante, render sin verificar y autores aún insuficientes). No enunciar mejora ni precisión.

- **04/12/2026 · [RESTORE-RAW-END-SPATIAL-118](RESTORE-RAW-END-SPATIAL-118.md)**. Se rechaza el proponente estéreo: cero recuperaciones naturales y un contraste reproducible de cambio de fuente frente a paneo de una nota con PCM idéntico. No se toca el motor ni se habilita selección.

- **04/12/2026 · [XCALIBUR-LB302-RENDER-119](XCALIBUR-LB302-RENDER-119.md)**. Verificada discrepancia PCM nativa entre renders del mismo proyecto de un productor nuevo. El control causal de cuatro voces de ruido reduce el residuo en la copia seca, pero no alcanza igualdad exacta; se deja fuera de la reserva nativa y no se modifica el banco ni se infiere sobre él.

- **04/12/2026 · [XCALIBUR-LB302-ISOLATED-120](XCALIBUR-LB302-ISOLATED-120.md) y [LB302-CAUSAL-GATE-121](LB302-CAUSAL-GATE-121.md)**. Dos voces aisladas pasaron igualdad PCM. Los motores se ordenan de forma distinta al medir finales de comando y de cola; cinco modificaciones causales independientes de un gate reprodujeron el borde sin cambiar el prefijo. QA positivo con alcance declarado, ningún corrector aprobado ni generalización a la mezcla.

- **04/12/2026 · [MONODREAM-OPL2-PAIRED-122](MONODREAM-OPL2-PAIRED-122.md), [OPL2-PERIOD-ATTRIBUTION-123](OPL2-PERIOD-ATTRIBUTION-123.md), [STEM-INTERVENTION-END-124](STEM-INTERVENTION-END-124.md)**. Se verifica la separación entre altura de despacho y altura acústica con una intervención de patch; el bombo altera identidades y deja un caso nuevo de prolongación REPAIR en unísono con un evento vecino. La propuesta experimental se abstiene. No hay corrección activada ni métricas de la obra completa.

- **04/12/2026 · [FROST-TRIPLEOSC-BANK-125](FROST-TRIPLEOSC-BANK-125.md), [OPL2-ATOMIC-COUNTERFACTUAL-126](OPL2-ATOMIC-COUNTERFACTUAL-126.md) y [DRY-ZERO-BOUND-127](DRY-ZERO-BOUND-127.md)**. Se verifica un productor distinto en pistas aisladas; Basic Pitch sobreextiende incluso la cola T13, y 126 demuestra equivalencia PCM de dos duraciones antes de un reataque. El indicador de silencio es una cota experimental de soporte con abstención, no una edición ni una identificación del comando.

- **04/12/2026 · [SHORT-PHASE-SLOPE-128](SHORT-PHASE-SLOPE-128.md) y [FUMIX-ARP-GATE-BANK-129](FUMIX-ARP-GATE-BANK-129.md)**. Se descarta el gate de periodicidad por ecos filtrados y armónicos compartidos. Verificación causal de no determinismo TripleOscillator; el nuevo arpegiador OPL2 a 100% es repetible, no así sus dos variantes de gate reducido ni el SID corto nativo. Se preserva stock y no se extrapola ninguna precisión.

- **04/12/2026 · [OPL2-ISOLATED-GATE-WITNESS-130](OPL2-ISOLATED-GATE-WITNESS-130.md) y [OPL2-BUFFER-GATE-DISPATCH-131](OPL2-BUFFER-GATE-DISPATCH-131.md)**. Se verifica un rechazo corto de Basic Pitch en un control OPL2 FM seco. El tiempo de diferencia causal cambia con frecuencia de muestreo y posición aunque caiga en múltiplos de 256. Sin regla de recuperación aprobada ni corrección global. [Manifiesto](OPL2-GATE-EVIDENCE-130-131.json).

- **05/12/2026 · [PAOLO-SYNCARP-SHAKER-132/133](PAOLO-SYNCARP-SHAKER-132.md) y [PHASE-SHORT-GEOMETRY-134](PHASE-SHORT-GEOMETRY-134.md)**. Se verifica la procedencia de doce omisiones de Basic Pitch en un contraste con shaker; no se recuperan automáticamente. No generalizar timbre, perfil de octava ni resultados del motor propio. La variante corta falla negativos de continuidad y queda desactivada. [Manifiesto sanitizado](PAOLO-PHASE-EVIDENCE-132-134.json).

- **05/12/2026 · [Basic Pitch, cortes 135–137](BP-PRIMARY-MASK-137.md).** En W los doce ataques desplazados enlazan a picos tardíos de la pasada primaria, no Melodia. Se confirma la causalidad por intervención controlada; perder tres identidades válidas invalida la sustitución automática aunque suba el F1. Sin cambios en la rama de Codex, maestro o confianza. [Evidencia sanitizada](BP-PRIMARY-MASK-EVIDENCE-135-137.json).

- **05/12/2026 · [Dettato 138](DETTATO-TOKEN-DURATION-LEVERAGE-138.md)**: tras intervenir solo la duración token, cambios de la cabeza suelen compensarse en salida. La regla de restauración pierde aciertos previamente correctos pese al F1 agregado y no se habilita. [Evidencia](DETTATO-TOKEN-DURATION-EVIDENCE-138.json).
- **05/12/2026 · [AlejanDrop 139–141](ALEJANDROP-LMMS-ALPHA-139-141.md)**: banco House legítimo, pista seca de otro productor con 64 alturas graves verificadas y receta nativa alfa. No aceptar la mezcla original ni su bypass por falta de PCM repetible. No se estimó precisión musical. [Evidencia](ALEJANDROP-LMMS-ALPHA-EVIDENCE-139-141.json).

- **05/12/2026 · [Subgraves AlejanDrop 142–145](ALEJANDROP-SUBBASS-142-145.md).** Los ataques de Dettato resisten el bombo en el control declarado, pero los finales completos bajan. El registro altera la respuesta de los tres motores; no sustituir una mezcla ni autotrazar octavas. Las reglas de finales sinusoidales y ceros digitales fallan los controles/aciertos de comando y quedan desactivadas. [Manifiesto sanitizado](ALEJANDROP-SUBBASS-EVIDENCE-142-145.json).

- **05/12/2026 · [CROSS-EVENT-DELAY-WITNESS-146](CROSS-EVENT-DELAY-WITNESS-146.md).** El filtro de retardo aprendido en otras alturas tuvo cobertura 8/16 en controles de retardo fijo y confundió una nueva impresión de PCM idéntico (8/16). No se activa un borrado; el contraste Settel no tuvo suficientes pares de anclaje. [manifiesto](CROSS-EVENT-DELAY-WITNESS-EVIDENCE-146.json).

- **05/12/2026 · [NIFTYSARDINE-RENDER-ADMISSION-147](NIFTYSARDINE-RENDER-ADMISSION-147.md).** Dos WAV reproducibles por brazo de bajo Zyn con/sin compresor. La mezcla original no repite PCM; queda fuera del benchmark. No se estimó F1. [manifiesto](NIFTYSARDINE-RENDER-ADMISSION-EVIDENCE-147.json).

- **05/12/2026 · [NIFTY-COMPRESS-STAGES-148 / CYCLE-ALIGN-END-150](NIFTY-COMPRESS-CYCLE-148-150.md).** Contraste controlado de compresión: una identidad se pierde antes de REPAIR, y dos finales se desplazan unos 247 ms después de RAW aun dentro de tolerancia. Restauración por forma de ciclos descartada incluso tras corregir su origen de fase: 33/120 falsos recortes. Se mantiene la abstención. [manifiesto](NIFTY-COMPRESS-CYCLE-EVIDENCE-148-150.json).

- **05/12/2026 · [NIFTY-COMPRESS-LOCALITY-151](NIFTY-COMPRESS-LOCALITY-151.md) y [NIFTY-REPAIR-COHORT-153](NIFTY-REPAIR-COHORT-153.md).** Localización de la pérdida RAW y control de dependencia del extremo REPAIR con el mismo PCM: omitir una nota vecina bastó para desplazar el final +241,4 ms en un caso. No activar trasplantes ni correcciones sin reserva nueva e identidades conservadas.
- **05/12/2026 · [NEON-DRUM-ATTRIBUTION-152](NEON-DRUM-ATTRIBUTION-152.md).** Paridad 8/8 emisiones falsas y relación con combinaciones de bajo/acordes. Un control de cuatro bombos conserva solo uno en mezcla tonal; no se fuerza ninguna rama de percusión.

- **05/12/2026 · [NIFTY-PRE-RAW-ONSET-154–156](NIFTY-PRE-RAW-ONSET-154-156.md).** Un ataque subumbral y un valle de cuerpo explican la pérdida pre-RAW en un control. Con dos celdas de diagnóstico y evidencia de la propia mezcla aislada reaparece una identidad, sin donante. No se activa sin ancla, confirmación y reserva independientes.
- **05/12/2026 · [FARHAD-PROGRESSIVE-RENDER-ADMISSION-157](FARHAD-PROGRESSIVE-RENDER-ADMISSION-157.md).** Congelado TripleOscillator de una producción Progressive House nueva con dos PCM idénticos. Excluidos original mezclado y brazo Zyn; sin transcripción ni reserva consumida.

- **05/12/2026 · [FARHAD-PROGRESSIVE-158–160](FARHAD-PROGRESSIVE-158-160.md).** Banco Progressive House de otro autor: 128 comandos, tres portadoras físicas corroboradas, resultados radicalmente distintos por eje. Puente 156 sin oportunidades válidas; 159 no supera sus controles. No cambiar la regla de altura ni el motor.
- **05/12/2026 · [FARHAD-NATIVE-RETRIGGER-MERGE-161](FARHAD-RETRIGGER-MERGE-161.md).** Cuatro reataques genuinos en la voz congelada, retirados mediante control de duración. Los motores distinguen ambos brazos en la portadora intermedia sin perder identidades intactas. No generalizar a otras voces.

- **05/12/2026 · [BP-SHORT-BOUNDED-SUPPORT-162](BP-SHORT-BOUNDED-SUPPORT-162.md).** Validación de límites breves contra sostenido y competidores; falla por modulación y eco, y Farhad no genera candidatos. Sin cambios en Basic Pitch.
- **05/12/2026 · [FARHAD-BP-PHASE-163–165](FARHAD-BP-PHASE-163-165.md).** La desaparición de H0 persiste a RMS igual. En dos osciladores, una fase nueva permite 128 completas de H0 con regresión H1; en tres osciladores no recupera H0. No habilitar tratamiento automático.

### Fase 14: testigo de finales con omisión controlada (166–168)

[166–168](FUMIX325-OMISSION-166-168.md): proyecto FUMIX 325/OPL2 FM, mismo autor de FUMIX 313, desarrollo, no reserva. PCM exacto en 7/7 pares secos; cuatro omisiones con Pulsator no repiten. Un solo final corroborado tras abstenerse en cinco por solapamiento: REPAIR lo extiende 1.011,50 ms respecto a RAW y lo lleva fuera del WAV, pero RAW tampoco cumple. No se extendieron referencias tras fallar reconstrucción aditiva. `confidence:null` / `BLOCKED_FOR_SELECTION`.

### Fase 14: geometría de referencia, mezcla no aditiva y pérdida por identidad (169–172)

[169–172](JERSEY-PATTERN-BUS-169-172.md): nuevo productor, Proyecto Jersey Club, no grabación comercial. La paridad PCM ocultaba un patrón de una barra: admitir solo tras acreditar 10/10 alturas previstas en la geometría reparada en copia. REPAIR pierde tres completas correctas en el bajo procesado; Basic Pitch iguala el recuento 2→2 con bombo pero pierde ambas identidades previas. En el bus original, la resta entre stems falla por 114 frames tras restaurar la geometría. Guardas de QA incorporadas; no se modifican motores ni se habilita consenso.

### Fase 14: recuperación RAW condicional y fallos de observabilidad (173–175)

[173–175](DETTATO-TWO-SIDED-CARRIER-173-175.md): +3 completas/−0 y sin FP nuevos en Jersey XPS. Falta reserva positiva; la continuidad débil y los ecos refutan el uso automático. Una variante de fase reduce falsos rescates por continuidad, pero no distingue ecos ni todas las fuentes homófonas. Conservar regla desactivada, sin cambios de duraciones, puntuación ni stock.

### Fase 14: breves dependientes del contexto posterior (176–178)

[176–178](BASSHOUSE-SHORT-CAUSAL-176-178.md): entrada Bass House reproducible; Freedom bloqueado por réplica PCM. Los tres rechazos medidos de BP duran 10/4/1 tramas antes de máscara. Al retirar notas posteriores, dos pasan el mínimo, pero los finales sobrepasan el testigo corto. El trasplante acotado de celdas prueba suficiencia causal en un caso de laboratorio, no recuperación disponible. No cambiar mínimo ni activar consenso.


### Cortes 179–181: Jersey, duración y dependencia entre eventos

[Experimento causal y vector de conflicto](JERSEY-RAW-END-179-181.md): 24 renders reproducidos por pares, el gate largo sostiene altura después del recorte de REPAIR. El mismo token alimenta la nota corta y la inserción vecina. Restaurar solo crea solapamiento; el control conjunto gana una identidad en desarrollo, no valida regla. Portadora coherente insuficiente frente a relevo de igual altura, abstención en stock. PR #119 y maestro no modificados; `confidence:null` / `BLOCKED_FOR_SELECTION`.


### Cortes 182–185: vínculo del slot y repetición acústica

[QA DDA02](DETTATO-TOKEN-SIBLING-182-185.md): dos inserciones, cada una ligada a su propio token RAW, siguen aproximadamente el período de la banda del WAV. La sesión archivada tiene un único comando sostenido en la ruta solista, pero no se verificó equivalencia de render. El bounce está silenciado y no alinea; no certificar reataques de comando ni modificar decisiones. Reserva independiente aún pendiente.


### Cortes 186–188: notas cortas Basic Pitch y contexto PCM

[Contrastes causales](BP-CONTEXT-PCM-186-188.md): 72 rampas externas al soporte no recuperan objetivos; la diferencia contrafactual dentro de la cola induce una emisión en un caso (+3/−2 tuplas y exceso de cola). Mínimo y stock intactos. `confidence:null` / `BLOCKED_FOR_SELECTION`.


### Cortes 189–192: nuevo productor y cadena SunVox

[Admisión de Immelmann](IMMELMANN-SUNVOX-189-192.md). Un par de comandos iguales resulta observable mediante una edición que conserva las otras instancias. La prueba de altura en ruta directa no lo admite aún como reataque tonal; un contraste supera escala. No se ejecutó inferencia, no normalizar y no seleccionar.


### Cortes 193–196: caso corto admitido en SunVox

[Control de una nota de 120 ms](IMMELMANN-SHORT-193-196.md): omisión causal y pitch corroborado en direct/mix, pero Basic Pitch no alcanza umbrales de onset/frame; no interviene mínimo de duración. Aviso de silencio documentado por separado. Sin selección automática ni generalización.


### Cortes 197–200: comparación causal y forma del lote

[Control Immelmann](IMMELMANN-CROSSENGINE-197-200.md): omisión tonal compartida en mezcla antes de reparación; detección Dettato sólo aislada. Trasladar PCM no recupera objetivo. En silencio, el tamaño del lote ONNX altera activaciones numéricas previas a concatenar. Mantener `confidence:null` / `BLOCKED_FOR_SELECTION`.


### Auditoría 021: concentración científica e índice 112–202

[Índice](PHASE14-SCIENCE-TRANSFER-INDEX.md) y [201–202](TWO-SIDED-TRACK-WITNESS-201-202.md). Priorizar recuperación Dettato (60 % orientativo), Basic Pitch por causa (20 %), atribución instrumental (10 %), auditoría Codex al publicar (10 %). Conservar reparaciones legítimas y no sustituir GROUPED por RAW. La prueba con pistas directas requiere un enrutamiento verificable y falla aún en continuidades e identidades indistinguibles. Vectores QA atómicos publicados, sin nueva integración. Maestro y rama de Codex intactos.

### 05/12 · Auditoría 021 · Cortes 203–205

[Detalles](RAW-END-DIFFERENTIAL-RELEASE-203-205.md). Nueva prueba focalizada de finales RAW: firma diferencial de parciales distingue ganancia común, pero no una atenuación interna que genera el mismo PCM. No habilitar. SunVox scope no admitido como toma síncrona; buscar un método con reloj verificable o cambiar de mecanismo. Auditoría independiente del nuevo head de Codex mantiene comparación por identidades y revisión atómica en modo diagnóstico. `confidence:null` / `BLOCKED_FOR_SELECTION`.

### 05/12 · Auditoría 022 · Recuperación multievidencia

[206–209](PHASE14-MULTIEVIDENCE-206-209.md). Nueva distribución orientativa 35% Dettato, 30% separación localizada, 15% Basic Pitch por causa, 10% atribución y 10% auditoría independiente. No repetir el pipeline global de Demucs. La separación solo será evidencia adicional sobre regiones del audio original si preserva voces sincronizadas y no introduce artefactos; distinguir estimaciones, pistas originales y contrafactuales. Priorizadas y ejecutadas transferencia ONNX, cinco manifiestos y auditoría 202. Primera prueba local 209 falla; mantener bloqueadas recuperaciones automáticas y conservar stock.

### 05/12 · Auditoría 022 · Cortes 210–211

[Informe](CHIRP-AND-CODEX-QA-210-211.md). El contraste local de barrido descendente admite resonancias de bombo que imitan un bajo; no usar como atribución. No repetir ajustando tolerancias. Nueva revisión de Codex supera el flujo sintético y reconstrucción del paquete técnico, no activa recuperación. Buscar un observable adicional para ligar nota y fuente; preservar identidades y medir sobre reserva independiente antes de cualquier integración.

### 05/12 · Corte 212

[Trayectoria cruzada de parciales](CROSS-PARTIAL-DOPPLER-212.md): 3/90 atribuciones falsas entre negativos distinguibles y 60/60 en controles PCM indistinguibles; ningún apoyo en el control Nifty. No repetir ajustes de umbral para convertir el mismo mecanismo en selección. Para progresar cambiar a evidencia acústica de otro tipo o rescate de Basic Pitch por causa del decodificador. [Aclaración ONNX 206](BP-ONNX-SILENCE-THREADS-206.md) sin cambios numéricos.

### 05/12 · Auditoría 024 · Fase 15

[Índice científico](PHASE15-SCIENCE-TRANSFER-INDEX.md). Separar integración técnica (Codex) de optimización musical (Dot). Se arranca con reproducción exacta de cuatro ataques, variante neuronal sobre mismo WAV, receta Jersey y una separación por diccionario condicionado. El nuevo comparador no certifica el 95 %; no ceder control de finales a YourMT3+ y no tratar el residuo NMF como señal independiente. Siguiente: controles de reataque físicamente verificables y productor independiente, preselección de modelos por licencia de pesos y capacidad complementaria, base común por PCM verificado. Mantener separación de ramas y el maestro intacto.

### Fase 15 · cortes 217–219: no confundir separación con identidad

El [217](CODEX-ATOMIC-BINDING-217.md) cierra la discrepancia de vínculo diagnóstico de 211 en el alcance ensayado; no crea autorización musical. El [218](MIXED-REATTACK-NEURAL-COMPLEMENT-218.md) rechaza YourMT3+ como testigo adicional en estas mezclas, registra el desacuerdo de duración con Basic Pitch y conserva las seis mejoras válidas de REPAIR. El [219](SCNET-BASE-LOCAL-BASS-219.md) comprueba SCNet base CPU con pesos oficiales MIT en el PCM común: gana error de señal cerca de los ataques, pierde atribución en los huecos; el separador no avanza a rescate de notas. No reabrir el mismo mecanismo variando umbrales. Próximo banco: una omisión común físicamente corroborada sobre una realización natural acreditada, no los 12 reataques que el baseline ya resuelve. Usar PCM original como entrada, separar evidencia real/estimada/contrafactual, proteger identidades a través de todas las etapas. Sin cambios en maestro o PR. `confidence:null/BLOCKED_FOR_SELECTION`.

### Fase 15 · cortes 220–223: comprobar omisiones reales antes de aceptar testigos

[220](NATURAL-ALTERNATE-OMISSION-220.md) ensayó la omisión tonal corroborada de Immelmann y el final conflictivo de Jersey; YourMT3+ no resuelve ninguno en mezcla, y la ejecución v2.77 para Immelmann conserva CSV vacíos válidos. [221–222](STEREO-LAG-INDEPENDENCE-221-222.md) confirma que el rango estéreo y una rotación estadística estable no bastan para atribuir fuentes: el control ampliado rechaza el mecanismo como testigo. [223](TECTONIC-HISTORICAL-RECLIP-223.md) entrega receta para reconstruir el recorte de Tectonic byte a byte **si se dispone del render resuelto histórico**, no una regeneración sonora desde cero. Sin nueva reserva, cambios en producción ni porcentajes globales. La siguiente prueba debe usar una hipótesis diferente que funcione con fuentes indistinguibles en espacialidad o que explicite la abstención. `confidence:null/BLOCKED_FOR_SELECTION`.

### Fase 15 · cortes 224–226: Momo64 recuperado y preflight de Pi

[224](MOMO-PCM-REPRODUCTION-224.md) añade al banco común los diez PCM Momo históricos, recreados desde el demo y recursos autorizados, con SHA de proyecto, recetas y nuevas referencias de comando canónicas sin distribuir material. No es una reserva nueva; otro render no se admite por nombre. [225](ARM64-WHEEL-ABI-PREFLIGHT-225.md) añade el cribado ABI para la Pi 5 de 8 GB aprobada como destino; entorno físico, dependencias completas, tiempos y RAM siguen pendientes. [226](MOMO-ALTERNATE-DURATION-226.md) reproduce los recuentos de Dettato en los dos brazos cortos y rechaza el testigo YourMT3+ en ese dominio. Preservar el baseline, no autoelección, `confidence:null/BLOCKED_FOR_SELECTION`. La entrega técnica no suma mejora musical ni cambia la PR o el maestro.

[227](MOMO-EARLY-END-CAUSAL-227.md) persigue la omisión completa restante: p52 tiene soporte después de 390 ms en la intervención causal, frente al fin RAW 219–222 ms. El método no confunde el error con una regresión nueva de REPAIR, ni infiere un Note Off exacto desde el PCM. Ahora se requiere un testigo de extensión sobre el audio original, que no utilice H/O. No activar ni introducir cambios en el maestro.

[228](FIN-TIMBRE-CROISE-228.md) prueba una firma de timbre prefinal con verificación cruzada de parciales sobre el PCM observado. Se abstiene en las dos mezclas Momo y el contraste B−O, y en QA toma 31 colas/ecos por continuaciones de sustain. **FAIL**, no extender notas ni recalibrar contra Momo. Mantener `confidence:null/BLOCKED_FOR_SELECTION`.

[229](OPL2-SYNCARP-ALTERNATE-229.md): seis WAV/PCM de Monodream y Paolo recuperados/verificados y comparados con YourMT3+ CPU. No hay identidades exclusivas frente a los baselines publicados; cinco identidades compartidas de Monodream cambian de GM al añadir bombo sobre una voz fija. Preservar todas las emisiones y separar programa GM, rol, fuente y referencia. No se habilita nada.

## Fase 15B · Precisión musical y eficiencia ARM64

Orden vigente: Pi 4 Model B 4 GB ARM64 como backend offline; tablet Android como interfaz. Pi 4 es objetivo de ingeniería, no límite de validez científica; no se ha medido el dispositivo. Ver [matriz 15B](RPI4-SCIENCE-MATRIX-15B.md). Dot: recuperación musical, métodos alternativos, familia/rol/síntesis, timbre y auditoría; Codex: implementación y paquete. No modificar rama Codex, maestro ni PRACTICE. Los cortes [220–223](PHASE15-SCIENCE-TRANSFER-INDEX.md) quedan consolidados, [Jersey](JERSEY-REPRODUCTION-KIT-214.md) y Tectonic se transfiere como receta/hash/contrato, no como copia de material privado. [230](TECTONIC-COMMON-230.md) fija el banco Tectonic de cuatro motores. [232](DETTATO-DUAL-BOUNDARY-232.md) recupera ocho identidades completas en desarrollo, sin selección automática ni evidencia de generalización. [231](BP-ONNX-MICROBATCH-231.md) y [233](BP-ONNX-RAW-COHORT-233.md) separan ahorro, paridad de notas e identidad de matrices. Conservar reservas, congelación, referencias no usadas en inferencia y abstenciones. `confidence:null/BLOCKED_FOR_SELECTION`.

[234–236](PHASE15-SCIENCE-TRANSFER-INDEX.md): Endless Road añade un bajo nativo exacto de nuevo productor y dos perturbaciones controladas. El rescate 232 se abstiene en todos los brazos; no se proclama validado. La interpolación por altura falla en la prueba de timbre retenida. Se aísla confusión causal de la rama drum-kit en bajo seco y se rechaza la supresión por coincidencia tonal, que daña la cobertura de percusión en la mezcla. Conservar diagnósticos por rol, instrumento y fuente separados. `confidence:null/BLOCKED_FOR_SELECTION`.

[237–238 · Jersey](DETTATO-DUAL-BOUNDARY-JERSEY-237-238.md): el rescate por dos límites se abstiene ante oportunidades comprobadas de otro productor. La instrumentación exacta de Basic Pitch localiza la falta de evidencia antes de la puerta de ataque en el brazo seco; añadir bombo cambia esa evidencia y la procedencia de Dettato sin justificar cruzar PCM. Conservar como negativo reproducible. No promover la regla, no activar correctores y mantener `confidence:null/BLOCKED_FOR_SELECTION`.

## Fase 15C · Auditoría 027: consenso y continuidad sin interferir con Codex

[Traspaso acumulado 15B/15C](PHASE15B-15C-CODEX-RESUME.md). [239–242](PHASE15C-CONSENSUS-QA-239-242.md) y [243](DUAL-BOUNDARY-ARCHIVE-TRIAGE-EVIDENCE-243.json) consolidan negativos difíciles, integridad de enlace, las 13 oportunidades de Tectonic y el origen de la máscara. El resultado de Tectonic no se presenta como generalización. La siguiente reserva se congela antes de inferir y su ausencia de candidatos no se cuenta como recuperación. Raspberry Pi OS Lite 64 bits, 4 GB, ejecución secuencial offline (presupuesto experimental 2,5 GiB, sin hardware probado). Sin restaurar la rama de Codex, sin selector, sin tocar el maestro ni PRACTICE.

### 246–247 · Referencia causal en un nuevo productor

[MilkyGoose](MILKYGOOSE-CAUSAL-CONSENSUS-246-247.md): 24/27 deltas admisibles y replicados; dos voces con capas de octava no se aplanan a una única etiqueta. En nueve positivos de bajo: Basic Pitch 9/9 ataques, Dettato 0/9 desde RAW. Cero descartes por puntuación, sin exposición para 232; no cuenta como reserva positiva. Buscar una realización que combine descartes reales y oportunidad en ambos límites, no ajustar para esta ausencia de RAW. `confidence:null/BLOCKED_FOR_SELECTION`.

### Fase 15D · orden científico Auditoría 028

Prioridad: recuperación pre-RAW (35 %), DUAL-BOUNDARY-232 congelado (25 %), duración (20 %), atribución (10 %), timbre/ARM64 (10 %). [Tectonic 250/251/253](PHASE15D-TECTONIC-PRE-RAW-250-253.md), [negativos 232/252](DUAL-BOUNDARY-HARDNEG-252.md) y [atribución 254](TONAL-ATTACK-DRUM-ATTRIBUTION-254.md). Mantener Tectonic como desarrollo, MilkyGoose como derivado de referencia parcial y contraste con stems solo para evaluación. Nada de trasladar regiones contrafactuales al proponente. No aprobar sin reserva independiente con casos realmente elegibles y sin regresión por identidad ni falsos nuevos.


### 257 · DUAL-BOUNDARY-232: falso positivo con eco reproducible

[Informe y manifiesto 257](DUAL-BOUNDARY-ARCHIVED-257.md). **No incorporar como selector.** Cinco realizaciones históricas selladas, 14 bajas por puntuación, 13 dentro de soporte, dos propuestas tras todas las guardas. Bass House seco: +1 coincidencia completa con banda dominante (referencia parcial), ninguna identidad perdida en ese eje. Settel con eco: 32/0/0 → 32/1/0, sin pérdidas y con un falso positivo añadido; el seco no propone nada. Esto refuta la suficiencia de las guardas de 232 para despliegue. Conservar Tectonic como desarrollo y Settel L/E como QA negativo; no ajustar las tolerancias sobre él. `confidence:null` / `BLOCKED_FOR_SELECTION`. Rollback: descartar propuestas y conservar GROUPED.


### 258 · Testigo de retardo fuera del ajuste

[HELDOUT-DELAY-WITNESS-258](HELDOUT-DELAY-WITNESS-258.md). **No incorporar como corrector.** Un solo operador aprendido fuera del candidato reconoce 3/3 retardos sintéticos, pero es indistinguible de 3/3 reproducciones PCM idénticas. En Settel E ubica 237 ms exactos y solo explica 2,22 % en el candidato falso de 257. Conservar como QA de ambigüedad y no rebajar la exigencia local. Cero altas/bajas; GROUPED y confianza permanecen intactos.


### 259 · Admisión de contrastes causales de fin RAW

[TECTONIC-RAW-END-ADMISSION-259](TECTONIC-RAW-END-ADMISSION-259.md). **Reproducir diagnóstico; intervención bloqueada.** Dos renders íntegros recién hechos difieren en 585.574 de 604.800 frames. La pareja tonal 7–9 y la de charles también discrepan. El resultado PCM 223/230 congelado no se modifica. En las tres ventanas prematuras el contraste nulo local quedó por debajo de 0,0001 FS, pero eso no demuestra continuidad ni cumple la admisión bit a bit. No restar notas, no promover corrector. Priorizar cadena determinista o nuevo diseño con réplicas nulas antes de ampliar finales.


## Fase 16 · Recuperación neuronal y precisión avanzada

[Índice de fase 16](PHASE16-SCIENCE-TRANSFER-INDEX.md). Mantener `confidence:null` / `BLOCKED_FOR_SELECTION`. [261](LOCALIZED-HARMONIC-FLUX-261.md) es **QA negativo**: la puerta de flujo multirresolución no corrobora los nueve ataques del bajo y acepta modulación y ecos en controles. No integrar ni relajar su puerta. DUAL-BOUNDARY-232 queda congelado con el fallo 257 y Tectonic 259 no sustituye el PCM histórico.

- **260 · A, diagnóstico causal acotado:** [DETTATO-NEURAL-BRANCHES-260](DETTATO-NEURAL-BRANCHES-260.md). Las seis cabezas se mantienen bit a bit con los observadores en 8/8 brazos; sustituir el contexto de la mezcla por el del bajo aislado devuelve 6/7 picos de ataque, cambiar solo el stem directo devuelve 0/7. No implica recuperar notas en inferencia real ni identifica una capa individual. Usar como QA y priorizar localización dentro del camino contextual, no desplegar donantes.


### 262 · Contraste por tramos de Dettato

[CONTEXT-DELTA-262](CONTEXT-DELTA-262.md), **A: diagnóstico causal de laboratorio**. El primer tramo convolucional 0–4 ya cambia el resultado en ambos sentidos. También lo hacen por separado las dos atenciones finales; la GRU final sola no cambia los objetivos. Los trasplantes alteran picos fuera de los objetivos y requieren un donante aislado. No incorporar ni suprimir capas. Próxima prueba: localizar la pérdida dentro de 0–4 o ensayar un testigo conservador a partir solo del PCM original, con fuentes confundibles y reserva nueva.


### 263 · Verificación técnica ARM64 de Codex

[Informe 263](CODEX-ARM64-NATIVE-QA-263.md): CI nativa Ubuntu ARM64 en `87c1f58`, 110 pruebas superadas y una omitida, Basic Pitch ONNX de verdad. Aparte, 8/8 pruebas del servidor y una exportación verificada con el head `79a00cd` en x86-64. No es instalador v0.2.0, marcha física en Pi 4 ni equivalencia entre versiones de ORT.

**Después:** [candidata v0.2.0 experimental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549846158/artifacts/15944962147) publicada. Dot reconstruyó el ZIP interior exacto desde `6a3d9f9` y verificó 126 entradas del manifiesto. No incluye modelos ni wheelhouse; no instalada en Pi 4. El head `26e7fb7` tiene la CI ligera en verde y absorbe 260–261.


### Fase 16B · Cierre 232 y diagnóstico por operador

[Índice de fase 16B](PHASE16B-SCIENCE-TRANSFER-INDEX.md). DUAL-BOUNDARY-232 queda **rechazado como selector automático** y congelado con el control Settel 257. [264](CONTEXT-OPERATOR-SPLIT-264.md) verifica paridad y distingue convolución temporal y mezcla de alturas en 0–4: trasladar solo la segunda rescata los picos del bajo en laboratorio, sin reproducir la pérdida inversa y con numerosos cambios colaterales; la interacción coherente D→P reproduce el contraste bidireccional. No usar donantes ni desactivar capas. CONTEXTUAL-CANDIDATE-AUDIT queda experimental, sin selección ni cambios sobre el motor. `confidence:null/BLOCKED_FOR_SELECTION`.


### 16B · Evidencia acústica disponible en mezcla

Ver [267](OCTAVE-COMPETING-FIT-267.md). El ajuste por parciales exclusivos distingue portadoras graves en el PCM, no eventos independientes de eco o intermodulación. Sin altas en el ámbito Tectonic y sin aprobación. Conservar QA negativo, no introducirlo como rescate ni procesamiento global. El [índice científico](PHASE16B-SCIENCE-TRANSFER-INDEX.md) enlaza los parámetros y evidencias.


### Fase 16C · Aprendiz de candidatos y transferencia de contexto

[Índice 16C](PHASE16C-SCIENCE-TRANSFER-INDEX.md) y [contrato 269–270](FM1-CANDIDATE-LEARNER-DATA-CONTRACT.md). 264/266 se conservan como diagnóstico; 265 queda cerrado como selector. El aprendiz PCM (320 bytes de coeficientes+escala en float64) redujo FP en sintéticos, pero perdió positivos y aceptó copias no identificables. En Tectonic auditó 27 candidatos efectivos de Basic Pitch: nueve oportunidades retrospectivas completas, **cero altas con la logística**; la regla simple genera nuevos FP. Rechazado como selector, no reajustar en los mismos datos. La [cohorte funcional provisional de 15](FM1-PRACTICE-COHORT-16C.md) distingue importaciones y capacidades, sin modificar PRACTICE. Codex `85b0745` incorporó documentación hasta 268, CI 119 PASS+1 omitida; RC1 aún sin publicar en la revisión. Pi 4 física pendiente.


### 271–272 · Ensayos de duración y subgrave seco

[Dos relojes 271](DUAL-CLOCK-STOCK-271.md): Stanley BP obtiene 5 notas completas de comando y 0 de soporte; Dettato pierde sus 16 ataques RAW al llegar a GROUPED y emite 20 eventos de percusión sin fuente de percusión. Xcalibur exhibe finales tardíos en ambos relojes. [pYIN 272](PYIN-SUB-VOICE-272.md): 19/20 ataques correctos (1 FP), **16/20 notas completas de soporte**, frente a 0 de ambos motores en el mismo PCM. No conserva todas las identidades de comando o RAW y no separa fuentes en mezcla; solo método de diagnóstico acotado, no activar. Próximo paso: reserva de otra cadena y atribución temporal preparada antes de comparar, sin reajustar este alcance.


### Cierre de esta tanda · Reserva IDMT y RC1 publicada

[273](PYIN-IDMT-TRANSFER-273.md): pYIN fijo aporta 14 identidades completas exclusivas en cuatro líneas de bajo eléctrico, pero pierde 39 de BP y baja F1 de nota completa de 24,80 % a 23,93 %. No extender el resultado seco de 272 ni unir detectores. [Auditoría RC1](RPI4-V040RC1-INDEPENDENT-QA-16C.md): ya publicada; reconstrucción exacta de 350.059 bytes/139 entradas más manifiesto. En local 1/3 suites completas pasa sin cambios; dos repeticiones fallan solo por ESRCH en la prueba de salida del trabajador, reproducible en 4/10 aisladas y acotada al observador de prueba. Variante local del observador 10/10 y suite 122+1 omitida, sin modificar artefacto ni Codex. Dual offline ARM64 genérico con preparación online y ruta Basic Pitch ONNX parcial; Pi física pendiente.


### 275–276 · Final acústico y dependencia de candidatos emitidos

[275](PROFILED-RELEASE-CENSOR-275.md): cero correcciones válidas en 12 releases compactos y cero cambios en ocho candidatos de los dos bancos secos; dos cambios espurios ante eco. FAIL, no retocar la misma guarda. Los dos bancos 268 se regeneraron por SHA de PCM y referencias. [276](PROPOSAL-CAUSAL-READBACK-276.md): 26 inferencias de supresión individual. En Stanley seis ataques correctos dependen del comando propio, pero cuatro también cambian al retirar otro. La causalidad del detector no es etiqueta de instrumento: usar como QA, nunca contrafactuales como entradas ni pseudoetiquetas. No se activa selección automática.

### Corte 277 · QA de identidades bajo emparejamientos máximos

[MATCH-IDENTITY-ROBUSTNESS-277](MATCH-IDENTITY-ROBUSTNESS-277.md): separar cardinalidad, cobertura segura y ambigua, y pareja única. 689 grafos exhaustivos y cuatro vectores temporales; se conservan los TP/FP/FN en archivos de Tectonic y Stanley. Una referencia de ataque de v2.77 en Tectonic admite dos emisiones. Para Codex: incorporar solo como QA opcional de conservación, sin alterar el evaluador stock ni etiquetar automáticamente. Los posibles cambios de identidad no son pérdidas confirmadas; no se activa selección automática.

### Fase 16D · Candidatos emitidos y evidencia especializada

[Índice 16D](PHASE16D-SCIENCE-TRANSFER-INDEX.md) y [contrato de datos](FM1-EMITTED-CANDIDATE-DATA-CONTRACT.md). [Corte 278](EMITTED-CANDIDATE-CENSUS-278.md): 146 filas de Basic Pitch y Dettato por etapa en cuatro realizaciones derivadas reproducibles. Dos referencias nuevas de altura y soporte en LB302; no hay reserva independiente ni negativos reales inequívocos suficientes: entrenamiento **BLOCKED**. Los desconocidos no son falsos positivos confirmados. [Corte 279](PYIN-EMITTED-PITCH-WITNESS-279.md): la periodicidad confirma 7/8 parejas de ataque admitidas, pero también emisiones sin verdad fuerte. Pasan un armónico espurio y los cuatro ecos indistinguibles de reproducciones deliberadas; no distingue un evento nuevo. No usar como selector ni sustituir motores. `confidence:null` / `BLOCKED_FOR_SELECTION`.

### Fase 16H cerrada · Transkun 2.0.1 (301–302)

[Informe](PHASE16H-FINAL-301-302.md). Único modelo alternativo ejecutado, modelo semi-CRF entrenado para piano, checkpoint oficial 2.0 local. Sobre los WAV completos de Neon y Tectonic, **0** ataques exclusivos correctos frente a Basic Pitch y Dettato GROUPED, sin recuperar ninguno de los 8/1 ataques omitidos por ambos. Tampoco añade una nota completa exclusiva. No incorporar ni reajustar en estos bancos. [Código y QA](phase16h/README.md) como reproducción técnica; `confidence:null` / `BLOCKED_FOR_SELECTION`. Encargo cerrado, sin abrir otra fase.

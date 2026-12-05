# JERSEY-PATTERN-BUS-169–172 | Contrato de admisión por geometría y mezcla

**PASS para el control de geometría en una copia de validación. FAIL para inferir la fiabilidad de una descomposición a partir de un render repetible.** Ningún corrector de duración, rescate o selección se habilita. `confidence:null` / `BLOCKED_FOR_SELECTION`.

## Fuente y recorte

[practice_of_kawaii_jersey_club](https://lmms.io/lsp/23789), de rikimaru_tokyo_japan_hardcore, ficha CC0. Nuevo productor respecto a 166–168. Es un proyecto tutorial electrónico original, no grabación comercial ni prueba de un FM-1. La licencia de la composición no se extiende por inferencia a la muestra de fábrica; no se redistribuye muestra, proyecto, WAV, MIDI ni pesos.

- MMPZ SHA-256 `1ee7f2e9ca0186dc8c01e9571872ce0eb6cb6edb6137bfd73a8f5ab719187acf`, formato de proyecto (LMMS 1.3.0-alpha.1.102+g89fc6c960). Ejecutable fijado LMMS 1.3.0-alpha.2, AppImage `7580e832b9a10041ef632ebf2d70d588f41c31be8c6c80d1f9a96d1c0871298b`, revisión `4e677cb6c6ab7ac8bec221097053753c1eb273e3`, GPL-2.0-or-later. Muestra de bombo `Kicklong.ds` de fábrica `a0c0abc2c0fee35cd7f2ade1798a593fe5212e221cdc298f3ff35da4a7bb32ad`.
- Primer bloque `basses_drop`, inicio nativo tick 6144, 160 BPM, bajo TripleOscillator interno número 10 y bombo AudioFileProcessor 11, ambos en ranura interna 4 (tick 768). Se conserva índice de ranura, se aíslan pistas en copia y se conserva la posición original. Dos renders por brazo con procesos y HOME limpios, `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy AppRun render <stem.mmp> -a -s 44100 -f wav -o <stem.wav>`. Estéreo float32, rango ≤1 FS, sin normalización, mismo recorte absoluto [47,5; 60,0) s y PCM del bloque por separado de RIFF/WAV. Se comprobó que la advertencia exacta del lanzador `ldd: /usr/bin/lmms: No such file or directory` no impedía ejecutar el binario incluido; no se ignoraron avisos de plugins requeridos. Se verificaron los módulos y la muestra en el AppImage.
- Tres brazos S/K/M (bajo, bombo, mezcla) en cadena procesada P y con los inserts de los buses 0/12/13/14 pasados en bypass L. Las seis parejas de entrada inicial fueron completamente repetibles, bajo y bombo no mudos. Descomposición etiquetada en el banco por `max(abs(M - S - K)) ≤ 0,00001 FS`.

## Por qué se abortó el primer banco y cómo se verificó la geometría

**169–170:** el render inicial parecía aditivo en ambas cadenas (picos 4,843e−7 y 5,215e−8 FS), pero reproducía la altura de la primera barra incluso donde cambiaban los comandos. No se usó como banco de transcripción. En [MidiClip::loadSettings de alpha.2](https://github.com/LMMS/lmms/blob/4e677cb6c6ab7ac8bec221097053753c1eb273e3/src/tracks/MidiClip.cpp), cuando falta `len`, el clip de PatternStore toma `beatClipLength`: posiciones de tipo Step y pasos, no el último fin de nota positiva. [PatternStore::play](https://github.com/LMMS/lmms/blob/4e677cb6c6ab7ac8bec221097053753c1eb273e3/src/core/PatternStore.cpp) reproduce módulo la longitud del patrón. El MMPZ original no tenía `len` en los dos clips seleccionados. Una huella PCM reproducible no detecta esta discordancia por sí sola.

**171:** escribir `len=3072` únicamente en esos dos clips de **copias privadas**: coincide con el último fin de notas positivas y con el bloque exterior original. No se movieron ni reescribieron notas. Se reprodujeron las seis parejas y se congeló el PCM y la referencia antes de inferir. Ventanas Hann de 400 ms centradas al 30 % y 70 % de cada comando; proyección p18–70 en rejilla ±35 cents, paso 7; admitir solo si la altura esperada gana en las dos ventanas en ambos bajos solos, amplitud ≥0,002 FS y potencia ganadora ≥1,5 veces rival. Con el mismo medidor, original sin `len`: **3/10** alturas corroboradas; copia con geometría recuperada: **10/10**. Los siete cambios de altura antes perdidos se corroboraron. No se deduce equivalencia exacta con una grabación histórica del autor. No se corrigen motores ni se transforma a posteriori la referencia original.

## Contraste de buses 171–172

Una vez restituida la geometría, P no pasa la prueba de aditividad: pico **0,1210915 FS** en 114 frames contiguos (2,585 ms) y RMS 0,0013035 FS; L pasa, pico 7,451e−8 FS. Aplicar `M-K` como si siempre fuera el mismo bajo solo habría ocultado una diferencia real. No se usó sustracción para producir la referencia de transcripción.

| Única intervención sobre P | Pico residual FS | Prueba ≤0,00001 FS |
|---|---:|---|
| Ninguna | 0,1210915 | FAIL |
| Desactivar Satan Maximiser de máster | 5,215e−7 | PASS |
| Desactivar Bass Booster de la pista de bajo | 4,172e−7 | PASS |
| Desactivar Sidechain Compressor del bus | 0,1210915 | FAIL, tres PCM iguales |
| Desactivar Bass Booster del bus compartido | 7,451e−8 | PASS |

Doce brazos de intervención y 12 réplicas exactas. No se atribuye el fenómeno a un plugin único ni se concluye que los compresores nunca influyan. Cada bypass que lo suprime cambia la cadena o sus niveles. Localización al caso y guardas, no receta para material externo.

## Resultado de transcripción, solo el eje bajo

Diez comandos completos antes de la frontera del recorte, altura corroborada en los dos bajos solos. Evaluación de **tiempos de comando** (inicio ±50 ms, fin ±máx[50 ms, 20 % de duración]), no final audible ni Note Off observado. El censo cuenta por separado todas las emisiones; las tablas usan comienzos <11,70 s, con margen antes del siguiente comando no evaluado, y no interpretan las salidas tonales inducidas por bombo como percusión correctamente identificada.

| Cadena, motor | Inicio TP / FP / FN | Completa TP / FP / FN |
|---|---:|---:|
| Procesado bajo, Dettato RAW | 4 / 9 / 6 | 3 / 10 / 7 |
| Procesado bajo, REPAIR y GROUPED | 0 / 8 / 10 | 0 / 8 / 10 |
| Procesado bajo+bombo, RAW | 10 / 63 / 0 | 1 / 72 / 9 |
| Procesado bajo+bombo, REPAIR y GROUPED | 10 / 64 / 0 | 0 / 74 / 10 |
| Bypass bajo, RAW | 3 / 9 / 7 | 1 / 11 / 9 |
| Bypass bajo, REPAIR y GROUPED | 1 / 9 / 9 | 1 / 9 / 9 |
| Bypass bajo+bombo, RAW | 10 / 60 / 0 | 1 / 69 / 9 |
| Bypass bajo+bombo, REPAIR y GROUPED | 9 / 57 / 1 | 1 / 65 / 9 |
| Procesado bajo, Basic Pitch | 3 / 6 / 7 | 2 / 7 / 8 |
| Procesado bajo+bombo, Basic Pitch | 5 / 13 / 5 | 2 / 16 / 8 |
| Bypass bajo, Basic Pitch | 4 / 6 / 6 | 4 / 6 / 6 |
| Bypass bajo+bombo, Basic Pitch | 5 / 18 / 5 | 2 / 21 / 8 |

En bajo procesado solo, REPAIR descartó por puntuación los cuatro ataques correctos de RAW, incluidas las tres identidades completas. En mezcla procesada preservó 10/10 ataques dentro del eje, pero perdió la única identidad completa mediante una edición de la nota conservada. Basic Pitch cambió las dos identidades completas al añadir el bombo en la cadena procesada (0 conservadas), pese a mantener el recuento 2→2; al añadirlo en bypass perdió las cuatro anteriores y ganó dos distintas. Bombo solo: Basic Pitch emitió 34 y 33 notas totales, sin coincidencias con las diez referencias de bajo. No se asignó ningún timbre ni rol a partir de GM. Las cuatro trazas Dettato conservaron la salida stock; se separan eventos tonales, percusión stock (0/18/0/38, orden procesado solo/mezcla y bypass solo/mezcla) y eventos fuera de WAV. v2.77 no ejecutada en este contraste.

## Entrega para QA

No autorizar `RESTORE-RAW-END`, `RECOVER-RAW-IDENTITY`, unión de motores ni cambio de umbral. Regla reproducible de **admisión**, no de transcripción:

1. Conservar original y manifestar posición, rangos, geometría, dependencias y hash. No admitir por estabilidad PCM sola.
2. Verificar que todas las alturas esperadas del subconjunto marcado se corroboran en el audio, no solo el primer motivo. Si no casan, bloquear puntuación sin cambiar las etiquetas. Probar una sola hipótesis de compatibilidad por intervención y repetir.
3. Certificar sustracción de stems solo tras verificar residual de la mezcla individual en el mismo bus/soporte, dentro de presupuesto congelado. No tratar solos como referencia acústica de mezcla cuando no pasa.
4. Si el agregado no cambia, comparar por identidad antes de declarar «sin regresión». Cero selección por probabilidades internas.

[Manifiesto agregado](JERSEY-PATTERN-BUS-EVIDENCE-169-172.json), SHA-256 `da09134fae3d3fa9f11957f053b52c5ca59b2db8df8db54563f738d35b827afb`. Incluye hashes WAV/PCM, fuente del ejecutable, revisión LMMS, planes, métricas e identidades ganadas/perdidas agregadas, sin labels privadas. Basic Pitch 0.4.0 Apache-2.0, runtime 1.20.1 ONNX CPU, remuestreo polifásico; 0,168–0,413 s tras carga. Dettato 2.0.1/Torch 2.7.1 CPU, términos de la revisión auditada, 74,06–78,15 s / 1.528–1.701 MiB por entrada con dos procesos en paralelo. Tiempos no comparables como benchmark de producto. PR #119 sin cambios, borrador `63d46b96340cac6da9db14f4bf016b712531224d`; maestro sin cambios.

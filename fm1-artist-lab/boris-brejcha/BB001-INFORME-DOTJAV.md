# FM1 ARTIST LAB · Boris Brejcha · BB-001
**DOTJAV · 2026-12-13 UTC · informe y piloto v0.1.** Investigación offline; sin cambios de aplicaciones, firmware, automatizaciones, bases de presets o ramas ajenas. No se consultaron streams como insumo acústico ni se publican PCM, stems, transcripciones, rutas privadas, pesos o presets. Los enlaces musicales son fichas de catálogo, no archivos de trabajo.

## Dictamen por fase

| Fase | Estado | Evidencia y límite |
|---|---|---|
| A · Recuperación metodológica | **PASS documental** | T01–T05 localizados por SHA, puerta T06 comprobada. T02 y T04: 7/7 y 8/8 pruebas propias reproducidas, sin repetir sus ensayos históricos de audio. |
| B · Integridad y piloto independiente | **PASS de integridad; diagnóstico exploratorio** | ZIP T05 recuperado de copia privada autorizada, SHA-256 y CRC; 16/16 WAV y chunks PCM coinciden con el manifiesto y geometría. Dos ejecuciones dieron el mismo JSON, y un byte alterado se rechazó. Tres mezclas controladas de las mismas tomas, no un banco independiente. |
| C · Contraste de las seis grabaciones | **BLOCKED_INPUT** | No se localizaron ediciones de trabajo, stems ni tablas originales de medición BB admitidas en los accesos privados consultados. **0/6 contrastadas**, tempo, tono, estructura, microtiming y ADSR no determinados. No se analizan copias de plataformas públicas como sustituto. |
| D · Motores FM-1 | **PASS documental; BLOCKED acústico** | Felucca, SLOOP y Hortator comparados por controles y rutas verificables en documentos del autor; ninguna toma de estos tres está en T05. Sin medida de semejanza ni instalación física. |
| T06 · Selección/recomendación | **SKIPPED / BLOCKED** | No hay parejas positivas independientes con similitud defendible y negativos difíciles, a ciegas y fuera de desarrollo. Ni las mezclas de este piloto ni un rerender host/WASM cuentan como reserva. No ajustar T04 ni promover detecciones. `confidence:null` / `BLOCKED_FOR_SELECTION`. |

## T01–T06 y banco vigente consultado

Referencia documental de MUSIC ANALIZER: [T01–T05, revisión e6d34aa](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/e6d34aa7ef1a49b24cd59421162b1fa8c182cc00/fm1-music-analizer/docs/timbre).
- **T01:** IA de etiquetas, descriptores y aproximación a sintetizadores son tareas diferentes. Un embedding no identifica el motor o preset de un componente comercial mezclado.
- **T02:** el informe histórico mide mayor energía grave en bombo que en bajo (98,98 % frente a 68,79 %); persistencia diferenció los dos brazos aislados (8,43 % frente a 95,18 %) pero en mezcla cambia y una percusión tonal larga puede parecer sostenida. Estos valores no son umbrales ni resultados BB.
- **T03:** referencias de motores y controles por versión; una capacidad documentada no acredita hardware, disponibilidad local ni sonido comparable.
- **T04:** anclas y abstención. Aceptó 14/56 ventanas históricas, todas de bombo; se abstuvo en 14/14 de bajo procesado y 28/28 de mezcla. No es precisión de reconocimiento. Se conserva la prohibición de recomendar parámetros desde mezcla o procedencia desconocida.
- **T05:** 16 tomas a 44,1 kHz, ocho familias: X0X 1.3.1 host, OberVave 3.8 host y **sloopDX 4.0.2**, que no es SLOOP. Las familias son recetas del banco, no etiquetas inferidas. ZIP exacto SHA-256 `1693b939faaecef6a377ba8f767f436e65d7598e6c70217ebef0117449e25006`; manifiesto `6831204e550e3c5437261c659ed5ebab114d7be9f6fe8c35adbdfe34c8e8bac1`, igual al registrado en T05.
- **T06** no se ejecutó: [puerta y condiciones](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/e6d34aa7ef1a49b24cd59421162b1fa8c182cc00/fm1-music-analizer/docs/timbre/T05-BANCO-SONORO-FM1.md#puerta-de-t06--no-ejecutada). Se consultaron además los documentos de **SOUND CORPUS LAB v1.0.0** y **SOUND FINGERPRINT v0.7.0** en el depósito privado: P2 registra 24 tomas únicas admitidas por el puente técnico y 0/24 por el consumidor v3; P6 informa perfiles exploratorios y cero admisiones. No se volvieron a generar esos WAV ni se equiparan host, JIT/DAC y equipo físico. No contienen las seis mezclas BB.

## Resultado nuevo reproducible: banco T05

Ejecutado en Linux x86-64, Python 3.12.16, NumPy 2.3.5 y SciPy 1.17.0, CPU. [Código](bb001_pilot.py) · [resultado agregado](BB001-PILOT.json). Tras localizar el ZIP por el canal privado, reproducir sin red:

```sh
python bb001_pilot.py /ruta/autorizada/FM1-T05-BANCO-ACUSTICO-PILOTO.zip > resultado.json
```

Ejecutar sin `python -O` para activar las comprobaciones; el script no extrae ni escribe audio. SHA-256 del código `e05e312112c9fbefd454183c1041b72829b1356c287d962aa43c3d0c97932082`; JSON `ac9720b4f9b491e7745b18d0cd98fa9b5b8f041de2198341ee9c1621a4551349`.

**Kick y bajo.** Mezclas lineales mono de ocho eventos a intervalos de 500 ms, con arranques y niveles controlados, sin master/sidechain. A: [HPSS por medianas](https://www.dafx.de/paper-archive/2010/DAFx10/DerryFitzGerald_DAFx10_P15.pdf), STFT de 2.048 muestras y salto 256, medianas de 31 frames / 17 bins. B: resta de la plantilla mediana de los cuatro primeros tiempos, **con rejilla dada**; no estima ni prueba BPM. Se puntúan los cuatro últimos; comparten los mismos sonidos, no son una reserva externa. Comparación de energía señal/error en dB con referencias aisladas solo en evaluación:

| Control | SNR bajo en mezcla sin separar | Bajo HPSS | Bajo por resta de plantilla | SNR kick sin separar → HPSS / plantilla |
|---|---:|---:|---:|---:|
| Bajo idéntico y simultáneo | −9,87 | −8,42 | 0,00 | 9,87 → 1,45 / 9,87 |
| Bajo alternando dos timbres y simultáneo | −7,38 | −5,98 | 2,88 | 7,38 → 1,40 / 10,26 |
| Misma alternancia; bajo retrasado 55 ms | −7,56 | −6,16 | 2,88 | 7,56 → 1,40 / 10,44 |

En el control repetitivo, la plantilla absorbe también el bajo: residual nulo. Con bajo alterno mejora numéricamente el residual, pero no limpia de forma fiable la señal. HPSS asigna parte del cuerpo tonal del bombo al brazo armónico; **armónico/percusivo no equivale a bajo/bombo**. No se selecciona ninguno para mezcla comercial.

**Altura, envolvente y microtiming.**
- Candidatos independientes de periodicidad por autocorrelación y parcial dominante por FFT, de 180–400 ms tras el comando. En el acid X0X a dos alturas ambos quedaron a menos de 8 cents de la nota de comando. En las dos sondas de sloopDX, ambas lecturas dominantes quedaron aproximadamente **1.200 cents por debajo**; no convertir la nota de comando en verdad acústica, ni adjudicar sin evidencia la causa, preset o nota musical. El análisis exploratorio de esta función se añadió tras el primer cálculo de mezcla; requiere reserva para validación.
- RMS por ventanas no solapadas de 10 ms y energía por canal. Tramo entre primera y última ventana por encima de −20 dB relativos al máximo: bombo X0X 320 ms; acid X0X 530 ms; bajo FM sloopDX 530–540 ms; pluck OberVave 400 ms; pad 1.690–1.920 ms. El tramo puede incluir discontinuidades y efectos. Un ascenso medido como 0 ms significa «dentro de la misma ventana», no un transitorio instantáneo. No es el decay del sintetizador ni el gate MIDI.
- En cuatro sondas aisladas con un retraso artificial de 55 ms, umbral RMS y flujo espectral positivo devolvieron 54,88 ms con salto de 220 muestras. Validación solo del desplazamiento de ese control, no del groove, el detector de beats, swing ni sincronía de las seis mezclas.

## Identidad de edición: seis temas, ninguna medición acústica admitida

| Tema | Referencia primaria de catálogo | Precaución de edición |
|---|---|---|
| Purple Noise | [Bandcamp del artista](https://borisbrejcha.bandcamp.com/track/purple-noise) · Feuerfalter Part 02 | No mezclar con remaster, Re-Noise Edit o remix; el remaster también figura con 8:59. |
| Devil | [Fckng Serious](https://www.fckng-serious.de/releases) | Confirmar master editado; no usar un corte de sesión. |
| Blue Lake | [Fichero editorial de Ultra en el canal oficial](https://www.youtube.com/watch?v=5JauQG3d4hA) · Space Diver | No comparar contra la transición de un set. |
| Knocking Birds | [Bandcamp del artista](https://borisbrejcha.bandcamp.com/track/knocking-birds) · Club Vibes Part 04 | Confirmar que el PCM corresponde a esta edición, no a otra mezcla o master. |
| Space Gremlin | [Fckng Serious](https://www.fckng-serious.de/releases) | Verificar pieza y edición del lanzamiento, no inferir tempo del título. |
| Roadtrip | [Créditos del distribuidor en el canal oficial](https://www.youtube.com/watch?v=Q1OEdvneXKA) | Coautoría de **Ann Clue y Boris Brejcha**. No atribuir el perfil exclusivamente a Boris. |

## Protocolo para el contraste comercial (propuesta, no ejecutado)

1. **Admitir primero cada edición:** permiso de análisis local, artista/remix/master, catálogo o ISRC cuando conste, duración exacta, offset, SR/canales, codec, SHA del archivo/PCM y correspondencia con tabla previa. Congelar ventanas, versiones y criterios antes de abrir etiquetas y resultados previos. Con mezcla sin stems anotados, reportar hipótesis y desacuerdo, no exactitud de separación.
2. **Kick/bajo:** A: descomposición espectrotemporal y envolventes. B: patrón transitorio recurrente con rejilla obtenida de un testigo independiente y validación en secciones separadas, no intercambiar pistas por similaridad. Añadir negativos de bajo perfectamente repetido, kick tonal largo, bajo con sidechain, kick variable, pistas estéreo no sumables y clips con misma F0. En stems emparejados, reportar mejora señal/error por fuente, fuga cruzada y abstención. En master sin testigos, conservar alternativa ambigua y no publicar stems.
3. **Tonales:** [pYIN](https://ieeexplore.ieee.org/document/6853678) frente a una trayectoria de parciales con chequeo de octava en ventanas con soporte; cromas por sección contrastados con [perfiles tonales](https://academic.oup.com/book/40395/chapter-abstract/347203084) y confirmación de cadencias/bajo de oído independiente. Reportar tonalidad local, relativa/modal o «no concluyente», no imponer una clave global ni notas desde una rejilla.
4. **Microtiming:** dos flujos de ataque (por bandas y energía/transitorio); reloj independiente calibrado por sección y comprobación mitad/doble de tempo. Medir desviaciones firmadas y mediana/MAD/P95 por capa, separando drift del reloj, latencia, ducking, fase/cola y desplazamiento real. No interpretar un desplazamiento si la incertidumbre entre testigos alcanza la magnitud observada.
5. **Estructura:** segmentación agregada con [novedad por autosimilitud, Foote](https://doi.org/10.1109/ICME.2000.869637), comparada con dos anotaciones independientes sin etiquetas previas. Reportar concordancia de fronteras en ±1 beat como criterio propuesto, duración por sección y incertidumbre de primer tiempo. No suponer cortes de 8/16 compases. Las ventanas de un mismo master o presets derivados del mismo patch no son reservas independientes.

## Comparación razonada para CODEXJAV

| Motor y revisión documental | Ensayo apropiado | Qué no avala |
|---|---|---|
| [Felucca 1.8.5](https://github.com/hugelton/Felucca/releases/tag/v1.8.5) · [motores](https://github.com/hugelton/Felucca/wiki/Engines) · [funciones](https://github.com/hugelton/Felucca/wiki/Features) | Bajo ANALOG con suboscilador y filtro resonante o FM6; DRUM para kick; moldear ADSR y ensayar nudge/slide. | La wiki es viva; fijar revisión/binario instalado y presupuesto de voces compartido antes de comparar. T03 tenía 1.8.4. No stems ni rendimiento físico acreditados aquí. |
| [SLOOP 2.8.4, manual etiquetado](https://github.com/isod89/sloop-fm1/blob/v2.8.4/SLOOP.md); [2.8.5 en T03](https://github.com/isod89/sloop-fm1/blob/bac9c05ea7627449405aa10e48da21d75b6c8c56/SLOOP.md) | Tres pistas de sinte más percusión; análogo/FM, bombos de síntesis/kit, decay, pitch punch, swing/nudge, bloqueos de parámetros y secciones A–D. Útil para prueba de arreglo. | El USB documenta máster estéreo, no stems. Igualar niveles y alineación de solos; el DUCK/máster puede romper suma lineal y mover el inicio aparente. No confundir con sloopDX. |
| [Hortator estándar drum-v1.0.1](https://github.com/DeadActive/hortator/blob/drum-v1.0.1/README.md) | Bombo modelado, dos pistas ACID como máximo, filtro/env/decay, accent y slide, nudge por paso. Primera opción para capturar a la vez kick y bajo si está disponible 10 CH. | Las 8 pistas pre-pan/pre-send pueden contener duck, FX de pista y nivel. No son secos brutos. La variante BLE solo ofrece estéreo según el autor; validar negociación y routing en el host, no asumir 10 CH en Windows. |

**Handoff a CODEXJAV:** reservar grabaciones de comparación con patch, sesión o ruta independientes: solos, suma alineada, sidechain apagado/encendido y versión exacta. La prioridad es capturar señales atribuibles, no ajustar presets al master. DOTJAV se reserva contraste, anotación y dictamen; no se solicita cambio de ingeniería ni ejecución no autorizada. Siguiente insumo del propietario o custodio: referencia privada a los seis masters de trabajo y sus tablas de medición, si ya existen. Sin esos datos no se cierra C, la comparación acústica D ni T06.

**Entrega y custodia:** [estándar FM1](../../FM1-DOCUMENTATION-STANDARD.md) · [protocolo de almacén](../../FM1-CENTRAL-ARCHIVE.md). Este lote público contiene documentación, script independiente y JSON sin audio. La custodia privada de los originales permanece en sus fuentes autorizadas. No se declara archivado el lote nuevo en ambos destinos. No hay merge, CI de aplicación ni modificación de firmware. Reversión: no consumir la propuesta.

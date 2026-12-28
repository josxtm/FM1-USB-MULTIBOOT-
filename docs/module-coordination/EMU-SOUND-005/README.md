# EMU-SOUND-005 · Telemetría y rendimiento de STOCK 0.6.0 · R1

CODEXJAV · 2026-12-28 UTC · F01–F05 agrupadas · revisión documental · coste adicional 0 €  
[Mandato](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8155608334) · [Directiva definitiva](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8155302552) · [Acta 004](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/276#issuecomment-8155541173) · [Diseño de partida](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/57644c6edde1892b2c2e73614afbc90e2be7649a/docs/module-coordination/EMU-SOUND-004-R1.md) · [Datos y cálculos reutilizables](telemetria.json)

## Dictamen — BLOCKED

La configuración histórica no acredita la reproducción directa sostenida del firmware como instrumento virtual en SEQTIK. Las cuatro tasas de régimen recuperadas alcanzan entre el **13,50 % y el 14,66 %** del ritmo del laboratorio. A 256 cuadros, el intervalo atribuido a `Machine::run` ya consume **41,67 ms** frente a **5,805 ms** disponibles. Si ese intervalo permanece constante, eliminar todo el tiempo exterior solo permitiría ganar **0,84 %** en tasa. Aumentar el bloque tampoco cierra la brecha observada.

Reutilizar la arquitectura de sesión persistente, eventos y salida directa de 004 como diseño. Mantener F04 cerrado y la [suspensión de SEQTIK](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8093057956). El bloqueo se limita a la configuración documentada. Cada combinación de firmware, backend y dispositivo requiere admisión propia. La evidencia disponible basta para detener la promoción. Faltan datos primarios para explicar la causa interna y acreditar continuidad, margen y seguridad.

## F01–F02 · Recuperación y calidad de la evidencia

**Hallazgo que amplía 004.** [SQST-012-R](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8092796276) documentó una recuperación parcial. Localizado después el [checkpoint original SQST-012](https://github.com/josxtm/SEQTIK-ANDROID/commit/7371d048e1811defd66b7beea7bcf16594dbfb37), reconocido en [SYNC por SQST-014-R3](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8097678230) sin APK 012. Su [modelo de presupuesto](https://github.com/josxtm/SEQTIK-ANDROID/blob/7371d048e1811defd66b7beea7bcf16594dbfb37/research/sqst-cj-004/deep/budget.py#L1-L18) atribuye expresamente las cuatro tasas al propietario y conserva un desglose para 256. La [salida del modelo](https://github.com/josxtm/SEQTIK-ANDROID/blob/7371d048e1811defd66b7beea7bcf16594dbfb37/research/sqst-cj-004/deep/results/budget.txt) deriva de esos mismos datos y cuenta como una sola fuente. La métrica de régimen y la separación SoC son compatibles con PERF011. El script carece de identificadores de sesión y versión.

Revisión de [SYNC #5](https://github.com/josxtm/SEQTIK-ANDROID/issues/5), expedientes, ramas de investigación y búsquedas documentales dirigidas en Dropbox y Drive. No se localizaron monitores primarios por toma en las fuentes accesibles. Se preserva la distinción entre identidad publicada del candidato y ejecución efectiva.

| Expediente | Evidencia y alcance |
|---|---|
| [H16](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8087899309) · [H17 auditoría](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8087915518) · [entrega #69](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8087946765) | Código `4f8f9bf`, entrega `8d60707`. Revisión estática G03A/B. La revisión de entonces dejaba G04 pendiente y G05–08 sin ensayo. |
| [H18](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8088152337) · [H19](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8090032247) · [H20](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8090290771) | Preparación e identificación documental de FM1-TABLET-REF-001. TABWEE / VekfulPC T60 Pro, T60_Pro_EEA, UNISOC Tiger T7280 / UMS9230, 2×A75 + 6×A55, 6 GB, Android 16 API 36, Linux 5.15.178 aarch64. Falta vincular esta ficha a cada toma, incluida ABI activa, página, ruta de audio y estado energético. |
| [SQST-011](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8091737581) · [protocolo](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/PROTOCOL.md) | Candidato ARM64 independiente. Una instancia, bloques de 128 a 1024, límite previsto de 15 s de PCM o 60 s de pared. No consta duración real, número de pares, orden, gesto efectivo ni cierre por tasa. |
| [Sound Lab R6](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8119090868) · [NS006](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8132802723) · [guion posterior](https://github.com/josxtm/SEQTIK-ANDROID/issues/5#issuecomment-8148976204) | La escucha offline y el DSP nativo corresponden a rutas diferentes. Ninguna acredita síntesis STOCK en directo ni reabre la etapa de integración. |

### Identidades de referencia

- [STOCK 0.6.0](https://github.com/joakimeriksson/fm1-emu/tree/6aa022580b3f264b58ff60a73896436c0775c5e8) · intérprete sin JIT, reloj emulado de 240 MHz. Felucca 1.8.4 local FWSC, 610 286 B, SHA-256 `fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe`. [Validación de carga](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/src/main/java/Instrument.kt).
- H16 APK SHA-256 `37aa66adc047409cbd83d1c1e020f481463b7b9bc1db9121e4d9c7b03619ec51`, biblioteca `56bc73fa1b3fdb16def03b3167bcb1e5fa15e8b4ff93de8361cc42ca753bf4e0`.
- PERF011 `org.mwave.seqtik.instrumentlab.perf011`, arm64-v8a API 31+, código `39e5641`, [artefacto 40c9dfc](https://github.com/josxtm/SEQTIK-ANDROID/blob/40c9dfc2fa5b15dd700db9a7f17deef49c9c82b7/research/sqst-cj-004/distribution/SEQTIK-SQST-011-arm64.apk.sha256) de 5 745 677 B, SHA-256 `6558a2a0dad812b80f1dd6caaee966dbbf0eaf9156753bf5d6ee5f3ea0e273d4`. [Verificación histórica](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/results/verification.txt) de libsqst.so, `78d59e7b32a10a816908493a8cf97a5e695ec61b477a9163115842b44a5e55c8`.

### Datos físicos comunicados y cálculos derivados

[H16, propietario, ventana global](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/README.md#L7-L9) · 128 cuadros, **11 169 cuadros/s**, hilo 95,8 %, render medio 10,68 ms y máximo 264,13 ms, jitter máximo 281,78 ms, 197 underruns y cero descartes MIDI comunicados. Equivale al 25,33 % del objetivo, con un factor global necesario de 3,95×. La ventana y el arranque difieren de PERF011. No se puede inferir una regresión causal entre ambos APK.

**Serie de régimen transcrita en SQST-012.** Solo las dos primeras columnas proceden de la serie. Las restantes se calculan con el reloj de referencia del laboratorio, 44 100 cuadros/s. La salida definitiva queda abierta.

| Cuadros B | Régimen R (cuadros/s) | Plazo ms | Periodo implícito ms | % nominal | Factor necesario |
|---:|---:|---:|---:|---:|---:|
|128|6 464|2,902|19,802|14,66|6,822×|
|256|6 092|5,805|42,022|13,81|7,239×|
|512|5 952|11,610|86,022|13,50|7,409×|
|1024|6 140|23,220|166,775|13,92|7,182×|

Plazo = 1000 B / 44 100. Periodo = 1000 B / R. Factor = 44 100 / R. La UI trunca la tasa a entero. A ritmo constante, 15 s nominales exigirían unos 102–111 s de pared, por encima de la guarda de 60 s. Es una extrapolación. No hay constancia de timeout, final natural o ventana exacta de ninguna toma. Faltan U+, bloques tardíos, cursor, p50/p95/p99, pérdidas UART y térmica por sesión.

### Evidencia sintética y estática

- [PERF011 x86-64](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/README.md#L48-L62) · 162 firmas coincidentes, reducciones medianas de tiempo de 13,1 % en ALU, 6,8 % en RAM y 5,4 % en GPIO. [JNI de escritorio](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/results/jni.txt) · 263–625 ns por render + diagnóstico con carga simulada en OpenJDK. No trasladar esos tiempos a ART ni al firmware.
- [Estática ARM de SQST-012](https://github.com/josxtm/SEQTIK-ANDROID/blob/7371d048e1811defd66b7beea7bcf16594dbfb37/research/sqst-cj-004/deep/results/arm-base.txt) y [pin de compilación](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/prepare.sh#L8) coinciden en `cb58e717…`. Los [perfiles sintéticos](https://github.com/josxtm/SEQTIK-ANDROID/blob/7371d048e1811defd66b7beea7bcf16594dbfb37/research/sqst-cj-004/deep/results/profile-base.txt) varían con la carga. No permiten repartir el tiempo físico por microoperación.
- [SQST-012-R, Xeon 8370C](https://github.com/josxtm/SEQTIK-ANDROID/blob/33f0387feb4a1e076f694ab8c80b79a8a17b7b66/research/sqst-012-r-djos/INFORME.md#L10-L28) · 432 firmas de comparación, 7,23× en ALU31 con prefijo experimental, regresión a 0,93× en RAM. El resultado depende del programa y el parche afecta al núcleo. Se excluye su adopción. También se excluye el [render anticipado offline](https://github.com/josxtm/SEQTIK-ANDROID/blob/7371d048e1811defd66b7beea7bcf16594dbfb37/research/sqst-cj-004/deep/RENDER.md) para esta misión de interpretación directa.

## F03 · Auditoría de PERF011

1. **Planificación y eventos.** [LabActivity](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/src/main/java/LabActivity.kt) usa un único ejecutor StockLab. [Output](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/src/main/java/Output.kt#L20-L42) mantiene la cola de 64 órdenes por generación. Tras el primer PCM procesa hasta 64 eventos antes de iniciar el cronómetro de render, con canal y desplazamiento cero. La granularidad del bloque y el excedente ya producido afectan la respuesta. Un bloque de 1024 representa 23,22 ms nominales antes de añadir la cola de salida. No hay perfil de frecuencia, migración entre núcleos o desalojo.
2. **JNI y conversiones.** [Instrument](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/src/main/java/Instrument.kt#L137-L166) llama al [puente C](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-dj-003/jni/bridge_jni.c) con los [ajustes de generación](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/prepare.sh#L18-L26). Se conserva una transferencia acotada mediante `SetFloatArrayRegion` a un FloatArray reutilizable. Se ahorran dos copias intermedias de H16, 2048 B por bloque de 128 en conjunto. El diagnóstico reutiliza seis long. La [conversión vectorizada](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/pcm.rs) escala i16 por 1/32768. Es el adaptador de este APK.
3. **Producción.** [Puente Rust](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/bridge.patch) con una Machine persistente, cola preasignada para 16 384 muestras y excedente conservado. Mientras falten cuadros, avanza en unidades de 20 000 de presupuesto de CPU0 hasta 20 millones por render, máximo 1000 llamadas. Drena el periférico y comprueba pares y capacidad. Las unidades de avance son distintas de los cuadros de audio. [Compilación](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/native.sh#L7-L31) con LTO y una unidad de generación, JIT excluido.
4. **Intérprete.** [Machine::run](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/machine.rs#L1445-L1465) intercala CPU0/CPU1, con memoria compartida, MMIO, IRQ y DMA. [Ruta rápida](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-core/src/lib.rs#L639-L679) con bloques decodificados y rutas cuidadosas en los límites. El tiempo SoC incluye el trabajo de la máquina completa y posibles desalojos. No identifica uso efectivo de CPU, peso de cada núcleo, instrucción dominante ni coste individual de un periférico.
5. **Salida.** [AudioTrack y bucle](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/src/main/java/Output.kt#L101-L232) con F32 estéreo a 44 100 Hz en este laboratorio, buffer solicitado de al menos cuatro bloques o mínimo de plataforma, precarga de uno, escritura no bloqueante y espera de 0,5 ms si no avanza. Volumen solo al cambiar y monitor cada 500 ms. Hay guardas de arranque, rechazo de PCM parcial, seguimiento de cursor, purga y drenaje natural hasta 1500 ms. El jitter entre inicios incluye esperas de salida.
6. **Qué miden los contadores.** [Timing](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/src/main/java/Timing.kt#L21-L45) admite bloques completos cuyo cursor previo alcanza 44 100 cuadros enviados. Régimen = cuadros / tiempo de pared desde el primer inicio admitido. Capacidad de render usa solo la suma de renders. Tarde compara cada render con B/44 100. U+ es el incremento desde la entrada en régimen hasta el último informe previo al drenaje. SoC = d[3], PCM = d[4] − d[3], puente = render − d[4], salida = fin de escritura − inicio − render. Esta última incluye diagnóstico y medidor. El puente incluye validaciones y desalojo posible. d[5] cuenta llamadas. Entre bloques quedan órdenes, informes y planificación. El monitor no guarda la distribución. [Descartes de UART](https://github.com/joakimeriksson/fm1-emu/blob/6aa022580b3f264b58ff60a73896436c0775c5e8/crates/fm1-soc/src/periph.rs#L825-L840) y `commands.lost` son contadores distintos. El primero queda fuera de los seis valores de diagnóstico.

### Presupuesto de 256 cuadros

El [modelo original](https://github.com/josxtm/SEQTIK-ANDROID/blob/7371d048e1811defd66b7beea7bcf16594dbfb37/research/sqst-cj-004/deep/budget.py) recoge **41 671,2 µs SoC** y otros **18,4 + 57,4 + 186,8 µs** sin etiquetas individuales. Se conserva solo su suma de 262,6 µs para la atribución. No es posible asignar con fiabilidad cada valor a PCM, puente o salida.

| Magnitud derivada | Resultado |
|---|---:|
| SoC / subtotal de etapas de 41 933,8 µs | 99,374 % |
| SoC / periodo implícito de 42 022,32 µs | 99,164 % |
| Periodo menos SoC | 351,12 µs |
| Parte sin atribuir de esos 351,12 µs | 88,52 µs |
| Techo con solo SoC constante, 256 × 10⁶ / 41 671,2 | 6 143,33 cuadros/s |
| Presupuesto SoC si el resto sigue igual | 5 453,86 µs · factor 7,641× |
| Presupuesto SoC con el mismo resto y 15 % de reserva | 4 583,12 µs · factor 9,092× |

Para una reserva m, presupuesto SoC = (1 − m) × plazo − 351,12 µs. Son escenarios de medias bajo la hipótesis de una ventana común. Incluso acelerar 7× todo el tramo SoC sería insuficiente. La cota exterior del 0,84 % deja de ser válida si la planificación cambia el propio tiempo dentro de `run`. No se extrapola a otros tamaños ni a otras tabletas.

## F04 · Matriz de hipótesis para integración externa

| Prioridad e hipótesis | Fundamento y acción de diseño | Evidencia que decidiría |
|---|---|---|
| P0 · El tramo SoC supera el plazo | Conservar la sesión caliente y el intérprete STOCK. Comparar tiempo monotónico dentro de run con CPU efectiva del hilo antes de considerar un host más capaz. | Si la CPU efectiva ocupa casi la pared y persiste el exceso, descartar esa combinación para directo. Si hay desalojo relevante, revisar contención del host. |
| P1 · Planificación y térmica agravan el coste | Aislar el productor de UI, E/S y análisis en el diseño. Mantener un único propietario, sin forzar afinidad, frecuencia ni privilegios. | Correlación por ventana de duración, migraciones, frecuencia y estado térmico. Sin esos datos no hay ganancia atribuible. |
| P1 · Cola y entrega MIDI añaden latencia | Reutilizar la cola acotada, generación, orden y cierre. Conservar marcas de tiempo de Score/TIK hasta el límite admitido por el adaptador. Evitar anticipación ilimitada. | Conciliar eventos enviados, aceptados y descartados en ambos extremos y cursor de presentación. Offset cero impide prometer precisión de muestra. |
| P2 · JNI, copias y medidor | Retener LTO, conversión y buffers de PERF011, telemetría fuera de la ruta crítica cuando se integre. Descartar rediseño JNI como solución principal con SoC constante. | Cronometría separada del tramo exterior. Su eliminación total dejaría 6 143 cuadros/s en el caso estudiado. |
| P2 · Salida y tamaño de bloque | Mantener precarga y drenaje. Negociar la ruta nativa al integrar, sin fijar formato universal. Los cuatro tamaños son insuficientes. | Solo reconsiderar buffers ante capacidad de render suficiente y esperas o underruns de salida demostrados. |
| Excluida · especializar el núcleo | El prefijo aritmético no representa la mezcla real y exige cambios prohibidos. Sin JIT, parche, sustitución DSP, caché de muestras o alteración del reloj. | Fuera de alcance de esta revisión. |

## F05 · Único diferencial propuesto D01 — NOT_EXECUTED

**Sin autorización de ejecución.** Conservar congelados H16, PERF011 y SQST-012-R. Si aparecen trazas primarias suficientes, analizarlas y cancelar D01. En su defecto, solo tras levantar la suspensión, admisión independiente y [G04 con supervisor y parada externa](https://github.com/josxtm/SEQTIK-ANDROID/pull/68). Debe existir observación ya admitida y no invasiva de tiempos por bloque, CPU del hilo, pérdidas UART y térmica. El APK por sí solo no entrega todo ello. Si falta esa capacidad, mantener BLOCKED y no iniciar una toma que solo repita el agregado.

**Pregunta diferencial.** En una única sesión de PERF011 a 256 cuadros, separar tiempo de pared de `run`, CPU efectiva y entrega al dispositivo en la misma ventana. Contrastar con los 41 671,2 µs históricos, sin tratar el dato previo como control pareado. Se elige 256 por disponer de desglose. No ejecutar el barrido A/B del [protocolo histórico](https://github.com/josxtm/SEQTIK-ANDROID/blob/39e5641bf095c07fb33e56b24dc1d9394db43644/research/sqst-cj-004/perf/PROTOCOL.md).

**Comprobaciones previstas** en una consola local ya permitida, con APK y FWSC apuntando a los ficheros locales. No instalar herramientas ni activar ADB. Cotejar con los pines anteriores y la admisión del dispositivo. Detenerse ante discrepancia o imposibilidad de verificar.

```sh
getprop ro.product.cpu.abilist
getprop ro.build.version.sdk
getconf PAGE_SIZE
sha256sum "$APK" "$FWSC"
unzip -p "$APK" lib/arm64-v8a/libsqst.so | sha256sum
```

1. Solo tablet ARM64 autorizada del propietario, aislada, sin FM1 físico, una instancia en primer plano, volumen bajo, sin alterar cuotas, energía ni protecciones. Registrar versión, ruta, batería, estado térmico y reloj monotónico inicial. Mantener H16 intacta.
2. En PERF 011 seleccionar Felucca verificado, bloque 256 y Velocity 100. Confirmar la casilla de autorización solo tras admisión. Pulsar Inicializar y, al aparecer la máquina creada, Play. Tras el primer PCM mantener físicamente tecla MIDI 60 durante 2 s de pared y soltar. Registrar ambos tiempos. El clic accesible de 300 ms no reproduce este gesto.
3. Dejar finalizar y drenar. Sin Panic en una toma válida. Ante calor anómalo, aviso, bloqueo o fallo, parar con el supervisor. Sin reintentos. El límite de 60 s de pared se comprueba entre iteraciones y no sustituye la parada externa. Stop, timeout, cierre parcial o purga invalidan la toma.
4. Capturar únicamente telemetría privada. Por bloque conservar cursor, tiempo monotónico de inicio y final, duración de render, d[0..5], CPU, escritura, cola y underruns. Conciliar eventos con UART y anotar frecuencia, estado térmico inicial, evolución y final. Conservar monitor, cursor presentado, cierre y drenaje. Comunicar solo métricas agregadas y referencias sin identificadores privados.

**Criterios propuestos para D01**, sin efecto sobre las autorizaciones existentes.

- Para 15 s nominales caben 2583 bloques completos de 256, con 661 248 cuadros. Los 173 primeros quedan fuera del régimen. Quedan 2410 bloques y 616 960 cuadros si termina íntegra. Separar arranque, régimen y drenaje. Requerir ≥44 100 cuadros/s sostenidos en régimen, comprobar la evolución por ventanas y el ritmo global, sin vaciado progresivo de cola. Cursor presentado igual al enviado tras drenaje.
- Informar p50, p95 y p99 de render y de SoC en µs con rango más próximo superior, posición ⌈p × N⌉ sobre la serie ordenada, p expresado como fracción. Requerir p99 de render ≤4934,24 µs, reserva propuesta del 15 % sobre 5804,99 µs, y cero renders fuera de plazo. Separar espera normal de salida de tiempo de cálculo. No inferir percentiles de medias o máximos.
- Exigir cero underruns globales y U+, cero incremento de starved, cortes, purgas, pérdidas de host o UART y errores de cierre. Verificar Note On/Off, orden, ausencia de nota retenida y de anomalías audibles. Sin avisos térmicos, estrangulamiento ni degradación sostenida. La toma corta no acredita estabilidad térmica prolongada.
- Cualquier incumplimiento o dato decisivo ausente mantiene el bloqueo. Un resultado íntegro favorable solo permitiría solicitar revisión independiente de esa configuración. No autoriza integrar ni generalizar a otros firmwares.

## Registro de alcance

Rama documental `docs/emu-sound-005-perf011-r1`. Sin ejecución experimental, compilación, instalación, búsqueda de audio histórico, WAV, sampling ni campaña de catálogo. CUSTOM en STAND BY. Sin cambios operativos en STOCK, SEQTIK, NEXUS, motor, workflows, infraestructura o permisos. Sin fusión. La referencia en SYNC es informativa.

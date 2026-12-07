# FM1 MUSIC ANALIZER: auditoría de SloppyLoops y fm1-emu

**Misión P0 · 7 de diciembre de 2026.** Captura sonora automática de firmwares sin modificar el producto.

> **Paquete reproducible:** [descargar el ZIP de la PoC y las evidencias](./FM1-SLOPPYLOOPS-POC-EVIDENCIAS.zip?raw=true) (903.423 bytes). Contiene código, instrucciones, plan, testigos y resultados. Comprobar SHA-256 `b526e75b1bdeaf422047f16f1aa2f6182abbb3340ccbef8b5e82f48980ffcf33` antes de usarlo. No incluye firmware, WAV ni bancos de presets. Es material de consulta: no constituye una tarea ni autoriza integración.

## Veredicto

**Sí, es viable generar un banco offline desde binarios reales de firmware.** La ruta más sólida para una primera fábrica de muestras es **fm1-live nativo, `--bench`, guion por reloj emulado, volcado PCM, envoltura WAV y un adaptador por firmware y versión**. No requiere CUDA. El emulador reproduce el programa cargado; no expone automáticamente los presets ni el significado de todos sus parámetros.

**PASS**: arranque y captura digital reproducible en Linux x86-64 con la release oficial v0.5.1; validación del catálogo para las ocho versiones fijadas; selección de programas, CC, teclas y encoder con testigos visuales/audio acotados de OberVave 3.8. **Documentado, no ejecutado**: binario Windows en MSI y JSON-RPC de la revisión de desarrollo, entre otras rutas. **No validado**: paridad física, prestaciones del MSI ni recomendaciones tímbricas automáticas. **No se ha tocado MWAVE-FM1, no se ha abierto PR ni se ha utilizado el FM-1 físico.** Esto es un estudio autónomo, no reabre T06. `confidence:null` / `BLOCKED_FOR_SELECTION`.

### Niveles de evidencia

- **Ejecutado**: resultado local, SHA y controles en los JSON adjuntos. Nada inferido del contador de instalaciones.
- **Inspeccionado**: código fuente o binario leído; no equivale a haberlo ejecutado. Se indican las diferencias de revisión.
- **Documentado upstream**: capacidad indicada por el autor, pendiente de ensayo aquí.
- **Propuesto**: infraestructura futura; no forma parte del producto.

## 1. Arquitectura y dependencias

[SloppyLoops](https://sloppyloops.io/) aporta catálogo y experiencia de navegador; su [página del emulador FM-1](https://sloppyloops.io/emu/fm1/) identifica el mismo [proyecto fm1-emu](https://github.com/joakimeriksson/fm1-emu). No son dos motores independientes. La web y la opción Band son útiles para escuchar; no son la interfaz de captura de este piloto. Se consultó también la [guía del desarrollador](https://joakimeriksson.github.io/fm1-emu/dev/). El catálogo vivo puede listar otra versión que la congelada, por ejemplo OberVave 3.8 frente a 3.6.1 del catálogo de referencia.

La revisión de desarrollo inspeccionada fue `badaa012777a7d395c7af4a254abedffe622556c` ([fuente](https://github.com/joakimeriksson/fm1-emu/tree/badaa012777a7d395c7af4a254abedffe622556c)); la release ejecutada fue `c7e47c4fcbdaafb4beffa40493da1b2b07ffa263` ([v0.5.1](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.5.1)). No asumir que una opción de la primera existe en la segunda.

- **Cómputo:** `fm1-isa` decodifica pi32v2 a partir de tablas; `fm1-core` interpreta o traduce bloques a x86-64, AArch64 o WASM; `fm1-soc` modela el AC791N, ambos núcleos, RAM/XIP/flash SPI, reloj, temporizadores/IRQ, LCD, ADC, matriz, UART MIDI, USB y unidades digitales DSP, EQ y SRC. Un firmware real aporta la lógica y los motores musicales. El programa no es una emulación eléctrica ni un sustituto de la cadena analógica.
- **Paquetes/estado:** los programas se cargan con recursos y sectores que necesita su versión. Un `.bin` suelto no equivale al `.fwsc` completo. `Machine` organiza estado y periféricos. Algunas revisiones cambian el modelo de reloj o de recursos. La flash virtual y un estado del motor en RAM son capas diferentes.
- **Ejecutores:** `fm1-emu` es el batch de diagnóstico (`--keys`, `--wav`, dumps); `fm1-live` ofrece escritorio y ejecución programada `--bench`/ `--shot`. `fm1-live` usa Rust, minifb, CPAL, midir; la revisión nueva incorpora Tungstenite y serde_json para el remoto, WASAPI para modo exclusivo y selector de ficheros en plataformas soportadas. `fm1-map` mapea controladores.
- **Web:** `fm1-web` compila a WASM y lo ejecuta en AudioWorklet. JavaScript prepara paquetes y persistencia versionada; el JIT de invitado compila a WASM. El panel 3D opcional usa three.js/WebGL y CDN en el fuente inspeccionado. La interfaz web completa no se presume offline simplemente porque el núcleo pueda ejecutarse localmente.
- **DAW:** otra interfaz del núcleo, plugin Rust basado en nih-plug (CLAP) con clap-wrapper para VST3/AU. Sus dependencias y su propia resolución Cargo son distintas. Renderizar en DAW añade temporización, buffer y posible remuestreo por el host, no es la referencia piloto.

## 2. Windows y Linux nativos

La release oficial incluye **dos ejecutables x64** para Windows 10 o superior y otros tantos para Linux x86-64. En Linux se ejecutó el binario publicado y se comprobó su versión de arranque `0.5.1 (c7e47c4fc, 2026-11-14)`. El dinámico observado enlaza ALSA, libc, libm y libgcc, sin biblioteca CUDA. El README de distribución enumera dependencias de escritorio Linux ALSA/X11. En Windows se descargó el ZIP oficial, pasó CRC y ambas cabeceras PE son AMD64 (0x8664); **no se ejecutaron**, no hubo Wine ni acceso al MSI. Upstream indica binarios Windows sin firma y WASAPI en escritorio. El MIDI interno del guion no depende del MIDI de Windows ni de WASAPI.
 
Para recompilar de forma auditable: congelar el commit, Cargo.lock, versión Rust, paquetes de sistema y caché/vendoring. Native Windows: toolchain Rust MSVC y C++ Build Tools, Linux: toolchain Rust y bibliotecas de compilación de ALSA/X11 según el ejecutor. Web: objetivo `wasm32-unknown-unknown`, scripts del repositorio. La PoC usa la release oficial, no una recompilación local ni binarios reempaquetados.

## 3. Headless: distinguir tres mecanismos

| Ruta | Uso | Evidencia |
|---|---|---|
| `fm1-live --bench MS` + `FM1_BENCH_KEYS` | Lotes al máximo ritmo, con reloj emulado. Captura directa del flujo de la salida digital. | Ejecutado, sin DISPLAY ni WAYLAND en la PoC. |
| `fm1-live --shot MS` / `--record DIR` | Revisar pantalla y desarrollo temporal. El modo film añade imágenes y usa otro anclaje de audio con silencio pre-DMA. | Inspeccionado; no se mezcla con la métrica del banco. |
| `--remote PORT --headless` | Bucle interactivo con pantalla y JSON-RPC, entrada, estado y métricas. | Documentado en master; no aparece en la ayuda del binario v0.5.1 probado. Este remoto **no aporta por sí solo exportación PCM** ni es el batch cronometrado. |

El remoto usa WebSocket en loopback por defecto; no tiene contraseña según upstream. Para una API propia mantener aislamiento local y no exponerlo a LAN. En la PoC, una tarea = un proceso con directorio temporal y entrada/salida exclusivas; no se requiere ningún servicio.

## 4. Carga automatizada de firmwares

`--fwsc ruta` carga local y permite fijar bytes. `--fw ID` es una comodidad del checkout, no un registro inmutable. El script de upstream puede recurrir a un paquete nuevo si cambia un enlace. En la PoC, `preparar.py` es la única etapa online explícita; consulta la URL del plan, verifica SHA-256 completo y no sobrescribe archivos. Si la URL devuelve bytes distintos, se rechazan. El paquete del Hub **no se equipara por nombre al build local de autor**. Los paquetes exactos y sus licencias declaradas están enumerados en `plan.json`; ninguno se incluye en el ZIP. No se monta USB físico ni se instala nada.

## 5. Presets: sí por adaptador, no por introspección universal

OberVave 3.8 publica MIDI Program Change y el orden de programas en su [fuente fijada](https://github.com/zvenson/obervave/blob/962f18481dc9d9f0bbea15225c7f9e023cea813c/firmware/src/obv_patches.h). Se comprobó PC **6** → LCD **07 FAT BASS** y PC **16** → **17 SUB BASS**, con misma altura 36, velocidad 96 y mismo gate de comando 650 ms. Se verificaron también PC **20** → **21 CLAV PLUCK**, PC **21** → **22 WOBBLE BS**. En arranque de fábrica, encoder **6 +1** cambió **01 DARK ARP** a **02 POLY BRASS**, verificado por pantalla y control sin encoder. No se infiere que todos los firmwares compartan PC, canales, catálogos o navegación. En un groovebox hay selección de pista, patch, patrón, escena o sample; no son intercambiables.

Orden de preferencia: MIDI o protocolo documentado del autor, ruta panel con testigo LCD, y estado virtual propio cuando exista interfaz admitida. Si el preset no tiene lectura positiva o revisiones claramente identificadas, abstenerse de etiquetar esa toma. OCR puede comprobar texto en el futuro; aquí los paneles se revisaron visualmente y se conservaron hashes.

## 6. Botones, encoders, parámetros MIDI
 
En el guion: `3000:C4@96,3650:C4^` tecla; `3000:GLO,3200:GLO^` botón; `3200:e6:+1` encoder; `2600:mc006` PC por DIN virtual; `2750:mb04a2c` CC74=44 y `2800:mb04750` CC71=80. Al cambiar únicamente los CC del mismo FAT BASS se observó en LCD **131 Hz / reso 30 → 165 Hz / reso 80**, con PCM distinto. GLO abrió GLOBAL con mismo PCM silencioso, y las teclas generaron audio; una diferencia de hash de pantalla sola no acredita un cambio acústico. Los parámetros conservan unidades y dominio (CC, ticks de encoder, valor mostrado), no se sintetiza un rango universal.

El remoto upstream describe `FM1.pressButton`, `turnEncoder`, `sendMidi`, `getLcd`, `lcdHash`, `getAudioMetrics`, `getInfo`, `getEngineState` y `quit`; utilizable para exploración, no un API de parámetros. DIN virtual tiene cola y transporte serial; un timestamp no equivale a llegada simultánea de todos los bytes al motor musical. Para reproducir, congelar origen reloj, orden, esperas, canal, release, lectura y modo. No mezclar nota MIDI y tecla en una captura de timbre aislado: el control de catálogo sí los combina para poder provocar distintos firmwares y no se usa como etiqueta musical.

## 7. Captura WAV masiva

`FM1_BENCH_WAV` produce **PCM sin cabecera**, estéreo, little-endian 16 bits, **44.100 Hz nominales del tap**; se envuelve sin modificar un byte de audio y se verifica relectura y SHA WAV/PCM por separado. La captura empieza donde el emulador empieza a acumular audio DMA, no necesariamente en el origen del guion; 5.200 ms emulados dieron 220.416 tramas (~4,998 s en OberVave normal). No se recorta, alinea, corrige ganancia ni añade silencio en el piloto. Para timestamp acústico de un corpus futuro, verificar el anclaje y caracterizar la latencia por ruta, no restar un tiempo de splash estimado.
 
**No confundir**: `fm1-emu --wav` es otra vía; `--record` es film; `FM1_USB_WAV` + `--usb` captura un stream USB solo si el firmware lo expone, según descriptores y ritmo del endpoint. Su formato no se puede asumir estéreo/44,1 kHz universalmente. La v0.5.1 permite en código USB virtual y envío MIDI por script en `--shot`; En la prueba auxiliar SKIFF 2.7.2 produjo **229.648 tramas USB estéreo a 44.100 Hz**, 5.205 paquetes sin vacíos ni underruns reportados, y **237.312 tramas** del tap DAC en la misma ejecución. Los hashes y el recuento difieren: no intercambiar ambas rutas ni atribuir la diferencia a un mecanismo sin alinear y comprobar. No se probó la salida de DAW. Si se usa DAW, registrar sample rate del proyecto, latencia y si se conservaron bloques y tails.

## 8. Lectura, escritura y persistencia virtual

`--flash` permite partir de una copia privada y guardar al terminar; `FM1_DUMPRAM` produce el estado RAM final, no una API tipada. `fm1-emu` inspecciona direcciones con `--dump`; la integración Rust puede leer estados virtuales, pero una dirección de RAM no demuestra significado ni estabilidad entre versiones. La web persiste por hash del paquete y exporta `.fm1save` con paquete y sectores; `fm1_flash()`/restore es una interfaz interna WASM y restaura antes de renderizar, no equivalente al archivo plano nativo. Preparar migración mediante un adaptador verificado, no renombrar la extensión.

La PoC probó el guardado con botón y arranque posterior a partir de una flash virtual destinada solo a prueba (resultado detallado en la sección de pruebas). No se escribieron direcciones de RAM para cambiar presets. Para un lote real proponer copias mutuamente excluyentes, reinicio base tras cada toma, guardar solo si el firmware confirma, conservar hash de origen/resultado y control negativo sin el gesto. Validar suma de integridad, versión, índices y assets si se estudia un formato. RAM/flash volcadas **no se incluyen** en la entrega.

## 9. Identificación del algoritmo

Hay tres niveles. (1) **Confirmado por código/valor leído**: hash del paquete, ruta versionada y motor señalado por menú o estructura pública. X0X ofrece 303/909 entre sus motores; sloopDX utiliza FM de seis operadores derivada de Dexed y documenta 32 algoritmos. Eso no etiqueta automáticamente cada escena. (2) **Hipótesis acústica**: resonancia, armónicos o envolvente distinguen parcialmente familias, no demuestran el algoritmo, instrumento ni preset. (3) **Desconocido**: firmware cerrado, modo no leído, efectos mezclados o resultados indistinguibles; conservar abstención. No inferir el grafo FM desde una nota ni llamar hardware original al timbre de un firmware inspirado en otro sintetizador.

## 10. Compatibilidad real, acotada al guion

El guion upstream de 8 s, reloj 240 MHz, flash Puya, LCD instantáneo, es la regresión del catálogo. Se ejecutó repetidamente por dos modos en el kernel v0.5.1. **Los 8 pares son byte a byte idénticos en todo el buffer**, no solo en el prefijo, y pasan el prefijo golden de `tests/catalog.json` en la revisión **badaa012…**, que fijó los paquetes elegidos. Esto no es una ejecución de master ni significa pasar su catálogo entero. Todos los paquetes corresponden al SHA de paquete del catálogo congelado (prefijo original); se conserva el SHA completo.

| Firmware | Versión ejecutada | Qué prueba |
|---|---|---|
| X0X | 1.3.1 | Arranque + audio + paridad; no censo de patches 303/909. |
| OberVave | 3.6.1 | Arranque + audio + paridad de catálogo. |
| SKIFF | 2.7.2 | Arranque + audio + paridad; patch/kit no clasificados. |
| SLOOP | 2.8.5 | Arranque + audio + paridad; no se admiten muestras de kit por defecto. |
| sloopDX | 4.0.2 | Arranque + audio + paridad; no se importó banco SysEx. |
| Melodee | 1.6.1 | Arranque + audio + paridad con los recursos de su paquete. |
| AMB-1 | 1.3.3 | Arranque + audio + paridad; el paquete evita el bloqueo de submódulo que tuvo T05 al compilar fuente para host. |
| Felucca | 1.8.4 | Control adicional de arranque + audio + paridad. |
| OberVave | 3.8 | Prueba separada: programa, controles y WAV; no es el golden del catálogo. |

No se probaron el catálogo dinámico completo, firmware de fábrica, todos los engines, todas las rutas MIDI, todos los sectores ni chips alternativos. Boot y nota no certifican grabación de presets, varios núcleos a carga completa, interfases ni USB audio. “Funciona” se debe registrar como una matriz `boot → pantalla → audio → control → preset verificado → persistencia → validación física`, no como un único booleano.

## 11. Rendimiento y paralelización medidos

Linux x86-64, CPU visible AMD EPYC 9V74, 9 hilos lógicos permitidos, glibc 2.41, Python 3.12.16; modo normal JIT/Puya, 240 MHz virtuales. No GPU ni reproducción de escritorio. Los tiempos de proceso del catálogo, con hasta cuatro procesos simultáneos, fueron:

| Firmware | Tramas | JIT, s | Intérprete, s | Golden/igualdad |
|---|---:|---:|---:|---|
| X0X | 344.064 | 3,436 | 17,510 | sí / sí |
| OberVave 3.6.1 | 344.320 | 2,329 | 15,248 | sí / sí |
| SKIFF | 347.520 | 3,800 | 18,237 | sí / sí |
| SLOOP | 345.088 | 3,118 | 15,733 | sí / sí |
| sloopDX | 343.808 | 2,260 | 11,474 | sí / sí |
| Melodee | 336.256 | 4,400 | 20,893 | sí / sí |
| AMB-1 | 346.112 | 3,176 | 14,999 | sí / sí |
| Felucca | 346.368 | 2,659 | 18,776 | sí / sí |

En una segunda prueba se ejecutaron **las mismas ocho tareas (4 recetas OberVave 3.8 × 2)** por configuración. Cada una con 5,2 s emulados, arranque en frío, envío DIN, PCM leído, métricas calculadas, WAV y log escritos. No se generó PPM en este benchmark:

| Procesos | Tiempo total | Tareas/s | Aceleración vs 1 | Pico por proceso muestreado |
|---:|---:|---:|---:|---:|
| 1 | 27,625 s | 0,290 | 1,00× | 120,5 MiB |
| 2 | 14,015 s | 0,571 | 1,97× | 120,5 MiB |
| 4 | 7,869 s | 1,017 | 3,51× | 120,7 MiB |

Las mismas ocho tareas produjeron idéntico PCM al variar de 1 a 2 y 4 procesos. No es un estudio de saturación, térmicas, SSD sostenido ni consumo eléctrico. `VmHWM` se muestreó cada ~25 ms: pico observado por render, no cota de memoria del servicio. Los 24 escenarios con testigo de panel tuvieron hasta 134,7 MiB por proceso. La suma aproximada de cuatro máximos son 483 MiB solo para los hijos de la prueba, no el consumo del sistema. Con millones de archivos pesan también diarios, antivirus, indexación y capacidad del SSD. Modelo de un proceso por instancia, no paralelizar la simulación de una instancia.

## 12. CPU frente a GPU

**CPU/JIT para emular.** El JIT traduce instrucciones invitadas a instrucciones de CPU; el código auditado no ofrece backend CUDA para el CPU virtual, periféricos ni ruta DSP del invitado. La promoción a una GPU no se consigue activando una opción. La GPU puede dibujar el panel del navegador, y en otro componente podría acelerar descriptores/modelos por bloques si se acredita su dependencia y Pascal `sm_61`; no se atribuye al render. Para el MSI empezar con 1, 2 y 4 procesos y elegir según tasa de tareas aceptadas, tiempo sostenido y temperatura. No recomendar cambio de GPU para este problema.

## 13. Licencias y límites de distribución

[Emulador MIT](https://github.com/joakimeriksson/fm1-emu/blob/c7e47c4fcbdaafb4beffa40493da1b2b07ffa263/LICENSE). Conservar su aviso al redistribuirlo y revisar dependencias y plugin por separado. Firmware y assets no heredan MIT. Las licencias de catálogo para las entradas estudiadas declaran GPL-3.0 salvo AMB-1 (MPL-2.0); cotejar con archivo de licencia del autor y **cada preset, muestra, banco, contribución o ROM**. Para X0X, OberVave y sloopDX, el [inventario interno T05](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6e369fe2be7daed5c966e4ce86e37b3fd050ffe9/fm1-music-analizer/docs/timbre/T05-INVENTARIO.json) ya registra la ruta y sus límites. Que se pueda descargar un .fwsc no autoriza redistribuirlo, extraerle activos o publicar sus renders. Firmwares propietarios quedan fuera sin permiso; “bring your own” no cambia licencias. No exportar flash, juegos, material de usuarios, presets propietarios ni muestras de kits por defecto. El paquete de prueba no contiene firmware, bancos ni la biblioteca de muestras; entrega código y evidencia. Se hicieron renders con propósito diagnóstico en el entorno aislado.

## 14. Fidelidad frente al FM-1 físico

El modelo rápido LCD/CPU es más permisivo que la unidad física; el modo `FM1_STRICT` de `fm1-live` cambia timings, alineación y JIT. **Control ejecutado:** el mismo FAT BASS a 5,2 s dio 220.416 tramas en rápido frente a **206.336** en estricto y otro PCM. En estricto tardó **12,400 s** para ese caso. No igualar ni por longitud ni por alineación sin justificar. `FM1_NO_JIT` a secas cambia el ejecutor pero no activa estricto. Por ello la paridad JIT/intérprete no acredita paridad realista y mucho menos física.
 
Diferencias pendientes: reloj efectivo, momento de arranque del DAC, refill y stalls, entradas analógicas/ADC, exploración de teclas y fuerza, dos núcleos y flash, remuestreo, mixer, saturación, EQ/FX y salida analógica. El WAV digital no registra DAC, amplificación, ruido ni respuesta de un conector real. Referencia futura: mismo SHA firmware/patch/canal/gate; captura digital/USB si disponible y analógica a ganancia fija; alinear solo después de preservar fuentes; medir ruido, RMS, retardo, espectro, envolvente y variación entre repeticiones. No se reclama igualdad de preset de hardware ni se enciende la unidad del usuario.

## 15. API local propuesta

**Primera versión recomendada: Python offline sobre el proceso.** La PoC contiene `render()` y un CLI de lotes, no un servidor. Python valida identidades y parametrización, reserva un directorio por worker, mata tareas colgadas, empaqueta PCM sin transformar y produce JSON. Para una cola duradera añadir SQLite con clave de receta canónica, reserva de trabajo, estados `PENDING/RUNNING/PASS/FAIL/ABSTAIN`, salida parcial en staging, validación y promoción por rename, inventario activo por versión/licencia, limpieza de interrupciones y reanudación. Cualquier API HTTP posterior debe enlazar a loopback, no aceptar scripts o rutas arbitrarias de clientes, e imponer presupuesto y lista de firmwares. Nada de ello se ha integrado.
 
**Rust si el piloto lo justifica:** binario autónomo o wrapper del `fm1-soc::machine` para controlar ciclos, leer bloques y evitar reinicios. Puede reproducir la adquisición cronometrada con menos copias, pero es una API interna con acoplamiento al SHA. No producir un fork anticipado. No reutilizar estado entre presets hasta demostrar que reinicio, colas, FX, fases y flash son equivalentes y que batch y frío coinciden. El remoto documentado es una herramienta de navegación y verificación, no un reemplazo del temporizador ni del render.

Contrato mínimo de biblioteca futura: firmware ID, versión, SHA-256 de paquete, commit y SHA-256 de emulador, placa, chip flash, modo, tap, reloj, fase inicial, adaptador y versión, preset y testigo, comandos y unidades, nota, velocidad, gate solicitado, sample rate nominal, canales, tramas, SHA PCM/WAV, licencias y estado de validación. No etiquetar velocidad acústica o duración audible con datos de control. Preservar estados `UNKNOWN` y `AMBIGUOUS`. Separar desarrollo, QA, reserva y capturas físicas, y agrupar por motor/patch, no por notas aisladas de un mismo patch.

## 16. Alternativas y qué conservar del ecosistema

| Vía | Ventaja | Limitación / uso recomendado |
|---|---|---|
| **fm1-live --bench** | Firmware instalado virtual, panel y DIN virtual cronometrados, WAV reproducible indirecto. | Primera ruta multiversión; adaptador y control de procedencia por firmware. |
| **fm1-emu CLI de diagnóstico** | Dump, scripted IO y WAV directo; útil cuando se busca causa. | El ensayo a 200 ms con OberVave terminó con una cabecera y 0 tramas, antes del audio; el intento de 5,2 s no dejó WAV dentro de la prueba acotada. No sustituir a fm1-live. |
| **SloppyLoops / fm1-web** | Ensayo manual de interfaz/catálogo; persistencia, revisiones y portabilidad web. | Mismo núcleo; no es una segunda prueba independiente. El recorrido con AudioWorklet, policies de reproducción y assets web no es base de render masivo. |
| **CLAP/VST3/AU** | Audición junto a una canción y validación de automatización host/tempo. | Otra cadena; solo parámetros de automatización documentados, no presets universales. |
| **T05 DSP HOST y emuladores oficiales por firmware** | Mayor control semántico, acceso a parámetros DSP y capturas más directas; SKIFF ofrece WASM, OberVave su OBV_HOST. | Métodos específicos de autor, a menudo tap seco/mono o mixer distinto. T05 produjo 16 WAV por esta vía, no se recontaron en esta auditoría. Útil para prueba cruzada, no como identidad bit a bit presunta. |
| **FM-1 físico y automatización supervisada** | Reserva de fidelidad e instrumentación real. | Mucho más lento; autorización, cadena y estado físico separados. No sirve de fábrica principal. |

En MWAVE-FM1 solo se consultaron [README y plataforma vigente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/6e369fe2be7daed5c966e4ce86e37b3fd050ffe9/fm1-music-analizer/README.md), inventario/protocolo de T05, [T03](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/11deec22c0c771277189101fd71aa0425f2c14a7/fm1-music-analizer/docs/timbre/T03-MATRIZ.json), y [responsabilidades Knowledge](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/cdd9bde3708985cc0617f87dc332d4326a26c60d/fm1-practice/knowledge-base/MODULE-RESPONSIBILITIES.md). El catálogo canónico no se duplica. La interfaz actual que declara MUSIC ANALIZER (WAV de entrada, eventos CSV) no obliga a modificar el producto para construir esta biblioteca. No se le asigna al proyecto de protocolos ni a PRACTICE el trabajo de render. El manifiesto de esta PoC es una propuesta para revisión, no un cambio de contrato.

## 17. PoC y resultados reproducibles

Descargar fm1-live de [la release oficial](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.5.1), extraer y verificar hash. Python 3.10+ estándar. En Windows, utilizar `python` o `py -3` y pasar ruta a `fm1-live.exe`; no ejecutar `prueba_catalogo.sh` (es Linux) en PowerShell. No se ha certificado ejecución en Windows. Desde la carpeta de la entrega:

```text
python preparar.py --fw firmware obervave38
python render_fm1.py --pruebas
python render_fm1.py --exe /ruta/fm1-live --fw firmware --plan plan.json --only pc06 --only pc16 --only pc06_cc --panel --repeat 2 --jobs 2 --out salida-nueva
```
 
Solo el primer comando consulta Internet. La tanda reproduce 6 WAV, sin necesidad de ver el panel ni usar dispositivo. Los .ppm son testigos opcionales; los archivos de salida originales nunca se sustituyen. `plan.json` fija nueve paquetes, comandos y hashes. `pruebas_integracion.py` compara los datos de las pruebas, verifica lectura WAV y prueba escritura/restauración virtual. `CONTROL-OBERVAVE.json`, `INTEGRACION.json` y `BENCH-*.json` son resultados medidos. `RUTAS-Y-PARIDAD.json` conserva la prueba auxiliar USB y el negativo del CLI diagnóstico; `LCD-CONTROLES.png` muestra los testigos de pantalla. Restauración: borrar solo la carpeta de ensayo y recrear desde los originales; no se tocó una biblioteca anterior, archivos del usuario ni el producto.
 
- **4/4 unitarias**: envoltura y relectura PCM exacta, geometría incompleta rechazada, reconocimiento de silencio, hash erróneo rechazado.
- **8/8** golden del catálogo (16 ejecuciones) con paridad completa JIT/intérprete.
- **24/24** de las ejecuciones planificadas para OberVave 3.8: dos por cada uno de 12 guiones, WAV y PCM exactos y panel con hash idéntico dentro de cada guion. Cuatro guiones son negativos silenciosos deliberados, no “cuatro timbres”; sí se probaron cambios positivos en PC, parámetro, nota y duración de comando. Las tomas no silenciosas registraron cero muestras a escala completa.
- **Persistencia validada en OberVave 3.8**: sin tocar direcciones de memoria, el gesto SAVE con la ruta del fabricante generó una flash virtual distinta de la de control. En los arranques independientes, el mismo comando de nota obtuvo PCM distinto en copia guardada frente a copia fresca. Se verificaron ficheros virtuales de RAM/flash de 1 MiB. No prueba un esquema universal, no certifica que cualquier escena se pueda restaurar en otro firmware.
- **Control estricto explícito**: no pasó paridad con rápido; ambos son experimentos válidos de modos distintos. No seleccionar un modo por parecido retrospectivo a un objetivo.
 
**Recomendación de admisión por toma:** estado no detenido, marco y duración plausibles, testigo positivo de preset en pantalla o telemetría, control paralelo negativo, doble render idéntico donde corresponda, evidencia de versión/receta/licencia y verificación de silencio, clipping y contaminación. Subir de ~1.000 a ~10.000 tomas estratificadas tras esa puerta; no empezar con un millón ni mezclar tomas sintéticas y acústicas como verdad independiente.

## 18. Estimación de millones de tomas

La unidad aquí es **un clip, no una trama PCM**. Proyectar con `clip_count / accepted_clips_per_second`. Estas son extrapolaciones de la pequeña tanda fija en el laboratorio, continuas 24 h, sin reservas, reintentos, térmicas ni pausas. **No son una estimación física certificada del MSI.**

| Procesos | 100.000 clips | 1 millón | 3 millones |
|---:|---:|---:|---:|
| 1 | 4,00 días | 39,97 días | 119,90 días |
| 2 | 2,03 días | 20,28 días | 60,83 días |
| 4 | 1,14 días | 11,39 días | 34,16 días |

PCM16 estéreo nominal 44.100 Hz = 176.400 bytes/s. Con 220.416 tramas por toma de OberVave y cabecera de 44 bytes serían **881,7 GB decimales (0,802 TiB) por millón**, ~2,65 TB para tres millones, sin JSON, checksums ni réplicas. Clips de 2/5/8 s: aprox. 353 GB / 882 GB / 1,41 TB por millón. Un millón de archivos sueltos añade presión de sistema de archivos. Pasar gate primero y luego agrupar en shards con índices y hashes; evaluar FLAC sin pérdida y validar desempaquetado bit a bit. No presupuestar ratio de compresión sin medirlo.
 
En el MSI, proponer un ensayo representativo de 200–1.000 jobs, en modo avión y SSD local, con aparatos MIDI desconectados, 1/2/4 workers, duración real, CPU/RSS/WSS, energía/temperatura, throughput aceptado y posible diferencia PCM frente a Linux. Un factor global de 1,5 por variabilidad haría que **11,39 días de laboratorio → 17,1 días simulados**, no una promesa de Windows. Evitar la explosión cartesiana: 7 firmwares × 80 patches × 24 notas × 4 velocidades × 3 duraciones × 5 combinaciones = 806.400 intentos, aun sin FX. Las celdas iguales, ambiguas o no autorizadas se excluyen antes. Separar ganancia y repetición como QA, no como miles de nuevas muestras útiles.

## Revisiones, fuentes y transferencia

- Upstream [release](https://github.com/joakimeriksson/fm1-emu/releases/tag/v0.5.1): commit `c7e47c4fcbdaafb4beffa40493da1b2b07ffa263`. Paquete Linux SHA-256 `2b4b5cc89bc42edc91dc64830b912633bde35b5fb8a66c173341ed9a851917b7`; `fm1-live` SHA-256 `47587aba833096a6df95439657e0febd15ba40f4128576cbe9e40660a1eea8ab`. Paquete Windows SHA-256 `729be767bfda5b315fadb9e8699bfe51db7e6af5c570b27921194ecc79d89639`; ambos PE en `WINDOWS-ESTATICO.json`.
- Fuente de catálogo: [pruebas golden](https://github.com/joakimeriksson/fm1-emu/blob/badaa012777a7d395c7af4a254abedffe622556c/tests/catalog.json), [catálogo](https://github.com/joakimeriksson/fm1-emu/blob/badaa012777a7d395c7af4a254abedffe622556c/web/firmwares.json), [control de catálogo](https://github.com/joakimeriksson/fm1-emu/blob/badaa012777a7d395c7af4a254abedffe622556c/tools/catalog_check.py), [variables](https://github.com/joakimeriksson/fm1-emu/blob/badaa012777a7d395c7af4a254abedffe622556c/docs/environment.md), [arquitectura](https://github.com/joakimeriksson/fm1-emu/blob/badaa012777a7d395c7af4a254abedffe622556c/docs/paper/fm1-paper.pdf) y [control remoto](https://github.com/joakimeriksson/fm1-emu/blob/badaa012777a7d395c7af4a254abedffe622556c/crates/fm1-live/src/remote.rs).
- OberVave fuente `962f18481dc9d9f0bbea15225c7f9e023cea813c`: [MIDI, panel y memoria del fabricante](https://github.com/zvenson/obervave/blob/962f18481dc9d9f0bbea15225c7f9e023cea813c/README.md). El [paquete 3.8 referenciado en el plan](https://thefirmwarehub.com/fw/obervave-3.8.fwsc) ejecutado se acredita por bytes e identidad visible. No se reconstruyó ese binario desde C para probar equivalencia exacta de compilación.
- [Estándar de documentación del ecosistema](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md); rama científica leída en `6e369fe2be7daed5c966e4ce86e37b3fd050ffe9`. Fuentes públicas consultadas el 7 de diciembre de 2026. Hashes de lo entregado en `SHA256SUMS.txt`.

**Siguiente decisión:** conservar este resultado como prueba de viabilidad. El único salto que recomendaría antes de ampliar es un lote Windows del MSI con OberVave 3.8 y dos adaptadores versionados contrastantes (X0X y sloopDX), seguido de la comprobación de fidelidad con observaciones externas independientes. No se ha iniciado ni programado esa fase. Ninguna recomendación tímbrica se habilita con este estudio.

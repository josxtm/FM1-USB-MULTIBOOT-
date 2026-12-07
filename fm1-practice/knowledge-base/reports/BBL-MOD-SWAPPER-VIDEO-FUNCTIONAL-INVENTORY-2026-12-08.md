# BBL MOD SWAPPER y guía FM-1 — inventario funcional y evidencias

**Revisión documental:** 1.0 · 2026-12-08 (fecha local; consulta inicial 2026-12-07 UTC)  
**Estado:** DOCUMENTADO / PENDIENTE DE SELECCIÓN DEL PROPIETARIO.  
**Alcance:** conservar resultados de la investigación de dos vídeos, facilitar la selección posterior de funcionalidades independientes. No es un guion de desarrollo, una orden, un nuevo módulo ni una autorización de implementación.

## 1. Referencias y control documental

- [Lote CONTRACT v2](../batches/2026-12-08-bbl-mod-swapper-video-evidence.json), commit anterior `0004f2b9e0caf51c7222db3eb971f7dd972b6f51`, blob `edd153f3499d77e4b10c624e761aa6e53ca9aa75`.
- [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), base `docs/fm1-practice`, base SHA consultado `24311a7627e29e6264c98a9ae5ce2811b66629e7`. Este informe amplía el detalle técnico sin duplicar registros del índice.
- [Estándar documental](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md), [AGENTS.md](../AGENTS.md), [CONTRACT v2](../CONTRACT.md), [responsabilidades](../MODULE-RESPONSIBILITIES.md).

### Fuentes primarias de la investigación anterior

| ID | Fuente | Evidencia y revisión |
|---|---|---|
| V1 | [Everything you want from an fm2 this mod ALREADY DOES!!](https://youtu.be/G_-TGSgE2Ec) | MP4 aportado, 11:01, 640×360. Rótulos y demostración visual inspeccionados; audio importado, exportación oral vacía. No afirmar ausencia de voz. |
| V2 | [Guía FM-1 para principiantes](https://youtu.be/7G52RcD3Bdw) | MP4 aportado, 20:32, 640×360. Transcripción oral inglesa recuperada; resumen técnico castellano. Versión de firmware nativo no identificada. |
| S1 | [README del proyecto](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/README.md) | Blob d9702b63f128c7924f26197aa0533c0769a1f595 |
| S2 | [README de código](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/README.md) | Blob c22018fb2b483e06ea88f75f07d817906c375a12 |
| S3 | [Guía de montaje](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/guide/index.html) | Blob 45372d1b0e180fbf447b4db786094222b3a49a9f |
| S4 | [Ports e instrucciones de portabilidad](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/ports/index.html) | Blob ebcb259de5f2584003c5c2c17b6264d4d17a30a1 |
| S5 | [LINK_PROTOCOL.md](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/docs/LINK_PROTOCOL.md) | Blob 7cf4d52edcd20932cc65b20eeefa165d6b319e65 |
| S6 | [terminal.c](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/fm1-terminal/terminal.c) | Blob b7b099c56236b9115aa9de8c53923cc97a31677f |
| S7 | [MIDI.md](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/docs/MIDI.md) | Blob ed0299e3a2a1fa5e433c2915bc6c61f1ab41c5a8 |
| S8 | [roms.rs](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/source/src/roms.rs) | Blob e5a30066dd9a1c926f74580910879b48467b7ca5 |
| S9 | [BBL JAM BOX nativo, README](https://github.com/UnkleBlairy/BBL-JAM-BOX/blob/main/README.md) | Blob f2d5afe0aa7923017fa4b0ff1745cf028bb2e306 |

Los blobs identifican el contenido inspeccionado en la investigación anterior; enlaces de rama pueden evolucionar. No son SHA de commit. No se publican MP4, transcripciones literales ni proyectos privados de transcripción. No se afirma una nueva revisión del upstream en esta consolidación.

## 2. Arquitectura observada

Teensy 4.1 (Cortex-M7, 600 MHz), runtime Rust y ports C ejecutados fuera del FM-1; SD FAT32 para ROMS/SAMPLES/DATA/STATES; PSRAM opcional; Audio Shield opcional para entrada de línea. El FM-1 lleva un firmware terminal específico y presenta pantalla, controles, LED y altavoz a través de USB. No es la ejecución simultánea de firmwares nativos en la flash original ni un simple flasher externo. El instalador contempla retorno a V15. La guía DIY exige cableado/soldadura al Teensy, aunque el FM-1 no se abra. El kit comercial preensamblado es otra modalidad. No se acredita que una Raspberry Pi pueda sustituir directamente al Teensy, ni que el sistema opere con el firmware original sin cambios.

S4 mostraba 122 ports: cinco probados por su portador (BBL Jam Box 1.0.1, Felucca 1.8.1, JIANT FM 10.8.42, SLOOP 2.8.5, X0X 1.3) y 117 sin probar según dicha tabla; no se acredita validación independiente. S1 contiene un resumen anterior con versiones diferentes. Los ports no equivalen a firmwares nativos; no se incorporan como entradas duplicadas del catálogo central.

## 3. Inventario de funcionalidades independientes

Los identificadores siguientes son **referencias documentales**, no órdenes, prioridades ni fases de STEPPA. Los proyectos citados son posibles interesados conceptuales, no asignaciones de permisos ni destinos del índice. Todas las filas quedan pendientes de selección expresa.

**Nivel:** D = documentado por el autor; C = contrastado con código inspeccionado; V = observado/anunciado en vídeo; H = hipótesis de aprovechamiento. Ningún nivel representa prueba física propia. Los tiempos V1 son aproximados, procedentes de inspección de fotogramas.

| ID | Funcionalidad | Evidencia | Posible relación con proyectos | Límite o incógnita |
|---|---|---|---|---|
| BBL-01 | Ejecución externa de firmwares y HAL adaptada | S2,S4 (D) | ZERO W, PRACTICE, Emulator/QA | Portabilidad ARM Linux/RPi no acreditada; ABI, temporización y dependencias distintos. |
| BBL-02 | Biblioteca de ROMs y selector de firmware | V1 00:08–00:45; S3,S8 (V,D,C) | ZERO W, MULTIBOOT | R1 específico del Teensy; no intercambiable con FWSC. |
| BBL-03 | Cambio rápido sin ciclo manual de alimentación | V1 00:45; S3,S8 (V,D,C) | ZERO W, MULTIBOOT | Cambio de slot Teensy; no demuestra flash segura ni arranque múltiple en FM-1 nativo. |
| BBL-04 | Snapshots de estado, guardado/recuperación y patrones múltiples | V1 01:15–02:00; S3 (V,D) | PRACTICE, ZERO W | Cobertura y serialización por port; no demuestra captura universal de RAM de FM-1. |
| BBL-05 | Grabación de sesiones completas a SD | V1 02:15 (V) | MUSIC ANALYZER, PRACTICE | Formato, límites y continuidad no verificados. |
| BBL-06 | Reproducción de grabaciones desde SD | V1 03:00 (V) | PRACTICE, MUSIC ANALYZER | Compatibilidad y sincronización sin confirmar. |
| BBL-07 | Sample Lab: importar, recortar, almacenar samples | V1 04:00–04:30; S3 (V,D) | PRACTICE | Formato WAV documentado; límites por port. |
| BBL-08 | Entrada de línea y captura de instrumentos externos | V1 06:45; S3 (V,D) | MUSIC ANALYZER, PRACTICE | Audio Shield opcional; no equivale a entrada analógica del FM-1 original. |
| BBL-09 | Multisampling automático y bibliotecas de instrumentos/VST | V1 07:45–08:15 (V) | LINK, MUSIC ANALYZER, PRACTICE | Disparo MIDI, duración, niveles, mapeo y formato por verificar; compatibilidad VST anunciada, no universal. |
| BBL-10 | Grabación de loops, one-shot, repeat, overdub | S3 (D) | PRACTICE | Audio Shield y PSRAM para loops según guía; límites compartidos entre seis pistas. |
| BBL-11 | USB multipista: stems, máster y retornos de efectos | V1 09:30–09:45; S4 (V,D) | STEPPA, ANALIZER, MUSIC ANALYZER | 18 canales en instrucciones; mapeo/descriptores/ALSA y disponibilidad real pendientes. |
| BBL-12 | Mezcla y efectos independientes en DAW | V1 09:30–09:45; S4 (V,D) | MUSIC ANALYZER, PRACTICE | Doce pistas visibles en DAW no implican doce canales físicos. Plugin y versiones por contrastar. |
| BBL-13 | Transporte CDC y framing binario | S5,S6 (D,C) | ANALIZER; SCREEN consumidor | Protocolo distinto de fm1-base/Big Screen; uso completo requiere tráfico bidireccional. |
| BBL-14 | Pantalla remota por spans RLE RGB565 | S5,S6 (D,C) | ANALIZER, SCREEN | Depende de firmware terminal; no equivale a espejo genérico del FM-1 nativo. |
| BBL-15 | Teclas, botones, encoders, LED y telemetría de estado | S5,S6 (D,C) | ANALIZER, SCREEN, LINK | Discrepancia de offsets de I; revisión exacta y captura real pendientes. |
| BBL-16 | Audio terminal PCM, FIFO y sincronización | S5,S6 (D,C) | ANALIZER, MUSIC ANALYZER | 44,1 kHz PCM16 estéreo; reloj FM-1; no confundir con interfaz multipista del Teensy. |
| BBL-17 | MIDI USB bidireccional y TRS IN reenviado | S7 (D) | LINK, STEPPA, ANALIZER | Hooks por port, SysEx descartado en parser TRS descrito; discrepancias de revisión con S5/S6. |
| BBL-18 | Procedencia, compilación y verificación de ports | S2,S4 (D) | Knowledge Radar, PRACTICE, Emulator/QA | Licencia, commit de origen, prueba por port y hardware deben conservarse. |
| BBL-19 | Validación de imágenes ROM y recuperación ante copia interrumpida | S8 (C) | ZERO W, MULTIBOOT | Magic FM1ROM02, CRC32 y tag final específicos de Teensy. No acredita seguridad de bootloader FM-1. |
| EDU-01 | Guía visual de controles del firmware original | V2 02:54–10:16 (V) | PRACTICE | 128 presets, seis operadores, menús y secuenciación; versión nativa no identificada. |
| EDU-02 | Instalación y advertencias de actualización | V2 10:16–12:07 (V) | PRACTICE | Tutorial observado, no autorización de instalación. |
| EDU-03 | Ayuda contextual, pistas, undo y granular de Mutable Dreams | V2 12:07–15:05 (V) | PRACTICE | Seis pistas, pulsación larga, reasignación de controles; confirmar por versión. |
| EDU-04 | Práctica de primera percusión y bajo en SLOOP | V2 15:05–20:00 (V) | PRACTICE | Cuatro pistas, percusión pista 4; combinación SELECT/SAVE por verificar. |
| EDU-05 | Representación visual contextual del panel y sus controles | V2 (V,H) | PRACTICE, SCREEN | Metodología observada; adaptación de GUI sería una decisión posterior. |

## 4. Especificaciones y discrepancias preservadas

### Transporte BBL
S5 define cabecera `A5 5A TYPE LEN_LO LEN_HI`, payload de longitud declarada y tipos desconocidos ignorados. S6 limita el payload a 4096 bytes; no se aprecia CRC de paquete en ese framing. `A`: 128 frames estéreo PCM16 little endian (512 bytes) a 44,1 kHz. `L`: spans y RLE, píxel de 2 bytes high-byte first, anchura de panel 240, longitud de span entre 1 y 240 y límite horizontal. `D`: 45 bytes de LED. `Z`: generación y reinicio FIFO. `I`: controles y estado cada 4 ms. `R`: petición de pantalla completa. S7 menciona `M` para MIDI TRS, pero la revisión de S5 no lo enumera. No unificar versiones sin comprobarlas.

S5 anuncia 30 bytes en I pero enumera 28. S6 líneas 717–738 confirma 30 bytes con reset en offset 27, boots en 28 y generación en 29. Esto es una discrepancia documental, no un fallo de ejecución demostrado. S6 emite I y R; una operación completa del terminal no es RX ONLY. La inspección pasiva de capturas ya existentes es conceptualmente distinta de iniciar enlace o enviar comandos.

### Audio multipista
S4 menciona 18 canales: máster estéreo, hasta seis stems estéreo, delay y reverb estéreo. Es un mapa lógico, no una enumeración física confirmada. La documentación no acredita que el firmware nativo del FM-1 entregue 18 canales ni que sean los mismos diez canales objeto de STEPPA. Los archivos `source/docs/MULTITRACK.md` y `source/ports/common/teensy_stems.h` devolvieron 404 durante la investigación: no se acredita el descriptor USB, orden físico, sample rate de esta interfaz, formato, o compatibilidad ALSA. El flujo PCM terminal de S5 es independiente. Las pistas separadas podrían facilitar bancos controlados de MUSIC ANALYZER, pero no separan por sí mismas canciones comerciales mezcladas.

### ROMs y licencias
S8 documenta slot 0 menú y slot 1 port; cabecera de 512 bytes, firma FM1ROM02, longitud, CRC32 y tag de validez escrito al final de la copia. No equiparar estas garantías a las del FM-1 original. S2 indica GPL-3.0-only para runtime y cambios del port y MPL-2.0 para terminal; cada firmware conserva licencia/atribuciones. No se ha copiado código de terceros.

## 5. Registro de validación y bloqueos

| Comprobación | Resultado |
|---|---|
| Lectura de lote y PR #148, revisión 0004f2b | PASS |
| CI inicial 47942276400 y 47942276412 | FAIL: targets inválidos. Corregido solo en lote, sin cambiar registro. |
| [Knowledge Synchronizer 47942412457](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47942412457) | PASS para 0004f2b |
| [Shared Catalogue 47942412266](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47942412266) | PASS para 0004f2b |
| Transcripción voz V2 | Recuperada; resumen castellano, no publicación literal. |
| Transcripción voz V1 | BLOQUEADA: exportación sin palabras. Rótulos inspeccionados conservados. |
| Archivos específicos multitrack | BLOQUEADO en consulta previa: 404. |
| Compilación, fixtures de producto, captura USB física, pruebas propias | NO EJECUTADO; no forman parte de esta orden documental. |
| Integración de aplicaciones, merge y adopción por nodos | PENDIENTE; no se presume a partir de CI. |

Los destinos del lote siguen siendo únicamente practice/analyzer. SCREEN consume compatibilidad de ANALIZER. LINK, STEPPA y MUSIC ANALYZER se mencionan como interesados conceptuales sin ampliar registros. No cambiar firmware, hardware, bootloader, QueryGate, código de producto, fases STEPPA, horarios, nodos ni permisos. No enviar TX ni iniciar experimentos.

## 6. Punto de decisión del propietario

**Las 24 funcionalidades quedan documentadas y sin seleccionar.** Cuando el propietario indique uno o varios IDs, podrá prepararse un guion individual por funcionalidad con alcance, dependencias, evidencia, restricciones y criterios de aceptación. No se crean esos guiones en esta revisión. No implica compra, montaje, autorización de desarrollo, ni activación de ningún nodo.

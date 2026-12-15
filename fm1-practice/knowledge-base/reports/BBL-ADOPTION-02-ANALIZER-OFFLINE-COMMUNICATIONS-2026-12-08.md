# Guion maestro específico 02 — ANALIZER: decodificación offline BBL
Fecha local 2026-12-08. Estado: diseño preparado, modelo aislado ensayado; implementación Kotlin, compilación y prueba física pendientes. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148). [Fase 2](BBL-RESEARCH-PHASE-02-COMMUNICATIONS-2026-12-08.md) blob 533a021be5300c05a707c109d51a2b7921ad4e02. Alcance BBL-13/14/15/16/17, no fase STEPPA. Head de entrada 77cba5c2e2096c9226374359d156966e2015b427; CI anterior [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48019203691) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48019203647) PASS comprobados en actualización precedente. No fusionar, no cambiar producto ni permisos.

## 0. Reutilización y revisión de fuentes
Se consultó FM1-UNIVERSE.json en main, revisión 1.2.0 blob b6d6725b664b1be718f849f243c8b89c8d8e5f50 (descriptivo, no otorga permisos); indica rama feat/fm1-analizer-android y ruta fm1-analizer. Primer intento con fm1-analyzer en main devolvió 404: resuelto usando ruta canónica. Fuentes efectivamente recuperadas en feat/fm1-analizer-android:

| Archivo bajo fm1-analizer | Blob |
|---|---|
| README.md | 1d382f32f6dbac0a5c6f0d9b7c8583d03e4b6e44 |
| ARCHITECTURE.md | 0ec8089a34320277953c94d6fcce55d4ff666621 |
| SECURITY.md | 24fb18c75c1ca90f698d3a95192279dd5c1b0b4f |
| docs/PROTOCOL_SPECIFICATIONS.md | 77f5961426a3622c6e2752abab1851fdab7bad55 |
| core/src/main/kotlin/com/josxtm/fm1analizer/OfflineCapture.kt | f1c605fc6c3c9a52c20beef29cfebf8555c14406 |
| core/src/main/kotlin/com/josxtm/fm1analizer/Analyzer.kt | ec9beb2074a12198447aa6a313f6d400c87efcf5 |
| core/src/main/kotlin/com/josxtm/fm1analizer/QueryGate.kt | 29ba6670886ec11145dc96554c3941a7a8014644 |

Fuentes BBL fijadas en fase 2: main.rs 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0, terminal.c b7b099c56236b9115aa9de8c53923cc97a31677f, LINK_PROTOCOL.md 7cf4d52edcd20932cc65b20eeefa165d6b319e65, MIDI.md ed0299e3a2a1fa5e433c2915bc6c61f1ab41c5a8. Se reutiliza informe detallado; no se reejecuta firmware upstream.

Infraestructura actual: Android Kotlin/Compose, núcleo JVM, OfflineCapture, Journal, Discovery, Analyzer, MidiFramer, FrameBuffer/LatestFrame/MirrorPackets, importador documental y SharedCompatibilityPanel. OfflineCapture trata BIN no FMA1 como flujo MIDI; Analyzer separa RX/TX MidiFramer, GAP reinicia ambos y cobertura. No enviar BBL CDC al parser MIDI. Reutilizar almacenamiento, presentación y conceptos de cobertura solo tras inspeccionar contratos reales, no reinterpretar FMA1 ni cambiar formatos existentes. QueryGate solo autoriza ensayo Atlatl según reglas actuales; intocable. No abrir puerto CDC, DTR, enumeración activa o transporte; modo offline exclusivo. Una observación TX importada es evidencia histórica, nunca envío.

## 1. Diseño y límites
Entrada propuesta explícita BBL offline con manifest de formato, origen (synthetic/captured), revisión, topología terminal-link o mux, dirección lógica por registro, orden, timestamp si existe y hash. Rechazar archivo desconocido o límites excedidos; validar antes de incorporar sesión. No asumir RX/TX del observador igual a dirección del enlace. Dos parsers incrementales independientes con límites 4096 hacia terminal, 295 hacia Teensy; no autodetectar por VID/PID o magic aislado. F mux separado y inicialmente opaco. Salida observacional sin callbacks de transporte. Sin perfiles operativos ni nuevos IDs autorizados de protocolo; identificador de diseño bbl-terminal-offline únicamente local.

| Tipo | Tratamiento inicial estricto (política propuesta, no equivalencia upstream) |
|---|---|
| A | 512 bytes, 128 frames PCM16LE estéreo, 44100; guardar observación no audio real medido |
| L | spans RLE RGB565 BE; validar paquete entero antes de aplicar |
| D | exactamente 45, conservar bruto y documentar campos |
| Z | exactamente 1, observar generación; no enviar respuesta |
| I | exactamente 30, LE, deltas i8; 28/31 desconocidos, no completar por inferencia |
| R | vacío, registrar petición observada; jamás responder |
| M | bytes MIDI observados; emisor TRS pendiente; sin reenviar |
| C,T,F,otros | conservar opaco y contexto; no dispatch ni interpretar comandos |

Un gap explícito, truncamiento al final, dirección desconocida o cambio de sesión invalida continuidad; conservar última imagen marcada obsoleta, cobertura nueva 0. Z puede indicar nueva época: política conservadora de invalidación pendiente de prueba integrada. Sin secuencia global ni CRC en BBL: no inventar contador de pérdidas ni deduplicar I idénticos. No buscar magic dentro de payload válido. Un framing plausible puede absorber trama siguiente tras pérdida no marcada; advertir incertidumbre. Cobertura= píxeles vistos desde último gap, no garantía de cuadro simultáneo ni frescura. No publicar compatibilidad física. Diferencias upstream deliberadas: estricto rechaza run mayor que span, paquete parcialmente inválido y longitudes extendidas aunque receptor las tolere; preservar bruto para investigación, no alterar firmware.

## 2. Fases propuestas
A0 fijar revisión del producto y upstream; inventariar API de Journal/FrameBuffer, límites, regresiones existentes y CI. No repetir investigación fase2; usar referencias y hashes.
A1 BBL-13: parser aislado Kotlin/JVM, sin dependencias Android/USB, corpus sintético de fragmentación, ruido, oversize, gaps, límites, dirección y truncamiento; importación explícita no MIDI. Validar cuota de archivo, memoria, longitud y tiempos; sin migrar archivos previos. Fuzz determinista con semilla y límites; no afirmar cobertura total.
A2 BBL-14: decodificador L por span y transacción de paquete; 240×240, 57600 píxeles y máscara de cobertura; pruebas de 3 patrones fase2 y casos adversos; reusar FrameBuffer solo si respeta atomicidad y espacio de nombres. Comparar pixeles y cobertura, no FPS físico. F mux queda pendiente.
A3 BBL-15: I y D, offsets documentados, estados vs deltas, gen, contador modular u32/u16. No inferir tensión de batería a partir de ADC, ni reconstruir acciones perdidas. D no es PanelTelemetry existente por defecto.
A4 BBL-16: interpretar A PCM, Z e I correlacionados únicamente en época válida; métricas de ocupación y discontinuidad. Separar tiempo de vuelo estimado de latencia física; no confundir 2048 target/4096 manual con latencia. No exportar 18 canales ni asumir multitrack.
A5 BBL-17: M como flujo observado; reutilizar MidiFramer solo por adaptador sin transporte y comprobar running status, realtime, límites y separación de origen. USB MIDI 1.0 distinto de bytes TRS; no acreditar emisor M. No activar SysEx ni enviar.
A6 integración y aceptación futura: nueva entrada offline explícita en UI, conservar imports anteriores; fixture con timestamps declarados, hash, origen y errores; pruebas unitarias core, Android compile/lint y regresión QueryGate existente; verificar ausencia de ruta hacia Transport, no modificar política; evidencia física=false, allowsTx=false. SCREEN solo candidato consumidor de resultado revisado por ANALIZER; no integración automática, no modificar compartidos o STEPPA. Antes de captura física, autorización separada y diseño de observación pasiva: RX ONLY lógico no garantiza que abrir CDC no emita control USB. No realizar ahora. Sin APK nueva sin autorización.

## 3. Ensayo de diseño ejecutado
29/29 PASS en JavaScript puro sobre modelo nuevo en memoria, no Kotlin, hardware o firmware. Casos y vectores (hex cuando se indique):
- fragmented: alimentar I de 30 bytes valor1 byte a byte; una trama.
- asymmetric_limit: M longitud296 en receptor295, error.
- audio_frame: A512, tamaño512.
- magic_in_payload: L [00 00 01 00 A5 5A], magic preservado.
- gap_flush: cabecera L len6 + byte01, gap, Z01; Z recuperado.
- gap_count: 1.
- last_pixel: L EF EF 01 00 F8 00 aceptado.
- rgb565_be: pixel57599=63488.
- coverage: 1.
- overlong_rle: 00 00 01 FF F8 00 rechazado.
- atomic_reject: 01 01 01 00 07 E0 F0 00 01 00 00 00 rechazado.
- atomic_no_change: máscara241=0.
- literal_truncated: 00 00 02 01 00 00 rechazado.
- zero_span: 00 00 00 rechazado.
- full_coverage: 240 filas, payload por fila [y,0,240,255,0,31,239,0,31] decimal; 57600.
- gap_invalidate_coverage: máscara a cero.
- gap_preserve_last_pixels: pixel0=31.
- I_fields: vector30 bytes, notes=0x80000000, enc0=-127, played=0xffffff80, und=65535, fifo=2048, gen=255; resto0; decodificación correcta.
- I_28_reject, I_31_unknown_revision: null.
- counter_wrap: (128-0xffffff80) mod2^32=256.
- PCM_order: 00 80 FF 7F +508 ceros => -32768,32767,128.
- PCM_bad_length: 511 rechazado.
- wrong_direction: I hacia terminal opaco.
- M_observation_only: M desde terminal len3 candidato.
- C_never_dispatched, F_mux_not_terminal, unknown_type: opacos.
- duplicate_no_sequence: dos I idénticos => dos observaciones.

Método reproducible: frame=[A5,5A,typeASCII,len&255,len>>8,...payload]; parser acumula hasta 5+len, reinicia por gap o longitud superior a límite; conserva payload aun si contiene magic. decodeL itera y,x,n, exige y,x<240,n>0,x+n<=240; cada token k=(h&127)+1, si bit7 lee un color BE y repite, si no lee k colores BE; rechaza exceso o truncamiento; acumula patches y solo aplica tras validar paquete completo. Framebuffer Uint16Array(57600), máscara Uint8Array(57600). I DataView LE offsets 0,8,19,23,25,29 según informe; A DataView int16 LE offsets0,2. Clasificador solo tipo/dirección/longitud exacta, M longitud<=295; no ejecuta acciones. Ensayo de M solo clasificación, no parser MIDI dinámico ni demostración TRS. No se ejecutó fuzz, Kotlin, APK, ni se hizo prueba de aislamiento del producto; son criterios futuros. Cero conexión y TX en ensayo. Total histórico 265+29=294 comprobaciones heterogéneas; no cobertura de producto.

## 4. Cierre
Guion 02 preparado, no implementado. 29/29 en modelo. Pendientes: Kotlin/corpus persistente/CI producto, validación de capturas reales, revisión CHOA y autorización posterior. No cambiar firmware, SCREEN, STEPPA, QueryGate, mapas, permisos o destinos; no fusionar PR. Solo este informe añadido a KB. Siguiente guion 03 persistencia y recuperación. CI nuevo por SHA propio.

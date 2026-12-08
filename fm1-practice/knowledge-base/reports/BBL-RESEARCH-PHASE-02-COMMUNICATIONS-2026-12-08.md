# Investigación BBL — fase 2/7: comunicaciones y protocolos

Fecha local 2026-12-08 (CET); PR [#148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), base de trabajo previa 9858166848da71533769a2313b716b89093a2cf5. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md), [fase 1](BBL-RESEARCH-PHASE-01-ARCHITECTURE-PORTABILITY-2026-12-08.md). Alcance BBL-13/14/15/16/17; investigación independiente de STEPPA. No autoriza implementación ni TX, no cambia proyectos operativos. Estado: código contrastado y ensayos offline parciales; validación física no acreditada.

## Fuentes realmente recuperadas

Repositorio [BBL-MOD-SWAPPER gh-pages](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages). SHA de blobs inspeccionados, no commits. Las URLs de rama pueden cambiar.

| Archivo | Blob |
|---|---|
| source/docs/LINK_PROTOCOL.md | 7cf4d52edcd20932cc65b20eeefa165d6b319e65 |
| source/docs/MIDI.md | ed0299e3a2a1fa5e433c2915bc6c61f1ab41c5a8 |
| source/fm1-terminal/terminal.c | b7b099c56236b9115aa9de8c53923cc97a31677f |
| source/src/main.rs | 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0 |
| source/src/usbh.rs | b5e42ddaf7536e554705040b51dd2b9c77d28c83 |
| source/src/midi.rs | 7e5e5db98e8430014d4723876c5532489b2fbaca |
| source/src/midi_weak.c | 99e4720ec171bc2e6aaf299fc729150f49cadb58 |
| source/ports/x0x/web/emu/felucca_teensy.c | a5d509ed48e658e6b9e18cb1deb4c3d1151567cd |
| source/ports/sloop/web/emu/felucca_teensy.c | 11e7015b10984f023c99dedb869e7a71b517e5da |
| source/ports/x0x/host/x0x_host.c | 4090fb1cf9220b5e0c5bb454c08715ff88e50b03 |

Rutas inicialmente probadas source/src/link.rs y source/src/usb_host.rs: 404. La lógica se localizó en main.rs y usbh.rs; no volver a tratar esos 404 como ausencia de soporte. Consulta Git ls-remote local bloqueada por DNS; rustc/cargo/arm-none-eabi-gcc no disponibles, GCC x86_64 sí.

## BBL-13 — transporte

usbh.rs implementa host EHCI USB2 para terminal FM-1 CDC, VID:PID esperado 1209:000B, full speed, EP3 según comentario, IN_LEN=512, OUT_LEN=4096. main.rs crea dispositivo Teensy 1209:000A, CDC y MIDI, y pasa a enlace directo al enumerar el terminal. No es fm1-base/Big Screen ni interfaz MIDI SysEx. DTR/USB host y el enlace operativo son activos; la investigación es exclusivamente offline.

Cabecera A5 5A TYPE LEN_LO LEN_HI; longitud LE16; sin CRC de aplicación ni secuencia general. Receptores: FM-1 máximo 4096 payload (terminal.c:428); Teensy máximo 295 (main.rs:744, buffer 300 total). Payloads admitidos de forma asimétrica; no extrapolar máximo de transferencia USB a máximo de trama.

| Tipo | Dirección y significado | Condición código inspeccionado |
|---|---|---|
| A | Teensy a terminal, audio | 512 bytes exactos |
| L | Teensy a terminal, spans RLE | cola de pantalla, validación por span |
| D | Teensy a terminal, LEDs | len >=45 |
| Z | Teensy a terminal, generación | len >=1 |
| I | Terminal a Teensy, informe | len >=30 |
| R | Terminal a Teensy, redraw | rama no comprueba longitud 0 |
| M | Terminal a Teensy, MIDI TRS | receptor Teensy presente; emisor no localizado en terminal.c leído |
| C | entrada Teensy en modo enlace, texto | hasta 64 bytes usados; puede accionar funciones, NO ejecutar |
| T | texto diagnóstico | terminal puede emitir T, main.rs emite T en mux; Teensy no procesa T en match de enlace inspeccionado |
| F | framebuffer completo en fragmentos, salida mux Teensy | offset LE32 + hasta 2048 bytes de framebuffer; no forma parte del L incremental ni está soportado por el match terminal inspeccionado |

Modelos de framing reprodujeron fragmentación de un byte, ruido, cabecera repetida, longitud fuera de límite, magic en payload, duplicados y absorción de siguiente trama tras truncamiento. No hay deduplicación; no hay recuperación garantizada de pérdida de bytes dentro de una trama de longitud plausible. La integridad USB no garantiza integridad de una captura offline. Terminal pide R tras inicio/inactividad >1000 ms, mantiene splash y limpia cola tras desconexión; Teensy vuelve al menú si desaparecen informes >2 s. R es activo, no se autoriza desde un analizador pasivo.

## BBL-14 — pantalla RGB565

Spans: y,x,n (3 u8), n 1..240, y<240, x+n<=240. RLE: bit 7 repetición; cuenta=(h&127)+1; literal h+1. RGB565 high-byte first en cable (framebuffer preintercambiado en los ports). LCD 240×240, 57600 píxeles, 115200 bytes sin compresión. SLOOP y X0X mantienen intervalo dirty_lo/dirty_hi por fila y limpian al serializar. main.rs usa CHUNK=2048, TX=16384, reserva audio 2080 bytes, backlog máximo de spans 3072 como condición previa. terminal cola 32768 bytes, añade 2 bytes por paquete, buffers de fila dobles; conserva paquete en espera si cola llena. No hay ID de frame en L ni ACK por span. Un observador pasivo no puede inferir vigencia completa de píxeles ausentes; separar cobertura observada de última imagen.

### Ensayo C nativo reproducido

Transcripción manual de las funciones teensy_spans (X0X líneas 93–129), lq_put/lq_get/lq_skip y lcd_pump (terminal.c 240–335), con framebuffer y LCD simulado en memoria, omitiendo comprobación de hardware ocupado. No se compiló firmware completo. GCC x86_64 con -std=c11 -O1 -g -Wall -Wextra -fsanitize=address,undefined. Resultado: 29 aserciones PASS, 0 FAIL, sin alertas de sanitizers. Sin dispositivo, sin USB, sin TX.

| Patrón de framebuffer (x,y de 0 a 239; valores uint16 RGB565 antes de swap) | Paquetes L a cap 2048 | Píxeles iguales |
|---|---:|---:|
| 0xf800 uniforme | 2 | 57600 |
| (x+y*241) mod 65536 | 80 | 57600 |
| ((floor(x/17)+y) mod 2) ? 0x07e0 : 0x001f | 9 | 57600 |

Total 172800 píxeles comparados; 240 spans dibujados por framebuffer. Las 29 aserciones incluyen 6 igualdad/recuento de filas; 1 sin spans_bad; 3 último píxel (239,239), wire exacto EF EF 01 00 F8 00 y resultado; 2 capacidad 722 insuficiente frente a 723 suficiente para fila completa; 4 rechazos de geometría/truncamiento; 2 repetición excedida; 1 actualización parcial ante error posterior; 8 saturación cola; 2 rollover cola. Todas las filas marcadas dirty al inicio. Cola se drena después de cada paquete. Este ensayo comprueba la lógica aislada, no DMA, SPI, frecuencia de refresco o estabilidad temporal física.

Vectores sintéticos reproducibles (hex, solo payload L, no enviar):
- EF EF 01 00 F8 00: último píxel rojo; PASS.
- F0 00 01 00 00 00: y=240, rechazo.
- 00 EF 02 00 00 00: x+n=241, rechazo.
- 00 00 00 00 00 00: n=0, rechazo.
- 00 00 02 00 00 00: literal incompleto, rechazo.
- 00 00 01 FF F8 00: repetición 128 para span de 1; aceptada y recortada por código upstream. Hallazgo reproducido, no criterio de aceptación de futuro decoder.
- 01 01 01 00 07 E0 F0 00 01 00 00 00: primer span aplicado y segundo rechazado; no atomicidad por paquete.
- 7 cargas de 4096 bytes con 2 bytes de cabecera interna caben; octava rechazada. Rollover de lq_w=lq_r=UINT32_MAX-2 con payload 02 03 01 00 00 1F, correcto.

## BBL-15 — controles y telemetría

Informe I: 30 bytes (terminal.c 717–740), LE en multibyte.

| Offset | Longitud | Campo |
|---:|---:|---|
| 0 | 4 | notes u32 |
| 4 | 4 | buttons u32 |
| 8 | 7 | encoders i8 (deltas) |
| 15 | 2 | master ADC u16 |
| 17 | 2 | batt ADC u16 |
| 19 | 4 | played u32 |
| 23 | 2 | underruns u16 (contador interno u32 truncado) |
| 25 | 2 | FIFO frames u16 |
| 27 | 1 | guard.rst |
| 28 | 1 | guard.boots |
| 29 | 1 | link_gen |

Manual enumera 28 bytes aunque anuncia 30; código emisor y receptor coinciden en generación offset 29. Informe cada 4 ms cuando cola permite; encoders acumulan y saturan cada envío a +/-127, descontando solo si send_packet retorna éxito (encolado, no recepción confirmada). ADC se muestrea cada 40 ms. D: cuatro grupos de 11 bytes para LED, dim, breath, mid, byte final dim_lo. Sin secuencia I, duplicados de delta pueden sumarse dos veces; pérdida de un delta no se recupera mediante snapshots posteriores. Notas/botones son estados, no equivalentes a todos los eventos transitorios. Trama I de prueba: notes=0x04000001, buttons=0x80000000, deltas [127,-127,-1,0,1,2,3], master=1023, batt=620, played=0xffffff80, underruns=65535, fifo=2048, reset=7, boots=9, gen=255; decodificación del modelo PASS. Acumulación 400 => 127,127,127,19; perder primer delta deja 273. No inferir tensión de batería desde ADC sin calibración.

## BBL-16 — audio PCM y sincronización

FS=44100, bloque 128 estéreo PCM16 LE, payload 512 bytes; 5 bytes cabecera. Tasa teórica PCM 176400 B/s (1411.2 kbit/s), más framing ~1723 B/s. No incluye USB overhead ni pantalla. Periodo bloque 2.9025 ms. Terminal FIFO 6144 frames (~139.32 ms), primer arranque/reanudación al menos 1024 (~23.22 ms). main.rs target inicial 2048 (~46.44 ms), distinto del manual 4096 (~92.88 ms). Ajuste Q acotado 512..8192, no probarlo ni enviarlo; objetivo superior a capacidad FIFO no garantiza ausencia de drop. FIFO lleno descarta A; underrun vacía salida con ceros y desceba; played cuenta frames consumidos, no silencios. Z limpia FIFO y played, no reinicia underruns en código inspeccionado. Generación u8 no cero, evita valor eco actual; reintento ~500 ms mientras no sincronizado. Pacing usa wrapping_sub y cae a reloj propio si último reporte válido supera 300 ms. La generación no es secuencia por bloque. Tiempo de vuelo no es latencia extremo a extremo medida.

Conversión float upstream escala x*65536 y limita -32768..32767; no asumir normalización convencional x*32768. Vectores: [-1,-0.5,-0.25,0,0.25,0.5,1] => [-32768,-32768,-16384,0,16384,32767,32767]; L=-32768/R=32767 => 00 80 FF 7F; terminal DAC multiplica cada sample por 128. Rollover played=0xffffff80, sent=128, diferencia modular=256. Generación anterior 255 y eco 1 => siguiente 2. No es audio multitrack de fase 6.

## BBL-17 — MIDI

midi.rs: USB MIDI 1.0, cable 0, AC/MS y dos bulk endpoints 64 bytes, paquetes de 4 bytes; hasta 16 eventos por lectura/escritura. TRS: MIDI.md documenta UART1 y M; main.rs recibe M y usa Parser; terminal.c inspeccionado no contiene send_packet('M'...) ni se localizó UART/MIDI de entrada activa en ese archivo. No acreditar ruta TRS completa para este conjunto de blobs. Parser admite running status y realtime entre datos; descarta SysEx y system common (cancelan estado). USB filtra CIN 8..E y F con realtime. Hooks X0X/SLOOP aceptan canal y F8/FA/FB/FC, descartan otros realtime; ambos ignoran parámetro source, de modo que no se acredita diferenciación USB/TRS en esos adaptadores. Colas llenas pueden descartar entrada; main.rs retiene buffer de salida si endpoint ocupado, pero descarta mo_len si USB no configurado. Hooks débiles permiten compilar port sin MIDI funcional. Ninguna transferencia física ejecutada.

## Comprobaciones adicionales ejecutadas (25/25 PASS)

JavaScript puro, modelos derivados del código y comprobaciones textuales de los blobs; no ejecución Rust/firmware. Los resultados incluyen comportamiento adverso esperado, no ausencia de defectos.

| ID | Resultado observado |
|---|---|
| CDC-fragment-single-byte | Z 07 y R vacío recuperados byte a byte |
| CDC-resync-noise | ruido + A5 A5 5A => Z y R |
| CDC-oversize-recover | longitud 4097 rechazada, R siguiente detectada |
| CDC-direction-limit | 295 aceptado, 296 rechazado |
| CDC-embedded-magic | magic dentro de payload preservado |
| CDC-truncation-swallow-next | L len6 + byte 01 + R completo produce un L con payload 01 A5 5A 52 00 00 |
| CDC-no-dedup | 2 R idénticos producen 2 eventos |
| SRC-framing | cabecera y límites presentes |
| SRC-host | buffers host y PID documentados presentes |
| I-fields | valores y signedness del vector anterior |
| I-generation-offset | rst/boots/gen offsets confirmados |
| I-encoder-saturation | 127,127,127,19 |
| I-lost-delta-not-reconstructable | 273 tras perder primero |
| Z-rollover-skip-zero | 255/eco1 =>2 |
| A-wrap | diferencia modular 256 |
| A-PCM-clamp | vector de saturación anterior |
| A-stereo-LE | 00 80 FF 7F |
| A-DAC-Q15 | -4194304 y 4194176 |
| A-buffer-source | FIFO, PRIME, target, clamp presentes |
| M-running-status-realtime | 90 3C F8 64 3D 65 => (F8,0,0),(90,3C,64),(90,3D,65) |
| M-program-channel-pressure | C2 05 06 D1 0C => (C2,05,0),(C2,06,0),(D1,0C,0) |
| M-sysex-skip-realtime | F0 01 02 F8 F7 03 04 => (F8,0,0) |
| M-system-common-clears-running | 90 3C 64 F2 01 02 3D 64 => (90,3C,64) |
| M-parser-filter-port | filtro realtime y source ignorado presentes |
| M-receiver-no-terminal-sender-in-blob | receptor M sí; send_packet('M') no localizado |

Método de reproducción: formar arrays de bytes con magic, tipo ASCII, len LE y payload; alimentar parser incremental según main.rs 1343–1355 y terminal.c 501–529 sin ejecutar dispatch activo. Para PCM usar DataView LE int16 y Math.trunc(clamp(f32(x*65536))); para I usar DataView u32/u16/i8 según tabla; para MIDI seguir Parser::byte de midi.rs líneas 73–94 conservando st/need/got/d0/sysex entre bytes. Las comprobaciones de texto se realizan en los archivos fijados por blob. No se ha añadido un decoder a los productos ni publicado código upstream copiado.

## Resumen y pendientes

29 aserciones C de pantalla +25 comprobaciones de modelos/código =54 PASS, 0 FAIL; los resultados no constituyen cobertura total. Se reproducen limitaciones de RLE y pérdida de paquetes, y se confirman discrepancias de I, target de audio y límites por extremo. No se ha ejecutado Rust, compilación Teensy/terminal, prueba física, captura real, estabilidad temporal ni prueba de conexión/dispositivo. Cero intentos y bytes TX al FM-1 por ausencia de conexión y uso exclusivo de memoria; no es una medición de instrumentación de producto. No modificar QueryGate, SCREEN, ANALIZER, LINK, STEPPA, firmware, bootloader ni hardware. Proyectos potenciales: ANALIZER dueño de compatibilidad; SCREEN consume; LINK y MUSIC ANALYZER interesados conceptuales. No ampliar destinos del lote ni iniciar fase STEPPA.

Fase 1 CI anterior: [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47945410188) PASS y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47945410172) PASS, para 9858166. El CI de esta revisión se verifica aparte. PR #148 continúa borrador. Fase 2: investigación y ensayo parcial realizados; no certificación física. Siguiente fase según orden acordado: BBL-02, BBL-03 y BBL-19, gestión de firmwares, sin escribir flash.

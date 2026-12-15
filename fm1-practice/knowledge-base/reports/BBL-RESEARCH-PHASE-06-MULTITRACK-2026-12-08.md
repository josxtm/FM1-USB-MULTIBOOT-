# Investigación BBL — fase 6/7: audio multipista y procesamiento

Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), revisión anterior 047abc7e9e6d2513da3ae3ef4bdd04f8c3deb6ce. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md). [Fase 5](BBL-RESEARCH-PHASE-05-SAMPLING-2026-12-08.md). Alcance BBL-11/12. Estado: evidencia documental y visual contrastada, modelos offline ejecutados; interfaz USB multipista y plugin no verificados por ejecución. No modifica STEPPA, ANALIZER, MUSIC ANALYZER, LINK, PRACTICE, firmware ni hardware; no autoriza TX o integración.

## Fuentes y revisión

Repositorio [BBL-MOD-SWAPPER gh-pages](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages). Los SHA son blobs de contenido leído, no commits.

| Archivo | Blob |
|---|---|
| ports/index.html | ebcb259de5f2584003c5c2c17b6264d4d17a30a1 |
| source/src/main.rs | 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0 |
| source/README.md | c22018fb2b483e06ea88f75f07d817906c375a12 |
| source/Cargo.toml | 424ab9a86699ae63bd494aea5fa02f383abee63b |
| source/fm1-terminal/terminal.c | b7b099c56236b9115aa9de8c53923cc97a31677f |
| source/ports/x0x/web/emu/felucca_teensy.c | a5d509ed48e658e6b9e18cb1deb4c3d1151567cd |
| source/ports/x0x/host/x0x_host.c | 4090fb1cf9220b5e0c5bb454c08715ff88e50b03 |
| source/ports/jambox/web/emu/felucca_teensy.c | 939e5faa91c8a08e793cf4b5c4391946a791a97a |
| source/ports/jambox/firmware/src/fx.c | b9515cc2845b5589b85b07232672d047f0ead20e |
| source/ports/jambox/firmware/src/audio.c | 4c2a830a15f9aa203c471eeb7e8ddae95920898b |
| source/ports/jambox/firmware/src/usb.c | f86c53c93ff2f92a5a57c485e847f21a760bfb74 |
| source/ports/sloop/web/EDITOR_PROTOCOL.md | d4da9f2710ec3ad26520582867eef4ab75a2a434 |

V1: [vídeo del autor](https://youtu.be/G_-TGSgE2Ec), MP4 aportado por propietario. Reinspección real ffmpeg desde 555s, un fotograma cada 5s durante 65s. Se observa Ableton, rótulo de multichannel USB audio para JAM BOX y futura disponibilidad en otros firmwares, plugin BBL MOD SWAPPER TRACK 2, selectores 1..10/DLY/REV/MST, CONNECTED, LEVEL 0.0 dB, L/R, USB44.1K y LATENCY23MS; zona de pantalla indicada como futura. Medidores de pistas y mensajes de procesamiento separado. No identificar 10 selectores con 10 pares físicos; no se puede leer descriptor USB de ese vídeo. ffprobe del MP4: AAC 44100 estéreo, 2 canales; no contiene stems originales como pistas de audio separadas en el stream inspeccionado. No se publica MP4 ni fotogramas de terceros. La transcripción oral sigue sin recuperarse.

Rutas exactas source/docs/MULTITRACK.md, source/ports/common/teensy_stems.h, source/src/usb_audio.rs, source/src/audio.rs, source/ports/jambox/firmware/src/uac.c y source/ports/sloop/firmware/src/uac.c devolvieron HTTP404. La implementación UAC nativa sí se localizó en JAMBOX firmware/src/usb.c. Búsqueda web adicional no encontró código del plugin ni descriptor de 18 canales de BBL. No afirmar inexistencia en otras ramas/versiones o paquetes no inspeccionados.

## BBL-11 — reconciliación de evidencias

1. Prompt del autor (ports/index.html 700–730): multitrack para grooveboxes, drum machines y multi-part synths; exporta hasta seis tracks, delay y reverb junto al master. Describe teensy_stem_begin por bloque y teensy_stem_mix tras cada pista (slots0–5), delay6, reverb7; 18 canales USB; comando N lista nombres de tracks. Es especificación/criterio de aceptación, no implementación comprobada. Mapa lógico: seis pares de pistas, dos pares FX, un par master; orden físico NO identificado.
2. Vídeo: plugin con diez selectores numéricos más DLY, REV, MST y medidores. No equivale al esquema de seis pistas ni acredita 26 canales USB. Puede ser otra revisión, UI con capacidad máxima, u otra arquitectura; causa no demostrada.
3. Runtime main.rs 424–440 y 450: UsbDevice 1209:000A, device_release 0x0200, instancias SerialPort y UsbMidi; dev.poll solo con esas clases. N en 962–966 imprime información NOR, no nombres de stems. 1228–1248 toma web_out_l/r, PCM16 estéreo (A,512 bytes), escala x*65536 y clamp. X0X y JAMBOX adaptadores revisados exportan solo master L/R para esa ruta; no se localizaron símbolos teensy_stem en esos archivos ni en main.rs. No acredita interfaz UAC multicanal en la revisión.
4. Puerto nativo JAMBOX: firmware/src/usb.c, FELUCCA_UAC condicional: UAC1, 2 canales PCM16, 44.1k, opcional 48k con resampler FIR160/147, EP4 IN isochronous asynchronous; descriptor tipo I 2ch/16bit. audio.c llama uac_tap del master (antes del click). El adaptador Teensy define FELUCCA_UAC 0 explícitamente. No transferir la interfaz nativa al runtime externo por analogía. SLOOP EDITOR_PROTOCOL documenta audio nativo 44.1k estéreo y VID/PID1209:0001. No prueba de compilación con opciones específicas de firmware actual.

Conclusión: 18 canales DOCUMENTADOS, plugin OBSERVADO, implementación física NO VERIFICADA. Mantener separación de ruta PCM terminal, UAC nativo y multicanal anunciado. No usar comando N, enviar mensajes ni probar dispositivo en este estudio.

### Capacidad teórica (hipótesis PCM interleaved, no descriptor BBL)

| Canales / resolución | Bytes/s @44100 | Bit/s | GB/h decimal |
|---|---:|---:|---:|
| 2/16 | 176400 | 1411200 | 0.63504 |
| 18/16 | 1587600 | 12700800 | 5.71536 |
| 18/24 | 2381400 | 19051200 | 8.57304 |
| 18/32 | 3175200 | 25401600 | 11.43072 |

18ch PCM16/44.1k excede por sí solo los 12 Mbit/s de USB full speed y 45 frames x36=1620 bytes exceden el límite 1023 de un endpoint isócrono FS por frame. Se requiere otro transporte/capacidad para dicho supuesto, por ejemplo high speed (6 frames x36=216 bytes por microframe como cálculo ilustrativo, no descriptor). No se ha establecido velocidad negociada de interfaz multicanal. 128 frames x36=4608 bytes, superior al PK_MAX4096 del terminal, que acepta A de512 bytes; por tanto la ruta actual no puede interpretarse como A de 18 canales. No confundir formato nativo de USB audio con CDC. No extrapolar estos cálculos a tasas/bit depths no especificados.

## BBL-12 — mezcla y efectos

fx.c mix_part renderiza pista, aplica trec_part en build Teensy, mezcla con nivel/pan/sends suavizados. mix_block: suma tracks, procesa buses con send_d/send_r y wet/rev_side, conserva buses para bloque posterior (bus_keep, bus_run), mezcla estéreo, master FX, amp y master_out. Rama performance FX distinta. master_out aplica DC blocker, lowcut/EQ opcional, limitador lookahead LIM_LA=64 (1.451ms a44100), LIM_SB=16 y etapa final. audio.c aplica MASTER y, si habilitado UAC, uac_tap antes del click; USB LEVEL FIXED separa ajuste DAC y USB nativo. El BUS_TAP condicional del harness expone wet/rev_side, no equivale a exportación aislada de delay/reverb al DAW.

No asumir suma lineal exacta de stems=master: procesamiento conjunto, nonlinearidad, cuantización, pan, gain, alineación y latencia pueden impedirla. Tampoco sumar master a stems sin intención: duplica mezcla. La UI del plugin muestra nivel por selector, no prueba de plugin disponible, formato VST/AU, versión, ASIO/CoreAudio/ALSA, reconfiguración dinámica, grabación separada ni latencia medida. 23ms es lectura UI, no medición propia. No se ejecutó Ableton.

## Ensayo offline reproducible (23/23 PASS)

Python unittest sobre fixture propio sintético; ejecutado en contenedor sin conexión al FM-1, 0.171s, 23 tests PASS, 0 FAIL. No se ejecuta código BBL/Rust/Teensy, plugin ni flujo USB. La asignación de prueba elegida por investigador (tracks1..6, DLY, REV, master al final; pares L/R) NO es un mapa físico BBL. N=4096 frames, PCM16LE, FS44100, 18 canales. Para p=0..7, pulso en frame 128+257*p, L=1000+100*p, R=-500-100*p, demás ceros. Master = suma de ocho pares. WAV mediante Python wave en BytesIO, cabezera PCM de prueba, no prueba compatibilidad de archivo multicanal con DAW específico. Se ejecutó lectura roundtrip y comparación byte a byte.

| Test | Resultado |
|---|---|
| test_channels | 18 |
| test_pcm_size | 147456 bytes |
| test_wav_roundtrip | 18ch/16bit/44100/4096 y datos idénticos |
| test_channel_marker_map | 16 marcadores de posición/amplitud esperados |
| test_pair_swap_detected | permutar pares 1/2 cambia marcadores, pero residual suma sigue 0 |
| test_lr_swap_detected | invertir L/R pista1 detectable, residual no cero |
| test_missing_stem | borrar par3 => marcador ausente, residual no cero |
| test_linear_null | residual max0 |
| test_master_double_count | sumar master a stems => 2000 frente a1000 en primer pulso L |
| test_master_limiter_not_linear | multiplicar suma x30 y saturar produce residual no cero (modelo ilustrativo, no algoritmo BBL) |
| test_lookahead_delay | retraso64 desplaza primer pulso128 a192 |
| test_block_payload | 4608 bytes |
| test_terminal_limit | 4608>4096 |
| test_terminal_stereo_payload | 512 |
| test_rate_16bit | 1587600 B/s |
| test_rate_24bit | 2381400 B/s |
| test_fullspeed_single_endpoint | 1620>1023 |
| test_highspeed_microframe_example | 216 bytes |
| test_disk_hour_decimal | 5715360000 B |
| test_clip | saturación +-40000=>32767/-32768 |
| test_partial_frame | quitar1 byte deja resto35 de frame36 |
| test_gap_detection | eliminar frame100 y añadir cero final desplaza marcador128 a127 |
| test_fx_missing | borrar DLY/REV => residual no cero |

Reproducción: usar struct.pack('<18h',*row), wave.open sobre BytesIO con canales18/ancho2/rate44100; comparar readframes con bytes originales. residual=max(abs(master[ch]-sum(8 pares[ch]))) por frame. Marcador por canal=(primer frame no cero,máximo abs). Clonar fixture antes de cada perturbación. No usar residual solo para detectar permutas. Para tamaño, N*18*2; tasas FS*18*bytes; GB/h tasa*3600/1e9. Código de prueba de autoría propia se conserva localmente; criterios y datos reproducibles registrados aquí. No se publica audio ajeno.

## Qué sería necesario comprobar antes de dar BBL-11/12 por verificadas

No es guion de desarrollo ni tarea asignada. Evidencias faltantes: revisión/commit de runtime y plugin que coincida con vídeo; código MULTITRACK y stems; descriptor USB (clase, interfaces, alt settings, endpoints, formato, canales, velocidad, clock), enumeración por SO, mapeo inequívoco de cada par, capturas originales con señales diferenciadas, continuidad, saturación, alineación temporal (incluidos FX/master), estabilidad y compatibilidad real DAW. Solo con autorización específica de pruebas físicas. No usar N como consulta segura ni extrapolar QueryGate. No confundir 18 anunciados con STEPPA diez canales: no modificar su arquitectura ni afirmar compatibilidad. MUSIC ANALYZER podría aprovechar stems para referencias controladas, no separar mágicamente mezclas comerciales. PRACTICE podría documentar ruteo; LINK sincronización conceptual. Sin asignaciones de permisos/targets nuevos.

## Cierre

19/24 funcionalidades investigadas al finalizar fase6 (no 19 verificadas físicamente). 23 comprobaciones adicionales de modelo, acumulado 218 según informes anteriores, no métricas de cobertura. BBL-11/12 quedan documentadas con validación parcial: fuente multicanal y plugin bloqueados, ejecución física no realizada, cero TX y escrituras. No fusionar PR. CI fase5 anterior PASS: [Shared Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47958424981) y [Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47958425066). CI fase6 se consulta por SHA. Próxima fase7 EDU-01..05.

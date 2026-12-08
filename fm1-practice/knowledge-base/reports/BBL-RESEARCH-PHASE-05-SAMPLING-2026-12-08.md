# Investigación BBL — fase 5/7: sampling y grabación

Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), revisión anterior a3cb39a9aa21b5451df8fbb5d078241cb259a34f. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md). [Fase 4](BBL-RESEARCH-PHASE-04-PERSISTENCE-2026-12-08.md). Alcance BBL-07/08/09/10. Investigación, ensayos offline de funciones aisladas y modelos; no implementación ni compra, TX, escritura física o cambio de firmware. No autoriza integrar ningún módulo.

## Fuentes y procedencia

BBL: [repositorio gh-pages](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages). Los SHA siguientes son blobs del contenido leído, no commits.

| Archivo | Blob |
|---|---|
| source/src/lab.rs | dbcf594e5e8e1d0495baf29537f718d29d3c0812 |
| source/src/hooks/mod.rs | 33546c2732e92fb30371de26a7d61a71d71041e4 |
| source/src/hooks/jambox.rs | 66f2111709d6e95fc5edc915cc58b1ce17dc6da1 |
| source/src/hooks/sloop.rs | 50d450fecbbd8a21c854ce766485b6ffdb1c9f5f |
| source/src/audio_in.rs | bfb4dfcef6d3043da69bf4bf7c82ed643e73635e |
| source/src/psram.rs | 6d188af3dbc76edb19048e15520c9da6f44e4a2f |
| source/ports/jambox/firmware/src/trec.c | caa1aba08cd23de83b0c597974ce0d8ae00a5f8d |
| source/ports/jambox/docs/TRACK_REC.md | 95cd6b3bdd402be89fa5d0cdb8c1f0935915960f |
| source/ports/jambox/FORK.md | e1835d807e51ecb6c7c74d5d0434ef56f14ba056 |
| source/ports/jambox/tools/trec_test.c | 1c4b21d41c67b0c5a6e98776292be6ab810d680d |
| source/ports/sloop/tools/sampleio.py | 29eb0b775ebca5f9309404e5b88b4abe6dc6acea |
| source/ports/sloop/web/EDITOR_PROTOCOL.md | d4da9f2710ec3ad26520582867eef4ab75a2a434 |
| guide/index.html | 45372d1b0e180fbf447b4db786094222b3a49a9f |

[Upstream SLOOP sampleio.py](https://github.com/isod89/sloop-fm1/blob/main/tools/sampleio.py) recuperado con el mismo blob que el port. GPL-3.0-only, copyright 2026 Leo Kuroshita/Hügelton Instruments. No se copia el código fuente de terceros a este informe.

V1: [vídeo del autor](https://youtu.be/G_-TGSgE2Ec), MP4 previamente aportado; nueva inspección visual real mediante ffmpeg en fotogramas cada 5 s desde 07:30 a ~08:55. Ableton aparece al inicio; ~07:40 anuncia VST, ~07:55–08:00 captura multisample, ~08:05–08:10 anuncia USB audio/MIDI o TRS OUT + audio IN, ~08:15–08:20 envío de notas y captura automática, ~08:25–08:30 guardado y nombre. No transcripción oral; no afirmar compatibilidad universal. Búsqueda web adicional no localizó código del autosampler de esa demostración. La página de versiones del FM1 y referencias al JAM BOX nativo no acreditan ese mecanismo del fork externo.

## BBL-07 — Sample Lab

lab.rs: navegador SD, WAV/AIFF, zoom, forma de onda (224 columnas de picos), START/END, preescucha, envío a slot. FX+GLO cuando el mod tiene hook. hooks/mod.rs selecciona jambox/sloop/none según build. No universal. El Lab pausa el render del mod según arquitectura, no certifica aislamiento de todos los subsistemas. La edición selecciona rango de frames; no reescribe necesariamente el WAV fuente. Rec exige doble confirmación de reemplazo, rate fuente >=4000; tasa final min(source,hook.RATE), recorte según capacidad y n=floor((end-start)*rate/source_rate). Normalización 0.97*32767/peak (pico mínimo1), promedio de grupos de muestras con límites Q32 al reducir frecuencia (no filtro anti-alias de alta calidad acreditado); downmix mono antes de ello. Audio original no conserva estéreo ni resolución 24/32 bits al importarlo.

| Hook | Slots | Formato | Capacidad | Tiempo a 22050 Hz |
|---|---|---|---|---|
| JAMBOX | S01..S32 | FSM2, G.711 mu-law 8-bit, mono | 614400 samples compartidos | 27.8639 s |
| SLOOP | USR1..USR4 | FSMP, IMA ADPCM 4-bit, mono | 81408 bytes/162816 samples por slot | 7.3839 s |

RATE=22050 en ambos hooks; plan acepta 4000..48000, Lab limita a RATE. JAMBOX: tabla de 4096 bytes, cabecera magic/version/count/dlen/CRC de datos y CRC tabla (offset28), entradas de 24 bytes; validación de count<=32, rango/longitud>=64/rate/coding y ambos CRC; no comprueba explícitamente no solapamiento entre todas las entradas. Capacidad 0x97000-0x1000. Reutiliza hueco final o compacta; invalida tabla antes de compactar, nueva tabla al final; no rollback ante corte. SLOOP: slots de 0x14000, header lógico de 480 bytes en área de 512, data ADPCM desde512. Borra cabecera primero, codifica y escribe sectores, sector0 al final. Table::read del hook inspecciona solo magic/version/zone count/dlen; Scan compara metadata y CRC almacenado, no recalcula datos en esa rama; se invoca scanner del motor, no se auditó su implementación en este ciclo. Ambos hooks rellenan con silencio si callback PCM devuelve menos de lo pedido; posible ocultación de lectura de fuente incompleta. No se ha escrito flash.

## BBL-08 — instrumentos externos

Guía: Audio Shield PJRC Rev D/D2, SGTL5000; entrada L/R analógica, downmix en SAI1 a mono16 por (LV+v)>>1. Código inicializa códec mediante I2C, I2S 44.1 kHz/16-bit; monitorización analógica bypass y por Lab/motor. Ganancia 0..15, comentario de escala de entrada 3.12 a 0.24 Vpp (no medición propia). No supone entrada de audio nativa del FM-1 ni nivel seguro para cualquier fuente. No realizar conexiones físicas ni ajustes sin comprobar nivel y cableado.

audio_in.rs: ring 16384 muestras en Lab sin PSRAM, 2 Mi muestras con PSRAM; receptor cuenta overruns y puede reiniciarse al quedarse sin datos. Ruta live usa objetivo 384 muestras (~8.707 ms), promedio del lag, corrección proporcional/integral y STEP Q16 acotado 65536±655 (~1%), interpolación; resync cuando fuera de margen. Estimación teensy_in_latency = OUT_LAT +384+44; con target2048 son 2476 muestras (~56.145 ms), no latencia física medida. El comentario de reinicio ~93ms no equivale a temporización exacta en cada configuración; el código cuenta llamadas sin avance. Riesgo por revisar: producto i32 (b-a)*f en interpolación puede exceder signed32 para extremos PCM; modelo modular de 65535*65535 da -131071 frente a 4294836225 matemático. No se afirma defecto observado en hardware o perfil Rust compilado.

## BBL-09 — multisampling

Separar 3 niveles: (1) vídeo demuestra interfaz de captura de notas y guardado, afirma USB audio/MIDI o TRS OUT + audio IN; (2) código real SLOOP define instrumento multizona y empaquetado offline; (3) ruta automática de disparo/captura VST no localizada en los blobs, ni se ha demostrado el USB audio IN/TRS OUT de la revisión inspeccionada. No confundir con TRS IN de fase2. No afirmar que los VST se ejecutan dentro de FM-1. Flujo conceptual futuro: host ejecuta instrumento, MIDI notas, captura, detecta onset, recorta, asigna root/zonas, empaqueta; no es guion de desarrollo ni asignación a LINK.

SLOOP tools/sampleio.py: user_slot(name,zones) recibe listas PCM16 ya muestreadas y notas raíz; ima_encode 4-bit low nibble primero, predictor/index inicial 0, nibble alto de relleno cero si longitud impar. Zonas 1..16; cada una con offset, n, loop start/end, tasa Q16 respecto a 44100, root*16, predictor, index, límites MIDI y modo. Cabecera FSMP 480 bytes, data en slot offset512. Ordena zonas por root manteniendo offset de cada bloque comprimido; divide intervalos por puntos medios; 0..127 extremos. Ejemplo roots 48,60,72 => [0,54],[55,66],[67,127]. Tres roots iguales 60 generan [0,60],[61,60],[61,127] (zona central inválida); reproducido en ejecución de funciones aisladas, no prueba de aceptación en dispositivo. El empaquetador rechaza >16 y exceso de 81408 bytes. Para 16 zonas repartir capacidad global, no 7.38s por zona. El importador Rust Lab emite una zona C4, 0..127, one-shot; no usa autosampler multizona. Header del protocolo native SMP_END transporta 480 bytes por SysEx; no enviar ese protocolo ni asumir que el terminal BBL lo transmite (fase2 SysEx filtrado).

## BBL-10 — loops y overdubbing

trec.c actual: seis pistas R1..R6, PCM16 mono 44100, PSRAM. teensy_pool reserva 4 MiB para Lab; cero chips=>0, un chip de8MiB=>2097152 samples/47.5545s, dos=>6291456/142.6634s compartidos. No es duración por pista, y asignador first-fit requiere bloque contiguo. START REC (bar line mientras REC), PLAY, SYNC (principio de loop de pista); LEN 1/4,1/2,1,2,4,8,PAT; pasos según div_samples y longitud patrón, no duración universal por BPM. Ajustes gain -40..+24dB. Fade de entrada/salida 88 muestras (~2ms) en toma inicial. No afirmar sample-accurate físico sin captura propia.

TRACK_REC.md conserva diseño inicial ONE SHOT/REPEAT/LOOPER, SRC LINE/TRACK/MASTER, guardado de buffers como fase3; cambios 2026-11-21 y trec.c actual implementan STD/LOOPER, INPUT como máquina siempre abierta y grabación del TRACK; MASTER no acreditado. REPEAT sustituido por DUB0. INPUT graba señal después de gain/sat, antes de drive/filtro, sin la reproducción de toma anterior; otros tracks antes de VOL/PAN/sends. REC layer mantiene tiempo; PLAY layer suena con trig/tecla. ARM off detiene overdub, no necesariamente reproducción disparada. DUB Q7 = floor(DUB*128/100), new=clamp16((old*dq)>>7 + input); compensación circular de latencia INPUT. Buffer nuevo elimina el anterior antes de alloc, si no cabe se pierde el anterior (hallazgo por código, no prueba física). La persistencia completa de buffers PSRAM en SD/SST no acreditada (fase4). trec_test.c existe, 39 sitios CHECK contando ramas alternativas; no equivale a 39 ejecuciones y no se ejecutó el harness completo. TRACK_REC.md cita tests previos del autor, no independientes.

## Ensayos ejecutados

42 comprobaciones JS de modelos y texto; 41/42 en primer intento debido a un criterio textual propio incorrecto (buscaba ausencia de SLOT_ZONES =), corregido y reejecutado zone-packer-present: PASS. Resultado final 42/42, 0 FAIL restantes. Adicionalmente 11 unittest Python 3.13.5 en 0.104s, ejecutando funciones ima_encode, key_split, user_slot y constantes transcritas de forma aislada del blob sampleio.py (no módulo entero importado). 53 comprobaciones finales en total, con solapamiento de algunos criterios, no 53 funcionalidades distintas ni cobertura integral. Ninguna ejecución de Rust/C del firmware, ningún dispositivo conectado.

### Vectores JS (42)

| Grupo | IDs y resultados |
|---|---|
| Capacidad/recorte (8) | jam-cap=614400, sloop-cap=162816, jam-full-after-replace=min(800000,614400-120000)=494400, sloop-clips=162816, sample-rate=22050, trim-resample-count=11025 para 22050 frames a 44100, low-rate-not-upsampled=8000, peak-normalization redondeo=31784 |
| Códecs (9) | ulaw-zero=FF, positive-max=80, negative-max=00; IMA-table-length=89, IMA-first-two=[1000,-1000] => F7, IMA-first-two-state=[-19,16], IMA-odd-packing=33 bytes/65 samples, SLOOP-max-bytes=81408, SLOOP-rate-Q16=32768 |
| Zonas (5) | zones-3=[0,54],[55,66],[67,127]; zones-one=[0,127]; zones-duplicate-root-invalid-range=[61,60]; zone-import-one comprobado por texto; zone-packer-present corregido PASS |
| Captura (8) | capture-downmix-cancel=0, capture-downmix-odd=(-3+0)>>1=-2, capture-target-delay=2476, capture-step-clamp=66191, capture-i32-product-overflow-model=-131071, capture-PSRAM-pool-0=0, pool-1=2097152, pool-2=6291456 |
| Loops y texto (12) | dub-0=3000, dub-50=8000, dub-100=13000 para old10000/input3000; dub-clip-pos=32767, dub-clip-neg=-32768; alloc-gap=30 con pool100 y ocupados [0,30],[60,20], n20; alloc-fragmentation=null con pool100 y [20,20],[60,20], n30; loop-lat-wrap=85 para pos10/lat25/len100; old-take-cleared-before-alloc; loop-modes-source; silence-padding; host-test-present, todos PASS |

Procedimiento: derivar ecuaciones de los blobs fijados; mu-law usa sign/bias132/limit32635 y tabla de exponentes; IMA usa IMA_STEP/IMA_IDX del hook; alloc avanza a final de cada bloque solapado, rechaza si at+n>pool; comprobaciones textuales de h[6]=1, rango 0..127, user_slot y SLOT_ZONES=16, enum TM_STD/TM_LOOP, orden de borrado/alloc, padding y CHECK/return del harness. JS no simula hardware.

### Ejecución Python de funciones extraídas (11)

| Caso | Resultado |
|---|---|
| test_header | FSMP, versión1, 3 zonas, 480 bytes |
| test_crc | data98 bytes, CRC32 coincide |
| test_roots_and_offsets | entrada no ordenada: root72/n65, root48/n66, root60/n64; orden final 48,60,72 con offsets33,66,0; rangos correctos |
| test_one_zone | root60, 0..127, one-shot |
| test_duplicate_roots | zona central 61..60 reproducida |
| test_empty | rechazo 0 zonas |
| test_too_many_zones | rechazo 17 zonas |
| test_maximum | 162816 samples =>81408 bytes |
| test_over_capacity | rechazo 162817 samples |
| test_adpcm_vector | [1000,-1000], loop_start1 => F7, estado (11,8) |
| test_odd_nibble | 65 samples =>33 bytes, nibble alto final0 |

Fixture principal: user_slot('TEST',[([1000]*65,72,None,None),([-1000]*66,48,None,None),([0]*64,60,None,None)]). Usar struct.unpack_from('<5I2h4B',h,32+28*i) para validar zona; <II offset16 para tamaño/CRC. Los datos son sintéticos y no se escriben en ROM. PASS de casos adversos refleja comportamiento esperado, no garantía de seguridad. Harness local conserva atribución/licencia original; no se publica código copiado de terceros en repo central.

## Cierre y aprovechamiento conceptual

BBL-07 código y modelos; BBL-08 código/modelos, niveles y hardware pendientes; BBL-09 formato multizona comprobado con Python aislado, captura automática VST pendiente de fuente y pruebas; BBL-10 código/modelos, ejecución completa y persistencia de buffers pendientes. Posibles interesados: PRACTICE para audición/edición pedagógica, LINK para sincronización MIDI, MUSIC ANALYZER para preservar capturas y bancos de referencia; CONNECTION LAB para documentar conexiones compatibles (no autorizar compra/conexión). No modificar módulos, protocolos, QueryGate, STEPPA ni registros. No ampliar destinos del lote ni fusionar PR. CI fase4 anterior PASS: [Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47953423004), [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47953422912). CI fase5 se consulta por SHA. Siguiente fase 6: BBL-11/12 audio multipista y procesamiento.

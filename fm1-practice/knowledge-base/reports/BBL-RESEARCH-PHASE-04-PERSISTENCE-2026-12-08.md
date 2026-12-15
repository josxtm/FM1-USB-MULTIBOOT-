# Investigación BBL — fase 4/7: persistencia y almacenamiento

Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), revisión anterior 69e8d816dc2af74928678c4aa042cb2394093b0a. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md). Alcance BBL-04, BBL-05, BBL-06. Investigación y modelos offline; sin implementación ni modificación de productos, hardware o firmware. BBL-05 grabación directa de sesión máster sigue sin acreditar.

## Fuentes

Repositorio [BBL-MOD-SWAPPER gh-pages](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages). SHA son blobs de los archivos consultados, no commits.

| Archivo | Blob |
|---|---|
| source/src/states.rs | 0e24f3ef4ab84b4830f6fc7d051c19bfe789da8b |
| source/src/nor.rs | 448949eef9939500a1d01462b6449560e84c04a5 |
| source/src/lab.rs | dbcf594e5e8e1d0495baf29537f718d29d3c0812 |
| source/src/audio_in.rs | bfb4dfcef6d3043da69bf4bf7c82ed643e73635e |
| source/src/hooks/jambox.rs | 66f2111709d6e95fc5edc915cc58b1ce17dc6da1 |
| source/src/main.rs | 84dafbb23fee3e2f31cdbf3cf1dedc844cb3c9b0 |
| source/build.rs | e571fcacf7488fc69d7c9e7b74855ef1ff96bf27 |
| source/ports/jambox/firmware/src/trec.c | caa1aba08cd23de83b0c597974ce0d8ae00a5f8d |
| guide/index.html | 45372d1b0e180fbf447b4db786094222b3a49a9f |
| ports/index.html | ebcb259de5f2584003c5c2c17b6264d4d17a30a1 |
| source/src/roms.rs | e5a30066dd9a1c926f74580910879b48467b7ca5 |

V1 01:15–03:00: referencia visual de inventario anterior (sin nueva inspección de vídeo en esta fase). Búsquedas de código session, recording WAV, master recording, wav_header, record session devolvieron cero resultados por conector; búsqueda web no aportó fuente relevante. Rutas source/src/rec.rs, record.rs, wav.rs 404; funciones WAV encontradas en lab.rs. No equivale a demostrar ausencia de grabador máster en todas las revisiones.

## BBL-04 — snapshots

states.rs + build.rs: snapshot de tres rangos del mod, .data, .bss y .uninit/OCRAM delimitados por linker, no de toda la máquina ni de todo PSRAM. Overlay pausa render e input de panel del mod según lab.rs; el runtime sigue funcionando. La ruta MIDI de main.rs no está condicionada explícitamente por lab.open: no afirmar aislamiento universal frente a MIDI durante guardado. NOR completa excluida salvo área de samples de JAMBOX bajo fw_hook_jambox; state_mem incluye tabla y datos utilizados redondeados a 4 KiB. No se acredita conservación de buffers de loops PSRAM ni de estado de periféricos. STM32/Teensy/FWSC nativo no intercambiables.

STATES/<STEM>/S0001.SST...S9999.SST y numerados antiguos 01.SST...99.SST aceptados por parser. MAX=999 entradas recogidas antes de ordenar: si carpeta excede límite, no garantiza mostrar las 999 más nuevas. Nuevo índice = min(top+1,9999), por lo que techo puede reutilizar último archivo; no afirmar guardados ilimitados. Etiqueta 12 caracteres, CRC32 IEEE del cuerpo, no autenticación. .SMP nombrado por CRC32 hexadecimal, sin cabecera propia; se reutiliza por existencia y tamaño al guardar, CRC comprobado al cargar. Formato .SST:

| Offset | Bytes | Campo |
|---:|---:|---|
| 0 | 8 | FM1STATE |
| 8 | 4 | versión formato 1 |
| 12 | 4 | CRC ROM del tag |
| 16 | 4 | CRC cuerpo |
| 20 | 24 | 3 pares dirección/longitud u32 LE |
| 44 | 8 | stem |
| 52 | 4 | offset NOR samples |
| 56 | 4 | longitud NOR samples |
| 60 | 4 | CRC paquete |
| 64 | 12 | label |
| 76 | 436 | resto cabecera |
| 512 | variable | concatenación de tres regiones |

ours compara magic, versión, CRC ROM, rangos y stem. hdr_smem comprueba alineación y límites mediante resta. info comprueba cabecera y longitud, no CRC cuerpo. Save: header CRC0, cuerpo por hasta 8192 bytes, reescribe cabecera con CRC final. Puede sobrescribir in-place; no archivo temporal/rename transaccional. ram_end ignora resultado de cierre por abort. Load: RamCheck CRC, PackCheck CRC/tamaño cuando corresponde, PackIn sectores distintos, RamIn segunda lectura; no CRC de segunda lectura y no rollback. Si falla tras mutación, Res::Broken y main reinicia menú. Si cambia archivo entre verificación y segunda lectura, no se acredita detección. PackOut comprueba flush; reutilización de paquete igual tamaño no comprueba su contenido. Borrar SST no borra paquete (posibles huérfanos). Rename modifica label, fuera del CRC de cuerpo.

## NOR persistente (separado del snapshot)

nor.rs: hasta 256 sectores de 4096 bytes, bitmap DIRTY en RAM; escritura/erase marca sector. DATA/<STEM>.NOR, sector por paso; puede ampliar con FF; borra dirty solo tras write+flush correcto. main.rs 1077-1082 permite paso cada 100 ms y solo fuera del overlay/menu. Un fallo detiene mirroring, conserva dirty en RAM y flash; no se acredita reintento automático ni vaciado completo antes de reset. Con 256 sectores y sin ampliación, límite nominal mínimo aproximado 25.6 s a 10 operaciones/s (no medido). Al cambiar ROM se restaura NOR; fase3 detectó error de lectura tratado como EOF. Copia de SD puede quedar obsoleta. No confundir snapshot con backup integral.

## BBL-05 — captura

lab.rs 2551–2776 y 3170: Sample Lab guarda SAMPLES/RECORDED/AUDIO001.WAV...AUDIO999.WAV, PCM mono 16-bit LE 44100 Hz, 88200 B/s, header RIFF 44 bytes. Fuente audio_in del Audio Shield, no máster digital de todos los mods. REC_MAX=10*60*44100 (52,920,000 bytes datos); sin PSRAM se escribe en bloques hasta 2048 samples (4096 B) usando ring 16384 según audio_in.rs; contador de pérdidas si tarjeta lenta. Con PSRAM ring 2*1024*1024 samples, margen512, máximo teórico 47.543 s por toma (guía ~47s); guarda después por hasta 16KiB por paso. Disparo incluye hasta 2205 muestras anteriores (50ms). Menos de 441 muestras se elimina. El límite 10 min no es duración garantizada; código PSRAM aplica menor de REC_MAX y keep. trec.c contiene grabación por pista/loops PSRAM, diferente de sesión máster SD; fase5 lo estudiará.

Hallazgos: placeholder de cabecera declara 0x0FFF0000 muestras; corte antes de rec_finish deja tamaños inconsistentes. rec_put incrementa r_at/r_len aunque write falle; cabecera final puede declarar datos no escritos. rec_finish ignora resultado seek/write/close; no demuestra finalización durable. Código WAV no incluye CRC del audio. No hay prueba real de pérdida, tarjeta llena o duración. No acreditar grabación de sesión estéreo completa, grabación multipista ni reproducción bit-perfect del máster.

## BBL-06 — reproducción

lab.rs 336–455, 1329–1455: parse WAV PCM (8/16/24/32 bits) y float32; AIFF y AIFC NONE/twos/sowt/fl32/FL32 según código. 1..8 canales, 1000..192000 Hz, hasta 64 chunks. Reproducción mediante mezcla aritmética a mono16, ring efectivo 8192 samples en builds con hook (comentario inicial antiguo dice 2048), interpolación lineal Q32, pitch según tecla y octava, envolvente de 64 frames, salida mono duplicada a L/R. No conserva panorama original, ni equivale a reproducción multitrack. Posible cancelación estéreo antífase. Tamaño de data limitado por bytes realmente presentes; parser no es verificación integral RIFF. AIFF SSND offset se suma a inicio pero longitud declarada solo resta8, no offset; potencial lectura más allá de datos del chunk si hay chunks posteriores. feed interpreta lectura corta como fin, render puede registrar starved y no avanzar si falta par de samples. Última muestra no se interpola sin sucesora. No afirmar compatibilidad universal. Posible uso conceptual PRACTICE para audición y MUSIC ANALYZER para ingestión de capturas; conservar audio original en un futuro diseño.

## Comprobaciones offline

30 unittest Python ejecutadas en memoria, 30 PASS, 0 FAIL, 0.004s. Modelos independientes de formato y condiciones de código, no ejecución Rust/firmware. La prueba WAV roundtrip usa lector wave de Python con un segundo de datos sintéticos PCM; no mide reproducción BBL. Algunas pruebas reproducen condiciones adversas esperadas y cálculos simples, no seguridad física.

| Grupo | Pruebas |
|---|---|
| SST y SMP (16) | state_valid/version/length/corruption/label_not_crc/range; pack_good/missing/bad/range/alignment/reuse_size_only; second_read_mutation; new_number_ceiling; names; list_cap_before_sort |
| NOR (1) | mirror_sector_pending |
| WAV y capacidad (6) | wav_roundtrip/truncated/placeholder/failed_write_counter/max; psram_limit |
| Reproducción (7) | downmix_cancellation/truncation; interpolation; playback_pitch_quantization; last_sample; data_clamp; aiff_offset |

Reproducción de vectores principales: RAM sintética bytes 0..71, rangos ficticios (0x20000000,16),(0x20000010,24),(0x20200000,32), CRC ROM 0x12345678, stem JAMBOX, cabecera 512 conforme tabla, zlib.crc32 cuerpo. Alterar último byte, ROM o rango y comprobar rechazo según modelo; alterar label no altera CRC. Pack de 4096 bytes valor7, CRC calculado, comparar faltante, tamaño y contenido corrupto. WAV header PCM16 mono 44100, un segundo de patrón [-32768,-1,0,1,32767] repetido8820 veces; Python wave verifica metadatos y bytes idénticos. WAV truncado declara 1000 frames y solo 100 bytes: wave devuelve 100 bytes aunque cabecera declara 1000. Placeholder data=0x1FFE0000. Downmix [20000,-20000] =>0; [-3,0] =>-1 con truncado hacia cero. Interpolación 100 a300 con fracción .25 =>150. Los casos de contador fallido, segunda lectura, AIFF offset y mirror son modelos simplificados, no fault injection real ni ejecución de parser upstream.

## Cierre

BBL-04 contrastada código/modelos; BBL-05 captura mono de línea contrastada, sesión máster completa NO VERIFICADA; BBL-06 audición mono contrastada, reproducción de sesiones máster no demostrada. Compilación Rust/Teensy y hardware pendientes; no TX ni escritura física. No modificar proyectos, QueryGate, STEPPA ni registros. No fusionar PR. CI fase3 anterior PASS: [Shared Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47952055982) y [Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47952055956). CI de este informe por su SHA. Siguiente fase 5 BBL-07/08/09/10 (sampling, captura, multisampling, loops).

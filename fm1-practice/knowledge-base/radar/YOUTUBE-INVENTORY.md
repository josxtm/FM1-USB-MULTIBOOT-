# YouTube FM1 Radar — inventario de hallazgos

Registro acumulativo de fuentes públicas candidatas para MWAVE-FM1. Cada nueva revisión debe comprobar la identidad por ID de YouTube (cuando exista), o título normalizado + canal; conservar las referencias originales y corregir metadatos cuando haya evidencia. No confundir un enlace de búsqueda, una publicación comunitaria o una fecha de release con un vídeo verificado.

## Directiva permanente de incorporación — 2026-12-04

Orden del usuario: todo vídeo nuevo interesante para MWAVE-FM1 se incorpora al inventario central en la misma operación de búsqueda, sin solicitar autorización adicional por cada registro. Aplica a búsquedas manuales, hallazgos aportados por el usuario, YouTube FM1 Radar y Knowledge Radar. Recuperar primero la versión más reciente (incluida PR documental abierta), deduplicar por ID de YouTube y conservar metadatos, fuente, fecha real o estimada, prioridad, firmware, módulos y estado de evidencia. Registrar también candidatos no verificables en sección separada, sin contarlos como confirmados. Actualizar el registro existente mediante PR documental, conservar histórico, verificar lectura posterior y declarar bloqueo si no se puede persistir. No dar por guardado un hallazgo sin evidencia de escritura. No modificar productos, permisos, frecuencias ni activar nodos pausados.

## Fuente permanente prioritaria — Bronsky_Basevi (alta 2026-12-09)

- Canal canónico: [Bronsky_Basevi](https://www.youtube.com/channel/UC9n3yeBB9VoczIqDctYXiSg), @bronskybasevi. ID: `UC9n3yeBB9VoczIqDctYXiSg`. Fuente comunitaria, P1, seguimiento permanente dentro del ciclo autorizado existente de FM1 Knowledge Radar; consultar novedades de vídeos y Shorts, recuperar pendientes y deduplicar antes de incorporar nuevos hallazgos. No crear automatización ni variar horarios.
- Alcance: MIDI USB, MiniLab 3, audio USB, editores, SLOOP, NACHTFAHRT y herramientas externas. Localizar código, licencia y descargas de SPECTRA 2000, MINILAB / FM1 BRIDGE, M SUITE y FM1 VISUALS ENGINE; contrastar versiones y reproducibilidad antes de promover a conocimiento validado. No contactar al autor sin autorización. No modificar hardware ni bootloader.
- Procedencia: consulta de YouTube mediante TubeAlfred el 2026-12-09, 30 resultados iniciales del canal; selección de 18 referencias de la [solicitud #198](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/198). Fechas exactas de publicación no verificadas; versiones desconocidas salvo nombres explícitos. Solo vídeo principal inspeccionado a partir del archivo aportado por Jose; demás metadatos/títulos/descripciones, no visionado completo. Prioridades y destinos orientativos, no órdenes de desarrollo.
- Deduplicación: IDs contrastados contra inventario de la rama base y revisión abierta #128; no acredita contraste de todos los lotes ni duplicados de contenido. Mantener revisión #128 independiente.

| ID | Vídeo | Firmware/tema | Prioridad | Destino de interés | Evidencia y pendiente |
|---|---|---|---|---|---|
| miIkdUgp2dU | [FM1 interconectado](https://www.youtube.com/watch?v=miIkdUgp2dU) | NACHTFAHRT | P1 | LINK, MUSIC ANALIZER | Vídeo aportado e inspeccionado; puente MIDI y analizador visibles, sin certificación de cableado |
| L46pCYi8-yM | [M Suite para SLOOP](https://www.youtube.com/watch?v=L46pCYi8-yM) | SLOOP | P1 | LINK, PRACTICE, ANALIZER | Descripción: editor, sampler, mapeo MiniLab 3; código/licencia pendientes |
| QSfTwnS3HFo | [FM1 a DAW](https://www.youtube.com/watch?v=QSfTwnS3HFo) | AMB-1 | P1 | LINK, MUSIC ANALIZER | Descripción: audio y MIDI; contrastar por versión |
| kGx7JH8vahA | [FM1 MIDI Visuals](https://www.youtube.com/watch?v=kGx7JH8vahA) | NACHTFAHRT | P1 | LINK, SCREEN | Descripción: MIDI Bridge y Visuals Engine; no acredita espejo TFT |
| iCPa4RZARfY | [Editor, sampler y mapeado MIDI](https://www.youtube.com/watch?v=iCPa4RZARfY) | Desconocido | P1 | LINK, PRACTICE | Título; contenido pendiente |
| nbGgsTvtIfA | [FM1 en DAW y VST](https://www.youtube.com/watch?v=nbGgsTvtIfA) | Desconocido | P2 | LINK, ANALIZER | Título; no acredita plugins funcionales |
| Mr_1aJM58T8 | [Sampler FM1](https://www.youtube.com/watch?v=Mr_1aJM58T8) | SLOOP | P2 | PRACTICE | Descripción; pendiente de contraste |
| Q21f_8eJZ_8 | [SLOOP FM1](https://www.youtube.com/watch?v=Q21f_8eJZ_8) | SLOOP | P2 | PRACTICE | Título; pendiente |
| Lewr4QbTQmE | [Top 10 firmwares](https://www.youtube.com/watch?v=Lewr4QbTQmE) | Varios | P2 | PRACTICE, ANALIZER | Descripción; no adoptar ranking sin contraste |
| FOqpPaC37Ic | [NACHTFAHRT](https://www.youtube.com/watch?v=FOqpPaC37Ic) | NACHTFAHRT | P2 | PRACTICE, MUSIC ANALIZER | Metadatos; pendiente |
| JphxOPfWh3Y | [Nacht Bar](https://www.youtube.com/watch?v=JphxOPfWh3Y) | NACHTBAR | P2 | PRACTICE | Descripción; pendiente |
| JwMarON4iTQ | [Firmwares ambient/drone](https://www.youtube.com/watch?v=JwMarON4iTQ) | Varios | P2 | MUSIC ANALIZER, PRACTICE | Descripción; posible duplicado de contenido |
| YgudUhMWV6I | [Nuevo chip FM1](https://www.youtube.com/watch?v=YgudUhMWV6I) | Hardware | P1 | ANALIZER, PRACTICE | Descripción; contrastar JEDEC y fuentes oficiales |
| WkRXY_0_thw | [Recuperación FM1 bloqueado](https://www.youtube.com/watch?v=WkRXY_0_thw) | Hardware | P1 | PRACTICE, ANALIZER | Descripción; solo documentación, no modificar bootloader |
| Ldcz8AQGRzA | [Backup FM1](https://www.youtube.com/watch?v=Ldcz8AQGRzA) | Hardware | P1 | PRACTICE | Descripción; verificar procedimiento |
| EJzzU6m7x3Q | [Consejos para evitar bloqueos](https://www.youtube.com/watch?v=EJzzU6m7x3Q) | Hardware | P1 | PRACTICE | Título; solo documentación |
| nUyt8tn1IxU | [Protege tu FM1](https://www.youtube.com/watch?v=nUyt8tn1IxU) | Hardware | P1 | PRACTICE | Título; solo documentación |
| pVxKGFMZkeg | [FM2 evo](https://www.youtube.com/watch?v=pVxKGFMZkeg) | Concepto | P2 | Knowledge Radar | Autor lo describe como render no oficial; no producto real |

## 2026-12-09 — ampliación aportada por Jose (fuentes permanentes)

Identidad de canales y metadatos contrastados por TubeAlfred el 2026-12-09; no visionado, fecha exacta de publicación ni prueba física. Los tres enlaces aportados corresponden a Animatek, Becky Santos y Luis Vivas. Otros resultados localizados por consulta de Bojanek/Vestal. Deduplicación contra inventario integrado y revisión abierta #128 por ID. Ver [directorio de fuentes](SOURCE-REGISTRY.md).

| ID | Canal | Vídeo | Prioridad | Destino de interés | Evidencia y pendiente |
|---|---|---|---|---|---|
| tHdZthKB6Uw | Animatek | [El sintetizador de 70 € que ha vuelto loca a la industria](https://www.youtube.com/watch?v=tHdZthKB6Uw) | P1 | PRACTICE, ANALIZER | Plataforma y comunidad; contrastar especificaciones |
| xmiWFjo3zao | Becky Santos | [M-VAVE FM-1: un sinte barato que puede convertirse en casi cualquier cosa](https://www.youtube.com/watch?v=xmiWFjo3zao) | P2 | PRACTICE, LINK | Identidad del canal corregida; no certificar Bluetooth ni operadores |
| 8Fmh1OBy9ek | Luis Vivas | [M-Vave FM1 — desembalaje y revisión](https://www.youtube.com/watch?v=8Fmh1OBy9ek) | P2 | PRACTICE | Primeros pasos |
| VqT_5yYlk8I | Grzegorz Bojanek | [FM-1 dub techno — Groove OS en directo](https://www.youtube.com/watch?v=VqT_5yYlk8I) | P1 | PRACTICE, MUSIC ANALYZER | Demostración; sin análisis musical completo |
| cZLYrZaLDUk | Charles Vestal | [X0X — Higher State of Consciousness](https://www.youtube.com/watch?v=cZLYrZaLDUk) | P1 | PRACTICE, MUSIC ANALYZER | Demostración X0X; contrastar versión |
| pahaM6nzucE | Charles Vestal | [FoMni-1 — firmware inspirado en Omnichord](https://www.youtube.com/watch?v=pahaM6nzucE) | P2 | PRACTICE | Metadatos |
| d84QXnfulRE | Charles Vestal | [LOOM-8 — groovebox de secuenciación](https://www.youtube.com/watch?v=d84QXnfulRE) | P1 | PRACTICE, LINK | Metadatos |
| c2sSxVVMzxQ | Charles Vestal | [Polly — arreglista de bolsillo](https://www.youtube.com/watch?v=c2sSxVVMzxQ) | P2 | PRACTICE | Metadatos |

## 2026-12-04 — búsqueda retrospectiva 2026-11-04 a 2026-12-04

Origen: resultados de la sesión de búsqueda solicitada por el usuario el 04-12-2026. Windsor.ai solo permite analítica de canales propios; TubeAlfred devolvió HTTP 402, sin créditos. La sesión informó resultados de búsqueda web, cobertura parcial. Este registro conserva esos resultados como **candidatos pendientes**, no como una validación independiente de su existencia, fechas, títulos, duración, BPM o prestaciones. No se ha reproducido ningún vídeo en esta operación de archivo. Fecha de referencia comunitaria distinta de fecha de subida.

| ID local | Vídeo o referencia | Fuente conservada | Prioridad propuesta | Destino de interés | Estado |
|---|---|---|---|---|---|
| YT-20261204-01 | NEW FM1 FIRMWARE: Unlocks the M-VAVE FM-1's Hidden WiFi (DanZai, 20:58) | [Búsqueda](https://www.youtube.com/results?search_query=DanZai+FM1+Unlocks+Hidden+WiFi) | P0 | WIFI, SCREEN, ANALIZER | ID y fecha pendientes |
| YT-20261204-02 | USB Storage on the FM-1!? 3 Songs From One Thumb Drive (SAMPLA 1.2; DanZai, 5:36) | [Búsqueda](https://www.youtube.com/results?search_query=DanZai+FM1+USB+Storage+SAMPLA+1.2) | P0 | LINK, ANALIZER | ID y fecha pendientes |
| YT-20261204-03 | STEPPA FM-1 FIRMWARE IS HERE! A Brand New Sound Engine For The FM-1 (DanZai, 9:56) | [Búsqueda](https://www.youtube.com/results?search_query=DanZai+STEPPA+FM-1+FIRMWARE+IS+HERE) | P0 | PRACTICE, LINK | ID y fecha pendientes; release referido 03-12 |
| YT-20261204-04 | SHRUB 1.40 — Full Review & Tutorial | [Matrixsynth](https://www.matrixsynth.com/2026/11/m-vave-fm-1-serumshrub-140-full-review.html?m=0) | P1 | PRACTICE | Referencia 30-11; ID pendiente |
| YT-20261204-05 | PERF-1 — Full Live Walkthrough | [Reddit](https://www.reddit.com/r/MVaveFM1/comments/1y8jlpu/full_live_walkthrough_of_perf1_free_firmware_that/) | P1 | PRACTICE | Referencia 29-11; ID pendiente |
| YT-20261204-06 | ARCADE RAT v2.0 — Walkthrough | [Reddit](https://www.reddit.com/r/MVaveFM1/comments/1y7t71i/release_v20_arcade_rat_v20_8_baremetal_arcade/) | P1 | Emulator/QA | Referencia 28-11; ID pendiente |
| YT-20261204-07 | SHRUB — Serum presets y sincronización Digitakt II | [Reddit](https://www.reddit.com/r/synthesizers/comments/1y71f2q/playing_serum_presets_on_a_tiny_mvave_fm1_with/) | P0 | LINK, PRACTICE | Referencia 27-11; ID pendiente |
| YT-20261204-08 | Spampy — recreación del sintetizador de Maniac | [Reddit](https://www.reddit.com/r/MVaveFM1/comments/1y3dhov/maniac_flashdance_synth_intro_on_mvave_fm1/) | P1 | PRACTICE, MUSIC ANALIZER | Referencia 23-11; ID pendiente |
| YT-20261204-09 | SAMPLA 1.0 — sampling de audio real | [YouTube](https://www.youtube.com/watch?v=tIp602tX-DY) | P0 | PRACTICE, ANALIZER | ID aportado tIp602tX-DY; título y fecha 18-11 pendientes de contraste |
| YT-20261204-10 | SHRUB — Real-Time Sound Design & Tutorial | [Matrixsynth](https://www.matrixsynth.com/2026/11/m-vave-fm-1-now-is-free-serum-real-time.html) | P1 | PRACTICE | Referencia 18-11; ID pendiente |
| YT-20261204-11 | DECIMA1 — instalación de firmwares y diferencias Flash | [Matrixsynth](https://www.matrixsynth.com/2026_11_07_archive.html) | P0 | PRACTICE, Emulator/QA | Referencia 07-11; ID pendiente |

### Demostraciones musicales candidatas

Fuente de canal referida: [DanZai](https://www.youtube.com/@DanZaiOfficial). No se conservan IDs individuales ni fechas verificadas. Prioridad P2 para PRACTICE y MUSIC ANALIZER; no utilizar como banco de referencia científica sin material autorizado y anotación independiente.

| ID local | Firmware | Estilo referido | BPM referido |
|---|---|---|---:|
| YT-20261204-12 | STEPPA | Minimal Drum and Bass | 177 |
| YT-20261204-13 | STEPPA | Chip Drum and Bass | 171 |
| YT-20261204-14 | STEPPA | Full On Psytrance | 144 |
| YT-20261204-15 | STEPPA | Uplifting Hard Trance | 140 |
| YT-20261204-16 | STEPPA | Complextro House | 131 |
| YT-20261204-17 | SAMPLA | UK Garage | 130 |
| YT-20261204-18 | SAMPLA | Deep House | 120 |
| YT-20261204-19 | SAMPLA | Dusty Trip Hop | 89 |
| YT-20261204-20 | SAMPLA | Dark Trip Hop | 78 |
| YT-20261204-21 | SAMPLA | Lo-Fi Hip Hop | 78 |

### Pistas técnicas complementarias (no contar como vídeos)

| Referencia | Hallazgo referido; pendiente de contraste | Interés |
|---|---|---|
| [lilfm1buddy](https://github.com/konsumer/lilfm1buddy) | Programador ESP32-S3 | MULTIBOOT, MANAGER, LINK; solo documentación |
| [INTREPID 1.0](https://danzaimusic.com/firmware/intrepid/) | Wi-Fi interno; release referido 25-11 | WIFI, SCREEN, ANALIZER |
| [SAMPLA 1.2.1](https://danzaimusic.com/firmware/sampla/) | Almacenamiento USB, WAV, canciones, alimentación externa | LINK, ANALIZER, PRACTICE |
| [LOOM-8](https://www.youtube.com/results?search_query=FM-1+LOOM-8+MIDI+export) | Exportación MIDI referida 03-12; enlace específico no disponible | MUSIC ANALIZER, PRACTICE |

### Seguimiento y límites

- 21 referencias audiovisuales candidatas: 11 títulos/referencias y 10 demostraciones sin ID; 6 referencias P0. Cuatro pistas complementarias. No equivale a 21 vídeos distintos confirmados.
- Priorizar INTREPID, SAMPLA, STEPPA; contrastar contra fuentes primarias y lotes existentes antes de crear aportaciones CONTRACT v2. SHRUB ya tiene investigación previa: [lote 1.63](../batches/2026-12-04-shrub-midi-host-v1.0.0.json); no duplicar sus conclusiones.
- Comprobación estructural de inventario: no se encontró un archivo YouTube en el árbol de docs/fm1-practice, revisión dbbc3b29825baac04bd744a19c04cb7e49094009. Los 21 IDs locales son distintos; deduplicación completa por ID de vídeo y frente a otros lotes pendiente. No modificar lotes existentes, catálogo de firmwares, permisos, programación ni nodos pausados.
- Para cada nuevo ciclo autorizado: recuperar este inventario, añadir solo hallazgos o evidencia nueva, registrar fecha de consulta, publicación real si disponible, canal, URL directa, prioridad, estado, versión y destino. Mantener historial Git por PR; no tratar las prioridades como órdenes de ejecución.
- Validación externa de URLs y fechas: pendiente. CI: pendiente de ejecución tras PR. Integración en productos: no acreditada.


## 2026-12-04 — ampliación ProClipper (inventario canónico por ID)

Fuente: listados de los canales [DanZai](https://www.youtube.com/@DanZaiOfficial), [DECIMA1](https://www.youtube.com/@DECIMA1) y [NatLife Sounds](https://www.youtube.com/@NatLifeSounds), modo flat, 50 registros por canal. Periodo 04-11 a 04-12 inclusive; 150 recuperados, 101 seleccionados (49/40/12). Fechas de subida aproximadas, títulos y duraciones devueltos por el proveedor; no reproducción, transcripción, verificación física ni confirmación de prestaciones. Tres créditos consumidos; consulta NatLife inicialmente falló por URL de canal, corregida sin cargo adicional. Los títulos sin mención explícita al FM-1 se clasifican provisionalmente por contexto. No incluye exhaustivamente Shorts/directos; los dos primeros listados alcanzaron el límite antes de poder acreditar cobertura total. Prioridades y destinos son orientativos, no órdenes ni activación de nodos.

La tabla siguiente es la lista deduplicada de 101 IDs de ProClipper. La sección anterior permanece como historial; la columna alias indica qué referencias previas quedan reconciliadas (no contarlas de nuevo). El registro 11 agrupa fuentes sobre Flash, comparar con VNFZqDnTFYs y oOd2Hdg3OBE sin equipararlos. No se han contrastado todos los lotes CONTRACT v2.

| ID YouTube | Fecha aprox. | Canal | Título y enlace | Duración | Prioridad | Tipo | Destino de interés | Alias histórico |
|---|---|---|---|---:|---|---|---|---|
| E_ULwXpCsTQ | 2026-12-03 | DanZai | [STEPPA FM-1 FIRMWARE IS HERE! A Brand New Sound Engine For The FM-1](https://www.youtube.com/watch?v=E_ULwXpCsTQ) | 9:56 | P0 | Firmware/funciones | PRACTICE | YT-20261204-03 |
| yj5zuXTVZr8 | 2026-12-01 | DanZai | [USB Storage on the FM-1!? 3 Songs From One Thumb Drive (SAMPLA 1.2)](https://www.youtube.com/watch?v=yj5zuXTVZr8) | 5:36 | P0 | Conectividad | LINK, PRACTICE | YT-20261204-02 |
| O2KOX5roibQ | 2026-12-01 | DanZai | [Street Fighter II on the M-VAVE FM-1: all 12 stage themes \| SUPER16 1.0 firmware](https://www.youtube.com/watch?v=O2KOX5roibQ) | 3:03 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| FP-x0AJWbY8 | 2026-12-01 | DanZai | [Blanka's theme on the M-VAVE FM-1: Street Fighter II on SUPER16 1.0 firmware](https://www.youtube.com/watch?v=FP-x0AJWbY8) | 3:28 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| wH20SngKkBU | 2026-11-28 | DanZai | [NEW FM1 FIRMWARE OUT NOW: M-VAVE FM-1 Plays a Week of London Weather](https://www.youtube.com/watch?v=wH20SngKkBU) | 2:36 | P1 | Wi-Fi | WIFI, SCREEN | — |
| Coq7fiqwblM | 2026-11-27 | DanZai | [New FM-1 Firmware. SNES Music on the FM-1 - SUPER16](https://www.youtube.com/watch?v=Coq7fiqwblM) | 11:09 | P1 | Firmware/funciones | PRACTICE | — |
| dMCqo8DKsCY | 2026-11-27 | DanZai | [NEW FM-1 FIRMWARE OUT NOW: The M-VAVE FM-1 Plays a Week of Live Weather in Moscow](https://www.youtube.com/watch?v=dMCqo8DKsCY) | 2:36 | P1 | Wi-Fi | WIFI, SCREEN | — |
| 1_GCVCBK6Rg | 2026-11-27 | DanZai | [What Does a Cold Week in Berlin Sound Like? M-VAVE FM-1 Weather Radio](https://www.youtube.com/watch?v=1_GCVCBK6Rg) | 2:36 | P1 | Wi-Fi | WIFI, SCREEN | — |
| bZ-uC2StmDM | 2026-11-26 | DanZai | [New FM-1 Firmware Out Now: What Does a Week of Tokyo Weather Sound Like?](https://www.youtube.com/watch?v=bZ-uC2StmDM) | 2:36 | P1 | Wi-Fi | WIFI, SCREEN | — |
| JxvDCUYF05M | 2026-11-26 | DanZai | [NEW FM-1 FIRMWARE OUT NOW: M-VAVE FM-1 Plays the Live Weather, Auckland to Sydney](https://www.youtube.com/watch?v=JxvDCUYF05M) | 1:09 | P1 | Wi-Fi | WIFI, SCREEN | — |
| kpeYHNvqm4A | 2026-11-26 | DanZai | [144 BPM of Full On Psytrance from one FM-1 - STEPPA firmware demo song](https://www.youtube.com/watch?v=kpeYHNvqm4A) | 1:51 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-14 |
| zPxMEc9zpLw | 2026-11-25 | DanZai | [NEW FM1 FIRMWARE OUT NOW: M-VAVE FM-1 Plays the Live Weather of 20 US Places, Hawaii to New York](https://www.youtube.com/watch?v=zPxMEc9zpLw) | 6:47 | P1 | Wi-Fi | WIFI, SCREEN | — |
| qp3wAISor5Q | 2026-11-25 | DanZai | [NEW FM1 FIRMWARE: Unlocks the M-VAVE FM-1's Hidden WiFi - Jam to Live Weather Around the World](https://www.youtube.com/watch?v=qp3wAISor5Q) | 20:58 | P0 | Wi-Fi | WIFI, SCREEN | YT-20261204-01 |
| XAKdg5r0RYk | 2026-11-24 | DanZai | [Robostep basses that talk and scream on the FM-1? STEPPA firmware demo song](https://www.youtube.com/watch?v=XAKdg5r0RYk) | 1:32 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| BMT4m6tANBQ | 2026-11-24 | DanZai | [STEPPA by DanZai: Chip DnB on M-VAVE FM-1 firmware, 171 BPM demo song](https://www.youtube.com/watch?v=BMT4m6tANBQ) | 1:04 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-13 |
| JmluKUoxNsU | 2026-11-24 | DanZai | [Dual-core FM-1 firmware STEPPA: a Minimal Drum and Bass demo song, 177 BPM](https://www.youtube.com/watch?v=JmluKUoxNsU) | 1:02 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-12 |
| 04wHK8et0uM | 2026-11-23 | DanZai | [SAMPLA on the M-VAVE FM-1: UK Garage 2-Step at 130 BPM (demo song)](https://www.youtube.com/watch?v=04wHK8et0uM) | 1:55 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-17 |
| yiOYebx_gKI | 2026-11-22 | DanZai | [FM-1 firmware STEPPA - Uplifting Hard Trance demo song, 140 BPM, Dec 1](https://www.youtube.com/watch?v=yiOYebx_gKI) | 1:54 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-15 |
| HwnkR1O97EY | 2026-11-22 | DanZai | [Pumping House at 131 BPM on an FM-1 - STEPPA firmware Complextro demo song](https://www.youtube.com/watch?v=HwnkR1O97EY) | 2:00 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-16 |
| czIjULhf6xc | 2026-11-22 | DanZai | [Insane FM1 Sound Engine - FM-1 firmware: STEPPA Wonky dubstep demo song](https://www.youtube.com/watch?v=czIjULhf6xc) | 1:22 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| FPi8UppPqBM | 2026-11-21 | DanZai | [M-VAVE FM-1 meets SAMPLA Firmware: a Deep House demo song at 120 BPM](https://www.youtube.com/watch?v=FPi8UppPqBM) | 2:33 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-18 |
| tVRAbPhUI8A | 2026-11-21 | DanZai | [Lo-Fi Hip Hop on the M-VAVE FM-1 at 78 BPM \| SAMPLA 1.0 demo song](https://www.youtube.com/watch?v=tVRAbPhUI8A) | 3:01 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-21 |
| duy532wi824 | 2026-11-21 | DanZai | [Dusty Trip Hop on the M-VAVE FM-1 - a SAMPLA 1.0 demo song (89 BPM)](https://www.youtube.com/watch?v=duy532wi824) | 2:20 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-19 |
| 55oxASShhOw | 2026-11-20 | DanZai | [Dark Trip Hop on an FM-1 sampler at 78 BPM \| SAMPLA firmware demo song](https://www.youtube.com/watch?v=55oxASShhOw) | 2:22 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | YT-20261204-20 |
| d_dYLJzRhks | 2026-11-20 | DanZai | [M-VAVE FM-1 Sampler Firmware - SAMPLA: Jungle Demo Song](https://www.youtube.com/watch?v=d_dYLJzRhks) | 2:07 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| IuXB9QjqzHU | 2026-11-20 | DanZai | [Christmas on the M-VAVE FM-1: SANTA firmware plays Jingle Bells as Dubstep](https://www.youtube.com/watch?v=IuXB9QjqzHU) | 1:17 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| 97PE36VdisI | 2026-11-20 | DanZai | [SANTA vs STEPPA: M-VAVE FM-1 Firmware Fight \| Who Wins?](https://www.youtube.com/watch?v=97PE36VdisI) | 1:46 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| tIp602tX-DY | 2026-11-20 | DanZai | [Sample REAL Audio Into Your FM-1: SAMPLA 1.0 Firmware (Boom Bap Beat, Start to Finish)](https://www.youtube.com/watch?v=tIp602tX-DY) | 11:26 | P1 | Tutorial | PRACTICE | YT-20261204-09 |
| CCvvCUBlri0 | 2026-11-20 | DanZai | [JIANT FM vs STEPPA: M-VAVE FM-1 Firmware Fight \| Who Wins?](https://www.youtube.com/watch?v=CCvvCUBlri0) | 1:51 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| 2q-_wHIeAD4 | 2026-11-20 | DanZai | [SLOOP vs STEPPA   M VAVE FM 1 Firmware Fight   Who Wins](https://www.youtube.com/watch?v=2q-_wHIeAD4) | 1:30 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| csDf-y90jRE | 2026-11-20 | DanZai | [Carol of the Bells goes Dubstep on the M-VAVE FM-1 \| SANTA firmware by DanZai](https://www.youtube.com/watch?v=csDf-y90jRE) | 1:15 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| yVHgnUcsvcI | 2026-11-20 | DanZai | [M-VAVE FM-1 firmware: BANG BANG 1.2 UPDATE adds a live SCREEN MIRROR (full screen, OBS mode)](https://www.youtube.com/watch?v=yVHgnUcsvcI) | 1:54 | P0 | Duplicación pantalla | SCREEN | — |
| XkIj8SuGSnc | 2026-11-20 | DanZai | [Festival Trap from an FM-1? STEPPA firmware demo song, 144 BPM, Dec 1](https://www.youtube.com/watch?v=XkIj8SuGSnc) | 2:24 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| KT0_hX3Fhs4 | 2026-11-20 | DanZai | [THE MAW feeds on Glitch IDM - STEPPA FM-1 firmware demo song, 131 BPM](https://www.youtube.com/watch?v=KT0_hX3Fhs4) | 1:47 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| kWQujskig28 | 2026-11-20 | DanZai | [AN FM1 CAN DO THIS? - NEW FM1 FIRMWARE - STEPPA 1.0 - INSANE!](https://www.youtube.com/watch?v=kWQujskig28) | 1:15 | P1 | Firmware/funciones | PRACTICE | — |
| BgExgKTH4lA | 2026-11-20 | DanZai | [Never heard an FM-1 like this? STEPPA firmware Robostep demo song](https://www.youtube.com/watch?v=BgExgKTH4lA) | 1:45 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| LnpkzpRv2vQ | 2026-11-20 | DanZai | [M-VAVE FM-1 firmware: BANG BANG 1.1 adds multitrack audio out (10 audio outputs into your DAW)](https://www.youtube.com/watch?v=LnpkzpRv2vQ) | 1:55 | P0 | Audio multipista | MUSIC ANALIZER | — |
| eUJFxJcZ_XM | 2026-11-20 | DanZai | [HOW THE HELL CAN THE FM1 DO THIS? INSANE NEW FIRMWARE!](https://www.youtube.com/watch?v=eUJFxJcZ_XM) | 1:33 | P1 | Firmware/funciones | PRACTICE | — |
| v3q_ZbAPK2Y | 2026-11-20 | DanZai | [Can an FM-1 write French House by itself? M-VAVE FM-1 custom firmware BANG BANG](https://www.youtube.com/watch?v=v3q_ZbAPK2Y) | 5:55 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| YyFIAa09f8E | 2026-11-20 | DanZai | [This M-VAVE FM-1 Wrote a 180 BPM IDM Track By Itself \| BANG BANG Custom Firmware](https://www.youtube.com/watch?v=YyFIAa09f8E) | 3:13 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| PMXdEdVjULY | 2026-11-20 | DanZai | [M-VAVE FM-1 Firmware - Disco House Track at 126 BPM, Full Song \| BANG BANG](https://www.youtube.com/watch?v=PMXdEdVjULY) | 4:20 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| d8xZRIU_nwc | 2026-11-20 | DanZai | [M-VAVE FM-1 Firmware - Share, Vote + Remix Songs \| The Bangboard Hot 100 (BANG BANG Firmware)](https://www.youtube.com/watch?v=d8xZRIU_nwc) | 2:05 | P1 | Firmware/funciones | PRACTICE | — |
| dl68QuPskEQ | 2026-11-20 | DanZai | [M-VAVE FM-1 Firmware Tutorial #1: Make Drum & Bass From Scratch \| BANG BANG](https://www.youtube.com/watch?v=dl68QuPskEQ) | 7:19 | P1 | Tutorial | PRACTICE | — |
| 2LcttSKGh1Y | 2026-11-20 | DanZai | [OUT NOW - M-VAVE FM-1 Firmware: BANG BANG](https://www.youtube.com/watch?v=2LcttSKGh1Y) | 9:58 | P1 | Firmware/funciones | PRACTICE | — |
| eee8b-Wbtak | 2026-11-20 | DanZai | [M-VAVE FM-1 Firmware - Gabber Track at 176 BPM, Full Song \| BANG BANG](https://www.youtube.com/watch?v=eee8b-Wbtak) | 4:00 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| KP_zulkm02I | 2026-11-20 | DanZai | [M-VAVE FM-1 Firmware Writes Its Own Jungle Track at 168 BPM \| BANG BANG](https://www.youtube.com/watch?v=KP_zulkm02I) | 2:52 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| XjjfUN3nY4I | 2026-11-20 | DanZai | [M-VAVE FM-1 Firmware DROPS TODAY: 10 Genres in 2 Minutes \| BANG BANG](https://www.youtube.com/watch?v=XjjfUN3nY4I) | 2:31 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| ZLP63diRs2A | 2026-11-13 | DanZai | [M-VAVE FM-1 x SYNTHWAVE \| BANG BANG Custom Firmware (50+ Genres, Auto Mode) by DanZai](https://www.youtube.com/watch?v=ZLP63diRs2A) | 3:01 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| KQergVjQx9Q | 2026-11-13 | DanZai | [M-VAVE FM-1 Firmware Can SING?! BANG BANG Vocals \| Pocket DX7 Groovebox by DanZai](https://www.youtube.com/watch?v=KQergVjQx9Q) | 1:01 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| BHE7gopHhbY | 2026-12-02 | DECIMA1 | [FM-1 Music for a Video Game](https://www.youtube.com/watch?v=BHE7gopHhbY) | 5:29 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| xj0rqvRUkx4 | 2026-11-30 | DECIMA1 | [Installing Firmware Offline](https://www.youtube.com/watch?v=xj0rqvRUkx4) | 6:47 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| _r1-omdfxDQ | 2026-11-29 | DECIMA1 | [FM-1 DARK-1](https://www.youtube.com/watch?v=_r1-omdfxDQ) | 13:16 | P1 | Firmware/funciones | PRACTICE | — |
| HxaxapSA7wk | 2026-11-28 | DECIMA1 | [3 Ways to Record the FM-1](https://www.youtube.com/watch?v=HxaxapSA7wk) | 6:48 | P0 | Grabación | MUSIC ANALIZER, PRACTICE | — |
| -nEpfBd6W3g | 2026-11-27 | DECIMA1 | [WIFI on the FM-1](https://www.youtube.com/watch?v=-nEpfBd6W3g) | 7:06 | P0 | Wi-Fi | WIFI, SCREEN | — |
| YSG8_ETP4f8 | 2026-11-26 | DECIMA1 | [FM-1 handy-1 (h1)](https://www.youtube.com/watch?v=YSG8_ETP4f8) | 9:31 | P1 | Firmware/funciones | PRACTICE | — |
| acSiMS14cXI | 2026-11-25 | DECIMA1 | [FM-1 Dock](https://www.youtube.com/watch?v=acSiMS14cXI) | 6:22 | P0 | Conectividad | LINK, PRACTICE | — |
| JNUVCLYzIlI | 2026-11-24 | DECIMA1 | [InfeKt FM-1 PRESETS](https://www.youtube.com/watch?v=JNUVCLYzIlI) | 14:00 | P1 | Presets | PRACTICE | — |
| SpCNzSUe13Y | 2026-11-23 | DECIMA1 | [InfeKt FM-1](https://www.youtube.com/watch?v=SpCNzSUe13Y) | 14:12 | P1 | Firmware/funciones | PRACTICE | — |
| U5Y0dl2hayQ | 2026-11-22 | DECIMA1 | [FM-1 Obervave PRESETS](https://www.youtube.com/watch?v=U5Y0dl2hayQ) | 8:27 | P1 | Presets | PRACTICE | — |
| RvtQKDrJ_Ng | 2026-11-21 | DECIMA1 | [FM-1 SLOOP Updates](https://www.youtube.com/watch?v=RvtQKDrJ_Ng) | 11:26 | P1 | Firmware/funciones | PRACTICE | — |
| 6568P5LU23k | 2026-11-20 | DECIMA1 | [FM-1 SPAMPY](https://www.youtube.com/watch?v=6568P5LU23k) | 17:07 | P1 | Firmware/funciones | PRACTICE | — |
| a_u877BZ0wI | 2026-11-20 | DECIMA1 | [What is the Bootloader?](https://www.youtube.com/watch?v=a_u877BZ0wI) | 5:37 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| VNFZqDnTFYs | 2026-11-20 | DECIMA1 | [FM-1 New VS Old Flash Chip](https://www.youtube.com/watch?v=VNFZqDnTFYs) | 3:27 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| wYDT46797SM | 2026-11-20 | DECIMA1 | [FM-1 Shrub PRESETS](https://www.youtube.com/watch?v=wYDT46797SM) | 9:37 | P1 | Presets | PRACTICE | — |
| VjIVFETFA9U | 2026-11-20 | DECIMA1 | [FM-1 Shrub [SERUM]](https://www.youtube.com/watch?v=VjIVFETFA9U) | 17:43 | P1 | Firmware/funciones | PRACTICE | — |
| btag2eXoMII | 2026-11-13 | DECIMA1 | [FM-1 S1Vave](https://www.youtube.com/watch?v=btag2eXoMII) | 10:27 | P1 | Firmware/funciones | PRACTICE | — |
| 35Cn4kHdFNI | 2026-11-13 | DECIMA1 | [FM-1 with MIDI Keyboards](https://www.youtube.com/watch?v=35Cn4kHdFNI) | 5:50 | P0 | Conectividad | LINK, PRACTICE | — |
| c38v6nLvEBk | 2026-11-13 | DECIMA1 | [FM-1 sloopDX](https://www.youtube.com/watch?v=c38v6nLvEBk) | 12:17 | P1 | Firmware/funciones | PRACTICE | — |
| 6htjeFKx5Wo | 2026-11-13 | DECIMA1 | [What is M-Flasher?](https://www.youtube.com/watch?v=6htjeFKx5Wo) | 5:11 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| oOd2Hdg3OBE | 2026-11-13 | DECIMA1 | [Installing FM-1 Firmware (NEW & OLD Flash Chip)](https://www.youtube.com/watch?v=oOd2Hdg3OBE) | 5:53 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| -ljQ4TfaXfU | 2026-11-13 | DECIMA1 | [Can it run on the FM-1?](https://www.youtube.com/watch?v=-ljQ4TfaXfU) | 5:25 | P1 | Firmware/funciones | PRACTICE | — |
| RNES1ALbIMg | 2026-11-13 | DECIMA1 | [⚠️ WARNING ⚠️](https://www.youtube.com/watch?v=RNES1ALbIMg) | 2:24 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| b3e6gjJJF0s | 2026-11-13 | DECIMA1 | [FM-1 FRASIL](https://www.youtube.com/watch?v=b3e6gjJJF0s) | 20:55 | P1 | Firmware/funciones | PRACTICE | — |
| LAiHB8yaCrk | 2026-11-13 | DECIMA1 | [FM-1 Hortator 1.0.1](https://www.youtube.com/watch?v=LAiHB8yaCrk) | 16:48 | P1 | Firmware/funciones | PRACTICE | — |
| VaJ985Wwx08 | 2026-11-06 | DECIMA1 | [FM-1 ZP12](https://www.youtube.com/watch?v=VaJ985Wwx08) | 10:13 | P1 | Firmware/funciones | PRACTICE | — |
| V2HKHDwwx4w | 2026-11-06 | DECIMA1 | [FM-1 ZEN-1](https://www.youtube.com/watch?v=V2HKHDwwx4w) | 11:33 | P1 | Firmware/funciones | PRACTICE | — |
| zarISCXk9dg | 2026-11-04 | DECIMA1 | [FM-1 JUNO-106](https://www.youtube.com/watch?v=zarISCXk9dg) | 13:19 | P1 | Firmware/funciones | PRACTICE | — |
| oeDTr9A6ltY | 2026-11-04 | DECIMA1 | [FM-1 DUB-1](https://www.youtube.com/watch?v=oeDTr9A6ltY) | 13:21 | P1 | Firmware/funciones | PRACTICE | — |
| Mpj5cWEXsSY | 2026-11-04 | DECIMA1 | [FM-1 CS-1](https://www.youtube.com/watch?v=Mpj5cWEXsSY) | 10:41 | P1 | Firmware/funciones | PRACTICE | — |
| K8RjuYbQXYU | 2026-11-04 | DECIMA1 | [FM-1 Clipper](https://www.youtube.com/watch?v=K8RjuYbQXYU) | 13:30 | P1 | Firmware/funciones | PRACTICE | — |
| j2BLvCsBb7Q | 2026-11-04 | DECIMA1 | [FM-1 Choral Flower](https://www.youtube.com/watch?v=j2BLvCsBb7Q) | 17:26 | P1 | Firmware/funciones | PRACTICE | — |
| RmuQ7iU0U60 | 2026-11-04 | DECIMA1 | [FM-1 SD CARD MOD](https://www.youtube.com/watch?v=RmuQ7iU0U60) | 4:36 | P0 | Instalación/hardware | PRACTICE, ZERO W, Emulator/QA | — |
| pAzhMDZrYl8 | 2026-11-04 | DECIMA1 | [FM-1 HYP1](https://www.youtube.com/watch?v=pAzhMDZrYl8) | 8:26 | P1 | Firmware/funciones | PRACTICE | — |
| 2clc-YBg_ug | 2026-11-04 | DECIMA1 | [FM-1 Mutable Dreams](https://www.youtube.com/watch?v=2clc-YBg_ug) | 15:18 | P1 | Firmware/funciones | PRACTICE | — |
| lU78L60cTIc | 2026-11-04 | DECIMA1 | [FM-1 MiniMoog](https://www.youtube.com/watch?v=lU78L60cTIc) | 9:52 | P1 | Firmware/funciones | PRACTICE | — |
| BzO8rfUSpEE | 2026-11-04 | DECIMA1 | [FM-1 GR!MM](https://www.youtube.com/watch?v=BzO8rfUSpEE) | 12:52 | P1 | Firmware/funciones | PRACTICE | — |
| kW535jimDCU | 2026-11-04 | DECIMA1 | [FM-1 Tonitor [Ambient Firmware]](https://www.youtube.com/watch?v=kW535jimDCU) | 12:34 | P1 | Firmware/funciones | PRACTICE | — |
| K2xr-BPCpMU | 2026-11-04 | DECIMA1 | [FM-1 Rainbow Mode](https://www.youtube.com/watch?v=K2xr-BPCpMU) | 8:30 | P1 | Firmware/funciones | PRACTICE | — |
| s1vhvlcHf8w | 2026-11-04 | DECIMA1 | [FM-1 Expander in the works](https://www.youtube.com/watch?v=s1vhvlcHf8w) | 3:42 | P0 | Conectividad | LINK, PRACTICE | — |
| zF9PX4z06Ew | 2026-12-01 | NatLife Sounds | [M-Vave FM-1 \| Serum/Shrub 1.40 Full Review & Tutorial \| Live Sound Design from Scratch](https://www.youtube.com/watch?v=zF9PX4z06Ew) | 27:05 | P1 | Tutorial | PRACTICE | YT-20261204-04 |
| cFB5cxk0j7Y | 2026-11-20 | NatLife Sounds | [M-Vave FM-1 Now is Free! Serum \| Real-Time Sound Design & Tutorial \| Shrub Firmware](https://www.youtube.com/watch?v=cFB5cxk0j7Y) | 26:05 | P1 | Tutorial | PRACTICE | YT-20261204-10 |
| VQSAbTz0Crk | 2026-11-06 | NatLife Sounds | [M-Vave FM-1 \| Sequence From Scratch on V16 for 5 minutes!](https://www.youtube.com/watch?v=VQSAbTz0Crk) | 6:16 | P1 | Tutorial | PRACTICE | — |
| JBM_jfGipd0 | 2026-11-06 | NatLife Sounds | [M-Vave FM-1 \| Official Firmware V16 Sequencer Demo](https://www.youtube.com/watch?v=JBM_jfGipd0) | 1:10 | P2 | Demostración/comparativa | PRACTICE, MUSIC ANALIZER | — |
| m-HIMciObfk | 2026-11-06 | NatLife Sounds | [M-Vave FM-1 \| Firmware oficial V16: ¡no necesitas otros! (título traducido del ruso)](https://www.youtube.com/watch?v=m-HIMciObfk) | 34:19 | P1 | Firmware/funciones | PRACTICE | — |
| g0MQwvhUXPU | 2026-11-04 | NatLife Sounds | [M-Vave FM-1 \| Do yoou really need custom Firmware anymore? \| Official V16 Firmware](https://www.youtube.com/watch?v=g0MQwvhUXPU) | 14:00 | P1 | Firmware/funciones | PRACTICE | — |
| hA4LDD9Mg1M | 2026-11-04 | NatLife Sounds | [M-Vave FM-1 \| New Ambient & Dreams V2 Analog Vibes \| Presets Overview](https://www.youtube.com/watch?v=hA4LDD9Mg1M) | 15:16 | P1 | Presets | PRACTICE | — |
| 0ci9TDnr-OI | 2026-11-04 | NatLife Sounds | [M-Vave FM-1 \| Ambient & Dreams V2 Analog Vibes \| soundbank for FM synthesizers](https://www.youtube.com/watch?v=0ci9TDnr-OI) | 17:52 | P1 | Presets | PRACTICE | — |
| YG_VAYJFlB8 | 2026-11-04 | NatLife Sounds | [M-VAVE FM-1 \| Official V16 Firmware: A Multitimbral Beast! (Stereo FX & New Presets)](https://www.youtube.com/watch?v=YG_VAYJFlB8) | 12:43 | P1 | Presets | PRACTICE | — |
| Y44AG6m4tXI | 2026-11-04 | NatLife Sounds | [M-Vave FM-1 - Groove OS 1.3 Update \| Drum Beats in 5 Minutes](https://www.youtube.com/watch?v=Y44AG6m4tXI) | 5:42 | P1 | Tutorial | PRACTICE | — |
| Au7Ttho1GS8 | 2026-11-04 | NatLife Sounds | [M-Vave FM-1: ¿ahora una mini-DAW? \| Análisis de la nueva Groove OS (título traducido del ruso)](https://www.youtube.com/watch?v=Au7Ttho1GS8) | 13:49 | P1 | Firmware/funciones | PRACTICE | — |
| TCQH-Cp4v-k | 2026-11-04 | NatLife Sounds | [M-Vave FM-1 \| Now is Pocket DAW \| Groove OS review](https://www.youtube.com/watch?v=TCQH-Cp4v-k) | 24:11 | P1 | Firmware/funciones | PRACTICE | — |

### Candidatos adicionales de la búsqueda inicial (sin contar en los 101)

Mantener como pendientes de contraste: los enlaces directos no devueltos por ProClipper y las referencias comunitarias o de catálogo sin ID no acreditan un vídeo ni su fecha. Las referencias ya presentes en la sección histórica no se repiten aquí.

| Referencia | Fuente | Estado |
|---|---|---|
| WiFi Weather — Istanbul | [Fuente](https://www.youtube.com/watch?v=DtR7Z_VGQb0) | ID aportado en búsqueda inicial; pendiente |
| SPAMPY 1.1 — Five-track Synthwave | [Fuente](https://www.matrixsynth.com/2026/12/) | Archivo mensual, ID pendiente |
| JamesOS — Groovebox feat. PLAITS | [Fuente](https://www.youtube.com/results?search_query=FM-1+JamesOS+PLAITS) | Búsqueda, ID pendiente |
| SAADET 1.0 — PPG Wave 2.2, HYDRA y editor | [Fuente](https://www.youtube.com/results?search_query=FM-1+SAADET+HYDRA) | Búsqueda, ID pendiente |
| HORTATOR — Sample Chopping | [Fuente](https://www.reddit.com/r/MVaveFM1/comments/1xnh1kw/mvave_fm1_can_it_boom_bap_sample_chopping_with/) | Referencia comunitaria |
| LOOPA + FM-1 — MIDI Sync & USB Audio | [Fuente](https://www.youtube.com/results?search_query=LOOPA+FM-1+MIDI+Sync+USB+Audio) | Búsqueda, ID pendiente |
| Saturday Morning DAWless Live Jam | [Fuente](https://www.reddit.com/r/MVaveFM1/comments/1y1tyc6/thanks_for_all_the_custom_firmwares_saturday/) | Referencia comunitaria |
| Deep Minimal DnB — FM-1 + Zoom G1on | [Fuente](https://www.reddit.com/r/synthesizers/comments/1xwg19d/deep_minimal_dnb_with_mvave_fm1_and_zoom_g1on/) | Referencia comunitaria |
| Weather — Lahore | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |
| Weather — Lagos | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |
| Weather — Johannesburgo | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |
| Weather — Kinshasa | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |
| Weather — El Cairo | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |
| Weather — Taipéi | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |
| Weather — Pekín | [Catálogo DanZai](https://danzaimusic.com/videos/) | Short referido, ID pendiente |

### Registros ambiguos de DECIMA1 (no incluidos en los 101)

Conservar para revisar relevancia, sin afirmar que sean sobre FM-1.

| Fecha aprox. | Vídeo |
|---|---|
| 2026-12-03 | [ELITE](https://www.youtube.com/watch?v=QfyUkzWRdls) |
| 2026-12-03 | [I DID IT](https://www.youtube.com/watch?v=7arSExoBfYs) |
| 2026-12-01 | [What is Inside?](https://www.youtube.com/watch?v=V3Rz-MTsAPo) |
| 2026-11-20 | [Soon It Won't Matter](https://www.youtube.com/watch?v=UZXT135kcBU) |
| 2026-11-20 | [NIAGRA DRIFT DROVE ME INSANE](https://www.youtube.com/watch?v=vxquhucztME) |
| 2026-11-20 | [⚠️ DO THIS RIGHT NOW ⚠️](https://www.youtube.com/watch?v=fEbGcwFr67w) |
| 2026-11-04 | [FM-2 CONFRIMED](https://www.youtube.com/watch?v=MrRRrOcMkQc) |

### Control de calidad

- PASS: 101 IDs únicos en la tabla canónica; conciliación de 16 alias históricos, 1 referencia agrupada pendiente de contraste y candidatos no contabilizados por separado.
- SKIPPED: validación exacta de fechas, contenido audiovisual, Shorts/directos, deduplicación frente a todos los lotes y pruebas de hardware.
- Pendiente: CI de la PR, fusión y revisión por Knowledge. No se modifican lotes previos, nodos ni automatizaciones.


## 2026-12-04 — ampliación y verificación de hallazgos

Comprobación de metadatos web el 04-12-2026; no se ha visionado contenido audiovisual. Los recuentos anteriores se conservan como instantáneas históricas.

| ID YouTube | Fecha publicada | Canal | Título y enlace | Duración | Prioridad | Tipo | Destino | Evidencia |
|---|---|---|---|---|---|---|---|---|
| lPpjyQBmuis | 2026-11-13 | Tom Buck | [This Super Cheap Synth Is Unreal](https://www.youtube.com/watch?v=lPpjyQBmuis) | 1:42 | P1 | Demostración SLOOP | PRACTICE | Metadatos de YouTube y descripción: grabador de cuatro pistas; [duración y fecha contrastadas](https://vidiq.com/youtube-stats/channel/%40tombuck/videos/). |

### Pendientes de contraste (no contar como vídeos confirmados)

| Referencia | Fuente | Estado | Destino propuesto |
|---|---|---|---|
| FM-1 Granular & Chill — Tonitor (oddsong; fecha referida 2026-11-04) | [ID zroKy-VBQGw](https://www.youtube.com/watch?v=zroKy-VBQGw) | Enlace aportado por informe anterior; no accesible en comprobación web. Título, canal, fecha y contenido pendientes. | PRACTICE, LINK |
| FM Synthesis Deep Dive — Parte 6 | Informe anterior sin enlace directo | ID, fecha y relevancia pendientes | PRACTICE |
| FM1-Dock 1.0 — 30 sintetizadores y 8 efectos | Informe anterior sin enlace directo | ID, fecha y prestaciones pendientes | PRACTICE |
| FM1-Dock 0.8 — 15 sintetizadores | Informe anterior sin enlace directo | ID, fecha y prestaciones pendientes | PRACTICE |

Balance incremental: un ID nuevo contrastado respecto a la tabla histórica declarada de 101 (102 registrados por ID en conjunto, con niveles de evidencia distintos), un ID candidato adicional no confirmado y tres pistas sin ID. No se acredita deduplicación completa frente a todos los lotes CONTRACT v2.

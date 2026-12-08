# Investigación BBL — fase 7/7: pedagogía y cierre del inventario

Fecha local 2026-12-08. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148), revisión anterior a2c0255fd76c86fb9c327b7b79cb8759155fe0c8. [Inventario](BBL-MOD-SWAPPER-VIDEO-FUNCTIONAL-INVENTORY-2026-12-08.md). Alcance EDU-01..05 y evaluación global de evidencias. No implementación, instalación, TX, escritura física, cambio de permisos ni modificación de productos. No se asignan nuevas tareas o destinos. PR permanece borrador.

## Fuentes consultadas

V2 [Guía de principiantes](https://youtu.be/7G52RcD3Bdw): MP4 aportado download.mp4, ffprobe 1232.143673s, H264 640×360, AAC. Se reabrió traducción al castellano de transcripción automática anterior y hojas de contacto de fotogramas 10:00–14:45 y 15:00–19:45. No se retranscribió audio ni identificó versión exacta de cada firmware. No publicar vídeo, transcripción literal o fotogramas de terceros.

SHA siguientes son blobs del contenido leído, no commits. Las referencias a ramas pueden cambiar.

| Fuente | Blob |
|---|---|
| [M-VAVE fm1_open README](https://github.com/m-vave/fm1_open/blob/main/README.md) | 3d2fc07b1a35b67545c8e8b794a24a54f8cef97f |
| [Felucca README](https://github.com/hugelton/Felucca/blob/main/README.md) | 5b15042d9600d15bd54b4c371a565233e5a25d56 |
| [SLOOP README](https://github.com/isod89/sloop-fm1/blob/main/README.md) | b43504f4aade3b13b4c577fc2330fb357d79d4f0 |
| [SLOOP.md](https://github.com/isod89/sloop-fm1/blob/main/SLOOP.md) | cbb159364ad01d3fe9084ffc0f227a1af4f204c0 |
| [SLOOP EDITOR_PROTOCOL](https://github.com/isod89/sloop-fm1/blob/main/web/EDITOR_PROTOCOL.md) | d4da9f2710ec3ad26520582867eef4ab75a2a434 |
| [Mutable Dreams README](https://github.com/kidbee85-beep/mutable-dreams/blob/main/README.md) | 11bf2ac3159ccb1fe03286aba459cb11ba4c10ef |
| [Mutable Dreams Release Notes 2.4](https://github.com/kidbee85-beep/mutable-dreams/blob/main/Release-Notes-2.4.md) | f95a5a5c87751c85331e1a7941bab367215fa29d |
| [Mutable Dreams Release Notes 2.3](https://github.com/kidbee85-beep/mutable-dreams/blob/main/Release-Notes-2.3.md) | f475c3de97970700b40535e769f3bc97f2210ea7 |
| [BBL guide](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/guide/index.html) | 45372d1b0e180fbf447b4db786094222b3a49a9f |
| [BBL ports](https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/blob/gh-pages/ports/index.html) | ebcb259de5f2584003c5c2c17b6264d4d17a30a1 |

Mutable Dreams MANUAL.md devolvió 404. Existen manuales PDF enlazados en README; no fueron auditados en esta fase y no se atribuyen afirmaciones a ellos. Documentación SLOOP declara 2.8.5 beta; Mutable Dreams README declara 2.4. No asumir correspondencia con los firmwares del vídeo o ports externos. Catálogo BBL Mutable Dreams 1.0 marcado untested, MIT; README de 2.4 identifica aplicación combinada GPL-3.0 con componentes MIT/MPL-2.0. No extrapolar licencia de un port a otra versión.

## EDU-01 — guía visual original

V2 00:00–02:54 introducción síntesis FM y hardware, 02:54–10:16 panel original. Presentador describe MASTER (volumen), SELECT inactivo en HOME, PRESET 128 sonidos, ALGORITHM interconexión de operadores, octava, EFFECT y mandos contextuales (tipo/frecuencia/Q/activar en filtro), SELECT recorre efectos y pulsación en contexto permite reordenar; ENVELOPE, LFO, EDIT seis operadores, GLOBAL MIDI/velocity, SAVE, ARP, SEQ/PLAY/REC. Son observaciones y discurso del vídeo, no verificación de versiones nativas. USB audio/MIDI y TRS A descritos por presentador; dirección de audio y compatibilidad no certificadas. No reproducir tutorial literal.

Secuencia pedagógica propuesta: tocar preset, explorar octava, modificar algoritmo y escuchar, filtro y envolvente, editar operadores, arpegiar, registrar patrón. Resultados de aprendizaje son hipótesis didácticas. El README fm1_open describe 8 pistas, 8 slots samples, roles NORMAL/PLAY/OFF y step recording; NO es prueba de controles del stock del vídeo, ni equivalencia con todos los V15/V16. Mantener perfiles separados; desconocido no se sustituye por versión más reciente.

## EDU-02 — actualización segura

V2 10:16–12:07 muestra Firmware Hub y advertencia de no cortar alimentación/desconectar durante escritura. M-VAVE README pide respaldar proyectos, voces y samples, mantener dispositivo alimentado; advierte que formatos no son intercambiables. Felucca README: stable 1.8.4, reconoce UC25HQ80 desde 1.8.2, versiones anteriores pueden impedir inicio de actualización. SLOOP manual: 2.8.5 reconoce nuevo chip; retorno stock desde instalador web retirado en 2.8, recomienda M-UPGRADE. Mutable Dreams 2.4: pruebas limitadas de autor en Puya, UC25HQ80 físico abierto, bootloader separado opcional, formatos de bancos y downgrades específicos. BBL usa terminal y .R1 externos, retorno V15 según guía, no equiparar con firmware nativo. No instrucciones activas de flashing, no TX.

Criterio pedagógico: identificar hardware y flash por evidencia, firmware/revisión y compatibilidad, backup verificable, procedimiento del autor correspondiente, aviso antes de escritura, ruta de retorno documentada; si faltan datos detener práctica de instalación y dejar solo explicación. No garantizar rollback universal ni identificar chip por color, fecha o aspecto.

## EDU-03 — Mutable Dreams ayuda contextual

V2 12:07–15:05 seis pistas, SELECT giro selecciona pista, ALGORITHM sonido, PRESET cambia conjunto con confirmación SELECT, botón SEL/SELECT mute, ENV undo, LFO congela granular, EDIT pista, GLO ajustes, pulsación prolongada muestra ayuda. En hojas de contacto 12:30–14:45 se observa panel y pizarra con SELECT=track, PRESET=patch, ALGO=sound, SEL=mute. Versión desconocida. Las notas 2.4 corroboran seis pistas y ayuda contextual por pulsación prolongada, incluyendo HOME y PLAY/SEL durante Dream; pulsación corta PLAY detiene, SEL conserva Biome. No se han certificado los mapas ENV/LFO/ALGORITHM/PRESET de 2.4 por equivalencia con vídeo; no asumir que coinciden. Notas 2.3 documentan anuncios Reader de páginas, pistas, controles, Freeze, octava y MIDI; usabilidad con usuarios reales sigue abierta. Diferenciar ayuda contextual, tutorial externo y accesibilidad validada.

## EDU-04 — prácticas SLOOP

V2 15:05–20:00 cuatro pistas; SELECT tempo, PRESET sonido, ALGORITHM pista, SEL escala, HOME mezcla, percusión pista4 mediante SEQ, grabación de bajo vía REC al empezar a tocar. Transcripción SELECT/SAVE para vista de sonidos es ambigua; no enseñar combinación como verificada. Vídeo muestra panel, manos y rotulación contextual; no permite identificar revisión.

SLOOP.md 2.8.5 líneas 234–261: tap abre páginas, hold layer cambia teclas/mandos, overlay a 0.35s o al usar control, ALGORITHM selección pista salvo interacción específica (param locks), PRESETS sonido/kit, SELECT tempo en HOME/layer y navegación de páginas en otros contextos. SEL botón distinto de SELECT encoder. Pistas1–3 sintes,4 drums, 16 sonidos en white keys en kit; grid: KNOB1 sonido, white keys pasos, primeros cuatro black keys páginas de 16 pasos. Diferencia frente al vídeo que relata teclas superiores para elegir sonido: no copiar sin identificar revisión/página. REC líneas 286–305 permite START note o count, modo free/tempo según contexto; primera nota no es regla universal. SAVE SECTION A–D desde 2.7, no cuatro proyectos completos independientes; backup editor para varias canciones. Manual indica el host editor y ayuda por tarjeta; no se ejecutó editor real.

Ejercicio didáctico propuesto para perfil 2.8.5 (offline, no implementación): pista4, grid SEQ, elegir kick KNOB1, activar 1/5/9/13, elegir snare y 5/13, pasar pista1, elegir bajo, fijar START note y tempo, tocar patrón, escuchar resultado, documentar guardado de sección. Los pasos musicales son ejemplo propio; no pruebas en hardware ni reproducción del vídeo. Resultado evaluable por estado de grid y selección, no por audio no observado.

## EDU-05 — representación visual contextual

V2 usa filmación cenital, rótulos dibujados alrededor de mandos, acercamientos al display; permite explicar la misma geometría con roles distintos. SLOOP 2.8.5 documenta capas de cuatro diales y dieciséis tiles, colores por pista, indicadores y ayuda contextual; Mutable Dreams 2.4 documenta long-hold help. Propuesta conceptual, NO implementación: registro por firmware + versión + página/capa + control físico + gesto + contexto, con función y fuente, estado de validación y aviso si hay mutación. Distinguir SELECT encoder de SEL botón, giro de pulsación, tap de hold, modo de instrumento de modo de edición. Perfil desconocido devuelve sin confirmar, no acción heredada. Dibujo accesible, texto castellano y rótulo original inglés, evitar transmitir al equipo en modo enseñanza. SCREEN puede proporcionar visualización si está validada su ruta; no abrir QueryGate ni convertir captura en control. PRACTICE es interesado conceptual, no nueva asignación.

## Comprobaciones ejecutadas

23/23 PASS, 0 FAIL. JavaScript sobre textos recuperados y modelo de consulta local; 16 criterios de fuente, 2 de inventario, 5 de modelo. No ejecución firmware, ni prueba de aprendizaje con personas, ni usabilidad medida.

| ID | Resultado |
|---|---|
| source-sloop-version | Status 2.8.5 |
| source-sloop-track | ALGORITHM selecciona pista |
| source-sloop-home-tempo | SELECT tempo en HOME/layer |
| source-sloop-page-select | SELECT cambia página |
| source-sloop-drum-grid | cuatro black keys seleccionan páginas |
| source-sloop-sound-knob | KNOB1 elige sonido |
| source-sloop-rec-start | first note y count-in documentados |
| source-sloop-hold | 0.35s |
| source-sloop-save-version | SECTION antes PROJECT |
| source-mutable-tracks | seis |
| source-mutable-longpress | cualquier function button |
| source-mutable-long-vs-short | long PLAY/SEL sin acción corta |
| source-mutable-qualification | UC25HQ80 físico fuera de claim |
| source-felucca-chip | desde 1.8.2 |
| source-stock-backup | backup projects/voices/samples |
| source-stock-layout | 8 tracks/8 samples |
| inventory-unique | 24 IDs únicos |
| inventory-edu | 5 EDU |
| model-context-home | sloop,2.8.5,HOME,SELECT,turn => tempo |
| model-context-env | sloop,2.8.5,ENV,SELECT,turn => page |
| model-unknown-version | sloop,unknown,HOME,SELECT,turn => null |
| model-distinguish-tap-hold | mutable,2.4,DREAM,PLAY,tap => stop; hold => help |
| model-no-cross-firmware | stock,video-unknown,HOME,SELECT,turn => no action shown |

Método: comprobar frases y versiones en blobs, extraer filas del inventario con regex /^\| ((?:BBL|EDU)-\d\d) \|/gm y contar IDs; para modelo usar arreglo de registros de cinco campos de clave y valor, buscar coincidencia exacta de los cinco campos, null si falta. Otros registros: mutable,video-unknown,HOME,SELECT,turn=>track; sloop,2.8.5,DRUM_GRID,SELECT,turn=>grid/kit. Las pruebas son criterios de documentación y semántica del modelo, no una GUI de producto.

## Inventario final de evidencias

I = investigada y documentada; C = código contrastado; M = modelo offline; A = función aislada ejecutada; V = evidencia visual/discurso; D = documentación de autor; P = pendiente de prueba dinámica integral o física. No son estados de integración del CONTRACT. La tabla resume informes anteriores, no repite sus experimentos en esta fase. Todas I; ninguna validada físicamente por nosotros en esta campaña.

| ID | Función | Evidencia y límite prioritario |
|---|---|---|
| BBL-01 | Ejecución externa | C/M; compilación Teensy y rendimiento RPi P |
| BBL-02 | Biblioteca ROM | C/M; catálogo y copia física P |
| BBL-03 | Cambio rápido | C/M; tiempo y recuperación P |
| BBL-04 | Snapshots | C/M; persistencia integral, PSRAM y fallo real P |
| BBL-05 | Grabación sesiones | C/M de captura mono; máster completo P |
| BBL-06 | Reproducción | C/M de audición mono; sesiones/multitrack P |
| BBL-07 | Sample Lab | C/M; importación física P |
| BBL-08 | Captura externa | C/M; niveles, latencia y hardware P |
| BBL-09 | Multisampling VST | V/C/A empaquetador multizona; autosampler P |
| BBL-10 | Looper | C/M; harness integral, hardware y persistencia P |
| BBL-11 | USB multipista | V/D/M; fuente, descriptor y mapeo real P |
| BBL-12 | Mezcla DAW | V/C/M motor; plugin y captura real P |
| BBL-13 | Transporte CDC | C/M; conexión real P |
| BBL-14 | Pantalla RLE | C/A ensayo C aislado; DMA/refresco real P |
| BBL-15 | Controles y telemetría | C/M; capturas de informes P |
| BBL-16 | Audio PCM sync | C/M; continuidad y latencia física P |
| BBL-17 | MIDI | C/M; TRS emisor, ruta integral P |
| BBL-18 | Portabilidad | C/M; compilación y procedencia ampliada P |
| BBL-19 | Validación ROM | C/M; atomicidad y corte físico P |
| EDU-01 | Guía original | V/D; versión y contraste físico P |
| EDU-02 | Instalación | V/D; rutas específicas y hardware P |
| EDU-03 | Mutable Dreams ayuda | V/D/M; mapas exactos por versión y usabilidad P |
| EDU-04 | SLOOP práctica | V/D/M; ejecución propia y aprendizaje P |
| EDU-05 | Panel contextual | V/D/M; diseño y prueba usuario P |

## Cierre por fases

| Fase | Funciones | Comprobaciones reportadas |
|---|---:|---:|
| [1](BBL-RESEARCH-PHASE-01-ARCHITECTURE-PORTABILITY-2026-12-08.md) | 2 | 20 |
| [2](BBL-RESEARCH-PHASE-02-COMMUNICATIONS-2026-12-08.md) | 5 | 54 |
| [3](BBL-RESEARCH-PHASE-03-ROM-MANAGEMENT-2026-12-08.md) | 3 | 38 |
| [4](BBL-RESEARCH-PHASE-04-PERSISTENCE-2026-12-08.md) | 3 | 30 |
| [5](BBL-RESEARCH-PHASE-05-SAMPLING-2026-12-08.md) | 4 | 53 |
| [6](BBL-RESEARCH-PHASE-06-MULTITRACK-2026-12-08.md) | 2 | 23 |
| 7 | 5 | 23 |
| Total | 24 | 241 |

241 es suma histórica de comprobaciones heterogéneas (texto, modelos, cálculos, ensayos aislados), no porcentaje de cobertura ni pruebas físicas. No se repitieron 218 pruebas anteriores. Investigación documental 24/24; validación física propia 0/24. Pendientes prioritarios: código real multitrack/plugin y autosampler, sesión máster, discrepancias de revisión, compilación y pruebas de hardware autorizadas. Orden posterior de aprovechamiento lo decide propietario; no guiones específicos ni integración todavía.

## Incidencia CI fase 6 y alcance

Para a2c0255: [Shared Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47961685935) PASS; [Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47961685856) FAIL, job 147125402715, paso Run unit and acceptance tests, 121 tests/1 failure, test_at23_product_scope, fm1-practice/knowledge-base/test_cho.py:261, AssertionError: False is not true : fm1-practice/README.md. Blob test ba39ecdd85bb23cc71884df4291f4fd9bc904aa9. Workflow blob 69ed3e67a753100ec814edeea09a15abd1fa0a6b. El log muestra SCOPE_BASE=24311a7627e29e6264c98a9ae5ce2811b66629e7, checkout refs/remotes/pull/148/merge. Test compara git diff --no-renames --name-status base contra working tree, permite solo KB o workflow. API list_pr_changed_filenames devuelve 8 archivos todos bajo knowledge-base (lote + inventario + 6 informes), no README. Discrepancia reproducida por lectura de log y lista PR; causa exacta no confirmada (checkout/merge/base o cambios fuera del diff PR requieren auditoría). No modificar README, tests, workflow ni ampliar alcance para forzar PASS. CI fase7 se verificará por su SHA; no fusionar PR. Restricciones: cero TX/escrituras físicas, no cambios firmware, bootloader, proyectos, STEPPA ni QueryGate. Informe de investigación completo, no certificación física ni autorización de implementación.

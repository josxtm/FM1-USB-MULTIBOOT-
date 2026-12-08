# FM1 FIRMWARE LAB — F1: evaluación preliminar y primeros pasos
Fecha local 2026-12-08. Base F0 873e2cf97f52bb693cc64733553582ebe4fc017d, blob 7e7e7bb20228bff3a17466f03f31f58ebec5015d. [F0](FIRMWARE-LAB-F0-INVENTORY-2026-12-08.md). CI F0 [Knowledge](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48040901471) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48040901617) completed/success. PR #180 borrador. Estado: 37 fichas preliminares, no puntuación definitiva ni pruebas musicales ejecutadas. Sin cambios de producto, hardware, firmware, TX, permisos, lotes, targets o mapa. Mantener todos los candidatos. 
## Método
Reabiertos los 33 README de F0 (mismos blobs) y 6 fuentes adicionales específicas, más fuentes web de cuatro candidatos sin README. Versiones del Hub fijadas en F0 son referencias, no equivalencia con README móvil ni hash de binario. Sin nueva consulta Hub. Fichas: rol, capacidades declaradas/documentales, conexión (desconocido no significa ausente), primeros pasos propuestos, guardado/recuperación y límite. Los ejercicios son propuestas propias, **no ejecutadas**, a realizar en emulador sin hardware cuando exista y en revisión exacta; sin conectar USB/MIDI, escribir flash ni probar restauración. Si falta mapa, consultar manual antes de actuar; no inventar teclas. Para empezar: identificar revisión y chip, volumen moderado, preservar backup, preferir emulador sin MIDI externo. Cada guía completa finalista incluirá mapa contextual, errores y secuencia progresiva. No manual íntegro. 
Referencias adicionales: [SLOOP 2.8.5](https://github.com/isod89/sloop-fm1/blob/main/SLOOP.md) blob cbb159364ad01d3fe9084ffc0f227a1af4f204c0; [Mutable Dreams 2.4](https://github.com/kidbee85-beep/mutable-dreams/blob/main/Release-Notes-2.4.md) f95a5a5c87751c85331e1a7941bab367215fa29d; [JIANT changelog](https://github.com/juanjiant-bit/JIANT/blob/main/CHANGELOG.md) 3a279b4cae4f097bf1764d6797e90540f7a5d9b6; [Clipper Quick Start](https://github.com/isod89/clipper-fm1/blob/main/QUICKSTART.md) dd27824b61fcfde8c6606eb041071dac38c6896e; [LOOM manual](https://github.com/charlesvestal/fm1-loom/blob/main/docs/MANUAL.md) a0dff16035af57dde8cdada21d09506cf24f4478; [ChoralRoot manual](https://github.com/Quixotic7/ChoralRootFM1/blob/main/docs/MANUAL.md) 973b6b7975a18e8af8e50650a94380006795107e. [STEPPA manual](https://danzaimusic.com/firmware/steppa/readme/), [BANG BANG quick start](https://danzaimusic.com/firmware/bangbang/readme/quick-start/), [FM-1+VA manual102](https://baudgirl.com/work/FM-1%2BVA/manual/102), [FM-1 stock ficha](https://www.m-vave.com/product?id=fm-1) y [descargas](https://www.m-vave.com/download): búsqueda web 8/12; extractos, no lectura exhaustiva. Reutilización F0 T03, PoC y BBL EDU por referencia; sin repetir pruebas. PDF enlazados no inspeccionados.
## Fichas
### FWL-01 — STEPPA
Referencia: 1.0.1. [Fuente](https://danzaimusic.com/updates/). Rol: Producción.
- Capacidades: Canciones, generador y JAM; MIDI y stems según documentación STEPPA previa.
- Conectividad: USB MIDI, 10 canales JAM según mapa previo; export WAV no equivale a ese mapa.
- Primeros pasos (propuesta): START: tecla blanca 1 NEW SONG; preparar patrón propio de kick y bajo de 4 compases.
- Guardado: SAVE en contexto según manual; exportación .steppajam documentada.
- Reserva: Manual 1.0, referencia 1.0.1; conciliar versión y gates STEPPA, no duplicar S04–S09.

### FWL-02 — SLOOP
Referencia: 2.8.5. [Fuente](https://github.com/isod89/sloop-fm1). Rol: Groovebox.
- Capacidades: 4 pistas (3 sintes + drums), 12 motores, 153 sonidos, 37 kits, samples y secciones A–D.
- Conectividad: Audio USB 44.1/48 kHz, MIDI TRS in, USB MIDI/clock.
- Primeros pasos (propuesta): SEQ en drums; KNOB1 selecciona sonido; blancas pasos; kick 1/5/9/13 y snare 5/13; luego PLAY.
- Guardado: SAVE SECTION A–D, una canción; backup editor.
- Reserva: 2.8.5 sigue beta según manual, aunque Hub no; no equiparar vídeo antiguo.

### FWL-03 — Felucca
Referencia: 1.8.4. [Fuente](https://github.com/hugelton/Felucca). Rol: Síntesis.
- Capacidades: Sinte abierto, plataforma de derivados; familias bajo, lead, pad y percusión según T03.
- Conectividad: Editor USB documentado; mapa MIDI exacto pendiente.
- Primeros pasos (propuesta): Elegir sonido de bajo en editor/manual, tocar C3 y explorar filtro; controles exactos pendientes wiki.
- Guardado: Backup proyectos/presets en editor.
- Reserva: 1.8.4 estable pero mantenimiento activo cesado; chip nuevo reconocido desde 1.8.2 según autor.

### FWL-04 — X0X
Referencia: 1.3.1. [Fuente](https://github.com/charlesvestal/fm1-x0x). Rol: Acid / percusión.
- Capacidades: 909, 808, dos 303 y break; patrones, song y automatización.
- Conectividad: USB MIDI y audio estéreo documentados.
- Primeros pasos (propuesta): En emulador PLAY; escuchar partes, luego crear línea acid de cuatro notas y variar filtro según manual.
- Guardado: Patrones y canción documentados; procedimiento de SAVE pendiente.
- Reserva: README beta; carga alta degrada sonido según autor; no atribuir 303 física.

### FWL-05 — Mutable Dreams
Referencia: 2.4. [Fuente](https://github.com/kidbee85-beep/mutable-dreams). Rol: Ambient / groovebox.
- Capacidades: 6 pistas, 24 modelos, 664 Tones, 300 entradas y 25 Dreams; granular y ayuda contextual.
- Conectividad: USB/TRS/BLE clock y MIDI documentados; no acreditar canales USB 2.4.
- Primeros pasos (propuesta): HOME mantenido abre ayuda; explorar Dream, PLAY corto detiene, PLAY largo ayuda; variar un Tone sin cambiar notas.
- Guardado: Export .mddb y Biome; SAVE/CLEAR con reloj interno según notas.
- Reserva: Build autor 8FBE5AF8; equivalencia física y mapas vídeo pendientes.

### FWL-06 — JIANT FM
Referencia: V10.8.99. [Fuente](https://github.com/juanjiant-bit/JIANT). Rol: Producción / generativo.
- Capacidades: 6 pistas, 11 motores + entrada externa, 64 pasos, CLAY, generador, canciones.
- Conectividad: USB MIDI/audio, Studio exporta stems y MIDI según README; número físico desconocido.
- Primeros pasos (propuesta): SEQ grid, elegir pista y hacer patrón de 16 pasos; comparar ARP euclídeo y armónico en emulador.
- Guardado: SAVE LOOP A–D; backup editor, 6 canciones en revisión pública.
- Reserva: V10.8.99 Public 8/12 confirmado changelog; no samples de usuario según README; SCENE SCL retirado.

### FWL-07 — FM1 Open
Referencia: V14. [Fuente](https://github.com/m-vave/fm1_open). Rol: Producción oficial.
- Capacidades: 8 pistas, 8 samples, 128 voces DX7, roles NORMAL/PLAY/OFF.
- Conectividad: DIN/USB/BLE MIDI input, USB/BLE output y clock; audio canales no acreditados.
- Primeros pasos (propuesta): SEQ 8/8 TRACK ROLE K1 NORMAL; REC parado, tocar y soltar notas para avanzar; no hacerlo en PLAY.
- Guardado: Workbench exporta proyectos, muestras y voces por separado.
- Reserva: V14 SDK binario; no confundir stock V15/V16; formatos no intercambiables.

### FWL-08 — Skiff
Referencia: 2.7.2. [Fuente](https://github.com/illuminus5/skiff). Rol: Groovebox.
- Capacidades: 6 pistas, 14 motores, 64 pasos, 16 escenas, 4 proyectos; grabación y automatización.
- Conectividad: USB MIDI bidireccional, TRS input, USB audio documentado.
- Primeros pasos (propuesta): HOME mantenido muestra controles; crear patrón de bajo y probar PERFORM con mute.
- Guardado: 4 proyectos, restore last; exportar respaldo según editor.
- Reserva: 2.7.2; límite voces compartidas; T5/T6 restricciones PHYS/GRAIN.

### FWL-09 — Melodee
Referencia: 1.6.1. [Fuente](https://github.com/keremimo/melodee). Rol: Groovebox / MIDI.
- Capacidades: 4 partes synth/MIDI + 4 pistas MIDI externas; 16 patrones, canciones y microtonalidad.
- Conectividad: USB host, BLE MIDI, TRS y USB; estéreo 44.1/48 no confirmado aquí.
- Primeros pasos (propuesta): PATTERNS PRESET audiciona; crear patrón corto y asignar una pista externa solo en simulador.
- Guardado: Pool 32 proyectos documentado; export editor pendiente.
- Reserva: Reconciliar README móvil con release 1.6.1; no conectar controlador físico sin prueba.

### FWL-10 — LOOM-8
Referencia: 0.25. [Fuente](https://github.com/charlesvestal/fm1-loom). Rol: Groovebox.
- Capacidades: 8 pistas, 14 motores, samples, conductor, WEAVE y escenas.
- Conectividad: USB/BLE/TRS MIDI; canales audio pendientes.
- Primeros pasos (propuesta): ALGORITHM T3, EDIT, PRESETS pad; crear progresión y copiar escena mediante HOME/tecla blanca 2.
- Guardado: SAVE según quick start del manual.
- Reserva: Hub beta 0.25; manual dice patrones hasta 256 frente a 64-step base README, aclarar por versión.

### FWL-11 — DUB-1
Referencia: 1.6.1. [Fuente](https://github.com/sbegueria/fm1-dub). Rol: Dub generativo.
- Capacidades: Stabs, pings FM, bajo, kick, hats, ruido, tape echo y arreglo de 8 compases.
- Conectividad: Clock y USB audio específicos pendientes de cotejo; no asumir AMB-1.
- Primeros pasos (propuesta): PRESETS elige pieza; SELECT DJ filter; REC corto Dub Hold; comparar filtro abierto/cerrado.
- Guardado: GLO mantenido guarda; SAVE es Noise, no guardado.
- Reserva: 1.6.1 Hub, README no fija revisión exacta de cada gesto.

### FWL-12 — HYP-1
Referencia: 1.5.83. [Fuente](https://github.com/RustyPawz/fm1-HYP1). Rol: Techno generativo.
- Capacidades: Pad, drone, 303 generativa, grain y drums programables.
- Conectividad: Grabación DAW anunciada; MIDI/USB exactos del HYP-1 pendientes, no confundir otros firmwares README.
- Primeros pasos (propuesta): Escuchar pieza 01 en emulador; variar acid y groove sin instalar; SEL+ENV en página de voz solo tras cotejo.
- Guardado: Guardado documentado por autor; gesto exacto pendiente.
- Reserva: Hub 1.5.83 vs README 1.5.0; revisión exacta pendiente.

### FWL-13 — DARK-1
Referencia: 1.0.7. [Fuente](https://github.com/sparky480v/Dark-1). Rol: Techno oscuro.
- Capacidades: 21 géneros oscuros y 10 piezas por género según README; Auto-DJ/Wander.
- Conectividad: Emulador WASM anunciado; MIDI y audio físico pendientes.
- Primeros pasos (propuesta): Seleccionar preset en panel web; comparar dos géneros; experimentar Wander solo en versión documentada.
- Guardado: Project saving heredado; procedimiento exacto pendiente.
- Reserva: 1.0.7 Hub, README menciona archivo 1.0.1 y 1.0.2; no equivalencia de binario.

### FWL-14 — FMini-1
Referencia: 2.6.0. [Fuente](https://github.com/ruppert/fmini-1). Rol: Bajo / lead.
- Capacidades: Minimoog Model D virtual, 3 osciladores, filtro ladder, arp y secuenciador (Hub + README).
- Conectividad: Editor y emulador web; MIDI/audio exactos pendientes.
- Primeros pasos (propuesta): En emulador comparar C2 y C3; variar mezcla de osciladores y filtro según pantalla OSC/MIX.
- Guardado: Editor de patches; guardado exacto pendiente.
- Reserva: 2.6.0 Hub; no equivalencia acústica con Moog real.

### FWL-15 — fm1-dock
Referencia: 1.1.0. [Fuente](https://github.com/joakimeriksson/fm1-dock). Rol: Host modular.
- Capacidades: Módulos de instrumentos en flash, packs y tracker; AMB-1/DUB-1 adaptados.
- Conectividad: MIDI por módulo/pack; ruta USB audio y add-ons exactos pendientes.
- Primeros pasos (propuesta): Emulador: HOME mantenido, elegir un módulo, tocar; cambiar a otro y comparar.
- Guardado: Preservación de módulos/ajustes según README; export y restauración específicos pendientes.
- Reserva: 1.1.0; no cualquier FWSC ni multiboot universal.

### FWL-16 — FM-1 Chimera Vocal
Referencia: 1.1.1. [Fuente](https://github.com/shan-sherif/fm-1-chimera-vocal). Rol: Voz física.
- Capacidades: Modelo tracto vocal CHIMERA, VOWEL, WORDS, SING, beatbox.
- Conectividad: MIDI/USB exactos pendientes.
- Primeros pasos (propuesta): FX abre VOWEL: tocar nota y cambiar vocal con K1–4 según página; PRESET cambia voz.
- Guardado: Guardado de frases/presets por versión pendiente.
- Reserva: 1.1.1 Hub, derechos y límites de síntesis de voz a comprobar.

### FWL-17 — GRAIN PIANO
Referencia: 1.5. [Fuente](https://github.com/swtdr34mz-afk/GRAIN_PIANO). Rol: Piano granular.
- Capacidades: Piano muestreado + granos, freeze, halo, loop 1–16 barras y macros.
- Conectividad: Clock MIDI in/out documentado; salida USB audio exacta pendiente.
- Primeros pasos (propuesta): PRESET CONCERT GRAND, tocar C–E–G; SEL MIX, variar piano/granos; REC fuera de LOOP crea nube MEMORY.
- Guardado: SAVE conserva ajustes; SEQ LOOP y REC contextual; no confundir memoria temporal.
- Reserva: 1.5 Hub; confirmar revisión de manual y assets/licencia.

### FWL-18 — Faded Signal
Referencia: 3.7. [Fuente](https://github.com/aveycole/faded-signal-fm1). Rol: Groovebox lo-fi.
- Capacidades: 3 motores, 9 pistas, 64 pasos, 8 canciones, p-locks, sidechain y FX.
- Conectividad: USB/TRS MIDI in, notas y clock out, USB audio 44.1/48.
- Primeros pasos (propuesta): HOME sonido; SEQ groove; elegir kit PRESETS, PLAY, probar filtro de directo; patrón propio.
- Guardado: SAVE corto sonido o groove según página, hold SONGS.
- Reserva: 3.7 Hub, README móvil; verificar memoria y CPU con 9 pistas.

### FWL-19 — CHOPPAH
Referencia: 1.6. [Fuente](https://github.com/profikid/fm1-break-choppah). Rol: Breakbeat.
- Capacidades: 16 slices, 16 patrones, generador y FX; no sintetiza.
- Conectividad: MIDI notas slices/drums; USB audio exacto pendiente.
- Primeros pasos (propuesta): Emulador: blancas slices, PLAY; reordenar cuatro slices de un break autorizado, negras FX.
- Guardado: Guardado de patrones y undo según manual; versión 1.6 exacta pendiente.
- Reserva: README 1.9 snapshot frente a Hub 1.6: no trasladar controles nuevos sin cotejo.

### FWL-20 — AMB-1
Referencia: 1.3.3. [Fuente](https://github.com/charlesvestal/fm1-amb). Rol: Ambient generativo.
- Capacidades: Pads, bells, bass y percusión euclídea; tape loops y reverb.
- Conectividad: Rutas MIDI/audio por versión pendientes.
- Primeros pasos (propuesta): PRESETS pieza; PLAY crecer/reposar; REC freeze; EDIT siguiente acorde.
- Guardado: SAVE guarda; mantener SAVE restaura receta (no usar en datos valiosos).
- Reserva: 1.3.3; distinguir cambios de pieza y escala.

### FWL-21 — FRASIL
Referencia: 3.4.1. [Fuente](https://github.com/styvesgoupil/frasil). Rol: Drone / ambient.
- Capacidades: Drones latched, GLINT FM con arp/SEQ 32 pasos, bass/lead y reverb shimmer.
- Conectividad: USB/TRS MIDI notas, pressure, CC y clock; canal audio pendiente.
- Primeros pasos (propuesta): Activar un drone con tecla, añadir GLINT en escala, comparar freeze reverb.
- Guardado: 16 escenas y presets en flash documentados; gesto exacto pendiente.
- Reserva: 3.4.1 Hub; drones conservan altura, no generador armónico autónomo.

### FWL-22 — Niagara Drift
Referencia: 0.4. [Fuente](https://github.com/evanyerburgh/niagara-drift). Rol: Drone manual.
- Capacidades: Dos drones, VA/6 Plaits, escenas y motion loop; sin secuenciador de notas.
- Conectividad: GLO MIDI documentado; direcciones y audio pendientes.
- Primeros pasos (propuesta): Blancas 1–8 escenas; comparar dos, gesto 9–12; no tocar como piano.
- Guardado: Escenas 48 de usuario, motion loop; guardar exacto pendiente.
- Reserva: 0.4 beta; no confundir con DRIFT.

### FWL-23 — DRIFT
Referencia: 1.1.0. [Fuente](https://github.com/FBNFRTG/drift-fm1). Rol: Ambient euclídeo.
- Capacidades: Un track, 8 voces, 2 osciladores, 3 slots sample y efectos.
- Conectividad: USB MIDI host experimental GLO 2/2; device mode audio ordenador.
- Primeros pasos (propuesta): HOME patches, SELECT navegación/BPM, ALGORITHM filtro, PLAY; comparar densidad euclídea.
- Guardado: SAVE patch, REC favorito.
- Reserva: 1.1.0 autor valida software, física pendiente, Hub old; no asumir chip nuevo.

### FWL-24 — CoralFlower
Referencia: 8.0.1. [Fuente](https://github.com/FicusFicusov/CoralFlower). Rol: Armonía.
- Capacidades: 27 escalas, acordes y bajo, patterns y SONG; editor de timbres.
- Conectividad: Clock externo MIDI; rutas audio y mapa canales pendientes.
- Primeros pasos (propuesta): Seleccionar acorde con tecla superior, tocar raíz inferior; REC main con count-in; probar progresión original Am–F–C–G.
- Guardado: Patrón grabado; guardar sonido/tema exacto pendiente.
- Reserva: 8.0.1 Hub; comprobar layouts y cambios de versión.

### FWL-25 — ChoralRoot
Referencia: 0.46. [Fuente](https://github.com/Quixotic7/ChoralRootFM1). Rol: Armonía / loop.
- Capacidades: Voicings, modos, looper y motores; USB/TRS MIDI.
- Conectividad: USB/TRS MIDI, 48 kHz USB audio según manual 0.45/0.46.
- Primeros pasos (propuesta): Mantener acorde y KNOB1 voicing; REC corto, tocar progresión; REC otra vez, PLAY loop.
- Guardado: SAVE sonido; mantener SAVE todo.
- Reserva: 0.46 beta Hub; no confundir OPT/GLO con CoralFlower.

### FWL-26 — FoMni
Referencia: 0.5.1. [Fuente](https://github.com/charlesvestal/fm1-fomni). Rol: Arpa armónica.
- Capacidades: 16 blancas strum, 11 negras acordes, bajo/órgano y 10 ritmos; no patrones.
- Conectividad: MIDI out ajuste GLO; audio exacto pendiente.
- Primeros pasos (propuesta): Negras acorde, deslizar blancas; PLAY ritmo; SELECT tempo, ARP hold.
- Guardado: SAVE acordes/ajustes.
- Reserva: 0.5.1 beta Hub; no comparar ausencia de song como defecto para rol.

### FWL-27 — FM1-TRAX
Referencia: 0.9.6. [Fuente](https://github.com/jartificer/fm1-trax). Rol: Tracker FM retro.
- Capacidades: YM2612 6 FM + SN76489 3 ondas/noise, 128 FM/32 PSG presets, kit 48 samples.
- Conectividad: USB MIDI SysEx y VGM 1.71 export según README.
- Primeros pasos (propuesta): En emulador crear frase FM de 4 notas y percusión; controles de celda exactos pendientes manual.
- Guardado: Guardado canciones power-safe declarado, export VGM.
- Reserva: 0.9.6 desarrollo; antiguo FM1-DRIVE; no hardware propio probado.

### FWL-28 — KAWA
Referencia: 0.9. [Fuente](https://github.com/Guizmoh/Kawa-Tracker-Fm1). Rol: Tracker IDM.
- Capacidades: 6 pistas, 4-bit/FM/slices, ratchets y 64 FX, tablas y chain.
- Conectividad: MIDI clock in/out; USB audio exacto pendiente.
- Primeros pasos (propuesta): REC toca notas; PLAY; HOME mantenido ayuda; ARP tap borra celda en TRACKS.
- Guardado: SAVE PROJECTS, autosave y 3 slots.
- Reserva: Hub 0.9 vs README beta 0.10; no atribuir funciones nuevas al binario antiguo.

### FWL-29 — SIDOU
Referencia: 2.1.1. [Fuente](https://github.com/dsablic/sidou). Rol: Tracker SID.
- Capacidades: Dos SID, GoatTracker 2, STEP/TRACKER, LIVE y LAB.
- Conectividad: MIDI live, conversión bancos vía herramienta; USB audio exacto pendiente.
- Primeros pasos (propuesta): LIVE probar PWM BASS; abrir LAB, variar envolvente K1–4 solo según página; SAVE user.
- Guardado: SAVE LAB 16 user sounds; canciones GoatTracker.
- Reserva: 2.1.1 Hub; verificar formato y versión del export.

### FWL-30 — PT/FM
Referencia: 0.26. [Fuente](https://github.com/hitosu/ptfm). Rol: Tracker samples.
- Capacidades: ProTracker, samples y motores sintetizados; vistas 8 pistas, 16 voces.
- Conectividad: USB MIDI controller mode, emulador web; audio físico pendiente.
- Primeros pasos (propuesta): En emulador, EDITOR crear cuatro celdas con nota/instrumento/volumen/comando; play desde vista según manual.
- Guardado: Editor READ/backup; procedimiento específico pendiente.
- Reserva: 0.26 beta old Hub; demo disk y formato propios.

### FWL-31 — CHIPTRACK
Referencia: 1.0. [Fuente](https://github.com/SerejaChip/CHIPTRACK). Rol: Tracker chiptune.
- Capacidades: 5 pistas, frases, chains, ADSR, tablas y LIVE ARP.
- Conectividad: USB MIDI, navegador recibe MIDI; proyectos navegador y dispositivo separados.
- Primeros pasos (propuesta): Browser: crear frase de cuatro notas; K3 en SONG/CHAIN inserta última selección según README 1.0.
- Guardado: Browser local por origen; guardar dispositivo exacto pendiente.
- Reserva: 1.0; PDF enlazado no auditado; no inferir transferencia de proyectos.

### FWL-32 — BANG BANG
Referencia: 1.2.1. [Fuente](https://danzaimusic.com/updates/). Rol: Generativo / producción.
- Capacidades: Generador de canciones, género, edición/performance y exportación según DanZai.
- Conectividad: USB MIDI y mirror documentados por estudio previo; USB audio y canales por verificar.
- Primeros pasos (propuesta): Quick start: PLAY, elegir género, ajustar 4 knobs y probar transición drop.
- Guardado: Manual de exportación/guardado específico pendiente de cotejo.
- Reserva: 1.2.1; no confundir con STEPPA ni activar mirror.

### FWL-33 — FM-1+VA
Referencia: 102. [Fuente](https://baudgirl.com/work/FM-1%2BVA/manual/102). Rol: Síntesis FM/VA.
- Capacidades: FM y VA, modo 8-Bit según T03, secuenciador y control de presets.
- Conectividad: Clock out/sync según manual 102; canales USB por verificar.
- Primeros pasos (propuesta): Manual 102 Quick Start: elegir patch y tocar; comparar FM/VA en mismo registro.
- Guardado: Device Manager ajusta presets de versiones anteriores; respaldo según manual.
- Reserva: 102; no equiparar stock ni asumir compatibilidad de proyectos.

### FWL-34 — NACHTBAR
Referencia: WIP; sin versión release fijada. [Fuente](https://github.com/FartyPants/fm1-nachtbar). Rol: Jazz / improvisación.
- Capacidades: 21 acompañamientos, piano, cuerdas, sax; progresiones de acompañamiento.
- Conectividad: Emulador con teclado MIDI anunciado; rutas dispositivo no acreditadas.
- Primeros pasos (propuesta): PRESET selecciona tema; improvisar frase original sin reproducir melodías comerciales.
- Guardado: SAVE puede sobrescribir área de otros firmwares; no usar físicamente.
- Reserva: WIP; código completo prometido 1.0; fuentes/derechos de temas por revisar.

### FWL-35 — FM-1 original
Referencia: V16 (descargas); V15 (ficha producto). [Fuente](https://www.m-vave.com/download). Rol: Síntesis de referencia.
- Capacidades: 6 operadores, 32 algoritmos, 128 presets, arp 7 modos y SEQ 16 pasos según ficha oficial.
- Conectividad: USB/TRS/BLE MIDI y audio según ficha/guía; direcciones exactas pendientes.
- Primeros pasos (propuesta): Vídeo 02:54–10:16: PRESET, ALGORITHM, octava y filtro; escuchar misma nota tras cada cambio.
- Guardado: SAVE y REC observados en vídeo; versión exacta no identificada.
- Reserva: V16 descarga, V15 ficha, vídeo desconocido; no igualar Open V14.

### FWL-36 — Clipper
Referencia: 1.3.1. [Fuente](https://github.com/isod89/clipper-fm1). Rol: Diseño sonoro.
- Capacidades: 23 motores, 407 sonidos, HYBRID, mod matrix, 8 voces, 1 instrumento o 2 MULTI; no song.
- Conectividad: USB audio y MIDI documentados, MULTI dos canales.
- Primeros pasos (propuesta): HOME, PRESETS sonido, K1 CUT/K2 RES/K3 M1/K4 M2; tocar pluck; REC patrón.
- Guardado: Autosave, SAVE USER preset.
- Reserva: 1.3.1 README; quick start 1.3 con nota 1.2, verificar cambios; sin drum machine.

### FWL-37 — OberVave
Referencia: 3.8. [Fuente](https://github.com/zvenson/obervave). Rol: Polisinte / groovebox.
- Capacidades: 8 voces VA, 4 pistas, 2 osciladores/voz, mixer, arp, 99 programas (70 factory).
- Conectividad: TRS MIDI in, mirror a petición, clock externo; USB audio formato pendiente.
- Primeros pasos (propuesta): En emulador seleccionar programa, tocar pluck y abrir filtro; comparar bajo con arp.
- Guardado: SAVE menú, K2 SAVE/LOAD, SAVE confirma; backup editor.
- Reserva: 3.8; PoC emulada acotada existente; no declarar 8 voces por pista.

## Reconciliación
JIANT V10.8.99 confirmado Public por changelog 8 dic. SLOOP y X0X beta explícito en manual/README frente a Hub no. KAWA 0.9 vs README 0.10 beta, CHOPPAH 1.6 vs 1.9 snapshot, DARK-1 1.0.7 vs README versiones 1.0.1/1.0.2, HYP 1.5.83 vs 1.5.0, Clipper 1.3.1 vs Quickstart 1.3 con texto 1.2. Sin declarar capacidad de desarrollo para binario anterior. Felucca declara mantenimiento cesado; conservar relevancia técnica, no confundir con estabilidad medida. Niagara Drift no generativo ni secuenciador de notas; Faded Signal y OberVave también grooveboxes, clasificación catálogo preservada en F0. 
## F2 siguiente
Comparar por roles: producción/arrangement, acid y bajo, percusión/slices, diseño sonoro, ambient/generativo, armonía, tracker y host modular. Pruebas originales comunes y alternativas adecuadas al rol, no penalizar falta de canción en sintetizador especializado. Aplicar ponderación F0 solo cuando evidencia suficiente; estabilidad y equipos sin pruebas quedan desconocidos, no imputar cero. No ranking ni shortlist todavía. Reutilizar STEPPA y PoC sin modificar sus gates. 
## QA
- 37 fichas: PASS
- 37 IDs: PASS
- IDs únicos: PASS
- 6 campos por ficha: PASS
- sin campos vacíos: PASS
- todas tienen ejercicio: PASS
- todas tienen guardado o límite: PASS
- todas tienen reserva: PASS
- fuentes inventario: PASS
- F0 hash correcto: PASS
- orden original: PASS
11/11 controles estructurales JS; no son pruebas físicas ni del código de los firmwares. 37/37 fichas con ejercicio propuesto, todas con reservas; 0/37 ejercicios ejecutados en esta fase. Versiones de binario, licencias y compatibilidad real pendientes. F1 documental completada; CI de nuevo SHA pendiente. No fusionar.
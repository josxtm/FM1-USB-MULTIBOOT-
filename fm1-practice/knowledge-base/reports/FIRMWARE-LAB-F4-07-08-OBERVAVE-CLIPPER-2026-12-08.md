# FM1 FIRMWARE LAB — F4.07 OberVave y F4.08 Clipper
Fecha 2026-12-08. [F4.05–06](FIRMWARE-LAB-F4-05-06-X0X-MUTABLE-DREAMS-2026-12-08.md), head 13bfd0f23746939d99a21f935168c11639bdd1ee, blob 42eb87768b0949836f6a5eaa14c9ea9080859fe2. CI anterior [Knowledge](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48050010584) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48050010583) completed/success comprobados. PR #180 borrador. Investigación documental y modelos offline, sin instalación, TX, cambios de producto, hardware, firmware, permisos, targets, automatizaciones, tareas de otros agentes o fusión.
## F4.07 — OberVave (FWL-37), 3.8
### Fuentes y alcance
[README tag v3.8](https://github.com/zvenson/obervave/blob/v3.8/README.md) blob 97b1862a34aa02eec628475d34dab948bb1d346c (igual main); [CHANGELOG main](https://github.com/zvenson/obervave/blob/main/CHANGELOG.md) b25e17246c50e85dd1e9f336799699949e1d4d44; [parámetros v3.8](https://github.com/zvenson/obervave/blob/v3.8/firmware/src/obv_params.h) e38cb3d6e4eae9e9fc6e2cbd4d916fa1a10031ec; [presets v3.8](https://github.com/zvenson/obervave/blob/v3.8/firmware/src/obv_patches.h) 5b1364fe8bfcfb4838af8b08c4420a2d28d9fbb3; [backup v3.8](https://github.com/zvenson/obervave/blob/v3.8/firmware/src/obv_backup.h) c38b98da4e4fa71cb68b06ce33933db82b386391. [PoC MUSIC ANALIZER](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/docs/timbre/FM1-SLOPPYLOOPS-INFORME-P0.md) blob d74c5475d829815260aa7fed5230ca92b9c575e3, reabierto. No descargar PoC/binaries ni reejecutar capturador; no reabrir T06, reserva, ni cambiar confidence:null/BLOCKED_FOR_SELECTION.
### Arquitectura y diseño sonoro
3.8 5 dic, identidad declarada FM-1_9538. GPL3-only Dinghy/Felucca con SLOOP, DSP fixed point según README. Dos cores en FM-1 (no SMK37), segunda CPU reverb y parte voces, fallback una CPU; reverb 5.8ms más tarde, compensada según predelay>=7. Changelog 3.7 espera salida silenciosa300ms antes de flash, correcciones notas retenidas y clock, no prometer continuidad medida. Ocho voces compartidas por cuatro tracks A–D, POLY, DUAL dos voces/nota, UNISON 2–8, MONO legato; no ocho por track. Osc1/2 saw/pulse/both/off, PWM, hard sync, X-MOD, noise, osc2 fine y ±24 semi; filtro LP12/HP12/BP12/notch/LP24/SEM, morph, keytrack, drive, env bipolar; 3.3 changelog aclara ladder de cuatro polos, README tabla antigua dice dos cascadas: no certificar topología DSP sin inspección motor. Dos ADSR filtro y amp, LFO seis formas, 0.05–30 Hz declarado, Vintage y Spread por voz. Send chorus, tape-like ping-pong delay, plate Dattorro, drive; master DJ filter, drive, comp, limiter. Arp UP/DOWN/UPDN/RANDOM/AS PLAYED, gate, hold. Cuatro pistas de hasta256 steps, acordes hasta4 notas/step, chance, nudge, ratchet 1–4, cuatro knobs grabados, división independiente, cuantización opcional. 8 memorias, sonidos y mixer por patrón. No afirmar song mode ni multipistas USB. 99 programas, el README anuncia70 factory; cabecera tag NFACT64 y tabla recuperada contiene64 entradas. Conflicto real documental/fuente; nombres 65–70 en README no validados. Código patch 80 bytes, nombre10, NPARAM por tabla, no convertir a formato universal ni publicar bancos. 
PoC existente fm1-live v0.5.1 c7e47c4fcbdaafb4beffa40493da1b2b07ffa263, Linux x86_64, PCM digital 16bit stereo44.1k nominal; no cadena analógica. PC6→07 FAT BASS,16→17 SUB BASS,20→21 CLAV PLUCK,21→22 WOBBLE BS; encoder6+1 01 DARK ARP→02 POLY BRASS. Las cuatro correspondencias coinciden con tabla del tag consultada. PoC CC74/71 produce cambio LCD y PCM observado (131Hz/reso30→165Hz/reso80), no predicción acústica general. No sumar pruebas históricas como nuevas.
### Mapa contextual y primeros pasos
| Contexto | Controles |
|---|---|
| HOME PERFORM | K1 cutoff, K2 reso, K3 env amt, K4 release |
| ALGORITHM / PRESETS | track A–D / programa |
| SELECT | tempo salvo STEPS cursor por barra, mixer/sequencer patrón |
| EDIT | OSC1/2, VOICE, filtros, según página |
| ENV / LFO | envolventes / modulación |
| SEQ tap | TRACKS, STEPS, TRACK, PATTERNS |
| SEQ hold | 16 teclas step; K1 NOTE K2 DIV K3 SWING K4 LENGTH |
| SEQ hold + step | NOTE/LEVEL/RATCHET/GATE |
| STEPS | K1 cursor, K2 nota, K3 gate, K4 velocity |
| SELECT hold en STEPS | STEP+: cursor, ratchet, chance, step on/off |
| GLO hold | blancas1–4 launch,5–8 mute,9–12 solo; G5 tap tempo |
| HOME tap en capa | lock; botón capa libera |
| ARP | página; segundo ARP latch |
| REC | grabar; hold1.2s borra pista, no usar sobre datos |
| SAVE MEMORY | K1 slot, K2 acción, SAVE confirma |
Propuesta primeros cinco minutos en simulador aislado: elegir FAT BASS, nota C2 y C3 misma velocidad, variar cutoff y reso uno a uno, registrar nombres y valores sin prometer frecuencia exacta. Track B CLAV PLUCK, tocar tres notas y comparar gate; SEQ STEPS escribir motivo breve, PLAY; probar mute en GLO; documentar estado sin escribir hardware. 
Ejercicios originales: O1 bajo FAT/SUB en misma nota/gate; O2 pluck con decay y sustain bajos; O3 pad acorde Am y Vintage/Spread; O4 hard sync y ENV>O2, no copiar preset ajeno; O5 LP12/LP24/SEM comparación con misma excitación; O6 POLY vs DUAL y UNISON con presupuesto8; O7 arp y polimetría 16/12 steps; O8 minimal y melodic F2 en tracks A–D con percusión como rol separado, no afirmar kit completo; O9 dub sends y cola pre-delay; O10 plan de guardado y clock externo. No ejecutados en esta ronda.
### Guardado y conexión
MEMORY 8 slots contienen steps, sounds, mixer, FX, master. Sin autosave; SAVE, LOAD, COPY, PASTE, INIT, SOUND; LOAD puede perder copia no guardada, confirmaciones en slots ocupados. Backup 3.5+ de programas/patrones/settings, lectura y restauración según autor. Código OB backup SysEx propio, pack7, cuatro regiones, checks de límites y longitud; ERASE/WRITE mutan, DONE reinicia. No transmitir, no promover comandos a QueryGate, no afirmar atomicidad. Host rama sin flash devuelve sin backup, no usar simulador como prueba de persistencia física. 
USB MIDI IN/OUT, TRS IN, no acreditar TRS OUT, HOST o BLE. OMNI track elegido, canal base A y tres siguientes B–D; no asumir wrap por encima16 sin código; CC74 cutoff,71 reso,73 attack,72 release,5 glide,1 mod,7 volume,64 sustain,120/123 panic, otros por tabla. CLK OUT USB24PPQN, sin emitir bajo clock externo; SYNC AUTO/INT/USB/TRS. Mirror bajo petición según autor; no activar. USB audio físico formato/mapa no fijado por fuentes consultadas: PCM del emulador no es descriptor UAC. Nuevo flash UC25HQ80 reconocido desde3.3.1 según autor, no verificar hardware. No inferir firmware y binario a partir de identidad sola.
## F4.08 — Clipper (FWL-36), 1.3.1
### Fuentes y alcance
[README v1.3.1](https://github.com/isod89/clipper-fm1/blob/v1.3.1/README.md) blob a693d23d4d8a8fd4a066e1a990792648b864fe57 (igual main); [Quickstart tag](https://github.com/isod89/clipper-fm1/blob/v1.3.1/QUICKSTART.md) dd27824b61fcfde8c6606eb041071dac38c6896e, encabezado1.3 y aviso1.2; [MIDI main](https://github.com/isod89/clipper-fm1/blob/main/docs/midi.md) 41010cf553551697d9f9fc4b746bbb6f9657b5d1, rotulado1.1; [EDITOR_PROTOCOL tag](https://github.com/isod89/clipper-fm1/blob/v1.3.1/web/EDITOR_PROTOCOL.md) 5e747bd447a55b933cc21208fd91ae0ea5f79988. [Editor](https://isod89.github.io/clipper-fm1/webapp/editor/) y mock local documentados, no ejecutados. Fuentes selectivas, no compilar, no firmware package/hash. GPL3 derivado SLOOP/Felucca, 1.3.1 reconoce UC25HQ80 y Puya según autor; suite host declarada PASS, no reejecutada. 1.3 correcciones rounding, phase unison, PHYS tuning, FMX voice reuse, wavetables en backup; 1.2 second core fallback y notas retenidas. No presentar estabilidad o exactitud acústica medida aquí.
### Motores y diseño
23 motores y407 sonidos según README, ocho voces default (12/16 opciones build no equivalentes al paquete), POLY/MONO/LEGATO/UNISON, poly unison2/4, layer/split/multi, un instrumento o dos partes MIDI, no groovebox, no song ni drum machine. README dice no built-in samples y describe cuatro fuentes SAMPLE/GRAIN sintetizadas, no grabaciones; no asumir ausencia total de formas PCM. 
| Motor | Uso propuesto |
|---|---|
| HYBRID | 3 osc, 2 filtros, serie/paralelo/split, supersaw/FM/fold, matrix16 |
| FMX | 6 operadores y routing arbitrario, PM/FM/RING |
| FM6 | 6 operadores,32 algoritmos, DX7 .syx |
| DIGITAL | 4 operadores,8 algoritmos |
| WAVE | tablas 16x16, cuatro slots user WAV |
| WSEQ | secuencias de ondas con pitch y level |
| VECTOR | mezcla XY cuatro fuentes |
| JUNO | DCO/sub/PWM/chorus |
| ANALOG | 2 osc y ocho modelos filtro |
| ACID | línea 303, accent y slide |
| STRINGS | ensemble |
| MACRO | chord, swarm, additive, speech |
| PHASE | distorsión fase CZ |
| VPS | vector phaseshaping |
| TERRAIN | wave terrain |
| PHYS | resonadores, cuerdas, barras, bells |
| TRIO | tres osc tipo chip |
| LOFI | chiptune |
| WHEEL | órgano nueve drawbars |
| VOICE | formantes |
| NOISE | ruido y texturas |
| GRAIN | granos, fuentes sintetizadas |
| SAMPLE | instrumento basado en fuentes sintetizadas |
Matriz general12 slots distinta HYBRID16; MOD SEQ cuatro lanes, macros BRITE/TIMBR/MOTN/SPACE (HYBRID M1–4 por patch), LFO/ENV extra, Vintage/spread. FMX 10 waves, 40 templates, seis operadores, modos PM/FM/RING; no atribuir 32 algoritmos DX7 a FMX. Efectos insert, filter models, chorus, delay mono/ping/tape, room/plate/hall/shimmer, EQ3, comp y lookahead limiter. Tuning A4 400–480Hz, Scala .scl, 19/24/31 EDO; no extrapolar MIDI a equipo con distinta afinación. Arp15 modos incl TURNG, SPICE/DICE. 
### Mapa y primeros pasos
| Contexto | Función |
|---|---|
| HOME | CUT/RES/M1/M2 en HYBRID |
| PRESETS / ALGORITHM | sonido / salto de familia, NO pista |
| EDIT | parámetros de motor, macros, voice, matriz |
| FX | sends, FILTER, INSERT, DLY, REVERB, CHORUS, EQ+COMP |
| SEQ tap NOTES | cursor, pitch, length, force |
| SEQ hold | rejilla, paso mantenido note/velocity/ratchet/nudge |
| OCT+ hold NOTES | hoja SLIDE/NUDGE/FILL/MOVE/COPY/DELETE |
| REC | grabación, hold borra patrón |
| GLO | GLOBAL, MASTER, TUNING, SYSTEM, MIDI, MIDI2 |
| SAVE USER | preset usuario |
| Editor | HYBRID/FM X/Mod Seq/afinación/backup según contexto |
Primera práctica: en mock solo explorar parámetros (no afirmar audio), o simulador autorizado que ejecute síntesis, seleccionar HYBRID PLUCK, mantener nota y variar M1 y M2 por separado, luego ajustar ADSR para comparar ataque y release; guardar copia de trabajo si entorno lo admite. No tocar hardware. Ejercicios: C1 minimal pluck HYBRID con envolvente corta; C2 techno REESE/WOBBLE y comparar 2/4 voice unison; C3 acid ACID vs X0X solo hipótesis, no equivalencia TD3; C4 melodic FM6 bell y HYBRID pad, presupuesto layer; C5 dub TRIO/JUNO stabs y delay ping/tape, colas; C6 FMX routing simple dos operadores y después seis, controlar nivel; C7 WAVE vs VECTOR, mod seq; C8 PHYS vs GRAIN, no cargar samples ajenos; C9 MPE y expression en modelo, verificar canales sin TX; C10 export .clipper.json, .clipper-fmx.json y .clipper-pattern.json, backup de wavetables y comparación A/B. No ejecutados.
### Persistencia, MIDI y protocolo
Autosave trabajo, user preset, proyectos, backup 1.3 incluye WAVE USR1–4; no asumir compatibilidad de HYBRID con SLOOP; banco FMX/FM6 compartido 27 slots según documento. 128 bytes patch HYBRID y FMX, no confundir con patch80 OberVave o .syx DX7. Protocolo heredado FL, documento relata INFO v14 con layouts v0.9 P_COUNT99/P_E0 91 y v1.0 P_COUNT126/P_E0 118/G_COUNT34; versión protocolo sola insuficiente. No afirmar INFO vivo de1.3.1; exigir perfil y tamaños, no enviar ni reutilizar parser genérico. MIDI doc1.1: PC0 primero, CC0 MSB bank*128+PC, CC32 ignorado, CC11 expresión, CC16–19 macros, CC74/71 filtro/reso, 72/73/75 env, 91/93/94 FX, RPN0 pitchbend, LOCAL OFF, SEND CC sin eco de CC recibido; SPP/NRPN/MIDI2 no soportados según doc1.1 (reconfirmar build). MPE canales2–16, no coexistencia con MULTI acreditada. USB/TRS MIDI entrada y USB clock out, no TRS salida física. USB audio documentado por README, protocolo heredado menciona stereo44.1k Felucca, no descriptor Clipper1.3.1 verificado; no multitrack ni profundidad acreditada. EWI breath CC2, 1.2 mono legato fijo. No conectividad MiniLab/host demostrada. 
## Ensayo independiente offline ejecutado
Reutilizado ZIP F2, SHA256 66fdb3ad50b052449ed72b15656dbeaaa94d9e48a6b91551b09d598efe0f1f2d. 44/44 unittest PASS, 0.004s. Script test_models.py SHA256 f1532c26844a45c31529d412719551151b14a3bcf6a2dd2f57d120ba44e322a1; results.txt 10900431fae07ca3df4b984068208a9b946b65e85223e624ff2261eb3d07d311. 30 checks por fixture (5x6),14 generales: integridad y notas, límites de voz, aritmética de índices MIDI y layouts; no ejecución de fuente DSP. Manifest y hash SMF revalidados, no regeneración. Peak por intervalos note-on/off, off primero; sin release, allocator, efectos, arpegiador ni CPU. 
| Fixture | Pico total incl drums | Pico melódico | Pico melódico DUAL ideal | Pico máximo rol melódico |
|---|---:|---:|---:|---:|
| minimal |4|3|6|3|
| techno |5|4|8|3|
| acid |2|1|2|1|
| melodic |5|4|8|3|
| tech_house |5|4|8|3|
| dub |6|5|10|4|
OberVave POLY: todos por debajo8 en modelo total, pero rol drums incluye varios timbres no realizables automáticamente en una pista. No importar ni declarar representabilidad íntegra. DUAL melódico dub excede8, todos con DUAL incluyendo drums techno/melodic/tech_house/dub exceden8. Clipper 8 voces: un rol aislado pico<=4, layer2 duplica a<=8, unison4 reduce a2 notas ideales; no declarar todos los roles reproducibles simultáneamente. Acordes y colas pueden robar voces. Banco3 PC22 índice406 es aritmética si lista de407, no identificar nombre ni confirmar frontera de usuario. Checks layout26/27? verificación exacta 99−8=91,126−8=118 y diferencia27; 12 vs16 matriz distintos. Sin tests de MIDI real, emisión, audio o binario.
## Aprovechamiento futuro y cierre
PRACTICE: diseño sonoro contextual, primeros cinco minutos, módulos didácticos de síntesis y presupuesto de voces; MUSIC ANALYZER: conservar adaptador OberVave, usar PoC como evidencia previa, Clipper candidato a banco propio solo previa validación, no tocar T06; ANALIZER: perfiles MIDI/backup con límites y revisión, sin QueryGate ni TX; SCREEN consumidor, LINK/CONNECTION LAB rutas por comprobar. No nuevas asignaciones. F4 8/10 expedientes preparados documentalmente; 214 históricos +44=258 comprobaciones heterogéneas; ninguna ejecución nueva de motor o audio, no verificación binaria ni hardware. CI propio pendiente. PR #180 borrador, sin fusión. Siguiente CoralFlower y DUB-1.
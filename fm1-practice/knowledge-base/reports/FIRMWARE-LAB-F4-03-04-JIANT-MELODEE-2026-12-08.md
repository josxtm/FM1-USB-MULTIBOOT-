# FM1 FIRMWARE LAB — F4.03 JIANT FM y F4.04 Melodee
Fecha local 2026-12-08. [F4.01–02](FIRMWARE-LAB-F4-01-02-STEPPA-SLOOP-2026-12-08.md), head 7e79cb604ad4c4a5d883726b9449a104d0642e20, blob c7951fa89feff2b00ed469558ad3e910261363ae. CI previo [Knowledge](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48045924203) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48045924062) completed/success comprobados. [PR #180](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/180) borrador. Investigación documental y modelo offline, no implementación, instalación, TX, firmware, bootloader, hardware, cambios de producto, permisos, targets, mapa o fusión.
## F4.03 — JIANT FM (FWL-06), V10.8.99
### Fuentes y alcance
- [README](https://github.com/juanjiant-bit/JIANT/blob/main/README.md) blob c46b8079e07ebe1c6ab9eb4d543a52be438c94a1; [CHANGELOG](https://github.com/juanjiant-bit/JIANT/blob/main/CHANGELOG.md) 3a279b4cae4f097bf1764d6797e90540f7a5d9b6, V10.8.99 Public 8/12/2026, 10.8.96 clásica.
- [Manual ES fuente](https://github.com/juanjiant-bit/JIANT/blob/main/docs/guide/manual.es.html) 6cb7566955e367e09ad86ee63720ca169ed6cc34, cabecera V10.8.99; revisión selectiva panel, primer tema, CLAY, ARP, ARRANGE, SAVE, MIDI/USB/stems. [Manual web](https://juanjiant-bit.github.io/JIANT/docs/guide/manual.es.html), [Emulador](https://juanjiant-bit.github.io/JIANT/emu/), [Studio](https://juanjiant-bit.github.io/JIANT/studio/), [Studio mock](https://juanjiant-bit.github.io/JIANT/studio/?mock=1), enlaces documentados; no ejecutados, no Web MIDI, no permiso.
- [EDITOR_PROTOCOL](https://github.com/juanjiant-bit/JIANT/blob/main/web/EDITOR_PROTOCOL.md) 0f08af10510079ecec8afcce18c9d5820f0aa0e0. Autor distingue ensayos hardware de comandos tempranos y host tests simulados; no reejecutados. Blob no prueba binario exacto.
### Arquitectura y síntesis
GPL-3.0-only según README, derivado Felucca 1.1.5.1 y song de SLOOP. Seis pistas independientes por motor, TRACKS 4 inicial; T1 DRUM-X, T2 ANALOG, T3 PHASE, T4 FM6, T5 VOICE, T6 ANIMAL en nuevo estado según manual. Presupuesto de voces compartido dependiente de LOAD, cores y engine (manual cita ocho, ECO seis y otra página doce dual-core; no fijar máximo universal). FM6 límite por pista documentado, no deducir suma. 64 pasos por pista, dos step components por paso, motion, chance, p-locks, microtiming; cuatro secuencias A–D por pista y secciones de canción distintas. No samples de usuario en JIANT FM según README; no trasladar a JIANT BYTE/EAR o variantes. 
| Motor | Arquitectura / uso |
|---|---|
| DRUM-X | Percusión y grid |
| ANALOG | Dos osc, SYNC/RING/SAW3/PLS3, intervalo y filtro por voz; bajos y pads |
| PHASE | Distorsión de fase, feedback y plucks |
| FM6 | Dexed, seis operadores, ratio/fixed, envolventes y 32 algoritmos, .syx |
| VOICE | Formantes y palabras ES/EN/JA; vocales propias |
| ANIMAL | Osciladores, fuentes/excitadores y resonadores, modelado de llamadas |
| MATH | Bytebeat/floatbeat, fórmula, MOTN, GRIT, BEND/LOOP |
| WHEEL | Órgano |
| WEST | Wavefolder y low-pass gate |
| STRING | Karplus-Strong, BODY, BOW |
| ADD | Espectro aditivo y morph |
| EXT | Audio externo (o SWARM), no sintetizador convencional |
FM6 patch OWN se guarda en proyecto; banco B1–B32 no incluido en backup completo según README: conservar .syx por separado. Filtros LP/HP/BP/COMB/COMB-/MS20/LP24 según motor; no afirmar respuesta física calibrada. LIFE y matriz de modulación, macros hasta16 rutas, FX OTT, drive, slicer, delay/reverb/chorus, DJ filter. CLAY por pista: drone y cuatro moduladores, destino/forma/cantidad, ritmo/Euclid/decay. V10.8.99 ARP MODE/HITS/STEPS/OCT; MOD RATE/GATE/DEST/AMT; OCT+ ROT/SRC/E2/SWING; doble ARP LATCH. Once modos nuevos, SCL SCENE retirado (no enseñar ese botón como vigente; escenas de ARRANGE distintas). No cuantificar estabilidad/sonido.
### Mapa contextual y primeros pasos
| Contexto | Controles |
|---|---|
| HOME normal | ALGORITHM pista, PRESETS sonido, K1–4 parámetros del motor |
| SELECT normal | Navega páginas de la sección |
| GLO + SELECT | BPM |
| HOME + SELECT | GENERATOR |
| EDIT + SELECT | Variación de sonido, OCT+ acepta / OCT− cancela |
| SEQ | PRESETS cursor (pasos17–64), ALGORITHM pista, K1 selección de secuencia en STEP |
| SEQ mantenido | SEQ EDIT acciones; no usar mapa SEQ TOOLS antiguo |
| ARP | MODE/HITS/STEPS/OCT; MOD y OCT+ cambian funciones |
| SAVE mantenido | F3–B3 play A–D, C4–F4 guardar A–D, G5 ARRANGE, D5 PART/SONG |
| ARRANGE | K1 fila, K2 sección, K3 compases, K4 escena; OCT+ agrega fila |
El manual usa nombres HOME/EDIT/SEQ/FX/GLO/ENV/LFO/SCL/ARP/SAVE, respetar rótulos y no heredar SLOOP. Primeros cinco minutos, propuesta propia de práctica: en emulador sin hardware, elegir ANALOG/PLUCK, tocar C3/E3/G3 por separado; cambiar un parámetro de HOME; HOME+SELECT seleccionar género y generar solo en sesión descartable; PLAY y reducir DRUMS o ARP con GENERATOR2; comparar misma idea con variante, no sobreescribir proyecto. GLO+G4 UNDO documentado. Construir A y B con cuatro compases cada una, ARRANGE, verificar transición. Pasos de SAVE únicamente como guía de simulador, no ejecución real; generador altera la música y no garantiza seed reproducible.
### Ejercicios progresivos propuestos, no ejecutados
J1 minimal: patrón propio 64 pasos, bajo y pluck, dos notas cortas por compás como control A/B. J2 techno: DRUM-X, variar ritmo y movimiento LIFE sin cambiar tempo. J3 acid: ANALOG, filtro y glide, comparación de gesto, no presumir equivalencia TD-3. J4 melodic: motivo Am–F–C–G, ARP HITS 5 STEPS 16 y rotación; contrastar número de ataques, ritmo y voicing; no afirmar que algoritmo coincida con modelo genérico. J5 dub: ADD/STRING/ANALOG, CLAY con un destino y cantidad baja, pasar a cuatro moduladores, comparar estabilidad de base y movimiento; separar modulación de nota. J6 canción: A8/B8/A8/C4, cambios de mutes y macros, ensayar JAM/TAKE/ARRANGE, verificar que modo PART no equivale SONG. J7 audio: plan de ocho canales USB vs export offline con fixture propio; no ejecutar. J8 backup: comprobar que banco FM6 se conserva aparte; no restaurar original. J9 EXT: análisis conceptual de señal externa y feedback, no conectar hardware. J10 primeros pasos vídeo BBL se conserva como referencia pedagógica, no mapa de JIANT.
### Persistencia y compatibilidad
Seis canciones, antes ocho; 7/8 no abren, proyectos pre1.0.3 rechazados; backup previo puede mantener ocho, no asumir restauración completa en revisión nueva. Autosave condicionado (RESTORE LAST OFF por defecto, transporte parado, diez segundos inactivo, sin notas/gestos, máximo una vez/minuto; no guarda al apagar). Proyecto/parte, presets y bank son distintos. Chip UC25HQ80 soportado según autor, no verificado físicamente. No actualización: documentación advierte incompatibilidad de instalación directa sobre otros custom y pérdida samples Felucca; no aplicar método de otro firmware ni iniciar recuperación. Manual/README en evolución, archivo FWSC no recuperado. 
### MIDI, USB y stems
TRS IN solo; USB device MIDI in/out, BLE MIDI según manual, KEYS/CLOCK/ALL/OFF, clock 24PPQN, canales T1–T6 1–6, ROUTE y canal16 programas secciones/proyectos; estos últimos mutan estado, no enviar. CC5/7/10/71/74/72/73/75/91/93/94 y CC16–23 según motor; no asumir mapa universal Felucca. USB HOST experimental solo entrada (teclados o interfaz de audio UAC1 16bit44.1/48 según autor), no salida a sintetizador USB; no alimenta bus. HOST excluye conexión al PC y vuelve a device al reiniciar. EXT audio USB duplex puede formar lazo si DAW monitoriza retorno; conservar como riesgo, no configurar. 
USB STEMS según manual líneas6393–6426: PCM16 44100, canales1–6 pistas mono prePAN, 7/8 retorno FX estéreo, pre master; no cinco pares STEPPA, ni 18 BBL. Manual documenta bug histórico paquete720 vs736 bytes a46frames; no medir jitter. Emulador export desde backup T1..T6/MIX estéreo16bit44100, omite pistas silenciosas; render aislado con FX propios, no equivalente a captura simultánea ni suma exacta de mezcla. Studio puede grabar emulador stems8 y MIDI según README; no ejecución. STEMS+IN experimental documentado como 10 canales (dos extra voz procesada/raw); excluir de modelo inicial y no equiparar con STEPPA. 
EDITOR_PROTOCOL: familia FL, revisiones y capacidades INFO, P_E0 variable, formatos FUN*, nudge 64ths -32..31 no incluido en STEP_GET/SET tradicional, motion locks, 6 pistas y motores; no aplicar decoder SLOOP sin perfil. No TX ni cambios QueryGate. SCREEN mirror de firmware pendiente según README; no acreditar disponibilidad actual por UI de Studio. MUSIC ANALYZER futuro candidato para referencia independiente de stems/MIDI; no reabrir T06, reserva o corpus STEPPA. 
## F4.04 — Melodee (FWL-09), 1.6.1
### Fuentes
[README v1.6.1](https://github.com/keremimo/melodee/blob/v1.6.1/README.md) 9b2689048b618a2131511924844067a2ca5bcf0c, mismo blob que main; [release 1.6.1](https://github.com/keremimo/melodee/blob/main/docs/RELEASE_1.6.1.md) e8fddb85a9349439af3a149aceeb78466e77f620; [1.6.0](https://github.com/keremimo/melodee/blob/main/docs/RELEASE_1.6.0.md) 8bdb2a5ff837176226a9065da543e3f46f573f64; [1.5.0](https://github.com/keremimo/melodee/blob/main/docs/RELEASE_1.5.0.md) 447d23db274b25120cb1f9549fb0f74eb5b9bcee. webapp/manual/index.html en repositorio 404; [manual estable web](https://keremimo.github.io/melodee/webapp/manual/) recuperado por búsqueda web, no manual nightly como fuente de stable. [Editor](https://keremimo.github.io/melodee/webapp/editor/) referencia no ejecutada. GPL-3.0-only, derivado Felucca 1.0; release build attestation declarada, sin verificar binario/firmas en este turno. No ensayar boot protection, TransitFM1 ni recovery. 
### Arquitectura y diseño sonoro
Cuatro partes synth o MIDI + cuatro MIDI-only, 64 pasos, 16 patrones en T1–T4 y ocho T5–T8, cuatro notas por step, 64 secciones y 32 slots compartidos con presets, 1024 notas grabadas en pool y unos1450 set steps según release1.6.0; no son 8 pistas audio ni recursos ilimitados. Motores PROPHET (dos osc, Poly-Mod, filtros SSI/Curtis, 8 voces por track dual-core declarado, cinco si CPU1 ausente), FM6 (32 algoritmos, MARK I/MODERN/OPL, hasta16 voces), CZ-1 (phase distortion y envolventes ocho puntos), SID (6581/8580), DRUM (808/909/SID/CR78/FM); MIDI Track no ocupa voces. Presupuesto compartido GLO WEIGHTS y GUARD, varias pistas de alta polifonía no stress-tested en hardware según README. FPU no demuestra equivalencia de Prophet/CZ/Dexed; no sample-exact FM6, calibración pendiente. SAMPLE/GRAIN/SLICE retirados. 384 slots user compartidos, no todos libres. AUTO armoniza por contexto; AUTO2 mantiene melodía superior y añade armonía, grabación de notas resultantes. 70 escalas, microtonalidad: MIDI externo requiere afinación/mapeo correspondiente. Efectos 27 punch master, tres slots shared CHAIN/SPLIT, una reverb, NOTE ECHO/TAIL separados; no suponer que efectos antiguos migren (load OFF). 
### Mapa de controles y primeros pasos
| Contexto | Función |
|---|---|
| HOME / Stage | ALGORITHM pista, PRESETS sonidos; K1–4 según motor |
| SELECT | páginas; HOME asignable BPM por defecto, otros roles configurables |
| GLO+SELECT | función asignable, BPM por defecto |
| SEQ mantenido / PATTERNS no armado | blancas patrones, primeras ocho negras pistas; patrón vacío puede armar REC |
| SEQ > TEMPO | BPM, SWG, QNT |
| Stage hold OCT+ | Add track, MIDI channels T5–T8 |
| MIDI Track | CH en Stage K1, TRS THRU K2; sin audio propio |
| SONG | K1 sección, K2 pista, K3 pattern/REST, K4 duración del bloque |
| FX en SONG | cuatro punches temporizados por sección |
| REC | arma; siguiente loop o primera nota si parado; hold REC Capture contextual |
| EDIT mantenido | Undo (según contexto) |
| SAVE mantenido | guarda proyecto parado, muta datos |
Propuesta primeros cinco minutos en proyecto de ensayo aislado: elegir Prophet bass y FM6 pad, definir tempo/escala, escribir patrón corto; SEQ PATTERNS, crear variante y pasar a SONG. Si no está disponible un entorno autorizado no simular resultado. Para pista MIDI extra, diseñar CH5 para bajo externo en mesa; no tocar teclado físico ni enviar notas. QNT OFF permite timing de interpretación, quantize al cerrar toma según configuración. No trasladar mapa JIANT/SLOOP. 
### Ejercicios progresivos, no ejecutados
M1 techno: kick y bajo de cuatro compases, comparar copia y doble/mitad de patrón; M2 minimal: QNT OFF vs grid, cuatro ataques desplazados del Tech House fixture, registrar error sin presumir resolución; M3 melodic: AUTO/AUTO2, misma nota superior, comparar notas registradas; M4 acid: Prophet/CZ/FM6 A/B con cutoff, glide, accent documentados por contexto; no equivalencia 303. M5 MIDI: T5–T8 independientes, plan canales 5/6/7/8, evitar solapamiento con canales de instrumento y clock loop. M6 SONG: A/B/rest/bloques largos, preset independiente por patrón/bloque (prioridad bloque>patrón>track), cuatro punches; M7 FX: comparar CHAIN/SPLIT en copy y ruta master; M8 clock: INT vs follower, SPP+Continue con grid de 1/16, no esperar arreglo remoto; M9 USB audio: elegir stereo vs4 TRACKS, distinguir efectos compartidos; M10 backup y editor: verificar 32 proyectos, 16 patrones y 8 pistas solo en dispositivo/simulador que los soporte, no reemplazar arreglo con editor limitado.
### Persistencia y limitaciones
1.6.1 datos 1.6.0; anteriores no leen 1.6.0, proyectos/presets incompatibles conservados según autor, no certificar recuperación. Autosave proyecto asignado, parado 5s, puede escribir flash; no ejecutar. 32 proyectos en pool, guardado commit-last declarado, STORAGE FULL/PROJECT FULL/PATTERN STORAGE FULL, no medir corte de energía. Editor web aún vista cuatro tracks, ocho patrones, slots1–4 y reemplazar arreglo borra punches/presets asignados; backup incluye todos según README. No asumir editor equivalente a firmware. 
### Conectividad (diferencia decisiva respecto a JIANT)
USB device in/out y TRS IN únicamente, BLE-MIDI una conexión in/out, no audio BLE ni SysEx editor inalámbrico. HOST input/output con dispositivo MIDI1.0 compatible, cable0, alimentación externa (FM-1 no da bus power), hubs soportados incluidos dos-chip según 1.6.0, no universal. HOST ocupa USB-C, no PC MIDI/audio/update simultáneo, vuelve off al iniciar. T5–T8 MIDI-only no audio y CH1–16 por pista; el modo MIDI Track sigue input seleccionado, THRU TRS opcional; ROUT de instrumento por grupos de canales/SEL, DRUM redirige solo rango pertinente; MIDI learn hasta16 CC volátiles, perfil MINILAB y GENERAL documentados, no prueba MiniLab3 propia. 
1.6.1 CLK INT manda clock USB device/host y BLE, incluso parado; Start/Stop, GLO+PLAY Stop/Start, salir INT Stop. CLK USB/TRS/BLE sigue sin emitir clock; SPP+Continue posiciona patrones, no recorre SONG propio; SPP sin anticipación, SysEx puede retrasar pulsos. Autor indica pruebas automáticas de clock/SPP y ningún seguidor real probado. No medir latencia ni drift ni habilitar clock.
USB audio duplex PCM16/24bit 44100; STEREO mix L/R antes MASTER (incluye shared/punch/limiter); 4 TRACKS cuatro stems mono post nivel/FX de pista, antes efectos compartidos/master, no mix+stems simultáneos en este perfil. Playback de ordenador y click fuera de grabación; USB VOLUME independiente. No trasladar 48k SLOOP ni diez canales STEPPA. 
## 3. Comparación de rutas y aprovechamiento
| | JIANT | Melodee |
|---|---|---|
| Rol prioritario | Composición evolutiva / generación | Secuenciador interno y externo |
| USB Host | MIDI entrada, audio entrada experimental | MIDI entrada y salida |
| Alimentación bus | No | No |
| HOST + grabación PC por mismo USB | No | No |
| USB stems documentados | 6 mono + FX L/R, 16b 44.1k | 4 mono, 16/24b 44.1k |
| TRS | IN | IN |
| Bluetooth | MIDI | Una conexión MIDI |
| Mapeo MiniLab | learn según versión | perfil MINILAB + learn volátil |
| Ensayos físicos propios | 0 | 0 |
CONNECTION LAB: representar roles USB mutuamente excluyentes, TRS input y alimentación, no cablear ni afirmar compatibilidad TD-3/MiniLab. LINK futuro perfil solo tras evidencia y autorización; no cambiar router o QueryGate. ANALIZER perfil stems y protocolo separado por versión; SCREEN consumidor, no activar mirror. PRACTICE primeros pasos y contexto; MUSIC ANALYZER usar únicamente corpus propio con evidencia y preservación de reserva/T06; no duplicar SloppyLoops/STEPPA ni BBL. No nuevos destinos.
## 4. Ensayo offline ejecutado
Reutilizado ZIP F2, SHA256 66fdb3ad50b052449ed72b15656dbeaaa94d9e48a6b91551b09d598efe0f1f2d. Python unittest 46/46 PASS, 0.005s, 30 (6 fixtures x5) +16 rutas/aritmética. Script local test_planning.py SHA256 1599e45ab89d24be34ab9d760d8a479cf1a3cb4b52374372b3e60f55890a4c96, results.txt b863e7db8fbbbe24bac2c1de4adb65020e5d9ac2f9ae49c4252b29c7a4d531c0. No binarios/archivos privados subidos. 
Cada fixture minimal84, techno76, acid72, melodic100, tech_house88, dub92: hash .mid coincide manifest, posiciones/finales 64 steps/7680 ticks, notas totales <=1024 (conservador, no asignación real), máximo cuatro notas synth por role/step para Melodee, nudge JIANT en rango -32..31. 30 checks. El cálculo de nudge solo verifica rango, no exactitud/duración, efecto, GM map, voces o importación. Los cuatro golpes +8 ticks Tech House no caben exactamente en resolución 64ths; +4 unidades=7.5 ticks (error ideal .5), no medir jitter. 
16 checks: ZIP integridad, JIANT HOST in y no out, Melodee HOST out, exclusión PC audio en HOST, PC audio en device, TRS no out, mapas STEMS8 y 4TRACKS4 exactos, rechazo mapa cruzado, perfil desconocido y STEMS+IN experimental, SPP65 mod64=1/mod12=5, SPP16384 fuera de rango, clock racional ideal a97/120/128/142 BPM durante 5min. SPP modelado solo para 1/16, no valida firmware, mensajes, reloj o transporte. Modelo independiente, no prueba de hardware ni tests upstream. 
## 5. Cierre parcial F4
F4.03–04 preparados documentalmente: 4/10 expedientes. 127 históricos +46=173 comprobaciones heterogéneas; ninguna prueba de motor, audio o compatibilidad física propia en esta ronda. No binario verificado, emulador/Studio/editor no ejecutados; fuentes/README selectivos no equivalen a auditoría completa de código. Siguiente X0X y Mutable Dreams. CI propio pendiente, PR #180 borrador, sin fusión.
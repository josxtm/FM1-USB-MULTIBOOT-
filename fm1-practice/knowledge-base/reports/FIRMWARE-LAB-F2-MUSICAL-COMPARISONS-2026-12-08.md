# FM1 FIRMWARE LAB — F2: comparativas por familias musicales
Fecha local 2026-12-08. [F0](FIRMWARE-LAB-F0-INVENTORY-2026-12-08.md), [F1](FIRMWARE-LAB-F1-CAPABILITIES-FIRST-STEPS-2026-12-08.md), head 2139fb840dd9997bfc7c3b407f51087c7c030b15, blob F1 24a67929544aac198b451c0ac5ddcdd3f535ebc2. CI F1 [Knowledge](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48041987165) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48041987440) completed/success comprobados. PR #180 borrador. Dictamen F2: comparación documental de 37/37, corpus original MIDI generado y validado offline. No ranking acústico, selección final, ejecución de firmware, integración, TX ni conexión física. No modificar productos, protocolos, corpus de reserva, mapa o permisos; no duplicar STEPPA.
## 1. Método y familias
Comparar capacidades de F1 y genealogía F0: una familia primaria por candidato para evitar duplicidades, roles secundarios permitidos. Las ventajas son funciones declaradas/documentales, no superioridad demostrada. No asumir binario exacto cuando README y Hub discrepan. Ponderaciones F0 conservadas: potencial25 estabilidad20 producción15 equipos15 aprendizaje10 MIDI/audio10 documentación5. No imputar puntuaciones ni ceros a desconocidos. Sin prueba de estabilidad y equipos no publicar total/ranking; F3 elegirá 10–15 candidatos por complementariedad y evidencia, no por una media ficticia. 
| Familia | Candidatos | Fixtures sugeridos | Comparación específica |
|---|---|---|---|
| Producción y arreglos | STEPPA, SLOOP, JIANT FM, FM1 Open, Skiff, Melodee, LOOM-8, Faded Signal, BANG BANG | techno, minimal, melodic, tech_house | Construir cuatro compases y dos variaciones; editar un paso, organizar secciones, guardar/recuperar en simulador y exportar si está acreditado. |
| Acid y bajos | X0X, FMini-1, OberVave | acid, minimal | Frase monofónica, cambios de envolvente/filtro, accent/slide nativos solo donde documentados; comparar con TD-3 como referencia conceptual, no medir hardware. |
| Diseño de timbres | Felucca, FM-1 Chimera Vocal, GRAIN PIANO, FM-1+VA, FM-1 original, Clipper | minimal, melodic, dub | Una nota C3 y acorde Am; comparar ataque, cola, variación y control; para voz usar vocales propias, para piano granular probar mezcla y freeze. |
| Percusión y slices | CHOPPAH | techno, tech_house | Reordenar cuatro slices de un break propio/autorizado; evaluar control manual, grid y FX. Comparar contra drums de 02/04/18 sin exigir síntesis. |
| Ambient y generación | Mutable Dreams, DUB-1, HYP-1, DARK-1, AMB-1, FRASIL, Niagara Drift, DRIFT | dub, acid, melodic | Textura de 30s y transición de cuatro compases; para generadores comparar control de densidad y estructura, para drones continuidad y expresión. No exigir secuencia de notas a Niagara Drift. |
| Armonía y acompañamiento | CoralFlower, ChoralRoot, FoMni, NACHTBAR | melodic, dub | Progresión Am–F–C–G, voicings y transición; en arpa tocar rasgueo, en NACHTBAR improvisación original sin reproducir temas ajenos. |
| Trackers | FM1-TRAX, KAWA, SIDOU, PT/FM, CHIPTRACK | minimal, techno, tech_house | Cuatro celdas, patrón, cadena y edición de efecto; comparar formato de exportación, timbre y pasos de trabajo, sin penalizar estética retro. |
| Host modular | fm1-dock | minimal, dub | Cambiar dos módulos compatibles en emulador y recuperar ajustes si se acredita; no probar carga de FWSC arbitrario ni flash. Comparar cobertura de módulos, no sumar todos sus motores como simultáneos. |
## 2. Matriz transversal 37/37
Cada fila identifica el valor documentado y el contraste que interesa. Las parejas son hipótesis, no equivalencia de protocolo ni exclusión.
| ID | Firmware | Diferenciador | Comparación | Criterio / reserva |
|---|---|---|---|---|
| FWL-01 | STEPPA | Canción, generación y JAM | STEPPA frente a BANG BANG | Control manual y fidelidad de exportación; respetar gates y corpus STEPPA. |
| FWL-02 | SLOOP | Samples, drums, locks y A–D | SLOOP frente a SKIFF y Faded Signal | Cuatro pistas y una canción residente; medir rapidez y recuperación. |
| FWL-03 | Felucca | Base tecnológica y familias de síntesis | Felucca frente a Clipper y FM-1+VA | Mantenimiento cesado; distinguir referencia técnica de instrumento musical. |
| FWL-04 | X0X | Dos 303, 808, 909 y break | X0X frente a FMini-1 y HYP-1 | Acid programable y percusión en conjunto; beta/carga, no sustituir TD-3 por presunción. |
| FWL-05 | Mutable Dreams | 24 modelos, Dreams y seis pistas | Mutable Dreams frente a JIANT y FRASIL | Control de textura frente a generación; export .mddb y revisión 2.4. |
| FWL-06 | JIANT FM | CLAY, morph, generador y stems | JIANT frente a STEPPA y SKIFF | Comparar control de secciones y exportación; mapa USB físico pendiente. |
| FWL-07 | FM1 Open | Ocho pistas, samples, SDK oficial | FM1 Open frente a SLOOP y LOOM | Control de roles NORMAL/PLAY/OFF; binario SDK y formato propio. |
| FWL-08 | Skiff | Escenas, locks, 14 motores | SKIFF frente a SLOOP y JIANT | Polifonía compartida y restricciones T5/T6, medir directo. |
| FWL-09 | Melodee | Cuatro partes internas + cuatro MIDI externas | Melodee frente a SKIFF/LOOM | Papel de secuenciador externo, no certificar compatibilidad MiniLab/TD-3. |
| FWL-10 | LOOM-8 | WEAVE, conductor y escenas | LOOM frente a Melodee y CoralFlower | Variación armónica y patrón, beta y longitud por versión. |
| FWL-11 | DUB-1 | Stabs, tape echo y frases generativas | DUB-1 frente a AMB-1 y HYP-1 | Dub específico: selección de piezas, hold y delay. |
| FWL-12 | HYP-1 | 303 generativa, grain y drums | HYP-1 frente a X0X y DARK-1 | Control de techno hipnótico; versión discrepante. |
| FWL-13 | DARK-1 | Auto-DJ, Wander y géneros oscuros | DARK-1 frente a HYP-1 y BANG BANG | Variación frente a edición nota por nota; discrepancia de revisión. |
| FWL-14 | FMini-1 | Minimoog virtual, arp/seq | FMini-1 frente a OberVave y X0X | Bajo y lead monofónico; no certificar emulación acústica. |
| FWL-15 | fm1-dock | Selección de módulos en flash | fm1-dock frente a Clipper y AMB/DUB nativos | Módulos adaptados, guardado y cambio; no multiboot arbitrario. |
| FWL-16 | FM-1 Chimera Vocal | Modelo físico vocal | Chimera frente a Clipper VOICE/VOX | Articulación vocal, no asumir que ambos motores equivalen. |
| FWL-17 | GRAIN PIANO | Piano granular con loop y freeze | GRAIN PIANO frente a Mutable Dreams y FRASIL | Ataque de piano y nube; no exigir groovebox. |
| FWL-18 | Faded Signal | Nueve pistas, sidechain y p-locks | Faded Signal frente a SLOOP y LOOM | Groove lo-fi y samples, medir recursos; no confundir número de pistas con voces. |
| FWL-19 | CHOPPAH | Break slices y efectos momentáneos | CHOPPAH frente a X0X y SLOOP | Control de slice/loop y sample autorizado; snapshot 1.9 vs 1.6. |
| FWL-20 | AMB-1 | Ambient autogenerado y tape loops | AMB-1 frente a DUB-1 y HYP-1 | Base compartida, ritmo y texturas distintas. |
| FWL-21 | FRASIL | Drones de altura fija, GLINT y shimmer | FRASIL frente a GRAIN PIANO y Niagara | Expresión sostenida y capas; sincronía MIDI documentada. |
| FWL-22 | Niagara Drift | Dos drones, escenas y motion loop | Niagara Drift frente a FRASIL | Instrumento manual, sin secuenciador de notas; no generativo según autor. |
| FWL-23 | DRIFT | Secuenciador euclídeo y ocho voces | DRIFT frente a AMB-1 y JIANT | Patrón sencillo y pads, chip nuevo no acreditado. |
| FWL-24 | CoralFlower | 27 escalas, acordes y SONG | CoralFlower frente a ChoralRoot | Composición por raíces y patrones; comparar voicings y facilidad. |
| FWL-25 | ChoralRoot | Voicings y looper | ChoralRoot frente a CoralFlower | Interpretación y captura rápida; beta. |
| FWL-26 | FoMni | Strum, auto bass y ritmos | FoMni frente a ChoralRoot | Interpretación inmediata, no exigir patrones. |
| FWL-27 | FM1-TRAX | YM2612/PSG y VGM | FM1-TRAX frente a SIDOU y CHIPTRACK | Export retro y edición FM; hardware propio pendiente. |
| FWL-28 | KAWA | IDM, slices y tablas | KAWA frente a PT/FM y CHIPTRACK | Glitch, edición y ayuda española; 0.9/0.10. |
| FWL-29 | SIDOU | Dos SID y GoatTracker | SIDOU frente a FM1-TRAX | Flujo C64 y timbres; formatos diferentes. |
| FWL-30 | PT/FM | Samples y sintes tipo ProTracker | PT/FM frente a KAWA | Edición por celdas y loops, beta/chip old. |
| FWL-31 | CHIPTRACK | Cinco pistas, frases y cadenas | CHIPTRACK frente a KAWA | Edición compacta y arp; navegador/dispositivo separados. |
| FWL-32 | BANG BANG | Generación de canciones por estilos | BANG BANG frente a STEPPA y DARK-1 | Comparar rapidez y editabilidad, no reutilizar mapa JAM. |
| FWL-33 | FM-1+VA | FM y VA, secuenciador | FM-1+VA frente a Felucca y stock | Ampliación de síntesis, manual 102; rutas exactas pendientes. |
| FWL-34 | NACHTBAR | Acompañamiento jazz e improvisación | NACHTBAR frente a FoMni | Rol especializado, WIP, riesgo de guardado y derechos; conservar como referencia. |
| FWL-35 | FM-1 original | FM seis operadores, 32 algoritmos | Stock frente a FM-1+VA y Clipper | Referencia pedagógica vídeo; V15/V16/versiones sin mezclar. |
| FWL-36 | Clipper | 23 motores y diseño híbrido | Clipper frente a Felucca y OberVave | Sinte 1/2 partes, no song; comparar profundidad y no pistas. |
| FWL-37 | OberVave | Polisinte VA de cuatro pistas | OberVave frente a FMini-1 y SKIFF | Ocho voces totales, PoC emulado previo; no repetir capturador. |
## 3. Complementariedad
A. Producción estructurada (STEPPA/SLOOP/SKIFF/JIANT/FM1 Open/LOOM/Faded/Melodee/BANG BANG) frente a instrumento externo. Melodee documenta cuatro pistas MIDI externas: estudiar papel de controlador, no dar por hecho compatibilidad TD-3 o MiniLab3. B. Acid: X0X conjunto de partes, HYP generativo, FMini y OberVave diseño de bajo; Clipper/stock como referencia. TD-3 física es complemento posible, no hay medición ni conexión. C. Armonía CoralFlower/ChoralRoot comparten genealogía, comparar edición y looper; FoMni rasgueo, NACHTBAR improvisación. D. Texturas: Mutable Dreams/FRASIL/GRAIN PIANO/Niagara tienen objetivos distintos; AMB/DUB/HYP/DARK comparten linaje, evaluar control musical y no repetir ingeniería base. E. Tracker: formatos VGM, GoatTracker, ProTracker, IDM o cadenas compactas no equivalentes. F. fm1-dock es referencia modular, no sustituto universal; proyectos ZERO W/MULTIBOOT aplazados. Las configuraciones de dos FM-1 son hipótesis de roles (groovebox + sintetizador o ambient), no conexiones validadas. LINK/ANALIZER/CONNECTION LAB documentan compatibilidad cuando exista; no abrir tareas.
## 4. Corpus original F2 para comparativas futuras
Seis archivos Standard MIDI File tipo 1, 5 tracks (conductor, drums, bass, harmony, lead), PPQ480, cuatro compases 4/4 (7680 ticks), percusión canal 10 GM notas 36 kick/39 clap/42 hat; bass canal1, armonía2, lead3; volumen/velocidades originales. No son proyectos FWSC, capturas, SysEx, sonidos de firmware ni prueba de importación nativa; adaptar mapa de percusión y entrada por versión en simulador offline. No enviar MIDI al dispositivo. Slide, cutoff, p-locks, sidechain, feedback, FX no codificados; ejercicios nativos separados. Acid no contiene acordes ni lead; las pistas vacías son intencionadas. Melodic bajo raíz por compás. 
| Archivo .mid | BPM | Notas | Objetivo | SHA256 |
|---|---:|---:|---|---|
| minimal | 126 | 84 | bajo sincopado, pluck, dinámica y microtiming | 66e1c4aa479d5d93a5c6c16bc9a6dda07830b67c1bfea3ee43c57a7e1d835c99 |
| techno | 136 | 76 | kick, bajo y evolución de filtro/fill | e2d7a9edca03a44dc5671e9a4cdab6573a960862f9513cd42310c0acd45cca65 |
| acid | 142 | 72 | frase monofónica, acentos y slide nativo separado | d210253d2a77a17f8a6faf86a94a52770b22990ee404b58803c0de57906ae0ff |
| melodic | 124 | 100 | Am–F–C–G, arpegio y voicing | a4aa2853f8abd00128b2a691d5894961cd1c6ebb1e4ac326b7161de7c6f218f7 |
| tech_house | 128 | 88 | síncopa, dinámica, sample y swing | 9ea96d59916a3e4523542774a5388372a439c8bca0b0d8ac526211979713cf2c |
| dub | 120 | 92 | Fm7 stabs y cola de delay | 9824e1600a63a450d56ebe20d17c2a04ea243aa22983a5f07fa1ef9c9d971977 |
Generados en Python estándar y releídos con parser independiente de la serialización (mismo script): 8 comprobaciones por archivo, 48/48 PASS: igualdad exacta eventos note-on/off, final de cada track a 7680, tempo, canales, balance y no solapamiento de misma nota, recuento percusión, recuento bajo, hash determinista. ZIP validado testzip, 8814 bytes, entregado localmente al propietario; no archivos binarios subidos a GitHub. Incluye seis .mid, manifest.json (notas role/channel/note/tick/duration/velocity y SHA), results.json, README y generador. No claims de validación MIDI general, audio o compatibilidad importación. El generador no usa dispositivos/transportes. Total notas 512 (84+76+72+100+88+92); 48 tests de fixtures, no pruebas de motor.
## 5. Protocolo futuro de comparación
- Fijar build, hash, entorno, rol y manual; estado de datos antes de ensayo; emulador primero, sin USB/MIDI externo. Si no permite import MIDI, reproducir manualmente los pasos/nota del manifest o usar alternativa por rol, registrar desviaciones, no inventar resultado.
- Comparar creación (tiempo activo, acciones y errores), edición de nota/step, dinámica, variación, facilidad de ayuda y guardado/recuperación del proyecto en entorno de ensayo. Grabar WAV solo cuando autorizada y fuente conocida; registrar sample rate/canales, niveles y discontinuidades. No igualar loudness destruyendo originales. Escucha normalizada por ganancia en copia, orden ciego si posible, medir calidad percibida separada de fidelidad de notas. No puntuar sonoridad por número de motores. 
- Generalista: cuatro compases + dos variaciones y estructura de ocho compases; especializado: misma nota/frase o alternativa de familia. Generador: conservar seed/código si existe, 3 ejecuciones separadas, no penalizar por divergencia intencional; drone: 30s y transición, no forzar secuenciación; tracker: cuatro celdas y cadena. Ensayo de persistencia solo en copia/simulador; no usar SAVE en hardware desconocido.
- Registrar evidencia por criterio: documentado, emulado ejecutado, físico ejecutado, no acreditado, no aplica. Estado PASS/FAIL/SKIPPED solo para ensayos definidos; sin inventar estabilidad. Propuesta de puntuación futura 0–5 con rúbricas por rol, no aplicada ahora. Separar prestaciones de valoración musical, registrar limitaciones de beta y licencias.
- F5 validará los seleccionados; F3 puede seleccionar por función y coste de estudio sin afirmar ganador de sonido. Reutilizar PoC SloppyLoops/fm1-emu y tareas STEPPA existentes, sin tocar T06 ni reserva de evaluación. No ejecutar DAW o capturador en este acto.
## 6. QA y cierre
- 37 fichas fuente: PASS
- 37 filas matriz: PASS
- IDs únicos matriz: PASS
- 37 asignaciones primarias: PASS
- sin duplicidad de familia: PASS
- cobertura completa: PASS
- ocho familias: PASS
- comparador y criterio por fila: PASS
- hash F1 fijado: PASS
9/9 controles estructurales JS +48/48 comprobaciones de seis archivos sintéticos =57 controles F2. Históricos F0 14 + F1 11 =25; total FWL 82 controles heterogéneos, no cobertura de producto. 0/37 firmwares ejecutados en F2, 0 validaciones físicas, no descarte. 37/37 comparación documental. F2 documental completada; nuevo CI pendiente. F3 siguiente: preselección razonada de 10–15, conservar 5–10 finalistas para profundidad. No fusión, publicación de productos ni tareas de agentes.
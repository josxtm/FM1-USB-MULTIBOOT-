# FM1 FIRMWARE LAB — F5.02 y F6: aprovechamiento transversal

Fecha 2026-12-08. Base F5.01 `e66ba1b02f275a3a5e226a16d6028ae04a04a382`, blob `cf2e563850adee0a97f3fca342bfaae5daab33cd`. [PR #180](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/180) borrador. CI anterior [Knowledge](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48061179955) y [Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48061180034) PASS. F5 sigue abierta; F6 es un diseño documental, no una integración ni una nueva orden a otros agentes.

## 1. Recuperación F5.02

Índice privado localizado y leído; el ZIP PoC SloppyLoops figura en el inventario. La búsqueda autorizada de Dropbox no encontró fm1-live, FWSC ni dicho ZIP. La copia pública del ZIP PoC se recuperó en el conector en base64, se decodificó y se comprobó su SHA-256 `b526e75b1bdeaf422047f16f1aa2f6182abbb3340ccbef8b5e82f48980ffcf33`, 903423 bytes, 20 entradas del directorio central, blob `10d5d1184a7a577399773ff131da6a2bc35ed58c`. El cálculo SHA-256 se contrastó con el vector conocido abc. No hay FWSC, WAV ni ejecutable en esa copia. No se descomprimieron ni ejecutaron las entradas ni se transfirió el ZIP al runtime. El runtime no localiza fm1-live y no resuelve github.com. No hay nueva ejecución musical. No cambiar el corpus de reserva ni repetir el capturador P0.

Directiva de almacén central v1.4 leída, blob `de2be5919441c200daa59a5b1d68a62459dd3794`. Evidencia F5.01: copia Dropbox confirmada por recibo y relectura de metadatos, 16667 bytes; copia alternativa privada vinculada al índice, tamaño y SHA-256 del recibo coincidentes con origen. Carpeta canónica específica y lectura binaria de réplica aún no acreditadas; no afirmar doble respaldo canónico ni publicar referencias privadas. F2 ZIP anterior no localizado en ambas réplicas consultadas. Conservarlo sin reconstruir y conciliar en el procedimiento central existente. F5.02 reduce bloqueo documental, no el de ejecución.

## 2. Diez aportaciones prioritarias

| Firmware y referencia | Aportación | Destino conceptual | Reserva |
|---|---|---|---|
| STEPPA 1.0.1 | Canción, AABB, JAM, exportación | PRACTICE / MUSIC ANALYZER | Reutilizar S09 P1–P10 y gates S04/S07, no duplicar |
| SLOOP 2.8.5 | Ayuda contextual, samples, p-lock y nudge | PRACTICE / ANALIZER | Secciones A–D, una canción; beta; banco FM6 externo |
| JIANT V10.8.99 | CLAY, LIFE, arp euclídeo, 8 canales | PRACTICE / MUSIC ANALYZER | No equiparar stems renderizados y USB simultáneo |
| Melodee 1.6.1 | MIDI-only T5–T8, AUTO2, Host | LINK / CONNECTION LAB / PRACTICE | Host y device mutuamente excluyentes; editor limitado |
| X0X 1.3.1 | 303A/B, drums, locks y TB-3PO | PRACTICE / TD-3 PRACTICE | Acid fixture por roles; loops externos al .x0b |
| Mutable Dreams 2.4 | Tones, Biomes, Dream, Grain LFO | PRACTICE / MUSIC ANALYZER | Build 8FBE5AF8; perfil Rack separado; conflicto de gesto |
| OberVave 3.8 | ADSR, filtros, presupuesto de 8 voces | PRACTICE / MUSIC ANALYZER | Catálogo 64/70 discrepante; P0 cuatro programas |
| Clipper 1.3.1 | HYBRID/FM X, matriz, capas | PRACTICE / ANALIZER | 1/2 partes, no groovebox; layouts por versión |
| CoralFlower 8.0.1 | Roots, acordes y arpegio | PRACTICE / MUSIC THEORY CORE | Mapeo teclado C parcial verificado, no voicing completo |
| DUB-1 1.6.1 | Voicing abierto, generador y echo | PRACTICE / MUSIC ANALYZER | Notas entrada cambian escala; USB audio no acreditado |

## 3. Seis guiones de aprovechamiento

### A1 — PRACTICE: aprendizaje contextual
Reutilizar BBL adoption01 y STEPPA S09. Un registro por firmware/build/página/control/gesto/contexto, con fuente, incertidumbre, efecto esperado, evidencia y advertencia de mutación. Mantener las 37 fichas iniciales, ampliar solo los diez expedientes, reusar ejercicios F2 y referencias al vídeo original; no copiar mapas entre forks. Niveles: primeros cinco minutos, patrón/sonido propio, variaciones, guardar/recuperar y producción. Los simuladores didácticos no emulan el DSP ni emiten MIDI. Primero recuperar maestro privado vigente y hash, revisar S09, diseñar delta sin reescribir GUI. Aceptación futura: controles ambiguos muestran no acreditado, tests offline y navegación, no regresión de lecciones ni cambios sin maestro verificado.

### A2 — MUSIC THEORY CORE: armonía y representación
El núcleo v1.0.0 ya integra 89 acordes y 67 escalas (PR #179); reusar recognize/transpose/voicing, sin catálogo nuevo. Extensión de adaptadores por firmware: separar root, pitch classes, alturas MIDI ordenadas, inversiones, registros, parte y transformación. Fm7 cerrado [53,56,60,63] frente a abierto DUB [53,60,63,68]: misma clase armónica, distinta altura. No identificar acorde único sin contexto. CoralFlower Roots recibe raíz, no acorde SMF entero; DUB notas cambian escala. Aceptación: conservar IDs del core, probar enarmónicos, equivalencia de pitch class y diferencias de registro; teoría no demuestra audio ni firmware completo.

### A3 — MUSIC ANALYZER: referencias de audio y perfiles
Reutilizar P0 SloppyLoops/fm1-emu y BBL adoption06; no desarrollar capturador paralelo. Perfil explícito por firmware, build, modo, ruta (DAC/USB/render), tasa/profundidad/canales y orden de pistas. STEPPA JAM 10 (5 pares); JIANT STEMS8 (T1–T6 mono + FX L/R, 16bit 44100); Mutable Dreams normal8 (mix L/R + T1–T6 mono, 44100, bits no acreditados), Rack separado; Melodee 4TRACKS4 mono (16/24bit 44100) o stereo excluyente; SLOOP/X0X stereo; CoralFlower stereo16 44.1/48; OberVave/Clipper descriptor pendiente; DUB UAC no acreditado. JIANT STEMS+IN experimental no admite perfil STEPPA. No elegir perfil solo por canal count, no inferir mezcla por suma. Capturas nuevas solo con paquete exacto y derechos, adaptar fixtures F2 por rol, conservar WAV original y SHA, testigos y latencia por ruta. No reabrir T06, reserva, ni cambiar confidence:null/BLOCKED_FOR_SELECTION. Aceptación: rechazar mapa cruzado, distinguir render de captura, no perder metadata, validar con señales reales autorizadas.

### A4 — CONNECTION LAB / LINK: conectividad y reloj
Perfil de capacidades por modo: USB device, USB Host, TRS IN, BLE MIDI, alimentación, MIDI dirección y clock. Melodee Host MIDI in/out; JIANT y CoralFlower Host input según evidencia y revisión, no salida musical acreditada. Host ocupa USB-C, no PC audio simultáneo; alimentación externa. SLOOP no Host ni BLE; no asumir que dos devices USB se entienden ni TRS OUT. DUB entrada notas=escala, no sinte convencional. Un maestro de clock, evitar lazos, Start/Stop/Continue/SPP por versión, rutas sin confirmar se marcan candidatas. FLOW 8 sigue opción prevista, no posesión acreditada. Reconciliar maestro CONNECTION LAB sin asumir su contenido por nombre; no conectar ni mandar datos. Aceptación: validar grafo de compatibilidad offline y avisos para Host/device incompatible, loop y alimentación; prueba física/driver separada y autorizada.

### A5 — ANALIZER / SCREEN: perfiles de protocolo
Reusar BBL adoption02 y dueño de compatibilidad ANALIZER. No mezclar BBL CDC con MIDI, ni FL de SLOOP/JIANT/Clipper por header. Identidad, versión, INFO y límites de layout explícitos, dirección, longitud, tamaños, parseo offline y errores; separar OB backup de OberVave y formatos nativos. No enviar consultas, abrir puertos, cambiar QueryGate ni registrar destinos nuevos. SCREEN consume solo evidencia revisada, no activar mirror; JIANT mirror pendiente. Aceptación: muestras sintéticas y capturas autorizadas, rechazo de perfil desconocido/truncado, preservación de dirección y cobertura, regresión sin ruta TX; Kotlin/Android CI posterior solo con alcance autorizado.

### A6 — Persistencia, samples y base de conocimiento
Reutilizar BBL adoption03/04; conservar proyecto y recursos por separado, versiones y hashes. SLOOP backup incluye banco y samples documentados, JIANT banco FM6 externo; X0X .x0b no incluye loops, Mutable Dreams .mddb más estado live, Clipper backups con wavetables, OberVave OB, DUB .dub1 formatos 37–43 y restore no atómico. No convertir, sobrescribir ni restaurar en hardware. Registro de procedencia, licencia, schema, dependencias, integridad, compatibilidad por versión, fallback. No duplicar laboratorio ni catálogo. Base de conocimiento publica únicamente delta sanitizado por CONTRACT v2; ningún nuevo target ni lote operativo en esta fase. Aceptación: fuentes versionadas, hashes y validación de formatos, rechazo de incompatibles y recuperación en copia aislada; doble respaldo v1.4 por archivo, no por promesa.

## 4. Secuencia recomendada y puertas

A1/A2 son trabajo documental/didáctico de menor dependencia; A3 necesita emulador exacto o evidencia autorizada; A4/A5 requieren propietarios de compatibilidad y aceptación separada; A6 transversal, conserva originales. No iniciar implementación ni órdenes de agentes por este informe. BBL/STEPPA conservan sus planes, no fusionar PR #148/#142/#180 ni tocar sus gates. No reactivar ZERO W/MULTIBOOT/MANAGER. Selección de diez sigue provisional; cinco reservas intactas. F5.03 requiere fm1-live y paquetes exactos (o entorno equivalente autorizado), ejecución real por roles, y después validación física. Si falta acceso, BLOCKED, no inventar resultado. F7 puede auditar documentación y bloqueos, no cerrar F5 ni afirmar certificación global.

## 5. Referencias y alcance

[F3](FIRMWARE-LAB-F3-SHORTLIST-2026-12-08.md), [F4.01–02](FIRMWARE-LAB-F4-01-02-STEPPA-SLOOP-2026-12-08.md), [F4.03–04](FIRMWARE-LAB-F4-03-04-JIANT-MELODEE-2026-12-08.md), [F4.05–06](FIRMWARE-LAB-F4-05-06-X0X-MUTABLE-DREAMS-2026-12-08.md), [F4.07–08](FIRMWARE-LAB-F4-07-08-OBERVAVE-CLIPPER-2026-12-08.md), [F4.09–10](FIRMWARE-LAB-F4-09-10-CORALFLOWER-DUB1-2026-12-08.md), [F5.01](FIRMWARE-LAB-F5-01-VALIDATION-AND-BLOCKERS-2026-12-08.md). BBL adoption 01/02/03/04/06 fijados en commit `53f18dfaeda04b56f6f14c1fe5224006784142cb`; MUSIC THEORY CORE README blob `88c68f452eaa5b92d7dbc000b6e37e7b3d886039`. F6 diseño documental preparado; 479 controles anteriores permanecen históricos y heterogéneos, no se suman pruebas de firmware nuevas. No se han modificado productos ni ejecutado firmware, audio, hardware o TX. No dar por integrada la documentación ni validar almacenamiento de este nuevo informe sin evidencia de copia.

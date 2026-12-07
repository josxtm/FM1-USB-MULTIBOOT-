# STEPPA-S01-JOS-DOT — Compatibilidad gráfica y recepción pasiva

**Fecha:** 2026-12-07 UTC. **Responsable:** DotJos / ANALIZER. **Estado:** PASS documental y JVM para el alcance S01; BLOCKED para acreditar transporte y versión reales STEPPA/BANG BANG y para declarar que toda imagen recibida tras una pérdida es vigente. No se inició S02, S03 ni S07. Sin sustitución de decoder ni cambios de producto, QueryGate, firmware, bootloader, hardware o PR.

## 1. Baseline y alcance

- [Informe S00](./STEPPA-S00-JOS-DOT.md), commit inicial `37d4e53f18b3627b3220f65bc2ec54de3f550c40`. [Acta de aceptación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/bdaf06f525c449afe0947d686c82a6724ae737fd/fm1-practice/knowledge-base/reports/STEPPA-S00-CONTROL-2026-12-07.md), blob `7690d9a16770138a5c6e51c068f07f464dec3ea1); [guion fijado al mismo head](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/bdaf06f525c449afe0947d686c82a6724ae737fd/fm1-practice/knowledge-base/reports/STEPPA-GUION-MAESTRO-v1.0.md). PR #142: el [sincronizador](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47936555380) y el [catálogo](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47936555270) pasaron para ese head. No son pruebas gráficas.
- [ANALIZER](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/b7140bbe28ca208aaeeb0f89859e16247735bd62/fm1-analizer) `feat/fm1-analizer-android` y [SCREEN](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/e8c171b74c38ea83741f8a906e221286ae263b24/fm1-screen) `feat/fm1-screen-android`: HEAD recuperados de nuevo; coinciden con S00. Referencias de CI: [ANALIZER](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47417394551) SUCCESS sin paquete APK acreditado en ese run; [SCREEN](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47549740937) fallo de navegación móvil en Muestras, tablet OK; no atribuirlo a SysEx.
- [LINK](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/b367c925947767c3f54836c81bf17c69c2a918ad) `feat/fm1-link`, R22 sin cambio de HEAD; [CI de referencia](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47587374635) SUCCESS para software. No se habilita reenvío SysEx ni se programa S07.
- [fm1-base](https://github.com/charlesvestal/fm1-base/blob/94bfb85395073f8816bba439e72fd1acc48c9f52/device/mirror.c) `94bfb85395073f8816bba439e72fd1acc48c9f52`, blob `abf1d2e5dc5b05553d61be24bea64ef6370ac090` (MPL-2.0). [Big Screen/Foma](https://github.com/konsumer/foma/tree/885100f027356014b42a1d9c7d9902eb3ac41801/bigscreen) `885100f027356014b42a1d9c7d9902eb3ac41801` (MIT). [FM-1 Mirror 1.3.51](https://github.com/pfkellogg/fm1-mirror/tree/15ac5719859249cad7bc0d68beef8fce9a0cdaf7/src) y [Android/Spyglass 1.6.28](https://github.com/pfkellogg/fm1-mirror-spyglass-android/tree/93a6066c666dd84e70bbdf92c783bdedf6b76499), fuentes GPL citadas, no integradas. No se ejecutó ningún visor autoral ni código de dispositivo.
- Fuentes DanZai: [STEPPA 1.0.1](https://danzaimusic.com/firmware/steppa/), [MIDI Mapper](https://danzaimusic.com/firmware/steppa/midi-mapper/), [BANG BANG Mirror](https://danzaimusic.com/firmware/bangbang/mirror/). El HTML del visor dice 1.2 y acredita el protocolo fm1-base; eso no fija el protocolo de todos los binarios. No se redistribuye código ni binario de terceros. Herramientas locales Kotlin auditadas: GPL-3.0-only.

## 2. Matriz de compatibilidad

Matriz exhaustiva del **ámbito S01**: tres familias de protocolo, dos firmwares DanZai, inventarios vigentes de [ANALIZER](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/b7140bbe28ca208aaeeb0f89859e16247735bd62/fm1-analizer/app/src/main/assets/compatibility-matrix.json) y [SCREEN](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/e8c171b74c38ea83741f8a906e221286ae263b24/fm1-screen/docs/COMPATIBILIDAD-FIRMWARES.md), más variante desconocida. No es una certificación universal del catálogo. **D** = documentación/fuente; **R** = replay sintético del protocolo, no del firmware; **H** = observación física histórica ajena a S01; **?** = sin acreditar. Para los casos LCD, la política de S01 es la misma: recibir solo bytes disponibles; ningún adaptador, nombre USB, HELLO o prueba autoriza enviar.

| Firmware / versión o compilación | Protocolo y capacidad | USB MIDI/SysEx | BLE MIDI / Wi‑Fi | Evidencia y límite |
|---|---|---|---|---|
| STEPPA 1.0.1 | LCD sin identificar; Mapper JAM y USB Audio son funciones independientes | MIDI/JAM documental; LCD ? | LCD ? / ? | D autor; ni prefix, versión de LCD, opcodes v5 ni activación pasiva verificados. Audio multicanal no es transporte gráfico. |
| BANG BANG, visor rotulado 1.2 | fm1-base pixel/panel; compatibilidad v5 no demostrada | Web MIDI documental para el visor; no sesión de hardware | ? / ? | D visor: 50–54, no decodifica 55–57. Contrato Kotlin común R, no binario. |
| fm1-base upstream, SHA anterior | Píxeles y panel; modo eventos v5 con requisitos separados | USB documental del código, replay de bytes R | LCD no acreditado / ? | R de primitivas LCD; v5 eventos sin renderer ni decodificación local. |
| Big Screen V1, especificación FS | Filas RGB565; nombre de sonido opcional; sin Sync ni secuencia | SysEx MIDI D/R | No atribuir a firmware / ? | No inferir panel ni imagen completa por silencio. |
| Big Screen V2, especificación BS v2 | INFO/RECT/SYNC; sin secuencia de patches | SysEx MIDI D/R | No atribuir a firmware / ? | FOMAJAM en SHA 885100f: emisor D; no se probó dispositivo. |
| SKIFF Atlatl 1.2.5 (2d4e390) | Big Screen V1; identidad aparte | LCD USB H, no ensayo nuevo | ? / ? | Las notas históricas 017/018/027 no sustituyen probar 031 ni ANALIZER. No cambiar excepción de QueryGate. |
| SKIFF estándar 2.7.2 | Cast, no frames LCD demostrados | Cast D, no equivalencia FS | ? / ? | Host ejecuta representación propia; no es Big Screen ni v5 por parentesco. |
| SKIFF + Big Screen 2.1.1 | Big Screen V1 | Variante USB D | ? / ? | Compilación distinta de estándar y Atlatl. |
| SLOOP 2.8.5 estándar / parche | Estándar ? ; variante V1 | Solo variante D | ? / ? | Separar binario de terceros y release normal. |
| MELODEE fuente estándar / variante 1.6.1 | Estándar ? ; variante V1 | Solo variante D | ? / ? | No promover por compartir familia Felucca. |
| JIANT V10.49 variante / V10.8.48 original y parche | V1 para las dos variantes documentadas; original INFO, LCD ? | Variantes V1 D; no medir original por INFO | ? / ? | Dos versiones/parches distintos. |
| GHOULBOX 2.4.1 original / parche | Original INFO sin LCD acreditado; variante V1 | Variante D | ? / ? | Sufijo de identidad no prueba pantalla. |
| DARK-1 1.0.7 original / parche | Original sin LCD acreditado; variante V1 | Variante D | ? / ? | No certificar el binario de fábrica. |
| NACHTFAHRT 1.0 variante / fuente estándar | Variante V1; estándar ? | Variante D | ? / ? | Mantener por edición. |
| CHORALROOT rama big-screen | Variante V1 | D | ? / ? | No extender al resto de builds. |
| FM1 Open V14 variante / oficial V15/V16 | Variante V14 V1; V15/V16 MIDI convencional, LCD ? | D separado | ? / ? | PR upstream de emisor no demuestra otros oficiales. |
| FRASIL 3.4.1 | fm1-base `mirror=true`; versión wire ? | USB D | BLE desactivado según configuración / ? | Sin replay propio ni ensayo físico. |
| LOOM-8 0.13 y 0.18.2 | fm1-base activo; versión wire ? | USB D en ambas | LCD BLE ? / ? | No inferir de submódulo la edición efectivamente instalada. |
| LOOM-8 0.19 estándar | Mirror desactivado en la configuración fijada | No LCD por esa configuración | LCD ? / ? | Excluir perfil gráfico de fábrica, no extrapolar a forks. |
| POLLY 0.6.4 (fecf93e) | fm1-base activo; versión wire ? | USB D | BLE MIDI D, LCD ? / ? | Observación de otro visor no certifica este producto. |
| FELUCCA 1.8.4 / variantes externas | Familia INFO/editor; variante V1 aparte | USB identidad D, LCD stock ? | ? / ? | Descriptor compartido no es prueba de variante. |
| AMB-1 / CTL-1, fuentes fijadas en genealogía local | Dependencia de fm1-base; emisor/version wire ? | ? | ? / ? | No activar por dependencia. |
| X0X fuente / HYP-1 fuente 9534914 | X0X LCD ?; HYP-1 modo Remote distinto | HYP-1 enumeración histórica, LCD ? | ? / ? | App host y eventos no equivalen a píxeles. |
| NACHTBAR / Hybrid Piano 0.9.99 nightly / Baud Girl VA | LCD no acreditado | ? | ? / ? | No inferir versión por parentesco. |
| Ocarina, Mutable Dreams, EchoField, JamTrack, Kris Jangle, Loaf Breaker | Pistas fm1-base sin binario/versión fijados | ? | ? / ? | Separar por build antes de recomendar. |
| Desconocido, bootloader, MIDI genérico | No perfil reconocido; transporte separado de decoder | Identidad no acredita LCD | ? / ? | No activar, no enviar, no elevar una firma a identidad de producto. |

## 3. Diff funcional

Los blobs `MirrorPackets.kt` son `41ac71d0e68f8ae2c8b8fae278f994c7f2470d68` (ANALIZER) y `a305374d9b71030119a353e012b14cacf3a0ceb5` (SCREEN). Difieren en funciones auxiliares y en la ruta de materialización de panel; coinciden en la decodificación de píxeles. `FrameBuffer.kt` (`fe5bd2eb5e7d64792dac6e995148fed66ac44427`) y `LatestFrame.kt` (`3b4486dabbddb5859feb8259bdc237850e5d1b7d`) son idénticos. Reutilización: mismo contrato y vectores; no se justifica un tercer decoder ni refactor ahora.

| Protocolo / capa | Upstream | ANALIZER / SCREEN y diferencia útil |
|---|---|---|
| BASE framing | Cabecera desempaquetada 00 59, opcode, longitud LE24, payload, complemento suma8 del body. pack7 LSB primero. | Ambos limitan SysEx a 4096 B, requieren F0/F7, datos de 7 bits y pack7 canónico, comprueban longitud y suma. No extender el identificador de prefijo a todo el transporte OTA. |
| 0x50 RX | HELLO de 4 B: versión, activo, ancho−1, alto−1; no indica modo ni variante. | Ambos exigen exactamente 4 B, flag 0/1 y 239×239 codificado. Admiten 1..255; HELLO 6 y 255 no son soporte acreditado. Registrar versión observada aparte de capacidades verificadas. |
| 0x51 / 0x52 RX | RECT RLE RGB565 y FILL; los patches llevan secuencia byte. RLE cache 64, color inicial negro, literales en big-endian. | Igual en ambos, geometría estricta 240×240, cero y fuera de región inválidos, expansión exacta. BANG BANG JS más permisivo: HELLO mínimo, FILL mínimo y recorte, no adoptar como norma. |
| 0x53 RX | Panel usa LE, encoder con signo y MASTER; prefijo histórico de 21 B contemplado localmente, v4 de 27 B en upstream; v5 puede añadir una lista. | 21 o ≥27; 22–26 inválidos; MASTER ≤4096. Se conserva solo prefijo y no se valida la estructura de la cola v5. Emisión de panel exige versión ≥2 en consumidores; SCREEN puede evitar materializarlo. |
| 0x54 RX | ACK remoto, distinto de solicitud host. | Ambos parsean ACK válido de 3 B; ANALIZER no lo usa para LCD; SCREEN solo reacciona al pendiente compatible. No se habilitó la ruta remota. |
| Big Screen V1 | F0 7D 46 53, fila 14-bit y columna, runs de 4 B, ≤70 B; sin contador o SYNC. | Geometría/runs estrictos; SCREEN también trata respuestas de nombre de sonido separadamente. Ni nombre de sonido ni presencia de Clock prueban un framebuffer. |
| Big Screen V2 | F0 7D 42 53; INFO anuncia versión/geometría/formato; RECT ≤256 B, caché nueva por patch; recepción por SYNC o plazo ~60 ms (presentación). | INFO versión 2, 240×240 y formato 0 exactos. RECT puede llegar antes de INFO si válidos sus límites; no acredita identidad. SYNC exacto de 6 B; en SCREEN publica por SYNC o coalescencia; ANALIZER cuenta SYNC. SYNC no detecta pérdida. Las tres rutas Kotlin rechazan una región que desborda, no recortan. |
| Sesión / framing MIDI | Transporte de SysEx, no conversión de audio. | ANALIZER separa RX/TX de diario y reset por GAP; SCREEN SysExFramer admite reloj en fragmentos y usa cola de ingreso y `inputLost`. No declarar pass del adaptador Android por probar solo el JVM. |

### fm1-base emitido en v5, 0x55–0x57

| Opcode | Significado en el código fijado | Restricciones, decisión S01 |
|---|---|---|
| 0x55 | Copia del MIDI recibido por la aplicación: bloques de 4 B USB-MIDI (cable/CIN + 3 bytes), no flujo MIDI libre ni paquete de audio. 1–32 por mensaje; ring 64, pierde si se llena. | Registrar como evidencia de eventos, si alguna vez se soporta; **no** reenviar, inyectar, ni puntuar como patch. Longitud múltiplo de 4, validación de CIN y campos para S02 según esquema. |
| 0x56 | FNV‑1a32 LE del snapshot si existe `APP_MIRROR_STATE`; cadencia nominal 500 ms cuando la cola permite envío. | Es comprobación de divergencia para la misma app, no firma autenticada ni prueba de pantalla/identidad. Solo compararía snapshots de la misma versión y esquema probados; no auto-solicitar estado. |
| 0x57 | Fragmento del snapshot opaco: `offset` u16, `total` u16 little-endian, bytes. El emisor programa los chunks de estado antes de eventos. | Límite por chunk de datos en esta revisión: 968 B; `MR_STATE_MAX` por defecto 6144 B (modificable por build, no capacidad universal). No interpretar ni restaurar estado; en el contrato de prueba exigir total fijo, fragmentos dentro de rango, cobertura completa, límites de memoria y descarte al cambiar de sesión. Sin generación de snapshot en el payload: dos transferencias intercaladas pueden ser indeterminables. |

También `0x53` en modo eventos añade tras 27 B el conteo y ternas (tecla, velocidad, presión), que Kotlin ignora. El modo eventos necesita un host que ejecute **la misma build**: se omiten los blits y redibujado periódico en ese modo. El comentario dice «sin píxeles» pero `mirror_fill` no tiene la misma guarda interna; no se presupone que todo stream v5 esté libre de FILL sin revisar sus callers/build. `mr_send` incrementa el contador global al encolar (incluye 0x55/0x57, sin llevar ellos una secuencia LCD); `mr_ctl_send` es otra vía para 0x56/HELLO/panel/ACK. Un salto tras cambio de modo no basta para atribuir pérdida física; tampoco se puede probar ausencia de pérdidas si el upstream descartó antes de encolar. **Ambos Kotlin ignoran 55–57 en el clasificador actual.** Captura genérica SysEx no es soporte semántico. Ni 0x50 en variante host, ni refresh ni reenvío se ejercitan en hardware o como propuesta operativa.

### Pérdida, geometría vigente y desconocidos

- Inicio de sesión en recepción se ancla mediante evidencia semántica y dirección, no nombre del dispositivo. No tratar ISO/OTA/editor ni eventos de panel/estado como píxeles. Para BASE >5, propuesta conservadora: etiquetar desconocida, registrar datos acotados, no activar panel ni control por número mayor y no certificar compatibilidad; solo mostrar datos de vocabulario conocido si hay perfil, invariantes y contexto claros, como preliminares. No modificar comportamiento en S01.
- En 255→0 hay continuidad; duplicado inmediato se omite; hueco calculado por diferencia modular. Reordenación y pérdida grande/rollover pueden producir el mismo residuo, así que no presentarlo como contador físico exacto sin contexto. Una cola saturada es pérdida de transporte observada y debe separarse de salto de secuencia.
- ANALIZER invalida **cobertura** por salto o GAP; no borra automáticamente todos los píxeles viejos hasta un nuevo framebuffer. SCREEN conserva 57.600 píxeles de cobertura histórica al recibir salto de secuencia y al notificar `inputLost`, aun cuando marca condiciones de reparación. En modo pasivo no debe contar una pantalla vieja como completa por una métrica igual a 100%. Propuesta prioritaria: separar «imagen visible anterior» de «cobertura vigente» y descartar completitud del nuevo epoch tras pérdida/desconexión. Conservar última imagen visual como explícitamente antigua, no congelarla como nueva.
- En pasivo, recuperación solo por datos que ya lleguen y reconstruyan cobertura; tras silencio, no confundir falta de stream/permiso con gráfica estática. V1 no da prueba de fin de imagen; V2 SYNC cierra el lote del emisor, no certifica que el host recibió todos sus rectángulos. Nada de probes, keepalive, ACK, refresh, control o respuestas ante datos desconocidos.

## 4. Prueba ejecutada en S01

Hipótesis previa del replay: los dos receptores procesan el área común 240×240 sin mutación de producto; un stream v5 no se convierte en soportado por aceptar HELLO 5; una pérdida no equivale a recuperación; el sink RX-only falla al primer intento de salida. Vectores originales, sin capturas, generados con enteros constantes en [S01-vector.kt](./S01-vector.kt); se ejecutan contra las clases exactas, no un decoder alternativo. `S01-analyzer.kt` ejecuta `Analyzer` directamente sobre registros RX/GAP y cuenta eventos TX; esta API no tiene salida MIDI. `S01-screen.kt` ejecuta `MirrorSession` con `maySend=false`, incluyendo reloj F8 en SysEx fragmentado, pérdida, llamadas de control y refresco bloqueadas, timers, close y nueva sesión Big2 en pasivo. Sumidero en memoria cuenta **intentos** y bytes, y aborta ante el primero. No se conecta a MIDI, USB ni BLE.

**Resultado:** 37 comprobaciones PASS (15 casos de decoder × 2, más 3 secuencias ANALIZER y 4 SCREEN; no 37 firmwares). ANALIZER: 0 eventos TX. SCREEN: **0 intentos y 0 bytes TX**. Rollover, supresión de duplicado, RGB565, límites, longitudes, checksum y padding confirmados. 55–57 se reconocen como desconocidos en ambos; sin cambios de framebuffer. ANALIZER pasó de 57.600 a 1 píxel válido por salto, a 0 en GAP y a 57.600 solo tras FILL completo. SCREEN siguió en 57.600 tras salto/pérdida y borró cobertura al cerrar. Observación reproducida, no corrección ya incorporada. Big2 SYNC con 2 píxeles recibió un SYNC, cero frames completos. Segunda ejecución con nueve JAR: stdout idéntico, stderr vacío, 20,407 s de pared incluyendo compilación; no es una medición de latencia física. Los resultados detallados están en [S01-result.txt](./S01-result.txt).

**No ejecutado:** firmware/emulador, diario real de STEPPA/BANG BANG, renderer Android/USB/BLE, captura de 10 canales, tiempo de transporte físico, pruebas de licencias de binarios, actuaciones de producto o reejecución del CI histórico. Una prueba pasiva con bytes sintéticos no significa que un dispositivo apagado de mirroring empiece a emitir espontáneamente.

## 5. Contrato de preparación para S02 (no iniciado)

Cada caso futuro: `id, origen, commit_emisor, build, wire, version_hello, transporte, direccion, fragmentos con tiempo, perdida_inyectada, epoch, resultado_declara_soporte, rgb565_sha256, cobertura_vigente, panel_esperado, intentos_tx, bytes_tx`. RGB565 canónico: 57.600 palabras en orden de filas, little-endian para hash de fixture, máscara de vigencia separada; no confundir con endian del wire ni con ARGB del host. Registrar baseline observado aparte de expectativa futura. Cero intentos incluso si un adaptador rechaza el envío.

| Familia de vectores propuesta | Oráculo y abstención |
|---|---|
| BASE HELLO / RECT / FILL / panel / ACK + Big1/Big2 | Pixels de esquina y centro, literal >0x7fff, cache-hit/colisión por codec, 240² exacto, regiones a borde, run corto/largo/truncado, suma, LE24 y padding, límites de buffers. ACK nunca permite salida en pasivo. |
| Versión y dirección | HELLO 0/1/4/5/6/255, geometría incompatible, flag inválido, INFO V2/versión futura, port/identidad desconocidos, TX ajeno en diario. Separar wire, firmware y transporte. Etiqueta «desconocido» sin pérdida de baseline legítimo. |
| V5 | 0x55 de 4/128 B y no múltiplo de 4; 0x56 de 4 B y longitud incorrecta; 0x57 en orden, duplicado idéntico, solape contradictorio, hueco, offset+len mayor que total, total que cambia, caps, dos sesiones. Prefijo 0x53 / caso con cola válida y truncada. Todo diagnóstico; nunca reenvío, restauración ni inferencia de edición. |
| Sesión y huecos | Fragmentar en todos los offsets, reloj/realtime, F0 nuevo, frame truncado, saturación, duplicado inmediato, salto, tardío y 255→0, reset/close, protocolo distinto en misma línea, reconexión a identidad nueva, SYNC con imagen parcial. Invalidez y recuperación sin enviar. |
| Regresión y cero TX | Mismos vectores en ambas bases, hashes de píxeles iguales donde los dos decoders aceptan; sumidero que falla ante cualquier intento, con cambios de configuración en pasivo, timer, cierre y desconexión. Test del adaptador Android separado cuando esté autorizado, sin activar QueryGate. |

**Recomendación al centro:** aceptar S01 documental y de software como no-op de producto. Si autoriza S02, primero congelar contrato y fixtures en ANALIZER, distinguir cobertura válida, versión desconocida y eventos no gráficos; después transferir a SCREEN solo lo probado. No introducir ensamblador/renderer v5 ni sondeos físicos para declarar compatibilidad con STEPPA. Para pasar de D/R a H se necesitará identificación de firmware/build/transporte y captura ya autorizada en fase física aparte. Bloqueo de evidencia ≠ incompatibilidad del dispositivo.

**Rollback:** retirar únicamente esta referencia documental y sus scripts de la rama independiente; las ramas de producto y el guion común permanecen intactos. SHA final verificable por el commit que contiene este informe; no se escribe un SHA autorreferencial en el archivo.

## Anexo: diferencias adicionales del visor desktop y reproducibilidad

Contraste directo solo lectura de los tres archivos Rust del visor externo. `screen.rs::Screen::apply` acepta filas V1 más permisivamente: longitudes mínimas, grupos completos de cuatro, recorte en X; Kotlin rechaza desbordamientos, grupos incompletos y colores high no válidos. `bigscreen2.rs::Viewer::apply/rect` registra INFO sin exigir los campos exactos de Kotlin, acepta SYNC por opcode, admite recorte y permite expansiones parciales; no heredar esa permisividad. `fm1base.rs::parse/apply` valida suma en el prefijo declarado, admite extras y no exige padding canónico; notifica secuencia antes de comprobar si rect/fill pudo pintarse. Kotlin valida el mensaje completo antes del estado LCD. Ninguno de estos tres módulos desktop da soporte semántico a v5 55–57 en la revisión revisada; no confundirlo con todos los visores/emuladores.

Reproducción: Linux x86-64, OpenJDK 21.0.13.1 (target JVM 17), Kotlin compiler embeddable 2.1.21; org.json 20250107 y dependencias congeladas en [S01-inputs.sha256](./S01-inputs.sha256). JUnit/Hamcrest que pudieran existir en el entorno inicial no intervienen: estos drivers usan `check`, no ejecutan suites JUnit. No se declaran métricas de rendimiento físico.

1. Preparar un directorio con los tar.gz de GitHub codeload en `an.tgz` y `sc.tgz`, por sus SHA de commit de §1. Extraer cada uno a `an/` y `sc/` respectivamente, omitiendo el primer componente (`tar -xzf an.tgz -C an --strip-components=1`, igual para SCREEN).
2. Descargar de Maven Central los nueve artefactos de compilación/ejecución según las rutas Maven abajo. Guardar cada JAR bajo `lib/` con su basename y verificar cada hash de ese bloque. Las fuentes upstream sirven para contraste, no para compilar el replay.
3. Ejecutar `bash S01-run.sh /ruta/al/directorio` desde los archivos publicados. Conviene mantener el directorio de dependencias limitado al listado. Comparar stdout con `S01-result.txt` y confirmar exit 0. No instalar adaptadores ni abrir dispositivos.

Rutas Maven (prefijo `https://repo.maven.apache.org/maven2/`):

```
org/jetbrains/kotlin/kotlin-compiler-embeddable/2.1.21/kotlin-compiler-embeddable-2.1.21.jar
org/jetbrains/kotlin/kotlin-daemon-embeddable/2.1.21/kotlin-daemon-embeddable-2.1.21.jar
org/jetbrains/kotlin/kotlin-stdlib/2.1.21/kotlin-stdlib-2.1.21.jar
org/jetbrains/kotlin/kotlin-script-runtime/2.1.21/kotlin-script-runtime-2.1.21.jar
org/jetbrains/kotlin/kotlin-reflect/1.6.10/kotlin-reflect-1.6.10.jar
org/jetbrains/intellij/deps/trove4j/1.0.20200330/trove4j-1.0.20200330.jar
org/jetbrains/kotlinx/kotlinx-coroutines-core-jvm/1.8.0/kotlinx-coroutines-core-jvm-1.8.0.jar
org/jetbrains/annotations/13.0/annotations-13.0.jar
org/json/json/20250107/json-20250107.jar
```

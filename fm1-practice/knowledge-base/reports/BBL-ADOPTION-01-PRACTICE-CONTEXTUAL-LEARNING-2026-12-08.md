# Guion maestro específico 01 — PRACTICE: ayuda contextual y aprendizaje versionados

Fecha local: 2026-12-08. Estado: propuesta de diseño preparada, ensayo de modelo aislado ejecutado; integración privada bloqueada por falta de maestro accesible. [PR #148](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/148). [Investigación EDU-01..05](BBL-RESEARCH-PHASE-07-PEDAGOGY-AND-CLOSURE-2026-12-08.md). [Seguimiento](BBL-RESEARCH-FOLLOWUP-CI-AND-VALIDATION-2026-12-08.md). El propietario acepta continuar con la selección y preparación de guiones; no es autorización de instalación, transmisión, fusión o publicación del maestro privado.

## 0. Cierre documental y revisión de entrada

Head de investigación cfaea0914c455211206f70e137f0e0ae2b02004e, base docs/fm1-practice 0eda9d4d93718de05070528fc727fb9326c5afd6. [Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48018293295) y [Shared Catalogue](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/48018293330) ambos completed/success comprobados por API. Incidencia AT23 resuelta tras refrescar base; no se modificaron test ni workflow. PR abierta, borrador, sin fusionar. 24/24 investigadas, 241 comprobaciones históricas, no certificación física. La presente revisión añade diseño y ensayo, no reinterpreta esas pruebas.

Fuentes de producto recuperadas de base 0eda9d4:

| Archivo | Blob |
|---|---|
| fm1-practice/README.md | 311e8ef78b2830422d8f8c5ab3256dea99866cac |
| fm1-practice/ARCHITECTURE.md | b00153be17986eb2ddef576134ff71cf12b0e80c |
| fm1-practice/ROADMAP.md | 971e38a82989cdd663d90492cab060f41c62f1d6 |
| fm1-practice/docs/TESTING.md | f64cff6e0f9a0b8838efbecb57ae5baef762249e |
| fm1-practice/docs/releases/README.md | c0a69dcf0810de1897b5e3fd610243c5ed28710e |
| fm1-practice/knowledge-base/integrate_unico.py | 881b985baf504d7aa873335aec58c67589227424 |
| fm1-practice/knowledge-base/project-registry.json | a189600d2bf54186f65753f79805a14a1fb703b6 |

[CONTRACT v2](../CONTRACT.md) blob 27ae7cdbf149012f984ac478e19a57eaa004699e. [SLOOP 2.8.5](https://github.com/isod89/sloop-fm1/blob/main/SLOOP.md) blob cbb159364ad01d3fe9084ffc0f227a1af4f204c0, líneas 234, 259–261, 286–305, 413. [Mutable Dreams 2.4](https://github.com/kidbee85-beep/mutable-dreams/blob/main/Release-Notes-2.4.md) blob f95a5a5c87751c85331e1a7941bab367215fa29d, líneas 17, 33. Se recuperaron textos de estas dos fuentes en esta revisión; para controles del vídeo se usa el informe fase7, no nueva identificación física. README público no contiene código completo del maestro. Búsqueda local de ZIP PRACTICE/RC39 no devolvió archivos; no afirmar versión maestra vigente. RC39-F10 es referencia histórica comunicada, no binario verificado en esta sesión. El producto requiere reconciliar versión y hash antes de editar. No retroceder a RC17/RC37 ni inventar RC40.

## 1. Objetivo y alcance funcional

En el panel existente, seleccionar firmware y versión, página y control; mostrar qué hace el gesto elegido, explicación en castellano, rótulo original, evidencia, contexto, limitaciones y ejercicio pertinente. Mantener Aprender/Firmwares/Practicar/Producir, navegación, diseño visual actual, preferencias y audio existentes. No redibujar el panel por cada versión ni sustituir el contenedor UNICO. Prioridad tablet Android horizontal, también iPad y móvil adaptable. Offline real, sin dependencias CDN ni conexión a instrumento; enlaces de fuente opcionales. No insertar una aplicación nueva independiente como sustitución.

| ID | Entrega específica | Criterio de aceptación |
|---|---|---|
| EDU-05 | Base de perfiles y ayuda por control/gesto | Claves exactas, conflictos visibles, sin fallback entre versiones; no cambiar GUI sin inspeccionar maestro |
| EDU-03 | Ayuda contextual Mutable Dreams | Perfil 2.4 limitado a acciones documentadas; PLAY/SEL corto y largo distintos; mapas del vídeo separados |
| EDU-04 | Primer ritmo SLOOP | Perfil 2.8.5, SELECT contextual, grid/kit, REC note/count; ejercicio simulado verificable sin MIDI |
| EDU-01 | Curso original progresivo | Perfil vídeo-versión-desconocida separado del firmware abierto; no trasladar controles sin fuentes versionadas |
| EDU-02 | Guía de instalación informativa | Identificar revisión/chip, backup y retorno específico; sin botones de escritura o actualización, sin garantía universal |

Orden interno elegido por dependencia: EDU-05 → EDU-03 → EDU-04 → EDU-01 → EDU-02. Es orden de diseño, no modificación del roadmap general. El ejemplo interactivo anterior no es código de producto.

## 2. Arquitectura propuesta y contrato privado

Reutilizar índice específico practice-index.json, no all-index.json ni analyzer-index.json. Mantener lote inicial inmutable y revisión de conflictos de CONTRACT v2; nuevo perfil local con esquema propio de propuesta no implica cambiar CONTRACT. Inspeccionar integrador UNICO: módulo gzip/base64, huella de índice, anclas exactas y no-op. No forzar nueva integración si ya existe contenido equivalente; reutilizar datos y componentes de la edición real. La incorporación semántica no se presume por añadir un enlace. No escribir registros, destinos ni rutas nuevos. No declarar integrated sin referencia real.

Clave exacta de registro: firmware_id, version, execution_mode (native/bbl-port/unknown), page, control_id, gesture, context. Datos: action_id, label_es, original_label, description_es, source (URL, revisión/blob, referencia), evidence_level, limitations, mutates_simulator (boolean), exercise_ref opcional. Prohibir campos ejecutables/transportes. Serializar como JSON de datos, escapar texto; no eval, HTML arbitrario o URL sin validación. Una coincidencia => explicación documentada; cero => no confirmado; múltiples => conflicto, no elegir primero. No inferir del perfil más reciente, del nombre parecido ni del puerto Teensy. Separar SEL_BUTTON de SELECT_ENCODER; ALGORITHM puede variar con parameter_lock; tap/hold/turn no intercambiables. Si UI no sabe página o modo, pedir selección local (sin consultar el dispositivo). La etiqueta "documentada" no significa probada físicamente.

Fixture mínimo utilizado en ensayo: todos modo native, contexto normal.

| Firmware | Versión | Página | Control | Gesto | action_id |
|---|---|---|---|---|---|
| sloop | 2.8.5 | HOME | SELECT_ENCODER | turn | tempo |
| sloop | 2.8.5 | ENV | SELECT_ENCODER | turn | page |
| sloop | 2.8.5 | DRUMS | SELECT_ENCODER | turn | grid_kit |
| sloop | 2.8.5 | DRUM_GRID | KNOB1 | turn | drum_sound |
| sloop | 2.8.5 | DRUM_GRID | WHITE_KEY | tap | toggle_step |
| mutable | 2.4 | DREAM | PLAY_BUTTON | tap | stop |
| mutable | 2.4 | DREAM | PLAY_BUTTON | hold | help |
| mutable | 2.4 | DREAM | SEL_BUTTON | tap | keep_biome |
| mutable | 2.4 | DREAM | SEL_BUTTON | hold | help |

Fuentes por fila: SLOOP.md 261/413 y Mutable Dreams Release-Notes-2.4.md 17. El fixture es subconjunto deliberado de acciones documentadas, no inventario completo. No añadir la asignación ENV/LFO del vídeo a Mutable Dreams 2.4 por analogía.

## 3. Fases del guion

P0 — Reconciliación de maestro. Recuperar ZIP privado autorizado más reciente, versión real, SHA-256, CRC ZIP, HTML único, manifiesto, módulos y navegación. Inspeccionar si existe ayuda contextual, perfiles o grid reutilizables; anotar puntos de integración y regresiones. Si falta, bloquear P1–P5 de producto. No publicar ZIP ni credenciales.

P1 — EDU-05, base contextual. Reutilizar panel y modelos existentes; incorporar datos versionados de fuentes autorizadas con resolución exacta y comportamiento unknown/conflict. Selección de control táctil/teclado, foco visible, ayuda en castellano y rótulo original. Revisar datos y duplicados antes de integrar. Aceptación: todos los casos fixture pasan, desconocidos no heredan, navegación preservada.

P2 — EDU-03, Mutable Dreams. Incorporar acciones verificables 2.4: mantener botones para ayuda, PLAY/SEL durante DREAM sin acción corta, HOME long hold. Mostrar versión y evidencia. Caso de prueba: PLAY tap=stop, hold=help; SEL tap=keep_biome, hold=help; no ejecutar firmware real. Las funciones antiguas de vídeo se presentan como versión sin identificar.

P3 — EDU-04, SLOOP. Reutilizar secuenciador existente, no crear motor duplicado. Seleccionar pista4, grid, kick 1/5/9/13, snare 5/13, hat opcional; pasar pista1, explicar bajo, START note frente a count; conservar guardado simulado local separado del producto. Evaluar grid y acciones, no sonido si no se ha probado. Si se usa motor de audio existente, validar arranque por gesto, play/stop, volumen y silencio al salir; no presentar síntesis como sonido exacto FM-1. Pruebas de SELECT en HOME/ENV/DRUMS y control KNOB1, white keys, black keys de página.

P4 — EDU-01 y EDU-02 por separado. Curso original: preset, octava, algoritmo, filtro, envolvente, operadores, arpegio y patrón; señalar versión desconocida del vídeo. Guía de instalación exclusivamente informativa: chip identificado mediante evidencia, revisión, backup, compatibilidad y ruta de retorno del autor. Si falta dato, no mostrar ruta operativa universal. Sin flasher, TX, descarga automática ni WebUSB/WebMIDI nuevos.

P5 — Aceptación e integración. Revisar fuentes e índice, conservar UI, ejecutar regresión, probar offline con red desactivada, sintaxis JS, navegación, persistencia de ajustes y audio existente. Tablet Android horizontal, iPad 11 y móvil (emulación viewport no es prueba de dispositivo); registrar navegador, versión, hash, PASS/FAIL/SKIPPED/NO ACREDITADO. Empaquetar una versión privada nueva solo después de disponer de maestro y validar. ZIP con un HTML autónomo, sin perder módulos; preservar original y calcular huella SHA-256. Si falla, no promover entrega. No APK sin autorización específica; no firmware ni bootloader.

## 4. Ensayo realmente ejecutado hoy

24 comprobaciones JavaScript, 24 PASS, 0 FAIL. Fixture de nueve registros arriba y modelo en memoria. Método: clave JSON.stringify de [fw,ver,mode,page,control,gesture,context]; resolver solo igualdad exacta, exigir siete strings no vacíos, devolver unknown si cero o campo ausente, conflict si más de uno, documented/action/source si uno. Para prueba de conflicto añadir un registro con clave idéntica y action wrong. No UI, audio, browser o equipo físico ejecutado.

| Grupo | N | Resultado |
|---|---:|---|
| Resolución de cada uno de los nueve registros | 9 | PASS |
| Version desconocida, modo bbl-port, parameter_lock, SEL_BUTTON en lugar de SELECT_ENCODER, página desconocida, gesto hold no registrado, firmware distinto, versión ausente | 8 | PASS unknown |
| Clave repetida con acción diferente | 1 | PASS conflict |
| Unicidad de claves | 1 | PASS 9 |
| Fuente no vacía | 1 | PASS |
| PLAY tap vs hold | 1 | PASS stop/help |
| Grid kick, pasos 1/5/9/13 | 1 | PASS |
| Desactivar paso 5 | 1 | PASS 1/9/13 |
| Ausencia de campos midi/usb/tx/command en fixture | 1 | PASS |

La última comprobación solo inspecciona el fixture, no certifica ausencia de comunicaciones de una aplicación. Los 24 ensayos son nuevos de diseño, separados de 241 históricos (265 comprobaciones heterogéneas acumuladas, no métrica de cobertura ni pruebas físicas). Ejecución integral del firmware, UI privada, usuario y dispositivos: NO ACREDITADO. El modelo no es un cambio del producto.

## 5. Criterio de cierre y coordinación

Diseño preparado; P0 de producto bloqueada por falta del ZIP privado accesible. No crear un maestro falso. Registrar cualquier avance por fase con revisión, archivos, pruebas y límites; conservar investigación y dependencias sin modificar el mapa FM1 UNIVERSE, QueryGate, protocolos o destinos. No emitir órdenes a otros nodos; CHOA revisión pendiente. Solo se añade este informe en KB y se conserva PR borrador. CI nuevo por su propio SHA. Próxima línea propuesta tras completar diseño 01: decodificación offline BBL-13/14/15/16/17 para ANALIZER, sin TX ni habilitación SCREEN automática.

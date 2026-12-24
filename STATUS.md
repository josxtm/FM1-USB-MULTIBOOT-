# Estado de descubrimiento y verificación

Revisión: 2026-11-29. Este documento registra evidencia de repositorio; no es un informe de QA ni de ejecución física.

| Proyecto | Evidencia | Alcance / pendiente |
|---|---|---|
| FM1 PRACTICE !! | documentation_verified | Biblia y aprendizaje offline; el ZIP maestro privado no está publicado. |
| FM1 ANALIZER !! | source_verified | APK Android de análisis, protocolos y diagnóstico; responsabilidad declarada de compatibilidad por firmware/protocolo para SCREEN. Implementación/integración pendiente de comprobar. |
| FM1 SCREEN !! | source_verified | APK Android de visualización; consume el resultado de compatibilidad definido por ANALIZER. Compatibilidad física pendiente de validación. |
| FM1 WIFI !! | documentation_verified | Investigación Wi-Fi nativa dirigida a ANALYZER; PR #40 fusionada. Activación física propia pendiente. |
| FM1 MULTIBOOT OS | source_verified | Investigación y prototipos de multiboot; no certifica instalación física segura. |
| FM1 MANAGER TO USB | source_verified | Gestión Android de firmwares y experimentos de transporte. |
| FM1 ZERO W | source_verified | Variante Raspberry Pi Zero y control desde Android; arranque y conectividad físicos no certificados. |
| CHO — CHOA y CHOCOR | merged_verified | CHOA audita el conocimiento. CHOCOR coordina solicitudes, respuestas y tareas de los proyectos. Comparten hallazgos y propuestas mediante GitHub. |
| Base de conocimiento centralizada | documentation_verified | Contrato v2, lotes, índices y auditoría; fuente común. |
| FM1 Knowledge Radar | documented_workflow | Módulo principal; FM1 Radar busca información y FM1 Knowledge analiza/clasifica firmwares. La automatización externa no está certificada. |
| FM1 Emulator / QA | documentation_verified | Documentación y flujo QA; no sustituye pruebas físicas. |
| FM1 LINK !! | source_verified | Prototipo de rutas ALSA; reloj, web, imagen y pruebas físicas pendientes. |

## Criterios
- source_verified: se localizaron archivos de código o scripts en la rama, no implica compilación ni ejecución correcta.
- documentation_verified: documentación o infraestructura localizada.
- merged_verified: PR de infraestructura confirmada como fusionada en su rama destino.
- documented_workflow: proceso descrito, ejecución externa no comprobada.
- research_unverified: investigación identificada, implementación no localizada.

Pendiente general: auditar releases/APK, últimos workflows de producto y matriz de pruebas físicas por firmware. No se han auditado tableros GitHub Projects. El inventario no reemplaza estados técnicos propios de cada rama.

## Arquitectura común — 2026-12-07

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](FM1-UNIVERSE.md) · [Mapa maestro JSON](FM1-UNIVERSE.json). Es la referencia de relaciones y protocolos de todo el ecosistema. El inventario de descubrimiento no autoriza rutas operativas.

Reconciliación 2026-12-07: se incorporan MUSIC ANALIZER, Agenda/Dashboard, AgendaPR y VisorPR al descubrimiento. LINK tiene revisión 13 documentada. No se actualizan estados operativos sin evidencias actuales; consultar fuentes propias. El snapshot previo conserva su fecha y criterios.

## Reconciliación 2026-12-08

FM1 UNIVERSE v1.1.0: 27 elementos, 44 relaciones, 18 entradas de descubrimiento; dos nuevas sin rama localizada, STEPPA transversal, BBL investigación pendiente de selección. [Alcance y evidencia](FM1-UNIVERSE-INTAKE.md). No se acredita ejecución, nueva integración ni cambio de permisos.

## Reconciliación vigente FM1 UNIVERSE v1.2 — 2026-12-08

28 elementos, 47 relaciones, 18 proyectos, ocho protocolos; PR #164 y #165 integradas. [Registro de alcance y seguimiento](FM1-UNIVERSE-INTAKE.md) actualiza el diagnóstico temporal de CI, sin alterar mapa ni autoridades. AT23 reparado (#171); STEPPA y BBL CI PASS en heads consultados; AgendaPR 0.1.3 compilada e integrada, candidatos privados compatibles con la proyección v1.2 en prueba simulada. SCREEN CI nuevo en curso. Firma/instalación, despliegue del Site y recuperación de fuentes privadas de los nuevos productos siguen como puertas distintas.

## Acta de certificación — 2026-12-08

[FM1 UNIVERSE — CERTIFICACIÓN DE INTEGRACIÓN v1.0](FM1-UNIVERSE-CERTIFICATION.md). Núcleo documental y coordinación PASS; 15/15 referencias aplicables, 31/31 fuentes únicas y ocho protocolos; rutas históricas intactas. SCREEN #154 y AgendaPR 0.1.4 #176 CI PASS e integradas; snapshot de horarios #174 y guías Dashboard #177 integrados. Candidatos privados Agenda v26 / AgendaPR 0.1.4 superan 36/36 comprobaciones dirigidas más regresión 28/47 con red/almacenamiento simulados. Aceptación integral de despliegue condicionada a firma, Site, red/prueba física y recuperación de dos fuentes. No cambia la arquitectura v1.2, programación, permisos ni destinos.

## FM1 UNIVERSE v1.3 — MUSIC THEORY

29 elementos, 58 relaciones, 19 proyectos y ocho protocolos. CORE localizado e integrado en KB por #179; adaptadores y complementos en preparación, no integraciones efectivas. Ver [acta F00–F10](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/186). Se conservan las rutas y estados históricos; no acredita despliegue de AgendaPR.

## Reconciliación FM1 UNIVERSE v1.4 — 2026-12-08
30 elementos, 69 relaciones descriptivas, 19 proyectos y ocho protocolos/mecanismos. FIRMWARE LAB es iniciativa transversal (F6 diseño; F5 abierta), no agente ni destino adicional. [Ficha](docs/module-coordination/firmware-lab.md). CONNECTION LAB: entregables privados localizados, lectura binaria independiente de candidato pendiente; TD-3 sin fuente localizada. MUSIC THEORY CORE integrado, consumidores privados pendientes. La certificación v1.2 sigue siendo histórica; esta revisión requiere CI del inventario y verificación independiente de los visores. Directiva de respaldo v1.4 aplicable; evidencia privada permanece en índice privado. No se modifican autoridades, topología histórica, programación ni ramas de producto.

## Acta complementaria v1.1 — 2026-12-08

[Certificación de integración, extensión v1.4](FM1-UNIVERSE-CERTIFICATION.md#7-acta-complementaria-v11--fm1-universe-140-2026-12-08). 16/16 referencias aplicables, 23 aristas y cuatro órdenes históricas conservadas; cuatro pruebas de proyección de 1.3/1.4 en visores privados PASS. Originales de los visores respaldados en Dropbox y contenedor alternativo privado; VALIDATED_SINGLE, ubicación canónica pendiente de acceso. #195 actualización del pin técnico integrada y verificada, ambos CI PASS. No implica despliegue ni aceptación física.

## Reconciliación propuesta v1.5.0 — 2026-12-13

FM1 CHORDS !!: [fuente candidata](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/8f5b7f87f5ef3f17e63c6b3ba06982c16473d980) en [rama de producto](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-chords-android/fm1-chords/README.md). Compilación APK, firma, prueba física y paridad 99% no acreditadas. 31 elementos, 74 relaciones, ocho protocolos; relaciones nuevas conceptuales, sin rutas ni permisos.

## TD-3-MO EMULATOR LAB — propuesta v1.6.0 — 2026-12-15
[Fuente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/td3-mo-rc1-consolidated/td3-mo-emulator/README.md) · [evidencia F00](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/bfb59c64e1aba76e7b61d6872ebbfdcacf5b5add). RC1 headless Linux aceptada en alcance virtual: 132/132 pruebas por modo, Acid-303, banco de 64 slots y secuenciador experimental; calibración física, servicio compartido y admisión FM1 v1 pendientes. 32 elementos y 78 relaciones descriptivas propuestas; sin cambio de topología histórica, programación, permisos o destinos CHO. CI pendiente de consulta.

## TD3-NOTICE-001 — Aviso transversal RC1 — 2026-12-15

**Para todos los módulos y agentes del universo FM1 en sus ciclos autorizados.** TD-3-MO EMULATOR LAB v0.1.0-RC1 está disponible como fuente headless Linux en [rama canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/td3-mo-rc1-consolidated/td3-mo-emulator/README.md). [Acta de aceptación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/8e293091653dbc5549178cce35d1f2fb25953840/td3-mo-emulator/RC1-ACCEPTANCE.md) · [PR #253](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/253) · [validación #255 fusionada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/255). Revisión funcional ensayada 39652299480b777ae4f434782d6b01502ee2d37d: 132/132 pruebas por modo, cero omisiones/fallos, 16/16 huellas de evidencias auditadas por el director. No es release estable ni certificación física.

- Emulator/QA: consultar catálogo, reproducir ensayos independientes con backend explícito y pines. TD-3-MO no está admitido en FM1 v1; no cambiar contrato ni reutilizar el motor FM1 como si fuera TD-3.
- LINK y CONNECTION LAB: consultar trazas MIDI y CV relativo/Gate/Sync lógico; no certificar voltajes, cableado ni transporte físico.
- TD-3 PRACTICE, PRACTICE y módulos musicales: usar patrones sintéticos y WAV solo como referencias de software, no como medidas del hardware. ANALIZER/SCREEN/USB y restantes módulos pueden consultar la evidencia cuando sea pertinente; no se presume compatibilidad de APK ni firmware.
- CHOA audita referencias, límites y respaldo; CHOCOR coordina bloqueos reales mediante registros existentes; Agenda/Dashboard únicamente observan. Cada responsable consulta STATUS.md y la fuente canónica en su siguiente ciclo autorizado y registra su propio acuse con revisión, pertinencia, resultado y límites. No reactivar pausados ni Manager; no nuevas órdenes, destinos CHO, permisos, horarios, automatizaciones ni AUTO-RESOLVED.

Estado de difusión: aviso documental publicado en PR #244, efectivo en main solo tras integración; acuses individuales NO ACREDITADOS. No existe servicio MCP ni endpoint compartido. Archivo privado de esta publicación pendiente de verificación conforme a FM1-CENTRAL-ARCHIVE v1.4; no confundir GitHub con respaldo privado.

## STORAGE-NOTICE-002 — Transporte binario nativo (2026-12-15)

**Para todos los módulos y agentes en sus ciclos autorizados.** Consultar [procedimiento nativo y contingencia manual](docs/module-coordination/fm1-storage-native-notice-002.md). Drive operativo: piloto de subida/lectura binaria y validación cruzada FWI 2/2; Dropbox: custodia contrastada, depósito nativo verificado por metadatos y restauración manual aceptada. Recuperación automática Dropbox no acreditada. Rclone y FM1 WORKER suspendidos; mantener Apps Script, Biblioteca canónica, doble respaldo, cuenta exclusiva y permisos existentes. CHOA audita acuses reales; CHOCOR coordina bloqueos; Agenda observa. Sin activar pausados ni Manager, ni cambiar órdenes, cadencias o automatizaciones. La publicación no acredita adopción universal. Paquete de consolidación: VALIDATED_SINGLE (Biblioteca inaccesible, Dropbox verificado por nombre/tamaño).

## NEXUS-CLASS-001 — clasificación transversal (2026-12-24)

Autoriza Javier oficialmente la denominación **FM1 NEXUS — Capa de interoperabilidad y validación del universo MWAVE-FM1**. [Ficha](docs/module-coordination/fm1-nexus.md) · [Informe técnico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/aa64dab45684cce551faae6b3b7c0994bccbfd7e/fm1-nexus/INFORME-FINAL.md) · [PR #280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/280). 95/95 pruebas de piloto local por modo, 47/47 archivos cotejados. Custodia Dropbox con relectura SHA-256 verificada; canónica pendiente. Los responsables de módulos pueden consultar la ficha durante ciclos autorizados. No confundir clasificación con admisión, ejecución, registro de destino, acuse individual, cambio de programación ni merge. GO documental; producción y N2-R1/N3-R1/N4-R1 pendientes de sus puertas.

## NEXUS-MASTER-001 — Guion maestro v1.0 propuesto (2026-12-24)

[Guion maestro](docs/module-coordination/fm1-nexus-master-v1.0.md) · [Matriz descriptiva de alcance](docs/module-coordination/fm1-nexus-master-matrix-v1.0.json). Clasificación integrada en main por #281; candidata #280 GO piloto local, NO-GO producción. Guion solicitado por Javier, pendiente revisión y aprobación de Dirección; 10 fases V1-00–V1-09, 37 nodos/26 proyectos considerados y nueve referencias externas separadas, no integraciones acreditadas. Siguiente puerta explícita: V1-00 (auditoría independiente y admisión de la base). No modifica UNIVERSE/PROJECTS JSON, CHO, permisos, programación ni ramas de producto.

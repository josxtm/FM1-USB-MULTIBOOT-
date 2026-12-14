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


## EMU-NOTICE-001 — FM1 EMULATOR LAB: aviso transversal (2026-12-14)

**Estado técnico: LAB_VALIDATED / UNIVERSAL_ACCESS_PENDING.** El ID existente `emulator-qa` ofrece un candidato headless de nueve perfiles (cinco FULL_SYSTEM y cuatro WASM), sin GUI. [PR #233](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233), revisión fijada `ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee`; [informe técnico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee/fm1-practice/knowledge-base/emulator/headless/evidence/EMU-CJ-004/README.md) y [revisión de Dirección](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/233#issuecomment-7684044524). Agentes: 14/14 escenarios nativos, 4/4 perfiles WASM y regresiones normal/-O; Dirección comprobó coherencia de hashes y código, no repitió motores. Custodia inicial [6/6 VALIDATED_DUAL](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/9812a3e8a388e2619e2d07a3face3800a4f15249), no cubre todo binario externo ni la entrega integrada CJ-004. La rama candidata no está fusionada. El HTTP 403 de transporte y el cold start independiente del candidato en otro entorno siguen pendientes. No equivale a nueve firmwares ni a disponibilidad 100% en todos los hilos.

**Descubrimiento y consumo:** todos los módulos con acceso autorizado consultan este aviso en su siguiente ciclo ordinario, según AGENTS.md. Si su tarea necesita emulación, localizar el contrato `fm1.emulator.test/v1` y la CLI en la revisión fijada; comprobar identidad del motor/sujeto y disponibilidad de entradas privadas según FM1-CENTRAL-ARCHIVE.md. Planificar no ejecuta: `PLANNED_NOT_EXECUTED`; solo una captura propia con recibo verificado permite atribuir evidencia a esa petición. No trasladar PASS de otro modo o firmware. Si faltan entradas o acceso, registrar `NOT_EXECUTED` o bloqueo real, no sustituir por mock. Mantener el aislamiento exigido y no exponer RPC ni activar un servicio compartido.

| Consumidores informativos (no nuevas rutas CHO) | Utilidad candidata |
| --- | --- |
| SCREEN / ANALIZER | LCD virtual, diagnóstico y consultas SysEx de lectura fijadas por perfil. |
| PRACTICE / CHORDS / MUSIC THEORY | Escenarios de notas y controles, ejemplos y evidencia reproducible. |
| MUSIC ANALIZER / LINK / USB LAB / SEQTIK | Señal digital, MIDI y USB virtual según perfil; no inferir transporte físico. |
| CONNECTION LAB / FIRMWARE LAB / FIRMWARE INTELLIGENCE | Contrastar capacidades y preparar pruebas de firmware con identidad autorizada; #230/#231. |
| Knowledge Radar / CHOA / CHOCOR / AgendaPR y otros observadores | Consulta, auditoría de procedencia, coordinación y reflejo del estado real. |

**Recepción:** cada responsable activo registra en su informe ordinario el ID EMU-NOTICE-001, revisión consultada, estado `ACK_READ`, `NOT_APPLICABLE`, `BLOCKED_ACCESS` o evidencia de consumo por petición. CHOA comprueba duplicados y acuses reales; CHOCOR coordina bloqueos por mecanismos vigentes. Ningún acuse se presume. Los pausados conservan su estado; Manager mantiene su exclusión. Las vistas y productos no se modifican por este aviso. CONTRACT v2 `shared` solo llega a PRACTICE y ANALYZER; el aviso transversal es documental, no crea destinos, órdenes, permisos, automatizaciones, frecuencia ni topología. No activar hardware, flasheo, USB físico, BLE/Wi-Fi ni certificar seguridad multiusuario o audio USB OUT.

### EMU-NOTICE-001 · actualización RC1 (2026-12-14)
Estado más reciente: **PUBLIC_LAB_OPERATIONAL_SCOPED / UNIVERSAL_ACCESS_PENDING**. [Candidato v1.0-rc1](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/66ab8921e5963a5d9a0c3a58049f0d9bdd7d6b7c/fm1-practice/knowledge-base/emulator/headless/FM1-EMULATOR-LAB-v1.0-RC1.md) en #238. Cuatro perfiles con ejecución hosted real (Felucca nativo, V15 nativo, Tether nativo, Pocket/V15); solo Felucca ha pasado la ruta de petición JSON, en rama de ensayo y bajo el mismo operador autorizado. Pocket no ejercitó panel. Las cinco entradas restantes no están aprovisionadas en el runner; no se habilitan automáticamente. [Capturas sintéticas públicas de prueba](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49196272869/artifacts/16710596130) con CRC y SHA verificados en otro runner y mediante descarga del conector y relectura local. Retención hasta 21/12/2026 02:08:57 UTC, custodia permanente pendiente. Las peticiones privadas, recuperación entre runners, identidad de consumidores y acuses siguen pendientes. Consultar el protocolo E06 y no interpretar el aviso como autorización para ejecutar, publicar datos privados o abrir destinos nuevos. No se ha fusionado este aviso en main.

# FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS

**Revisión 1.8.0 · 2026-12-17 · MWAVE-FM1**

Referencia descriptiva común: [FM1-UNIVERSE.json](FM1-UNIVERSE.json). Separa inventario humano, relaciones técnicas declaradas, hipótesis e integraciones demostradas. Este mapa no es un sistema ejecutor, una nueva automatización ni una autorización.

## Inventario
37 elementos de representación (incluye roles, registros, infraestructura y observadores; no 37 agentes), 87 relaciones descriptivas. Se conservan las 16 identidades y 23 aristas históricas de AUTO-RESOLVED. PROJECTS.json conserva identidades de descubrimiento; los alias kb → knowledge, knowledge (subrol) → knowledge-radar y choa/chocor → cho evitan duplicidades.

| ID | Elemento | Tipo | Responsabilidad | Fuente |
| --- | --- | --- | --- | --- |
| knowledge-radar | FM1 Knowledge Radar | module | Módulo compuesto; búsqueda y análisis en tándem. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/MODULE-RESPONSIBILITIES.md) |
| radar | FM1 Radar | subrole | Descubre fuentes; registra procedencia, versión y evidencia. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/radar/README.md) |
| knowledge | FM1 Knowledge | subrole | Contrasta, clasifica capacidades y estilos; pide búsquedas. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/knowledge/README.md) |
| wifi | FM1 WIFI !! | product | Investigación Wi-Fi nativa; entrega a ANALIZER. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/MODULE-RESPONSIBILITIES.md) |
| analyzer | FM1 ANALIZER !! | product | Protocolos, diagnóstico y propietario de compatibilidad; RX ONLY por defecto. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-analizer-android/fm1-analizer/README.md) |
| practice | FM1 PRACTICE !! | product | Formación y biblioteca offline, maestro privado. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/README.md) |
| screen | FM1 SCREEN !! | product | Visualización; USB requerido; Wi-Fi investigación; consume compatibilidad. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-screen-android/fm1-screen/README.md) |
| manager | FM1 MANAGER TO USB | product | Gestión histórica de firmwares y microSD; excluido de mantenimiento obligatorio. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/android-fm1-manager-to-usb/android/README.md) |
| multiboot | FM1 MULTIBOOT OS | product | Investigación de arranque, RAM y multiboot. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-autonomous-flash-multiboot-5x2r/README.md) |
| zero | FM1 ZERO W | product | Variante de transporte y control mediante Pi Zero W. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/zero-w-android/zero-w-android/GUION.md) |
| emulator-qa | FM1 Emulator / QA | service | Ensayos emulados y software; no certifica hardware. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/emulator/README.md) |
| choa | CHOA | role | Audita, emite findings, conflictos, destinos y evidencias. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CHO-V2-USER-GUIDE.md) |
| chocor | CHOCOR | role | Coordina solicitudes y tareas; no acepta automáticamente. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CHO-V2-USER-GUIDE.md) |
| kb | Base de conocimiento central | service | Lotes inmutables, evidencias, índices y conflictos. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CONTRACT.md) |
| proposals | Propuestas | record | Registro de aportaciones y propuestas; no agente. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CHO-V2-USER-GUIDE.md) |
| orders | Órdenes | record | Buzón selectivo; no agente ni permiso. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/AUTO-RESOLVED.md) |
| link | FM1 LINK !! | product | Router MIDI, canales, filtros, reloj, perfiles y monitor; Pi Zero W y dos FM-1. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-link/fm1-link/README.md) |
| music-analyzer | FM1 MUSIC ANALIZER !! | product | Transcripción, separación, patrones, timbres y recreación musical; MSI Windows/CUDA. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/README.md) |
| agenda | Agenda | observer | Visor original de nodos, relaciones, estados y PR. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/DOCUMENTATION.md) |
| dashboard | Dashboard | data_infrastructure | Datos y telemetría publicada para visores; no tarea autónoma. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/DOCUMENTATION.md) |
| agendapr | AgendaPR | observer | Visor Android con renderer original de Agenda, no una réplica. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/agendapr-android/agendapr/README.md) |
| visorpr | VisorPR | observer | Visor PR histórico, independiente; no reactivar. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/visorpr-android/visorpr/README.md) |
| synchronizer | FM1 Knowledge Synchronizer | workflow | Workflow determinista; construye índices y publica auditorías, solo lectura de datos de integración. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/README.md) |
| cross-cutting | Mejora transversal FM1 | maintenance | Revisa mantenimiento documental en ciclos autorizados; no reemplaza responsables. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) |
| steppa | STEPPA INTEGRATION | initiative | Guion transversal por fases; coordinación de reutilización técnica, sin agente autónomo. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/0cdf1cc254ad404196c5c61da0f7295bcab306b0/fm1-practice/knowledge-base/reports/STEPPA-GUION-MAESTRO-v1.0.md) |
| connection-lab | FM1 CONNECTION LAB | product | Simulación visual de montajes MIDI/audio/USB; entregables privados localizados, lectura binaria independiente y validación física pendientes. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/connection-lab.md) |
| td3-practice | TD-3 PRACTICE !!! | product | HTML independiente de aprendizaje del TD-3; entregable no localizado. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/td3-practice.md) |
| youtube-radar | YouTube FM1 Radar | subrole | Especialización de Radar para vídeo: descubrimiento, deduplicación, clasificación y registro; no productor independiente. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/youtube-radar.md) |
| music-theory | FM1 MUSIC THEORY !! | product | Teoría musical offline; catálogo y motor compartido versionado, integraciones de producto pendientes. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/music-theory-core/README.md) |
| firmware-lab | FM1 FIRMWARE LAB | initiative | Investigación comparativa, primeros pasos y diseño transversal de reutilización de firmwares; sin ejecutor autónomo. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/firmware-lab.md) |
| chords | FM1 CHORDS !! | product | APK Android independiente de visualización armónica animada y audio offline; prototipo fuente, compilación y paridad 99% pendientes. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/fm1-chords-android/fm1-chords/README.md) |
| td3-mo-emulator | TD-3-MO EMULATOR LAB | product | RC1 headless Linux aceptada en alcance virtual: 132/132 pruebas por modo, Acid-303, banco de 64 slots y secuenciador experimental; calibración física, servicio compartido y admisión FM1 v1 pendientes. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/feat/td3-mo-rc1-consolidated/td3-mo-emulator/README.md) |
| zoom-l6-emulator | ZOOM L6 EMULATOR LAB | product | Laboratorio headless Zoom L6: ejecución local documentada; continuidad de audio y conexión instrumental pendientes de auditoría. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/5bc97319e4da6068d1fbc6575915a7b5a7aa2587/zoom-l6-emulator/README.md) |
| apk-bridge | FM1 APK BRIDGE | service | Adaptador de APK y motores existentes: planificación contractual offline documentada; AVD, transporte real y E2E pendientes. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/9ea019dcebabc1dba613c3678f3a5c86c8d0050c/fm1-apk-bridge/README.md) |
| storage | FM1 STORAGE | service | Transporte nativo Drive validado en piloto cruzado; Dropbox contingencia manual, Biblioteca canónica y adopción individual separadas. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/1d9084e5faa34d4d0a4d25d2ca6ae6a0c69ffca2/docs/module-coordination/fm1-storage-native-notice-002.md) |
| synoptik | SYNOPTIK !! | product | Captura óptica Android independiente de SCREEN; candidato UVC y recorte manual, aceptación física pendiente. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/7f16dfbe8a4b90da47595cd812eee27084e67aa1/synoptik/README.md) |
| auto-patch | FM1 AUTO PATCH | product | Catálogo FWSC, adaptación LCD, validación y diseño de instalación USB; investigación offline, APK y hardware no validados. | [canónica](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/5ccb7618fc0395e7b18ce7cbe39a7da111d96d6e/fm1-auto-patch/MASTER.md) |

## Mapa de relaciones

```mermaid
flowchart LR
 subgraph K[Knowledge Radar]
 radar[FM1 Radar] -->|evidencia| knowledge[FM1 Knowledge]
 ytradar[YouTube FM1 Radar] -. hallazgos .-> radar
 ytradar -. contraste .-> knowledge
 knowledge -->|solicitud| radar
 end
 knowledge --> proposals[Propuestas]
 proposals --> choa[CHOA]
 proposals --> chocor[CHOCOR]
 choa -->|finding| chocor
 choa --> kb[Base central]
 chocor --> kb
 kb --> practice[PRACTICE]
 kb --> analyzer[ANALIZER]
 wifi[WIFI] -. investigación .-> analyzer
 analyzer -. compatibilidad .-> screen[SCREEN]
 orders[Órdenes] --> practice
 orders --> analyzer
 orders --> K
 orders --> wifi
 kb --> sync[Sincronizador]
 sync --> choa
 sync --> chocor
 music[MUSIC ANALIZER] -. conceptual .-> practice
 practice -. conceptual .-> link[LINK]
 qa[Emulator / QA] -. evidencia .-> music
 dashboard[Dashboard] --> agenda[Agenda]
 dashboard -. observación prevista .-> agendapr[AgendaPR]
 steppa[STEPPA · iniciativa] -. fases .-> analyzer
 steppa -. fases .-> screen
 steppa -. fases .-> music
 steppa -. fases .-> link
 steppa -. fases .-> practice
 lab[CONNECTION LAB] -. conceptual .-> link
 lab -. conceptual .-> td3[TD-3 PRACTICE]
 lab -. audio .-> music
 theory[MUSIC THEORY] -. catálogo .-> kb
 theory -. aprendizaje .-> practice
 theory -. diagnóstico .-> music
 theory -. secuencias .-> steppa
 theory -. observación .-> link
 theory -. ejercicios .-> td3
 theory -. inventario .-> agendapr
 firmwarelab[FIRMWARE LAB · iniciativa] -. aprendizaje .-> practice
 firmwarelab -. perfiles .-> music
 firmwarelab -. conectividad .-> lab
 firmwarelab -. armonía .-> theory
 firmwarelab -. protocolos .-> analyzer
 firmwarelab -. conocimiento .-> kb
```

Diagrama resumido; el inventario de aristas completo es el JSON. Las flechas no prueban transporte. Los roles y canales no son nuevos ejecutores. Las aristas de órdenes siguen siendo las cuatro históricas, con autorización efectiva separada. Manager, Multiboot, Zero W y Emulator/QA conservan sus propuestas declaradas; VisorPR es independiente.

| Origen | Destino | Tipo | Estado | Ámbito |
| --- | --- | --- | --- | --- |
| radar | knowledge | evidence | declared | legacy_protocol |
| knowledge | radar | request | declared | legacy_protocol |
| knowledge | proposals | proposal | declared | legacy_protocol |
| wifi | proposals | proposal | declared | legacy_protocol |
| analyzer | proposals | proposal | declared | legacy_protocol |
| practice | proposals | proposal | declared | legacy_protocol |
| screen | proposals | proposal | declared | legacy_protocol |
| manager | proposals | proposal | declared | legacy_protocol |
| multiboot | proposals | proposal | declared | legacy_protocol |
| zero | proposals | proposal | declared | legacy_protocol |
| emulator-qa | proposals | proposal | declared | legacy_protocol |
| proposals | choa | audit | declared | legacy_protocol |
| proposals | chocor | routing | declared | legacy_protocol |
| choa | chocor | finding | declared | legacy_protocol |
| choa | kb | review | declared | legacy_protocol |
| chocor | kb | routing | declared | legacy_protocol |
| kb | practice | index | declared | legacy_protocol |
| kb | analyzer | index | declared | legacy_protocol |
| analyzer | screen | compatibility | declared | legacy_protocol |
| orders | knowledge-radar | order | declared | legacy_protocol |
| orders | wifi | order | declared | legacy_protocol |
| orders | analyzer | order | declared | legacy_protocol |
| orders | practice | order | declared | legacy_protocol |
| wifi | analyzer | research | documented | descriptive_only |
| kb | synchronizer | input | documented | descriptive_only |
| synchronizer | choa | audit-report | documented | descriptive_only |
| synchronizer | chocor | coordination-report | documented | descriptive_only |
| dashboard | agenda | observation | documented | descriptive_only |
| dashboard | agendapr | observation | documented | descriptive_only |
| music-analyzer | practice | musical-learning | conceptual | descriptive_only |
| practice | link | musical-performance | conceptual | descriptive_only |
| emulator-qa | music-analyzer | research-evidence | documented | descriptive_only |
| steppa | knowledge-radar | phase-scope | documented | descriptive_only |
| steppa | choa | phase-scope | documented | descriptive_only |
| steppa | analyzer | phase-scope | documented | descriptive_only |
| steppa | screen | phase-scope | documented | descriptive_only |
| steppa | music-analyzer | phase-scope | documented | descriptive_only |
| steppa | link | phase-scope | documented | descriptive_only |
| steppa | emulator-qa | phase-scope | documented | descriptive_only |
| steppa | practice | phase-scope | documented | descriptive_only |
| connection-lab | link | setup-learning | conceptual | descriptive_only |
| connection-lab | practice | setup-learning | conceptual | descriptive_only |
| connection-lab | td3-practice | setup-learning | conceptual | descriptive_only |
| td3-practice | practice | musical-learning | conceptual | descriptive_only |
| youtube-radar | radar | video-evidence | documented | descriptive_only |
| youtube-radar | knowledge | video-review | documented | descriptive_only |
| connection-lab | music-analyzer | audio-learning | conceptual | descriptive_only |
| music-theory | kb | catalogue-reference | documented | descriptive_only |
| music-theory | practice | musical-learning | documented | descriptive_only |
| music-theory | music-analyzer | harmonic-diagnostics | documented | descriptive_only |
| music-theory | steppa | sequence-annotation | documented | descriptive_only |
| music-theory | link | midi-observation | documented | descriptive_only |
| music-theory | td3-practice | monophonic-learning | documented | descriptive_only |
| music-theory | choa | quality-review | documented | descriptive_only |
| music-theory | chocor | dependency-review | documented | descriptive_only |
| knowledge-radar | music-theory | source-review | conceptual | descriptive_only |
| emulator-qa | music-theory | software-review | conceptual | descriptive_only |
| music-theory | agendapr | inventory-reference | documented | descriptive_only |
| firmware-lab | practice | learning-design | conceptual | descriptive_only |
| firmware-lab | music-theory | harmony-design | conceptual | descriptive_only |
| firmware-lab | music-analyzer | audio-profile-design | conceptual | descriptive_only |
| firmware-lab | connection-lab | connectivity-design | conceptual | descriptive_only |
| firmware-lab | link | clock-routing-design | conceptual | descriptive_only |
| firmware-lab | analyzer | protocol-profile-design | conceptual | descriptive_only |
| firmware-lab | screen | display-profile-design | conceptual | descriptive_only |
| firmware-lab | kb | knowledge-reuse | conceptual | descriptive_only |
| firmware-lab | td3-practice | acid-learning-design | conceptual | descriptive_only |
| firmware-lab | steppa | reuse-coordination | conceptual | descriptive_only |
| firmware-lab | emulator-qa | validation-design | conceptual | descriptive_only |
| chords | music-theory | harmony-reference | conceptual | descriptive_only |
| chords | practice | musical-learning | conceptual | descriptive_only |
| chords | music-analyzer | harmonic-visualization | conceptual | descriptive_only |
| chords | link | midi-observation | conceptual | descriptive_only |
| chords | emulator-qa | software-review | conceptual | descriptive_only |
| td3-mo-emulator | emulator-qa | software-review | conceptual | descriptive_only |
| td3-mo-emulator | connection-lab | virtual-connection | conceptual | descriptive_only |
| td3-mo-emulator | link | midi-observation | conceptual | descriptive_only |
| td3-mo-emulator | td3-practice | musical-learning | conceptual | descriptive_only |
| zoom-l6-emulator | emulator-qa | candidate-dispatch | conceptual | descriptive_only |
| zoom-l6-emulator | td3-mo-emulator | candidate-mixing | conceptual | descriptive_only |
| zoom-l6-emulator | apk-bridge | candidate-adapter | conceptual | descriptive_only |
| zoom-l6-emulator | link | candidate-midi | conceptual | descriptive_only |
| zoom-l6-emulator | music-analyzer | candidate-audio | conceptual | descriptive_only |
| apk-bridge | emulator-qa | candidate-adapter | conceptual | descriptive_only |
| apk-bridge | td3-mo-emulator | candidate-adapter | conceptual | descriptive_only |
| storage | emulator-qa | candidate-storage | conceptual | descriptive_only |
| storage | firmware-lab | candidate-storage | conceptual | descriptive_only |

## Protocolos y directivas

| Protocolo / mecanismo | Versión | Estado | Alcance | Fuente |
| --- | --- | --- | --- | --- |
| CHO v2 | 2 | vigente | Coordina solicitudes, respuestas y tareas; CHOA emite hallazgos; CHOCOR propone asignaciones inequívocas. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CHO-V2-USER-GUIDE.md) |
| AUTO-RESOLVED | 1.3 | vigente | Autonomía local, recuperación, alternativa acotada, cooperación real, validación y registro; adopción individual, no ejecutor. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/AUTO-RESOLVED.md) |
| Knowledge CONTRACT | 2 | vigente | Lotes compatibles v1/v2, evidencias, destinos, índices, conflictos e integración verificable. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/CONTRACT.md) |
| FM1 DOCUMENTATION STANDARD | 1.0 | vigente | Mantenimiento profesional permanente en ciclos existentes; Manager excluido. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) |
| EXTERNAL INTELLIGENCE | 1.0 | evaluación | Solo MUSIC ANALIZER; admisión, banco congelado, reserva independiente, métricas y no regresión. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-music-analizer/fm1-music-analizer/docs/external-intelligence-v1.0.md) |
| AGENTS — coordinación y seguridad | — | vigente | Descubrimiento, ramas propias, PR, autoridad, evidencias y límites. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/AGENTS.md) |
| Observador de paquetes AUTO-RESOLVED | — | mecanismo | Lectura coherente de acuses, resultados, SHA, deduplicación; no genera tráfico. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/auto-resolved/README.md) |
| Ciclo de mantenimiento permanente | — | mecanismo | Recuperar, detectar, mantener, compartir, comprobar, registrar; no nueva automatización. | [documento](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/DOCUMENTATION-MAINTENANCE.md) |

Historial: CHO original (detalle no auditado), CONTRACT v1 compatible, GOD MODE v1.0 (piloto), AUTO-RESOLVED v1.1 intermedia, v1.2 órdenes/resultado/recuperación y v1.3 autonomía interna vigente. Los documentos históricos no son órdenes vigentes. No confundir protocolos musicales USB/MIDI con protocolos de coordinación.

## AUTO-RESOLVED: alcance y estado

Ciclo: recuperar → priorizar → resolver con alternativa segura y acotada → cooperar solo si es preciso → continuar trabajo independiente si persiste bloqueo → validar y registrar. CHOA audita; CHOCOR coordina. El buzón no confiere autoridad. La evidencia histórica AR-CHECK-002 fue 3/4 (WIFI pausado); el cierre técnico común v1.3 registró 111 pruebas, 0 errores y 2 avisos, no certificación universal. [Guion](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/AUTO-RESOLVED.md) · [Cierre técnico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md).

| Nodo | Referencia de adopción (no estado operativo actual) |
| --- | --- |
| FM1 Knowledge Radar | v1.3 referencia observada; acuse histórico |
| FM1 Radar | comparte productor Knowledge Radar |
| FM1 Knowledge | comparte productor Knowledge Radar |
| FM1 WIFI !! | pausado según referencia; sin acuse histórico |
| FM1 ANALIZER !! | v1.3 referencia observada; acuse histórico |
| FM1 PRACTICE !! | v1.3 referencia observada; acuse histórico |
| FM1 SCREEN !! | v1.3 referencia posterior observada; no certificación actual |
| FM1 MANAGER TO USB | aplazado; no incorporar |
| FM1 MULTIBOOT OS | aplazado; no incorporar |
| FM1 ZERO W | aplazado; no incorporar |
| FM1 Emulator / QA | adaptación v1.3 documentada; certificación individual separada |
| CHOA | adaptación v1.3 documentada; no ejecutor de producto |
| CHOCOR | adaptación v1.3 documentada; no permiso global |
| Base de conocimiento central | adaptación v1.3 documentada |
| Propuestas | no aplica |
| Órdenes | no aplica |
| FM1 LINK !! | sin autorización documentada |
| FM1 MUSIC ANALIZER !! | sin autorización documentada |
| Agenda | referencia v1.3; pausada; observador |
| Dashboard | no aplica |
| AgendaPR | sin autorización documentada |
| VisorPR | sin autorización documentada |
| FM1 Knowledge Synchronizer | infraestructura existente; no agente nuevo |
| Mejora transversal FM1 | referencia v1.3 observada; no certificación actual |
| STEPPA INTEGRATION | no aplica; no orden ni agente |
| FM1 CONNECTION LAB | sin autorización documentada |
| TD-3 PRACTICE !!! | sin autorización documentada |
| YouTube FM1 Radar | comparte productor Knowledge Radar; sin autorización independiente |
| FM1 MUSIC THEORY !! | sin autorización documentada |
| FM1 FIRMWARE LAB | no aplica; no orden ni agente |

## Iniciativas recientes y líneas de investigación

[Registro de alcance](FM1-UNIVERSE-INTAKE.md). STEPPA es transversal, no un nuevo ejecutor; BBL es investigación de Knowledge Radar pendiente de selección (PR #148). CONNECTION LAB y TD-3 PRACTICE quedan como proyectos de descubrimiento sin rama ni artefacto verificados. Las PR de STEPPA y BBL no se fusionan por esta revisión. DotJos sustituye a CodexJos dentro del guion STEPPA; no se amplían atribuciones.

Reconciliación v1.2: [CONNECTION LAB](docs/module-coordination/connection-lab.md), [TD-3 PRACTICE](docs/module-coordination/td3-practice.md) y [YouTube FM1 Radar](docs/module-coordination/youtube-radar.md) tienen fichas propias; las dos primeras no acreditan recuperación de producto. [Acta STEPPA](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/5933e8ca8dcaf0af4715b72295fb26fedb0fdb43/fm1-practice/knowledge-base/reports/STEPPA-S01-S04-CONTROL.md) y [cierre documental BBL](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/bf6477d6107f3d9f425fb6db2b6572092f10d67e/fm1-practice/knowledge-base/reports/BBL-RESEARCH-PHASE-07-PEDAGOGY-AND-CLOSURE-2026-12-08.md) son evidencias de sus responsables, no estados de ejecución ni autorizaciones nuevas. Los CI Knowledge Synchronizer de #142 y #148 fallan en la revisión consultada; no fusionar por esta reconciliación.

Reconciliación v1.3: MUSIC THEORY es producto independiente con CORE compartido localizado e integrado en KB (#179). Las relaciones nuevas son descriptivas; no amplían los destinos técnicos, las cuatro órdenes, ni certifican adopción en AgendaPR. Ver [acta de coordinación](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/186).

Reconciliación v1.4: FIRMWARE LAB se representa como iniciativa transversal, no proyecto técnico ni agente adicional. [Ficha de coordinación](docs/module-coordination/firmware-lab.md) y [F6 fijada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/5a5b54382163b94dba2a728ced1a909dc1eb7628/fm1-practice/knowledge-base/reports/FM1-FIRMWARE-LAB-F6-GUION-APROVECHAMIENTO-2026-12-08.md). Once relaciones conceptuales, sin nueva orden, autorización o integración efectiva. CONNECTION LAB dispone de entregables privados localizados; lectura binaria independiente pendiente en este consumidor. TD-3 continúa sin fuente localizada. Aplicar [FM1 CENTRAL ARCHIVE v1.4](FM1-CENTRAL-ARCHIVE.md) a todos los entregables, sin incorporar un protocolo de tráfico nuevo.

### Capa transversal FM1 NEXUS

[FM1 NEXUS — capa de interoperabilidad y validación](docs/module-coordination/fm1-nexus.md), clasificación aprobada por Javier el 24/12/2026. Candidata de software local documentada en el [registro de alcance](FM1-UNIVERSE-INTAKE.md). No es un nodo ejecutor, producto independiente ni destino CHO; no se modifican los 37 nodos, 26 proyectos y 87 relaciones de v1.8.0. La clasificación no acredita integración operativa ni admisión productiva.

## Consumo y mantenimiento: fuente única

- Todos los agentes y visores consultan la revisión integrada de main del JSON y fijan su SHA. Si no hay acceso, usan la última revisión verificada con aviso de obsolescencia; nunca completan aristas por inferencia. Las copias históricas y snapshots siguen identificados por su SHA.
- PROJECTS.json es descubrimiento; project-registry.json / module-registry.json de CHO siguen definiendo capacidades y destinos técnicos. El mapa descriptivo no los sustituye. Los IDs de aristas de AUTO-RESOLVED siguen validándose con el mapa histórico de protocolo en `fm1-dashboard-status`; no se altera su blob 6db7a7ba56d05515296082aa6ed5d05afc328c5c ni los acuses existentes.
- Dashboard, Agenda, AgendaPR y VisorPR leen topología descriptiva separada de estado/PR/paquetes. No crear un evento al descargar una arista. Mostrar hora UTC, fuente, revisión y estado desconocido si no hay evidencia. Los horarios publicados no son la configuración efectiva del planificador. La GUI original privada y las APK requieren sus propias modificaciones/pruebas/despliegues.
- Cada responsable mantiene documentación local y propone por PR cambios de identidad, alcance, relación y protocolo a esta referencia. CHOA verifica IDs, fuentes, duplicidades y relaciones; CHOCOR coordina dependencias reales sin activar tareas; mejora transversal revisa deriva en sus ciclos existentes. No crear un mapa alternativo, no reactivar pausados, ni cambiar frecuencias o permisos. Manager queda excluido por orden expresa del mantenimiento obligatorio.
- Las nuevas relaciones quedan como descriptivas o conceptuales hasta evidencia específica; solo se modifican rutas operativas mediante autorización y validación separadas. GitHub Actions y agentes externos son colaboradores, no nodos de producto. Dot: timbres; DotJav: precisión/separación/patrones; CodexJav: Windows/CUDA; Codex: implementación y pruebas.

## Límites de esta revisión

No se ha comprobado el planificador actual, la última ejecución de cada módulo, compilaciones ni hardware. El inventario de ramas es de descubrimiento y conserva antecedentes; los cambios semánticos necesitan PR. Este documento no modifica producto, GUI privada, telemetría, permisos ni estados. El nuevo JSON no reemplaza el esquema de telemetría histórica. Ver [AGENTS.md](AGENTS.md) y [FM1-DOCUMENTATION-STANDARD.md](FM1-DOCUMENTATION-STANDARD.md).

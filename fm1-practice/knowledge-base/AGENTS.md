# Instrucciones documentales locales — base central

Aplicar [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md), integrada en main por PR #95. Este archivo es la adaptación local de la directiva, no un nuevo agente, capa, catálogo o registro de tráfico. Conserva [responsabilidades](MODULE-RESPONSIBILITIES.md), [contrato](CONTRACT.md) y [protocolo autorizado](AUTO-RESOLVED.md).

La documentación se mantiene independientemente de los errores de producto. Validar Markdown, enlaces, evidencias y alcance; respetar protecciones de rama. No reparar PR de otros módulos para completar documentación. No modificar lotes históricos, índices, contratos, workflows, programación, permisos o estados operativos por esta adopción.

## Aplicación por función

| Función | Documentación vigente a conservar | Mantenimiento obligatorio |
|---|---|---|
| FM1 Radar | [Documentación Radar](radar/README.md), [Catálogo auxiliar](catalogue/README.md), [investigaciones](catalogue/INVESTIGATIONS.md), lotes | Describir finalidad, fuentes, fecha, revisión, firmware y hallazgo; registrar búsquedas fallidas y alternativa sin repetir consultas. Mantener historial de investigaciones. |
| FM1 Knowledge | [Documentación Knowledge](knowledge/README.md), [Responsabilidades](MODULE-RESPONSIBILITIES.md), [contrato](CONTRACT.md), lotes | Contrastar evidencias y variantes, registrar clasificación técnica/musical justificada, discrepancias, niveles de verificación y destinos. No equiparar descargas con utilidad ni afirmar integración privada. |
| Base central | [README](README.md), [contrato](CONTRACT.md), [CHO v2 cambios](CHO-V2-CHANGELOG.md) | Documentar esquemas, generadores, entradas/salidas, índices y huellas, versiones, conflictos, artefactos CI, errores/avisos y recuperación. Mantener lotes inmutables. |
| FM1 Emulator / QA | [Banco de pruebas](emulator/README.md) | Describir motor, entradas, adaptadores, límites, revisión/huellas, pruebas y resultados por nivel. Registrar fallos y reanudación; no equiparar prueba emulada con física. |
| CHOA | [Documentación CHOA](choa/README.md), [Arquitectura](CHO-V2-ARCHITECTURE.md), [informe](CHO-V2-TEST-REPORT.md), informes de auditoría | Registrar cada auditoría relevante con SHA, reglas, baseline y procedencia, findings, avisos, errores, informe/artefacto y limitaciones. |
| CHOCOR | [Documentación CHOCOR](chocor/README.md), [Guía](CHO-V2-USER-GUIDE.md), [esquemas](coordination/schemas/README.md) | Documentar solicitudes, dependencias, propuestas, IDs, estados, evidencia y criterio de cierre. No simular mensajes ni aceptar tareas sin autoridad. |
| AUTO-RESOLVED | [Guion maestro](AUTO-RESOLVED.md), [cierre técnico](reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md) | Versionar procedimiento, pruebas, fallos y adopción individual; distinguir fixtures, invocaciones manuales y ciclos ordinarios. No ampliar autorización. |
| FM1 WIFI | [Documentación WIFI](wifi/README.md), [Investigación original](batches/2026-11-29-connectivity-wifi-v0.1.0.json) | Documentar funciones previstas, fuentes/revisión, hipótesis, errores de investigación y validación pendiente. Es investigación no invasiva; mantener pausa y dirigir resultados a ANALIZER. |

Radar y Knowledge son dos funciones del mismo módulo Knowledge Radar; comparten tarea, conservan informes diferenciados. Orders/proposals son registros de coordinación/protocolo, no nuevos agentes.

Cada responsable mantiene README o sección equivalente, cambios, instrucciones, límites, roadmap, errores conocidos, pruebas e historial de ciclos. En módulos sin compilación registrar ejecución real con fecha UTC, revisión, entradas/salidas, referencias, PASS/FAIL/SKIPPED/NO ACREDITADO, errores y alternativas. No crear versiones ni informes ficticios. El trabajo inicial detallado se revisa por módulo, sin confundir esta adopción normativa con auditoría integral de cada manual.

No crear otra automatización, activar nodos pausados ni publicar datos privados.

## Ciclo permanente de conservación del conocimiento
Aplicar la sección 7 del [estándar común](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) en cada ejecución autorizada. Recuperar revisión y evidencia; detectar novedades, contradicciones, lagunas, referencias obsoletas y duplicados; mantener documentos propios; aportar conocimiento reutilizable por CONTRACT v2; comprobar y registrar en el informe habitual. Si no hay cambio, no-op justificado sin reescritura. Una fase terminada no cancela mantenimiento. No esperar una orden externa para una actuación documental propia autorizada.

Radar y Knowledge conservan evidencias diferenciadas; CHOA registra hallazgos de calidad con revisión y referencia; CHOCOR deriva dependencias reales a su propietario; la base central conserva lotes inmutables, fuentes y punteros canónicos. No ampliar esquema, destinos, permisos ni convertir cada log en un lote. No simular eventos, no reactivar WIFI o Agenda. Usar la tarea transversal existente para revisión incremental; no crear otra tarea. [Procedimiento local](DOCUMENTATION-MAINTENANCE.md).

## Fuente única de arquitectura — reconciliación 2026-12-07

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) · [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json). Consultar la revisión integrada de `main` y fijar SHA antes de representar o cambiar relaciones. El JSON es descriptivo y no confiere permisos, destinos CHO, órdenes ni estado operativo. Las copias históricas conservan su SHA; si falla la lectura, señalar última versión verificada como obsoleta. No reactivar módulos, variar horarios ni simular paquetes. El mapa de validación de AUTO-RESOLVED y los acuses históricos se conservan sin cambios.

## Coordinación de iniciativas recientes — FM1 UNIVERSE v1.2

Consultar las fichas descriptivas vigentes de [CONNECTION LAB](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/connection-lab.md), [TD-3 PRACTICE](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/td3-practice.md) y [YouTube FM1 Radar](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/docs/module-coordination/youtube-radar.md) antes de recibir o solicitar evidencia relacionada. YouTube Radar comparte productor Knowledge Radar; conservar su inventario acumulativo existente, incluida la revisión documental abierta más reciente. CONNECTION LAB y TD-3 PRACTICE tienen documentación de alcance, no código de producto localizado. STEPPA es iniciativa transversal y BBL investigación pendiente de selección: consultar [registro de alcance](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE-INTAKE.md) y los responsables de las entregas. No crear destinos técnicos, órdenes, duplicados ni acuses a partir de las relaciones descriptivas. Mantener el contrato y el registro técnico actuales; no fusionar PR de otros responsables por esta reconciliación.

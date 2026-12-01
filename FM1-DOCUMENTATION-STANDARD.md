# FM1 DOCUMENTATION STANDARD v1.0

**Directiva obligatoria del ecosistema MWAVE-FM1 · 2026-12-01**

## 1. Propósito y alcance

Normalizar y mantener la documentación de todos los módulos y componentes, activos, pausados o en investigación. No es un módulo nuevo, una automatización, una capa de coordinación ni un encargo de corregir errores de producto. Cada responsable mantiene la documentación de su propio alcance, independientemente de AUTO-RESOLVED. Esta directiva no incorpora AUTO-RESOLVED a nodos no autorizados, no amplía permisos, no cambia frecuencias, no reactiva proyectos ni autoriza publicaciones o pruebas físicas.

La portada de main es el punto de descubrimiento; los documentos técnicos y registros de ejecución pertenecen a la rama y directorio del módulo. Leer AGENTS.md, PROJECTS.json y las instrucciones locales. Para la base de conocimiento rige además CONTRACT v2 y MODULE-RESPONSIBILITIES.md de docs/fm1-practice.

## 2. Documentación profesional mínima

Reutilizar documentos equivalentes. No crear archivos vacíos ni duplicar fuentes canónicas.

| Documento o sección equivalente | Contenido |
|---|---|
| README.md | Finalidad, estado, funciones principales, características, requisitos, inicio rápido, navegación, enlaces de evidencia y límites. |
| CHANGELOG.md | Cambios por versión/revisión y Unreleased; añadido, cambiado, corregido, retirado, seguridad según corresponda. |
| ROADMAP.md | Objetivos, criterios verificables, pendientes; sin plazos o porcentajes inventados. |
| KNOWN_ISSUES.md | Síntoma, entorno, versión, impacto, evidencia, causa confirmada o hipótesis, seguimiento, estado. |
| Arquitectura / interfaces | Componentes, flujos, entradas/salidas, dependencias, permisos, relación con otros nodos. |
| Instalación / manual / operación | Pasos reproducibles y requisitos; adaptar a una aplicación, investigador, auditor o coordinador. |
| Compilación / ejecución y pruebas | Comandos reales, requisitos, CI, criterios de aceptación y límites. Para nodos no compilables documentar ciclos de investigación, auditoría o coordinación. |
| Historial de compilaciones/entregas/ciclos | Registro cronológico, incluidos intentos fallidos y no-op relevantes, con identificador de versión o revisión y evidencias. |
| Seguridad y atribuciones | Protección de datos, licencias, límites de hardware/firmware, autoridad propia. |
| Mantenimiento | Referencia a esta directiva, responsabilidades locales y AUTO-RESOLVED solo si está autorizado. |

## 3. Registro de cada ejecución relevante

Usar UTC y un identificador inequívoco; conservar intentos fallidos. Un CI verde no acredita una APK si el ensamblado fue omitido. Un commit de documentación no crea una versión de producto. La firma de un runner puede diferir entre APK del mismo versionCode.

Plantilla (adaptar al tipo de módulo):

~~~markdown
# Módulo — versión / revisión / intento
Fecha UTC; rama; fuente/checkout SHA; PR; run/job o referencia de evidencia.
## Cambios realizados
Añadido / cambiado / corregido / retirado / seguridad (según corresponda).
## Resultados
Artefacto real, versión, hash y certificado si se verificaron.
Pruebas: PASS / FAIL / SKIPPED / NO ACREDITADO; justificar las omitidas.
## Errores
Mensaje exacto sanitizado, etapa, entorno, causa confirmada o hipótesis,
impacto, enlace a issue/log, condición de reintento.
## Seguimiento
Corrección existente y prueba si la hay; responsable del siguiente paso.
## Límites
Evidencia documental, fixture, emulador, prueba física o no disponible.
~~~

En investigación registrar URL, autor, revisión, fecha, afirmación, tipo de evidencia y limitación; no confundir popularidad con adecuación musical. En auditoría registrar revisión, reglas, hallazgos, avisos y baseline. En coordinación registrar IDs y evidencias de estados reales, no conversaciones simuladas. Para ZIP privados guardar solo metadatos sanitizados que puedan publicarse; nunca el maestro ni recursos protegidos.

## 4. Separación de responsabilidades y validación documental

- El trabajo de normalización consiste en revisar fuentes, escribir documentación, comprobar Markdown, enlaces, referencias, coherencia, historial y alcance del diff. No consiste en reparar errores de código, firmware, GUI, workflows ni resolver PR de producto ajenas.
- Un fallo de producto no bloquea la **preparación ni la revisión documental**. Registrar el CI existente y el error sin cambiarlo; la resolución pertenece al responsable técnico en su desarrollo normal.
- Abrir o reutilizar PR documentales separadas, con cambios limitados al módulo. Verificar el SHA, el diff, los enlaces y los checks documentales aplicables; respetar protecciones de rama. Si una protección exige un CI de producto fallido, registrar documentación validada pendiente de integración y pasar al siguiente módulo. No desactivar checks, falsear estados, forzar fusiones ni modificar workflows para eludirlos.
- Si no se ejecuta CI por filtros de ruta, registrar NO EJECUTADO y aportar comprobación documental independiente; no afirmar CI verde. No crear compilaciones ni versiones solo por actualizar textos.
- No fusionar código de producto a main; main recibe únicamente portada, inventario y reglas transversales mediante PR documental. No publicar releases, ZIP privados, secretos ni pruebas no autorizadas.
- Los errores se registran en el historial/KNOWN_ISSUES y se enlaza la issue existente cuando corresponde. No abrir incidencias duplicadas ni cerrar errores por éxito de documentación.

## 5. Aplicación obligatoria por nodo

| Nodo/componente | Entrada canónica (rama/ruta) | Evidencia propia que debe mantener |
|---|---|---|
| FM1 SCREEN | feat/fm1-screen-android / fm1-screen/ | LCD, transportes, versiones APK, GUI, móvil/tablet, límites físicos y resultados de ANALIZER. |
| FM1 ANALIZER | feat/fm1-analizer-android / fm1-analizer/ | Protocolos, compatibilidad por firmware/versión, RX ONLY, importador, informes de ensayo, APK y evidencia física separada. |
| FM1 PRACTICE | docs/fm1-practice / fm1-practice/ | Entregas privadas HTML/ZIP, maestro e índice, cambios didácticos, pruebas offline, audio, dispositivos. |
| FM1 Radar | docs/fm1-practice / fm1-practice/knowledge-base/ | Fuentes localizadas, fecha/revisión, hallazgos, búsquedas fallidas y alternativas; función de Knowledge Radar. |
| FM1 Knowledge | misma base central | Contraste, variantes, clasificación técnica/musical justificada, discrepancias y destinos; función de Knowledge Radar. |
| Base central | misma base central | Contrato, lotes inmutables, índices, huellas, conflictos, artefactos, cambios de esquema y auditoría. |
| FM1 Emulator / QA | misma base central / emulator/ | Motor/revisión, firmware, fixtures, resultados por entorno, reanudación, cobertura y exclusión de pruebas físicas. |
| CHOA | misma base central | Auditoría, reglas, baseline, findings, avisos, pruebas y referencias de handoff. |
| CHOCOR | misma base central / coordination/ | Solicitudes, dependencias, tareas, IDs, estados, propuestas, evidencia de aceptación, límites de coordinación. |
| AUTO-RESOLVED | misma base central / AUTO-RESOLVED.md | Guion versionado, pruebas y adopción individual; protocolo, no un nodo ni nuevo permiso. |
| Agenda / Dashboard | fm1-dashboard-status / dashboard/ y entrada de implementación que se compruebe | GUI, topología, esquema de estado, cambios y pruebas de rendimiento; observador, no ejecutor. |
| FM1 WIFI | fm1-wifi-connectivity-20261129 / lote documentado PR #40; base central | Investigación no invasiva, evidencias por SDK/protocolo, hipótesis, límites y pruebas no realizadas; no reactivar. |
| FM1 Manager | feat/android-fm1-manager-to-usb / android/ | Gestión Android, flujo USB, requisitos, artefactos, versiones, seguridad y limitaciones. |
| FM1 Zero W | zero-w-android / zero-w-android/ | Imagen/APK, preparación SD, AP, primer arranque, diagnóstico y validación física. |
| FM1 Multiboot OS | feat/fm1-autonomous-flash-multiboot-5x2r / README.md | Fases de ingeniería, requisitos, evidencia de RAM/USB, riesgos, pruebas y límites de hardware. |

Radar y Knowledge son dos funciones de FM1 Knowledge Radar; comparten tarea programada, pero tienen registros diferenciados. CHOA/CHOCOR comparten infraestructura sin perder funciones. Orders y proposals son registros de coordinación/protocolo, no nuevos agentes. Nuevos módulos adoptarán esta directiva cuando se registren en el inventario; verificar su rama real antes de actuar.

## 6. Implantación y mantenimiento

Cada nodo registra una referencia local a la directiva y mantiene los documentos mínimos adaptados a su función. El responsable verifica cambios y evidencias en el ciclo habitual, incluso si hay un bloqueo de desarrollo. Los nodos pausados mantienen documentación existente; no se reanudan para aplicar esta regla. No crear tareas programadas adicionales.

Separar los estados de implantación:
- **Directiva vigente**: regla común aprobada y accesible desde AGENTS.md.
- **Adaptada**: aplicación local documentada y, cuando existe, instrucción de tarea comprobada.
- **Documentación validada**: contenido y enlaces revisados, diff de alcance correcto.
- **Integrada**: cambios fusionados a la rama documental/producto correspondiente.
- **Pendiente**: falta evidencia concreta, se registra el bloqueo sin detener la normalización de otros nodos.

Mantener un informe por módulo, indicando alcance, archivos, validación, referencias, limitaciones y siguiente módulo. No declarar 15/15 documentación completada por el mero hecho de publicar esta directiva.

Referencias: [GitHub README](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) · [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · [Diátaxis](https://diataxis.fr/).
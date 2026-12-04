# FM1 DOCUMENTATION STANDARD v1.0

**Directiva obligatoria del ecosistema MWAVE-FM1 · 2026-12-01**

## 1. Propósito y alcance

Normalizar y mantener la documentación de todos los módulos y componentes incluidos en el alcance, activos, pausados o en investigación. **Excepción expresa del propietario (2026-12-01): FM1 Manager To USB queda excluido de la implantación y del mantenimiento documental obligatorio hasta nueva orden.** Conservar su código, documentación e historial existentes; no reactivar el proyecto ni dedicarle ciclos de revisión o normalización. No es un módulo nuevo, una automatización, una capa de coordinación ni un encargo de corregir errores de producto. Cada responsable mantiene la documentación de su propio alcance, independientemente de AUTO-RESOLVED. Esta directiva no incorpora AUTO-RESOLVED a nodos no autorizados, no amplía permisos, no cambia frecuencias, no reactiva proyectos ni autoriza publicaciones o pruebas físicas.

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
| FM1 Manager | feat/android-fm1-manager-to-usb / android/ | **Excluido por orden del propietario.** Gestor histórico de catálogo y preparación microSD desde Android; conservar referencias existentes, sin mantenimiento obligatorio. |
| FM1 Zero W | zero-w-android / zero-w-android/ | Imagen/APK, preparación SD, AP, primer arranque, diagnóstico y validación física. |
| FM1 Multiboot OS | feat/fm1-autonomous-flash-multiboot-5x2r / README.md | Fases de ingeniería, requisitos, evidencia de RAM/USB, riesgos, pruebas y límites de hardware. |

Radar y Knowledge son dos funciones de FM1 Knowledge Radar; comparten tarea programada, pero tienen registros diferenciados. CHOA/CHOCOR comparten infraestructura sin perder funciones. Orders y proposals son registros de coordinación/protocolo, no nuevos agentes. Nuevos módulos adoptarán esta directiva cuando se registren en el inventario; verificar su rama real antes de actuar.

## 6. Implantación y mantenimiento

Cada nodo incluido en el alcance registra una referencia local a la directiva y mantiene los documentos mínimos adaptados a su función. El responsable verifica cambios y evidencias en el ciclo habitual, incluso si hay un bloqueo de desarrollo. Los nodos pausados mantienen documentación existente; no se reanudan para aplicar esta regla. No crear tareas programadas adicionales.

Separar los estados de implantación:
- **Directiva vigente**: regla común aprobada y accesible desde AGENTS.md.
- **Adaptada**: aplicación local documentada y, cuando existe, instrucción de tarea comprobada.
- **Documentación validada**: contenido y enlaces revisados, diff de alcance correcto.
- **Integrada**: cambios fusionados a la rama documental/producto correspondiente.
- **Pendiente**: falta evidencia concreta, se registra el bloqueo sin detener la normalización de otros nodos.

Mantener un informe por módulo, indicando alcance, archivos, validación, referencias, limitaciones y siguiente módulo. No declarar 15/15 documentación completada por el mero hecho de publicar esta directiva.

## 7. Mantenimiento permanente — corazón documental del universo FM1

La base central conserva la memoria verificable del ecosistema; esta directiva mantiene esa memoria viva. La implantación inicial puede cerrarse por módulo, pero **la obligación de mantenimiento no termina** al finalizar un producto, una fase, una PR o la certificación de AUTO-RESOLVED. No equivale a ejecución ininterrumpida: se cumple dentro de las invocaciones y frecuencias existentes y de los cambios autorizados. No crear un agente o una tarea nueva.

### Ciclo obligatorio en cada ejecución autorizada
1. **Recuperar:** leer la documentación canónica, última revisión, cambios, PR/CI, informes y conocimiento disponible. Comparar lo documentado con lo realmente observado; comprobar fuentes, versiones y referencias afectadas.
2. **Detectar:** identificar novedades útiles, errores, resoluciones, contradicciones, lagunas, referencias obsoletas, registros duplicados y pruebas que falten. Clasificar hallazgos por impacto, propietario y evidencia. Separar hechos de hipótesis.
3. **Mantener:** actualizar los documentos propios afectados y preservar historia. Si no hay avance técnico, revisar una carencia documental independiente que pueda resolverse sin cambiar código de producto. Si no hay novedades ni carencia comprobable, registrar no-op en el informe ordinario; no crear commits, PR, versiones ni informes redundantes.
4. **Compartir:** si el hallazgo es conocimiento reutilizable por otros módulos, consultar primero la base central y aportar únicamente lo nuevo o lo corregido mediante lote conforme a CONTRACT v2, con identidad, módulo, destinos, procedencia, verificación y estado de integración. Para documentación de producto conservar una referencia al documento, commit o PR canónico; no duplicar manuales o logs en la base ni introducirlos en índices de producto sin pertinencia y destino autorizado.
5. **Comprobar:** validar alcance, enlaces, coherencia, SHA y evidencia; conservar el error original y enlazar su resolución cuando exista. Si falta acceso o falla una validación, registrar motivo, referencia y condición de reintento; avanzar en otro trabajo documental posible. No arreglar errores de producto como condición de normalización.
6. **Cerrar el ciclo, no la obligación:** consignar en el informe ordinario revisión inspeccionada, documentos actualizados o motivo no-op, aporte a la base o motivo de no aplicabilidad, evidencia, pendientes y próxima prioridad. Revisar de nuevo en el siguiente turno autorizado; no desactivar una tarea por haber completado la implantación inicial.

### Responsabilidad permanente
- Cada módulo conserva autoridad sobre sus documentos, cambios y resultados. No necesita aprobación de otro agente para mantenimiento propio autorizado.
- La base central conserva aportaciones conforme al contrato y los enlaces a fuentes canónicas; no es una segunda copia de todos los repositorios.
- Radar busca fuentes, Knowledge contrasta y clasifica; CHOA verifica calidad, coherencia, destinos, duplicidades y referencias disponibles; CHOCOR coordina únicamente dependencias reales y las deriva al responsable. Los workflows deterministas conservan su alcance actual; no se presume que comprueban automáticamente toda la documentación externa.
- La tarea existente de mejora transversal revisa documentación de los nodos incluidos (excepto Manager) en sus ciclos ordinarios, sin sustituir el desarrollo de los módulos. Un cierre de fase no cancela esta función permanente. Revisar cobertura por nodos de forma incremental, priorizar hallazgos reales, informar cambios y bloqueos y evitar reescritura sin novedades.
- Agenda sigue siendo observador. WIFI, Agenda y cualquier otro nodo pausado conservan su estado; se puede revisar su documentación ya publicada desde una tarea autorizada sin reactivar su ejecución. No modificar estado operativo, hardware, firmware, permisos, frecuencia o alcance de AUTO-RESOLVED.

### Evidencia de mantenimiento
En el informe habitual incluir un bloque breve: nodo, fecha UTC, revisión inspeccionada, referencias revisadas, resultado (actualizado / sin cambios justificado / pendiente / bloqueado), cambios y evidencia, conocimiento reutilizable (lote/ref o no aplica), pendientes y siguiente revisión. No crear otro registro de tráfico ni una base paralela. La adopción se acredita con instrucciones y documentos integrados; la operación permanente se acredita por ciclos ordinarios observados, no por promesas ni por una prueba de fixture.


Referencias: [GitHub README](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) · [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · [Diátaxis](https://diataxis.fr/).

## Directiva transversal de idioma — 2026-12-04

Por orden del propietario, toda documentación elaborada para consulta del usuario y uso por el universo MWAVE-FM1 debe estar en castellano: manuales, tutoriales, apuntes, transcripciones elaboradas, fichas, glosarios, informes, auditorías y explicaciones. El idioma original de vídeos, subtítulos, artículos, manuales y demás fuentes es indiferente: investigar en cualquier idioma y traducir el resultado, sin excluir fuentes. Inglés solo como excepción provisional si no es posible una traducción fiable; registrar el fragmento y mantener pendiente su normalización. Conservar nombres propios, identificadores, código, comandos, mensajes exactos de error y etiquetas originales de controles cuando sean necesarios, con explicación en castellano. No traducir claves de esquema, protocolos ni interfaces de software. Preservar procedencia, versión, enlace y limitaciones; no inventar contenido ni confundir traducción con validación. Revisar la documentación existente de forma incremental durante las ejecuciones ya autorizadas, sin reactivar pausados, cambiar frecuencias, ampliar permisos ni iniciar trabajos en Manager excluido. Aplicable a todos los módulos, nuevos y existentes, incluidos MUSIC ANALIZER, LINK, Agenda/AgendaPR, CHOA, CHOCOR y agentes colaboradores; Manager conserva su excepción de mantenimiento, pero cualquier documentación futura autorizada sigue esta regla lingüística. CHOA debe distinguir cumplimiento documental de traducción pendiente; CHOCOR comunicar la regla mediante los registros existentes sin simular acuses de recibo.

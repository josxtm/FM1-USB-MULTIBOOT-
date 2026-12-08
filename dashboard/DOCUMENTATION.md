# Agenda / Dashboard — documentación del módulo

**Revisión documental:** 1.2 · **Revisado:** 2026-12-01 UTC · **Estado:** guía operativa integrada (PR #102), mantenimiento permanente.  
**Directiva:** [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md).  
**Adopción inicial:** [PR #100](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/100), fusionada el 2026-12-01 a `fm1-dashboard-status`. La normalización detallada se integró mediante [PR #102](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/102), fusión `b8e850e0f6bfbc0cbde158efb446a4718413801c`, comprobada en el historial de la rama. Esta revisión es solo documental; no es una versión nueva de la aplicación.

## 1. Finalidad, estado y límites

Agenda/Dashboard supervisa y presenta estados publicados, horarios declarados, relaciones entre módulos y metadatos de PR. **Es un visor de seguimiento**: no ejecuta las tareas de los módulos, no envía órdenes, no cambia repositorios ni administra sus programaciones.

La última evidencia disponible en la rama es [status/agenda.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/data/status/agenda.json), con `updated_at: 2026-12-01T00:40:46Z` y estado `in_progress`. Ese JSON es una declaración de seguimiento, no una prueba de que Agenda haya ejecutado una tarea en esa fecha. La orden del propietario de mantener pausada Agenda sigue siendo el límite operativo; los datos desactualizados descritos en [incidencias conocidas](#7-incidencias-conocidas) no la reactivan.

### Contraste documental del 01-12-2026
En la revisión de datos `69d17fb337e5cb83fa1d865604352f4ea8f3e6dd`, el blob de horarios `2e93bfe3dc9ac9e09f32fe5c6d1ae6a434b1b608` mantiene la fecha 29-11 15:03:53 UTC. La consulta de configuración de tareas confirma Agenda deshabilitada (intervalo configurado de 6 horas) y WIFI deshabilitado; el snapshot todavía declara ambos enabled. SCREEN está habilitado en el planificador, pero no figura entre las cinco acciones de esa instantánea. Estos datos amplían AGENDA-DOC-001: el horario publicado no refleja íntegramente el estado efectivo. No se modifican horarios ni datos de seguimiento. El blob de topología `6db7a7ba56d05515296082aa6ed5d05afc328c5c` conserva 16 nodos y 23 conexiones; no equivale al número de nodos renderizados hoy. La evidencia de UI de §5 sigue siendo histórica; no se ha repetido una prueba del sitio ni de móvil físico.

## 2. Funciones y características

- Resume el estado publicado de ANALIZER, Knowledge Radar, Agenda, PRACTICE y WIFI; indica etapa, resumen, evidencias, bloqueos y siguiente paso cuando existen en el registro.
- Presenta las ejecuciones declaradas en una tira horaria y recalcula la próxima hora a partir del inicio e intervalo guardados. La cuenta atrás es un cálculo visual, no confirma un workflow.
- Filtra módulos y muestra seguimientos prioritarios y cambios desde la consulta anterior.
- Representa la topología declarada y las relaciones de PR. El grafo actual tiene 15 nodos visibles en la interfaz; la instantánea de topología contiene 16 nodos y 23 conexiones, y conserva `status: proposed`. Una arista expresa una relación documentada, no transporte operativo.
- Consulta metadatos de hasta 100 PR recientes mediante el endpoint público de GitHub, permite seleccionar una PR y resaltar su ruta, y conserva una caché local para recuperación visual.
- Muestra el registro estático de coordinación empaquetado con el sitio y puede mostrar señales de AUTO-RESOLVED que encuentra en los registros de estado. Estas representaciones no envían ni ejecutan paquetes.
- Permite tema claro/oscuro y guardar selección/posición/ajustes del grafo en el almacenamiento local del navegador.

## 3. Arquitectura e interfaces

La interfaz publicada se mantiene como un sitio estático privado de FM1; la rama pública `fm1-dashboard-status` mantiene las instantáneas de estado y topología, no el código de la interfaz. La página desplegada está disponible en [FM1 · Panel de módulos](https://fm1-module-dashboard.honedlapis5.chatgpt.site/).

| Entrada | Contenido que consume la interfaz | Límite |
|---|---|---|
| [`dashboard/data/schedules.json`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/data/schedules.json) | `timezone`, `updated_at`, `refresh_policy` y `actions[]` con `key`, `title`, `frequency`, `minute`, `enabled`, `modules`, `start_at` e `interval_hours`. | Horario publicado; no prueba de ejecución ni estado del planificador real. |
| [`dashboard/data/status/*.json`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/fm1-dashboard-status/dashboard/data/status) | Por registro: `schema`, `key`, `project`, `module`, `status`, `stage`, `updated_at`, `summary`, `evidence[]`, `blockers[]`, `next_step`, `links[]` y `progress`. | El estado no sustituye logs, CI ni pruebas físicas. La interfaz solicita cinco claves; las claves ausentes o fallidas quedan sin datos. |
| [`dashboard/data/god-mode-topology.json`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/data/god-mode-topology.json) | `schema`, `protocol`, `status`, `source`, `nodes[]`, `edges[]`, `consolidation`, `telemetry` y `note`. | `proposed`; sus conexiones no acreditan un canal operativo. |
| GitHub REST API, `GET /repos/josxtm/FM1-USB-MULTIBOOT-/pulls?state=all&per_page=100&sort=updated&direction=desc` | Metadatos públicos de PR; refresco periódico, botón manual y caché del navegador. | Lectura pública, limitada a la primera página de 100; no crea, comenta, fusiona ni modifica PR. |
| `coordination-events.json` | Fuente estática incluida con la versión publicada del sitio: workflow, auditoría, traspaso, coordinación, eventos y referencias. | Registro empaquetado; no es telemetría en tiempo real. |

El flujo es: cargar datos públicos al abrir o solicitar actualización → validar cada respuesta HTTP/JSON → renderizar estado o indicar fallo → permitir consulta del grafo/PR. Los registros de estado se descargan sin caché HTTP; la caché local de PR sirve como respaldo visual. Las posiciones y preferencias del grafo solo se guardan en el navegador del usuario.

## 4. Instalación, operación y requisitos

1. Abrir [FM1 · Panel de módulos](https://fm1-module-dashboard.honedlapis5.chatgpt.site/) en un navegador moderno con acceso a Internet.
2. Esperar a que termine la consulta. Revisar la hora de consulta y el origen mostrado; “datos recibidos” indica una respuesta, no una validación independiente de su contenido.
3. Usar **Actualizar** para volver a consultar estados y horarios. El mapa de PR tiene su propio control de actualización.
4. Filtrar o seleccionar nodos; al seleccionar un paquete de PR se muestra su ficha y se enfatiza el recorrido que la interfaz deduce de sus metadatos.
5. Usar pantalla completa cuando haga falta. Las posiciones/selecciones locales pueden restablecerse desde los controles del mapa.

Se necesita JavaScript, acceso a GitHub Raw y GitHub REST, y almacenamiento local del navegador para conservar preferencias. Sin red, los estados no se actualizan; la caché de PR puede permitir mostrar datos anteriores. No se ofrece funcionamiento offline certificado.

## 5. Compilación, ejecución y criterios de aceptación

La rama `fm1-dashboard-status` contiene documentación y datos, no el código de la interfaz ni un sistema de compilación. **No hay comando de build reproducible desde esa rama**; la publicación se gestiona desde el Site privado. No se deben inventar compilaciones a partir de una PR documental.

Criterios documentales y de revisión:

- JSON de entrada válido y enlace a su fuente; errores HTTP o datos ausentes se presentan como fallo/desconocido, nunca como estado correcto.
- Ningún control de lectura debe producir órdenes, escrituras o cambios de programación.
- El mapa debe dejar accesibles sus nodos y las fichas de PR; el menú de controles no debe cubrir el área dibujada.
- Las pruebas de layout y fluidez se registran por viewport y entorno. Una revisión de navegador no equivale a prueba en móvil físico.
- Validar Markdown, destinos de enlaces y alcance del diff antes de integrar documentación.

**Ejecución documentada de la interfaz:** revisión manual de navegador del despliegue cuyo código fuente es `adc571e719b9038c0d4f2888d1967aa7dd295206` (2026-12-01). Se observaron 93 PR cargadas, 15 nodos visibles y 8 paquetes; seleccionar PR #94 resaltó su paquete y abrió la ficha. En esa versión se quitó el aro rojo, se dejó la barra fuera del área gráfica y se sustituyó el movimiento por fotograma JavaScript por animación SVG nativa. Resultado de esta revisión de interacción: **PASS** para los elementos observados. **NO ACREDITADO:** medición de fluidez en dispositivo móvil físico, pruebas offline y una compilación reproducible desde la rama GitHub de datos.

**Estado de CI documental:** el commit de fusión de PR #100 es `1ff68711a9131a98eaf67c3612ab443cf627cb8a`. La consulta de estados combinados no devolvió checks asociados; queda como **NO ACREDITADO**, no como CI verde. No se ejecutó una compilación de producto para esa PR.

## 6. Historial de cambios y entregas

### 2026-12-01 — mantenimiento documental 1.2

- Confirmada la fusión de PR #102 y su presencia en el historial de la rama. La consulta de workflows por head de esa PR no devolvió ejecuciones: CI NO ACREDITADO, no PASS.
- Contrastados los blobs de horarios, estado de Agenda y topología con la configuración de tareas consultada. Persiste la divergencia de horarios; no se corrigen datos ni se reactivan tareas.
- Se conserva el documento canónico único, sin nuevos manuales duplicados. No se verifica nuevamente el despliegue privado, ni se genera una versión de producto.

### Unreleased — documentación

- **Añadido:** guía funcional, operación, arquitectura, entradas, límites, incidencias, plan de mantenimiento y registro de evidencia para Agenda.
- **Añadido:** discrepancia entre la orden de pausa y la instantánea de horarios, sin modificar esos datos.
- **No cambiado:** código, datos JSON, topología, workflows, programación, permisos o AUTO-RESOLVED.

### 2026-12-01 — revisión de visor publicada

- **Revisión:** Site source `adc571e719b9038c0d4f2888d1967aa7dd295206`; despliegue en [FM1 · Panel de módulos](https://fm1-module-dashboard.honedlapis5.chatgpt.site/).
- **Cambios de interfaz:** eliminado el aro rojo animado; controles colocados en una columna propia anclada; animación de paquetes gestionada por SVG para reducir trabajo por fotograma en JavaScript.
- **Verificación:** conteos y selección de PR #94 indicados en §5. No se midió el rendimiento en móvil físico.

### 2026-12-01 — adopción inicial del estándar

- [PR #100](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/100), fusionada a `fm1-dashboard-status` a las 03:00:28Z; merge commit `1ff68711a9131a98eaf67c3612ab443cf627cb8a`.
- Alcance: `dashboard/DOCUMENTATION.md` únicamente. No cambió producto ni programación.

## 7. Incidencias conocidas

| ID | Síntoma y evidencia | Estado / impacto | Seguimiento |
|---|---|---|---|
| AGENDA-DOC-001 | [`schedules.json`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/data/schedules.json) declara Agenda `enabled: true`, cada 6 horas y fue actualizado el 2026-11-29T15:03:53Z. La orden posterior del propietario mantiene Agenda general pausada. | Abierta. La tarjeta puede mostrar una ejecución que ya no representa el estado autorizado. Es probable que el snapshot esté desactualizado; la causa concreta no se ha verificado. | No cambiar la programación ni reactivar Agenda. Cuando el propietario autorice reanudar, reconciliar primero el registro con la fuente real de programación y publicar evidencia verificable. |
| AGENDA-DOC-002 | [`status/agenda.json`](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/fm1-dashboard-status/dashboard/data/status/agenda.json) mantiene `in_progress` con fecha 2026-12-01T00:40:46Z, pero no aporta run ID ni log propio de una ejecución de Agenda. | Abierta. El resumen no basta para atribuir una ejecución nueva ni para calcular progreso; el JSON fija `progress.quality: not_applicable`. | Mantenerlo como estado declarado hasta que exista una fuente de ejecución enlazable. No inventar porcentaje ni run. |
| AGENDA-DOC-003 | El estado sólo se publica para algunos módulos aunque la topología tenga más nodos. | Abierta. Un módulo sin archivo/consulta válida debe mostrarse como no disponible/desconocido, no como completado. | Registrar fuente y hora por nodo; extender cobertura solo con estados publicados y evidencia. |
| AGENDA-DOC-004 | El mapa de topología indica `status: proposed`; la telemetría de su propio esquema limita la animación a eventos observados. | Abierta por diseño. Las líneas del mapa no prueban transporte real. | No representar una orden como enviada/recibida/completada sin evento con ID y evidencia verificable. |

No hay en esta documentación un error de producto reproducido pendiente de reparación. Si aparece uno, se conserva el síntoma, entorno, versión y enlace al log/issue; su corrección corresponde a la tarea técnica separada.

## 8. Hoja de ruta documental

1. **Pendiente:** corregir snapshots de horario y estado solo tras autorización del propietario y lectura de la fuente operativa vigente.
2. **Pendiente:** conservar por ciclo los IDs de ejecución, job y artefacto cuando los datos de origen los publiquen.
3. **Pendiente:** añadir verificación de diseño en móvil/tablet, indicando tamaño de viewport y dispositivo; medir rendimiento antes de afirmar fluidez.
4. **Pendiente:** exponer estados faltantes de nodos solo cuando exista una fuente canónica con formato y responsable definidos.
5. **Hecho:** mantener separadas topología propuesta, telemetría observada y PR reales en el mapa.

No se fijan porcentajes ni fechas de entrega: Agenda es seguimiento y no tiene hitos de producto acreditados en esta fuente.

## 9. Seguridad, autoridad y mantenimiento

- La página consulta información pública y datos estáticos del repositorio. La API de PR se usa en lectura; no se envían órdenes o escrituras.
- No guardar credenciales, tokens, datos privados ni contenido de paquetes en estados públicos. La caché de preferencias y PR es local al navegador.
- La documentación y el visor no autorizan cambiar frecuencias, activar módulos pausados, modificar ramas de producto ni incorporar AUTO-RESOLVED en nodos no autorizados.
- Aplicar el [mantenimiento permanente de la base central](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/DOCUMENTATION-MAINTENANCE.md) desde las actuaciones autorizadas, aunque Agenda permanezca pausada. Actualizar este documento cuando cambie el esquema, fuente, UI, flujo de publicación, prueba relevante o límite de autoridad; no generar commits por no-op. Fechar cada registro en UTC y separar evidencia de hipótesis.
- Mantener `dashboard/DOCUMENTATION.md` como fuente operativa canónica; no crear manuales duplicados mientras este documento cubra el alcance.

## Referencias

- [AGENTS.md — reglas del ecosistema](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/AGENTS.md)
- [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md)
- [MODULE-RESPONSIBILITIES.md — base central](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/MODULE-RESPONSIBILITIES.md)
- [PR #100 — adopción inicial de Agenda](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/100)
- [Datos de Agenda y nodos](https://github.com/josxtm/FM1-USB-MULTIBOOT-/tree/fm1-dashboard-status/dashboard/data)

## Reconciliación de topología descriptiva — 2026-12-07

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) · [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json). El mapa inicial de 16 elementos/23 aristas descrito arriba es histórico y operativo para validar el protocolo, no un inventario completo de productos. El contrato de consumo está en [data/universe-source.json](data/universe-source.json). Los 24 elementos y 32 relaciones de v1.0 son descriptivos, no paquetes ni pruebas de transporte. La interfaz privada debe consumir la revisión integrada de main, validar IDs, conservar posiciones/colores por ID y separar estado/telemetría del mapa. Mantener el último mapa verificado solo con etiqueta de obsolescencia y SHA si falla la consulta. AgendaPR y cualquier otro visor usan la misma fuente; no duplicar el JSON. Esta revisión no cambia GUI privada, horarios, productores, estados ni rutas de órdenes; no acredita el despliegue. La implementación/validación del renderer original es una tarea de su propio circuito privado.

## Cierre de adaptación privada — 2026-12-08

La revisión de arquitectura vigente es FM1 UNIVERSE v1.2.0 (28 elementos / 47 relaciones, no recuentos fijos de ejecución). Las cifras v1.0 anteriores son históricas. El lector #162 se integró en los HTML originales de Agenda y AgendaPR, conservando vista histórica identificada, preferencias y renderer. Las versiones privadas candidatas v26 y 0.1.4-alpha se ensayaron en Chromium con proyección v1.2 y red/almacenamiento simulados: 28/47, 15 históricos, vuelta al maestro, YouTube Radar presente, 18 comprobaciones dirigidas de vigencia por visor, 0 errores JS en ensayo final. No equivale a Site desplegado ni WebView físico. Se preservan v24, v25 y revisiones 0.1.2/0.1.3.

AGENDA-DOC-001: discrepancia de horarios confirmada frente a configuración real. [PR #174](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/174) integrada, snapshot observado 2026-12-08 09:46:44 UTC, dos tareas activas y siete pausadas, caducidad 24 h. No se modificó ninguna automatización. El dato es una instantánea, no ejecución, no extrapolar horarios vencidos ni inventar cuenta atrás de horarios flexibles. Clientes candidatos v26/0.1.4 marcan fallo o caducidad, separan marcador de reloj manual de tarea activa, no infieren AUTO-RESOLVED por in_progress y no animan caché PR tras fallo. Incidencia resuelta en fuente y candidatos; cierre de despliegue pendiente. No se certifica ausencia de clientes antiguos aún instalados.

Estado publicado leído: screen.json no localizado (404); no fabricar estado. Los estados de WIFI, Agenda y ANALIZER no acreditan actividad actual; consultar fechas y fuentes reales. Conservar acuses históricos, no reactivarlos ni derivar permisos. [Guía del lector](tools/UNIVERSE-READER.md). Candidato Android [#176](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/176). No se cambia topología, autorizaciones o cadencia de tareas.

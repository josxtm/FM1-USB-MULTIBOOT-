# Base de Conocimiento Central — operación y mantenimiento

**Estándar:** [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md).
**Alcance:** servicio `knowledge`, rama `docs/fm1-practice`, directorio `fm1-practice/knowledge-base/`. Esta documentación no cambia versiones de producto ni contratos.

## Funciones, arquitectura y límites

La fuente persistente es GitHub, no un hilo de ChatGPT. El servicio conserva lotes inmutables, fuentes y evidencias, consolida identidades, distribuye índices y conserva los conflictos y resultados de auditoría. El [contrato v2](CONTRACT.md) es la fuente normativa de esquema, destinos, precedencia y verificación; [responsabilidades](MODULE-RESPONSIBILITIES.md) y [arquitectura CHO v2](CHO-V2-ARCHITECTURE.md) describen las interfaces. No duplicar sus reglas en este documento.

| Entrada / salida | Ubicación o interfaz | Responsable / límite |
|---|---|---|
| Aportaciones originales | `batches/`, Git y PR | Módulo autor; no sobrescribir lotes |
| Catálogo central | `catalogue/latest.json` | Knowledge Radar; catálogo no equivale a cobertura documental |
| Configuración de destinos | `project-registry.json`, `module-registry.json`, `legacy-routing.json` | Contrato y revisión por PR |
| Consolidación | `build.py` | Índice global y proyecciones PRACTICE/ANALIZER |
| Resultados | `all-index.json`, `practice-index.json`, `analyzer-index.json`, alias `knowledge-index.json` | Artefacto del sincronizador; comprobar versión y revisión |
| Incidencias de datos | `conflict-report.json/.md`, `sync-audit.json/.md` | CHOA audita; conservar variantes |
| Solicitudes y seguimiento | `coordination/`, handoff de CHOA/CHOCOR | CHOCOR coordina; la base no ejecuta tareas ajenas |

Las [instrucciones locales](AGENTS.md) complementan el estándar y delimitan las responsabilidades de cada función. El servicio no investiga fuentes por su cuenta, no instala ni modifica firmware, no emite resultados de compatibilidad física y no integra automáticamente APK. No requiere una tarea programada propia. El workflow existente se activa por cambios y manualmente; esta norma no cambia frecuencias, permisos, Agenda ni adopción de AUTO-RESOLVED. La investigación y la integración pertenecen a los responsables de cada módulo.

## Manual de consulta y aportación

1. Consultar [README](README.md), [CONTRACT](CONTRACT.md), lotes y catálogo de la rama; revisar los índices y la auditoría del [workflow FM1 Knowledge Synchronizer](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-practice-knowledge.yml).
2. Identificar revisión del código, run/attempt, versión del artefacto, firmware/versión y destino. Consultar primero el índice pertinente; contrastar contra el global y las evidencias del lote. No usar el alias PRACTICE como índice global. Solo PRACTICE y ANALIZER tienen proyección habilitada en el registro examinado.
3. Si la información es suficiente, reutilizarla sin repetir la investigación. Si falta o es contradictoria, documentar la carencia y trasladarla al responsable mediante los registros existentes; no convertir una hipótesis en un dato confirmado.
4. Si hay una aportación nueva, conservar el original, preparar un lote JSON con fecha, calidad, módulo, targets, fuentes, evidencia, verificación e integración conforme al contrato; revisar duplicados y publicar mediante PR a la rama documental.
5. Revisar índices, avisos y conflictos del run correspondiente. Una evidencia de integración debe enlazar el commit/PR real. Un artefacto generado no certifica que un consumidor lo haya importado.

## Ejecución reproducible y pruebas

Requisitos: Git, Python 3.12 como entorno de referencia de CI, acceso de lectura al repositorio y a sus referencias fijadas. El workflow instala Playwright 1.52.0 para pruebas de emulador existentes. Desde la raíz de un checkout de la rama documental, seguir el [workflow canónico](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/.github/workflows/fm1-practice-knowledge.yml), que obtiene referencias fijadas y ramas observadas. Comandos principales (usar una versión de ensayo, no una publicación):

```sh
python3 fm1-practice/knowledge-base/sync_audit.py --out dist --validate-only
python3 -m unittest discover -s fm1-practice/knowledge-base -v
python3 fm1-practice/knowledge-base/build.py --out dist --version 2.0.0
git ls-remote --heads origin > /tmp/fm1-branches.txt
python3 fm1-practice/knowledge-base/sync_audit.py --out dist --version 2.0.0 --branches /tmp/fm1-branches.txt
```

El número del ejemplo no es una release nueva. El CI también calcula cobertura, baseline y verifica órdenes/paquetes existentes conforme a su definición; no sustituirlo por estos comandos parciales. Aceptación: validación estructural correcta, pruebas ejecutadas con resultados identificables, proyecciones consistentes con destinos, informes preservados, ZIP íntegro y conflictos/avisos visibles. Registrar REVIEW_REQUIRED como revisión necesaria, no como ausencia de conflictos. El [informe histórico de pruebas CHO v2](CHO-V2-TEST-REPORT.md) es evidencia de aquella revisión, no del checkout actual.

Para trazabilidad conservar identificador de ejecución y attempt, SHA de fuente, nombre y versión de artefacto, enlace al run y, cuando se descargue realmente, SHA-256 del ZIP y de los índices relevantes (por ejemplo `sha256sum archivo.zip dist/all-index.json`). Si no se descargó, marcar huella NO ACREDITADA; no confundir SHA Git con SHA-256 del archivo.

## Historial de cambios (CHANGELOG equivalente)

### Unreleased — normalización documental v1.0
- Añadido: manual de operación, roadmap, limitaciones y registro de ejecuciones de la base central.
- Cambiado: navegación del README para identificar el servicio central y su mantenimiento.
- Sin cambios de esquema, datos, firmware, scripts, workflows, programación ni versiones de producto.

### Revisiones históricas acreditadas documentalmente
- 29/11/2026: contrato v2 compatible con lotes v1, rutas explícitas, índices diferenciados y auditoría; ver [CONTRACT](CONTRACT.md) y [README](README.md). La semilla consta de 31 tutoriales, 44 fichas y 15 pistas según README; no es recuento actual.
- CHO v2: consultar [cambios canónicos](CHO-V2-CHANGELOG.md) y [migración](CHO-V2-MIGRATION.md); no duplicar el historial de CHO ni atribuirlo a una release propia de la base.

## Hoja de ruta (ROADMAP equivalente)

| Objetivo | Criterio de aceptación | Estado |
|---|---|---|
| Normalizar documentación | README y este manual revisados, PR documental integrada | En revisión |
| Asegurar trazabilidad de paquetes | Cada run relevante referencia SHA, versión, resultados y huellas disponibles | Pendiente de comprobación continua |
| Mantener integridad | Lotes históricos preservados, conflictos y destinos auditados por run | Proceso existente; verificar por revisión |
| Evitar búsquedas repetidas | Consultas y aportaciones citan índice/lote de origen; carencias registradas | Cumplimiento de todos los consumidores no acreditado |
| Verificar consumo | Integración referenciada por commit/PR de cada consumidor | Pendiente de evidencia por destino |

Sin plazos ni porcentajes estimados. La base no asume la corrección de aplicaciones ni la ejecución de investigación.

## Errores conocidos y limitaciones (KNOWN_ISSUES equivalente)

| ID | Entorno / síntoma | Impacto y causa | Evidencia / seguimiento |
|---|---|---|---|
| KB-LIM-01 | CHO v2 histórico: REVIEW_REQUIRED, 66 conflictos y tres avisos | Discrepancias históricas y referencias pendientes; no es diagnóstico del HEAD actual | [Informe histórico](CHO-V2-TEST-REPORT.md); CHOA debe contrastar auditoría nueva, no eliminar variantes |
| KB-LIM-02 | Lotes nuevos sin targets explícitos | Quedan sin asignar por diseño; no aparecen en proyecciones de producto | [Contrato](CONTRACT.md); autor corrige mediante aportación trazable, CHOA revisa |
| KB-LIM-03 | Índice generado sin prueba de importación | No acredita integración de APK ni compatibilidad física | [Responsabilidades](MODULE-RESPONSIBILITIES.md); consumidor aporta prueba y referencia |
| KB-LIM-04 | Revisión documental de referencia sin runs PR devueltos por consulta ni estados combinados | No permite afirmar CI verde ni rojo; causa no determinada, consulta limitada a runs PR | SHA de referencia en registro inferior; revisar Actions del commit correspondiente |
| KB-LIM-05 | Maestro privado no accesible en repositorio público | No permite verificar su contenido, licencias o hash desde GitHub | [README](README.md); responsable PRACTICE conserva y valida copia autorizada |

Los identificadores anteriores son referencias documentales locales, no issues GitHub abiertas ni fallos nuevos confirmados. Registrar mensajes de error sanitizados, etapa, revisión, entorno, impacto, causa confirmada o hipótesis, referencia y condición de reintento. No crear incidencias duplicadas; las correcciones corresponden a su responsable.

## Registro de ejecuciones y entregas

### KB-DOC-20261201-01 — revisión documental
Fecha UTC: 2026-12-01 (día de revisión; no se acredita hora exacta). Rama fuente: `docs/fm1-practice`; checkout de referencia: [3740c9b86ffd](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/3740c9b86ffd1795bd4677e422f336dd504c94e9).

- Cambios: normalización documental según v1.0; sin compilación de producto.
- PASS documental: lectura del estándar, README, contrato, responsabilidades, registro de destinos, arquitectura e informe histórico y workflow; identificación de apartados faltantes. PR #94 de PRACTICE comprobada: sus rutas están fuera de knowledge-base. Se preserva la adaptación normativa local de la revisión e0b9aa0f9e7589318ff5af8b80d0c620a1cb5f13; la revisión inicial del registro corresponde al SHA anterior citado.
- NO ACREDITADO: pruebas unitarias, reconstrucción de índices, auditoría nueva y huellas de artefactos; no ejecutadas localmente en este ciclo documental.
- NO ACREDITADO: CI del SHA fuente; la consulta de runs PR y estados combinados no devolvió resultados. No implica ausencia de runs push ni fallo.
- Errores de producto: ninguno nuevo demostrado. Mantener KB-LIM-04 hasta obtener evidencia del run.
- Seguimiento: verificar diff de la PR documental y CI aplicable, registrar resultado real del run y eventual integración mediante referencia Git. Si falla CI de producto, no corregirlo dentro de la PR documental.
- Límites: solo documentación pública; ninguna prueba Android o física ni inspección de ZIP privado.

### Evidencia histórica
El informe CHO v2 registra nueve pruebas base y 24 pruebas de aceptación adicionales, y REVIEW_REQUIRED con cero errores y tres avisos para aquella ejecución. Consultar su [informe](CHO-V2-TEST-REPORT.md) para SHA y cobertura. No reconstruir historial inexistente a partir de suposiciones.

### Plantilla para futuras ejecuciones relevantes
- ID inequívoco; fecha/hora UTC; rama; checkout SHA; PR; run/job/attempt.
- Lotes añadidos (identificador, hash si verificado), esquema, cambios de rutas/índices, resultado de auditoría, baseline y conflictos.
- Artefacto y versión, URL, SHA-256 si calculado; pruebas PASS/FAIL/SKIPPED/NO ACREDITADO con motivo.
- Errores exactos sanitizados, etapa, entorno, impacto, causa conocida o hipótesis, issue/log y condición de reintento.
- Seguimiento, responsable, estado de integración, evidencia y límites. Conservar intentos fallidos y no-op relevantes.

## Seguridad y mantenimiento

Repositorio público: publicar solo texto propio, código y referencias públicas autorizadas. No subir secretos, originales protegidos, datos privados, ZIP maestros ni logs sin sanear. Mantener los lotes históricos y revisar cambios por PR; Git es el historial persistente, Actions distribuye artefactos sujetos a retención. No tratar un artefacto temporal como copia de seguridad permanente. Consultar el estándar antes de cada cambio relevante y actualizar las secciones de este manual o enlazar informes canónicos; no duplicar los registros de CHOA, CHOCOR o Radar. La base central no tiene autoridad sobre hardware, programación o tareas ajenas.

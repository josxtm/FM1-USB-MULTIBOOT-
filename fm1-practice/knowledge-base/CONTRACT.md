# Contrato v2 (compatible con lotes v1)
Los lotes existentes con `schema: 1` siguen siendo válidos. Los campos modulares son opcionales; no es necesario reescribir los lotes anteriores.

Cada archivo `batches/YYYY-MM-DD-identificador.json` contiene `schema`, `version`, `date`, `quality` (`seed`, `original` o `research`), `limitations`, `tutorials`, `catalogue` y `extra_leads`.

## Módulos y destinos
Cada registro de tutorial, catálogo o pista documental puede añadir:

- `module`: identificador estable en minúsculas, por ejemplo `firmware.tutorials`, `firmware.catalogue`, `documentation.leads` o un módulo específico.
- `targets`: lista no vacía con uno o más destinos: `practice`, `analyzer`, `shared`.

Un registro con destino `shared` aparece en ambos índices de app. Si faltan estos campos en un lote antiguo, el generador asigna un módulo según su sección y `targets: ["practice"]`. Así el contenido existente sigue disponible en PRACTICE y no se incorpora automáticamente al flujo de ANALYZER.

## Formatos de registros
Tutorial: ver, typ (tipo de evidencia), src (URL http/https), goal (objetivo), steps (lista de texto no vacía), warning (texto). Campos adicionales, incluidos `module` y `targets`, se conservan.

Catálogo: name, version, kind, status, url; se admiten campos adicionales y los campos modulares.

Pista documental: el formato antiguo `[nombre, URL, estado]` se mantiene. El formato modular nuevo es `{"name":"…","url":"https://…","status":"…","module":"documentation.leads","targets":["practice"]}`. No afirmar que se leyó un manual si solo se localizó; separar documentación primaria y comunitaria, indicar fecha, versión y limitaciones. No copiar manuales íntegros de terceros sin licencia.

## Consolidación y conflictos
La identidad de un tutorial es módulo + firmware + objetivo normalizados. El catálogo usa módulo + nombre; las pistas, módulo + nombre + URL. No fusionar forks distintos ni objetivos distintos.

Si una identidad aparece varias veces con contenido diferente, el generador registra los campos discrepantes en `conflict-report.json` y `conflict-report.md`. La selección automática prioriza `original`, luego `research`, luego `seed`; dentro del nivel, fecha y nombre del lote determinan el orden. Este criterio solo mantiene los índices construibles: los conflictos deben revisarse antes de importar. El histórico de lotes nunca se elimina.

## Índices generados
`build.py` genera:

- `knowledge-index.json`: alias compatible con el índice de PRACTICE; evita que consumidores antiguos incorporen por error módulos de ANALYZER.
- `practice-index.json`: registros destinados a PRACTICE o `shared`.
- `analyzer-index.json`: registros destinados a ANALYZER o `shared`.
- `all-index.json`: índice global con todos los destinos.
- `conflict-report.json` y `conflict-report.md`.
- ZIP de PRACTICE versionado que incluye los cuatro índices, el HTML y ambos informes.

Los índices conservan `schema: 1` para consumidores actuales y añaden `contract_version: 2`. El campo `app` identifica los índices específicos de aplicación.

Los estados del catálogo representan la observación de cada lote; cobertura del inventario local no es cobertura global. No usar la existencia de un tutorial como prueba física.
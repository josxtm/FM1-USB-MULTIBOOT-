# Contrato v2 (compatible con lotes v1)
Los lotes existentes con `schema: 1` siguen siendo válidos. Los campos modulares son opcionales; no es necesario reescribir los lotes anteriores.

Cada archivo `batches/YYYY-MM-DD-identificador.json` contiene `schema`, `version`, `date`, `quality` (`seed`, `original` o `research`), `limitations`, `tutorials`, `catalogue` y `extra_leads`.

`limitations` es texto, `tutorials` es un objeto JSON, y `catalogue` y `extra_leads` son listas.

## Módulos y destinos
Cada registro de tutorial, catálogo o pista documental puede añadir:

- `module`: identificador estable en minúsculas, por ejemplo `firmware.tutorials`, `firmware.catalogue`, `documentation.leads` o un módulo específico.
- `targets`: lista explícita de destinos habilitados en `project-registry.json`, además de `shared`. Una lista vacía mantiene el registro sin asignar hasta revisión humana.
- `verification_status`: `confirmed`, `hypothesis`, `pending`, `unverified` o `blocked`. En registros antiguos se materializa como `unverified`; localizar una fuente no equivale a confirmar una prueba física.
- `evidence`: lista de objetos con `kind` y `reference`. Un registro `confirmed` requiere evidencia distinta de una hipótesis. Los tipos específicos son `documentation`, `source_code`, `hypothesis`, `software_test`, `physical_external` y `physical_own`. La evidencia física requiere enlace y campos `performed_by`, `hardware`, `firmware` y `result`. Se conservan `manual`, `video`, `observation` y `other` del contrato original; `physical_test` queda reservado al lote externo histórico fijado por checksum.
- `dependencies`: lista opcional de relaciones con campos `module` y `kind` (`required`, `optional`, `research` o `integration`). Las cadenas históricas equivalen a `required`.
- `integration_status`: mapa por destino efectivo con `pending`, `prepared`, `integrated` o `blocked`. Los destinos nuevos se inicializan como `pending`; el generador conserva el estado más conservador al consolidar lotes. `integrated` requiere `integration_reference` con un commit o PR que incorpore el cambio.

Un registro con destino `shared` aparece exclusivamente en los índices PRACTICE y ANALYZER. Para los lotes históricos enumerados por `legacy-routing.json`, el generador aplica exclusivamente la ruta explícita declarada por combinación de archivo y sección, con motivo. El mapa no altera los lotes originales. Un lote nuevo o una sección no enumerada sin `targets` queda sin asignar (`targets: []`); no hay reglas generales por tipo o nombre. El campo `targets` del registro tiene prioridad, incluido `targets: []`.

## Enrutamiento de lotes heredados
`legacy-routing.json` documenta excepciones de enrutamiento para lotes v1 ya existentes: cada fila identifica un archivo exacto, una sección (`tutorials`, `catalogue` o `extra_leads`), destinos y una justificación. El generador solo aplica las filas enumeradas. Las rutas vigentes se limitan a contenido formativo/documental PRACTICE; no asignan datos a ANALIZER sin material analítico y compatibilidad propios. Las futuras aportaciones deben declarar `targets` en cada registro.

## Formatos de registros
Tutorial: ver, typ (tipo de evidencia), src (URL http/https), goal (objetivo), steps (lista de texto no vacía), warning (texto). Campos adicionales, incluidos `module`, `targets`, `verification_status`, `evidence`, `dependencies` e `integration_status`, se conservan.

Catálogo: name, version, kind, status, url; se admiten campos adicionales y los campos modulares/de verificación.

Pista documental: el formato antiguo [nombre, URL, estado] se mantiene. El formato modular nuevo es {`name`:`…`,`url`:`https://…`,`status`:`…`,`module`:`documentation.leads`,`targets`:[`practice`]}. No afirmar que se leyó un manual si solo se localizó; separar documentación primaria y comunitaria, indicar fecha, versión y limitaciones. No copiar manuales íntegros de terceros sin licencia.

## Consolidación y conflictos
La identidad de un tutorial es módulo + firmware + objetivo normalizados. El catálogo usa módulo + nombre; las pistas, módulo + nombre + URL. No fusionar forks distintos ni objetivos distintos.

Si una identidad aparece varias veces con contenido diferente, el generador registra los campos discrepantes en `conflict-report.json` y `conflict-report.md`. La selección automática prioriza `original`, luego `research`, luego `seed`; dentro del nivel, fecha y nombre del lote determinan el orden. Este criterio solo mantiene los índices construibles: los conflictos deben revisarse antes de importar. El informe JSON conserva las variantes completas, incluida la evidencia. Si existe una discrepancia, se conservan los destinos de la variante seleccionada. Las identidades con variantes equivalentes pueden reunir sus destinos. Los lotes se preservan en Git.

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

El informe y el índice global incluyen los conflictos de todos los destinos. Los índices de producto incluyen los conflictos cuyo destino declarado afecta a ese producto. En las vistas compatibles de PRACTICE y ANALYZER, los campos de destino y estado usan el vocabulario histórico. El índice global conserva los destinos completos.

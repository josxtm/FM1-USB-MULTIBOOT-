# Base de conocimiento central — MWAVE-FM1
Rama de trabajo existente: `docs/fm1-practice`. No modificar main, firmware, bootloader, SCREEN ni ANALYZER. El repositorio es público: solo textos propios, enlaces públicos y código; no subir originales protegidos, datos privados ni credenciales.

## Documentación y estado de referencia

[Arquitectura](ARCHITECTURE.md) · [Operación y validación](OPERATION.md) · [Historial](HISTORY.md) · [Incidencias y prioridades](KNOWN_ISSUES.md) · [Contrato](CONTRACT.md) · [Mantenimiento permanente](DOCUMENTATION-MAINTENANCE.md).

[FM1 Radar](radar/README.md) y [FM1 Knowledge](knowledge/README.md) mantienen sus funciones diferenciadas. La base central conserva datos, procedencia e índices, no sustituye a los consumidores ni al maestro privado.

Última validación consultada (PR #107): 111 pruebas, 0 errores y 2 avisos (REVIEW_REQUIRED), baseline CHOA verificada; artefacto 2.1.129-r1. [Ficha y evidencia](HISTORY.md). No implica auditoría física ni nueva entrega de producto.

## Punto de intercambio entre hilos
- `batches/`: aportaciones JSON inmutables, una por investigación. El lote semilla incluye 31 tutoriales condensados, 44 fichas y 15 pistas documentales del módulo 0.3.0.
- `build.py`: valida y consolida lotes v1/v2; aplica solo las rutas heredadas explícitas de `legacy-routing.json` (archivo + sección + justificación), y mantiene sin asignar cualquier registro nuevo o no enumerado que omita `targets`; genera `knowledge-index.json` como alias compatible de PRACTICE, `practice-index.json`, `analyzer-index.json`, `all-index.json` global y los informes de conflictos en un ZIP offline versionado.
- `import_zip.py`: recupera fielmente los datos originales de un ZIP local autorizado; valida antes de escribir. No sube imágenes ni ZIP de terceros.
- `CONTRACT.md`: contrato v2 compatible con los lotes actuales; define `module`, `targets`, enrutamiento heredado y precedencia de conflictos.
- `legacy-routing.json`: mapa auditable para enrutar a PRACTICE las guías, fichas y pistas documentales de los lotes antiguos; no envía contenido a ANALIZER.
- El maestro de la Biblia permanece privado/local (véase manifiesto 1.0.0-FINAL); el módulo no sustituye sus contenidos.

## FM1 Knowledge Radar

FM1 Knowledge Radar es un módulo principal con dos compañeros que trabajan en tándem:

- **FM1 Radar** busca información del FM-1 en web, GitHub, YouTube, X, foros y redes/comunidades. Registra fuente, fecha, firmware/versión, afirmación y estado de comprobación.
- **FM1 Knowledge** contrasta esos hallazgos, normaliza versiones y variantes, analiza capacidades y limitaciones y clasifica la utilidad musical con razones y evidencias.
- Knowledge solicita a Radar búsquedas concretas cuando encuentra lagunas. Ambos reutilizan los lotes y la biblioteca; evitan repetir investigaciones cerradas.

La [declaración de responsabilidades e interconexiones](MODULE-RESPONSIBILITIES.md) describe las funciones de todos los módulos, el flujo hacia PRACTICE/ANALIZER y la coordinación de CHOA/CHOCOR. Las propuestas de cambio se publican por PR en esta rama; el sincronizador valida estructura y rutas, no automatiza por sí mismo la búsqueda en redes ni la integración en apps.

## Comandos (desde raíz)
```sh
python3 fm1-practice/knowledge-base/build.py --out dist --version 0.2.0
python3 fm1-practice/knowledge-base/import_zip.py /ruta/FM1-PRACTICE-MANUALES-v0.3.0.zip --date 2026-11-29 --id manuales-original-v0.3.0
python3 fm1-practice/knowledge-base/build.py --out dist --version 0.2.1
```
La semilla es una adaptación condensada, no una copia exacta; importar el original permite conservar todos sus campos, sin eliminar la semilla histórica. Ninguna prueba física ni traducción íntegra queda certificada.

## Integración privada UNICO y catálogo offline
- `catalogue/latest.json` es la instantánea central; el 29/11 se verificaron 345 entradas Hub y 154 complementarias; la instantánea del 30/11 contiene 355 Hub y 154 externas según la revisión auditada (no un recuento global deduplicado). El catálogo completo no implica documentación completa. No duplicar consultas del Hub. Cambiar catalogue/request.json una vez al día mediante PR, y dejar que el workflow haga la única consulta.
- `package_radar.py --out dist --version 1.4.0` genera el HTML/ZIP offline con todas las fichas de la instantánea. Las valoraciones antiguas se etiquetan con su fecha. No descargar firmware.
- `integrate_unico.py --master /ruta/FM1-PRACTICE-UNICO-vX.zip --index dist/practice-index.json --out dist-private --version X-KB.1` crea ZIP y HTML nuevos. No sobrescribe el archivo maestro. En ZIP modular con varias ediciones UNICO, indicar --entry exacto. Admite el contenedor gzip/base64 `bundle` con registro `names` o navegación dinámica `Object.keys(B.pages)`. En menús dinámicos identifica el manual mediante `links.manual:path(...)` o permite fijarlo con `--manual`. Añade un módulo nuevo con nombre versionado, conserva cualquier módulo anterior aunque se llame `FM1-PRACTICE-KNOWLEDGE-BASE.html` y agrega enlaces de coincidencia exacta por firmware al manual activo. Los tutoriales sin ficha coincidente siguen disponibles en el nuevo módulo. Las prácticas existentes se conservan intactas; no se considera una fusión semántica de cada apartado ni una traducción íntegra. Si ya se incorporó ese índice, no regenerar sin novedades.
- Prueba sobre copia privada RC2: 31 tutoriales, 28 enlaces exactos por firmware, 3 firmwares accesibles desde módulo, 60 páginas embebidas originales sin cambios, 47 recursos compartidos y 63 archivos embebidos conservados. Prueba Chromium offline de navegación, filtro y retorno superada; no certifica Android ni FM1 físico. El ZIP privado de la versión vigente se genera únicamente donde se dispone del maestro autorizado (tarea de producción), nunca se sube a este repositorio público. Conservar en Biblioteca privada y entregar al usuario solo ZIP versionado.


## Agente sincronizador FM1
El workflow `FM1 Knowledge Synchronizer` se ejecuta al abrir/actualizar PR y al publicar cambios de la base en `docs/fm1-practice`; también permite ejecución manual sobre esa rama. Lee los lotes y el contrato mediante `build.py`, genera índices separados PRACTICE/ANALIZER e informe de conflictos, y ejecuta `sync_audit.py` antes de empaquetar el artefacto.

La auditoría comprueba que los índices de cada producto coincidan exactamente con `targets`, contabiliza módulos, lotes, registros compartidos, pendientes de integración, conflictos y registros sin destino. Errores de estructura o separación hacen fallar el workflow; conflictos o destinos pendientes se notifican para revisión humana sin alterar ni descartar los lotes.

El informe descargable `sync-audit.md` y su JSON se adjuntan al artefacto de Actions y el resumen aparece en el job. El agente es determinista y de solo lectura: no escribe en repositorios, no integra APK y no certifica pruebas físicas. Una modificación hecha en el panel solo dispara la revisión cuando se publica como cambio en esta rama/repositorio.

## CHO v2

Consulta la [arquitectura](CHO-V2-ARCHITECTURE.md), la [guía](CHO-V2-USER-GUIDE.md), la [migración](CHO-V2-MIGRATION.md), el [informe de pruebas](CHO-V2-TEST-REPORT.md) y los [cambios](CHO-V2-CHANGELOG.md).

```sh
python3 -m unittest discover -s fm1-practice/knowledge-base -v
python3 fm1-practice/knowledge-base/build.py --out dist --version 2.0.0
git ls-remote --heads origin > /tmp/fm1-branches.txt
python3 fm1-practice/knowledge-base/sync_audit.py --out dist --version 2.0.0 --branches /tmp/fm1-branches.txt
```

La auditoría lee las referencias Git fijadas en `project-registry.json`. El workflow realiza esa descarga antes de ejecutar los comandos. Los informes de dependencias, duplicados, coordinación y estado se publican junto al paquete.

## PROTOCOLO AUTO-RESOLVED

El [guion maestro](AUTO-RESOLVED.md) documenta las órdenes selectivas, los acuses de cada nodo y la lectura de la telemetría verificada.

## Estándar documental obligatorio
Aplicar [instrucciones locales](AGENTS.md) y [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md). Cada función conserva documentación e historial propios; registrar errores de producto sin repararlos como condición de normalización.

## Mantenimiento continuo — corazón documental
La base central es la memoria verificable del ecosistema. [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) establece un ciclo permanente de recuperación, detección, mantenimiento, aportación de conocimiento, comprobación y registro. No termina con la documentación inicial de los nodos. Consultar el [procedimiento local](DOCUMENTATION-MAINTENANCE.md) y [AGENTS.md](AGENTS.md). Conservar fuentes canónicas, lotes y evidencias; no duplicar manuales, logs o índices. Los responsables mantienen su documentación; CHOA audita y CHOCOR coordina dependencias. Se utilizan los ciclos existentes, no un nuevo ejecutor; no se reanudan proyectos pausados.

## Fuente única de arquitectura — reconciliación 2026-12-07

[FM1 UNIVERSE — ARCHITECTURE & PROTOCOLS](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.md) · [FM1-UNIVERSE.json](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-UNIVERSE.json). Consultar la revisión integrada de `main` y fijar SHA antes de representar o cambiar relaciones. El JSON es descriptivo y no confiere permisos, destinos CHO, órdenes ni estado operativo. Las copias históricas conservan su SHA; si falla la lectura, señalar última versión verificada como obsoleta. No reactivar módulos, variar horarios ni simular paquetes. El mapa de validación de AUTO-RESOLVED y los acuses históricos se conservan sin cambios.


## Almacén central privado de entregables
Consultar [FM1-CENTRAL-ARCHIVE.md](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-CENTRAL-ARCHIVE.md) tras su integración en main. El maestro privado no se reconstruye ni publica: consultar el depósito, recuperar versión autorizada, guardar la nueva entrega y verificarla; informar bloqueo si falta acceso. CHOA y CHOCOR mantienen sus funciones de auditoría y coordinación, no nuevos permisos de almacenamiento.


## FM1 FIRMWARE INTELLIGENCE (FWI-001)
Especialización de FIRMWARE LAB, usa catálogo central y emulator-qa. Consultar [operación](firmware-intelligence/README.md) y [guion maestro](firmware-intelligence/MASTER-PLAN.md). Candidato offline de selección/cola y puntuación, sin descargador ni ejecución desplegada. Los informes futuros se comparten por CONTRACT v2 y el índice global, sin destinos nuevos ni acuses implícitos. Todos los consumidores los revisan en su ciclo autorizado; los pausados permanecen pausados.

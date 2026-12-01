# Operación y arquitectura de FM1 Emulator / QA

## Entradas y salidas

| Elemento | Función |
|---|---|
| [request.json](request.json) | Selección offset/limit del lote solicitado por PR. |
| [Catálogo](../catalogue/README.md) | Instantánea de identidades, versiones declaradas y enlaces play. |
| Índice PRACTICE | Tutoriales asociados por nombre; no acredita identidad de ejecución. |
| [emulator_qa.py](../emulator_qa.py) | Selección, plan con huellas, navegación aislada, adaptadores, reanudación, resultados. |
| emulator-qa.json | Observaciones, fechas, huellas, intentos, procedencia y resumen. |
| emulator-matrix.csv | Vista de todos los registros del catálogo, incluidos pendientes y sin enlace. |

~~~mermaid
flowchart LR
  C[Catálogo fijado] --> S[Selección y huellas]
  I[Índice PRACTICE] --> S
  R[Solicitud / historial compatible] --> S
  S --> B[Navegador aislado]
  B --> J[JSON y CSV]
  J --> Q[Revisión de evidencia]
~~~

La selección prioriza AMB-1, LOOM-8, SY1 y otros firmwares enumerados en el motor; después considera tutoriales existentes, instalaciones como criterio de orden de QA (no como utilidad musical) y clave estable.

## Preparación y ejecución autorizada

CI utiliza Python 3.12 y Playwright 1.52.0. Desde raíz, en una copia de revisión fijada:

~~~sh
python3 -m pip install playwright==1.52.0
cd fm1-practice/knowledge-base
python3 -m unittest test_emulator_qa.py
python3 -m py_compile emulator_qa.py
~~~

El ensayo de navegador requiere instalar Chromium y sus dependencias, acceso a las páginas públicas y entradas identificadas. No se ejecuta por una modificación exclusivamente documental.

Para un ensayo ya autorizado, desde ese directorio:

~~~sh
python3 -m playwright install --with-deps chromium
python3 build.py --out /tmp/kb --version qa-input
python3 emulator_qa.py --catalogue catalogue/latest.json --index /tmp/kb/knowledge-index.json --out /tmp/emulator-qa --offset 0 --limit 12 --timeout 25 --concurrency 3
~~~

Son los parámetros iniciales observados, no una orden de repetir ese lote. Seleccionar rango pendiente con la instantánea correcta. El motor acepta offset no negativo, límite 1–40, timeout 5–60 segundos y concurrencia 1–3. Para solicitar por GitHub, revisar [request.json](request.json) y el [workflow existente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/workflows/fm1-emulator-qa.yml). El navegador se ejecuta solo en push a docs/fm1-practice cuando coinciden los filtros; la PR valida selección y sintaxis.

## Reanudación y recuperación

El CLI acepta `--resume` con JSON anterior de procedencia comprobada y plan idéntico: SHA-256 de catálogo, índice y motor, y mismo timeout. Verifica clave, nombre, versión declarada, URL, fecha y ausencia de afirmaciones físicas o de ejercicios. Solo reutiliza PAGE_LOADED_ONLY o EMULATOR_FRAME_OBSERVED sin errores ni arranques dudosos. Conserva fecha original y distingue current_run de historical_resume. Una huella local idéntica no garantiza frescura de la página remota.

`--retest` fuerza repetir el lote seleccionado cuando esté justificado. El workflow actual no pasa --resume: la capacidad existe en CLI y no debe presentarse como reanudación automática del workflow. No editar el workflow para normalizar documentos.

El motor reintenta una sola vez HTTP 502/504 antes de enviar controles o iniciar el emulador. No repite automáticamente errores 403/404/429 o acciones de resultado incierto. Conserva cada intento. [Criterios](TESTING.md) · [Incidencias](KNOWN_ISSUES.md).

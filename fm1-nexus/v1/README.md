# FM1 NEXUS v1.0-pre1 — envoltorio local de metadatos

2026-12-24 UTC · DOTJAV · ejecución NEXUS-V1-CYCLE-001.
Base exacta [#280](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/280)
aa64dab45684cce551faae6b3b7c0994bccbfd7e. Guion [#282](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/282)
4141891cb2b373f0d08cdf6517fb886e5d25eb4e; la autorización de Javier permite
iniciar el trabajo, no simular aceptación independiente ni habilitar puertas
dependientes.

## Cambio
Propuesta de contrato v1-draft, sin modificar los cinco adaptadores 0.5.0-dev
ni sus esquemas originales. Un inspector local toma los **bytes de una respuesta
JSON ya existente**, verifica identidad de esquema/versiones/disposiciones
admitidas, limita tamaño y complejidad y produce metadatos comunes. Calcula
SHA-256 de los bytes exactos sin recanonicalizar ni devolver el payload.
Un resultado fuente no es prueba de autenticidad: reported_disposition es
solo lo declarado. Incluso RECEIPT_VERIFIED histórico no se transforma en
una nueva verificación ni una aceptación. Conserva NOT_VERIFIED,
NOT_EXECUTED, UNKNOWN, NOT_GRANTED y NOT_RECORDED. Cualquier versión desconocida
se bloquea; campos contradictorios de alcance se rechazan.

- `envelope.py` Python estándar; reutiliza lectura acotada de N1. No invoca
  motores/servicios ni ejecuta comandos del documento.
- `envelope.schema.json` JSON Schema draft 2020-12 local, estricto, con campos
  propios e identidad fuente enlazada por grupo. Es propuesta de esquema,
  no registro canónico aprobado. `jsonschema 4.26.0` solo en QA, no en runtime.
- Archivos fuente/resultado sin escribir; no se devuelve texto, ubicación,
  credenciales ni datos de observación privados. Límite 64 KiB, profundidad
  32 y 100.000 valores. El modelo de confianza sigue siendo entorno local
  supervisado, no seguridad multiusuario ni prueba de integridad criptográfica
  por autoridad externa.
- No se cambia la CLI principal congelada. Ejecución candidata:
  `python -B fm1-nexus/v1/envelope.py --workspace /ruta/autorizada resultado.json`.
  Un exit 0 significa metadatos inspeccionados; no permiso ni garantía de
  la verdad del resultado fuente.

## QA y reproducción
Los cinco resultados se recuperan mediante los propios grupos N1–N5 sobre
perfiles y fixtures **públicos fijados**, sin motor, música, datos privados
ni red. La salida se guarda localmente para comparar su SHA-256.

~~~sh
mkdir -p inputs
python -B fm1-nexus/nexusctl.py core emu profiles > inputs/core.json
python -B fm1-nexus/nexusctl.py history --workspace fixtures/history requests public-request-results.json > inputs/history.json
python -B fm1-nexus/nexusctl.py guide --workspace fixtures/guide html template.html > inputs/guide.json
python -B fm1-nexus/nexusctl.py timing --workspace fm1-nexus/n4/evidence --sources fixtures/timing scalar-fixture.json > inputs/timing.json
python -B fm1-nexus/nexusctl.py catalog --workspace fixtures/catalog summary > inputs/catalog.json
export NEXUS_ENVELOPE_INPUTS="$PWD/inputs"
python -B -m unittest discover -s fm1-nexus/v1 -p 'test_*.py' -v
python -B -O -m unittest discover -s fm1-nexus/v1 -p 'test_*.py' -v
~~~

Requiere el paquete de reproducción 0.5.0-dev con sus fixtures exactos,
Python 3.12.16, Node 24.24.0 para N4 y jsonschema 4.26.0 para las seis
pruebas de esquema. No se instala nada automáticamente. 16/16 controles
nuevos de envoltorio por modo, 6/6 de esquema por modo y 5/5 resultados reales
de los grupos conservan huella y estado reportado. Se reejecutó el banco entero
como regresión de coexistencia del delta: 111/111 normal y 111/111 -O
(95 previos +16). Los seis controles de esquema adicionales se ejecutaron
separadamente: 117/117 métodos por modo en total, no 234 distintos.
No se repiten ensayos de firmware/hardware ni RP. Evidencias en evidence/.

## Dictamen
GO para revisión del **delta local pre1**; NO-GO congelar el contrato final,
admitir #280 en producción, ejecutar trabajos o abrir A00–A09. Las puertas
pendientes se documentan en V1-CYCLE-001.md. La propuesta permite revisión
independiente sin volver a crear una capa de orquestación.

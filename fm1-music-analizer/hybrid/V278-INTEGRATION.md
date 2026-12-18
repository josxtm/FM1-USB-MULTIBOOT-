# Preparación v2.78: no aprobada

Las mejoras de Dot permanecen en pruebas privadas. No hay código fuente ni artefactos de v2.77 accesibles aquí; no se ha verificado el SHA ni creado un maestro. No se incorpora ningún cambio automáticamente.

| Candidato | Evidencia y límites de Dot (d0bbd0d) | Integración |
|---|---|---|
| Estabilidad en banda sin picos | 135 ejecuciones por versión, 134 salidas idénticas y un fallo recuperado | Bloqueada: código privado, revisión y repetición independiente pendientes. |
| Ataques desplazados de Basic Pitch | PASS acotado, sin integración; reataques requieren cautela | Bloqueada: transferencia de implementación y reserva independiente. |
| CSV seguro | Prueba privada en Linux con enlaces duros; falla cerrado en sistemas no soportados | Bloqueada: implementación, portabilidad y pruebas de fallos. |
| Perfil FMP2 y reproductor | Prueba privada offline Chromium; no identifica preset, no prueba Android | Bloqueada: especificación formal, vectores y licencias. |
| Instrumento y rol | Campos separados en el contrato de eventos; el rol no se infiere de la etiqueta | Solo formato experimental; falta validación acústica. |

La puerta `acceptance.check_regression` detecta regresiones por caso en conteos equivalentes, no certifica por sí sola el producto ni valida procedencia, igualdad de WAV, hashes, licencias, referencias, pruebas offline, recursos, rollback o independencia de reserva. Esos requisitos deben verificarse y documentarse antes de autorizar un maestro. Nunca usar resultados reservados para ajustar parámetros.

## Inspector local y fixture de ensayo

`private_integrator.py` verifica el SHA-256 del maestro y exige un inventario JSON explícito de todos sus archivos: `python fm1-music-analizer/hybrid/private_integrator.py /ruta/maestro.zip --inventory /ruta/inventario.json`. Rechaza rutas inseguras, miembros no esperados, duplicados, enlaces, cifrado, tamaños excesivos y diferencias de hash. Solo inspecciona el maestro; no lo extrae ni modifica. El constructor probado únicamente acepta un ZIP sintético y una adición identificada como `TEST_ONLY`, verifica los bytes originales, crea manifiesto y no sobrescribe la salida. Rollback del ensayo: conservar el ZIP fuente.

**BLOCKED:** faltan el ZIP real, inventario comprobado, parche compatible y batería de regresión ejecutable. El programa prohíbe usar el maestro real en el constructor sintético y no crea ni declara una v2.78. La función de estabilidad de máscara es solo un contrato aislado; no está aplicada al transcriptor.

## Fase 5

Procedimiento y entradas exactas en `PRIVATE-TRANSFER.md`; `package_private_transfer.py` produce un paquete reproducible solo con herramientas y contrato públicos. Sin ZIP maestro, inventario, código de la ubicación real, parche contextual revisado y banco privado de regresión, STAB-277-EMPTY-MASK permanece BLOCKED para integración efectiva y no se puede generar v2.78. La prueba sintética no sustituye los 89 casos ni valida una corrección del motor original.

## Fase 8 — traspaso a ChatGPT

La integración del maestro corresponde a ChatGPT. El código híbrido de diagnóstico de picos y transporte FMP2/FVS1 es experimental; no se integra automáticamente en el maestro. El proponente BP-ONSET-OWNER superó controles sintéticos parciales; requiere completar la atribución de máscara Python y validar la reserva independiente de Dot antes de cualquier integración. El transporte FMP2 ha pasado pruebas sintéticas de lectura pero no incluye reproductor ni validación de cadena. La evaluación Groove es un control de desarrollo, no una aprobación de versión.

## Phase 10 — transfer status

FMP2-GRID-ORDER-68 now matches eight synthetic PCM hashes on the hybrid branch. This is a numeric software-renderer result, not private-master integration or validation on physical hardware. The ONNX trace runner and Melodia/end diagnostics are optional experiments; onset correction, automatic selection and complete FVS1 rendering remain disabled. ChatGPT alone controls any private-master integration, independent regression testing and rollback.

## Phase 11 — mathematical whole-note FVS1

FMP2-FVS1-WHOLE-PCM-69 now reproduces 14 synthetic reference hashes; this supersedes the earlier missing-contract statement. Voice/chain validity requires independent evidence, and release extrapolation and private-master integration are not approved. Onset correction remains disabled after EGSet12 reattack losses.

## Phase 11 — audio support, completion, release diagnostics

The hybrid pipeline quarantines invalid raw timings; the optional WAV→CSV classifier requires an independent completion signal. PHASE-COH-RELEASE-79 is only a synthetic-tested proposal generator, not an approved automatic correction. BP-ONSET-OWNER failed the EGSet12 reattack preservation gate and stays disabled. None of these changes is integrated into the private master; ChatGPT retains responsibility for any private integration and regression.

## Phase 13 — Dettato and preprocessing diagnostics

The optional Dettato observer reproduced all 123 Neon stock outputs exactly and recorded stage identities; REPAIR's losses and gains on this single demo do not authorize a global RAW replacement. Basic Pitch SoXR/polyphase input hashes explain the 144/146 discrepancy; no default resampler change. MIDI tick and RIFF guards are implemented in the hybrid pipeline; integrate only after private regression in an isolated master copy. Model scores are not calibrated confidence; selection remains blocked.

2026-12-05 UTC — Transferencia: manifiesto PCM, revisión atómica y auditoría numérica son herramientas de diagnóstico separadas; no son parches al maestro ni reglas de corrección aprobadas. La integración privada y rollback son responsabilidad de ChatGPT; consultar PRIVATE-TRANSFER.md. No se ha accedido al maestro.

2026-12-05 UTC — Inventario actualizado en PRIVATE-TRANSFER.md. No se ha generado ni modificado maestro alguno. La validación atómica es QA sintética; el ensayo ONNX demuestra una condición numérica concreta y no autoriza cambiar el decodificador. Integrar incrementalmente solo tras revisar licencias y reproducir pruebas sobre copia privada. El rollback consiste en retirar cada herramienta de esa copia, conservando el original íntegro.

2026-12-05 UTC — Dot 206–209: se reprodujo el control ONNX de hilos, y se validó el manifiesto externo 208 de Neon. Ninguno autoriza modificar la inferencia. Las ediciones atómicas se abstienen sin verificador externo; no existe uno aprobado para producción. NO integrar LOCAL-PERCUSSION-RECURRENCE-209: fue rechazado.

2026-12-05 UTC — Orden de transferencia A–F y SHA/commits por archivo en PRIVATE-TRANSFER.md: A entradas y estabilidad; B límites/cuarentena; C integridad JSON/CSV/MIDI; D procedencia; E motores opcionales; F diagnósticos y propuestas desactivadas. Cada lote tiene pruebas y rollback independiente. Son componentes del prototipo y no se presume compatibilidad directa con el maestro privado ni aplicación de parches a su código.

2026-12-05 UTC — Candidata de ingeniería local generada desde `9e0df32`, SHA-256 `c4a2ccdf4c41466faa881947cb5ddb6f71f60d98dc69292d9d9e7e0c3163d380`. Sin maestro ni modelos. Prueba de extracción: 100 PASS y una SKIPPED; sin prueba de instalación offline desde cero. Integración y rollback por A–F, exclusivamente en copia privada y previa verificación de licencias.

2026-12-05 UTC — Fase 15: candidata corregida en artefacto CI 15931656649 (ejecución 47517372983, snapshot 83ad7f2, ZIP SHA `4b3358de0c9734d0d2d3e7b8e4fd0eb7cd39ad40ee26a2ca73481d182b97f4ce`). Instalación ONNX parcial probada sin red y con wheelhouse local; dependencia TensorFlow declarada no instalada. La modificación del contrato de testigo en eedf87a es diagnóstica y no autoriza aplicación automática. El maestro continúa inaccesible y no se ha probado integración privada.

2026-12-05 UTC — Fase 15: hashes específicos del instalador, wheel manifest, evaluador Groove y perfiles en PRIVATE-TRANSFER.md. El selector de modos es descriptivo; usar `pipeline.py --engine ...` para selección manual. No activa correctores ni selección automática. Las pruebas de instalación offline se limitan a Linux x86-64 y la ruta ONNX parcial; no transferir wheels o pesos sin revisar sus licencias.

2026-12-05 UTC — Fase 15B añade prototipo de despliegue Pi 4 separado del maestro: artefacto 15939478063, snapshot 8029808. No se ha integrado ni probado con v2.77, en Raspberry física o Android. Mantener el servicio desactivado hasta verificar dependencias ARM64, cgroup, TLS y seguridad; instrucciones y rollback en RPI4-ARM64-DEPLOYMENT.md.

### Fase 16 — transferencia aislada, 2026-12-05 UTC

El backend Raspberry Pi de `79a00cd` es candidato técnico independiente y no ha sido integrado en el maestro privado. No se presupone compatibilidad de interfaces. Integrar solo tras revisión y regresiones privadas, conservando una copia de rollback; la selección automática y los correctores experimentales permanecen bloqueados. Véanse `PRIVATE-TRANSFER.md` y el protocolo de puesta en servicio.

### Fase 16B — límites de transferencia

La actualización reversible `3eaaeac` solo administra la copia local `hybrid` del prototipo y no es un parche para el maestro privado. Los lotes A–F y sus regresiones se mantienen independientes; la integración en el maestro requiere revisión de interfaces y pruebas privadas. La ruta Basic Pitch ONNX sin red pasó en ARM64 genérico con TensorFlow ausente declarado por `pip check`; no se presenta como instalación oficial completa. Las hipótesis rechazadas siguen desactivadas.

Fase 16C: verificación de ruedas e instalador parcial `ca636cf` son herramientas independientes de Raspberry, no parches del maestro. Mantener lotes de integración A–F separados, con pruebas y rollback del integrador privado. El rechazo científico 232 sigue vigente.

Fase 16D: la corrección ESRCH es del test y no requiere parche del motor privado. Comparación de motores y transferencia PRACTICE son utilidades optativas separadas; el maestro v2.77 no fue inspeccionado y su compatibilidad no está demostrada. Mantener el orden A estabilidad, B límites, C exportación, D procedencia, E adaptadores y F experimentos desactivados; hacer regresión y rollback por lote en copia privada.

Fase 16E: paquete de transferencia A–G fijado a `db1b283`, [artefacto 15953638361](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47570881925/artifacts/15953638361), SHA interior `bbe8906446ba4568a1ee0282d3487da2e657a4e33979370d05b8ed64dc8ff49a`. No contiene maestro, audio o pesos. Comparador, visor y exportador de candidatos son diagnósticos; no incorporan un selector ni representan parche contextual del maestro. El responsable privado debe inspeccionar compatibilidad, licencias y ejecutar regresiones sobre copia y rollback por lote.

# Historial de la base central

Auditoría 2026-12-01. Registro inicial de hitos recuperados; no exhaustivo. [Cambios CHO v2](CHO-V2-CHANGELOG.md) y [pruebas CHO](CHO-V2-TEST-REPORT.md) conservan sus propios antecedentes.

| Referencia | Cambio documentado |
|---|---|
| [PR #39](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/39) | Sincronizador, contrato y enrutamiento de índices; punto de partida histórico. |
| [PR #78](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/78) | Huellas de índices para consumo incremental, con hash canónico completo. |
| [PR #79](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/79) | Integración privada no redundante y opción de un HTML por ZIP. No certifica una entrega nueva. |
| [PR #86](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/86), [#87](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/87) | Escritura atómica, validación de ZIP, recuperación de línea base CHOA y alternativas. Evidencia conservada en [informe técnico](reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md). |
| [PR #104](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/104) | Mantenimiento documental continuo; sincronizador y catálogo en verde. |
| [PR #106](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/106), [#107](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/107) | Normalización de Radar y Knowledge sin alterar lotes o contrato. |

## Última validación consultada: PR #107
- [Run 46573709591](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46573709591), [job 142390841623](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46573709591/job/142390841623), versión de artefacto **2.1.129-r1**.
- Head de PR 34e42ec387c32a222daa340e19a40eb050064536; base cbbe57b4791f4c2c4b9b0c5b0e64d154e46a6fa5. Fusión 2f6d27de673d46ec01d860c148dd42a69878ee0f; no confundir head de PR, checkout sintético y fusión.
- Logs: 111 pruebas ejecutadas, job correcto; baseline CHOA verified cbbe57b4791f4c2c4b9b0c5b0e64d154e46a6fa5; REVIEW_REQUIRED, 0 errores y 2 avisos.
- [Artefacto 15452191101](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46573709591/artifacts/15452191101), FM1-PRACTICE-KNOWLEDGE-v2.1.129-r1, digest de ZIP de Actions `sha256:a979a44caaf52b5b6a0b8e881fca767d4c2b21c6e6f12267e5cb752967185ad5`, observado como no caducado al consultar metadatos. No descargado nuevamente; no atribuir ese digest a un archivo interno.
- [Shared Catalogue 46573709604](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46573709604): success. No acredita consulta externa nueva.
- Los dos avisos permanecen pendientes de inspección de su informe exacto; no se atribuye causa sin leerlo. No se certifica una APK, entrega privada ni prueba física.

## Unreleased — normalización documental
Portada, arquitectura, operación, historial y límites adaptados al estándar. Se preservan contrato, código, lotes e índices sin cambios. No asignar una versión de datos por este cambio.

## Plantilla del informe ordinario
~~~markdown
Fecha UTC / revisión de entrada / checkout si consta:
Cambios de contrato, lote, índice o documentación:
PR / run / job / versión de artefacto / digest comprobado:
Tests y validaciones PASS / FAIL / SKIPPED / NO ACREDITADO:
Baseline, auditoría, errores/avisos y referencias:
Integración por destino; límites:
Resultado y próximo criterio:
~~~

Conservar informes existentes y referencias canónicas. No generar otra versión por no-op. [Mantenimiento](DOCUMENTATION-MAINTENANCE.md).

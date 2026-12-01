# Historial de descubrimiento y validaciones

Auditoría: 2026-12-01. Registro inicial retrospectivo de referencias recuperadas, no reconstrucción exhaustiva de todas las búsquedas. Los lotes y los informes existentes son la fuente canónica; no copiar sus datos íntegros.

| Fecha / revisión | Cambios y evidencia | Límites |
|---|---|---|
| 2026-11-29 | [Felucca: lote Radar](../batches/2026-11-29-radar-felucca-release-evidence-v0.1.0.json), 3 notas oficiales v1.8.2/1.8.3/1.8.4 registradas. | Afirmaciones documentadas del autor; análisis Knowledge pendiente en ese lote. No prueba física ni código inspeccionado. |
| 2026-11-30 | Catálogo auxiliar actualizado: 355 Hub, 154 externas, ambos estados ok, sin errores registrados. [Instantánea fijada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/e8c4839d1c6ecdc5089752c41171e9f6e894d856/fm1-practice/knowledge-base/catalogue/latest.json). | No implica cobertura de manuales ni recuento deduplicado global. |
| 2026-11-30 | [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84), lote [SQ-80](../batches/2026-11-30-sq80-resolution-v1.0.0.json): manual web no accesible por buscador, fuente Markdown del autor recuperada; versiones ordinaria histórica y experimental separadas. | Trabajo compartido Radar/Knowledge en invocación manual. No nueva prueba física ni incorporación privada acreditada. |
| 2026-12-01 00:26 UTC | Último ciclo ordinario consultado: informó revisión de responsabilidades, AUTO-RESOLVED y seis eventos distintos, cierre SQ-80 único. No hubo lote nuevo ni recálculo de cobertura. | Informe de tarea consultado; no repetir efecto/acuse ni certificar búsqueda nueva. |
| PR #104 | [CI 46566635546](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46566635546) Shared Catalogue y [46566635557](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46566635557) Knowledge Synchronizer: success comprobado. | Validación de infraestructura; no acredita nueva consulta externa. |

## Cambios documentales — Unreleased
- Portada específica de la función Radar, guía de operación, historial y límites/roadmap adaptados al estándar.
- Conservación de registros existentes; no se modifican lotes, catálogo, workflows ni frecuencia.

## Registro ordinario (plantilla)
~~~markdown
Fecha UTC / revisión de base:
Objetivo y fuente(s) consultada(s):
Identidad firmware / variante / versión / revisión:
Hallazgos y verificación; fuente localizada vs leída:
Búsquedas fallidas, causa o hipótesis, alternativa:
Lote o referencia / PR / CI; destinos:
Resultado: actualizado | sin cambios justificado | pendiente | bloqueado
Limitaciones y siguiente prioridad:
~~~

Usar el informe ordinario y el registro de investigaciones existente. Registrar los intentos relevantes fallidos; no crear un archivo nuevo por cada no-op ni repetir lotes históricos. [Incidencias](KNOWN_ISSUES.md).

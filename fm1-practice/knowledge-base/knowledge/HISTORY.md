# Historial de análisis y validaciones

Auditoría 2026-12-01. Registro inicial retrospectivo de evidencias recuperadas; no es una reconstrucción de todos los ciclos ni certificación de cobertura.

| Referencia | Resultado documentado | Límite |
|---|---|---|
| 2026-11-29, síntesis v0.9.0 | [Lote](../batches/2026-11-29-synth-v0.9.0.json): FM-106, FoMni, Ravel, con objetivos, fuentes versionadas y advertencias. | Ejercicios originales con resultados esperados; sin ejecución. |
| 2026-11-29, VA/break/bass v0.13.0 | [Lote](../batches/2026-11-29-va-break-bass-v0.13.0.json): S1Vave, LOAF BREAKER, K-WASUB, con funciones y versiones diferenciadas. | Sin pruebas propias; declaración externa del autor no equivale a validación propia. |
| 2026-11-29, Felucca | [Lote Radar](../batches/2026-11-29-radar-felucca-release-evidence-v0.1.0.json), 3 notas oficiales. | Análisis de impacto pedagógico pendiente en esa fuente; no se realizó aquí. |
| 2026-11-30, SQ-80 | [PR #84](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/84), [lote](../batches/2026-11-30-sq80-resolution-v1.0.0.json), blob f6507202f60148b0b615e045328e414e30aa8aeb. Manual de v0.14.0 recuperado; pre-release buffer128-test y versión interna 0.14.90 diferenciadas. | No afirmar última estable, no modificar los lotes históricos ni confundir resolución con integración privada. |
| 2026-12-01, adopción | [Informe AUTO-RESOLVED](../reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md): cierre y recepción SQ-80 registrados en invocaciones manuales. | No contabilizar como ciclo ordinario; conservar IDs sin repetir efecto. |
| PR #106 | [CI 46571294511](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46571294511): validación de registros/contrato, pruebas, índices, cobertura y auditoría satisfactorias; [46571294540](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46571294540) catálogo correcto. | No acredita relectura de todos los manuales ni pruebas físicas. |

## Unreleased — normalización documental
- Portada, metodología, clasificación, historial y límites; enlace en instrucciones locales.
- Se preservan los lotes, datos, acuses y estados existentes. No se asigna una versión nueva de conocimiento por actualizar Markdown.

## Registro ordinario (plantilla)
~~~markdown
Fecha UTC / revisión de base:
Firmware, variante, versión y objetivo:
Fuentes recuperadas / contraste / discrepancias:
Clasificación y justificación / evidencia:
Aporte o no-op razonado; lote/PR/CI; destinos:
Resultado y errores o bloqueos; alternativa:
Estado real de integración / limitaciones / siguiente prioridad:
~~~
Usar el informe habitual, sin duplicar lotes o historiales. [Incidencias](KNOWN_ISSUES.md).

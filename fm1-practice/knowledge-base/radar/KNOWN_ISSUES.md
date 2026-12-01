# Incidencias, límites y hoja de ruta

Fecha de auditoría: 2026-12-01.

| Referencia | Estado / límite | Actuación documental |
|---|---|---|
| RAD-001 | Instantánea de catálogo y último intento observados el 30-11; no consta refresco del 01-12 en la revisión auditada. | Comprobar intentos y solicitudes reales antes de una nueva petición diaria. No refrescar por este cambio documental. |
| RAD-002 | Acceso al manual web SQ-80 falló en investigación histórica. Fuente original Markdown recuperada. | Conservar fallo y alternativa; no declarar manual ausente ni repetir búsqueda cerrada. |
| RAD-003 | Árbol de repositorio candidato no equivale a manual leído. 403/429 son límites posibles contemplados por discover_docs.py, no fallos nuevos observados. | Registrar acceso real, motivo y alternativa; no reintentar sin evidencia o autorización. |
| RAD-004 | Registro estructurado de investigaciones vacío en SHA auditado. | No inferir cobertura total; incorporar únicamente búsquedas reales con identificador válido cuando proceda. |
| RAD-005 | Cobertura documental actual no recalculada; conteos de catálogo no son cobertura ni popularidad musical. | Remitir a informes de cobertura existentes; separar descubrimiento de análisis Knowledge. |
| RAD-006 | Evidencia física y entrega privada no acreditadas por esta auditoría. | No extrapolar fuentes ni CI; conservar responsabilidad de ANALIZER/PRACTICE. |

## Próximas prioridades en el ciclo ordinario
1. Recuperar último índice/auditoría y validar si las referencias prioritarias siguen vigentes.
2. Revisar una laguna concreta documentada, evitando investigar de nuevo un hallazgo cerrado.
3. Registrar fuentes y versiones exactas; si el acceso falla, conservar alternativa verificable y limitación.
4. Entregar evidencia nueva a Knowledge mediante registros existentes y destinos explícitos; no afirmar clasificación completa o integración privada.
5. Mantener historial y revisar obsolescencia continuamente. Si no hay cambio, no-op justificado.

No fijar porcentajes o plazos sin denominador de cobertura comprobado. No modificar código ni solucionar PR de producto para mantener documentación. [Procedimiento](OPERATION.md) · [Historial](HISTORY.md).

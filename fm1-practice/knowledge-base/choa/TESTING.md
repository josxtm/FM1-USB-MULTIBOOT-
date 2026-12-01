# Criterios de auditoría y validación

## Interpretación de resultados

| Estado | Significado |
|---|---|
| HEALTHY | Sin errores o avisos en el alcance auditado. |
| REVIEW_REQUIRED | Existen errores o avisos; distinguir ambos en el informe. Con cero errores puede pasar CI. |
| Error de validación | Contrato, referencia, dependencia inválida, índice o paquete inconsistente; conservar mensaje y ejecución. |
| Baseline verified | Procedencia exacta y digest de línea base comprobados por el recuperador. |
| Baseline unavailable / rejected_fallback_full_inventory | No se acredita comparación histórica; continuar auditoría completa con inventario inicial. |

| Delta | Interpretación |
|---|---|
| initial | Inventario sin comparación anterior acreditada. |
| new | ID presente solo en handoff actual. |
| changed | ID conservado con contenido normalizado diferente. |
| unchanged | ID y hash normalizado conservados. |
| not_observed | ID anterior ausente en revisión actual; no equivale a resuelto. |

El delta clasifica conflictos como review y registros sin destino o dependencias bloqueadas como high. No concede prioridad operativa autónoma ni autoridad. La evidencia normalizada ordena listas relevantes para reducir diferencias de representación; no altera los originales.

## Cobertura comprobada y límites

- PR #76: comparación incremental de hallazgos, CI del sincronizador y catálogo correctos.
- PR #87: recuperación de baseline, pruebas de rechazo de entrada histórica y alternativa de inventario completo; ver [informe técnico](../reports/AUTO-RESOLVED-CIERRE-TECNICO-v1.3.md).
- PR #109: 111 tests del conjunto compartido, baseline verificada y auditoría con dos avisos. No presentar 111 como número de pruebas exclusivas de CHOA.
- Validar que el handoff actual no contenga IDs duplicados, que el commit corresponda al auditado y que se conserve el informe completo aunque falle una baseline opcional. Separar tests con fixtures de recuperación real observada.
- La auditoría de referencias y estructura no acredita una prueba física, la integración privada ni la veracidad absoluta de una fuente.

Los hallazgos requieren evidencia y criterios de cierre. No cerrar una incidencia solo por ausencia en el delta, ni repetir la propuesta si existe tarea asociada. Conservar errores y referencias sanitizadas, sin credenciales ni datos privados.

[Historial y CI](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md).

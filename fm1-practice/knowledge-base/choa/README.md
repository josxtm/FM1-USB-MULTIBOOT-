# CHOA — Auditor del ecosistema FM1

CHOA (CHO Auditor) verifica la estructura, procedencia, coherencia, destinos, conflictos y dependencias del conocimiento centralizado. Sus informes permiten a CHOCOR coordinar actuaciones concretas con los responsables. No es un ejecutor de producto ni una autorización para cambiar firmware, hardware o permisos.

## Funciones principales

| Función | Resultado |
|---|---|
| Validación de datos | Revisión de registros, contrato, identidad y tipos de evidencia. |
| Auditoría de índices | Comparación con los lotes y rutas declaradas; verificación de paquete y referencias. |
| Detección de problemas | Conflictos, registros sin destino y dependencias bloqueadas; conservación de variantes. |
| Handoff | Hallazgos identificables, evidencia y propuestas según solicitudes existentes. |
| Comparación incremental | Hallazgos iniciales, nuevos, modificados, sin cambios o no observados. |
| Recuperación | Línea base exacta verificada; inventario completo si no puede recuperarse. |

El sincronizador ejecuta el motor determinista existente. No implica que CHOA compruebe semánticamente todos los manuales, enlaces externos, dispositivos o aplicaciones en cada ciclo. CHOCOR conserva la coordinación y los responsables técnicos conservan sus correcciones.

## Evidencia consultada — 2026-12-01

[CI 46577111779](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46577111779) de la PR #109: 111 pruebas del conjunto compartido superadas, línea base CHOA verificada, REVIEW_REQUIRED con 0 errores y 2 avisos. No se ha leído nuevamente el informe exacto de avisos; no se atribuyen causas ni cierres. [Historial](HISTORY.md).

## Documentación

[Operación y arquitectura](OPERATION.md) · [Criterios y validación](TESTING.md) · [Historial](HISTORY.md) · [Incidencias y prioridades](KNOWN_ISSUES.md) · [Contrato](../CONTRACT.md) · [Mantenimiento permanente](../DOCUMENTATION-MAINTENANCE.md).

[Revisión auditada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/e4085430877f3abc401e39181f49efae1cfccb8a). Aplicar [FM1 DOCUMENTATION STANDARD v1.0](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) dentro del alcance propio. No crear automatizaciones, no duplicar informes generados, no reactivar módulos pausados y excluir Manager del mantenimiento obligatorio.

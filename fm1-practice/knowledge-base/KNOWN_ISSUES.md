# Incidencias, límites y prioridades

Fecha de auditoría: 2026-12-01. Las limitaciones no constituyen fallos nuevos reproducidos.

| ID | Estado | Criterio de seguimiento |
|---|---|---|
| KB-001 | REVIEW_REQUIRED, 0 errores / 2 avisos en CI 46573709591. | Leer el informe exacto, identificar los avisos y remitir al responsable. No declararlos resueltos ni inventar su causa. |
| KB-002 | La consolidación por precedencia puede mantener conflictos. | Preservar variantes; revisar evidencia y destinos; no tratar selección automática como verdad. |
| KB-003 | Un registro sin destino efectivo queda en global; no llega al índice de producto. | Revisar enrutamiento conforme al contrato, sin asignar destinos por intuición. No afirmar recuento actual sin informe. |
| KB-004 | Línea base opcional puede faltar, caducar o no superar validación. | Recuperación exacta por SHA/digest; alternativa de inventario completo. El último run consultado verificó su baseline; no afirmar fallo actual. |
| KB-005 | Digest de Actions no acredita individualmente bytes del ZIP/HTML interno. | Comprobar procedencia, archivo y huella correspondientes; conservar distinción. |
| KB-006 | Integración en APK o maestro privado no se demuestra con índice generado. | Exigir evidencia del consumidor correspondiente y estado por destino. |
| KB-007 | Cobertura sobre instantánea y revisión concretas; no censo de todos los firmwares. | Registrar denominador, fuente, fecha y límites; no extrapolar. |

## Prioridades permanentes

1. Conservar disponibilidad y trazabilidad de índices, referencias, lotes e informes.
2. Verificar cambios documentales y huellas sin repetir importaciones.
3. Revisar avisos reales y lagunas por evidencia; CHOA audita y CHOCOR coordina dependencias.
4. Mantener historial de intentos fallidos y alternativas; no reparar producto como requisito documental.
5. Conservar referencias canónicas, no copiar maestros privados ni reactivar nodos. Manager excluido del mantenimiento obligatorio.

[Historial](HISTORY.md) · [Operación](OPERATION.md) · [Contrato](CONTRACT.md).

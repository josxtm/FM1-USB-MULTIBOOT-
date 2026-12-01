# Incidencias, límites y prioridades

Fecha de auditoría 2026-12-01. No son nuevos fallos reproducidos.

| ID | Estado | Criterio |
|---|---|---|
| WIFI-001 | INTREPID: mecanismo interno no publicado en fuentes revisadas. | No inferir método, ni repetir búsqueda sin evidencia nueva. |
| WIFI-002 | RemoteFM1 Wi-Fi 0.4.0: prueba física pendiente según autor en fuente histórica. | No certificar conexión o latencia física; revisar versión exacta cuando proceda. |
| WIFI-003 | Capacidad BLE GATT genérica no acredita activación del firmware instalado. | Mantener hipótesis separada de evidencia. |
| WIFI-004 | Persistencia entre firmwares y servicio independiente no demostrados. | No afirmar Wi-Fi global; respetar mapas de almacenamiento y firmware. |
| WIFI-005 | Coexistencia depende de pila y recursos; resultados de Optimist original no universales. | Documentar versión y configuración; no extrapolar. |
| WIFI-006 | v0.2.0 en PR #52 abierta, aunque CI correcto. | No confundir propuesta con integración ni resolver PR en este trabajo. |
| WIFI-007 | No hay prueba física propia ni implementación externa acreditada aquí. | Conservar pendiente; ningún ensayo sin autorización. |
| WIFI-008 | Tarea pausada; estado publicado del horario puede diferir del planificador. | Respetar pausa, documentar discrepancia sin cambiar datos. |

## Hoja de ruta (solo si se autoriza reanudar)
Priorizar evidencia existente y lagunas reales; contrastar implementaciones exactas, estudiar opciones externas no invasivas, entregar hallazgos nuevos a ANALIZER y definir criterios de validación sin atribuir pruebas no realizadas. No modificar hardware, bootloader o firmware. Mantener documentación permanentemente mediante revisiones autorizadas y no reactivar la tarea por esta directiva.

[Arquitectura](ARCHITECTURE.md) · [Operación](OPERATION.md) · [Historial](HISTORY.md).

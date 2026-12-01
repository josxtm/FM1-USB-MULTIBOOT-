# Incidencias, límites y hoja de ruta

Auditoría 2026-12-01. Se conservan bloqueos técnicos históricos, no nuevos fallos reproducidos.

| ID | Estado | Criterio |
|---|---|---|
| MB-001 | Selector residente independiente no demostrado. | Conservar NO-GO; no asumir que sustituir app.bin mantiene el selector. |
| MB-002 | USB-C Host, CC, VBUS y acceso microSD preboot sin prueba suficiente. | No conectar alimentación externa ni realizar ensayo por documentación. |
| MB-003 | ABI de ejecución, SRAM, reloj, vectores y reservas no acreditados universalmente. | APP1 solo antecedente; no usar RAM para firmwares completos. |
| MB-004 | Recuperación independiente y arranque posterior a instalación no demostrados. | Mantener bloqueos; simulación no equivale a recuperación física. |
| MB-005 | Formato, regiones y compatibilidad por firmware pendientes. | Política fail-closed; no convertir detección de formato o mapa en autorización. |
| MB-006 | Respuesta WL82/UBOOT1.00 reportada no distingue necesariamente ROM limpia. | No habilitar carga por identificación; conservar diagnóstico limitado. |
| MB-007 | Antecedentes CRC/anidamiento PRCT corregidos documentalmente en 5X.2. | Conservar pruebas sintéticas; no publicar respaldo ni extrapolar a otra unidad. |
| MB-008 | PRESETS/PLAY son controles del menú que los escanea, no interceptación universal. | No afirmar persistencia de controles en firmware de terceros. |
| MB-009 | No se acreditó ejecución física de APP1, selector o instalación en esta revisión. | Mantener límites; no interpretar CI como prueba física. |

## Hoja de ruta (solo con nueva autorización)

Recuperar evidencias existentes y resolver documentalmente los bloqueos; revisar recuperación, interfaces y compatibilidad con los responsables. Cualquier eventual ensayo físico se define y autoriza por separado. No crear writer, ejecutar APP1, instalar firmware o modificar hardware y bootloader por mantenimiento documental. No reactivar el proyecto. Preservar la decisión [5X.2-R](goose/FASE-5X2R-RESULTADOS.md) y la política [Flash](goose/FLASH-INSTALLATION-SAFETY.md).

Aplicar [directiva común](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md) y [mantenimiento permanente](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/DOCUMENTATION-MAINTENANCE.md). Manager permanece excluido; referencias históricas a su código no alteran esa exclusión.

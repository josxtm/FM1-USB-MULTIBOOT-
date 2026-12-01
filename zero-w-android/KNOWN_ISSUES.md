# Incidencias, límites y hoja de ruta

Fecha: 2026-12-01. Síntomas históricos reportados y límites de evidencia; no se han reproducido fallos nuevos.

| ID | Estado | Criterio de seguimiento |
|---|---|---|
| ZERO-001 | Solicitud de login reportada sin teclado. | Contrastar imagen exacta y primer arranque; el generador configura cuenta previa, pero no se confirma solución física. |
| ZERO-002 | LED verde fijo y SSID no visible reportados. | Recuperar ARRANQUE.TXT sin claves, identificar fase y hardware; no inferir causa del LED. Configuración de radio/AP existe, no certificada. |
| ZERO-003 | Visibilidad de FAT32 desde Android reportada, no identidad FM1DATA comprobada. | Distinguir FAT de arranque, FM1DATA y partición Linux; no formatear por error. Verificar ZERO.ID, permiso de carpeta y preservación de archivos. |
| ZERO-004 | Imagen/APK entregadas y hashes reales no recuperados en esta auditoría. | Localizar artefacto y ejecución exactos antes de distribuir o certificar; no reconstruir versión por documentación. |
| ZERO-005 | Catálogo de lectura; identidad Flash, compatibilidad e instalación bloqueadas. | Mantener bloqueo; no convertir detección WL82 en autorización de escritura. |
| ZERO-006 | Simulación aislada y tres casos inspeccionados, no resultado de ejecución actual. | Separar resultado de simulación, USB y física; no asumir mapa real de Flash. |
| ZERO-007 | Servidor actual no implementa autenticación de sesión, seguimiento ni apagado web. | Limitar a red privada; separar objetivos de guion de funciones realizadas. |
| ZERO-008 | Proyecto aplazado, evidencia física pendiente. | No reactivar ni grabar tarjeta por mantenimiento documental. |

## Hoja de ruta (solo con autorización)
Recuperar artefactos reales, reconciliar síntomas con versión, verificar arranque/AP y lectura en Android sin pérdida de archivos; comprobar catálogo y diagnóstico de solo lectura; mantener separada cualquier futura fase de escritura. Priorizar preservación de hardware, firmware y bootloader. Mantener historial y evidencias bajo [directiva común](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/main/FM1-DOCUMENTATION-STANDARD.md), sin reactivar el proyecto ni incluir Manager como módulo obligatorio.

[Arquitectura](ARCHITECTURE.md) · [Pruebas](TESTING.md) · [Historial](HISTORY.md) · [Primer arranque](PRIMER-ARRANQUE.md).

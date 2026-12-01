# FM1 Zero W — Programador portátil desde Android

Proyecto de Raspberry Pi Zero W original, microSD y navegador Android para gestionar una biblioteca local de firmwares M-VAVE FM-1. Objetivo final: instalación de aplicaciones musicales sin PC durante el uso portátil y sin modificar el bootloader. **La edición inspeccionada es exclusivamente de lectura y diagnóstico. No es un programador físico validado.**

Estado documental: 2026-12-01; proyecto aplazado, sin orden de reanudación. [Revisión inspeccionada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/d2929877bb5774abf895d5dd2e1e3e15c64c3426).

| Función | Estado de la revisión |
|---|---|
| Preparación SD y variante Android | Script de adaptación existente; APK compilada y funcionamiento en Android no acreditados en esta auditoría. |
| Imagen Raspberry Pi OS Lite | Generador y configuración de arranque existentes; binario y arranque físico no comprobados. |
| AP FM1-Zero | Configuración NetworkManager y diagnóstico de inicio en código; SSID efectivo pendiente de validación. |
| Catálogo web | Listado .fwsc, tamaño, SHA-256 y diagnóstico USB de lectura en código. |
| Plan de sectores | Implementación y tres casos de test en simulación; no conectados al servidor de catálogo. |
| Instalación, seguimiento y apagado web | Objetivos del guion, no implementados en la edición de diagnóstico. |

[Guion maestro](GUION.md) · [Plan de software](PARTE-1-SOFTWARE.md) · [Primer arranque](PRIMER-ARRANQUE.md) · [Arquitectura](ARCHITECTURE.md) · [Validación](TESTING.md) · [Historial](HISTORY.md) · [Incidencias y prioridades](KNOWN_ISSUES.md).

No modificar hardware, bootloader ni firmware instalado. La variante Zero W se genera sobre una revisión histórica de Manager; esto no reincorpora FM1 Manager al mantenimiento obligatorio. Preservar el proyecto y sus restricciones, sin reactivar desarrollo por documentación.

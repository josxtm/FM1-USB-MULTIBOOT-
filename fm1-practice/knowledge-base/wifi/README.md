# FM1 WIFI !! — Investigación de conectividad no invasiva

Investiga la posibilidad de disponer de conectividad inalámbrica para el M-VAVE FM-1 y aporta evidencia técnica a ANALIZER. No es un driver instalado, una APK terminada ni una prueba de Wi-Fi operativo en el equipo del propietario.

**Estado a 2026-12-01:** tarea de desarrollo deshabilitada por orden del propietario; frecuencia histórica conservada, cada hora. Última ejecución que devuelve el planificador: 30-11-2026 03:14 UTC. El mantenimiento documental no reanuda el proyecto.

## Funciones y alcance

- Investigar las capacidades del SoC AC791N/WL82 y las implementaciones públicas de Wi-Fi.
- Distinguir documentación, código, hipótesis, pruebas software y físicas de terceros o propias.
- Examinar compatibilidad entre firmware, radio, BLE, almacenamiento y recursos de memoria.
- Comparar conectividad nativa y alternativas externas no invasivas sin afirmar que sean equivalentes.
- Entregar hallazgos mediante lotes a ANALIZER (`connectivity.wifi`, destino `analyzer`); SCREEN consume resultados validados por ANALIZER.

## Evidencias de referencia

[Investigación v0.1.0](../batches/2026-11-29-connectivity-wifi-v0.1.0.json): 8 tutoriales/registros y 2 pistas; PR #40 fusionada. [PR #52](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/52): v0.2.0, 5 registros propuestos sobre RF, DMA, RAM, CPU1 y XIP; PR abierta, no integrada a la revisión consultada. Ambos CI de cada PR fueron satisfactorios, sin ensayo físico propio. Los registros v0.1.0 conservan integración ANALIZER pending; el merge de un lote no certifica su consumo por la APK.

No modificar hardware, bootloader ni firmware instalado; no emitir tráfico experimental o preparar una instalación por esta intervención. No certificar persistencia Wi-Fi entre firmwares ni activación independiente.

[Arquitectura e hipótesis](ARCHITECTURE.md) · [Operación y pruebas](OPERATION.md) · [Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md) · [Contrato](../CONTRACT.md) · [Mantenimiento permanente](../DOCUMENTATION-MAINTENANCE.md).

[Revisión auditada](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/d669f72f0434482d9d6f8d48ba1e19a16bb24655).

# EXTRA — SAMPLA 1.3 y almacenamiento USB

Estado: APLAZADO / referencia documental, fuera del alcance activo por decisión del propietario del 04/12/2026.

## Hallazgo
El vídeo de DanZai aportado por el propietario muestra SAMPLA 1.2 con pendrive. La documentación oficial consultada declara almacenamiento FAT32/exFAT, WAV, proyectos .SAM, hasta cuatro streams (22 kHz recomendado con tres/cuatro), MIDI clock y transporte de entrada USB/TRS, y Lazy Chop en 1.3. El puerto USB en modo disco no debe considerarse disponible simultáneamente como dispositivo MIDI. La licencia GPL-3.0 se declara en la página del autor; no se ha auditado la fuente ni dependencias. Vídeo íntegro no inspeccionado, sin ensayo físico propio.

Fuentes: [página oficial](https://danzaimusic.com/firmware/sampla/), [manual](https://danzaimusic.com/firmware/sampla/readme/). Detalles y propuestas históricas: [PR #123 cerrada sin fusionar](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/123), [issue #122 aplazado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/122).

## Límites y aplicaciones futuras
La capacidad USB Host de una aplicación no demuestra arranque externo ni compatibilidad del bootloader. Requiere alimentación externa del disco y pruebas de coexistencia TRS/streaming. No asumir equivalencia de ZIP del estudio, .SAM y WAV. Riesgo de sobrescribir datos internos: conservar copias. Posibles líneas futuras: biblioteca PRACTICE, investigación Radar, compatibilidad ANALIZER/SCREEN, transporte mixto LINK, formatos MUSIC ANALIZER, gestión ZERO W y MULTIBOOT, QA. Ninguna constituye una tarea activa.

## Directiva vigente
No generar lote en batches/, índices de producto ni solicitudes CHO para esta referencia. No implementar exportadores, conexiones mixtas, cambios de firmware/hardware o arranque externo. Mantener el guion previo y las automatizaciones existentes; no reactivar módulos pausados. Retomar únicamente con autorización posterior del propietario.

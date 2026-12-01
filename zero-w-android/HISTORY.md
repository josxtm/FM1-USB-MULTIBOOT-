# Historial de FM1 Zero W

Auditoría documental: 2026-12-01. Hitos recuperados; no inventario exhaustivo de compilaciones.

| Referencia | Cambios y evidencia | Límite |
|---|---|---|
| [GUION.md](GUION.md) y [PARTE-1-SOFTWARE.md](PARTE-1-SOFTWARE.md) | Diseño del flujo Android → microSD → Zero → FM-1, simulación previa y protección del cargador. | Especificación, no entrega física acreditada. |
| [PRIMER-ARRANQUE.md](PRIMER-ARRANQUE.md) | Edición de diagnóstico: imagen, FM1DATA, AP, catálogo y detección WL82. | No incorpora escritura ni apagado web. |
| [Revisión d2929877](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/d2929877bb5774abf895d5dd2e1e3e15c64c3426) | Código de variante Android, generador de imagen, arranque de red, servidor de lectura, simulación y tres workflows inspeccionados. | No se han recuperado artefactos binarios, hashes de entrega o logs de sus builds históricos. |
| [PR #98](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/98) | Adopción de FM1 DOCUMENTATION STANDARD v1.0; fusión d2929877bb5774abf895d5dd2e1e3e15c64c3426. | Solo GUION.md. Consulta de workflows por head sin ejecuciones devueltas; CI NO ACREDITADO, no PASS. |

Antecedentes reportados por el propietario: imagen que solicita login sin teclado disponible, LED verde fijo, SSID no visible y acceso desde Android a FAT32. No se dispone aquí de log de ARRANQUE.TXT, versión/hash de la imagen usada ni ensayo posterior verificable. Conservar como síntomas reportados, no como regresión confirmada del código actual ni causa resuelta.

## Unreleased — normalización documental
Portada, arquitectura, criterios, historial e incidencias añadidos; guiones históricos conservados. No cambios de código ni generación de imagen o APK.

## Registro por compilación o ensayo
Fecha UTC, revisión y upstream; PR/run/job; versión y hash de imagen/APK; tamaño y particiones; resultado de arranque, etapa de red y SSID; Android/USB y entorno; PASS/FAIL/SKIPPED/NO ACREDITADO por prueba; síntoma, evidencia sanitizada, causa o hipótesis y alternativa; limitaciones y próximo criterio. No publicar contraseñas, volcados o paquetes privados. No crear versiones por cambios Markdown o no-op.

# Resolución de problemas

| Síntoma | Verificación segura | Siguiente acción |
|---|---|---|
| Sin dispositivo | Cable de datos, OTG/USB Host, alimentación y permisos Android; no usar modo de carga/actualización del FM-1. | Seleccionar puerto disponible; si no aparece, exportar diagnóstico y registrar dispositivo/Android. |
| MIDI pero sin LCD | Firmware/versión exactos, protocolo, emisor y permiso de duplicación; Clock no prueba imagen. | Consultar [compatibilidad](../FIRMWARE-COMPATIBILITY.md) y [protocolos](../PROTOCOLS.md). No forzar comandos desconocidos. |
| Imagen congelada | Registrar tiempo, actividad/reposo, contadores y conexión; distinguir LCD estático normal de ausencia de actualizaciones. | Mantener audio físico; analizar captura y sesiones conocidas, enviar evidencia a ANALIZER si falta compatibilidad. |
| Control táctil no disponible | Solo visualización, identidad, capacidad de panel, consentimiento vigente. | Dejar pasivo si falta evidencia; no intentar SAVE ni comandos nuevos. |
| No instala/actualiza | applicationId, versionCode, certificado y SHA-256. | [Instalación](INSTALLATION.md); exportar datos antes de desinstalar. |
| CI no localiza configuración | Revisar [#90](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/90), jerarquía accesible, captura y orientación. | La corrección del español inicial #92 pasó ambos emuladores en-US; conservar la prueba, revisar si reaparece. |

## Información mínima para una incidencia

Versión/compilación, commit o SHA de APK, Android/dispositivo, firmware y versión, USB/BLE, modo, comportamiento esperado/observado, pasos, tiempo de aparición y si se ejecutó en emulador o hardware. Adjuntar diagnóstico sanitizado y capturas sin datos privados. No publicar claves, tokens ni contenido privado.

[Errores conocidos](../KNOWN_ISSUES.md) · [Pruebas físicas](../PHYSICAL-TEST-PLAN.md).
